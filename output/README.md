# Main output (Option 3: AEO, SEO and GEO)

| Item | File | Made by |
|---|---|---|
| Visibility baseline (one row per question, workbook columns) | `visibility.csv`, with per-engine detail in `visibility_detail.csv` | `python output/src/workbook_csv.py` |
| Day 1 vs day 2 stability | `day1_vs_day2.md`, `day1_vs_day2.csv` | `python output/src/day_compare.py` |
| Raw answers and their SHA-256 | `../data/raw/`, indexed by `../reports/<run>/visibility.csv` | `python -m visibility run` |
| 10 publish-ready pages | `pages/P01..P10-*.md` (source), `pages/html/*.html` (ready to paste), `pages/html/*.jsonld.json` | written by me with Claude; built and checked by `python -m visibility pages` |
| Page checks | `pages/checks.md` (all pass), `pages/claims_to_verify.md` | `python -m visibility pages` |
| 30 citation targets | `citation_plan.md`, `citation_plan.csv`, `citation_plan_page_check.csv` | `python -m visibility targets` + `output/src/citation_plan.py` |
| Site audit | `../reports/audit-2026-11-18/audit.md`, raw responses in `../data/audit/2026-11-18/` | `python -m visibility audit` |
| 20 technical fixes | `fixes/validation.md` (evidence + validation), `fixes/fixes.csv` (workbook columns), `fixes/code/` (ready to paste) | `python -m visibility fixes` |
| 5 observations, 3 opportunities | `insight.md` | my review of the site, checks in the app (19 Nov) and the day-1 data |
| Product evidence | `evidence/claims/` (30 screenshots and notes, `FINDINGS.md`), `evidence/pagespeed/` | taken by me in app.incubrix.com and PageSpeed Insights |
| 90-day launch kit | `launch_kit.md` | written from the day-1 data |

## Publishing the pages

Each `pages/html/<slug>.html` is a complete page: `<title>`, meta description, canonical, Open Graph tags,
JSON-LD (Article, FAQPage, BreadcrumbList) and the article body. To publish on incubrix.com, put the `<article>`
inside the site's normal header and footer and keep the `<head>` tags. The proposed URLs are
`https://incubrix.com/guides/<name>` (extensionless, like the rest of incubrix.com: Vercel serves
`guides/<name>.html` at that URL), and the pages link to each other with relative links.

Product claims were checked in the app on 19 November 2026: `pages/claims_to_verify.md` marks each as verified,
partly verified or not claimed, with its screenshot. Recheck any open line before the page goes live.
Competitor prices were taken from the vendors' pricing pages (via the sources listed on each page) in November
2026; recheck them on publication day.

FAQPage markup is valid schema.org, but since 2023 Google shows FAQ rich results only for a small set of
authoritative government and health sites. It is included because it states the questions and answers
clearly for search engines and AI assistants, not to win a rich result.
