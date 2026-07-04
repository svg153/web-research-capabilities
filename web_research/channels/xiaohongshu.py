# -*- coding: utf-8 -*-
"""Xiaohongshu (小红书) — multi-backend: OpenCLI → xiaohongshu-mcp → xhs-cli."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class XiaohongshuChannel(Channel):
    name = "xiaohongshu"
    description = "小红书 posts and search"
    backends = ["OpenCLI", "xiaohongshu-mcp", "xhs-cli"]
    tier = 2  # needs login state

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "xiaohongshu.com" in d or "xhslink.com" in d

    def check(self, config=None):
        self.active_backend = None
        findings = []

        for backend in self.ordered_backends(config):
            if backend == "OpenCLI":
                probe = probe_command("opencli", ["--version"], timeout=5)
                if probe.status == "missing":
                    continue
                if probe.status == "broken":
                    findings.append(("OpenCLI", "error", "OpenCLI exists but cannot execute"))
                    continue
                findings.append(("OpenCLI", "ok", "OpenCLI available (reuses browser login)"))
            elif backend == "xiaohongshu-mcp":
                probe = probe_command("npx", ["xiaohongshu-mcp", "--version"], timeout=10)
                if probe.status == "missing":
                    continue
                findings.append(("xiaohongshu-mcp", "warn", "MCP server needs setup"))
            elif backend == "xhs-cli":
                probe = probe_command("xhs", ["--version"], timeout=5)
                if probe.status == "missing":
                    continue
                findings.append(("xhs-cli", "warn", "xhs-cli is legacy, upstream stopped"))
                continue

        for wanted in ("ok", "warn"):
            for backend, status, message in findings:
                if status == wanted:
                    self.active_backend = backend
                    return status, message

        return "off", (
            "No Xiaohongshu backend installed.\n"
            "  Desktop: pipx install opencli (reuses browser login)\n"
            "  Server: npx xiaohongshu-mcp (QR code login)"
        )

    def search(self, query: str, limit: int = 10) -> list:
        """Search Xiaohongshu."""
        result = probe_command("opencli", ["xiaohongshu", "search", query, "-f", "yaml"], timeout=30)
        if result.ok:
            return [{"text": line} for line in result.output.strip().split("\n") if line]
        return [{"error": result.hint or "Search failed"}]
