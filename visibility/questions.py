"""Collect real creator questions with a recorded source for each one.

Sources (official API, Serper.dev):
  google_autocomplete  Google's suggestions for a seed phrase (what people actually type)
  people_also_ask      Questions Google shows in "People also ask" for the seed (with the page that answers it)
Optional: data/questions_manual.csv (question, source_url, source_type) for questions found by hand
(e.g. Reddit threads); a row without a source_url is rejected.

Selection is deterministic: filter to in-scope questions, drop navigational/junk queries and near-duplicates,
then take an even spread across categories until the target count is reached.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from .providers import serper_autocomplete, google_serper
from .store import now

SEEDS = [
    "how to turn podcast into clips", "how to repurpose long videos", "how to repurpose content",
    "how to make youtube shorts from long videos", "how to add captions to videos", "best ai video editor",
    "best ai clip generator", "ai tool to turn video into shorts", "how to edit video with ai",
    "edit video by editing text", "best auto caption app", "how to add subtitles automatically",
    "ai voiceover for youtube", "how to clone my voice for videos", "ai avatar video generator",
    "how to schedule posts to youtube and instagram", "how to post to all social media at once",
    "best tool to schedule tiktok posts", "how to grow on youtube shorts", "how to go viral on instagram reels",
    "how to grow a podcast", "best ai tools for content creators", "opus clip alternatives",
    "descript alternatives", "opus clip vs", "descript vs", "how to make faceless youtube videos",
    "text to video ai", "how to write youtube scripts with ai", "how to track social media analytics",
]

IN_SCOPE = re.compile(r"\b(video|videos|clip|clips|short|shorts|reel|reels|podcast|caption|captions|subtitle|"
                      r"subtitles|edit|editing|editor|repurpose|repurposing|youtube|tiktok|instagram|content|"
                      r"voice|voiceover|avatar|script|schedule|scheduling|post|posts|creator|creators|opus|"
                      r"descript|capcut|vizard|veed|faceless|viral|grow|social media|transcript)\b", re.I)
JUNK = re.compile(r"\b(login|log in|sign in|sign up|apk|mod|crack|download|reddit|near me|jobs?|salary|"
                  r"customer service|phone number|promo|coupon|discount code|stock|ipo|net worth)\b", re.I)
# Not winnable by a creator tool: monetisation maths, platform trivia, viewer-side or device-specific how-tos.
OFF_TARGET = re.compile(r"(\$\s?\d|\bmake money\b|\bmoney\b|\bmonetiz|\bearn\b|\bhow much does\b|\bconsidered viral\b|"
                        r"\b\d+[ -]\d+[ -]?\d*\s+rule\b|\brule (for|on) (instagram|youtube|tiktok|social)\b|"
                        r"\bactivate subtitles\b|\biphone\b|\bcamera roll\b|\billegal\b|\btoo late\b|"
                        r"\bwithout making videos\b|\bhow many (youtube )?views\b|\b\d+m\b|\bturn off\b|\bhashtags?\b|"
                        r"\bbest time\b|\bexcel\b|\bchrome\b)", re.I)
# Questions where a creator tool (like IncuBrix) can be the answer get priority.
PRODUCT_INTENT = re.compile(r"\b(tool|tools|app|apps|software|ai|generator|editor|platform|best|alternative|"
                            r"alternatives|vs|automatic|automatically|auto|free|turn|convert|repurpose|clip|clips|"
                            r"schedule|scheduler|caption|captions|subtitle|subtitles|voice|avatar|script)\b", re.I)
MAX_PER_TOPIC = 2

CATEGORIES = [
    ("comparison", re.compile(r"\b(vs|versus|alternative|alternatives|compare|comparison|better than)\b", re.I)),
    ("best_tool", re.compile(r"\b(best|top|which|recommend|free)\b.*\b(tool|tools|app|apps|software|ai|editor|"
                             r"generator|platform)\b|\b(tool|app|software)\b.*\bbest\b", re.I)),
    ("captions", re.compile(r"\b(caption|captions|subtitle|subtitles|transcri)\w*", re.I)),
    ("repurposing", re.compile(r"\b(repurpos\w*|podcast\w*.*\b(clip|short)\w*|long.*(short|clip)\w*|turn\b.*\binto)\b",
                               re.I)),
    ("clips_shorts", re.compile(r"\b(clip|clips|shorts|reels?|short-form|short form)\b", re.I)),
    ("voice_avatar", re.compile(r"\b(voice\w*|avatar\w*|faceless|text to video|text-to-video)\b", re.I)),
    ("publishing", re.compile(r"\b(schedul\w*|post\w*|publish\w*|upload\w*|cross-?post\w*)\b", re.I)),
    ("growth", re.compile(r"\b(grow\w*|viral|views|subscribers|followers|algorithm|analytics|engagement)\b", re.I)),
    ("editing", re.compile(r"\b(edit\w*|editor|script\w*)\b", re.I)),
]


def categorise(q: str) -> str:
    for name, rx in CATEGORIES:
        if rx.search(q):
            return name
    return "other"


def normalise(q: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", q.lower()).strip()


STOP = {"a", "an", "the", "to", "for", "of", "in", "on", "my", "your", "and", "or", "with", "is", "are", "do",
        "i", "you", "can", "how", "what", "best"}


def _tokens(q: str) -> set:
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in normalise(q).split() if w not in STOP}


def near_dup(a: str, b: str) -> bool:
    """Same question in other words: plural/article differences, e.g. 'add captions to videos' ~ 'add a caption to video'."""
    ta, tb = _tokens(a), _tokens(b)
    return bool(ta and tb) and len(ta & tb) / len(ta | tb) >= 0.8


def acceptable(q: str) -> bool:
    words = q.split()
    return bool(3 <= len(words) <= 16 and q.isascii() and IN_SCOPE.search(q) and not JUNK.search(q)
                and not OFF_TARGET.search(q))


def topic_key(q: str) -> str:
    """Rough topic signature used to cap near-identical variants ('how to grow a podcast fast/on spotify/...')."""
    verbs = {"track", "check", "find", "measure", "monitor", "see", "get", "make", "use", "do", "create", "know"}
    t = [w for w in normalise(q).split() if w not in STOP and w not in verbs and not w.isdigit()]
    return " ".join(sorted(t[:2]))


def collect(settings, store, seeds=None, market="us") -> list[dict]:
    """Call Serper autocomplete + search for each seed; return candidate rows (with sources). Raw saved."""
    seeds = seeds or SEEDS
    cands, ts = [], now()
    for i, seed in enumerate(seeds):
        sugg, raw_a = serper_autocomplete(seed, market, settings)
        store.save_raw("collection", f"seed{i:02d}", "autocomplete", market, {"seed": seed, "response": raw_a})
        for s in sugg:
            cands.append({"question": s.strip(), "source_type": "google_autocomplete",
                          "source_detail": f"Google autocomplete via Serper, gl={market}, seed='{seed}'",
                          "source_url": f"https://www.google.com/search?q={s.strip().replace(' ', '+')}",
                          "collected_at": ts, "seed": seed})
        out, raw_s = google_serper(seed, market, settings)
        store.save_raw("collection", f"seed{i:02d}", "search", market, {"seed": seed, "response": raw_s})
        for q, src in zip(out["paa"], out["paa_sources"] + [{}] * len(out["paa"])):
            cands.append({"question": q.strip(), "source_type": "people_also_ask",
                          "source_detail": f"Google People also ask via Serper, gl={market}, query='{seed}'",
                          "source_url": src.get("url", ""), "collected_at": ts, "seed": seed})
    return cands


def load_manual(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("question") and r.get("source_url"):
                rows.append({"question": r["question"].strip(), "source_type": r.get("source_type") or "manual",
                             "source_detail": r.get("source_detail") or "found by hand",
                             "source_url": r["source_url"], "collected_at": r.get("collected_at") or now(),
                             "seed": ""})
    return rows


def select(cands: list[dict], target: int = 100) -> list[dict]:
    pool, per_topic = [], {}
    # product-intent questions first, then PAA before autocomplete (stable, deterministic order)
    pri = {"manual": 0, "people_also_ask": 1, "google_autocomplete": 2}
    for c in sorted(cands, key=lambda c: (0 if PRODUCT_INTENT.search(c["question"]) else 1,
                                          pri.get(c["source_type"], 3), c["seed"], c["question"])):
        q = c["question"]
        if not acceptable(q) or any(near_dup(q, p["question"]) for p in pool):
            continue
        tk = topic_key(q)
        if per_topic.get(tk, 0) >= MAX_PER_TOPIC:
            continue
        per_topic[tk] = per_topic.get(tk, 0) + 1
        pool.append({**c, "category": categorise(q)})
    by_cat: dict[str, list] = {}
    for c in pool:
        by_cat.setdefault(c["category"], []).append(c)
    chosen, i = [], 0
    cats = sorted(by_cat, key=lambda k: -len(by_cat[k]))
    while len(chosen) < target and any(by_cat.values()):
        cat = cats[i % len(cats)]
        if by_cat[cat]:
            chosen.append(by_cat[cat].pop(0))
        i += 1
    for n, c in enumerate(chosen, 1):
        c["question_id"] = f"q{n:03d}"
    return chosen


FIELDS = ["question_id", "question", "category", "source_type", "source_detail", "source_url", "collected_at", "seed"]


def write_questions(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_questions(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_candidates(cands: list[dict], path: Path) -> None:
    path.write_text(json.dumps(cands, indent=1, ensure_ascii=False), encoding="utf-8")
