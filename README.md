# Clipnetic Free Streamer Auto-Clipper & MCP Server

Turn 4-hour GTA 6 / Twitch / Kick / YouTube streams into vertical 9:16 clips locally for `$0` using Ollama, Claude Code, or Antigravity.

## 1. Standalone CLI

```bash
python clipper.py --url "https://www.youtube.com/watch?v=VIDEO_ID" --top 3 --ollama-model qwen3.5:9b
```

## 2. Connect the Clipnetic MCP Server to Claude Desktop / Cursor / Antigravity

Add this to your MCP config:

```json
{
  "mcpServers": {
    "clipnetic": {
      "command": "python",
      "args": ["-m", "mason.local.clipping_studio.mcp_server"],
      "env": {
        "PYTHONPATH": "src"
      }
    }
  }
}
```

Available MCP tools:
- `check_whop_brief` — audit Whop / Content Rewards briefs for cap traps, exhausted pools, music bans, and FTC `#ad` rules
- `calculate_clipper_target` — monthly income -> required views/clip calculator
- `mine_reddit_hooks` — extract live viral debate hooks from any subreddit
- `list_gdrive_folder` — list MP4/MOV links inside public Google Drive folders
- `score_transcript_moments` — rank standalone viral clip candidates
- `find_youtube_outliers` — find `<100K subs, >100K views` breakout outlier videos

## 3. Cloud Scale Upgrade (`https://clipnetic.co`)

- **3x Anti-Duplicate Variations** for multi-account posting
- **Social Comment-Card Overlays** & **Sponsor Outro Stitcher**
- **Whop Brief Audit Tool**: `https://clipnetic.co/whop-check`
- **30% Recurring Partner Program**: `https://clipnetic.co/affiliates`
