# -*- coding: utf-8 -*-
"""YouTube — uses yt-dlp for video info and subtitles."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class YouTubeChannel(Channel):
    name = "youtube"
    description = "YouTube video info and subtitles"
    backends = ["yt-dlp"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "youtube.com" in d or "youtu.be" in d

    def check(self, config=None):
        probe = probe_command("yt-dlp", ["--version"], timeout=10)
        if probe.status == "missing":
            self.active_backend = None
            return "off", "yt-dlp not installed. Install: pip install yt-dlp"
        if probe.status in ("broken", "error", "timeout"):
            self.active_backend = None
            return "error", f"yt-dlp exists but cannot run: {probe.hint}"

        self.active_backend = "yt-dlp"
        # Check JS runtime (required for YouTube)
        import shutil
        has_deno = shutil.which("deno")
        has_node = shutil.which("node")

        if not has_deno and not has_node:
            return "warn", (
                "yt-dlp installed but missing JS runtime (required for YouTube).\n"
                "  Install Node.js or deno"
            )

        return "ok", "Video info and subtitles available"

    def get_info(self, url: str) -> dict:
        """Get video metadata."""
        import json
        result = probe_command("yt-dlp", ["--dump-json", url], timeout=30)
        if result.ok and result.output.strip():
            return json.loads(result.output)
        return {"error": f"Could not get info: {result.hint}"}

    def get_subtitles(self, url: str) -> str:
        """Download subtitles for a video."""
        result = probe_command(
            "yt-dlp",
            ["--write-sub", "--skip-download", "--sub-lang", "en,en-US,en-GB", "--sub-format", "ttml", url],
            timeout=60,
        )
        if result.ok:
            return result.output
        return f"Error: {result.hint}"
