"""Scoring: did IncuBrix appear, where, and which competitors were named or cited?

Rules (simple and auditable; every flag can be checked against the stored raw answer):
  mentioned        brand name/domain appears in the answer text (or AI Overview text)
  cited            a citation / AI Overview source / answer box URL is on incubrix.com
  google_position  1-based organic position of the first incubrix.com result (None = not in results)
  first_mention_rank  order of IncuBrix among all brands named in the answer (1 = named first)
  competitors      brands named in the text; competitor_domains = competitor sites cited/ranked
Visibility score per check (0-100):
  assistants: 50 if mentioned + 30 if cited + 20 if named first among brands
  google:     position 1-3 = 100, 4-10 = 60, 11-20 = 30, else 0
  aio:        60 if IncuBrix is a source + 40 if named in the text
"""
from __future__ import annotations

import re

from .config import BRAND, COMPETITORS

_BRAND_RE = [re.compile(p, re.I) for p in BRAND["patterns"]]
_COMP_RE = {name: [re.compile(p, re.I) for p in pats] for name, (pats, _) in COMPETITORS.items()}
_COMP_DOMAINS = {d: name for name, (_, doms) in COMPETITORS.items() for d in doms}


def _first_index(text: str, regs) -> int | None:
    hits = [m.start() for r in regs for m in [r.search(text)] if m]
    return min(hits) if hits else None


def find_competitors(text: str) -> list[str]:
    """Competitor names that appear anywhere in a text."""
    return sorted(n for n, regs in _COMP_RE.items() if _first_index(text, regs) is not None)


def is_brand_domain(domain: str) -> bool:
    return any(domain == d or domain.endswith("." + d) for d in BRAND["domains"])


def competitor_for_domain(domain: str) -> str | None:
    for d, name in _COMP_DOMAINS.items():
        if domain == d or domain.endswith("." + d):
            return name
    return None


def score(engine: str, out: dict) -> dict:
    text = out.get("answer_text", "") or ""
    brand_at = _first_index(text, _BRAND_RE)
    comp_at = {n: i for n, regs in _COMP_RE.items() if (i := _first_index(text, regs)) is not None}
    order = sorted([("IncuBrix", brand_at)] if brand_at is not None else [], key=lambda x: x[1])
    order = sorted(order + list(comp_at.items()), key=lambda x: x[1])
    named = [n for n, _ in order]
    cits = out.get("citations", []) or []
    aio = out.get("aio") or {}
    ab = out.get("answer_box") or {}
    sources = cits + (aio.get("sources") or [])
    cited = any(is_brand_domain(c.get("domain", "")) for c in sources) or \
        (ab.get("present") and is_brand_domain(ab.get("domain", "")))
    organic = out.get("organic") or []
    gpos = next((o["position"] for o in organic if is_brand_domain(o.get("domain", ""))), None)
    comp_domains = sorted({n for c in sources + organic[:10] if (n := competitor_for_domain(c.get("domain", "")))})
    res = {
        "mentioned": brand_at is not None,
        "cited": bool(cited),
        "google_position": gpos,
        "first_mention_rank": (named.index("IncuBrix") + 1) if "IncuBrix" in named else None,
        "competitors": sorted(comp_at),
        "competitors_in_order": [n for n in named if n != "IncuBrix"],
        "competitor_domains": comp_domains,
        "cited_domains": sorted({c.get("domain", "") for c in sources if c.get("domain")}),
        "answer_box_present": bool(ab.get("present")),
        "answer_box_domain": ab.get("domain") if ab.get("present") else None,
        "aio_present": bool(aio.get("present")),
        "aio_source_domains": sorted({c.get("domain", "") for c in aio.get("sources") or [] if c.get("domain")}),
    }
    if engine == "google":
        p = gpos or 999
        res["score"] = 100 if p <= 3 else 60 if p <= 10 else 30 if p <= 20 else 0
    elif engine == "aio":
        res["score"] = (60 if cited else 0) + (40 if res["mentioned"] else 0)
    else:
        res["score"] = (50 if res["mentioned"] else 0) + (30 if res["cited"] else 0) + \
            (20 if res["first_mention_rank"] == 1 else 0)
    return res
