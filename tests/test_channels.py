# -*- coding: utf-8 -*-
"""Tests for channel registration and discovery."""

import pytest
from web_research.core import get_all_channels, get_channel, find_channel_for_url
from web_research.channels.base import Channel


class TestChannelRegistration:
    """Test that all channels are properly registered."""

    def test_channels_registered(self):
        channels = get_all_channels()
        names = [ch.name for ch in channels]
        assert "web" in names
        assert "youtube" in names
        assert "github" in names
        assert "twitter" in names
        assert "reddit" in names

    def test_channel_count(self):
        channels = get_all_channels()
        # We have 13 channels defined
        assert len(channels) >= 10

    def test_get_channel_by_name(self):
        ch = get_channel("youtube")
        assert ch is not None
        assert ch.name == "youtube"

    def test_get_unknown_channel(self):
        ch = get_channel("nonexistent")
        assert ch is None


class TestURLRouting:
    """Test that URLs are routed to the correct channel."""

    def test_youtube_url(self):
        ch = find_channel_for_url("https://youtube.com/watch?v=abc123")
        assert ch is not None
        assert ch.name == "youtube"

    def test_twitter_url(self):
        ch = find_channel_for_url("https://x.com/user/status/123")
        assert ch is not None
        assert ch.name == "twitter"

    def test_github_url(self):
        ch = find_channel_for_url("https://github.com/user/repo")
        assert ch is not None
        assert ch.name == "github"

    def test_v2ex_url(self):
        ch = find_channel_for_url("https://www.v2ex.com/t/123")
        assert ch is not None
        assert ch.name == "v2ex"

    def test_generic_url(self):
        ch = find_channel_for_url("https://example.com/blog/post")
        assert ch is not None
        assert ch.name == "web"


class TestChannelBase:
    """Test the Channel base class behavior."""

    def test_ordered_backends_no_override(self):
        from web_research.channels.youtube import YouTubeChannel
        ch = YouTubeChannel()
        backends = ch.ordered_backends(config=None)
        assert backends == ["yt-dlp"]

    def test_ordered_backends_with_override(self):
        from web_research.channels.youtube import YouTubeChannel
        ch = YouTubeChannel()
        backends = ch.ordered_backends(config={"youtube_backend": "yt-dlp"})
        assert backends == ["yt-dlp"]

    def test_channel_has_required_attributes(self):
        from web_research.channels.youtube import YouTubeChannel
        ch = YouTubeChannel()
        assert hasattr(ch, "name")
        assert hasattr(ch, "description")
        assert hasattr(ch, "backends")
        assert hasattr(ch, "tier")
        assert hasattr(ch, "can_handle")
        assert hasattr(ch, "check")
