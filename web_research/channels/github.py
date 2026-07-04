# -*- coding: utf-8 -*-
"""GitHub — uses gh CLI for repository operations."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command
import json


@register_channel
class GitHubChannel(Channel):
    name = "github"
    description = "GitHub repositories and code"
    backends = ["gh CLI"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "github.com" in d

    def check(self, config=None):
        probe = probe_command("gh", ["auth", "status"], timeout=10)
        if probe.status == "missing":
            self.active_backend = None
            return "off", "gh CLI not installed. Install: brew install gh (macOS) or apt install gh (Linux)"
        if probe.status in ("broken", "error", "timeout"):
            self.active_backend = None
            return "error", f"gh CLI exists but cannot run: {probe.hint}"

        self.active_backend = "gh CLI"
        if "You are not logged into" in probe.output:
            return "warn", "gh CLI installed but not authenticated. Run: gh auth login"
        return "ok", "Full GitHub API available (authenticated)"

    def repo_view(self, owner: str, repo: str) -> dict:
        """Get repository info."""
        result = probe_command("gh", ["repo", "view", f"{owner}/{repo}", "--json", "description,stars,forks,open_issues,url"], timeout=10)
        if result.ok and result.output.strip():
            try:
                return json.loads(result.output)
            except json.JSONDecodeError:
                return {"raw": result.output}
        return {"error": result.hint or "Failed to get repo info"}

    def list_issues(self, owner: str, repo: str, state: str = "open", limit: int = 10) -> list:
        """List issues for a repository."""
        result = probe_command(
            "gh",
            ["issue", "list", "--repo", f"{owner}/{repo}", "--state", state, "--limit", str(limit), "--json", "title,number,state,created_at,labels"],
            timeout=10,
        )
        if result.ok and result.output.strip():
            try:
                return json.loads(result.output)
            except json.JSONDecodeError:
                return [{"raw": result.output}]
        return []
