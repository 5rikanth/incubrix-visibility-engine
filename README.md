# IncuBrix Visibility Engine (AEO / SEO / GEO tracker)

Measures whether Google and AI assistants surface **IncuBrix** for the questions creators ask, stores every raw
answer as evidence, scores visibility, and writes a weekly report plus page briefs.

| Engine | What it measures | Access |
|---|---|---|
| `google` | Organic position of incubrix.com, answer box, People also ask (US, UK, India) | Serper.dev API |
| `aio` | Google AI Overview: shown or not, text, sources it quotes (US) | SerpApi |
| `openai` | ChatGPT-family model with live web search: mentions, citations, competitors | OpenAI Responses API |
| `gemini` | Gemini (Google Search grounding only on a paid tier; off in our runs) | Gemini API |
| `perplexity` | Perplexity live-web answer with citations (built and tested, not run: no credits bought) | Perplexity API |
| `groq` | Open model with **no web access** (model knowledge only) | Groq API |
| `claude` | Claude with web search | Anthropic API |

Only official APIs are called, with your own keys. No scraping.

## Setup (Windows, macOS or Linux; Python 3.10+)

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # macOS/Linux: cp .env.example .env   -> then fill in the keys
python -m pytest -q               # tests use a mock engine: no keys, no network
```

## Run

```bash
python -m visibility collect                      # 100 real questions with sources -> data/questions.csv
python -m visibility smoke                        # 1 question through every engine (checks keys + parsing)
python -m visibility run --run-id day1            # full measurement (safe to rerun: finished checks are skipped)
python -m visibility run --run-id day2            # second day
python -m visibility report --run-id day2 --compare day1
python -m visibility brief --question-id q001 --run-id day2
python -m visibility status                       # runs, checks, calls and estimated spend
```

Outputs: `reports/<run>/report.md`, `reports/<run>/visibility.csv` (one row per check, with the path and SHA-256
of its raw API response), `reports/<run>/citations.csv` (domains the answers rely on), `briefs/<id>.md`.

## Audit, fixes, pages and exports

```bash
python -m visibility audit                        # crawl incubrix.com politely (robots.txt, 1 req/s) + PageSpeed -> reports/audit-<date>/
python -m visibility fixes                        # check each fix against the audit evidence and validate its code (W3C Nu, JSON-LD, sitemap, llms.txt)
python -m visibility pages                        # check the 10 guides, write HTML + JSON-LD and claims_to_verify.md
python -m visibility targets --run-id day1        # citation targets from the pages the engines cite
python -m visibility check-pages                  # does each citation target already mention IncuBrix?
python output/src/day_compare.py                  # day 1 vs day 2 stability -> output/day1_vs_day2.md
python output/src/workbook_csv.py                 # output/visibility.csv in the workbook's 02_QUESTIONS columns
```

## Runs in this repository

| Run | When (UTC) | Checks | OK | Cost | Notes |
|---|---|---|---|---|---|
| `day1` | 18 Nov 2026 08:47–10:29 | 800 | 800 | $3.20 | 94 Groq rate-limit errors, recovered by rerunning the same run id |
| `day2` | 19 Nov 2026 02:38–04:17 | 800 | 777 | $3.20 | 23 AI Overview checks hit the SerpApi monthly quota; errors kept in the report |

Raw API responses: `data/raw/<run>/<engine>/<market>/<question_id>.json` (SHA-256 in `reports/<run>/visibility.csv`).
Models used: `gpt-5-mini` (OpenAI, web search forced), `claude-haiku-5-5` (Anthropic, web search), `gemini-3.5-flash-lite`,
`qwen/qwen3.8-27b` (Groq). See `AI_USE.md` and `SOURCES.md`.

## How a check is scored

See `visibility/scoring.py`. IncuBrix is **mentioned** if its name/domain appears in the answer, **cited** if any
source URL is on incubrix.com; Google position is the first incubrix.com result. Competitors are detected from a
list in `visibility/config.py`. Every flag can be checked against the stored raw response.
