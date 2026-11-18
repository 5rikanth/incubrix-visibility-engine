"""Citation targets: the specific third-party pages that Google, AI Overviews and AI assistants already rely on.

  python -m visibility targets --run-id day1 [--also day2] [--top 60]

Reads the stored raw answers of a run, collects every cited URL (Google organic top 10, AI Overview sources,
OpenAI and Claude citations), removes tracking parameters, and ranks pages by how many different engines and
questions cite them. Competitors' own pages and IncuBrix are listed separately; platform help pages and
encyclopedias are marked "not earnable" because nobody can pitch them.
Output: reports/<run>/citation_targets.csv (one row per page, with the question ids and engines as evidence).
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from .config import BRAND, COMPETITORS

COMPETITOR_DOMAINS = {d for _, (_, ds) in COMPETITORS.items() for d in ds}
NOT_EARNABLE = ("support.google.com", "blog.youtube", "youtube.com/howyoutubeworks", "wikipedia.org",
                "help.instagram.com", "ads.tiktok.com", "support.tiktok.com", "newsroom.tiktok.com",
                "creators.facebook.com", "help.x.com", "linkedin.com/help", "developers.google.com",
                "about.fb.com", "apps.apple.com", "play.google.com")
DIRECTORIES = ("g2.com", "capterra.com", "producthunt.com", "alternativeto.net", "trustradius.com",
               "getapp.com", "softwareadvice.com", "theresanaiforthat.com", "futurepedia.io", "saasworthy.com",
               "toolify.ai", "aitoolsdirectory", "there's an ai")
COMMUNITY = ("reddit.com", "quora.com", "community.", "forum", "discord.", "facebook.com/groups", "indiehackers.com",
             "news.ycombinator.com", "stackexchange.com")
VIDEO = ("youtube.com/watch", "youtube.com/shorts", "youtu.be", "vimeo.com", "tiktok.com/@")
TRACKING = re.compile(r"^(utm_|fbclid|gclid|srsltid|ref$|ref_src)")


def clean(url: str) -> str:
    u = urlparse(url.strip())
    q = [(k, v) for k, v in parse_qsl(u.query, keep_blank_values=True) if not TRACKING.match(k)]
    host = u.netloc.lower().removeprefix("www.")
    return urlunparse((u.scheme or "https", host, u.path.rstrip("/") or "/", "", urlencode(q), ""))


def page_type(url: str, title: str) -> str:
    low, t = url.lower(), (title or "").lower()
    host = urlparse(low).netloc
    if any(x in low for x in VIDEO):
        return "video"
    if any(x in low for x in COMMUNITY):
        return "community thread"
    if any(x in host for x in DIRECTORIES):
        return "directory / review site"
    if re.search(r"\b(best|top \d+|\d+ best|alternatives?|vs\.?|versus|compared|comparison|review)\b", t + " " + low):
        return "list / comparison article"
    if any(x in low for x in ("/blog", "/guide", "/learn", "/resources", "/academy", "/article", "/news")):
        return "how-to / article"
    return "page"


def owner(url: str) -> str:
    host = urlparse(url).netloc
    if any(host == d or host.endswith("." + d) for d in BRAND["domains"]):
        return "incubrix"
    if any(host == d or host.endswith("." + d) for d in COMPETITOR_DOMAINS):
        return "competitor"
    if any(x in url for x in NOT_EARNABLE):
        return "platform / reference"
    return "third-party"


def cited_urls(raw: dict, engine: str) -> list[tuple[str, str]]:
    """(url, title) pairs an engine relied on, from the normalised part of a stored raw answer."""
    n = raw.get("normalised", {}) or {}
    out = []
    if engine == "google":
        titles = {o.get("link"): o.get("title", "") for o in (raw.get("response", {}) or {}).get("organic", [])}
        out = [(o["url"], titles.get(o["url"], o.get("title", ""))) for o in n.get("organic", [])[:10] if o.get("url")]
    elif engine == "aio":
        out = [(s["url"], s.get("title", "")) for s in (n.get("aio") or {}).get("sources", []) if s.get("url")]
    else:
        out = [(c["url"], c.get("title", "")) for c in n.get("citations", []) if c.get("url")]
    return [(u, t) for u, t in out if "google.com/goto" not in u and u.startswith("http")]


def build_targets(store, data_dir: Path, run_ids: list[str], out_dir: Path, top: int = 60) -> Path:
    pages: dict[str, dict] = defaultdict(lambda: {"titles": set(), "engines": set(), "questions": set(),
                                                  "markets": set(), "examples": []})
    qtext = {}
    for run_id in run_ids:
        for r in store.rows(run_id):
            if r["status"] != "ok" or not r.get("raw_path"):
                continue
            p = data_dir / r["raw_path"]
            if not p.exists():
                continue
            raw = json.loads(p.read_text(encoding="utf-8"))
            qtext[r["question_id"]] = r["question"]
            for url, title in cited_urls(raw, r["engine"]):
                c = clean(url)
                d = pages[c]
                if title:
                    d["titles"].add(title.strip())
                d["engines"].add(r["engine"])
                d["questions"].add(r["question_id"])
                d["markets"].add(f"{r['engine']}:{r['market']}")
                if len(d["examples"]) < 3:
                    d["examples"].append(f"{run_id}/{r['engine']}/{r['market']}/{r['question_id']}")
    rows = []
    for url, d in pages.items():
        title = sorted(d["titles"], key=len)[-1] if d["titles"] else ""
        rows.append({"url": url, "domain": urlparse(url).netloc, "title": title, "owner": owner(url),
                     "page_type": page_type(url, title), "engines": len(d["engines"]),
                     "engine_list": ";".join(sorted(d["engines"])), "questions": len(d["questions"]),
                     "question_ids": ";".join(sorted(d["questions"])),
                     "example_question": qtext.get(sorted(d["questions"])[0], ""),
                     "evidence": ";".join(d["examples"])})
    # rank: pages several engines agree on first, then by how many questions they answer
    rows.sort(key=lambda x: (-x["engines"], -x["questions"], x["url"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "citation_targets.csv"
    keys = ["rank", "url", "domain", "title", "owner", "page_type", "engines", "engine_list", "questions",
            "question_ids", "example_question", "evidence"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for i, r in enumerate([x for x in rows if x["owner"] == "third-party"][:top], 1):
            w.writerow({"rank": i, **r})
    with open(out_dir / "cited_pages_all.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys[1:])
        w.writeheader()
        w.writerows(rows)
    return path


def check_pages(csv_path: Path, data_dir: Path, url_col: str = "title_or_page_url") -> Path:
    """Fetch each target page once (polite, robots.txt respected) and record whether it already mentions
    IncuBrix and which competitors it names. Raw HTML is kept as evidence."""
    import hashlib
    import time
    from datetime import datetime, timezone
    from urllib.robotparser import RobotFileParser

    import httpx

    from .scoring import find_competitors

    ua = "IncuBrixVisibilityAudit/1.0 (citation-plan check; respects robots.txt)"
    raw_dir = data_dir / "raw" / "target_pages"
    raw_dir.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    out, robots = [], {}
    with httpx.Client(headers={"User-Agent": ua}, timeout=30, follow_redirects=True) as c:
        for r in rows:
            url = r[url_col]
            host = urlparse(url).netloc
            if host not in robots:
                rp = RobotFileParser()
                try:
                    rp.parse(c.get(f"https://{host}/robots.txt").text.splitlines())
                except httpx.HTTPError:
                    rp.parse([])
                robots[host] = rp
            rec = {"item_id": r.get("item_id", ""), "url": url,
                   "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            if not robots[host].can_fetch(ua, url):
                rec.update(status="skipped: robots.txt disallows")
            else:
                try:
                    resp = c.get(url)
                    text = resp.text
                    name = hashlib.sha256(url.encode()).hexdigest()[:12] + ".html"
                    (raw_dir / name).write_text(text, encoding="utf-8")
                    low = text.lower()
                    rec.update(status=resp.status_code, mentions_incubrix="incubrix" in low,
                               competitors_named=";".join(find_competitors(text)), raw=f"raw/target_pages/{name}")
                except httpx.HTTPError as exc:
                    rec.update(status=f"error: {type(exc).__name__}")
            out.append(rec)
            print(f"  {rec['item_id']} {rec['status']} incubrix={rec.get('mentions_incubrix')} {url[:70]}")
            time.sleep(1)
    path = csv_path.with_name(csv_path.stem + "_page_check.csv")
    keys = ["item_id", "url", "checked_at", "status", "mentions_incubrix", "competitors_named", "raw"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    return path
