# -*- coding: utf-8 -*-
"""Exa semantic search — uses mcporter to access Exa API."""

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class ExaSearchChannel(Channel):
    name = "exa_search"
    description = "Semantic web search (Exa)"
    backends = ["Exa via mcporter"]
    tier = 1

    def can_handle(self, url: str) -> bool:
        return False  # Exa is a search tool, not URL-based

    def check(self, config=None):
        probe = probe_command("mcporter", ["--version"], timeout=10)
        if probe.status == "missing":
            self.active_backend = None
            return "off", "mcporter not installed. Install: pipx install mcporter"
        if probe.status == "broken":
            self.active_backend = None
            return "error", "mcporter exists but cannot execute"
        self.active_backend = "Exa via mcporter"
        return "ok", "Semantic search available via Exa"

    def search(self, query: str, limit: int = 10) -> list:
        """Search using Exa semantic search."""
        result = probe_command(
            "mcporter",
            ["exa", "search", query, "--num-results", str(limit)],
            timeout=30,
        )
        if result.ok:
            return [{"text": line} for line in result.output.strip().split("\n") if line]
        return [{"error": result.hint or "Search failed"}]
