"""Fill the IncuBrix Option 3 submission workbook from this repository's outputs.

Writes only the workbook's yellow input cells; its formulas (duplicate, completeness and self-check columns)
are left untouched. Usage, from the repo root:
    python output/src/fill_workbook.py <blank_workbook.xlsx> output/IncuBrix_Option3_Submission_Workbook.xlsx
"""
import csv
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment

REPO = "https://github.com/5rikanth/incubrix-visibility-engine"
BLOB, TREE = REPO + "/blob/main/", REPO + "/tree/main/"
WRAP = Alignment(wrap_text=True, vertical="top")


def url(path):
    path = path.strip().strip("`")
    return path if path.startswith("http") else BLOB + path


def md_table(text, heading):
    """Rows of the first markdown table after a heading."""
    part = text[text.index(heading):]
    # stop at the first gap: md_table only reads one contiguous table
    block, started = [], False
    for l in part.splitlines():
        if l.startswith("|"):
            block.append(l)
            started = True
        elif started:
            break
    return [[c.strip() for c in l.strip("|").split("|")] for l in block[2:]]


def plain(s):
    return re.sub(r"\*\*|`", "", s).replace("<br>", " ")


def evidence_links(cell):
    names = re.findall(r"`([^`]+)`", cell)
    files = [n for n in names if re.match(r"\d\d-", n)]
    rest = re.sub(r"`[^`]+`,?\s*", "", cell).strip(" ;,")
    parts = []
    if files:
        parts.append(TREE + "output/evidence/claims (" + ", ".join(files) + ")")
    other = [n for n in names if n not in files]
    parts += [url(n) for n in other]
    if rest:
        parts.append(plain(rest))
    return "; ".join(parts) if parts else plain(cell)


def put(ws, ref, value):
    ws[ref] = value
    ws[ref].alignment = WRAP


def main(src, dst):
    wb = openpyxl.load_workbook(src)

    # ---------- 00_START ----------
    ws = wb["00_START"]
    start = {
        "B5": "Not issued: the IncuBrix emails of 17 Nov 2026 carry no candidate ID (registered email below)",
        "B6": "Srikanth Dinesh",
        "B7": "srikanth2k05@gmail.com",
        "B8": "Amrita School of Engineering, Bengaluru (Amrita Vishwa Vidyapeetham); B.Tech Electronics and Communication Engineering, final year",
        "B9": "17 Nov 2026 (emails received 06:31 IST); first commit 18 Nov 2026 09:41 IST",
        "B11": TREE + "output",
        "B12": REPO,
        "B13": BLOB + "output/launch_kit.md",
        "B16": "Claude (Opus 5.5, coding and writing agent). Measured: OpenAI gpt-5-mini with web search, Anthropic "
               "claude-haiku-5-5 with web search, Gemini 3.5 Flash Lite, Groq qwen3.8-27b, Google AI Overviews (SerpApi), "
               "Google organic (Serper.dev). Also PageSpeed Insights, W3C Nu HTML Checker. Details: " + BLOB + "AI_USE.md, "
               + BLOB + "SOURCES.md",
        "B17": "$6.48 in total: OpenAI API $2.44 and Anthropic API $4.04 (prepaid, auto-recharge off). Serper, SerpApi, "
               "Gemini, Groq and validators on free tiers. Nothing bought in the IncuBrix app.",
        "B18": "About 4 hours by me: running the engine, audit and validators on my laptop (2 h); PageSpeed screenshots "
               "after the PSI quota ran out (30 min); product checks in app.incubrix.com with 30 screenshots (1.5 h). "
               "See AI_USE.md.",
    }
    for k, v in start.items():
        put(ws, k, v)
    for r, v in zip(range(5, 11), ["Yes", "Yes", "Yes", "Yes", "No", "No"]):
        ws[f"F{r}"] = v

    # ---------- 01_INSIGHT ----------
    ws = wb["01_INSIGHT"]
    ins = Path("output/insight.md").read_text(encoding="utf-8")
    for i, row in enumerate(md_table(ins, "## A. Five product observations")[:5]):
        _, area, what, worked, ev, why = row[:6]
        for col, v in zip("BCDEF", [plain(area), plain(what), plain(worked), evidence_links(ev), plain(why)]):
            put(ws, f"{col}{6 + i}", v)
    for i, row in enumerate(md_table(ins, "## B. Three biggest opportunities")[:3]):
        _, opp, ev, imp, meas, target = row[:6]
        for col, v in zip("BCDEF", map(plain, [opp, ev, imp, meas, target])):
            put(ws, f"{col}{14 + i}", v)

    # ---------- 02_QUESTIONS ----------
    ws = wb["02_QUESTIONS"]
    cols = "ABCDEFGHIJKLMNOPQRST"
    rows = list(csv.DictReader(open("output/visibility.csv", encoding="utf-8")))
    for i, r in enumerate(rows):
        for col, v in zip(cols, r.values()):
            ws[f"{col}{5 + i}"] = v

    # ---------- 02b_FIXES ----------
    ws = wb["02b_FIXES"]
    for i, r in enumerate(csv.DictReader(open("output/fixes/fixes.csv", encoding="utf-8"))):
        vals = [r["fix_id"], r["page_url"], r["problem"], url(r["evidence_url"]), r["fix_summary"],
                url(r["code_or_text_url"]), r["validator_used"] + "; results: " + BLOB + "output/fixes/validation.md",
                r["validated"], r["impact"], r["effort"]]
        for col, v in zip("ABCDEFGHIJ", vals):
            ws[f"{col}{5 + i}"] = v

    # ---------- 02c_PAGES_CITATIONS ----------
    ws = wb["02c_PAGES_CITATIONS"]
    con = sqlite3.connect("data/visibility.sqlite")
    con.row_factory = sqlite3.Row
    vis = {r["question_id"]: r for r in rows}
    n = 5
    for p in sorted(Path("output/pages").glob("P*.md")):
        t = p.read_text(encoding="utf-8")
        meta = dict(re.findall(r"^(\w+):\s*(.*)$", t.split("---")[1], re.M))
        qids = [q.strip() for q in meta["target_questions"].strip("[]").split(",")]
        comp = Counter()
        for q in qids:
            comp.update(x.strip() for x in vis[q]["competitors_named"].split(",") if x.strip() and "none" not in x)
        aio = sum(vis[q]["answer_box_or_ai_overview"] in ("AI Overview", "Both") for q in qids)
        src = t[t.rfind("## Sources"):] if "## Sources" in t else ""
        nsrc = len(re.findall(r"\]\(https?://", src))
        doms = sorted({m for m in re.findall(r"\]\(https?://(?:www\.)?([^/)]+)", src)})
        slug = meta["slug"].strip('"')
        why = (f"Answers {len(qids)} measured questions ({', '.join(qids)}); Google shows an AI Overview on {aio} of them. "
               f"IncuBrix appeared in 0 answers on both days; competitors named instead: "
               f"{', '.join(n for n, _ in comp.most_common(4))}. Primary query: {meta['primary_query'].strip(chr(34))}.")
        vals = [meta["id"], "Page", ";".join(qids),
                f"{meta['title'].strip(chr(34))} (https://incubrix.com/{slug})",
                f"{BLOB}{p.as_posix()} (HTML: {BLOB}output/pages/html/{slug.split('/')[-1]}.html)",
                why, "Answer-first guide, product section checked in the app; JSON-LD: " + meta["schema"].strip("[]"),
                f"{nsrc} sources: {', '.join(doms)}", "Ready"]
        for col, v in zip("ABCDEFGHI", vals):
            ws[f"{col}{n}"] = v
        n += 1
    for r in csv.DictReader(open("output/citation_plan.csv", encoding="utf-8")):
        ev = r["draft_or_evidence_url"]
        m = re.match(r"(.*?);\s*raw:\s*(.*)", ev)
        ev = f"{url(m.group(2))} (index: {url(m.group(1))})" if m else url(ev)
        vals = [r["item_id"], "Citation target", r["target_question_ids"], r["title_or_page_url"], ev,
                r["why_it_matters"], r["angle_or_schema"], r["sources_cited"], r["status"]]
        for col, v in zip("ABCDEFGHI", vals):
            ws[f"{col}{n}"] = v
        n += 1

    # ---------- 03_ENGINE_LAUNCH ----------
    ws = wb["03_ENGINE_LAUNCH"]
    proof = [
        ("Yes", BLOB + "README.md", "Setup in 5 commands; `python -m visibility run --run-id <name>` runs a full measurement."),
        ("Yes", BLOB + "data/logs/day1.jsonl", "Built in a Linux container, then installed from the README and run on a separate Windows laptop with my own keys; tests need no keys."),
        ("Yes", BLOB + "visibility/questions.py", "Question collection: 391 candidates, 51 duplicates removed (7 exact, 44 near-duplicates), 65 off-topic rejected, 124 over the per-topic cap. Checks are keyed by run, question, engine and market, so no check is stored twice."),
        ("Yes", BLOB + "output/pages/checks.md", "Questions filtered before measuring; pages checked (length, answer first, sources, links, JSON-LD); fixes checked against audit evidence and validated (W3C Nu, JSON-LD, sitemap, llms.txt) before export."),
        ("Yes", BLOB + "output/visibility.csv", "visibility.csv follows the 02_QUESTIONS columns; fixes.csv and citation_plan.csv follow 02b and 02c."),
        ("Yes", BLOB + "tests/test_engine.py", "Rerunning a run id skips finished checks and retries failed ones (test_run_is_idempotent_and_reports); day 1 rerun repeated nothing."),
        ("Yes", BLOB + "reports/day2/report.md", "Every error is stored with its message and shown in the report; day 1 recovered 94 Groq 429 errors by rerunning; day 2 kept 23 SerpApi quota errors visible."),
        ("Yes", BLOB + "tests", "21 tests with a mock engine (no keys, no network): python -m pytest -q."),
        ("Yes", BLOB + ".gitignore", "Keys only in .env (git-ignored); all committed files scanned against the real key values before pushing: no matches."),
    ]
    for i, (done, ev, note) in enumerate(proof):
        ws[f"B{6 + i}"] = done
        put(ws, f"C{6 + i}", ev)
        put(ws, f"H{6 + i}", note)
    runs = [
        ("100 questions x 8 engine-markets = 800 checks (day1)", 800, 0, 0, 101.6, "$3.20", BLOB + "data/logs/day1.jsonl"),
        ("day1 rerun, same input", "94 planned (only the failed ones)", 0, "0 (finished checks skipped)", "included above", "$0.00", BLOB + "tests/test_engine.py"),
        ("day2: new run on the same 100 questions, 19 Nov", 777, "23 (SerpApi quota, kept)", 0, 99.4, "$3.20", BLOB + "reports/day2/report.md"),
        ("day1: Groq returned HTTP 429 on 94 checks", "94 recovered", 0, 0, "-", "$0.00", BLOB + "data/logs/day1.jsonl"),
    ]
    for i, vals in enumerate(runs):
        for col, v in zip("BCDEFGH", vals):
            put(ws, f"{col}{18 + i}", v)
    kit = [
        "Podcasters, coaches and founders who record long-form video or audio and want clips and posts from it: 40 of the 100 measured questions are theirs (repurposing, clips and Shorts, captions, Descript/OpusClip alternatives).",
        "incubrix.com guides (what Google and AI assistants read), technical SEO and AI crawlability (20 fixes), YouTube tutorials (youtube.com was cited in 64 of 100 AI Overviews on day 1), third-party lists and reviews already cited by the engines (30 targets), G2 profile.",
        "Web developer applies the high-priority fixes (robots, sitemap, llms.txt, structured data, canonical host); product owner settles platforms, scheduling and credits on the site; growth owner sets up Search Console and Bing Webmaster Tools and records the sign-up baseline; G2 profile claimed.",
        "Week 2: publish P03, P04, P01 and pitch alternatives-list owners (C08-C16). Week 3: P02, P05, P06; pitch editorial lists (C01-C07). Week 4: P07-P10; pitch podcast hosts and repurposing guides; weekly tracker runs; day-30 review.",
        "About $50 a month for weekly tracking: Serper about $8, SerpApi Starter $25, OpenAI about $5, Anthropic about $9; Gemini, Groq, Search Console, Bing, PageSpeed and validators free.",
        "Day 30: 20 of 20 fixes live, 10 guides indexed, incubrix.com in Google's top 20 for 5 measured questions, IncuBrix in 2% of AI answers, 1 AI Overview citing IncuBrix, 2 citation targets listing IncuBrix.",
        "Pages claim features that are not live, or the site contradicts itself. Every product line is checked in the app (claims_to_verify.md) and the product owner confirms before publishing; the mismatches in insight observation 3 are fixed in week 1.",
        "Edit access to incubrix.com and a /guides/ section; Search Console and Bing verification; a product owner (1 h/week); reviewer test accounts; API keys for the tracker in its .env; about $50 a month; one consenting customer for a case study.",
    ]
    for i, v in enumerate(kit):
        put(ws, f"B{24 + i}", v)

    # ---------- 04_SELF_CHECK ----------
    ws = wb["04_SELF_CHECK"]
    mins = [
        (100, BLOB + "data/questions.csv"),
        (4, "ChatGPT-family (OpenAI), Claude, Gemini and an open model via Groq, plus Google AI Overviews: " + BLOB + "reports/day2/report.md"),
        (2, BLOB + "output/day1_vs_day2.md"),
        (20, BLOB + "output/fixes/validation.md"),
        (10, BLOB + "output/pages/checks.md"),
        (30, BLOB + "output/citation_plan.md"),
        ("Yes", BLOB + "README.md"),
    ]
    for i, (v, ev) in enumerate(mins):
        ws[f"C{6 + i}"] = v
        put(ws, f"E{6 + i}", ev)
    for r in range(17, 21):
        ws[f"B{r}"] = "No"
    ws["C17"] = "100 questions; 100% of the audit reproducible from stored raw responses"
    ws["C20"] = "Reruns are one command and idempotent; no scheduler or alerts yet"
    scores = [
        (8, "Five observations, four from using the app (30 screenshots), each tied to a fix or page; three opportunities from the measured data."),
        (28, "100 real questions, 6 engines, 2 days, 1,577 stored raw checks; 20 fixes validated against evidence; 10 pages with claims checked in the product. Minus: Perplexity not measured, 23 AI Overview checks lost to quota on day 2."),
        (15, "One-command, idempotent runs with retries, error logging, budgets and 21 tests; no scheduler or alerts yet."),
        (8, "90-day kit with owners, weekly actions, costs from measured runs and day 30/60/90 targets."),
        (18, "Estimate only: the live review has not happened yet."),
    ]
    for i, (s, why) in enumerate(scores):
        ws[f"C{24 + i}"] = s
        put(ws, f"E{24 + i}", why)

    wb.save(dst)
    print("saved", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
