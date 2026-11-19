"""output/visibility.csv: one row per question in the column order of the workbook tab 02_QUESTIONS (A-T).

Built from data/visibility.sqlite (runs day1 and day2) and data/questions.csv. Each cell summarises both
days; the per-check detail stays in reports/day1/visibility.csv and reports/day2/visibility.csv.
Run from the repo root:  python output/src/workbook_csv.py
"""
import csv
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path
from urllib.parse import quote_plus

REPO = "https://github.com/5rikanth/incubrix-visibility-engine/blob/main/"
DAYS = ("day1", "day2")
COLS = ["question_id", "question", "intent", "source_type", "source_url", "market", "google_position",
        "answer_box_or_ai_overview", "quoted_source_url", "chatgpt", "gemini", "perplexity", "claude_or_copilot",
        "competitors_named", "check_date_day1", "check_date_day2", "changed_on_day2", "raw_answers_url",
        "priority", "notes"]
INTENT = {"clips_shorts": "how-to: clips and Shorts", "best_tool": "best tool", "publishing": "how-to: publishing",
          "voice_avatar": "how-to: voice and avatar", "repurposing": "how-to: repurposing", "editing": "how-to: editing",
          "other": "informational", "comparison": "comparison", "captions": "how-to: captions", "growth": "growth"}


def js(s):
    return json.loads(s) if s else []


def page_targets():
    out = {}
    for p in sorted(Path("output/pages").glob("P*.md")):
        m = re.search(r"target_questions:\s*\[(.*?)\]", p.read_text(encoding="utf-8"))
        for q in (m.group(1).split(",") if m else []):
            out.setdefault(q.strip(), []).append(p.name[:3])
    return out


def cited_urls():
    best = {}
    with open("reports/day1/cited_pages_all.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for q in r["question_ids"].split(";"):
                if q and int(r["engines"]) > best.get(q, (0, ""))[0]:
                    best[q] = (int(r["engines"]), r["url"])
    return {q: u for q, (_, u) in best.items()}


def ai_cell(rows, q, engine):
    parts = []
    for d in DAYS:
        r = rows.get((d, q, engine, "us"))
        if r is None or r["status"] != "ok":
            parts.append(f"{d}: not checked ({(r['error'] or 'error')[:40] if r else 'missing'})")
            continue
        names = ", ".join(js(r["competitors"])[:4]) or "no tools named"
        parts.append(f"{d}: IncuBrix {'mentioned' if r['mentioned'] else 'not mentioned'}"
                     f"{', cited' if r['cited'] else ''}; names {names}")
    return " | ".join(parts)


def main():
    c = sqlite3.connect("data/visibility.sqlite")
    c.row_factory = sqlite3.Row
    rows = {(r["run_id"], r["question_id"], r["engine"], r["market"]): r
            for r in c.execute("select * from checks where run_id in (?, ?)", DAYS)}
    dates = {d: c.execute("select substr(min(checked_at),1,10) from checks where run_id=?", (d,)).fetchone()[0] for d in DAYS}
    targets, quoted = page_targets(), cited_urls()
    qs = list(csv.DictReader(open("data/questions.csv", encoding="utf-8")))
    out = []
    for q in qs:
        qid = q["question_id"]
        # Google organic, 3 markets
        pos = []
        for d in DAYS:
            ranked = [f"{m.upper()} {rows[(d, qid, 'google', m)]['google_position']}" for m in ("us", "uk", "in")
                      if (d, qid, "google", m) in rows and rows[(d, qid, "google", m)]["google_position"] is not None]
            pos.append(f"{d}: " + (", ".join(ranked) if ranked else "not in top 20 (US, UK, IN)"))
        # AI Overview / answer box
        aio = []
        for d in DAYS:
            r = rows.get((d, qid, "aio", "us"))
            box = any((rows.get((d, qid, "google", m)) or {"answer_box_present": 0})["answer_box_present"] for m in ("us", "uk", "in"))
            if r is None or r["status"] != "ok":
                aio.append(f"{d}: AI Overview not checked (SerpApi quota)")
            else:
                src = ", ".join(js(r["aio_source_domains"])[:4])
                aio.append(f"{d}: AI Overview {'shown' if r['aio_present'] else 'not shown'}"
                           f"{' (sources: ' + src + ')' if src else ''}; IncuBrix {'cited' if r['cited'] else 'not cited'}"
                           f"{'; answer box shown' if box else ''}")
        comp = Counter()
        for k, r in rows.items():
            if k[1] == qid and r["status"] == "ok":
                comp.update(js(r["competitors"]))
                if k[2] == "google":
                    comp.update(js(r["competitor_domains"]))
        # change between days (IncuBrix flags, AI Overview presence)
        changes = []
        for (d1, qq, e, m), r1 in rows.items():
            if d1 != "day1" or qq != qid:
                continue
            r2 = rows.get(("day2", qid, e, m))
            if r2 is None or r1["status"] != "ok" or r2["status"] != "ok":
                continue
            if (r1["mentioned"], r1["cited"], r1["google_position"]) != (r2["mentioned"], r2["cited"], r2["google_position"]):
                changes.append(f"IncuBrix flags changed on {e}/{m}")
            if e == "aio" and r1["aio_present"] != r2["aio_present"]:
                changes.append("AI Overview appeared" if r2["aio_present"] else "AI Overview disappeared")
        a1, a2 = rows.get(("day1", qid, "aio", "us")), rows.get(("day2", qid, "aio", "us"))
        aio_missing = a2 is None or a2["status"] != "ok"
        changed = "; ".join(changes) if changes else "No change for IncuBrix (0 on both days); competitor names vary, see output/day1_vs_day2.md"
        if aio_missing:
            changed += "; AI Overview not re-checked on day 2"
        src_url = q["source_url"] or f"https://www.google.com/search?q={quote_plus(q['seed'])}&gl=us"
        pages = targets.get(qid, [])
        out.append({
            "question_id": qid, "question": q["question"], "intent": INTENT.get(q["category"], q["category"]),
            "source_type": "Google People also ask" if q["source_type"] == "people_also_ask" else "Google autocomplete",
            "source_url": src_url,
            "market": "US (Google organic also UK and IN)",
            "google_position": " | ".join(pos),
            "answer_box_or_ai_overview": " | ".join(aio),
            "quoted_source_url": quoted.get(qid, "none cited"),
            "chatgpt": ai_cell(rows, qid, "openai"),
            "gemini": ai_cell(rows, qid, "gemini"),
            "perplexity": "Not measured: no Perplexity API credits were bought (budget rule). Replaced by an open "
                          "model via Groq: " + ai_cell(rows, qid, "groq"),
            "claude_or_copilot": ai_cell(rows, qid, "claude"),
            "competitors_named": ", ".join(n for n, _ in comp.most_common(8)) or "none named on either day",
            "check_date_day1": dates["day1"], "check_date_day2": dates["day2"],
            "changed_on_day2": changed,
            "raw_answers_url": f"{REPO}data/raw/day2/openai/us/{qid}.json (same path pattern for day1/day2 and "
                               "aio, claude, gemini, google/us|uk|in, groq, openai)",
            "priority": "High" if pages else ("Medium" if sum(comp.values()) >= 10 else "Low"),
            "notes": (f"Targeted by page {', '.join(pages)}. " if pages else "") +
                     f"Question source: {q['source_detail']}.",
        })
    with open("output/visibility.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    pr = Counter(r["priority"] for r in out)
    print(f"output/visibility.csv: {len(out)} rows; priority {dict(pr)}")


if __name__ == "__main__":
    main()
