# -*- coding: utf-8 -*-
"""Bilibili — uses bili-cli for search and video info."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class BilibiliChannel(Channel):
    name = "bilibili"
    description = "Bilibili videos and search"
    backends = ["bili-cli", "OpenCLI"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "bilibili.com" in d or "b23.tv" in d

    def check(self, config=None):
        probe = probe_command("bili", ["search", "--help"], timeout=10)
        if probe.status == "missing":
            self.active_backend = None
            return "off", "bili-cli not installed. Install: pipx install bili-cli"
        if probe.status in ("broken", "error", "timeout"):
            self.active_backend = None
            return "error", f"bili-cli exists but cannot run: {probe.hint}"

        self.active_backend = "bili-cli"
        return "ok", "Search and video info available (no login required)"

    def search(self, query: str, limit: int = 10) -> list:
        """Search Bilibili."""
        result = probe_command("bili", ["search", query], timeout=30)
        if result.ok:
            return [{"text": line} for line in result.output.strip().split("\n") if line]
        return [{"error": result.hint or "Search failed"}]
