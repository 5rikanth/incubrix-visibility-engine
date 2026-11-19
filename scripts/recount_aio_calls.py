"""One-off correction (19 Nov 2026): SerpApi bills the AI Overview page_token follow-up as a separate search, which
the tracker had counted as free. Recount `calls` for every stored aio check from its raw file.

  python -m scripts.recount_aio_calls      (run when no collection run is writing to the database)
"""
import json
import sqlite3
from pathlib import Path

DATA = Path("data")
con = sqlite3.connect(DATA / "visibility.sqlite")
fixed = 0
for run_id, qid, market, raw_path, calls, status in con.execute(
        "select run_id, question_id, market, raw_path, calls, status from checks where engine='aio'").fetchall():
    if status != "ok":
        billed = 0                      # SerpApi does not bill failed (429) requests
    elif raw_path and (DATA / raw_path).exists():
        resp = json.loads((DATA / raw_path).read_text(encoding="utf-8")).get("response", {})
        billed = 2 if isinstance(resp, dict) and "ai_overview_followup" in resp else 1
    else:
        continue
    if billed != calls:
        con.execute("update checks set calls=? where run_id=? and question_id=? and engine='aio' and market=?",
                    (billed, run_id, qid, market))
        fixed += 1
con.commit()
print(f"updated {fixed} aio checks")
