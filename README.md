# Web Research Capabilities

> Multi-backend web research capabilities for AI Agents — inspired by [Agent-Reach](https://github.com/Panniantong/Agent-Reach)

## What is this?

A capability layer that gives AI Agents eyes to see the internet. Supports **12 platforms** with automatic backend routing — when the primary tool fails, it falls back to the next one.

## Supported Platforms

| Platform | Tier | Backend | Config Needed |
|----------|------|---------|---------------|
| 🌐 Web | 0 | Jina Reader | None |
| 📺 YouTube | 0 | yt-dlp | Node.js/deno |
| 📡 RSS | 0 | feedparser | None |
| 📦 GitHub | 0 | gh CLI | Auth (optional) |
| 🇨🇳 V2EX | 0 | V2EX API | None |
| 🇨🇳 雪球 | 0 | Xueqiu API | None |
| 🇨🇳 B站 | 0 | bili-cli | None |
| 🐦 Twitter/X | 1 | twitter-cli → OpenCLI → bird | Cookie auth |
| 📖 Reddit | 1 | OpenCLI → rdt-cli | Login state |
| 💼 LinkedIn | 1 | linkedin-mcp | Login state |
| 🔍 Exa Search | 1 | mcporter → Exa | API key |
| 📕 小红书 | 2 | OpenCLI → xhs-mcp | Login state |
| 🎙️ 小宇宙 | 2 | OpenCLI + Whisper | API key + ffmpeg |

**Tier 0** = works immediately. **Tier 1** = needs free key/login. **Tier 2** = needs setup.

## Quick Start

```bash
# Install
pip install -e .

# Check health of all channels
web-research doctor

# List available channels
web-research channels

# Check a specific channel
web-research check youtube

# Search across a channel
web-research search "LLM frameworks" --channel exa_search

# Read a URL
web-research read "https://example.com"
```

## Architecture

```
web_research/
├── cli.py              # CLI entry point (doctor, channels, search, read)
├── core.py             # Channel registry, URL routing, doctor report
├── config.py           # ~/.web-research/config.yaml management
├── probe.py            # Real command probing (missing/broken/timeout)
├── channels/           # One module per platform
│   ├── base.py         # ABC with check(), can_handle(), ordered_backends()
│   ├── web.py          # Jina Reader
│   ├── youtube.py      # yt-dlp
│   ├── github.py       # gh CLI
│   ├── twitter.py      # twitter-cli → OpenCLI → bird
│   ├── reddit.py       # OpenCLI → rdt-cli
│   ├── v2ex.py         # V2EX public API
│   └── ...
└── utils/
    └── process.py      # UTF-8 subprocess env
```

### Multi-backend routing

Each channel has an ordered list of backends. The system probes each one in order:

```
twitter backends: [twitter-cli, OpenCLI, bird]
  1. Try twitter-cli → probe "twitter status"
  2. If broken → try OpenCLI
  3. If broken → try bird
  4. If all broken → report error with fix instructions
```

Override with config key `twitter_backend` or env var `TWITTER_BACKEND`.

### Real probing

`probe_command()` doesn't just check `shutil.which()` — it actually runs the command and checks:
- **missing**: command not on PATH
- **broken**: command exists but can't execute (stale venv, missing deps)
- **timeout**: command runs but hangs
- **error**: command runs but fails
- **ok**: command succeeds

## Design Principles

1. **Capability layer, not a wrapper** — Agents call upstream tools directly. This project handles routing, installation, and health checking.
2. **Resilient routing** — Each platform has fallback backends. When one fails, try the next.
3. **Real health checks** — Don't claim a tool works just because it's installed. Actually run it.
4. **Local credentials** — Cookies and tokens stored locally with 0600 permissions. Never uploaded.
5. **MIT licensed** — Free to use, modify, and extend.

## Extending

To add a new platform, create a new module in `channels/`:

```python
from web_research.channels.base import Channel

class MyChannel(Channel):
    name = "my_platform"
    description = "My platform description"
    backends = ["my-cli-tool"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        return "myplatform.com" in urlparse(url).netloc.lower()

    def check(self, config=None):
        probe = probe_command("my-cli", ["--version"], timeout=10)
        if probe.status == "missing":
            return "off", "my-cli not installed"
        return "ok", "Available"
```

Then import it in `channels/__init__.py`.

## Inspired by

[Agent-Reach](https://github.com/Panniantong/Agent-Reach) — the multi-backend routing pattern, real probing approach, and channel architecture were adapted from this excellent project.

## License

MIT
