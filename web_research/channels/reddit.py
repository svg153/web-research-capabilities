# -*- coding: utf-8 -*-
"""Reddit — multi-backend: OpenCLI → rdt-cli. Login is mandatory.

Honest tiering: there is NO zero-config path. Anonymous .json endpoints
are blocked (403 anti-bot), and the official API closed self-service
registration in 2025-11. Every working backend rides a logged-in session.
"""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class RedditChannel(Channel):
    name = "reddit"
    description = "Reddit posts and comments"
    backends = ["OpenCLI", "rdt-cli"]
    tier = 1  # no zero-config path exists

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "reddit.com" in d or "redd.it" in d

    def check(self, config=None):
        self.active_backend = None
        findings = []

        for backend in self.ordered_backends(config):
            if backend == "OpenCLI":
                result = self._check_opencli()
            else:
                result = self._check_rdt()
            if result is None:
                continue
            findings.append((backend, *result))

        for wanted in ("ok", "warn"):
            for backend, status, message in findings:
                if status == wanted:
                    self.active_backend = backend
                    return status, message

        if findings:
            return "error", "\n".join(m for _, _, m in findings)

        return "off", (
            "No Reddit backend installed. Note: Reddit has no zero-config path "
            "(anonymous .json endpoints blocked since 2024, official API requires "
            "manual approval). Must use login state.\n"
            "  Desktop: pipx install opencli (reuses browser login)\n"
            "  Server: pipx install rdt-cli"
        )

    def _check_opencli(self):
        """OpenCLI candidate. None = not installed."""
        probe = probe_command("opencli", ["--version"], timeout=5)
        if probe.status == "missing":
            return None
        if probe.status == "broken":
            return "error", "OpenCLI exists but cannot execute"
        return "ok", "OpenCLI available (reuses browser login state)"

    def _check_rdt(self):
        """rdt-cli candidate. None = not installed."""
        probe = probe_command("rdt", ["status", "--json"], timeout=10)
        if probe.status == "missing":
            return None
        if probe.status == "broken":
            return "error", "rdt-cli exists but cannot execute — likely stale venv"
        if probe.status == "timeout":
            return "error", "rdt-cli timed out (>10s)"
        return "ok", "rdt-cli available"

    def search(self, query: str, limit: int = 10) -> list:
        """Search Reddit."""
        result = probe_command("opencli", ["reddit", "search", query, "-f", "yaml"], timeout=30)
        if result.ok:
            return [{"text": line} for line in result.output.strip().split("\n") if line]
        return [{"error": result.hint or "Search failed"}]
