# PageSpeed Insights: https://incubrix.com/, 18 Nov 2026, 17:24 IST

Run by hand on pagespeed.web.dev, because the PageSpeed API's free daily quota was used up (HTTP 429, see
`reports/audit-2026-11-18/audit.md`). Lighthouse 13.6.0, emulated Moto G Power, slow 4G.

| Measure | Result |
|---|---|
| Field data (real Chrome users, 28 days) | Core Web Vitals assessment **failed**: LCP 2.5 s (needs improvement), CLS 0.01 (good), INP N/A, FCP 2 s |
| Lab scores | Performance 87, Accessibility 100, Best Practices 96, SEO 100, Agentic Browsing 2/2 |
| Lab metrics | FCP 1.7 s, **LCP 4.0 s (poor)**, TBT 40 ms, CLS 0, Speed Index 1.7 s |
| Top insights | Improve image delivery (est. 547 KiB savings); render-blocking requests (est. 730 ms); cache lifetimes (7 KiB); LCP request discovery; browser errors logged to the console |

## Mobile (files `*_home_mobile_*`)

(see table above)

## Desktop (files `*_home_desktop_*`)

| Measure | Result |
|---|---|
| Field data (28 days) | Core Web Vitals **passed**: LCP 1.6 s, CLS 0.1 (borderline), FCP 1.5 s, INP N/A |
| Lab scores | Performance 89, Accessibility 100, Best Practices 96, SEO 100, Agentic Browsing 2/2 |
| Lab metrics | FCP 0.5 s, LCP 0.5 s, **TBT 280 ms (needs improvement)**, CLS 0, Speed Index 0.8 s |
| Top insights | Render-blocking requests (170 ms), image delivery (719 KiB), **total page weight 88,459 KiB (about 86 MB)**, images without explicit width and height, unused JavaScript (74 KiB), 5 long main-thread tasks, browser console errors |

**What this means for the fixes:** mobile LCP (4.0 s lab, 2.5 s field) and the 86 MB page weight are the main speed
problems; F11 (image dimensions) is confirmed by the "Image elements do not have explicit width and height"
diagnostic, and image compression / lighter hero media should be added to it.

## /pricing, mobile (files `*_pricing_mobile_*`), 17:30 IST

| Measure | Result |
|---|---|
| Field data | Not enough data for this URL; PageSpeed shows **origin** data (whole site): Core Web Vitals passed, LCP 2 s, CLS 0, FCP 1.8 s, TTFB 0.7 s |
| Lab scores | Performance 99, Accessibility 98, Best Practices 100, SEO 100, Agentic Browsing 2/2 |
| Lab metrics | FCP 1.5 s, LCP 1.5 s, TBT 80 ms, CLS 0.001, Speed Index 1.6 s |
| Top insights | Render-blocking requests (730 ms), image delivery (98 KiB), images without explicit width and height, unused JavaScript (74 KiB) |
| Accessibility | "Heading elements are not in a sequentially-descending order" |

## /pricing, desktop (files `*_pricing_desktop_*`), 17:30 IST

| Measure | Result |
|---|---|
| Field data | Origin data (whole site): Core Web Vitals passed, LCP 1.3 s, CLS 0.08, FCP 1.2 s, TTFB 0.7 s |
| Lab scores | Performance 97, Accessibility 94, Best Practices 100, SEO 100, Agentic Browsing 2/2 |
| Lab metrics | FCP 0.4 s, LCP 0.4 s, TBT 140 ms, CLS 0.001, Speed Index 0.6 s |
| Top insights | Render-blocking requests (180 ms), image delivery (362 KiB), images without explicit width and height, unused JavaScript (74 KiB) |
| Accessibility | Insufficient colour contrast; headings not in sequentially-descending order |

**Summary:** the pricing page is fast on both devices; the speed problem is the homepage's heavy media (about 86 MB,
mobile LCP 4.0 s). Images without width and height appear on every page tested (fix F11).
