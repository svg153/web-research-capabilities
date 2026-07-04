# Web Research Capabilities

## When to use

When the user asks to:
- Search Twitter/X, Reddit, YouTube, GitHub, Bilibili, V2EX, 小红书, 雪球
- Read any web page
- Get YouTube video subtitles/transcripts
- Subscribe to RSS feeds
- Search semantically across the web (Exa)
- Check the health of web research tools

## Architecture

This is a **capability layer** — it doesn't wrap tools, it **routes** to them.
Each platform has an ordered list of backends. The system probes each one and uses the first working backend.

```
channels/
├── base.py        # ABC: can_handle(), check(), ordered_backends()
├── web.py         # Jina Reader (tier 0)
├── youtube.py     # yt-dlp (tier 0)
├── github.py      # gh CLI (tier 0)
├── rss.py         # feedparser (tier 0)
├── v2ex.py        # V2EX public API (tier 0)
├── xueqiu.py      # Xueqiu API (tier 0)
├── bilibili.py    # bili-cli (tier 0)
├── twitter.py     # twitter-cli → OpenCLI → bird (tier 1)
├── reddit.py      # OpenCLI → rdt-cli (tier 1)
├── linkedin.py    # linkedin-mcp (tier 1)
├── exa_search.py  # mcporter → Exa (tier 1)
├── xiaohongshu.py # OpenCLI → xhs-mcp → xhs-cli (tier 2)
└── xiaoyuzhou.py  # OpenCLI + Whisper (tier 2)
```

## Commands

### Check health
```bash
web-research doctor
```
Shows all channels with status (OK/WARN/OFF/ERR), active backend, and fix instructions.

### List channels
```bash
web-research channels
web-research channels --json
```

### Check a specific channel
```bash
web-research check youtube
web-research check twitter
```

### Search
```bash
web-research search "LLM frameworks" --channel exa_search
web-research search "Python tips" --channel twitter
```

### Read a URL
```bash
web-research read "https://example.com"
```

## Platform-specific usage

### YouTube subtitles
```bash
# Get video info
yt-dlp --dump-json "https://youtube.com/watch?v=VIDEO_ID"

# Download subtitles
yt-dlp --write-sub --skip-download --sub-lang en "https://youtube.com/watch?v=VIDEO_ID"
```

### Twitter search
```bash
# Search tweets
twitter search "keyword"

# Read a specific tweet
twitter tweet URL
```

### Reddit
```bash
# Search (requires login state)
opencli reddit search "keyword" -f yaml
```

### GitHub
```bash
# View repo
gh repo view owner/repo --json description,stars,forks,open_issues

# List issues
gh issue list --repo owner/repo --state open --limit 10 --json title,number,state
```

### V2EX
```bash
# Hot topics
curl "https://www.v2ex.com/api/topics/hot.json"

# Topic details
curl "https://www.v2ex.com/api/topics/show.json?id=TOPIC_ID"
```

### Web page reading
```bash
# Read any page via Jina Reader
curl -H "X-Return-Format: text" "https://r.jina.ai/URL"
```

## Configuration

Credentials stored in `~/.web-research/config.yaml` (0600 permissions):
- `twitter_auth_token`, `twitter_ct0` — Twitter auth
- `github_token` — GitHub API
- `exa_api_key` — Exa search
- `groq_api_key` / `openai_api_key` — Whisper transcription

## Backend override

Force a specific backend:
```bash
# Config file
twitter_backend = "OpenCLI"

# Environment variable
TWITTER_BACKEND=OpenCLI
```

## Adding a new channel

1. Create `web_research/channels/<name>.py`
2. Inherit from `Channel` base class
3. Implement `can_handle(url)` and `check(config)`
4. Import in `web_research/channels/__init__.py`

## Key patterns

- **Real probing**: Don't use `shutil.which()` alone. Actually run the command.
- **Multi-backend**: Each channel has an ordered list of fallback backends.
- **Tier system**: 0 = zero-config, 1 = needs config, 2 = needs setup.
- **Local credentials**: Never upload cookies/tokens. Store locally with 0600.
