"""Brief generator: turn measurement data for a question into a page brief a writer can follow.

Deterministic (no LLM needed): it uses what the tracker stored for that question — who AI answers name,
which pages they cite, the Google results and "People also ask" questions — and picks a page type from
the question pattern. Product claims are listed as "verify in the app" placeholders on purpose: the brief
never invents what IncuBrix can do.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

PAGE_TYPES = [
    (re.compile(r"\b(vs|versus|alternative|alternatives|compare)\b", re.I), "comparison",
     "Comparison page: honest side-by-side table, who each tool suits, when IncuBrix is (and is not) the right pick"),
    (re.compile(r"\b(best|top|which)\b", re.I), "best_list",
     "Best-tools guide: criteria first, then options including IncuBrix, with transparent pros/cons"),
    (re.compile(r"\b(how to|how do i|how can i|steps|turn .* into)\b", re.I), "how_to",
     "Step-by-step guide: answer in the first 2 sentences, numbered steps, a worked example in IncuBrix"),
    (re.compile(r"\b(what is|what are|meaning|definition)\b", re.I), "glossary",
     "Definition / glossary page: 1-sentence definition, why it matters, example, related terms"),
]
SCHEMA = {"how_to": "HowTo + FAQPage", "comparison": "FAQPage (+ Product for each tool only if facts are verifiable)",
          "best_list": "ItemList + FAQPage", "glossary": "DefinedTerm + FAQPage", "tool_page": "SoftwareApplication + FAQPage"}


def page_type(q: str) -> tuple[str, str]:
    for rx, name, desc in PAGE_TYPES:
        if rx.search(q):
            return name, desc
    return "tool_page", "Tool landing page matching the exact search, answer-first, with a short demo and FAQ"


def slugify(q: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", q.lower())).strip("-")[:70]


def brief_for(store, question_id: str, run_id: str | None = None) -> str:
    rows = [r for r in store.rows(run_id) if r["question_id"] == question_id and r["status"] == "ok"]
    if not rows:
        raise SystemExit(f"No successful checks for {question_id}" + (f" in run {run_id}" if run_id else ""))
    q = rows[0]["question"]
    ptype, pdesc = page_type(q)
    comp = Counter(c for r in rows for c in r["competitors"])
    domains = Counter(d for r in rows for d in r["cited_domains"] + r["aio_source_domains"])
    google = [r for r in rows if r["engine"] == "google"]
    paa, top_results = [], []
    for r in google:
        raw = json.loads((Path(store.dir) / r["raw_path"]).read_text(encoding="utf-8"))
        paa += raw["normalised"].get("paa", [])
        top_results += [f"{o['position']}. {o['title']} — {o['domain']}" for o in raw["normalised"].get("organic", [])[:5]]
    paa = list(dict.fromkeys(paa))[:8]
    status = []
    for r in rows:
        status.append(f"- {r['engine']}/{r['market']}: mentioned={'yes' if r['mentioned'] else 'no'}, "
                      f"cited={'yes' if r['cited'] else 'no'}"
                      + (f", Google position={r['google_position'] or 'not in top 20'}" if r["engine"] == "google" else ""))
    L = [f"# Page brief: {q}", "",
         f"- Question id: {question_id} (measured in run `{rows[0]['run_id']}`)",
         f"- Page type: **{ptype}** — {pdesc}",
         f"- Suggested URL: `/guides/{slugify(q)}`" if ptype != "tool_page" else f"- Suggested URL: `/tools/{slugify(q)}`",
         f"- Structured data: {SCHEMA[ptype]}", "",
         "## Where IncuBrix stands today", *status, "",
         "## Who AI answers name instead", *([f"- {c} ({n}x)" for c, n in comp.most_common(8)] or ["- none detected"]), "",
         "## Pages the answers rely on (study, and earn a mention where relevant)",
         *([f"- {d} ({n}x)" for d, n in domains.most_common(10)] or ["- none"]), "",
         "## Current top Google results", *(top_results[:5] or ["- none stored"]), "",
         "## Sub-questions to answer (People also ask)", *([f"- {p}" for p in paa] or ["- none stored"]), "",
         "## Outline",
         f"1. H1 = the question in the searcher's words: \"{q[0].upper() + q[1:]}\"",
         "2. Answer in the first 2 sentences (plain, specific, no hype).",
         "3. Steps / comparison table / criteria (by page type), each step showing the real workflow.",
         "4. Worked example in IncuBrix — screenshots taken from the product, dated.",
         "5. Limitations and when another tool fits better (builds trust; AI assistants quote balanced pages).",
         "6. FAQ: the People-also-ask questions above, 2-3 sentence answers each.",
         "7. Sources: cite primary sources (platform docs, studies) with links.", "",
         "## Product claims to verify in the app before publishing",
         "- [ ] Each IncuBrix feature mentioned exists and works as described (screenshot + date)",
         "- [ ] Credit cost / plan needed for the workflow (from incubrix.com/pricing)",
         "- [ ] Supported platforms / formats named on the page", "",
         "## Internal links", "- Home, pricing, and the most related guide/tool page", ""]
    return "\n".join(L)
