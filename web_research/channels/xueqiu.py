# -*- coding: utf-8 -*-
"""Xueqiu (雪球) — stock market data and discussions."""

from urllib.parse import urlparse
import json
import urllib.request
from web_research.channels.base import Channel
from web_research.core import register_channel

_UA = "web-research/0.1"
_TIMEOUT = 10


def _get_json(url: str) -> dict:
    """Fetch URL and return parsed JSON."""
    req = urllib.request.Request(url, headers={"User-Agent": _UA})
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


@register_channel
class XueqiuChannel(Channel):
    name = "xueqiu"
    description = "雪球 stock market data and discussions"
    backends = ["Xueqiu API (public)"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "xueqiu.com" in d

    def check(self, config=None):
        try:
            _get_json("https://stock.xueqiu.com/v5/stock/hot_stock/list.json?type=1&page=1&size=5")
            self.active_backend = self.backends[0]
            return "ok", "Public API available (stock quotes, hot topics, search)"
        except Exception as e:
            self.active_backend = None
            return "warn", f"Xueqiu API connection failed: {e}"

    def search_stock(self, query: str) -> list:
        """Search for a stock."""
        data = _get_json(
            f"https://stock.xueqiu.com/v5/stock/search.json?q={query}&size=10"
        )
        items = data.get("data", {}).get("items", [])
        return [
            {
                "code": item.get("code", ""),
                "name": item.get("name", ""),
                "market": item.get("market", ""),
                "type": item.get("type", ""),
            }
            for item in items
        ]

    def get_hot_stocks(self, type: int = 1, limit: int = 20) -> list:
        """Get hot stock list."""
        data = _get_json(
            f"https://stock.xueqiu.com/v5/stock/hot_stock/list.json?type={type}&page=1&size={limit}"
        )
        items = data.get("data", {}).get("items", [])
        return [
            {
                "code": item.get("code", ""),
                "name": item.get("name", ""),
                "current": item.get("current", 0),
                "percent": item.get("percent", 0),
                "rank": item.get("rank", 0),
            }
            for item in items
        ]
