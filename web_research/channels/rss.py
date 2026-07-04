# -*- coding: utf-8 -*-
"""RSS — uses feedparser to read RSS/Atom feeds."""

from web_research.channels.base import Channel
from web_research.core import register_channel
import feedparser


@register_channel
class RSSChannel(Channel):
    name = "rss"
    description = "Read RSS/Atom feeds"
    backends = ["feedparser"]
    tier = 0

    def can_handle(self, url: str) -> bool:
        return url.endswith(".xml") or "rss" in url.lower() or "feed" in url.lower()

    def check(self, config=None):
        try:
            d = feedparser.parse("https://feeds.example.com/rss")
            self.active_backend = "feedparser"
            return "ok", "RSS/Atom feeds readable"
        except Exception:
            self.active_backend = None
            return "off", "feedparser not available"

    def read(self, url: str) -> dict:
        """Parse an RSS/Atom feed."""
        try:
            d = feedparser.parse(url)
            return {
                "title": d.feed.get("title", "Unknown feed"),
                "entries": [
                    {
                        "title": entry.get("title", ""),
                        "link": entry.get("link", ""),
                        "summary": entry.get("summary", "")[:300],
                        "published": entry.get("published", ""),
                    }
                    for entry in d.entries[:20]
                ],
            }
        except Exception as e:
            return {"error": str(e)}
