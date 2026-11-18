"""Reports: visibility.csv (every check), citations.csv (domains AI answers and Google rely on), report.md.

compare(): two runs side by side (e.g. day 1 vs day 2) with per-engine agreement, which is the
reproducibility evidence the brief asks for (AI answers vary, so every check is measured twice).
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from .providers import ASSISTANTS, ENGINE_LABELS
from .scoring import competitor_for_domain, is_brand_domain

CSV_FIELDS = ["run_id", "question_id", "question", "engine", "market", "checked_at", "location_setting", "model",
              "status", "mentioned", "cited", "google_position", "first_mention_rank", "score",
              "answer_box_present", "answer_box_domain", "aio_present", "aio_source_domains", "competitors",
              "competitor_domains", "cited_domains", "raw_path", "raw_sha256", "latency_s", "cost_usd", "error"]


def _pct(n, d):
    return f"{(100 * n / d):.0f}%" if d else "-"


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (";".join(v) if isinstance(v, list) else v) for k, v in r.items()})


def summarise(rows: list[dict]) -> dict:
    ok = [r for r in rows if r["status"] == "ok"]
    per = defaultdict(list)
    for r in ok:
        per[(r["engine"], r["market"])].append(r)
    table = []
    for (e, m), rs in sorted(per.items()):
        n = len(rs)
        t = {"engine": e, "label": ENGINE_LABELS.get(e, e), "market": m, "checks": n,
             "mention_rate": sum(bool(r["mentioned"]) for r in rs) / n,
             "citation_rate": sum(bool(r["cited"]) for r in rs) / n,
             "avg_score": sum(r["score"] or 0 for r in rs) / n}
        if e == "google":
            pos = [r["google_position"] for r in rs if r["google_position"]]
            t.update(top10=sum(1 for p in pos if p <= 10), ranked=len(pos),
                     answer_box_rate=sum(bool(r["answer_box_present"]) for r in rs) / n)
        if e == "aio":
            t.update(aio_rate=sum(bool(r["aio_present"]) for r in rs) / n)
        table.append(t)
    comp = Counter()
    for r in ok:
        if r["engine"] in ASSISTANTS or r["engine"] == "aio":
            comp.update(r["competitors"])
    brand_mentions = sum(bool(r["mentioned"]) for r in ok if r["engine"] in ASSISTANTS or r["engine"] == "aio")
    domains = Counter()
    # 'google.com' here is an AI Overview link Google kept as an opaque redirect (no real site): not a citation target
    UNRESOLVED = {"google.com", "www.google.com"}
    for r in ok:
        if r["engine"] in ASSISTANTS:
            domains.update(d for d in r["cited_domains"] if d not in UNRESOLVED)
        if r["engine"] == "aio":
            domains.update(d for d in r["aio_source_domains"] if d not in UNRESOLVED)
        if r["engine"] == "google" and r.get("answer_box_domain"):
            domains.update([r["answer_box_domain"]])
    errors = [r for r in rows if r["status"] != "ok"]
    return {"table": table, "competitors": comp, "brand_mentions": brand_mentions, "domains": domains,
            "errors": errors, "checks_ok": len(ok), "checks_total": len(rows),
            "cost_usd": round(sum(r.get("cost_usd") or 0 for r in rows), 4),
            "questions": len({r["question_id"] for r in rows})}


def write_citations(summary: dict, path: Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["domain", "times_cited", "is_incubrix", "competitor_site"])
        for d, n in summary["domains"].most_common():
            w.writerow([d, n, is_brand_domain(d), competitor_for_domain(d) or ""])


def render(run_id: str, rows: list[dict], summary: dict, compare_block: str = "") -> str:
    L = [f"# IncuBrix visibility report — run `{run_id}`", ""]
    dates = sorted(r["checked_at"] for r in rows if r.get("checked_at"))
    if dates:
        L.append(f"Checks made between {dates[0]} and {dates[-1]} (UTC). "
                 f"{summary['checks_ok']} of {summary['checks_total']} checks succeeded across "
                 f"{summary['questions']} questions. Estimated cost: ${summary['cost_usd']:.2f}.")
    L += ["", "## Visibility by engine and market", "",
          "| Engine | Market | Checks | IncuBrix mentioned | IncuBrix cited | Avg score | Notes |",
          "|---|---|---|---|---|---|---|"]
    for t in summary["table"]:
        note = ""
        if t["engine"] == "google":
            note = f"ranked {t['ranked']}, top-10 {t['top10']}; answer box on {_pct(t['answer_box_rate'] * t['checks'], t['checks'])}"
        if t["engine"] == "aio":
            note = f"AI Overview shown on {_pct(t['aio_rate'] * t['checks'], t['checks'])} of questions"
        L.append(f"| {t['label']} | {t['market'].upper()} | {t['checks']} | {t['mention_rate']:.0%} | "
                 f"{t['citation_rate']:.0%} | {t['avg_score']:.1f} | {note} |")
    L += ["", "## Who gets named instead (AI answers and AI Overviews)", "",
          f"IncuBrix was named {summary['brand_mentions']} times.", "", "| Competitor | Times named |", "|---|---|"]
    for name, n in summary["competitors"].most_common(15):
        L.append(f"| {name} | {n} |")
    L += ["", "## Sources AI answers and Google rely on (citation targets)", "",
          "| Domain | Times cited | Note |", "|---|---|---|"]
    for d, n in summary["domains"].most_common(30):
        note = "IncuBrix" if is_brand_domain(d) else (f"competitor: {competitor_for_domain(d)}"
                                                      if competitor_for_domain(d) else "third-party")
        L.append(f"| {d} | {n} | {note} |")
    if compare_block:
        L += ["", compare_block]
    if summary["errors"]:
        L += ["", "## Errors (kept, not hidden)", "", "| Question | Engine | Market | Error |", "|---|---|---|---|"]
        for r in summary["errors"][:50]:
            L.append(f"| {r['question_id']} | {r['engine']} | {r['market']} | {(r.get('error') or '')[:160]} |")
    L += ["", "Every row in `visibility.csv` links to its raw API response (`raw_path`) and its SHA-256.", ""]
    return "\n".join(L)


def compare(rows_a: list[dict], rows_b: list[dict], a: str, b: str) -> str:
    key = lambda r: (r["question_id"], r["engine"], r["market"])  # noqa: E731
    A = {key(r): r for r in rows_a if r["status"] == "ok"}
    B = {key(r): r for r in rows_b if r["status"] == "ok"}
    both = sorted(set(A) & set(B))
    per = defaultdict(lambda: [0, 0, 0, 0])   # agree_mention, total, comp_jaccard_sum, delta_score_sum
    for k in both:
        ra, rb = A[k], B[k]
        p = per[k[1]]
        p[0] += bool(ra["mentioned"]) == bool(rb["mentioned"]) and bool(ra["cited"]) == bool(rb["cited"]) and \
            ((ra["google_position"] or 0) <= 10) == ((rb["google_position"] or 0) <= 10)
        p[1] += 1
        sa, sb = set(ra["competitors"]), set(rb["competitors"])
        p[2] += (len(sa & sb) / len(sa | sb)) if (sa | sb) else 1.0
        p[3] += (rb["score"] or 0) - (ra["score"] or 0)
    L = [f"## Day-to-day comparison: `{a}` vs `{b}`", "",
         "Agreement = IncuBrix mentioned/cited/top-10 flags identical on both days. "
         "Competitor overlap = average Jaccard similarity of the competitor sets named.", "",
         "| Engine | Checks on both days | Agreement | Competitor overlap | Avg score change |", "|---|---|---|---|---|"]
    for e, (ag, n, jac, ds) in sorted(per.items()):
        L.append(f"| {ENGINE_LABELS.get(e, e)} | {n} | {ag / n:.0%} | {jac / n:.0%} | {ds / n:+.1f} |")
    return "\n".join(L)


def build(store, run_id: str, out_dir: Path, compare_with: str | None = None) -> Path:
    rows = store.rows(run_id)
    if not rows:
        raise SystemExit(f"No checks stored for run '{run_id}'.")
    out = out_dir / run_id
    out.mkdir(parents=True, exist_ok=True)
    s = summarise(rows)
    write_csv(rows, out / "visibility.csv")
    write_citations(s, out / "citations.csv")
    block = compare(store.rows(compare_with), rows, compare_with, run_id) if compare_with else ""
    (out / "report.md").write_text(render(run_id, rows, s, block), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({k: v for k, v in s.items() if k not in ("errors",)},
                                                 default=lambda o: dict(o) if isinstance(o, Counter) else str(o),
                                                 indent=1), encoding="utf-8")
    return out
