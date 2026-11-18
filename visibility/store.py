"""Storage: one SQLite table of checks + one raw JSON file per check (the evidence).

A check is identified by (run_id, question_id, engine, market). Re-running a run skips checks that already
succeeded (no duplicates, no double spending) and retries the ones that errored.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS checks (
  run_id TEXT, question_id TEXT, engine TEXT, market TEXT,
  question TEXT, checked_at TEXT, location_setting TEXT, model TEXT, status TEXT, error TEXT,
  mentioned INTEGER, cited INTEGER, google_position INTEGER, first_mention_rank INTEGER, score INTEGER,
  answer_box_present INTEGER, answer_box_domain TEXT, aio_present INTEGER,
  competitors TEXT, competitor_domains TEXT, cited_domains TEXT, aio_source_domains TEXT,
  answer_excerpt TEXT, raw_path TEXT, raw_sha256 TEXT, latency_s REAL, cost_usd REAL, calls INTEGER,
  PRIMARY KEY (run_id, question_id, engine, market)
);
CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY, started_at TEXT, finished_at TEXT, engines TEXT, markets TEXT, notes TEXT
);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, data_dir: Path):
        self.dir = Path(data_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.dir / "visibility.sqlite", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()   # one connection shared by worker threads
        self.db.executescript(SCHEMA)

    def done(self, run_id, qid, engine, market) -> bool:
        with self.lock:
            r = self.db.execute("SELECT status FROM checks WHERE run_id=? AND question_id=? AND engine=? AND market=?",
                                (run_id, qid, engine, market)).fetchone()
        return bool(r) and r["status"] == "ok"

    def save_raw(self, run_id, qid, engine, market, payload: dict) -> tuple[str, str]:
        rel = Path("raw") / run_id / engine / market / f"{qid}.json"
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        data = json.dumps(payload, indent=1, ensure_ascii=False, default=str).encode("utf-8")
        p.write_bytes(data)
        return rel.as_posix(), hashlib.sha256(data).hexdigest()

    def upsert(self, row: dict) -> None:
        cols = list(row)
        vals = [json.dumps(v) if isinstance(v, (list, dict)) else v for v in row.values()]
        with self.lock:
            self.db.execute(f"INSERT OR REPLACE INTO checks ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                            vals)
            self.db.commit()

    def start_run(self, run_id, engines, markets, notes=""):
        self.db.execute("INSERT OR IGNORE INTO runs (run_id, started_at, engines, markets, notes) VALUES (?,?,?,?,?)",
                        (run_id, now(), ",".join(engines), ",".join(markets), notes))
        self.db.commit()

    def finish_run(self, run_id):
        self.db.execute("UPDATE runs SET finished_at=? WHERE run_id=?", (now(), run_id))
        self.db.commit()

    def rows(self, run_id: str | None = None) -> list[dict]:
        q = "SELECT * FROM checks" + (" WHERE run_id=?" if run_id else "") + " ORDER BY run_id, question_id, engine, market"
        out = []
        for r in self.db.execute(q, (run_id,) if run_id else ()):
            d = dict(r)
            for k in ("competitors", "competitor_domains", "cited_domains", "aio_source_domains"):
                d[k] = json.loads(d[k]) if d.get(k) else []
            out.append(d)
        return out

    def runs(self) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM runs ORDER BY started_at")]
