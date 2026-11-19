# Data sources and licences

## Data collected

| Source | What | Access | Stored in |
|---|---|---|---|
| Google People also ask and autocomplete (via Serper.dev) | The 100 real creator questions (391 candidates; 65 off-topic rejected, 51 duplicates removed, 124 over a per-topic cap, 100 selected) | Serper.dev API | `data/questions.csv`, `data/raw/collection/` |
| Google organic results, US, UK and India (Serper.dev) | Is incubrix.com in the top 20; who ranks instead | Serper.dev API | `data/raw/<run>/google/` |
| Google AI Overviews, US (SerpApi) | Whether an AI Overview is shown and which sources it quotes | SerpApi API | `data/raw/<run>/aio/` |
| OpenAI, Anthropic, Gemini, Groq | AI answers, citations and competitors named | Official APIs | `data/raw/<run>/<engine>/` |
| incubrix.com (12 pages, robots.txt, sitemap) | Technical audit | Polite crawl: robots.txt respected, 1 request per second | `data/audit/2026-11-18/` |
| PageSpeed Insights | Performance and Core Web Vitals | API, then manual screenshots after the quota ran out | `output/evidence/pagespeed/` |
| W3C Nu HTML Checker | Validation of the fix snippets | validator.w3.org/nu API | `output/fixes/validation/` |
| app.incubrix.com (Free plan) | Product checks behind every product claim | Signed-in browser, by Srikanth | `output/evidence/claims/` |
| Citation-target pages (30) | Whether each already mentions IncuBrix | One fetch per page, robots.txt respected | hashes in `output/citation_plan_page_check.csv` (page copies stay local, not republished) |

Official APIs only. No scraping of search engines or AI assistants, and no logged-in scraping of any site.

## Sources cited in the guide pages

Each page in `output/pages/` lists its sources at the end (platform help pages such as YouTube Help and
Spotify for Creators, competitor pricing pages and independent reviews), with the date they were read.
Competitor prices must be checked again on the day a page is published (`output/pages/claims_to_verify.md`).

## Software

| Package | Licence |
|---|---|
| Python standard library | PSF |
| httpx | BSD-3-Clause |
| pytest (tests only) | MIT |
| openpyxl (workbook export only) | MIT |
