"""Technical SEO / AEO / GEO audit of a website, with every raw response saved as evidence.

  python -m visibility audit [--site https://incubrix.com] [--max-pages 40] [--no-psi]

What it checks (each finding names the URL, the evidence file and pass/warn/fail):
  site     robots.txt (and rules for AI crawlers), sitemaps, llms.txt, http->https and www redirects,
           soft 404s, favicon
  pages    status, redirects, title, meta description, canonical, robots meta / X-Robots-Tag, viewport, lang,
           H1s, Open Graph / Twitter tags, hreflang, JSON-LD (parsed, @types), internal links, images without alt,
           how much text is in the HTML before JavaScript runs (what AI crawlers that do not run JS can read)
  speed    Google PageSpeed Insights (Lighthouse lab data + Chrome UX field data when Google has it), mobile and
           desktop. Uses PSI_API_KEY if set, otherwise the keyless quota.

Pages are fetched politely (1 request per second, robots.txt respected, identifying user agent).
Outputs: data/audit/<date>/raw/... (bodies, headers, PSI JSON) and reports/audit-<date>/audit.md + findings.csv.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import time
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx

UA = "IncuBrixVisibilityAudit/1.0 (assessment site audit; respects robots.txt)"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot",
           "Google-Extended", "Googlebot", "Bingbot", "CCBot", "Applebot-Extended"]
SM_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


# --------------------------------------------------------------------------- HTML parsing
class PageParser(HTMLParser):
    """Collects the SEO-relevant parts of one HTML page with the standard library only."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.lang = None, None
        self.meta: dict[str, list[str]] = {}
        self.links: list[dict] = []          # <link rel=...>
        self.anchors: list[str] = []
        self.headings: list[tuple[str, str]] = []
        self.images: list[dict] = []
        self.jsonld: list[str] = []
        self.text_chars = 0
        self.script_bytes = 0
        self._stack: list[str] = []
        self._buf: list[str] = []
        self._capture: str | None = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        self._stack.append(tag)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.meta.setdefault(key, []).append(a.get("content", ""))
        elif tag == "link":
            self.links.append(a)
        elif tag == "a" and a.get("href"):
            self.anchors.append(a["href"])
        elif tag == "img":
            self.images.append(a)
        elif tag == "script":
            self._capture = "jsonld" if "ld+json" in a.get("type", "").lower() else "script"
            self._buf = []
        elif tag in ("title", "h1", "h2", "h3"):
            self._capture, self._buf = tag, []

    def handle_endtag(self, tag):
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()
        if tag == "script":
            body = "".join(self._buf)
            if self._capture == "jsonld":
                self.jsonld.append(body.strip())
            else:
                self.script_bytes += len(body)
            self._capture = None
        elif tag in ("title", "h1", "h2", "h3") and self._capture == tag:
            text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if tag == "title":
                self.title = text
            else:
                self.headings.append((tag, text))
            self._capture = None

    def handle_data(self, data):
        if self._capture:
            self._buf.append(data)
        if self._capture not in ("script", "jsonld") and "style" not in self._stack[-1:]:
            self.text_chars += len(data.strip())


def parse_jsonld(blocks: list[str]) -> tuple[list[dict], list[str]]:
    items, errors = [], []
    for b in blocks:
        try:
            d = json.loads(b)
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON-LD: {exc}")
            continue
        for x in (d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []):
            if isinstance(x, dict):
                items.append(x)
    return items, errors


# --------------------------------------------------------------------------- fetching
class Fetcher:
    def __init__(self, out: Path, delay: float = 1.0):
        self.raw = out / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.c = httpx.Client(headers={"User-Agent": UA, "Accept-Language": "en"}, timeout=30, follow_redirects=False)
        self.delay, self._last = delay, 0.0
        self.log: list[dict] = []

    def get(self, url: str, follow=True, max_hops=6) -> dict:
        hops, cur = [], url
        for _ in range(max_hops):
            wait = self.delay - (time.time() - self._last)
            if wait > 0:
                time.sleep(wait)
            t0 = time.time()
            try:
                r = self.c.get(cur)
            except httpx.HTTPError as exc:
                rec = {"url": url, "final_url": cur, "status": None, "error": f"{type(exc).__name__}: {exc}",
                       "hops": hops}
                self.log.append(rec)
                return rec
            finally:
                self._last = time.time()
            hops.append({"url": cur, "status": r.status_code, "location": r.headers.get("location")})
            if follow and r.is_redirect and r.headers.get("location"):
                cur = urljoin(cur, r.headers["location"])
                continue
            break
        name = hashlib.sha256(url.encode()).hexdigest()[:12]
        body = r.content
        (self.raw / f"{name}.body").write_bytes(body)
        rec = {"url": url, "final_url": cur, "status": r.status_code, "hops": hops,
               "elapsed_ms": round((time.time() - t0) * 1000), "bytes": len(body),
               "headers": {k.lower(): v for k, v in r.headers.items()},
               "body_file": f"raw/{name}.body", "sha256": hashlib.sha256(body).hexdigest(),
               "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        (self.raw / f"{name}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        rec["text"] = body.decode(r.encoding or "utf-8", errors="replace")
        self.log.append({k: v for k, v in rec.items() if k != "text"})
        return rec


# --------------------------------------------------------------------------- checks
class Findings:
    def __init__(self):
        self.rows: list[dict] = []

    def add(self, area, check, result, url, detail, evidence=""):
        self.rows.append({"area": area, "check": check, "result": result, "url": url,
                          "detail": detail, "evidence": evidence})


def check_robots(f: Fetcher, site: str, F: Findings) -> tuple[RobotFileParser, list[str]]:
    rec = f.get(urljoin(site, "/robots.txt"))
    rp = RobotFileParser()
    sitemaps = []
    if rec.get("status") == 200 and "text" in rec.get("headers", {}).get("content-type", "text"):
        rp.parse(rec["text"].splitlines())
        sitemaps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", rec["text"])
        F.add("site", "robots.txt present", "pass", rec["final_url"], f"{len(rec['text'].splitlines())} lines; "
              f"{len(sitemaps)} Sitemap line(s)", rec["body_file"])
        blocked = [b for b in AI_BOTS if not rp.can_fetch(b, site + "/")]
        F.add("site", "AI and search crawlers allowed on /", "pass" if not blocked else "warn", rec["final_url"],
              "all of " + ", ".join(AI_BOTS) + " may fetch /" if not blocked else "blocked: " + ", ".join(blocked),
              rec["body_file"])
        if not sitemaps:
            F.add("site", "robots.txt names the sitemap", "warn", rec["final_url"], "no Sitemap: line",
                  rec["body_file"])
    else:
        rp.parse([])
        F.add("site", "robots.txt present", "fail", rec.get("final_url", ""),
              f"HTTP {rec.get('status')} {rec.get('headers', {}).get('content-type', '')}", rec.get("body_file", ""))
    return rp, sitemaps


def read_sitemaps(f: Fetcher, site: str, declared: list[str], F: Findings, limit=500) -> list[str]:
    queue = declared or [urljoin(site, "/sitemap.xml")]
    seen, urls = set(), []
    while queue and len(seen) < 20:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        rec = f.get(sm)
        if rec.get("status") != 200:
            F.add("site", "sitemap reachable", "fail", sm, f"HTTP {rec.get('status')}", rec.get("body_file", ""))
            continue
        try:
            root = ET.fromstring(rec["text"].encode())
        except ET.ParseError as exc:
            F.add("site", "sitemap is valid XML", "fail", sm, str(exc), rec["body_file"])
            continue
        if root.tag == SM_NS + "sitemapindex":
            queue += [e.text.strip() for e in root.iter(SM_NS + "loc") if e.text]
            continue
        locs = [(u.findtext(SM_NS + "loc") or "").strip() for u in root.iter(SM_NS + "url")]
        lastmods = [u.findtext(SM_NS + "lastmod") for u in root.iter(SM_NS + "url")]
        off = [u for u in locs if urlparse(u).netloc and urlparse(u).netloc != urlparse(site).netloc]
        F.add("site", "sitemap is valid XML", "pass", sm, f"{len(locs)} URLs; lastmod on "
              f"{sum(1 for x in lastmods if x)}/{len(locs)}" + (f"; {len(off)} URLs on another host" if off else ""),
              rec["body_file"])
        urls += locs
    return urls[:limit]


def check_llms(f: Fetcher, site: str, F: Findings) -> None:
    for path in ("/llms.txt", "/llms-full.txt"):
        rec = f.get(urljoin(site, path))
        ctype = rec.get("headers", {}).get("content-type", "")
        ok = rec.get("status") == 200 and "html" not in ctype
        F.add("site", f"{path} present", "pass" if ok else ("warn" if path == "/llms-full.txt" else "fail"),
              rec.get("final_url", ""), f"HTTP {rec.get('status')} {ctype}"
              + (" (an HTML page was returned instead: soft 404)" if rec.get("status") == 200 and not ok else ""),
              rec.get("body_file", ""))


def check_hosts(f: Fetcher, site: str, F: Findings) -> None:
    host = urlparse(site).netloc
    bare = host[4:] if host.startswith("www.") else host
    variants = {f"http://{bare}/", f"http://www.{bare}/", f"https://{bare}/", f"https://www.{bare}/"}
    finals = {}
    for v in sorted(variants):
        rec = f.get(v)
        finals[v] = (rec.get("final_url"), rec.get("status"), len(rec.get("hops", [])))
    targets = {fu for fu, st, _ in finals.values() if st == 200}
    F.add("site", "one canonical host (http/https, www/non-www)", "pass" if len(targets) == 1 else "warn", site,
          "; ".join(f"{k} -> {v[0]} ({v[1]}, {v[2]} hop)" for k, v in finals.items()))
    probe = urljoin(site, f"/this-page-should-not-exist-{uuid.uuid4().hex[:8]}")
    rec = f.get(probe)
    st = rec.get("status")
    F.add("site", "unknown URLs return 404", "pass" if st == 404 else "fail", probe,
          f"HTTP {st}" + (" (soft 404: search engines may index error pages)" if st == 200 else ""),
          rec.get("body_file", ""))


def check_page(rec: dict, site: str, F: Findings) -> dict:
    url, ev = rec["url"], rec.get("body_file", "")
    out = {"url": url, "status": rec.get("status"), "final_url": rec.get("final_url")}
    if rec.get("status") != 200:
        F.add("page", "page returns 200", "fail", url, f"HTTP {rec.get('status')} {rec.get('error', '')}", ev)
        return out
    if len(rec.get("hops", [])) > 1:
        F.add("page", "no redirect for listed URL", "warn", url, f"redirects to {rec['final_url']}", ev)
    p = PageParser()
    p.feed(rec["text"])
    m = lambda k: (p.meta.get(k) or [None])[0]  # noqa: E731
    canon = [l.get("href") for l in p.links if "canonical" in l.get("rel", "").lower()]
    hreflang = [l.get("hreflang") for l in p.links if l.get("hreflang")]
    items, errs = parse_jsonld(p.jsonld)
    types = sorted({t for i in items for t in (i.get("@type") if isinstance(i.get("@type"), list)
                                               else [i.get("@type")]) if t})
    h1 = [t for h, t in p.headings if h == "h1"]
    host = urlparse(site).netloc.replace("www.", "")
    internal = {urljoin(url, a).split("#")[0] for a in p.anchors
                if urlparse(urljoin(url, a)).netloc.replace("www.", "") == host}
    no_alt = [i.get("src", "")[:80] for i in p.images if "alt" not in i]
    robots_meta = (m("robots") or "") + " " + rec["headers"].get("x-robots-tag", "")
    out.update(title=p.title, title_len=len(p.title or ""), description=m("description"),
               description_len=len(m("description") or ""), canonical=canon, robots=robots_meta.strip(),
               viewport=m("viewport"), lang=p.lang, h1=h1, h2=[t for h, t in p.headings if h == "h2"][:20],
               og={k: v[0] for k, v in p.meta.items() if k.startswith(("og:", "twitter:"))}, hreflang=hreflang,
               jsonld_types=types, jsonld_errors=errs, internal_links=len(internal), images=len(p.images),
               images_without_alt=len(no_alt), text_chars=p.text_chars, script_bytes=p.script_bytes,
               bytes=rec.get("bytes"), elapsed_ms=rec.get("elapsed_ms"),
               cache_control=rec["headers"].get("cache-control"), content_encoding=rec["headers"].get("content-encoding"))

    def add(check, ok, detail, warn=False):
        F.add("page", check, "pass" if ok else ("warn" if warn else "fail"), url, detail, ev)

    add("title present, 15-60 characters", p.title and 15 <= len(p.title) <= 60,
        f"{len(p.title or '')} chars: {p.title!r}", warn=bool(p.title))
    d = m("description")
    add("meta description 70-160 characters", d and 70 <= len(d) <= 160, f"{len(d or '')} chars: {d!r}", warn=bool(d))
    add("canonical link", len(canon) == 1, f"{canon}" if canon else "none")
    add("not blocked by noindex", "noindex" not in robots_meta.lower(), robots_meta.strip() or "no robots meta")
    add("mobile viewport", bool(m("viewport")), m("viewport") or "missing")
    add("html lang", bool(p.lang), p.lang or "missing", warn=True)
    add("exactly one H1", len(h1) == 1, f"{len(h1)} H1: {h1[:3]}", warn=len(h1) > 1)
    add("Open Graph title/description/image", all(k in p.meta for k in ("og:title", "og:description", "og:image")),
        "has " + ", ".join(sorted(k for k in p.meta if k.startswith("og:"))) or "none", warn=True)
    add("structured data (JSON-LD)", bool(items) and not errs, f"types: {types or 'none'}" +
        (f"; errors: {errs}" if errs else ""), warn=not errs)
    add("images have alt text", not no_alt, f"{len(no_alt)} of {len(p.images)} images without alt"
        + (f", e.g. {no_alt[:3]}" if no_alt else ""), warn=True)
    add("content readable without JavaScript", p.text_chars >= 500, f"{p.text_chars} characters of text in the raw "
        f"HTML; {p.script_bytes} bytes of inline script", warn=p.text_chars >= 150)
    add("compressed response", bool(rec["headers"].get("content-encoding")),
        rec["headers"].get("content-encoding") or "no Content-Encoding", warn=True)
    return out


def pagespeed(url: str, strategy: str, out: Path, key: str = "") -> dict:
    params = {"url": url, "strategy": strategy, "category": ["performance", "seo", "accessibility", "best-practices"]}
    if key:
        params["key"] = key
    try:
        r = httpx.get("https://www.googleapis.com/pagespeedonline/v5/runPagespeed", params=params, timeout=180)
    except httpx.HTTPError as exc:
        return {"url": url, "strategy": strategy, "error": f"{type(exc).__name__}: {exc}"}
    name = f"psi_{strategy}_{hashlib.sha256(url.encode()).hexdigest()[:10]}.json"
    (out / "raw" / name).write_text(r.text, encoding="utf-8")
    if r.status_code != 200:
        return {"url": url, "strategy": strategy, "error": f"HTTP {r.status_code}: {r.text[:200]}",
                "evidence": f"raw/{name}"}
    d = r.json()
    lh = d.get("lighthouseResult", {})
    cats = {k: round(v.get("score", 0) * 100) for k, v in lh.get("categories", {}).items() if v.get("score") is not None}
    a = lh.get("audits", {})
    lab = {k: a.get(k, {}).get("displayValue") for k in ("first-contentful-paint", "largest-contentful-paint",
                                                         "total-blocking-time", "cumulative-layout-shift",
                                                         "speed-index")}
    field = {k: v.get("percentile") for k, v in d.get("loadingExperience", {}).get("metrics", {}).items()}
    opps = sorted(((v.get("details", {}).get("overallSavingsMs") or 0, k, v.get("title"))
                   for k, v in a.items() if v.get("details", {}).get("type") == "opportunity"), reverse=True)[:5]
    return {"url": url, "strategy": strategy, "scores": cats, "lab": lab, "field": field or None,
            "top_opportunities": [{"audit": k, "title": t, "savings_ms": round(s)} for s, k, t in opps if s],
            "evidence": f"raw/{name}", "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}


# --------------------------------------------------------------------------- driver
def run_audit(site: str, data_dir: Path, report_dir: Path, max_pages=40, psi=True, psi_key="") -> Path:
    site = site.rstrip("/")
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = data_dir / "audit" / day
    f, F = Fetcher(out), Findings()
    rp, declared = check_robots(f, site, F)
    sm_urls = read_sitemaps(f, site, declared, F)
    check_llms(f, site, F)
    check_hosts(f, site, F)

    pages = [site + "/", site + "/pricing"] + [u for u in sm_urls if u.rstrip("/") not in (site, site + "/pricing")]
    pages = list(dict.fromkeys(pages))[:max_pages]
    page_data = []
    for u in pages:
        if not rp.can_fetch(UA, u):
            F.add("page", "allowed by robots.txt", "warn", u, "skipped: disallowed for this audit's user agent")
            continue
        page_data.append(check_page(f.get(u), site, F))
        print(f"  page {len(page_data)}/{len(pages)} {u}")
    if sm_urls:
        missing = [p["url"] for p in page_data if p.get("status") == 200 and p["url"] not in sm_urls
                   and p["url"].rstrip("/") + "/" not in sm_urls and p["url"].rstrip("/") not in sm_urls]
        if missing:
            F.add("site", "key pages listed in the sitemap", "warn", site, f"not in sitemap: {missing}")

    speed = []
    if psi:
        for u in pages[:2]:
            for strat in ("mobile", "desktop"):
                print(f"  PageSpeed {strat} {u}")
                res = pagespeed(u, strat, out, psi_key)
                speed.append(res)
                if "error" in res:
                    F.add("speed", f"PageSpeed {strat}", "warn", u, res["error"], res.get("evidence", ""))
                    continue
                perf = res["scores"].get("performance")
                F.add("speed", f"PageSpeed {strat} performance >= 90", "pass" if perf and perf >= 90 else
                      ("warn" if perf and perf >= 50 else "fail"), u,
                      f"scores {res['scores']}; lab {res['lab']}; field {res['field']}", res["evidence"])

    (out / "pages.json").write_text(json.dumps(page_data, indent=1), encoding="utf-8")
    (out / "speed.json").write_text(json.dumps(speed, indent=1), encoding="utf-8")
    (out / "fetch_log.json").write_text(json.dumps(f.log, indent=1), encoding="utf-8")
    rd = report_dir / f"audit-{day}"
    rd.mkdir(parents=True, exist_ok=True)
    with open(rd / "findings.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["area", "check", "result", "url", "detail", "evidence"])
        w.writeheader()
        w.writerows(F.rows)
    write_markdown(rd / "audit.md", site, day, F.rows, page_data, speed, out)
    return rd


def write_markdown(path: Path, site, day, rows, pages, speed, out: Path) -> None:
    n = {k: sum(r["result"] == k for r in rows) for k in ("pass", "warn", "fail")}
    L = [f"# Site audit: {site}", "",
         f"Run {day} (UTC) by `python -m visibility audit`. Raw responses: `{out.as_posix()}/raw/`. "
         f"{len(pages)} pages checked. Results: {n['fail']} fail, {n['warn']} warn, {n['pass']} pass.", "",
         "## Failures and warnings", "", "| Area | Check | Result | URL | Detail | Evidence |", "|---|---|---|---|---|---|"]
    for r in rows:
        if r["result"] != "pass":
            L.append(f"| {r['area']} | {r['check']} | **{r['result']}** | {r['url']} | "
                     f"{str(r['detail']).replace('|', '/')[:300]} | {r['evidence']} |")
    L += ["", "## Pages", "", "| URL | Status | Title (chars) | Description (chars) | Canonical | H1 | JSON-LD types | "
          "Text chars in HTML | Internal links |", "|---|---|---|---|---|---|---|---|---|"]
    for p in pages:
        L.append(f"| {p['url']} | {p.get('status')} | {p.get('title_len', '')} | {p.get('description_len', '')} | "
                 f"{'yes' if p.get('canonical') else 'no'} | {len(p.get('h1', []))} | "
                 f"{', '.join(p.get('jsonld_types', [])) or '-'} | {p.get('text_chars', '')} | "
                 f"{p.get('internal_links', '')} |")
    if speed:
        L += ["", "## Speed (Google PageSpeed Insights)", "", "| URL | Device | Scores | LCP | CLS | TBT | Field data |",
              "|---|---|---|---|---|---|---|"]
        for s in speed:
            if "error" in s:
                L.append(f"| {s['url']} | {s['strategy']} | error: {s['error'][:80]} | | | | |")
                continue
            L.append(f"| {s['url']} | {s['strategy']} | {s['scores']} | {s['lab']['largest-contentful-paint']} | "
                     f"{s['lab']['cumulative-layout-shift']} | {s['lab']['total-blocking-time']} | "
                     f"{'yes' if s['field'] else 'not enough Chrome users'} |")
    L += ["", "## All checks", "", "| Area | Check | Result | URL | Detail |", "|---|---|---|---|---|"]
    L += [f"| {r['area']} | {r['check']} | {r['result']} | {r['url']} | {str(r['detail']).replace('|', '/')[:200]} |"
          for r in rows]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
