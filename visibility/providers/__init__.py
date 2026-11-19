"""Engine adapters. Each takes (question, market) and returns a normalised dict + the raw API response.

Engines
  google      Serper.dev Google Search (organic positions, answer box, People also ask)
  aio         SerpApi Google Search (AI Overview text and the sources it quotes)
  openai      OpenAI Responses API + web_search tool (ChatGPT-family model with live search)
  gemini      Gemini API + Google Search grounding
  perplexity  Perplexity API (live web answers with citations)
  groq        Groq-hosted open model (no web access; measures model knowledge only)
  claude      Anthropic Messages API + web search tool (optional)
  mock        deterministic fake engine for tests (no network, no keys)

All adapters only call official APIs with the user's own keys (no scraping).
"""
from __future__ import annotations

import hashlib
import time
from urllib.parse import parse_qs, unquote, urlparse

import httpx

from ..config import MARKETS


class EngineError(Exception):
    def __init__(self, message: str, retryable: bool = True, status: int | None = None):
        super().__init__(message)
        self.retryable, self.status = retryable, status


def domain_of(url: str) -> str:
    try:
        host = urlparse(url).netloc.lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def resolve_google_redirect(url: str) -> str:
    """google.com/url?q=... or google.com/goto?url=... -> real target URL (when the parameter is a URL)."""
    if not url:
        return url
    p = urlparse(url)
    if p.netloc.endswith("google.com") and p.path in ("/url", "/goto"):
        qs = parse_qs(p.query)
        for k in ("url", "q"):
            if qs.get(k) and unquote(qs[k][0]).startswith("http"):
                return unquote(qs[k][0])
    return url


def domain_from_icon(icon_url: str) -> str:
    """Google favicon URLs carry the source site: ...faviconV2?url=https://www.youtube.com&... -> youtube.com"""
    try:
        qs = parse_qs(urlparse(icon_url or "").query)
        return domain_of(qs["url"][0]) if qs.get("url") else ""
    except (ValueError, KeyError, IndexError):
        return ""


def http_json(method: str, url: str, settings, *, headers=None, params=None, json=None) -> dict:
    """One HTTP call with retries on 429/5xx/timeouts (exponential backoff, honours Retry-After)."""
    last = None
    for attempt in range(settings.max_retries + 1):
        try:
            r = httpx.request(method, url, headers=headers, params=params, json=json, timeout=settings.timeout_s)
            if r.status_code == 429 or r.status_code >= 500:
                wait = float(r.headers.get("retry-after", 0) or 0) or min(60, 2 ** attempt * 3)
                last = EngineError(f"HTTP {r.status_code}: {r.text[:300]}", True, r.status_code)
                time.sleep(wait)
                continue
            if r.status_code >= 400:
                raise EngineError(f"HTTP {r.status_code}: {r.text[:500]}", False, r.status_code)
            return r.json()
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            last = EngineError(f"{type(exc).__name__}: {exc}", True)
            time.sleep(min(60, 2 ** attempt * 3))
    raise last or EngineError("unknown error")


def _cit(url: str, title: str = "") -> dict:
    url = resolve_google_redirect(url or "")
    return {"url": url, "title": title or "", "domain": domain_of(url)}


# --------------------------------------------------------------------------- Google (Serper)
def google_serper(question: str, market: str, s) -> tuple[dict, dict]:
    m = MARKETS[market]
    body = {"q": question, "gl": m["gl"], "hl": m["hl"], "location": m["location"], "num": 20}
    raw = http_json("POST", "https://google.serper.dev/search", s,
                    headers={"X-API-KEY": s.serper_key, "Content-Type": "application/json"}, json=body)
    organic = [{"position": o.get("position", i + 1), "title": o.get("title", ""),
                **_cit(o.get("link", ""))} for i, o in enumerate(raw.get("organic", []))]
    ab = raw.get("answerBox") or {}
    out = {
        "location_setting": f"serper gl={m['gl']} hl={m['hl']} location={m['location']} num=20",
        "model": "google-web-search",
        "organic": organic,
        "answer_box": {"present": bool(ab), "text": ab.get("answer") or ab.get("snippet") or "",
                       **_cit(ab.get("link", ""), ab.get("title", ""))} if ab else {"present": False},
        "paa": [p.get("question") for p in raw.get("peopleAlsoAsk", []) if p.get("question")],
        "paa_sources": [_cit(p.get("link", ""), p.get("title", "")) for p in raw.get("peopleAlsoAsk", [])],
        "related": [r.get("query") for r in raw.get("relatedSearches", []) if r.get("query")],
        "answer_text": "",
        "citations": [],
    }
    return out, raw


def serper_autocomplete(seed: str, market: str, s) -> tuple[list[str], dict]:
    m = MARKETS[market]
    raw = http_json("POST", "https://google.serper.dev/autocomplete", s,
                    headers={"X-API-KEY": s.serper_key, "Content-Type": "application/json"},
                    json={"q": seed, "gl": m["gl"], "hl": m["hl"]})
    return [x.get("value") for x in raw.get("suggestions", []) if x.get("value")], raw


# --------------------------------------------------------------------------- Google AI Overview (SerpApi)
def _aio_text(aio: dict) -> str:
    parts = []
    for b in aio.get("text_blocks", []) or []:
        if b.get("snippet"):
            parts.append(b["snippet"])
        for li in b.get("list", []) or []:
            if li.get("snippet") or li.get("title"):
                parts.append(f"- {li.get('title', '')} {li.get('snippet', '')}".strip())
    return "\n".join(parts)


def google_aio(question: str, market: str, s) -> tuple[dict, dict]:
    m = MARKETS[market]
    params = {"engine": "google", "q": question, "gl": m["gl"], "hl": m["hl"], "location": m["location"],
              "api_key": s.serpapi_key}
    raw = http_json("GET", "https://serpapi.com/search.json", s, params=params)
    aio = raw.get("ai_overview") or {}
    followed = False
    if aio.get("page_token") and not aio.get("text_blocks"):
        # SerpApi returns AI Overviews that load asynchronously as a page_token; fetch them once.
        raw2 = http_json("GET", "https://serpapi.com/search.json", s,
                         params={"engine": "google_ai_overview", "page_token": aio["page_token"],
                                 "api_key": s.serpapi_key})
        aio = raw2.get("ai_overview") or aio
        raw = {"search": raw, "ai_overview_followup": raw2}
        followed = True
    refs = []
    for r in aio.get("references", []) or []:
        c = _cit(r.get("link", ""), r.get("title", ""))
        if c["domain"] in ("google.com", "") or "goto?" in c["url"]:
            # link is an opaque Google redirect token: take the real site from the favicon URL
            c["domain"] = domain_from_icon(r.get("source_icon", "")) or c["domain"]
        c["source_name"] = r.get("source", "")
        refs.append(c)
    ab = (raw.get("search", raw) if followed else raw).get("answer_box") or {}
    out = {
        "location_setting": f"serpapi gl={m['gl']} hl={m['hl']} location={m['location']}",
        "model": "google-ai-overview",
        "aio": {"present": bool(aio.get("text_blocks") or refs), "text": _aio_text(aio), "sources": refs,
                "followup_call": followed},
        "answer_box": {"present": bool(ab), "text": ab.get("answer") or ab.get("snippet") or "",
                       **_cit(ab.get("link", ""), ab.get("title", ""))} if ab else {"present": False},
        "answer_text": _aio_text(aio),
        "citations": refs,
        # the page_token follow-up IS billed as a second search (dashboard, 19 Nov: 150 searches for 100 checks
        # + 46 follow-ups + 6 test calls on day 1)
        "extra_calls": 1 if followed else 0,
    }
    return out, raw


# --------------------------------------------------------------------------- AI assistants
def openai_search(question: str, market: str, s) -> tuple[dict, dict]:
    m = MARKETS[market]
    body = {"model": s.openai_model, "input": question,
            "tools": [{"type": s.openai_search_tool,
                       "user_location": {"type": "approximate", "country": m["country"]}}]}
    if s.openai_force_search:   # measure live web answers with citations (documented method choice)
        body["tool_choice"] = "required"
    raw = http_json("POST", "https://api.openai.com/v1/responses", s,
                    headers={"Authorization": f"Bearer {s.openai_key}"}, json=body)
    text, cits = [], []
    for item in raw.get("output", []):
        if item.get("type") == "message":
            for c in item.get("content", []):
                if c.get("type") == "output_text":
                    text.append(c.get("text", ""))
                    for a in c.get("annotations", []) or []:
                        if a.get("type") == "url_citation":
                            cits.append(_cit(a.get("url", ""), a.get("title", "")))
    used = any(i.get("type", "").startswith("web_search") for i in raw.get("output", []))
    return {"location_setting": f"user_location.country={m['country']}"
                                + (", tool_choice=required" if s.openai_force_search else ""),
            "model": raw.get("model", s.openai_model),
            "answer_text": "\n".join(text), "citations": dedupe(cits), "web_search_used": used}, raw


def gemini_search(question: str, market: str, s) -> tuple[dict, dict]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{s.gemini_model}:generateContent"
    body = {"contents": [{"role": "user", "parts": [{"text": question}]}]}
    if s.gemini_grounding:
        body["tools"] = [{"google_search": {}}]
    raw = http_json("POST", url, s, headers={"x-goog-api-key": s.gemini_key}, json=body)
    cand = (raw.get("candidates") or [{}])[0]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
    gm = cand.get("groundingMetadata", {}) or {}
    cits = []
    for ch in gm.get("groundingChunks", []) or []:
        w = ch.get("web") or {}
        # Gemini returns redirect URIs; the title holds the source domain.
        c = _cit(w.get("uri", ""), w.get("title", ""))
        if w.get("title") and "." in w.get("title", ""):
            c["domain"] = w["title"].lower().removeprefix("www.")
        cits.append(c)
    return {"location_setting": ("provider default (Gemini API has no location parameter)" if s.gemini_grounding
                                 else "none (Search grounding off: model knowledge only)"),
            "model": raw.get("modelVersion", s.gemini_model), "answer_text": text, "citations": dedupe(cits),
            "web_search_used": bool(gm.get("webSearchQueries")), "search_queries": gm.get("webSearchQueries", [])}, raw


def perplexity_search(question: str, market: str, s) -> tuple[dict, dict]:
    """Perplexity Agent API (POST /v1/agent): answer text in output[type=message], sources in
    output[type=search_results].results[].url; actual cost in usage.cost.total_cost."""
    body = {"input": question, "tools": [{"type": "web_search"}]}
    if s.perplexity_model:
        body["model"] = s.perplexity_model
    if s.perplexity_effort:
        body["effort"] = s.perplexity_effort
    raw = http_json("POST", s.perplexity_url, s, headers={"Authorization": f"Bearer {s.perplexity_key}"}, json=body)
    text, cits = [], []
    for item in raw.get("output", []) or []:
        if item.get("type") == "message":
            for c in item.get("content", []) or []:
                if c.get("type") == "output_text":
                    text.append(c.get("text", ""))
        elif item.get("type") == "search_results":
            cits += [_cit(r.get("url", ""), r.get("title", "")) for r in item.get("results", []) or []]
        elif item.get("type") == "fetch_url_results":
            cits += [_cit(r.get("url", ""), r.get("title", "")) for r in item.get("contents", []) or []]
    cost = ((raw.get("usage") or {}).get("cost") or {}).get("total_cost")
    return {"location_setting": "not set (Agent API exposes no country parameter in the quickstart)",
            "model": raw.get("model", s.perplexity_model or "perplexity-default"), "answer_text": "\n".join(text),
            "citations": dedupe(cits), "web_search_used": bool(cits), "actual_cost_usd": cost}, raw


def groq_chat(question: str, market: str, s) -> tuple[dict, dict]:
    if not s.groq_model:
        raise EngineError("GROQ_MODEL is not set: run 'python -m visibility models groq' and put one in .env", False)
    raw = http_json("POST", "https://api.groq.com/openai/v1/chat/completions", s,
                    headers={"Authorization": f"Bearer {s.groq_key}"},
                    json={"model": s.groq_model, "max_tokens": s.groq_max_tokens,
                          "messages": [{"role": "user", "content": question}]})
    choice = (raw.get("choices") or [{}])[0]
    text = (choice.get("message") or {}).get("content", "")
    return {"location_setting": f"none (no web access; model knowledge only; max_tokens={s.groq_max_tokens})",
            "model": raw.get("model", s.groq_model), "answer_text": text, "citations": [], "web_search_used": False,
            "truncated": choice.get("finish_reason") == "length"}, raw


def claude_search(question: str, market: str, s) -> tuple[dict, dict]:
    """Anthropic Messages API + server web search tool. Cited sources come from text-block citations;
    pages the search returned are kept as 'consulted' (stored in the raw file)."""
    m = MARKETS[market]
    raw = http_json("POST", "https://api.anthropic.com/v1/messages", s,
                    headers={"x-api-key": s.anthropic_key, "anthropic-version": "2023-06-01"},
                    json={"model": s.anthropic_model, "max_tokens": 1500,
                          "messages": [{"role": "user", "content": question}],
                          "tools": [{"type": s.anthropic_search_tool, "name": "web_search", "max_uses": 3,
                                     "user_location": {"type": "approximate", "country": m["country"]}}],
                          **({"tool_choice": {"type": "any"}} if s.anthropic_force_search else {})})
    text, cits, consulted = [], [], []
    for b in raw.get("content", []) or []:
        if b.get("type") == "text":
            text.append(b.get("text", ""))
            for c in b.get("citations", []) or []:
                if c.get("url"):
                    cits.append(_cit(c["url"], c.get("title", "")))
        elif b.get("type") == "web_search_tool_result" and isinstance(b.get("content"), list):
            consulted += [_cit(r.get("url", ""), r.get("title", "")) for r in b["content"] if r.get("url")]
    used = any(b.get("type") == "server_tool_use" for b in raw.get("content", []) or [])
    return {"location_setting": f"user_location.country={m['country']}"
                                + (", tool_choice=any (search required)" if s.anthropic_force_search else ""),
            "model": raw.get("model", s.anthropic_model),
            "answer_text": "".join(text), "citations": dedupe(cits or consulted),
            "sources_consulted": dedupe(consulted), "web_search_used": used}, raw


def list_models(engine: str, s) -> list[str]:
    if engine == "gemini":
        raw = http_json("GET", "https://generativelanguage.googleapis.com/v1beta/models", s,
                        headers={"x-goog-api-key": s.gemini_key}, params={"pageSize": 200})
        return [m["name"].removeprefix("models/") for m in raw.get("models", [])
                if "generateContent" in m.get("supportedGenerationMethods", [])]
    if engine == "groq":
        raw = http_json("GET", "https://api.groq.com/openai/v1/models", s, headers={"Authorization": f"Bearer {s.groq_key}"})
        return sorted(m["id"] for m in raw.get("data", []))
    if engine == "claude":
        raw = http_json("GET", "https://api.anthropic.com/v1/models", s,
                        headers={"x-api-key": s.anthropic_key, "anthropic-version": "2023-06-01"}, params={"limit": 100})
        return [m["id"] for m in raw.get("data", [])]
    if engine == "openai":
        raw = http_json("GET", "https://api.openai.com/v1/models", s, headers={"Authorization": f"Bearer {s.openai_key}"})
        return sorted(m["id"] for m in raw.get("data", []))
    raise SystemExit(f"model listing not supported for {engine}")


# --------------------------------------------------------------------------- mock (tests)
def mock_engine(question: str, market: str, s) -> tuple[dict, dict]:
    h = int(hashlib.sha256(f"{question}|{market}".encode()).hexdigest(), 16)
    mention = h % 10 == 0
    text = (f"For '{question}', popular tools include OpusClip and Descript"
            + (", and IncuBrix (incubrix.com) can repurpose long videos." if mention else ".")
            + (" CapCut is a free option." if h % 3 == 0 else ""))
    cits = [_cit("https://www.opus.pro/tools/ai-podcast-clip-generator", "OpusClip")]
    if mention:
        cits.append(_cit("https://incubrix.com/", "IncuBrix"))
    organic = [{"position": i + 1, "title": t, **_cit(u)} for i, (t, u) in enumerate([
        ("OpusClip", "https://www.opus.pro/x"), ("Descript", "https://www.descript.com/y"),
        ("IncuBrix", "https://www.incubrix.com/") if mention else ("VEED", "https://www.veed.io/z")])]
    out = {"location_setting": f"mock market={market}", "model": "mock-1", "answer_text": text, "citations": cits,
           "organic": organic, "answer_box": {"present": h % 4 == 0, **_cit("https://www.descript.com/a")},
           "aio": {"present": h % 2 == 0, "text": text, "sources": cits}, "paa": [f"{question} free?"],
           "web_search_used": True}
    return out, {"mock": True, "hash": h % 1000}


ENGINES = {
    "google": google_serper,
    "aio": google_aio,
    "openai": openai_search,
    "gemini": gemini_search,
    "perplexity": perplexity_search,
    "groq": groq_chat,
    "claude": claude_search,
    "mock": mock_engine,
}

ENGINE_LABELS = {
    "google": "Google Search (organic, via Serper)",
    "aio": "Google AI Overview (via SerpApi)",
    "openai": "ChatGPT-family model with web search (OpenAI API)",
    "gemini": "Gemini (Gemini API; web search only if grounding is enabled)",
    "perplexity": "Perplexity (API, live web)",
    "groq": "Open model via Groq (no web access)",
    "claude": "Claude with web search (Anthropic API)",
    "mock": "Mock engine (tests)",
}
ASSISTANTS = {"openai", "gemini", "perplexity", "groq", "claude", "mock"}


def dedupe(cits: list[dict]) -> list[dict]:
    seen, out = set(), []
    for c in cits:
        if c["url"] and c["url"] not in seen:
            seen.add(c["url"])
            out.append(c)
    return out
