"""Rewrite the IncuBrix product claims in the 10 guide pages to match the in-app checks of 19 Nov 2026.

Evidence: output/evidence/claims/FINDINGS.md and screenshots 00-24 in the same folder.
Each replacement must match exactly once, or the script stops without writing anything.
Run from the repo root:  python output/src/apply_inapp_findings.py
"""
from pathlib import Path
import re
import sys

PAGES = Path("output/pages")
EV = "output/evidence/claims/"

PLATFORMS = ("YouTube, Instagram, LinkedIn, Facebook, Pinterest, Bluesky, Tumblr and Dailymotion")

# Body replacements: (page prefix, old, new)
BODY = [
    ("P01",
     "You can then add word-by-word captions in your own fonts and colours and post the clips to YouTube, Instagram and Spotify from one screen. The [Free plan](https://incubrix.com/pricing) includes 300 credits a month, so you can try it on one episode before paying.",
     "In the editor's Captions panel you can switch on captions, pick the font, size, position and colour, and use Word Highlight for word-by-word captions (they are off until you turn them on). From the publish screen you can post the clips to " + PLATFORMS + ", and the full episode can go to Spotify, Apple Podcasts and other podcast apps through an IncuBrix-hosted RSS feed. The Free plan includes 300 credits a month, and clip-making costs about 3 credits per minute of source video, so a one-hour episode uses roughly 180 credits."),
    ("P02",
     "IncuBrix then resizes and captions each version and posts it to YouTube from one screen.",
     "IncuBrix exports each clip as a 1080×1920 vertical video, lets you switch on styled captions in the editor's Captions panel, and posts it to YouTube (and other connected accounts) from one screen."),
    ("P03",
     "IncuBrix goes further after the edit: AI picks the best moments as clips, adds word-by-word captions, and posts to YouTube, Instagram, LinkedIn and Spotify from one screen.",
     "IncuBrix goes further after the edit: AI picks the best moments as titled, scored clips, you can switch on word-by-word captions, and you can post to YouTube, Instagram, LinkedIn and other connected platforms from one screen, with full episodes sent to Spotify and Apple Podcasts through an RSS feed."),
    ("P04",
     "You can then add word-by-word captions and post to YouTube, Instagram, LinkedIn and Spotify from one screen.",
     "You can then switch on word-by-word captions and post to YouTube, Instagram, LinkedIn and other connected platforms from one screen. In our test on the Free plan (19 November 2026), the exported 1080×1920 clip had no watermark."),
    ("P05",
     "You can also turn the content into other formats such as LinkedIn posts, then publish to YouTube, Instagram, LinkedIn and Spotify from one screen.",
     "When you publish, IncuBrix writes post text for each platform with AI, and you can post to YouTube, Instagram, LinkedIn and other connected platforms from one screen, with the full episode going to Spotify and Apple Podcasts through an RSS feed."),
    ("P06",
     "In IncuBrix, captions are added word by word in your own fonts and colours as part of making each clip, so every version you post already has them.",
     "In IncuBrix, open a clip in the editor and use the Captions panel: switch captions on (they are off by default), choose a font preset, size, position and colour, and use Word Highlight for word-by-word captions. You can also download the transcript as an SRT, VTT or TXT file to upload to YouTube."),
    ("P07",
     "In IncuBrix you edit video like you edit text: remove a sentence from the transcript and it is cut from the video. If a line was misspoken, you can type the corrected sentence and have it narrated in your cloned voice instead of re-recording.",
     "In IncuBrix you edit video like you edit text: select a sentence in the transcript, the matching part of the timeline is highlighted, and pressing Delete removes it. IncuBrix also lets you clone your voice (from at least 30 seconds of audio) for AI narration, so a misspoken line can be replaced without re-recording."),
    ("P08",
     "In IncuBrix, you record once and can then type narration to fix or add lines in your cloned voice, inside the same editor where you edit the video by its transcript ([Edit video by editing text](edit-video-by-editing-text)).",
     "In IncuBrix, you upload, record or link a sample of one speaker (MP3 or WAV, at least 30 seconds, up to 10 MB) and tick a consent box confirming you have the rights to the voice and consent to AI cloning. You can then type narration in that voice; voiceover costs roughly 1.7 to 8.7 credits per minute, depending on the voice. See [Edit video by editing text](edit-video-by-editing-text) for fixing lines in a transcript."),
    ("P09",
     "IncuBrix posts to YouTube, Instagram, LinkedIn and Spotify from one screen, and it resizes, captions and formats each version for its platform, so you do not export and re-upload files for each account. TikTok is on IncuBrix's roadmap and not available yet; for TikTok, use TikTok's own app or TikTok Studio.",
     "IncuBrix's publish screen lists " + PLATFORMS + " as operational, and it writes post text for each platform with AI, so you do not re-upload and re-write for each account. Spotify, Apple Podcasts and other podcast apps are reached through an IncuBrix-hosted RSS feed rather than a direct upload. As of 19 November 2026, Threads is in limited testing and TikTok is in test mode with private posts only, so for TikTok use TikTok's own app or TikTok Studio. We did not see a scheduling option, so post at the time you want the video to go live, or schedule in each platform's own tool."),
    ("P10",
     "In IncuBrix, a digital avatar delivers scripts you never filmed: a lip-synced talking-head version of you for any script. The [pricing page](https://incubrix.com/pricing) lists avatar videos on every plan, including the Free plan.",
     "IncuBrix offers avatar videos on its paid plans, from Starter at $10 a month (1,000 credits); in the app, the Free plan does not include them. The app's credit guide puts avatar video at roughly 5 to 12 credits per second, plus about 150 credits once to set up an avatar from a photo, so a 30-second avatar video costs roughly 150 to 360 credits. Test one short script before making a series."),
    ("P10",
     "Some tools, including IncuBrix, include avatar videos on a free plan with monthly limits. Check how many videos the free allowance covers.",
     "Some tools offer a few free avatar minutes; others, including IncuBrix, keep avatar videos on paid plans. Compare the cost per second of avatar video, not just the plan price, and test a 30-second script first."),
]

# Front matter: claims_to_verify per page. "[x]" = verified in the app, "[~]" = partly verified, "[ ]" = still open.
CLAIMS = {
    "P01": [
        f"[x] AI cuts an uploaded long video into titled, scored clips ({EV}01-upload-ai-clips-producer.png, 02-clips-review-3-clips.png)",
        f"[x] Captions panel: font preset, size, position, colour, Word Highlight; off by default ({EV}09-captions-panel-word-highlight.png)",
        f"[x] Publish screen: 8 operational platforms; Spotify/Apple Podcasts via IncuBrix RSS feed ({EV}11-publishing-platforms.png, 13-publish-rss-feed-spotify.png)",
        f"[x] Free plan 300 credits/month; clips ≈3 credits per minute of source ({EV}21-plan-billing.png, 23-credit-costs-voice-media-1.png)",
        f"[~] Transcript selection highlights the timeline and offers Delete; the cut itself was not tested ({EV}08-transcript-select-8-words.png)",
    ],
    "P02": [
        f"[x] AI clips from an uploaded long video ({EV}01-upload-ai-clips-producer.png)",
        f"[x] Export is 1080×1920 vertical ({EV}06-rendered-clip-frames.png)",
        f"[x] Captions switched on in the editor ({EV}09-captions-panel-word-highlight.png)",
        f"[x] YouTube listed as operational ({EV}11-publishing-platforms.png)",
    ],
    "P03": [
        f"[x] Titled, scored AI clips; captions; publishing platforms ({EV}02-clips-review-3-clips.png, 11-publishing-platforms.png, 09-captions-panel-word-highlight.png)",
        f"[x] Free plan 300 credits/month; Starter $10/month ({EV}21-plan-billing.png)",
        f"[~] Transcript Delete cuts the video (selection and Delete prompt seen; cut not tested) ({EV}08-transcript-select-8-words.png)",
        "[ ] Descript prices and limits: reopen descript.com/pricing on publication day",
        "[ ] CapCut, DaVinci Resolve and Riverside descriptions and free-plan status: reopen each vendor page on publication day",
    ],
    "P04": [
        f"[x] No watermark on a Free-plan export, 1080×1920 ({EV}06-rendered-clip-frames.png)",
        f"[x] Captions and publishing platforms ({EV}11-publishing-platforms.png, 09-captions-panel-word-highlight.png)",
        "[ ] Caption languages: not claimed (100+ languages is 'coming soon' on the homepage)",
        "[ ] OpusClip plan details: reopen opus.pro/pricing on publication day",
    ],
    "P05": [
        f"[x] AI clips, captions ({EV}01-upload-ai-clips-producer.png, 09-captions-panel-word-highlight.png)",
        f"[x] AI post text per platform in the publish step ({EV}12-publish-step3-generating-post-captions.png)",
        f"[x] Platforms and RSS podcast distribution ({EV}11-publishing-platforms.png, 13-publish-rss-feed-spotify.png)",
    ],
    "P06": [
        f"[x] Captions panel with Word Highlight, off by default ({EV}09-captions-panel-word-highlight.png)",
        f"[x] Transcript download as SRT, VTT and TXT ({EV}07-editor-transcript-srt-vtt-export.png)",
        "[x] Translation into 100+ languages not claimed ('coming soon' on the homepage)",
    ],
    "P07": [
        f"[~] Select transcript text → timeline highlight → Delete (cut not tested) ({EV}08-transcript-select-8-words.png)",
        f"[x] Voice clone exists: ≥30 s sample ({EV}15-clone-voice-requirements-consent.png)",
        "[ ] Typing replacement narration into an existing video: not tested; wording kept general",
    ],
    "P08": [
        f"[x] Sample: MP3/WAV, ≥30 s, ≤10 MB, one speaker; upload, record or URL ({EV}15-clone-voice-requirements-consent.png)",
        f"[x] Consent checkbox wording ({EV}15-clone-voice-requirements-consent.png)",
        f"[x] Voiceover ≈1.7–8.7 credits/min ({EV}23-credit-costs-voice-media-1.png)",
    ],
    "P09": [
        f"[x] Operational: {PLATFORMS} ({EV}11-publishing-platforms.png)",
        f"[x] Threads limited testing; TikTok test mode, private posts only ({EV}11-publishing-platforms.png)",
        f"[x] Spotify/Apple Podcasts via IncuBrix-hosted RSS feed ({EV}13-publish-rss-feed-spotify.png)",
        f"[x] AI post text per platform ({EV}12-publish-step3-generating-post-captions.png)",
        "[x] No scheduling option seen in the publish flow: no scheduling claim",
    ],
    "P10": [
        f"[x] Avatar videos on paid plans only (Starter $10+); Free ✗ in the app ({EV}21-plan-billing.png)",
        f"[x] Avatar ≈5–12 credits/s; avatar photo setup ≈150 credits once ({EV}23-credit-costs-voice-media-1.png)",
        f"[x] Free-plan AI Video Producer offers no avatar step ({EV}18-ai-video-producer-settings.png, 19-ai-video-producer-avatar-request.png)",
        "[ ] Avatar output quality, footage and consent step: not tested (needs a paid plan); not claimed",
        "[x] Website pricing agrees: the Free card marks Avatar videos as not included (li class=no)",
    ],
}


def main():
    files = {p.name[:3]: p for p in sorted(PAGES.glob("P*.md"))}
    texts = {k: p.read_text(encoding="utf-8") for k, p in files.items()}
    for pid, old, new in BODY:
        n = texts[pid].count(old)
        if n != 1:
            sys.exit(f"{pid}: expected 1 match, found {n}: {old[:60]}...")
        texts[pid] = texts[pid].replace(old, new)
    for pid, claims in CLAIMS.items():
        block = "claims_to_verify:\n" + "".join(f'  - "{c}"\n' for c in claims)
        new, n = re.subn(r"claims_to_verify:\n(?:  - .*\n)+", lambda m: block, texts[pid], count=1)
        if n != 1:
            sys.exit(f"{pid}: claims block not found")
        texts[pid] = new
    for k, p in files.items():
        p.write_text(texts[k], encoding="utf-8")
    print(f"updated {len(BODY)} paragraphs and {len(CLAIMS)} claim lists")


if __name__ == "__main__":
    main()
