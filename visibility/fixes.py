"""Check and validate the technical fixes in output/fixes/fixes.json.

  python -m visibility fixes [--audit data/audit/2026-11-18] [--no-w3c]

For each fix:
  1. Evidence: confirms the problem really exists in the saved audit responses (a pattern present or absent in the
     page's raw HTML, an HTTP status, or a link count), so every fix points to a file anyone can open.
  2. Validation of the fix itself:
       llms     llmstxt.org structure: H1 title, "> " summary, "## " sections of "- [name](https://...)" links
       jsonld   parses; @types have the properties Google and schema.org expect; FAQ text matches the live page
       sitemap  valid XML in the sitemaps.org namespace, absolute https URLs on one host, W3C dates, no duplicates
       html     the snippet, wrapped in a minimal HTML document, passes the W3C Nu HTML Checker (no errors)
     JSON-LD snippets are also wrapped and sent to the W3C checker.
Outputs: output/fixes/validation.md, output/fixes/fixes.csv (workbook columns) and the raw W3C responses in
output/fixes/validation/. Paste the three JSON-LD files into Google's Rich Results Test / validator.schema.org for
screenshots as extra proof.
"""
from __future__ import annotations

import csv
import html as htmlmod
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import httpx

W3C = "https://validator.w3.org/nu/?out=json"
UA = "IncuBrixVisibilityAudit/1.0 (fix validation)"
EXPECT = {
    "Organization": ["name", "url", "logo"],
    "WebSite": ["name", "url"],
    "SoftwareApplication": ["name", "offers", "applicationCategory"],
    "FAQPage": ["mainEntity"],
}


def load_audit(audit_dir: Path) -> dict[str, dict]:
    log = json.loads((audit_dir / "fetch_log.json").read_text(encoding="utf-8"))
    pages = {p["url"]: p for p in json.loads((audit_dir / "pages.json").read_text(encoding="utf-8"))}
    out = {}
    for r in log:
        r = dict(r)
        if r.get("body_file"):
            r["body"] = (audit_dir / r["body_file"]).read_text(encoding="utf-8", errors="replace")
        r["page"] = pages.get(r["url"], {})
        out[r["url"]] = r
    return out


def check_evidence(fix: dict, audit: dict, audit_dir: Path) -> tuple[bool, str]:
    ev = fix["evidence_check"]
    rec = audit.get(ev["url"])
    if rec is None:
        return False, f"{ev['url']} not in the audit"
    where = f"{audit_dir.as_posix()}/{rec.get('body_file', '')}"
    if "status" in ev:
        return rec.get("status") == ev["status"], f"HTTP {rec.get('status')} (expected {ev['status']}); {where}"
    if "internal_links_max" in ev:
        n = rec["page"].get("internal_links")
        return n is not None and n <= ev["internal_links_max"], f"{n} internal links; {where}"
    hits = re.findall(ev["pattern"], rec.get("body", ""))
    ok = bool(hits) if ev["expect"] == "present" else not hits
    return ok, f"pattern {ev['pattern']!r} {'found ' + str(len(hits)) + 'x' if hits else 'not found'}; {where}"


def validate_llms(text: str) -> list[str]:
    errs, lines = [], text.splitlines()
    if not lines or not lines[0].startswith("# "):
        errs.append("first line must be an H1 ('# Name')")
    if not any(l.startswith("> ") for l in lines[:5]):
        errs.append("missing '> ' summary near the top")
    sections = [l for l in lines if l.startswith("## ")]
    if not sections:
        errs.append("no '## ' sections")
    for l in lines:
        if l.startswith("- ") and not re.match(r"^- \[[^\]]+\]\(https://[^)]+\)(: .+)?$", l):
            errs.append(f"bad link line: {l[:60]}")
    return errs


def extract_jsonld(snippet: str) -> list[dict]:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', snippet, re.S)
    items = []
    for b in blocks:
        d = json.loads(b)
        items += d.get("@graph", [d]) if isinstance(d, dict) else d
    return items


def validate_jsonld(items: list[dict], live_html: str = "") -> list[str]:
    errs = []
    if not items:
        return ["no JSON-LD found"]
    for it in items:
        t = it.get("@type")
        for p in EXPECT.get(t, []):
            if not it.get(p):
                errs.append(f"{t}: missing {p}")
        if t == "SoftwareApplication":
            for o in it.get("offers", []):
                if o.get("price") is None or not o.get("priceCurrency"):
                    errs.append("Offer without price/priceCurrency")
        if t == "FAQPage":
            visible = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", live_html))) if live_html else ""
            for q in it.get("mainEntity", []):
                name, ans = q.get("name", ""), q.get("acceptedAnswer", {}).get("text", "")
                if not name or not ans:
                    errs.append("Question without name or answer")
                elif visible and name not in visible:
                    errs.append(f"question not on the live page: {name[:50]}")
                elif visible and re.sub(r"\s+", " ", ans)[:60].replace(" :", ":") not in visible.replace(" :", ":"):
                    errs.append(f"answer differs from the live page: {name[:50]}")
        if t == "Organization" and not str(it.get("url", "")).startswith("https://"):
            errs.append("Organization url must be absolute https")
    return errs


def validate_sitemap(text: str) -> list[str]:
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    errs = []
    try:
        root = ET.fromstring(text.encode())
    except ET.ParseError as exc:
        return [f"XML error: {exc}"]
    if root.tag != ns + "urlset":
        errs.append("root must be <urlset> in the sitemaps.org namespace")
    locs = [u.findtext(ns + "loc") or "" for u in root.iter(ns + "url")]
    hosts = {re.sub(r"^https://([^/]+)/.*$", r"\1", l) for l in locs}
    if any(not l.startswith("https://") for l in locs):
        errs.append("every loc must be an absolute https URL")
    if len(hosts) != 1:
        errs.append(f"URLs on more than one host: {hosts}")
    if len(set(locs)) != len(locs):
        errs.append("duplicate URLs")
    for u in root.iter(ns + "url"):
        lm = u.findtext(ns + "lastmod")
        if not lm or not re.match(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:\d{2}))?$", lm):
            errs.append(f"missing or invalid lastmod for {u.findtext(ns + 'loc')}")
    if len(locs) > 50000:
        errs.append("more than 50,000 URLs")
    return errs


def wrap(snippet: str, how: str, title: str) -> str:
    if how == "document":
        return snippet[snippet.index("<!doctype"):] if "<!doctype" in snippet else snippet
    head = snippet if how == "head" else ""
    body = snippet if how == "body" else "<p>test</p>"
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n{head}\n'
            f"</head>\n<body>\n{body}\n</body>\n</html>\n")


def w3c_check(doc: str, client: httpx.Client) -> tuple[list[str], dict]:
    r = client.post(W3C, content=doc.encode("utf-8"), headers={"Content-Type": "text/html; charset=utf-8"})
    r.raise_for_status()
    data = r.json()
    errs = [f"line {m.get('lastLine')}: {m.get('message')}" for m in data.get("messages", []) if m.get("type") == "error"]
    return errs, data


def run(fix_dir: Path, audit_dir: Path, use_w3c: bool = True) -> Path:
    fixes = json.loads((fix_dir / "fixes.json").read_text(encoding="utf-8"))
    audit = load_audit(audit_dir)
    vdir = fix_dir / "validation"
    vdir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    client = httpx.Client(headers={"User-Agent": UA}, timeout=60) if use_w3c else None
    for f in fixes:
        code = (fix_dir / f["code_file"]).read_text(encoding="utf-8")
        ev_ok, ev_detail = check_evidence(f, audit, audit_dir)
        errs, validators = [], []
        if f["kind"] == "llms":
            errs += validate_llms(code)
            validators.append("llmstxt.org format check (visibility/fixes.py)")
        if f["kind"] == "sitemap":
            errs += validate_sitemap(code)
            validators.append("sitemaps.org protocol check (visibility/fixes.py)")
        if f["kind"] == "jsonld":
            live = audit.get(f["page_url"], {}).get("body", "")
            errs += validate_jsonld(extract_jsonld(code), live if "FAQPage" in code else "")
            validators.append("JSON-LD required-property check" + (" + match against live FAQ text" if "FAQPage" in code else ""))
        if f["kind"] in ("html", "jsonld") and client:
            try:
                w_errs, raw = w3c_check(wrap(code, f["wrap"] if f["kind"] == "html" else "head", f["fix_id"]), client)
                (vdir / f"{f['fix_id']}-w3c.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
                errs += [f"W3C: {e}" for e in w_errs]
                validators.append(f"W3C Nu HTML Checker (validation/{f['fix_id']}-w3c.json)")
            except httpx.HTTPError as exc:
                errs.append(f"W3C checker not reachable: {type(exc).__name__}")
            time.sleep(1.5)
        ok = ev_ok and not errs
        rows.append({**f, "evidence_ok": ev_ok, "evidence_detail": ev_detail, "validator_used": "; ".join(validators),
                     "validated": "Yes" if ok else "No", "errors": "; ".join(errs), "checked_at": stamp})
        print(f"  {f['fix_id']} evidence={'ok' if ev_ok else 'MISSING'} validated={'Yes' if ok else 'No'} {'; '.join(errs)[:120]}")
    with open(fix_dir / "fixes.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["fix_id", "page_url", "problem", "evidence_url", "fix_summary",
                                           "code_or_text_url", "validator_used", "validated", "impact", "effort"])
        w.writeheader()
        for r in rows:
            w.writerow({"fix_id": r["fix_id"], "page_url": r["page_url"], "problem": r["problem"],
                        "evidence_url": r["evidence_detail"].split("; ")[-1], "fix_summary": r["fix_summary"],
                        "code_or_text_url": f"output/fixes/{r['code_file']}", "validator_used": r["validator_used"],
                        "validated": r["validated"], "impact": r["impact"], "effort": r["effort"]})
    L = ["# Technical fixes: evidence and validation", "",
         f"Checked {stamp} by `python -m visibility fixes` against the audit in `{audit_dir.as_posix()}`. "
         f"{sum(r['validated'] == 'Yes' for r in rows)} of {len(rows)} fixes validated.", "",
         "| Fix | Page | Problem (confirmed in audit evidence) | Impact | Effort | Validator | Result |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| [{r['fix_id']}]({r['code_file']}) | {r['page_url']} | {r['problem']} "
                 f"<br><sub>{'confirmed' if r['evidence_ok'] else 'NOT confirmed'}: {r['evidence_detail']}</sub> | "
                 f"{r['impact']} | {r['effort']} | {r['validator_used']} | "
                 f"{'**Yes**' if r['validated'] == 'Yes' else 'No: ' + r['errors'][:200]} |")
    (fix_dir / "validation.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return fix_dir / "validation.md"
