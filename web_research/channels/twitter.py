# -*- coding: utf-8 -*-
"""Twitter/X — multi-backend: twitter-cli → OpenCLI → bird (legacy)."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class TwitterChannel(Channel):
    name = "twitter"
    description = "Twitter/X posts and search"
    backends = ["twitter-cli", "OpenCLI", "bird CLI (legacy)"]
    tier = 1

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "x.com" in d or "twitter.com" in d

    def check(self, config=None):
        self.active_backend = None
        findings = []

        for backend in self.ordered_backends(config):
            if backend == "twitter-cli":
                result = self._check_twitter_cli()
            elif backend == "OpenCLI":
                result = self._check_opencli()
            elif backend == "bird CLI (legacy)":
                result = self._check_bird()
            else:
                continue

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
            "Twitter CLI not installed. Install:\n"
            "  pipx install twitter-cli\n"
            "or: uv tool install twitter-cli"
        )

    def _check_twitter_cli(self):
        """Probe twitter-cli. Returns None if not installed."""
        probe = probe_command("twitter", ["status"], timeout=15)
        if probe.status == "missing":
            return None
        if probe.status == "broken":
            return "error", "twitter-cli exists but cannot execute"
        if probe.status == "timeout":
            return "error", "twitter-cli health check timed out"

        output = probe.output
        if "ok: true" in output:
            return "ok", "twitter-cli fully available (search, read tweets, timeline, articles)"
        if "not_authenticated" in output:
            return "warn", (
                "twitter-cli installed but not authenticated. Set:\n"
                "  export TWITTER_AUTH_TOKEN=\"xxx\"\n"
                "  export TWITTER_CT0=\"yyy\"\n"
                "Or ensure you're logged into x.com in your browser"
            )
        return "warn", "twitter-cli installed but auth check failed. Run: twitter -v status"

    def _check_opencli(self):
        """OpenCLI candidate. None = not installed."""
        probe = probe_command("opencli", ["--version"], timeout=5)
        if probe.status == "missing":
            return None
        if probe.status == "broken":
            return "error", "OpenCLI exists but cannot execute"
        return "ok", "OpenCLI available (reuses browser login state)"

    def _check_bird(self):
        """Probe bird/birdx (legacy fallback)."""
        for cmd in ("bird", "birdx"):
            probe = probe_command(cmd, ["check"], timeout=15)
            if probe.status == "missing":
                continue
            if probe.status == "broken":
                continue
            if probe.ok:
                return "ok", "bird CLI available"
            return "warn", f"{cmd} installed but not configured"
        return None

    def search(self, query: str, limit: int = 10) -> list:
        """Search Twitter."""
        result = probe_command("twitter", ["search", query, "--limit", str(limit)], timeout=30)
        if result.ok:
            return [{"text": line} for line in result.output.strip().split("\n") if line]
        return [{"error": result.hint or "Search failed"}]
