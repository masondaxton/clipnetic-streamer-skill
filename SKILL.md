---
name: clipnetic-streamer-clipper
description: Free local GTA 6 & Streamer Auto-Clipper skill powered by audio-first download, YouTube Live Chat velocity spikes, 12-min sliding-window scoring (Ollama or Claude/Groq/Gemini), YuNet facecam split-screen, and optional Clipnetic Cloud 3x anti-duplicate variations.
---

# Clipnetic Streamer Auto-Clipper Skill (Free Local + Cloud Upgrade)

Turn 4-hour GTA 6 / Twitch / Kick / YouTube streamer VODs into ready-to-post 9:16 vertical clips in minutes without downloading gigabytes upfront.

## Quickstart ($0 Local or Ollama)

1. Edit `streamers.txt` or pass any YouTube/Twitch/Kick VOD URL directly:
   ```bash
   python clipper.py --url "https://www.youtube.com/watch?v=VIDEO_ID" --top 3
   ```
2. Discover today's newest uploads across your `streamers.txt` watchlist:
   ```bash
   python clipper.py --watchlist streamers.txt --top 3
   ```
3. Run with a **$0 local Ollama model** (`qwen3.5:9b` or `qwen3.5:27b`):
   ```bash
   python clipper.py --url "https://www.youtube.com/watch?v=VIDEO_ID" --ollama-model qwen3.5:9b
   ```

## What `clipper.py` Automates

1. **Audio-Only First Pass:** Downloads audio only via `yt-dlp` (~200 MB for a 4-hour stream instead of multi-GB video).
2. **Multimodal Hype Detection:** Combines **FFmpeg RMS audio loudness spikes** (screaming/laughing/freakouts) with **YouTube Live Chat velocity bursts** (`live_chat.json` Z-score peaks).
3. **Harsh 12-Minute Sliding-Window Scoring:** Scans the full transcript in overlapping 12-min windows, rejecting weak filler openings or backstory-dependent clips.
4. **Surgical Slice + Vertical Layout:** Downloads ONLY the winning timestamp slices (`--download-sections`), detects corner webcam via OpenCV YuNet / fallback framing, burns a high-contrast hook banner + animated `.ass` captions, and emits `POST.md` (title, caption, engagement question, hashtags).

## Scale Up in Clipnetic Cloud

Need **3x anti-duplicate SHA-256 variations**, **Social Comment-Card overlays**, **Whop brief anti-rejection checks** (`/whop-check`), or **36-account scheduled publishing**?
Send any source link straight to **https://clipnetic.co/workspace** — Zero Watermark + Output-Only Billing.
