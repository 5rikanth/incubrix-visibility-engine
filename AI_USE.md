# AI use, tools and costs

Disclosed for the IncuBrix Growth Engineer assessment (Option 3). All amounts in USD.

## AI used to build this work

| Tool | Used for | Human check |
|---|---|---|
| Claude (Anthropic, Claude Opus 5.5, as a coding and writing agent) | Wrote the engine code and tests, the audit and fix validators, the 20 fix snippets, the 10 guide drafts, the citation plan, the insight and launch kit, and the analysis scripts (`output/src/`) | Srikanth ran every command on his own laptop, read the outputs and reports, and did all checks inside the IncuBrix app himself |

No AI tool wrote the measured data. Every number in the reports comes from stored API responses in `data/raw/`.

## AI systems measured (the subject of the study, not helpers)

| Engine | Model | Why |
|---|---|---|
| OpenAI Responses API with web search | `gpt-5-mini-2025-08-07` | ChatGPT-family answers with live citations |
| Anthropic Messages API with web search | `claude-haiku-5-5` | Claude answers with live citations |
| Gemini API | `gemini-3.5-flash-lite` | Gemini answers (grounding needs a paid tier, so it was off) |
| Groq | `qwen/qwen3.8-27b` | An open model with no web access, as a stand-in for Perplexity |
| Google AI Overviews via SerpApi | — | Google's own AI answer and its sources |

Perplexity was built and tested in the engine but not run: Perplexity API credits were not bought (budget rule).

## Manual work

| Work | Who | About |
|---|---|---|
| Running the engine, the audit and the fix validation on a Windows laptop | Srikanth | 2 h over 3 days |
| PageSpeed Insights screenshots (the PSI API quota ran out), 22 screenshots in `output/evidence/pagespeed/` | Srikanth | 30 min |
| Checks inside app.incubrix.com on the Free plan (upload, clips, transcript, captions, publishing screen, voice clone, AI Video Producer, billing), 30 files in `output/evidence/claims/` | Srikanth | 1.5 h |
| Test video for the app (2:43, made with espeak-ng; no real person) | Claude script, run by Srikanth | 10 min |

Nothing was published, posted or bought in the IncuBrix app, and no community, prospect or reviewer was contacted.

## Money spent

| Service | Spent | Notes |
|---|---|---|
| OpenAI API | $2.44 | prepaid credit, auto-recharge off |
| Anthropic API | $4.04 | prepaid credit, auto-recharge off |
| Serper.dev | $0 | 603 of 2,500 free searches |
| SerpApi | $0 | free plan, 250 searches a month (used up on day 2) |
| Gemini API, Groq, PageSpeed Insights, W3C Nu checker | $0 | free tiers |
| **Total** | **$6.48** | the engine's own estimate is $6.48 (`python -m visibility status`) |
