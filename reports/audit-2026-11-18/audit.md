# Site audit: https://incubrix.com

Run 2026-11-18 (UTC) by `python -m visibility audit`. Raw responses: `data/audit/2026-11-18/raw/`. 12 pages checked. Results: 1 fail, 14 warn, 136 pass.

## Failures and warnings

| Area | Check | Result | URL | Detail | Evidence |
|---|---|---|---|---|---|
| site | /llms.txt present | **fail** | https://incubrix.com/llms.txt | HTTP 404 text/plain; charset=utf-8 | raw/d469052318cc.body |
| site | /llms-full.txt present | **warn** | https://incubrix.com/llms-full.txt | HTTP 404 text/plain; charset=utf-8 | raw/bd33ecf40ccf.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/ | types: none | raw/115eb00f32a7.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/pricing | types: none | raw/a596b6a84012.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/about | types: none | raw/2378aec4bf18.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/how-it-works | types: none | raw/36c6b840655b.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/contact | types: none | raw/48acd0509d42.body |
| page | title present, 15-60 characters | **warn** | https://incubrix.com/waitlist | 61 chars: 'IncuBrix / Every creator deserves a crew. Yours just arrived.' | raw/f09dd7e54beb.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/waitlist | types: none | raw/f09dd7e54beb.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/faq | types: none | raw/ac825b934418.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/team | types: none | raw/8ba145d88655.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/privacy | types: none | raw/3d1de53a59e7.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/terms | types: none | raw/bf1890763b23.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/manifesto | types: none | raw/a9635d34a455.body |
| page | structured data (JSON-LD) | **warn** | https://incubrix.com/careers | types: none | raw/acd4521c8c2a.body |

## Pages

| URL | Status | Title (chars) | Description (chars) | Canonical | H1 | JSON-LD types | Text chars in HTML | Internal links |
|---|---|---|---|---|---|---|---|---|
| https://incubrix.com/ | 200 | 55 | 141 | yes | 1 | - | 4131 | 13 |
| https://incubrix.com/pricing | 200 | 39 | 111 | yes | 1 | - | 2727 | 13 |
| https://incubrix.com/about | 200 | 55 | 121 | yes | 1 | - | 5110 | 13 |
| https://incubrix.com/how-it-works | 200 | 40 | 111 | yes | 1 | - | 2634 | 13 |
| https://incubrix.com/contact | 200 | 28 | 88 | yes | 1 | - | 3033 | 13 |
| https://incubrix.com/waitlist | 200 | 61 | 143 | yes | 1 | - | 4188 | 6 |
| https://incubrix.com/faq | 200 | 43 | 127 | yes | 1 | - | 5059 | 13 |
| https://incubrix.com/team | 200 | 19 | 122 | yes | 1 | - | 2022 | 13 |
| https://incubrix.com/privacy | 200 | 25 | 80 | yes | 1 | - | 17012 | 13 |
| https://incubrix.com/terms | 200 | 27 | 95 | yes | 1 | - | 14781 | 14 |
| https://incubrix.com/manifesto | 200 | 26 | 110 | yes | 1 | - | 2993 | 2 |
| https://incubrix.com/careers | 200 | 54 | 141 | yes | 1 | - | 4497 | 13 |

## All checks

| Area | Check | Result | URL | Detail |
|---|---|---|---|---|
| site | robots.txt present | pass | https://incubrix.com/robots.txt | 3 lines; 1 Sitemap line(s) |
| site | AI and search crawlers allowed on / | pass | https://incubrix.com/robots.txt | all of GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, PerplexityBot, Google-Extended, Googlebot, Bingbot, CCBot, Applebot-Extended may fetch / |
| site | sitemap is valid XML | pass | https://incubrix.com/sitemap.xml | 12 URLs; lastmod on 0/12 |
| site | /llms.txt present | fail | https://incubrix.com/llms.txt | HTTP 404 text/plain; charset=utf-8 |
| site | /llms-full.txt present | warn | https://incubrix.com/llms-full.txt | HTTP 404 text/plain; charset=utf-8 |
| site | one canonical host (http/https, www/non-www) | pass | https://incubrix.com | http://incubrix.com/ -> https://incubrix.com/ (200, 2 hop); http://www.incubrix.com/ -> https://incubrix.com/ (200, 3 hop); https://incubrix.com/ -> https://incubrix.com/ (200, 1 hop); https://www.inc |
| site | unknown URLs return 404 | pass | https://incubrix.com/this-page-should-not-exist-2db7366e | HTTP 404 |
| page | title present, 15-60 characters | pass | https://incubrix.com/ | 55 chars: 'IncuBrix / Create With Purpose. Publish Without Limits.' |
| page | meta description 70-160 characters | pass | https://incubrix.com/ | 141 chars: 'IncuBrix turns one content into clips, captions, voiceovers, and posts for every platform / then publishes and tracks it all from one screen.' |
| page | canonical link | pass | https://incubrix.com/ | ['https://incubrix.com/'] |
| page | not blocked by noindex | pass | https://incubrix.com/ | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/ | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/ | en |
| page | exactly one H1 | pass | https://incubrix.com/ | 1 H1: ['Create With Purpose. Publish Without Limits.'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/ | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/ | types: none |
| page | images have alt text | pass | https://incubrix.com/ | 0 of 13 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/ | 4131 characters of text in the raw HTML; 5914 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/ | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/pricing | 39 chars: 'Pricing / IncuBrix Creator Studio Plans' |
| page | meta description 70-160 characters | pass | https://incubrix.com/pricing | 111 chars: 'Simple, credit-based pricing for your creator business: Free, Starter, Essential, Growth, Scale, and Pro plans.' |
| page | canonical link | pass | https://incubrix.com/pricing | ['https://incubrix.com/pricing'] |
| page | not blocked by noindex | pass | https://incubrix.com/pricing | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/pricing | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/pricing | en |
| page | exactly one H1 | pass | https://incubrix.com/pricing | 1 H1: ['Simple Pricing'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/pricing | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/pricing | types: none |
| page | images have alt text | pass | https://incubrix.com/pricing | 0 of 7 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/pricing | 2727 characters of text in the raw HTML; 2049 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/pricing | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/about | 55 chars: 'About Us / IncuBrix / Building the Future of CreatorOps' |
| page | meta description 70-160 characters | pass | https://incubrix.com/about | 121 chars: 'IncuBrix unifies AI-assisted creation, intelligent repurposing, and multi-platform publishing into one seamless workflow.' |
| page | canonical link | pass | https://incubrix.com/about | ['https://incubrix.com/about'] |
| page | not blocked by noindex | pass | https://incubrix.com/about | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/about | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/about | en |
| page | exactly one H1 | pass | https://incubrix.com/about | 1 H1: ['IncuBrixBuilding the Future of CreatorOps'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/about | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/about | types: none |
| page | images have alt text | pass | https://incubrix.com/about | 0 of 14 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/about | 5110 characters of text in the raw HTML; 2049 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/about | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/how-it-works | 40 chars: 'How IncuBrix Works / From Idea to Impact' |
| page | meta description 70-160 characters | pass | https://incubrix.com/how-it-works | 111 chars: 'See how creators turn ideas into content, reach, and growth with IncuBrix: creation, publishing, and analytics.' |
| page | canonical link | pass | https://incubrix.com/how-it-works | ['https://incubrix.com/how-it-works'] |
| page | not blocked by noindex | pass | https://incubrix.com/how-it-works | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/how-it-works | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/how-it-works | en |
| page | exactly one H1 | pass | https://incubrix.com/how-it-works | 1 H1: ['How IncuBrix Works'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/how-it-works | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/how-it-works | types: none |
| page | images have alt text | pass | https://incubrix.com/how-it-works | 0 of 2 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/how-it-works | 2634 characters of text in the raw HTML; 2049 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/how-it-works | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/contact | 28 chars: 'Contact & Support / IncuBrix' |
| page | meta description 70-160 characters | pass | https://incubrix.com/contact | 88 chars: 'Found a bug, have an idea, or just want to say hi? The IncuBrix team is ready to listen.' |
| page | canonical link | pass | https://incubrix.com/contact | ['https://incubrix.com/contact'] |
| page | not blocked by noindex | pass | https://incubrix.com/contact | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/contact | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/contact | en |
| page | exactly one H1 | pass | https://incubrix.com/contact | 1 H1: ['How can we help you today?'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/contact | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/contact | types: none |
| page | images have alt text | pass | https://incubrix.com/contact | 0 of 3 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/contact | 3033 characters of text in the raw HTML; 3399 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/contact | br |
| page | title present, 15-60 characters | warn | https://incubrix.com/waitlist | 61 chars: 'IncuBrix / Every creator deserves a crew. Yours just arrived.' |
| page | meta description 70-160 characters | pass | https://incubrix.com/waitlist | 143 chars: 'IncuBrix is the customized content studio for podcasters, YouTubers and creators stuck in one format. Creator Studio is live. Start free today.' |
| page | canonical link | pass | https://incubrix.com/waitlist | ['https://incubrix.com/waitlist'] |
| page | not blocked by noindex | pass | https://incubrix.com/waitlist | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/waitlist | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/waitlist | en |
| page | exactly one H1 | pass | https://incubrix.com/waitlist | 1 H1: ['Every creator deserves a crew. Yours just arrived.'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/waitlist | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/waitlist | types: none |
| page | images have alt text | pass | https://incubrix.com/waitlist | 0 of 15 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/waitlist | 4188 characters of text in the raw HTML; 9166 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/waitlist | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/faq | 43 chars: 'FAQ / IncuBrix / Frequently Asked Questions' |
| page | meta description 70-160 characters | pass | https://incubrix.com/faq | 127 chars: 'Everything you need to know about IncuBrix / getting started, features, pricing, brand partnerships, data privacy, and support.' |
| page | canonical link | pass | https://incubrix.com/faq | ['https://incubrix.com/faq'] |
| page | not blocked by noindex | pass | https://incubrix.com/faq | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/faq | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/faq | en |
| page | exactly one H1 | pass | https://incubrix.com/faq | 1 H1: ['Frequently Asked Questions'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/faq | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/faq | types: none |
| page | images have alt text | pass | https://incubrix.com/faq | 0 of 2 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/faq | 5059 characters of text in the raw HTML; 2050 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/faq | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/team | 19 chars: 'Our Team / IncuBrix' |
| page | meta description 70-160 characters | pass | https://incubrix.com/team | 122 chars: 'Meet the IncuBrix leadership and advisory team building the future of creator operations and AI-powered content platforms.' |
| page | canonical link | pass | https://incubrix.com/team | ['https://incubrix.com/team'] |
| page | not blocked by noindex | pass | https://incubrix.com/team | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/team | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/team | en |
| page | exactly one H1 | pass | https://incubrix.com/team | 1 H1: ['Meet the team building the future of creator operations'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/team | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/team | types: none |
| page | images have alt text | pass | https://incubrix.com/team | 0 of 4 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/team | 2022 characters of text in the raw HTML; 2050 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/team | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/privacy | 25 chars: 'Privacy Policy / IncuBrix' |
| page | meta description 70-160 characters | pass | https://incubrix.com/privacy | 80 chars: 'How IncuBrix collects, uses, and protects your data. Last updated 24 March 2026.' |
| page | canonical link | pass | https://incubrix.com/privacy | ['https://incubrix.com/privacy'] |
| page | not blocked by noindex | pass | https://incubrix.com/privacy | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/privacy | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/privacy | en |
| page | exactly one H1 | pass | https://incubrix.com/privacy | 1 H1: ['Privacy Policy'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/privacy | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/privacy | types: none |
| page | images have alt text | pass | https://incubrix.com/privacy | 0 of 2 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/privacy | 17012 characters of text in the raw HTML; 2050 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/privacy | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/terms | 27 chars: 'Terms of Service / IncuBrix' |
| page | meta description 70-160 characters | pass | https://incubrix.com/terms | 95 chars: 'The agreement between IncuBrix Pte. Ltd. and users of the platform. Last updated 24 March 2026.' |
| page | canonical link | pass | https://incubrix.com/terms | ['https://incubrix.com/terms'] |
| page | not blocked by noindex | pass | https://incubrix.com/terms | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/terms | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/terms | en |
| page | exactly one H1 | pass | https://incubrix.com/terms | 1 H1: ['Terms of Service'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/terms | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/terms | types: none |
| page | images have alt text | pass | https://incubrix.com/terms | 0 of 2 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/terms | 14781 characters of text in the raw HTML; 2050 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/terms | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/manifesto | 26 chars: 'What we believe — IncuBrix' |
| page | meta description 70-160 characters | pass | https://incubrix.com/manifesto | 110 chars: 'A short letter from the people building IncuBrix. Five beliefs about creators, their hours, and their Sundays.' |
| page | canonical link | pass | https://incubrix.com/manifesto | ['https://incubrix.com/manifesto'] |
| page | not blocked by noindex | pass | https://incubrix.com/manifesto | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/manifesto | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/manifesto | en |
| page | exactly one H1 | pass | https://incubrix.com/manifesto | 1 H1: [''] |
| page | Open Graph title/description/image | pass | https://incubrix.com/manifesto | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/manifesto | types: none |
| page | images have alt text | pass | https://incubrix.com/manifesto | 0 of 0 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/manifesto | 2993 characters of text in the raw HTML; 10631 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/manifesto | br |
| page | title present, 15-60 characters | pass | https://incubrix.com/careers | 54 chars: 'Careers / IncuBrix, Build the Creator Operating System' |
| page | meta description 70-160 characters | pass | https://incubrix.com/careers | 141 chars: 'Join the team building the Creator Operating System. Open engineering roles, a creator-obsessed culture, and a mission to end The Second Job.' |
| page | canonical link | pass | https://incubrix.com/careers | ['https://incubrix.com/careers'] |
| page | not blocked by noindex | pass | https://incubrix.com/careers | no robots meta |
| page | mobile viewport | pass | https://incubrix.com/careers | width=device-width, initial-scale=1.0 |
| page | html lang | pass | https://incubrix.com/careers | en |
| page | exactly one H1 | pass | https://incubrix.com/careers | 1 H1: ['Build the operating system the creator economy runs on.'] |
| page | Open Graph title/description/image | pass | https://incubrix.com/careers | has og:description, og:image, og:title, og:type, og:url |
| page | structured data (JSON-LD) | warn | https://incubrix.com/careers | types: none |
| page | images have alt text | pass | https://incubrix.com/careers | 0 of 2 images without alt |
| page | content readable without JavaScript | pass | https://incubrix.com/careers | 4497 characters of text in the raw HTML; 5258 bytes of inline script |
| page | compressed response | pass | https://incubrix.com/careers | br |
