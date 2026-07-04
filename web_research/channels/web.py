# -*- coding: utf-8 -*-
"""Web page reading — uses Jina Reader (free, no API key needed)."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
import requests


@register_channel
class WebChannel(Channel):
    name = "web"
    description = "Read any web page"
    backends = ["Jina Reader"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        # Match any URL that's not a known platform
        known = (
            "youtube.com", "youtu.be", "x.com", "twitter.com", "reddit.com",
            "github.com", "github.io", "bilibili.com", "v2ex.com",
            "xiaohongshu.com", "linkedin.com", "xueqiu.com", "podcast",
        )
        return not any(k in d for k in known) or d == ""

    def check(self, config=None):
        try:
            resp = requests.get(
                "https://r.jina.ai/https://example.com",
                headers={"X-Return-Format": "text"},
                timeout=10,
            )
            if resp.status_code == 200:
                self.active_backend = "Jina Reader"
                return "ok", "Reads any web page via Jina Reader"
        except Exception:
            pass
        return "off", "Jina Reader not available"

    def read(self, url: str) -> str:
        """Read a web page using Jina Reader."""
        resp = requests.get(
            f"https://r.jina.ai/{url}",
            headers={"X-Return-Format": "text"},
            timeout=15,
        )
        if resp.status_code == 200:
            return resp.text
        return f"Error: HTTP {resp.status_code}"
