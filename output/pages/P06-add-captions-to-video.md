---
id: P06
title: "How to Add Captions or Subtitles to a Video (Free and Automatic Options)"
seo_title: "How to Add Captions or Subtitles to a Video"
slug: guides/add-captions-to-video
meta_description: "Add captions to a video three ways: automatic captions on YouTube, a caption file (SRT or VTT), or burned-in captions for Shorts and Reels. Steps and formats."
target_questions: [q009, q019, q029, q039, q049, q059, q069, q078, q018, q062, q071, q080]
primary_query: "how to add subtitles to a video"
schema: [Article, FAQPage, BreadcrumbList]
date_published: "2026-11-23"
claims_to_verify:
  - "[x] Captions panel with Word Highlight, off by default (output/evidence/claims/09-captions-panel-word-highlight.png)"
  - "[x] Transcript download as SRT, VTT and TXT (output/evidence/claims/07-editor-transcript-srt-vtt-export.png)"
  - "[x] Translation into 100+ languages not claimed ('coming soon' on the homepage)"
---

# How to Add Captions or Subtitles to a Video (Free and Automatic Options)

You can add captions to a video in three ways: let the platform generate automatic captions (YouTube does this for free), upload a caption file such as SRT or VTT, or burn the captions into the video picture. For YouTube long-form videos, use a caption file. For Shorts, Reels and clips that are reposted across platforms, burned-in captions are the safest choice because they show everywhere.

## Captions vs subtitles vs burned-in text

| Type | What it is | Can viewers turn it off? | Best for |
|---|---|---|---|
| Closed captions | A separate text track with timings, including sounds like [music] | Yes | YouTube long-form, accessibility |
| Subtitles | A text track of the dialogue, often translated | Yes | Other-language audiences |
| Burned-in (open) captions | Text drawn into the video picture | No | Shorts, Reels, clips posted on many platforms |

## Option 1: Automatic captions on YouTube (free)

YouTube can generate captions automatically from the video's audio. Open the video in YouTube Studio, go to **Subtitles**, and review the automatic track: fix names, technical terms and punctuation before relying on it. Automatic captions may fail when audio quality is poor or the video is not in a supported language.

## Option 2: Upload a caption file (most accurate)

A caption file holds the text and the times each line appears. YouTube supports many formats; for beginners it recommends **SubRip (.srt)** or **SubViewer (.sbv)** because they need only basic timing and can be edited in any text editor. WebVTT (.vtt) is also supported, with limited styling ([YouTube Help: Supported subtitle and closed caption files](https://support.google.com/youtube/answer/2734698)).

An SRT entry looks like this:

```
1
00:00:00,599 --> 00:00:04,160
Welcome back to the show.
```

Steps: export the transcript as SRT from your editor, open YouTube Studio > Subtitles > Add language > Upload file > With timing, then preview and publish.

## Option 3: Burned-in captions for short clips

On short vertical clips, large captions in the centre of the frame keep viewers with the sound off following along. Keep lines short (one or two lines), use high contrast, and keep text out of the bottom area where platform buttons and descriptions cover the video.

In IncuBrix, open a clip in the editor and use the Captions panel: switch captions on (they are off by default), choose a font preset, size, position and colour, and use Word Highlight for word-by-word captions. You can also download the transcript as an SRT, VTT or TXT file to upload to YouTube.

## Accessibility checklist

- Captions match what is said, including speaker changes.
- Important sounds are described in closed captions: [laughter], [music].
- Text is large enough to read on a phone and has strong contrast.
- Names and terms are spelled correctly; always proofread automatic captions.

## FAQ

**How do YouTubers add captions to their videos?**
Most use YouTube's automatic captions and correct them in YouTube Studio, or upload an SRT file exported from their editing tool. Many also burn captions into Shorts.

**How can I generate subtitles automatically for free?**
Upload the video to YouTube and use the automatic captions in YouTube Studio, then download or correct them. Many editing tools also create captions on their free plans.

**Is there an app that automatically generates subtitles?**
Yes. Most modern video editors and clipping tools, including IncuBrix, create captions from speech automatically. Proofread them before publishing.

**What is the best caption file format?**
SRT for most uses: it is simple and widely supported. Use VTT when a web player needs it.

## Sources

- YouTube Help: [Supported subtitle and closed caption files](https://support.google.com/youtube/answer/2734698)
- Pope Tech: [A complete guide for adding captions to YouTube videos](https://blog.pope.tech/2024/05/24/a-complete-guide-for-adding-captions-to-youtube-videos/)
- W3C: [WebVTT: The Web Video Text Tracks Format](https://www.w3.org/TR/webvtt1/)

**Related guides:** [Turn a podcast into video clips](turn-podcast-into-video-clips) · [Turn a long video into Shorts](long-video-to-youtube-shorts) · [Edit video by editing text](edit-video-by-editing-text)
