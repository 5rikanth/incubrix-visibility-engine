# IncuBrix Visibility Engine (AEO / SEO / GEO tracker)

Measures whether Google and AI assistants surface **IncuBrix** for the questions creators ask, stores every raw
answer as evidence, scores visibility, and writes a weekly report plus page briefs.

| Engine | What it measures | Access |
|---|---|---|
| `google` | Organic position of incubrix.com, answer box, People also ask (US, UK, India) | Serper.dev API |
| `aio` | Google AI Overview: shown or not, text, sources it quotes (US) | SerpApi |
| `openai` | ChatGPT-family model with live web search: mentions, citations, competitors | OpenAI Responses API |
| `gemini` | Gemini with Google Search grounding | Gemini API |
| `perplexity` | Perplexity live-web answer with citations | Perplexity API |
| `groq` | Open model with **no web access** (model knowledge only) | Groq API |
| `claude` | Optional: Claude with web search | Anthropic API |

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

## How a check is scored

See `visibility/scoring.py`. IncuBrix is **mentioned** if its name/domain appears in the answer, **cited** if any
source URL is on incubrix.com; Google position is the first incubrix.com result. Competitors are detected from a
list in `visibility/config.py`. Every flag can be checked against the stored raw response.
