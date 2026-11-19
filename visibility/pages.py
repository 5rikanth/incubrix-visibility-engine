"""Build publish-ready HTML pages (with JSON-LD) from Markdown drafts and check them before export.

  python -m visibility pages [--src output/pages] [--site https://incubrix.com]

For every output/pages/P*.md (YAML-style front matter + Markdown body) it writes output/pages/html/<slug> with
<title>, meta description, canonical, Open Graph tags and JSON-LD (Article, FAQPage built from the FAQ section,
BreadcrumbList), and runs these checks (report: output/pages/checks.md):

  answer-first     the first paragraph after the H1 is at most 3 sentences and contains the main query's words
  title / meta     <title> (seo_title) 15-60 characters, meta description 70-160 characters; the H1 can be longer
  sources          at least 3 external source links in the Sources section
  internal links   at least 3 links to other pages in the set, and every one of them resolves
  no stuffing      the exact main query appears in at most 2% of the words
  JSON-LD          parses, and has the properties Google documents as required for each type
  claims           every product claim to verify is listed in output/pages/claims_to_verify.md

Needs the `markdown` package (pip install markdown) for HTML output; the checks themselves need only the
standard library.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

REQUIRED = {
    "Article": ["headline", "datePublished", "author"],
    "FAQPage": ["mainEntity"],
    "BreadcrumbList": ["itemListElement"],
}


def parse_front_matter(text: str) -> tuple[dict, str]:
    """Minimal parser for the front matter used in these drafts (strings, [lists], and '- ' list items)."""
    if not text.startswith("---"):
        return {}, text
    head, body = text[3:].split("\n---", 1)
    meta, key = {}, None
    for line in head.strip().splitlines():
        if re.match(r"^\s+- ", line) and key:
            meta.setdefault(key, []).append(line.strip()[2:].strip().strip('"'))
            continue
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if val.startswith("[") and val.endswith("]"):
            meta[key] = [v.strip() for v in val[1:-1].split(",") if v.strip()]
        elif val:
            meta[key] = val.strip('"')
        else:
            meta[key] = []
    return meta, body.lstrip("\n")


def sections(body: str) -> dict[str, str]:
    parts, cur = {"_intro": []}, "_intro"
    for line in body.splitlines():
        m = re.match(r"^##\s+(.*)", line)
        if m:
            cur = m.group(1).strip()
            parts[cur] = []
        else:
            parts[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in parts.items()}


def first_paragraph(body: str) -> str:
    lines = body.splitlines()
    i = next(i for i, l in enumerate(lines) if l.startswith("# ")) + 1
    para = []
    for l in lines[i:]:
        if not l.strip():
            if para:
                break
            continue
        para.append(l.strip())
    return " ".join(para)


def strip_md(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"[*_`]", "", s).strip()


def faq_items(faq: str) -> list[tuple[str, str]]:
    items, q, a = [], None, []
    for line in faq.splitlines():
        m = re.match(r"^\*\*(.+?)\*\*\s*$", line.strip())
        if m:
            if q:
                items.append((q, strip_md(" ".join(a))))
            q, a = m.group(1), []
        elif line.strip() and q:
            a.append(line.strip())
    if q:
        items.append((q, strip_md(" ".join(a))))
    return items


def jsonld(meta: dict, body: str, site: str) -> list[dict]:
    url = f"{site}/{meta['slug']}"
    org = {"@type": "Organization", "name": "IncuBrix", "url": site}
    out = [{"@context": "https://schema.org", "@type": "Article", "headline": meta["title"],
            "description": meta["meta_description"], "datePublished": meta["date_published"],
            "dateModified": meta["date_published"], "author": org, "publisher": org,
            "mainEntityOfPage": url, "inLanguage": "en"}]
    faq = faq_items(sections(body).get("FAQ", ""))
    if faq:
        out.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    out.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": site + "/"},
        {"@type": "ListItem", "position": 2, "name": meta.get("seo_title") or meta["title"], "item": url}]})
    return out


def validate_jsonld(items: list[dict]) -> list[str]:
    errs = []
    for it in items:
        json.loads(json.dumps(it))           # serialisable
        t = it.get("@type")
        for prop in REQUIRED.get(t, []):
            if not it.get(prop):
                errs.append(f"{t}: missing {prop}")
        if t == "Article" and len(it.get("headline", "")) > 110:
            errs.append("Article: headline over 110 characters")
        if t == "FAQPage":
            for q in it["mainEntity"]:
                if not q.get("name") or not q.get("acceptedAnswer", {}).get("text"):
                    errs.append("FAQPage: question without name or answer")
        if t == "BreadcrumbList":
            for i, li in enumerate(it["itemListElement"], 1):
                if li.get("position") != i or not li.get("name") or not li.get("item"):
                    errs.append("BreadcrumbList: bad item")
    return errs


def check_page(meta: dict, body: str, slugs: set[str]) -> list[tuple[str, bool, str]]:
    res = []
    title, desc = meta.get("seo_title") or meta.get("title", ""), meta.get("meta_description", "")
    res.append(("<title> 15-60 chars", 15 <= len(title) <= 60, f"{len(title)}: {title}"))
    res.append(("meta description 70-160 chars", 70 <= len(desc) <= 160, f"{len(desc)}"))
    fp = strip_md(first_paragraph(body))
    n_sent = len(re.findall(r"[.!?](\s|$)", fp))
    qwords = [w for w in re.findall(r"[a-z]+", meta.get("primary_query", "").lower())
              if w not in {"how", "to", "a", "an", "the", "my", "for", "into", "with", "all", "at", "of"}]
    stems = lambda w: w[:5]  # noqa: E731  crude stemming: "clips" ~ "clip", "editing" ~ "edit"
    fp_words = {stems(w) for w in re.findall(r"[a-z]+", fp.lower())}
    hit = sum(stems(w) in fp_words for w in qwords)
    res.append(("answer first (<=3 sentences, has the query's words)", n_sent <= 3 and hit >= max(1, len(qwords) - 1),
                f"{n_sent} sentences; {hit}/{len(qwords)} query words"))
    src = sections(body).get("Sources", "")
    ext = re.findall(r"\]\((https?://[^)]+)\)", src)
    res.append(("at least 3 external sources", len(set(ext)) >= 3, f"{len(set(ext))}"))
    internal = set(re.findall(r"\]\(([a-z0-9-]+)\)", body))
    broken = [l for l in internal if f"guides/{l}" not in slugs]
    res.append(("at least 3 internal links, none broken", len(internal) >= 3 and not broken,
                f"{len(internal)} internal" + (f"; broken: {broken}" if broken else "")))
    words = re.findall(r"[a-z']+", strip_md(body).lower())
    phrase = meta.get("primary_query", "").lower()
    count = len(re.findall(re.escape(phrase), " ".join(words))) if phrase else 0
    dens = 100 * count * max(1, len(phrase.split())) / max(1, len(words))
    res.append(("no keyword stuffing (exact query <= 2% of words)", dens <= 2.0, f"{count}x, {dens:.2f}%; {len(words)} words"))
    res.append(("claims to verify listed", bool(meta.get("claims_to_verify")), f"{len(meta.get('claims_to_verify', []))}"))
    return res


def render_html(meta: dict, body: str, items: list[dict], site: str) -> str:
    import markdown
    url = f"{site}/{meta['slug']}"
    content = markdown.markdown(body, extensions=["tables", "fenced_code"])
    ld = "\n".join(f'<script type="application/ld+json">\n{json.dumps(i, indent=1, ensure_ascii=False)}\n</script>'
                   for i in items)
    t, d = html.escape(meta.get("seo_title") or meta["title"]), html.escape(meta["meta_description"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="IncuBrix">
<meta name="twitter:card" content="summary_large_image">
{ld}
</head>
<body>
<main>
<article>
{content}
</article>
</main>
</body>
</html>
"""


def build(src: Path, site: str = "https://incubrix.com") -> Path:
    site = site.rstrip("/")
    pages = []
    for p in sorted(src.glob("P*.md")):
        meta, body = parse_front_matter(p.read_text(encoding="utf-8"))
        pages.append((p, meta, body))
    slugs = {m["slug"] for _, m, _ in pages}
    out_dir = src / "html"
    out_dir.mkdir(exist_ok=True)
    report = ["# Page checks", "", "Generated by `python -m visibility pages`. JSON-LD is also checked in Google's Rich "
              "Results Test (paste each HTML file in code mode); results are in `validation/`.", "",
              "| Page | Check | Result | Detail |", "|---|---|---|---|"]
    claims = ["# Product claims to verify in IncuBrix before publishing", "",
              "Each line is a claim one of the pages makes. [x] = checked in the product (screenshot in "
              "`output/evidence/claims/`, notes in its FINDINGS.md), [~] = partly checked, [ ] = still open or "
              "deliberately not claimed. Remove or reword any claim that fails.", ""]
    tally = {"[x]": 0, "[~]": 0, "[ ]": 0}
    all_ok = True
    for p, meta, body in pages:
        items = jsonld(meta, body, site)
        errs = validate_jsonld(items)
        checks = check_page(meta, body, slugs) + [("JSON-LD valid (required properties)", not errs,
                                                    "; ".join(errs) or ", ".join(i["@type"] for i in items))]
        for name, ok, detail in checks:
            all_ok &= ok
            report.append(f"| {meta['id']} | {name} | {'pass' if ok else '**FAIL**'} | {detail} |")
        claims.append(f"## {meta['id']}: {meta['title']}")
        for c in meta.get("claims_to_verify", []):
            mark, text = (c[:3], c[4:]) if c[:3] in tally else ("[ ]", c)
            tally[mark] += 1
            claims.append(f"- {mark} {text}")
        claims.append("")
        try:
            (out_dir / (Path(meta["slug"]).name + ".html")).write_text(render_html(meta, body, items, site), encoding="utf-8")
            (out_dir / (Path(meta["slug"]).stem + ".jsonld.json")).write_text(
                json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
        except ImportError:
            report.append(f"| {meta['id']} | HTML export | skipped | pip install markdown |")
    report.insert(3, f"**Overall: {'all checks pass' if all_ok else 'some checks fail'}** ({len(pages)} pages)")
    report.insert(4, "")
    (src / "checks.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    claims.insert(3, "")
    claims.insert(4, f"**Status:** {tally['[x]']} verified, {tally['[~]']} partly verified, {tally['[ ]']} open or not claimed.")
    (src / "claims_to_verify.md").write_text("\n".join(claims) + "\n", encoding="utf-8")
    return src / "checks.md"
