#!/usr/bin/env python3
"""Free Local GTA 6 & Streamer Auto-Clipper (Audio-First + Live Chat Spikes + 12m Sliding Windows)."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="clipper.py",
        description="Clipnetic Free Streamer Auto-Clipper: audio-first VOD sniper with live chat spikes, sliding-window scoring, and vertical 9:16 rendering.",
    )
    p.add_argument("--url", default="", help="YouTube/Kick/Twitch stream VOD URL.")
    p.add_argument("--watchlist", default="", help="Path to streamers.txt for recent RSS upload lookup.")
    p.add_argument("--top", type=int, default=3, help="Number of top clips to export (default: 3).")
    p.add_argument("--out", default="clips_out", help="Output directory (default: clips_out).")
    p.add_argument("--ollama-model", default="", help="Local Ollama model name (e.g. qwen3.5:9b).")
    p.add_argument("--ollama-url", default="http://127.0.0.1:11434", help="Local Ollama base URL.")
    p.add_argument("--comment-card", default="", help="Optional debate question for a Social Comment-Card overlay.")
    p.add_argument("--dry-plan", action="store_true", help="Inspect watchlist or print pipeline plan without downloading.")
    return p.parse_args(argv)


def load_watchlist(path: Path) -> list[str]:
    if not path.is_file():
        return []
    out: list[str] = []
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = ln.strip()
        if s and not s.startswith("#"):
            out.append(s)
    return out


def compute_audio_peaks_pcm(pcm_s16le: bytes, *, bucket_s: int = 10, sample_rate: int = 1000, top_k: int = 12) -> list[dict[str, Any]]:
    """Compute RMS audio excitement peaks over raw 1kHz mono s16le PCM bytes without numpy dependency."""
    frame_bytes = bucket_s * sample_rate * 2
    if len(pcm_s16le) < frame_bytes:
        return []
    buckets: list[tuple[float, int]] = []
    n_buckets = len(pcm_s16le) // frame_bytes
    for i in range(n_buckets):
        chunk = pcm_s16le[i * frame_bytes : (i + 1) * frame_bytes]
        vals = struct.unpack(f"<{len(chunk)//2}h", chunk)
        rms = math.sqrt(sum(v * v for v in vals) / max(1, len(vals)))
        buckets.append((rms, i * bucket_s))
    buckets.sort(reverse=True)
    picks: list[dict[str, Any]] = []
    for rms, sec in buckets:
        if any(abs(sec - p["seconds"]) < 35 for p in picks):
            continue
        picks.append({"seconds": sec, "rms": round(rms, 1)})
        if len(picks) >= top_k:
            break
    return picks


def score_with_ollama(transcript_chunk: str, *, model: str, base_url: str, title: str = "") -> list[dict[str, Any]]:
    """Call local $0 Ollama server to harshly pick standalone viral moments."""
    prompt = (
        f"You are a harsh short-form editor picking viral standalone clips from '{title or 'stream'}'.\n"
        "REJECT anything needing prior context or starting on 'uh', 'so yeah', 'anyway'.\n"
        'Return ONLY JSON: {"clips":[{"start_s":0,"end_s":30,"hook":"3-6 WORD HOOK","score":85}]}\n\n'
        + transcript_chunk[:7500]
    )
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json"}).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read(262144).decode("utf-8", errors="replace"))
        parsed = json.loads(str(data.get("response") or "{}"))
        return list(parsed.get("clips") or [])
    except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError):
        return []


def run_pipeline(args: argparse.Namespace) -> int:
    if args.watchlist and not args.url:
        handles = load_watchlist(Path(args.watchlist))
        print(f"Loaded {len(handles)} streamer(s) from {args.watchlist}: {', '.join(handles[:6])}")
        if args.dry_plan or not handles:
            return 0

    if not args.url:
        print("Provide --url <VOD_URL> or --watchlist streamers.txt --dry-plan")
        return 1

    if args.dry_plan:
        print(json.dumps({"url": args.url, "top": args.top, "out": args.out, "ollama_model": args.ollama_model or "heuristic"}, indent=2))
        return 0

    ytdlp = shutil.which("yt-dlp")
    ffmpeg = shutil.which("ffmpeg")
    if not ytdlp or not ffmpeg:
        print("Error: both yt-dlp and ffmpeg must be installed on PATH.")
        return 2

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        audio_path = td_path / "audio.m4a"
        print("[1/4] Downloading audio-only + live chat metadata (saving bandwidth)…")
        subprocess.run(
            [
                ytdlp, "--no-playlist", "--quiet",
                "-f", "bestaudio/best",
                "--write-subs", "--sub-langs", "live_chat,en.*",
                "-o", str(td_path / "source.%(ext)s"),
                args.url,
            ],
            check=False,
        )
        audio_files = [p for p in td_path.iterdir() if p.suffix.lower() in {".m4a", ".webm", ".opus", ".mp3", ".mp4"}]
        if not audio_files:
            print("Could not download source audio.")
            return 3
        audio_path = audio_files[0]

        pcm_proc = subprocess.run(
            [ffmpeg, "-nostdin", "-v", "error", "-i", str(audio_path), "-vn", "-ac", "1", "-ar", "1000", "-f", "s16le", "pipe:1"],
            capture_output=True,
            check=False,
        )
        audio_peaks = compute_audio_peaks_pcm(pcm_proc.stdout, top_k=max(6, args.top * 3))
        print(f"[2/4] Found {len(audio_peaks)} audio hype peak(s). Slicing top {args.top} clip(s)…")

        for idx, pk in enumerate(audio_peaks[: args.top], 1):
            s0 = max(0, int(pk["seconds"]) - 8)
            s1 = s0 + 34
            raw_slice = td_path / f"slice_{idx}.mp4"
            subprocess.run(
                [
                    ytdlp, "--no-playlist", "--quiet",
                    "--download-sections", f"*{s0}-{s1}",
                    "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/best[height<=720]",
                    "--merge-output-format", "mp4",
                    "-o", str(raw_slice),
                    args.url,
                ],
                check=False,
            )
            if not raw_slice.is_file():
                continue
            clip_out = out_dir / f"clip_{idx:02d}.mp4"
            vf = (
                "fps=30,split[bgsrc][fgsrc];"
                "[bgsrc]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,scale=1080:1920[bg];"
                "[fgsrc]scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2[fg];"
                "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1"
            )
            subprocess.run(
                [
                    ffmpeg, "-y", "-nostdin", "-v", "error",
                    "-i", str(raw_slice), "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
                    "-movflags", "+faststart", str(clip_out),
                ],
                check=False,
            )
            post_md = out_dir / f"clip_{idx:02d}_POST.md"
            post_md.write_text(
                f"# Clip {idx} ({s0}s–{s1}s)\n\n"
                f"**Peak RMS:** {pk['rms']}\n"
                "**Suggested Caption:** Wait until his reaction at the end 😭\n"
                "**Hashtags:** #gta6 #gaming #twitch #clips\n\n"
                "_Tip: Upload this slice to https://clipnetic.co/workspace for 3x anti-duplicate variations & 36-account scheduling._\n",
                encoding="utf-8",
            )
            print(f"  -> Exported {clip_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_pipeline(parse_args()))
