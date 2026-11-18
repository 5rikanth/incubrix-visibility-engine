"""Builds output/citation_plan.md and output/citation_plan.csv from the engine's measured data
(reports/day1/targets30_selected.json, made from reports/day1/cited_pages_all.csv) plus the written angle for each
target. Run from the repository root:  python output/src/citation_plan.py
"""
import csv
import json
from pathlib import Path

SEL = Path("reports/day1/targets30_selected.json")

# Product claims used in the angles come from incubrix.com (checked 17 Nov 2026) and must be confirmed in the
# product before anyone pitches them: transcript-based editing, AI clips from long videos, captions, voice
# cloning, avatar videos, publishing to several platforms, a free plan (300 credits/month on the pricing page).
PLAN = {
    "techradar.com/best/free-video-editing-software": (
        "Editorial 'best of' list", "Our page P03 (free and paid Descript alternatives)",
        "Ask the reviewer to test IncuBrix's free plan as the 'edit by transcript, then clip and post' pick. "
        "Offer a reviewer account and a 2-minute sample project. The list is about free tools, so lead with what "
        "the free plan includes."),
    "zapier.com/blog/best-ai-video-generator": (
        "Editorial 'best of' list", "P02, P05",
        "Zapier's lists are organised by the job a tool does. Pitch IncuBrix for the 'turn long recordings into clips' "
        "job, with a reproducible test (one 20-minute video into clips) the writer can run."),
    "zapier.com/blog/best-video-editing-software": (
        "Editorial 'best of' list", "P03",
        "Same publisher, different list: pitch transcript-based editing for non-editors (podcasters, coaches). "
        "Mention the free plan so it fits the 'including free options' framing."),
    "creativebloq.com/features/so-what-are-the-best-ai-video-generators-and-how-do-they-compare-on-price": (
        "Editorial comparison", "P05",
        "Price comparison: send a clear per-plan table (credits, price, what one credit buys). Our pricing-page "
        "credit wording must be fixed first (observation 3), or the comparison will be wrong."),
    "cnet.com/tech/services-and-software/best-ai-video-generators": (
        "Editorial review", "P02",
        "The page tests the big generation models (its title says so). The angle is a 'workflow tool' mention: tools "
        "that turn existing footage into finished posts. Pitch the author with a review account."),
    "pcmag.com/picks/the-best-video-editing-software": (
        "Editorial review", "P03",
        "PCMag publishes in-depth tested reviews. Pitch a review to its software editors. It is a long shot, so "
        "prepare a press kit (screenshots, plan table, feature list with availability dates)."),
    "impactplus.com/learn/ai-tools-for-content-creation": (
        "Editorial 'top tools' list", "P05, P10",
        "Marketing-agency audience. Pitch IncuBrix as one studio for script-to-clip-to-post, with one customer "
        "example (needs a real, consented case study: observation 5)."),
    "spokenly.app/blog/descript-alternative": (
        "Vendor 'alternatives by use case' list", "P03",
        "The page is organised by use case (title: '5 Tools by Use Case'). Ask the author to add 'repurpose a long "
        "video into clips' as a use case with IncuBrix as the example. Cited by AI Overview, Claude and Google for 5 "
        "Descript questions."),
    "happyscribe.com/blog/best-descript-alternatives-2026": (
        "Vendor comparison", "P03",
        "Happy Scribe is a transcription vendor, so inclusion is less likely. Offer a factual comparison row "
        "(transcript editing, clips, publishing, price) they can verify. If they decline, our own P03 competes "
        "for the same questions."),
    "eesel.ai/blog/descript-alternatives": (
        "Hands-on review ('I tried 7...')", "P03",
        "First-person testing format: offer a free account for a hands-on test, plus a sample long video so the "
        "result is comparable with the 7 tools already tested."),
    "meetjamie.ai/blog/descript-alternatives": (
        "Vendor 'top 10' list", "P03",
        "A 10-tool list. Pitch IncuBrix as the creator-focused all-in-one option, with a verified feature list."),
    "g2.com/products/descript/competitors/alternatives": (
        "Review directory", "P03",
        "Claim and complete IncuBrix's G2 profile in the same category as Descript, then ask real customers for "
        "reviews through G2's own review-request flow. G2 only lists alternatives that have reviews. Never offer "
        "rewards that break G2's rules."),
    "academy.techpresso.co/reviews/is-descript-worth-it": (
        "Pricing review", "P03",
        "Cited by AI Overview and Claude for 'Descript vs CapCut' and 'is Descript worth it'. Pitch a matching "
        "'Is IncuBrix worth it?' review (Techpresso runs a review series) with transparent plan pricing."),
    "ssemble.com/blog/opus-clip-alternative-free-2026": (
        "Vendor 'alternatives' list", "P04",
        "Cited for 'opus clip alternative for hindi' and 'free no watermark'. Lead with whatever IncuBrix supports "
        "for Hindi and watermark-free export on the free plan, only if both are confirmed in the product."),
    "academy.techpresso.co/reviews/is-opus-clip-worth-it": (
        "Product review", "P04",
        "Same publisher as the Descript review: pitch both reviews together and add IncuBrix as a named "
        "alternative in the 'who should pick something else' section."),
    "ngram.com/blog/opus-clip-alternatives-tested": (
        "Tested list", "P04",
        "India-relevant ('Hindi' question). Offer a test on a Hindi or Hinglish clip. This is the strongest angle "
        "if Hindi captions work well (verify first)."),
    "blog.hubspot.com/blog/tabid/6307/bid/27256/5-creative-ways-to-recycle-content.aspx": (
        "Authority how-to (evergreen)", "P05",
        "The URL dates from an old post with a current title, so HubSpot updates it. Offer original data, not a product plug: for example how many clips "
        "and posts one 30-minute recording yields with IncuBrix (from real usage data IncuBrix holds)."),
    "livestorm.co/blog/repurpose-content": (
        "How-to list", "P05",
        "Webinar platform: the angle is 'turn a webinar recording into clips and posts' as a step, with IncuBrix "
        "as the tool example. It is a natural partner fit."),
    "neilpatel.com/blog/does-repurposing-content-work-heres-a-data-driven-answer": (
        "Data-driven article", "P05",
        "The article is about data. Offer a dataset or study (repurposed clips vs originals: views, time saved) "
        "that can be cited. Only when IncuBrix has real, shareable numbers."),
    "searchengineland.com/guide/content-repurposing": (
        "Industry guide", "P05, P10",
        "Search Engine Land accepts expert contributions. Pitch a contributed article on 'repurposing for AI "
        "search' (how answer engines pick sources), written by an IncuBrix expert under their own name."),
    "sproutsocial.com/insights/repurposing-content-for-social-media": (
        "Authority how-to", "P05, P09",
        "Cited by Claude, Google and OpenAI for 3 repurposing questions. Offer a short expert quote and "
        "a workflow screenshot for the tools part of the guide."),
    "postplanify.com/blog/best-content-repurposing-tools": (
        "Vendor 'best tools' list", "P05",
        "Cited by AI Overview and Claude for 'effective tools for repurposing content'. Request inclusion with "
        "a verified feature summary. 15 slots make it a realistic add."),
    "acast.com/en/blog/the-ultimate-guide-to-growing-your-podcast-audience-in-2026": (
        "Platform guide (podcast host)", "P01, P07",
        "Cited by three assistants for 'how to grow a podcast'. The angle is a partner integration or a "
        "co-written 'video clips for audio podcasts' section. A partnership needs business development, not a "
        "cold pitch."),
    "libsyn.com/blog/how-to-grow-your-podcast-audience-from-0-to-10000": (
        "Platform guide (podcast host)", "P01, P07",
        "Same approach as Acast: offer Libsyn podcasters a workflow guide (episode to clips) for their blog or "
        "help centre."),
    "buzzsprout.com/blog/podcast-marketing": (
        "Platform guide (podcast host)", "P07",
        "Podcast host with a large marketing blog. Pitch a guest tip or tool mention for the video-clips step, with a "
        "Buzzsprout-specific workflow (episode upload to clips)."),
    "listennotes.help/article/70-how-to-create-a-podcast-clip-for-free": (
        "Help article", "P01",
        "Cited by AI Overview, Claude and Google for 'how do I clip audio from a podcast'. The angle is a free "
        "alternative for video clips from a podcast episode, if the free plan supports it. A long shot: it is a "
        "help article about their own feature."),
    "typito.com/blog/best-caption-generator-apps-transform-your-videos-with-these-8-best-caption-generator-app": (
        "Vendor 'best apps' list", "P06",
        "Cited for 4 caption questions. Request inclusion as the option that captions and clips in one step."),
    "reddit.com/r/editors/comments/1r2yi48/alternative_to_descript_for_text_based": (
        "Community thread", "P03",
        "Do not post promotional replies. r/editors is for professional editors and strict on self-promotion. "
        "Action: none on this thread. Make P03 answer the thread's exact question (text-based editing and "
        "transcription), and let users mention IncuBrix on their own."),
    "reddit.com/r/podcasting/comments/14zzbpk/how_do_yall_feel_about_opus_clips": (
        "Community thread", "P04",
        "An older thread that is still cited. Do not reply as a brand to old threads. Instead, an IncuBrix staff member "
        "with a disclosed affiliation may join new r/podcasting discussions only where the rules allow it. "
        "The P04 page covers the same comparison."),
    "reddit.com/r/NewTubers/comments/1kcv90k/ai_video_tool_to_cutup_long_videos_into_shorts": (
        "Community thread", "P02",
        "Cited by Google for 4 'long video to Shorts' questions. Same rule: no brand posting. Track it as a "
        "signal of the exact wording creators use, and make P02's first two sentences answer it."),
}


def main():
    rows = json.loads(SEL.read_text(encoding="utf-8"))
    chk_path = Path("output/citation_plan_page_check.csv")
    chk = {r["url"]: r for r in csv.DictReader(open(chk_path, encoding="utf-8"))} if chk_path.exists() else {}
    out = []
    for i, r in enumerate(rows, 1):
        key = next(k for k in PLAN if k in r["url"])
        kind, page, angle = PLAN[key]
        why = (f"Cited by {r['engines']} engine(s) ({r['engine_list'].replace(';', ', ')}) for {r['questions']} of "
               f"our 100 questions on {r['evidence'].split('/')[0]}; no engine named IncuBrix in any of these answers.")
        c = chk.get(r["url"])
        if c:
            st = str(c.get("status"))
            why += (" Page checked " + c["checked_at"][:10] + ": it does not mention IncuBrix." if st == "200" and
                    c.get("mentions_incubrix") == "False" else f" Page check {c['checked_at'][:10]}: {st} (not read).")
        out.append({"item_id": f"C{i:02d}", "type": "Citation target", "target_question_ids": r["question_ids"],
                    "title_or_page_url": r["url"], "draft_or_evidence_url":
                    "reports/day1/cited_pages_all.csv; raw: data/raw/" + r["evidence"].split(";")[0] + ".json",
                    "why_it_matters": why, "angle_or_schema": f"[{kind}] {angle} Supports: {page}.",
                    "sources_cited": r["title"], "status": "Ready"})
    with open("output/citation_plan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    L = ["# Citation plan: 30 third-party pages to earn a mention on", "",
         "**How these were chosen.** `python -m visibility targets --run-id day1` collected every page that Google "
         "(top 10, US/UK/India), Google AI Overviews, ChatGPT-family (OpenAI API with web search) and Claude (web "
         "search) cited for our 100 questions: 1,897 distinct pages. 1,507 belong to third parties, 314 to "
         "competitors and 76 are platform help pages or encyclopedias. I took the pages that several engines "
         "agree on, removed vendors' own product pages, and kept a mix of editorial lists, comparison and review "
         "pages, how-to guides, a review directory and community threads across the five question clusters IncuBrix "
         "can win (Descript alternatives, OpusClip alternatives, repurposing, podcast growth, captions).",
         "",
         "**Rules for whoever executes this plan.** IncuBrix staff only, under their own names, with the affiliation "
         "disclosed. No paid links, no link swaps, no fake or incentivised reviews, no posting where a "
         "community's rules forbid vendors. Every product claim in a pitch must be checked in the product first. "
         "Nothing here was contacted during the assessment.", "",
         "| # | Page | Type | Cited by | Questions | Why it matters | Angle to earn a mention |", "|---|---|---|---|---|---|---|"]
    for o, r in zip(out, rows):
        kind = o["angle_or_schema"].split("]")[0][1:]
        L.append(f"| {o['item_id']} | [{r['title'][:70]}]({r['url']}) | {kind} | {r['engine_list'].replace(';', ', ')} "
                 f"| {r['question_ids'].replace(';', ', ')} | {o['why_it_matters']} | "
                 f"{o['angle_or_schema'].split('] ', 1)[1]} |")
    L += ["", "Evidence for every row: `reports/day1/cited_pages_all.csv` (engines and questions per page) and the raw "
          "answer files under `data/raw/day1/<engine>/<market>/<question>.json`. Rerun after day 2 with "
          "`python -m visibility targets --run-id day1 --also day2`."]
    Path("output/citation_plan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {len(out)} targets")


if __name__ == "__main__":
    main()
