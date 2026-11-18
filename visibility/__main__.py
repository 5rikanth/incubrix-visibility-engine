"""Command line.

  python -m visibility collect [--target 100]                 collect + select questions -> data/questions.csv
  python -m visibility smoke [--engines ...]                    1 question through each engine (check keys)
  python -m visibility run --run-id day1 [--engines ...] [--limit N] [--google-markets us,uk,in]
  python -m visibility report --run-id day2 [--compare day1]   -> reports/<run>/report.md, visibility.csv
  python -m visibility brief --question-id q001 [--run-id day1]  -> briefs/q001.md
  python -m visibility status                                   runs, checks and spend so far
  python -m visibility audit [--site https://incubrix.com]      technical audit -> reports/audit-<date>/audit.md
  python -m visibility targets --run-id day1 [--also day2]      cited third-party pages -> citation_targets.csv
  python -m visibility check-pages --file output/citation_plan.csv   does each target page already name IncuBrix?
  python -m visibility pages [--src output/pages]                build HTML + JSON-LD and run page quality checks
  python -m visibility fixes [--audit data/audit/<date>]         confirm each fix's evidence and validate its code
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from .config import Settings, load_dotenv
from .store import Store

DEFAULT_ENGINES = "google,aio,openai,claude,gemini,groq"


def markets_fn(args):
    gm = args.google_markets.split(",")
    am = args.assistant_markets.split(",")
    aio = args.aio_markets.split(",")
    return lambda e: gm if e == "google" else aio if e == "aio" else am


def print_usage(store, s) -> None:
    """Usage monitor: everything this tracker has spent, per service, against the credits you hold."""
    rows = store.rows()
    calls, usd = {}, {}
    for r in rows:
        calls[r["engine"]] = calls.get(r["engine"], 0) + (r.get("calls") or 0)
        usd[r["engine"]] = usd.get(r["engine"], 0.0) + (r.get("cost_usd") or 0.0)
    print("\nUSAGE (all runs so far, from this tracker's own log)")
    for e in sorted(calls):
        if e in ("openai", "claude"):
            used, cap, unit = usd[e], s.credits[e], "$"
        elif e in ("google", "aio"):
            used, cap, unit = calls[e], s.credits[e], "calls"
        else:
            print(f"  {e:8s} {calls[e]:5d} calls   free tier")
            continue
        pct = 100 * used / cap if cap else 0
        flag = "  <-- WARNING: over 80% used" if pct >= 80 else ""
        shown = f"${used:.2f} of ${cap:.2f}" if unit == "$" else f"{int(used)} of {int(cap)} calls"
        print(f"  {e:8s} {calls[e]:5d} calls   {shown} ({pct:.0f}%){flag}")
    print("  (check real charges on platform.openai.com and console.anthropic.com usage pages)")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="visibility", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env", default=".env", help="path to the .env file with API keys")
    ap.add_argument("--data", default=None, help="data folder (default: ./data)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("collect")
    c.add_argument("--target", type=int, default=100)
    c.add_argument("--market", default="us")
    c.add_argument("--reselect", action="store_true",
                   help="re-run selection on data/question_candidates.json without new API calls")

    for name in ("run", "smoke"):
        r = sub.add_parser(name)
        r.add_argument("--run-id", default=None)
        r.add_argument("--engines", default=DEFAULT_ENGINES)
        r.add_argument("--questions", default=None)
        r.add_argument("--limit", type=int, default=None)
        r.add_argument("--only", default=None, help="comma-separated question ids")
        r.add_argument("--google-markets", default="us,uk,in")
        r.add_argument("--aio-markets", default="us")
        r.add_argument("--assistant-markets", default="us")
        r.add_argument("--notes", default="")

    rp = sub.add_parser("report")
    rp.add_argument("--run-id", required=True)
    rp.add_argument("--compare", default=None)
    rp.add_argument("--out", default="reports")

    b = sub.add_parser("brief")
    b.add_argument("--question-id", required=True)
    b.add_argument("--run-id", default=None)
    b.add_argument("--out", default="briefs")

    sub.add_parser("status")
    au = sub.add_parser("audit", help="technical SEO/AEO/GEO audit of a site, raw evidence saved")
    au.add_argument("--site", default="https://incubrix.com")
    au.add_argument("--max-pages", type=int, default=40)
    au.add_argument("--no-psi", action="store_true", help="skip Google PageSpeed Insights")
    au.add_argument("--out", default="reports")
    tg = sub.add_parser("targets", help="rank the third-party pages that engines cite")
    tg.add_argument("--run-id", required=True)
    tg.add_argument("--also", default="", help="more run ids to include, comma-separated")
    tg.add_argument("--top", type=int, default=60)
    tg.add_argument("--out", default="reports")
    cp = sub.add_parser("check-pages", help="fetch each citation target once and record IncuBrix/competitor mentions")
    cp.add_argument("--file", default="output/citation_plan.csv")
    pg = sub.add_parser("pages", help="build publish-ready HTML with JSON-LD and check every page")
    pg.add_argument("--src", default="output/pages")
    pg.add_argument("--site", default="https://incubrix.com")
    fx = sub.add_parser("fixes", help="confirm the evidence for each technical fix and validate the fix code")
    fx.add_argument("--dir", default="output/fixes")
    fx.add_argument("--audit", default=None, help="audit folder (default: the newest under data/audit/)")
    fx.add_argument("--no-w3c", action="store_true", help="skip the W3C HTML checker (offline)")
    pr = sub.add_parser("probe", help="diagnose Gemini: which models answer, with and without Search grounding")
    pr.add_argument("--models", default="gemini-flash-lite-latest,gemini-flash-latest,gemini-2.5-flash-lite,gemini-3.5-flash-lite")
    md = sub.add_parser("models")
    md.add_argument("engine", choices=["gemini", "groq", "openai", "claude"])

    args = ap.parse_args(argv)
    load_dotenv(args.env)
    s = Settings()
    if args.data:
        s.data_dir = Path(args.data)
    store = Store(s.data_dir)

    if args.cmd == "collect":
        from .questions import collect, load_manual, select, write_candidates, write_questions
        if args.reselect:
            cands = json.loads((s.data_dir / "question_candidates.json").read_text(encoding="utf-8"))
        else:
            cands = collect(s, store, market=args.market) + load_manual(s.data_dir / "questions_manual.csv")
            write_candidates(cands, s.data_dir / "question_candidates.json")
        chosen = select(cands, args.target)
        write_questions(chosen, s.data_dir / "questions.csv")
        cats = {}
        for q in chosen:
            cats[q["category"]] = cats.get(q["category"], 0) + 1
        print(f"{len(cands)} candidates -> {len(chosen)} questions written to {s.data_dir / 'questions.csv'}")
        print("by category:", json.dumps(cats))
        return

    if args.cmd in ("run", "smoke"):
        from .questions import read_questions
        from .runner import run
        qpath = Path(args.questions) if args.questions else s.data_dir / "questions.csv"
        if qpath.exists():
            qs = read_questions(qpath)
        elif args.cmd == "smoke":   # smoke test works before the question set exists
            qs = [{"question_id": "q000", "question": "how to turn a podcast into short clips",
                   "category": "repurposing", "source_type": "smoke_test"}]
        else:
            sys.exit(f"{qpath} not found. Run 'python -m visibility collect' first.")
        if args.only:
            ids = set(args.only.split(","))
            qs = [q for q in qs if q["question_id"] in ids]
        if args.cmd == "smoke":
            qs, args.google_markets = qs[:1], args.google_markets.split(",")[0]
            args.run_id = args.run_id or "smoke-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        elif args.limit:
            qs = qs[:args.limit]
        run_id = args.run_id or datetime.now().strftime("%Y-%m-%d")
        engines = [e.strip() for e in args.engines.split(",") if e.strip()]
        print(f"run {run_id}: {len(qs)} questions x engines {engines}")
        stats = run(s, qs, run_id, engines, markets_fn(args), args.notes)
        print(json.dumps(stats, indent=1))
        print_usage(store, s)
        return

    if args.cmd == "report":
        from .report import build
        out = build(store, args.run_id, Path(args.out), args.compare)
        print(f"report written to {out}/report.md (+ visibility.csv, citations.csv)")
        return

    if args.cmd == "audit":
        import os
        from .audit import run_audit
        rd = run_audit(args.site, s.data_dir, Path(args.out), args.max_pages, not args.no_psi,
                       os.environ.get("PSI_API_KEY", ""))
        print(f"audit written to {rd}/audit.md (+ findings.csv); raw evidence in {s.data_dir}/audit/")
        return

    if args.cmd == "targets":
        from .targets import build_targets
        runs = [args.run_id] + [x for x in args.also.split(",") if x]
        path = build_targets(store, s.data_dir, runs, Path(args.out) / "+".join(runs), args.top)
        print(f"citation targets written to {path} (all cited pages: {path.parent / 'cited_pages_all.csv'})")
        return

    if args.cmd == "check-pages":
        from .targets import check_pages
        path = check_pages(Path(args.file), s.data_dir)
        print(f"page check written to {path}")
        return

    if args.cmd == "pages":
        from .pages import build
        print(f"checks written to {build(Path(args.src), args.site)}; HTML in {Path(args.src) / 'html'}")
        return

    if args.cmd == "fixes":
        from .fixes import run as run_fixes
        audit = Path(args.audit) if args.audit else sorted((s.data_dir / "audit").iterdir())[-1]
        print(f"report written to {run_fixes(Path(args.dir), audit, not args.no_w3c)}")
        return

    if args.cmd == "brief":
        from .brief import brief_for
        md = brief_for(store, args.question_id, args.run_id)
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{args.question_id}.md").write_text(md, encoding="utf-8")
        print(f"brief written to {out / (args.question_id + '.md')}")
        return

    if args.cmd == "probe":
        import httpx
        for model in args.models.split(","):
            for grounded in (False, True):
                body = {"contents": [{"role": "user", "parts": [{"text": "best tool to turn a podcast into clips?"}]}]}
                if grounded:
                    body["tools"] = [{"google_search": {}}]
                try:
                    r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                   headers={"x-goog-api-key": s.gemini_key}, json=body, timeout=60)
                except httpx.HTTPError as exc:
                    print(f"{model:28s} grounded={grounded!s:5s} network error: {type(exc).__name__}")
                    continue
                detail = ""
                if r.status_code != 200:
                    try:
                        err = r.json()["error"]
                        quotas = [v.get("quotaMetric", "") + " limit=" + str(v.get("quotaValue", "?"))
                                  for d in err.get("details", []) for v in d.get("violations", [])]
                        detail = (err.get("message", "")[:160] + " | " + "; ".join(quotas))[:400]
                    except Exception:
                        detail = r.text[:300]
                else:
                    gm = r.json()["candidates"][0].get("groundingMetadata", {})
                    detail = f"ok, grounding sources: {len(gm.get('groundingChunks', []))}"
                print(f"{model:28s} grounded={grounded!s:5s} HTTP {r.status_code}  {detail}")
        return

    if args.cmd == "models":
        from .providers import list_models
        for name in list_models(args.engine, s):
            print(name)
        return

    if args.cmd == "status":
        print_usage(store, s)
        for r in store.runs():
            rows = store.rows(r["run_id"])
            ok = sum(x["status"] == "ok" for x in rows)
            cost = sum(x.get("cost_usd") or 0 for x in rows)
            calls = {}
            for x in rows:
                calls[x["engine"]] = calls.get(x["engine"], 0) + (x.get("calls") or 0)
            print(f"{r['run_id']}: {ok}/{len(rows)} ok, est. ${cost:.2f}, calls {calls}, started {r['started_at']}")


if __name__ == "__main__":
    main()
