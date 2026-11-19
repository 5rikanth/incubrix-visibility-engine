# In-app checks: IncuBrix Creator Studio (app.incubrix.com)

Tester: Srikanth · Date: Thu 19 Nov 2026 · Account: Free plan (300 credits) · Test file: `incubrix-test-video-3min.mp4`
(2:43, 1080p, 16:9, 3.2 MB, synthetic narrated talk in 8 parts, made for this test).

| # | Check | Result | Evidence | Notes |
|---|---|---|---|---|
| 0 | Starting balance | 300 credits (291 after rendering 3 clips; 276 after opening the editor; 266 by 12:12, itemised later in the credits activity log, see 20-credits-activity-log.png) | 00-home-300-credits.png | Home offers Text, Audio, Video, Clips, Editor |
| 1 | Upload a long video | **Yes** | 01-upload-ai-clips-producer.png | "AI Clips Producer": upload from device or Content Hub; shows 2:43 · 1080p · 3.2 MB · Ready. Minimum length is 120 s (a 1:52 file was refused). Optional .srt caption upload. Asks what you value in clips: Virality, Hook, Emotion, Novelty, Relevance, Overall Score (picked Overall Score). |
| 2 | AI picks clips | **Yes** | 02-clips-review-3-clips.png | 3 clips in about 5 min, each with an AI title and score: "AI Finds Moments, Not Audience" 1:33–2:06 (75), "Start Clips With A Payoff" 0:29–0:59 (71), "One Recording, Week of Content" 2:10–2:37 (68). Clips match real sections of the talk. 9:16 preview, aspect switch per clip, edit/duplicate/delete per clip. Credits still 300 after generation (cost appears at render?). |
| 3 | Transcript | **Yes (accurate)** | 03-transcript-auto.txt | Timestamped transcript; about 99% accurate on a synthetic voice; errors: "Unlinked in" for "On LinkedIn", one misplaced full stop. Numbers written as digits ("60"). |
| 2b | Render cost | **9 credits for 3 clips** (300 -> 291) | 04-rendered-clips-291-credits.png | Finding clips was free; rendering cost about 3 credits per clip (about 30 s each). Each rendered clip comes with AI feedback on how to raise its score (e.g. "add a personal anecdote... for emotional connection"). Keyword search across moments; list/grid; sort by score. |
| 2c | Clip detail | **Yes** | 05-clip-detail-scores-transcript.png | Per-clip scores (Virality 73, Hook 70, Emotion 53, Novelty 67, Relevance 90; overall 71), a "Why this clip?" explanation, the clip's own timestamped transcript, and buttons: Publish, Edit in Editor, Download, Export to Premiere. |
| 3b | Delete text cuts video | **Partly verified** | 08-transcript-select-8-words.png | Selecting 8 words in the Transcript Editor highlights the matching segment on the video timeline (about 0:17-0:20) and shows "8 words selected, press Delete to remove". The deletion and playback were not tested (skipped for time), so pages should say text and video are linked and you remove words from the transcript, without claiming a tested result. |
| 4a | Caption files | **Yes: .txt, .srt, .vtt** | 07-editor-transcript-srt-vtt-export.png | Editor > Transcript: download Plain text (.txt), Subtitles (.srt), Web captions (.vtt), Copy transcript, with a note on which format to use where. Transcript panel shows 59 words, 29.6 s, EN, 100% conf. |
| 4 | Styled captions | **Yes** (found 12:12) | 09-captions-panel-word-highlight.png | Editor > Captions tab: Captions on/off toggle, preset (font) dropdown with Save current, Bold/Italic, size S/M/L, position Top/Center/Bottom, text colour picker (#ffffff), **Word Highlight: karaoke, highlight active word**. Confirms the homepage claim. Captions are off in the default clip render and the setting is in the editor, not in the clip-review screen. |
| 4-old | Default render | **No burned-in captions** | 06-rendered-clip-frames.png | The downloaded clip has no burned-in captions (frames at 1, 8, 15, 22, 28 s). Caption styling must be switched on somewhere else (Editor?); still to check. |
| 5 | Caption languages | pending | | |
| 6 | Export: watermark, resolution, credit cost | **No watermark, 1080 x 1920** | 06-rendered-clip.mp4, 06-rendered-clip-frames.png | Free-plan download `clip_0001.mp4`: H.264 1080x1920 30 fps, AAC 44.1 kHz, 29.6 s, 0.9 MB. No IncuBrix watermark. The 16:9 source is letterboxed into 9:16 (black bars), not cropped: sensible for slides, but the picture is small on a phone. 3 credits per clip. |
| 7 | Voice clone | **Yes, with a consent step** | 14-audio-producer-clone-your-voice.png, 15-clone-voice-requirements-consent.png | AI Audio Producer > Clone Your Voice > "Clone a Custom Voice": voice name, description; sample by Upload File, Record or Sample URL. Requirements: MP3 or WAV, max 10 MB, **at least 30 seconds**, clear audio, single speaker only. **Consent checkbox: "I confirm I have the rights to this voice and consent to AI cloning per Terms."** Also a library of AI voices, Natural Pauses (short/medium/long), Stability slider. Not completed (browser microphone permission was off; not needed for the check). |
| 8 | Avatar | pending | | |
| 9 | Publishing platforms | **Yes, 12 social + 9 podcast** | 11-publishing-platforms.png, 11-publishing-platforms.txt | Marked Operational: YouTube, Instagram, LinkedIn, Facebook, Pinterest, Bluesky, Tumblr, Dailymotion; Threads (operational, limited testing). TikTok: **test mode, private posts only**. Telegram and Discord: no status shown. Podcast platforms by **RSS distribution**: Spotify, Apple Podcasts, Patreon, Buzzsprout, Spreaker, Castbox, Amazon Music, YouTube Studio, Podcast Index. Flow: Content > Platforms > Captions > Publish. |
| 10 | Scheduling | **Not seen** | 12-publish-step3-generating-post-captions.png, 13-publish-rss-feed-spotify.png | Publish flow: Content > Platforms > Captions (AI writes the post text per platform: "understanding platform requirements", "optimizing tone and style") > Publish. With Spotify selected, Publish is an **RSS feed** step: IncuBrix hosts a podcast feed (example URL https://feeds.incubrix.com/podcasts/your-show-id/feed.xml) that you paste once into Spotify for Podcasters / Apple Podcasts Connect; new episodes are picked up automatically. Episode queue with an AI title ("Begin Clips with the Payoff for Maximum Impact") and a listener preview. **No date/time scheduling seen**; the social-platform publish step was not reached (needs a connected account), so the pages must not claim scheduling. |
| 11 | Credits monthly vs yearly | pending | | |

## In-app observations (draft)

1. **Clip finding is strong and transparent.** Before generating, it asks what you value (hook, virality, emotion…);
   the output is 3 titled, scored clips that line up with real sections. Clips and Shorts are 11 of our 100 measured
   questions, so this is the feature to lead with in content.
3. **Cheap to try, with coaching.** Rendering 3 clips cost 9 of 300 free credits, and each clip came with specific
   advice on improving it. A free-plan user can try the workflow about 30 times a month before paying.
4. **Free exports have no watermark.** A free-plan clip downloaded in full 1080x1920 with no IncuBrix watermark,
   unlike OpusClip's free plan (watermarked). This is a strong, verifiable point for the OpusClip-alternatives page.
5. **Styled captions exist but are easy to miss.** The homepage's word-by-word karaoke captions are real (Editor >
   Captions: font preset, size, position, colour, Word Highlight), but clips render without captions by default and
   the control lives in the editor, not on the clip-review screen. A first-time user can download and post clips with
   no captions. Suggest: captions on by default, or a captions toggle in the clip-review screen.
6. **The product supports far more platforms than the website says.** The publishing screen lists 12 social platforms
   (8 operational, Threads in limited testing, TikTok in test mode with private posts only) and 9 podcast platforms
   via RSS. The FAQ lists only 4 and the homepage 5. The website undersells the product, and AI assistants repeat the
   FAQ's shorter list. Fix F14 should use this list.
7. **Podcast hosting via RSS is a hidden strength.** Publishing to Spotify works through an IncuBrix-hosted RSS feed:
   paste the feed URL into Spotify for Podcasters or Apple Podcasts once, and new episodes flow automatically. The
   website does not mention RSS or podcast hosting at all, though podcasters are a named audience and podcast growth
   is 6 of our 100 questions.
2. **Accurate transcript, weak on brand names.** About 99% accurate even on a robotic voice, but "LinkedIn" became
   "Unlinked in", which supports the guides' advice to proofread names in captions.

## Editor (Edit in Editor), 09:41
Toolbar: Text, Audio, Library, Versions, Smart Cut, Hooks & Titles, undo/redo, History; Ratio (16:9 default in the editor),
Highlight, Reel. Right panel tabs: Transcript, Captions, Text, Transitions. Timeline with Split here / Mute / Delete,
VIDEO and TEXT tracks. Save to Hub and Download.

### AI Video Producer, step 1: script (17-ai-video-producer-script.png)
- Chat-style flow ("Your collaborative video studio"). Script sources: Create your script / Let us help you / Upload Voiceover File.
- A pasted script is accepted as-is and shown as a "Script preview" that can be edited. Next it offers "Enhance script" or "Continue creating video". The Output Summary panel fills in as choices are made.
- Credits still at 261, so writing the script cost nothing.

### AI Video Producer, step 2: settings and script (18-ai-video-producer-settings.png, 18-ai-video-producer-generated-script.txt)
- Guided questions are recorded in Output Summary: Content type (General Content), Topic (Technology), Duration (30–60 s), Tone (Energetic), Format (Reel), Aspect ratio (9:16).
- **Finding: the pasted script was not kept.** After the settings step, the app showed a new generic script, "Tech That Blew Our Minds in 2026!", that has nothing to do with the 2-sentence tip that was pasted. Users who bring their own script need to check the preview, or edit it with "Preview and edit the script".
- Edit options: Make it more concise / Strengthen the opening hook / Add a clear call-to-action / "Looks good — create the video", plus free-text changes.
- No avatar, presenter or visual-style question so far. Credits still at 261.

### AI Video Producer, step 3: avatar request (19-ai-video-producer-avatar-request.png)
- Typed: "Use an AI avatar presenter speaking to camera, and use my original script: …"
- Reply: "Updated! Here's your refined script." It gave a new title ("The Future is NOW!") and dropped the intro, but the body is the same generic tech script. **Both requests were ignored:** there was no avatar or presenter option, and the original script wasn't brought back.
- The flow had no visual, avatar or presenter step before "Looks good — create the video". We didn't generate, so the final visuals and credit cost are unknown. Credits stayed at 261.
- **Check 8 (avatar): NOT VERIFIED.** No avatar presenter was found in AI Video Producer. P10 must not claim talking-avatar video; it should be toned down to what was seen (a chat-guided script → video flow) or say the avatar feature is unconfirmed.
- Extra observation for insight.md: the chat accepts free-text edits but doesn't follow specific instructions (keep my script, use an avatar). That gap matters for creators who bring their own script.

### Credits activity log (20-credits-activity-log.png)
- **Correction:** credits ARE itemised. The credits page has a "Recent activity" log ("Every credit earned or spent, newest first") with All / Used / Added filters. The earlier note that the app doesn't itemise credits is wrong and is replaced by this.
- Today's spend, oldest first: Clip generation −9 (9:22) → Text generation −5 ×3 (9:39, 9:39, 9:40) → Video export −10 (10:03) → Publishing captions −5 (12:17) = 39 credits, 300 → 261. This matches the balances seen during testing.
- Unit costs seen: clip generation 9 (3 clips), text generation 5, video export 10, publish captions 5. The AI Video Producer script steps did not show up as charges.
- "November at a glance": 339 used, +300 added, 14 events (this includes earlier November activity on the account).
- The upsell card says "Upgrade your plan for a bigger **monthly allowance**". That points to credits being given monthly; check this on the plans page.

### Plan & Billing (21-plan-billing.png, 22-credit-costs-topup.png)
- Current plan: Free, $0/month, "300 credits every month · 5 GB storage".
- In-app plans, all per month, USD:

| Plan | Price/mo | Credits/mo | Storage | Avatar videos | Gen AI videos |
|---|---|---|---|---|---|
| Free | $0 | 300 | 5 GB | ✗ | ✗ |
| Starter | $10 | 1,000 | 10 GB | ✓ | ✓ |
| Essential | $20 | 2,000 | 20 GB | ✓ | ✓ |
| Growth | $50 | 5,000 | 50 GB | ✓ | ✓ |
| Scale | $100 | 10,000 | 200 GB | ✓ | ✓ |
| Pro | $250 | 25,000 | 1 TB | ✓ | ✓ |

- "Switch anytime. Changes apply from your next billing cycle." **There is no Monthly/Yearly toggle in the app**, so in-app credits are monthly. The website's "1-year period" wording (F16) doesn't match what the app shows.
- Included on every paid plan: 4K exports, no watermark, priority processing, all publishing platforms.
- "What credits cost (a rough guide)", Everyday tab: Upload a file free; Publish a post free; AI dashboard insight ≈1; Transcribe ≈0.1 per minute; Written content ≈1 per 1,000 characters; Text captions ≈2 per 1,000 characters. There are also Voice & media and Generated video tabs.
- Top-up: 1,000 credits for $10, **valid 90 days**, one-time charge, max $1,000. Prices in USD; taxes at checkout.
- **Check 8 (avatar) updated:** avatar videos exist, but **only on paid plans (Starter $10/mo and up)**. That explains why the Free account's AI Video Producer ignored the avatar request. P10 can say avatar videos are a paid-plan feature (per the in-app plans page). It must not describe the output, because we didn't test it.
- **Check 11 (credits): VERIFIED** in the app as a monthly allowance. Pay as you go: roughly $0.01 per credit at both plan and top-up rates.

### What credits cost: Voice & media and Generated video (23-*, 24-*)
Voice & media (rough guide, ≈):
- Voiceover: 1.7–8.7 credits per minute, depending on the voice
- Avatar video: 5–12 credits per second
- Avatar photo setup: 150 credits, one-time
- AI image: 3–6 credits, depending on model and quality
- Video render: 7 per minute; video export: 7 per minute
- Clips: 3 per minute of source video
- Sharper clips: 7.5–68 per 30 s of clip

Generated video (per 5-second video, cheapest option of each model; quality and sound options raise the price): Wan Turbo from ≈7.5, PixVerse 19, Seedance 19, Veo 23, Wan 38, MiniMax 38, Grok Imagine 38, LTX 45, Kling 53, Gemini Omni 75, HappyHorse 105, Flux 128. That's 12 third-party video models in one app.

Cross-checks and worked examples:
- **The clips charge matches the guide:** a 2:43 source at 3 credits/min ≈ 8.2, and the log shows −9 for clip generation. VERIFIED.
- Avatar: a 30 s avatar video ≈ 150–360 credits, plus 150 one-time for setup. A Starter month (1,000 credits) covers about 1.4–3.3 min of avatar video, so avatar is the most expensive per second of the features listed. Free (300 credits) is blocked from avatar videos anyway.
- At about $0.01 per credit, a 60 s avatar video costs roughly $3–7. The cheapest 5 s generated clip (Wan Turbo) costs about $0.08.
- **New insight candidate:** IncuBrix is a multi-model hub, with Veo, Kling, Seedance, MiniMax, Grok Imagine and others under one credit balance. None of the 10 pages or the website copy we audited says this, and it's a strong answer-engine angle ("one app for Veo, Kling and Seedance"). Wording must stay as in the app ("Generated video" models, "from ≈ N credits per 5 s"), with no claims about output quality.

**In-app checks: COMPLETE** (2026-11-19 12:34 IST, Free plan, 261 credits left, nothing published, nothing bought).

### Correction: website pricing and avatars
- The saved pricing page (data/audit/2026-11-18/raw/a596b6a84012.body) marks the Free card's "Avatar videos" and "Gen AI videos" with `<li class="no">`, so the website and the app agree that avatars are paid-only. The earlier claim that "the pricing page lists avatar videos on every plan including Free" came from a text-only reading that drops the class, and it is withdrawn. No new website fix is needed.
