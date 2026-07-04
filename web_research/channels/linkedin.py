# -*- coding: utf-8 -*-
"""LinkedIn — uses linkedin-mcp server."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class LinkedInChannel(Channel):
    name = "linkedin"
    description = "LinkedIn profiles and jobs"
    backends = ["linkedin-mcp", "Jina Reader"]
    tier = 1

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "linkedin.com" in d

    def check(self, config=None):
        probe = probe_command("opencli", ["--version"], timeout=5)
        if probe.status == "missing":
            self.active_backend = None
            return "off", "OpenCLI not installed. Install: pipx install opencli"
        if probe.status == "broken":
            self.active_backend = None
            return "error", "OpenCLI exists but cannot execute"
        self.active_backend = "OpenCLI"
        return "ok", "LinkedIn available via OpenCLI (reuses browser login)"

    def search(self, query: str, limit: int = 10) -> list:
        """Search LinkedIn."""
        result = probe_command("opencli", ["linkedin", "search", query], timeout=30)
        if result.ok:
            return [{"text": line} for line in result.output.strip().split("\n") if line]
        return [{"error": result.hint or "Search failed"}]
