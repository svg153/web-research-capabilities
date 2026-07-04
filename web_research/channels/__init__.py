# -*- coding: utf-8 -*-
"""Channel registry — lazy import of all channel modules."""

from web_research.channels.base import Channel

__all__ = ["get_all_channels", "get_channel", "find_channel_for_url"]

# Do NOT auto-import channels here — that causes circular imports.
# Channels are auto-discovered by importing each module file.
