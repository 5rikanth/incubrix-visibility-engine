# IncuBrix search and AI visibility: 90-day launch kit

**Start:** Monday 23 November 2026 · **Prepared by:** Srikanth (Growth Engineer assessment, Option 3) · **Status:** ready to run

## 1. Where IncuBrix stands today (measured 18 Nov 2026)

| Measure | Today | Evidence |
|---|---|---|
| Google: incubrix.com in the top 20 (US, UK, India), 100 creator questions | 0 of 300 checks | `reports/day1/report.md` |
| AI answers that mention IncuBrix (ChatGPT-family, Claude, Gemini, Groq, Google AI Overviews) | 0 of 500 | same |
| AI answers that name at least one competitor | 79–93% per engine | same |
| Questions where Google shows an AI Overview | 97 of 100 | same |
| Most-cited sources in AI Overviews | youtube.com (64 answers), reddit.com (46), canva.com (28) | `reports/day1/cited_pages_all.csv` |

**In one line:** creators ask exactly the questions IncuBrix answers, AI answers name competitors almost every
time, and IncuBrix is not yet anywhere in the results.

## 2. Who we target first

Podcasters, coaches and founders who record long-form video or audio and want short clips and posts from it.
They are named on IncuBrix's homepage, IncuBrix's live features (AI clips, transcript editing, captions,
publishing to 8 platforms and podcast apps via RSS, all checked in the app on 19 Nov) solve their job, and 40 of the 100 measured questions are theirs: repurposing (11), clips and Shorts (11),
captions (8), and comparisons such as Descript or OpusClip alternatives (10).

**Not first:** TikTok-scheduling questions (in the app, TikTok is in test mode with private posts only, and there is no scheduling yet), and generic "AI video
generator" questions, where giants dominate.

## 3. Channels and why

| Channel | Why | What we do |
|---|---|---|
| incubrix.com guides | The pages Google and AI assistants read and cite | 10 pages now, 10 more by day 60 |
| Technical SEO / AI crawlability | Pages must be crawlable, indexed and machine-readable before content can rank | The 20 fixes in `output/fixes/` |
| YouTube | The most-cited source in AI Overviews (64 of 100 answers) | One 2–4 minute tutorial per guide |
| Third-party lists and reviews | Pages that several engines already cite | The 30 targets in `output/citation_plan.md` |
| Review directories (G2) | Comparison answers draw on them | Complete the profile; real customer reviews through G2's own flow |

## 4. Owners

| Role | Who at IncuBrix | Time |
|---|---|---|
| Growth owner (runs the plan, the weekly tracker, the report) | Growth Engineer / marketing lead | 1 day/week |
| Web developer (fixes, templates, publishing) | Website developer | 2 days in week 1, then 2–4 h/week |
| Content writer (pages, scripts, updates) | Content marketer | 2 days/week |
| Product owner (confirms every product claim) | Product manager | 1 h/week |
| Partnerships and PR (citation pitches, G2) | Founder or marketing lead | 2 h/week |
| Video (YouTube tutorials) | Creator or content marketer | 1 day/week from week 3 |

## 5. Week by week

| Week | Fix and build | Publish | Earn mentions | Measure |
|---|---|---|---|---|
| 1 (23 Nov) | Developer applies the **high-priority technical fixes** (robots.txt, sitemap, llms.txt, titles and descriptions, structured data, canonical host). Product owner settles the **one true answer** for platforms, scheduling and credits, and the site is updated (insight observation 3; fixes F13–F16). Turn on captions by default (observation 4). | — | Claim the G2 profile | Set up Google Search Console and Bing Webmaster Tools; submit the sitemap. Record the baseline for organic sign-ups (analytics: sign-ups by landing page). |
| 2 | Remaining fixes; `/guides/` section and template | P03 Descript alternatives, P04 OpusClip alternatives, P01 Podcast to clips | Pitch alternatives-list owners (C08–C16) | Weekly tracker run #1 (`python -m visibility run --run-id w2`) |
| 3 | Internal links from homepage and feature pages to guides | P02 Long video to Shorts, P05 Repurposing, P06 Captions | Pitch editorial lists (C01–C07) | Tracker #2; Search Console: indexed pages |
| 4 | — | P07 Text editing, P08 Voice cloning, P09 Multi-platform posting, P10 Avatars | Pitch podcast hosts (C23–C26), repurposing guides (C17–C22) | **Day-30 review** against targets below |
| 5–6 | Programmatic template (one page per creator use case, from the question data) | 2 YouTube tutorials a week (one per guide) | Follow-ups; reply only where welcome | Tracker weekly; rewrite any page that is indexed but not ranking |
| 7–8 | Customer story template with a real, consented customer | 5 new guides from the next question clusters (from `brief` command) | First customer case study to editorial targets | **Day-60 review** |
| 9–10 | Refresh competitor prices and facts on P03, P04 | 5 more guides; YouTube tutorials continue | Second round of pitches with the case study | Tracker weekly; compare weeks |
| 11–12 | Fix what the tracker shows: pages that lose position, answers that describe IncuBrix wrongly | Update the oldest guides | G2 review push (real customers only) | — |
| 13 (15 Feb) | — | — | — | **Day-90 review** and next-quarter plan |

## 6. Targets

Baseline for every target is zero today. These are targets to steer by, not forecasts.

| Measure (from the tracker unless noted) | Day 30 | Day 60 | Day 90 |
|---|---|---|---|
| Technical fixes live | 20 of 20 | — | — |
| Guides published and indexed (Search Console) | 10 | 20 | 25 |
| Measured questions where incubrix.com is in Google's top 20 (US) | 5 | 10 | 15 |
| …in Google's top 10 (US) | 1 | 5 | 10 |
| AI answers that mention IncuBrix (share of assistant checks) | 2% | 5% | 10% |
| AI Overviews that cite incubrix.com or an IncuBrix video | 1 | 3 | 5 |
| Citation targets that list IncuBrix | 2 | 4 | 6 |
| Organic sign-ups from guides (analytics) | baseline recorded | +50% vs baseline | +100% vs baseline |

## 7. Tools and monthly cost

| Tool | Use | Cost |
|---|---|---|
| Google Search Console, Bing Webmaster Tools | Indexing, queries, sitemaps | Free |
| Google Rich Results Test, Schema.org validator, PageSpeed Insights | Validating fixes and pages | Free |
| This visibility engine (`python -m visibility`) | Weekly measurement and reports | See API costs below |
| Serper.dev (Google results, 3 markets) | about 300 searches per weekly run | 2,500 free, then $50 for 50,000 credits (valid 6 months): about $50 per 6 months |
| SerpApi (Google AI Overviews) | 100 searches per weekly run | Free plan has 250/month; Starter $25/month for 1,000 |
| OpenAI API (ChatGPT-family with web search) | 100 checks per run | Measured: $1.24 per run, about $5/month weekly |
| Anthropic API (Claude with web search) | 100 checks per run | Measured: $2.04 per run, about $9/month weekly |
| Gemini API, Groq | 100 checks each per run | Free tiers |
| **Total** | | **about $50 a month** for weekly tracking ($8 Serper + $25 SerpApi + $5 OpenAI + $9 Anthropic), plus staff time |

API prices are from each provider's pricing page in November 2026, and the per-run costs are this engine's own
measurements (`python -m visibility status`).

## 8. Risks and how to handle them

| Risk | What we do |
|---|---|
| Pages claim features that are not live, or the site contradicts itself | Product owner confirms every line in `output/pages/claims_to_verify.md` before publishing; settle the mismatches in insight observation 3 in week 1 |
| AI answers vary from day to day | Judge trends over several weekly runs, never one check; every raw answer is stored with its SHA-256 |
| Pages are not indexed quickly | Sitemap + Search Console inspection; internal links from the homepage; fixes first |
| Comparison pages go out of date or look biased | Monthly fact check of competitor prices; disclosure on every comparison; say where another tool is better |
| Promotion in communities backfires | No brand posting in Reddit or forums; staff take part only with disclosed affiliation where rules allow |
| Search providers change prices or APIs | The engine has one adapter per provider and a mock; swap a provider without changing reports |

## 9. What IncuBrix must provide

- Access to edit incubrix.com (or a developer who can) and to add a `/guides/` section.
- Google Search Console and Bing Webmaster Tools verification for incubrix.com.
- A product owner to confirm claims, and test accounts for reviewers we pitch.
- API keys for the tracker (Serper, SerpApi, OpenAI, Anthropic, Gemini; Groq optional), stored in the tracker's `.env`, never in the repository.
- About $50 a month for tracking; no paid links or paid reviews, ever.
- At least one real customer willing to be named in a case study.
