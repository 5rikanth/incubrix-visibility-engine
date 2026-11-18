"""Run the question set through the chosen engines and markets; store every answer and its score.

- Idempotent: checks that already succeeded in this run_id are skipped (safe to rerun after a crash).
- Errors are stored with the error message and retried on the next rerun.
- Per-engine call budget and minimum interval between calls (free-tier rate limits).
- Logs one JSON line per check to data/logs/<run_id>.jsonl, and prints progress.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from .providers import ENGINES, EngineError
from .scoring import score
from .store import Store, now

log = logging.getLogger("visibility")

MIN_INTERVAL_S = {  # spacing between calls to one engine (free-tier rate limits); override with env
    "gemini": float(os.environ.get("MIN_INTERVAL_GEMINI_S", "7")),
    "groq": float(os.environ.get("MIN_INTERVAL_GROQ_S", "50")),   # free tier: 1,000 output tokens/min
    "perplexity": float(os.environ.get("MIN_INTERVAL_PERPLEXITY_S", "1.5")),
    "openai": float(os.environ.get("MIN_INTERVAL_OPENAI_S", "0.5")),
    "aio": float(os.environ.get("MIN_INTERVAL_AIO_S", "1")),
    "google": float(os.environ.get("MIN_INTERVAL_GOOGLE_S", "0.2")),
    "claude": float(os.environ.get("MIN_INTERVAL_CLAUDE_S", "2")),
    "mock": 0.0,
}


class Throttle:
    def __init__(self):
        self.lock = threading.Lock()
        self.last: dict[str, float] = {}
        self.calls: dict[str, int] = {}

    def wait(self, engine: str):
        with self.lock:
            gap = MIN_INTERVAL_S.get(engine, 0)
            t = time.monotonic()
            nxt = max(t, self.last.get(engine, 0) + gap)
            self.last[engine] = nxt
        if nxt > t:
            time.sleep(nxt - t)

    def take(self, engine: str, budget: int, n: int = 1) -> bool:
        with self.lock:
            if self.calls.get(engine, 0) + n > budget:
                return False
            self.calls[engine] = self.calls.get(engine, 0) + n
            return True


def plan_checks(questions, engines, markets_for) -> list[tuple]:
    return [(q, e, m) for e in engines for m in markets_for(e) for q in questions]


def run(settings, questions: list[dict], run_id: str, engines: list[str], markets_for, notes: str = "",
        progress=print) -> dict:
    store = Store(settings.data_dir)
    store.start_run(run_id, engines, sorted({m for e in engines for m in markets_for(e)}), notes)
    logdir = settings.data_dir / "logs"
    logdir.mkdir(parents=True, exist_ok=True)
    logf = open(logdir / f"{run_id}.jsonl", "a", encoding="utf-8")
    loglock = threading.Lock()
    th = Throttle()
    todo = [(q, e, m) for (q, e, m) in plan_checks(questions, engines, markets_for)
            if not store.done(run_id, q["question_id"], e, m)]
    stats = {"planned": len(todo), "ok": 0, "error": 0, "skipped_budget": 0, "cost_usd": 0.0}
    for e in engines:
        if e != "mock" and not settings.key_for(e):
            raise SystemExit(f"Missing API key for engine '{e}'. Add it to .env (see .env.example).")
    t0 = time.monotonic()

    def one(q, e, m):
        if not th.take(e, settings.budget_calls.get(e, 10 ** 9)):
            return ("skipped_budget", q, e, m, None)
        th.wait(e)
        t = time.monotonic()
        base = {"run_id": run_id, "question_id": q["question_id"], "engine": e, "market": m,
                "question": q["question"], "checked_at": now()}
        try:
            out, raw = ENGINES[e](q["question"], m, settings)
            calls = 1 + int(out.get("extra_calls", 0))
            if calls > 1:
                th.take(e, 10 ** 9, calls - 1)
            sc = score(e, out)
            raw_path, sha = store.save_raw(run_id, q["question_id"], e, m,
                                           {"meta": {**base, "prompt": q["question"],
                                                     "location_setting": out.get("location_setting"),
                                                     "model": out.get("model")},
                                            "normalised": out, "score": sc, "response": raw})
            row = {**base, "location_setting": out.get("location_setting"), "model": out.get("model"),
                   "status": "ok", "error": None,
                   **{k: sc[k] for k in ("mentioned", "cited", "google_position", "first_mention_rank", "score",
                                         "answer_box_present", "answer_box_domain", "aio_present", "competitors",
                                         "competitor_domains", "cited_domains", "aio_source_domains")},
                   "answer_excerpt": (out.get("answer_text") or "")[:500], "raw_path": raw_path, "raw_sha256": sha,
                   "latency_s": round(time.monotonic() - t, 2),
                   "cost_usd": round(out["actual_cost_usd"] if out.get("actual_cost_usd") is not None
                                     else settings.unit_cost.get(e, 0) * calls, 5), "calls": calls}
            status = "ok"
        except EngineError as exc:
            row = {**base, "status": "error", "error": str(exc)[:800], "latency_s": round(time.monotonic() - t, 2),
                   "cost_usd": 0.0, "calls": 1}
            status = "error"
        except Exception as exc:  # parsing bug etc.: record, never crash the whole run
            row = {**base, "status": "error", "error": f"{type(exc).__name__}: {exc}"[:800],
                   "latency_s": round(time.monotonic() - t, 2), "cost_usd": 0.0, "calls": 1}
            status = "error"
        store.upsert(row)
        with loglock:
            logf.write(json.dumps({"ts": now(), "level": "INFO" if status == "ok" else "ERROR", **{
                k: row.get(k) for k in ("run_id", "question_id", "engine", "market", "status", "error", "mentioned",
                                        "cited", "google_position", "latency_s", "cost_usd")}}) + "\n")
            logf.flush()
        return (status, q, e, m, row)

    # one worker pool per engine so a slow free tier never blocks the others
    by_engine: dict[str, list] = {}
    for item in todo:
        by_engine.setdefault(item[1], []).append(item)
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, settings.workers) * max(1, len(by_engine))) as ex:
        futs = [ex.submit(one, *item) for items in by_engine.values() for item in items]
        for f in as_completed(futs):
            status, q, e, m, row = f.result()
            stats[status] = stats.get(status, 0) + 1
            if row:
                stats["cost_usd"] += row.get("cost_usd") or 0
            done += 1
            if done % 10 == 0 or done == len(todo) or status == "error":
                progress(f"[{done}/{len(todo)}] {e}/{m} {q['question_id']} -> {status}"
                         + (f" ({row['error'][:120]})" if status == "error" and row else ""))
    logf.close()
    store.finish_run(run_id)
    stats["runtime_s"] = round(time.monotonic() - t0, 1)
    stats["calls_by_engine"] = dict(th.calls)
    stats["cost_usd"] = round(stats["cost_usd"], 4)
    return stats
