# -*- coding: utf-8 -*-
"""Xiaoyuzhou (小宇宙) — podcast audio transcription via Whisper."""

from urllib.parse import urlparse

from web_research.channels.base import Channel
from web_research.core import register_channel
from web_research.probe import probe_command


@register_channel
class XiaoyuzhouChannel(Channel):
    name = "xiaoyuzhou"
    description = "小宇宙 podcast transcription"
    backends = ["OpenCLI + Whisper", "ffmpeg + Whisper"]
    tier = 2  # needs Whisper setup

    def can_handle(self, url: str) -> bool:
        d = urlparse(url).netloc.lower()
        return "xiaoyuzhoufm.com" in d or "podcast" in d.lower()

    def check(self, config=None):
        # Check for OpenCLI first
        probe = probe_command("opencli", ["--version"], timeout=5)
        if probe.status == "missing":
            self.active_backend = None
            return "off", "OpenCLI not installed. Install: pipx install opencli"
        if probe.status == "broken":
            self.active_backend = None
            return "error", "OpenCLI exists but cannot execute"

        # Check for Whisper provider
        whisper_ok = False
        if config:
            if config.is_configured("groq_whisper") or config.is_configured("openai_whisper"):
                import shutil
                if shutil.which("ffmpeg"):
                    whisper_ok = True

        if whisper_ok:
            self.active_backend = "OpenCLI + Whisper"
            return "ok", "Podcast transcription available (OpenCLI + Whisper)"
        else:
            return "warn", (
                "OpenCLI installed but Whisper not configured.\n"
                "  Set GROQ_API_KEY or OPENAI_API_KEY and install ffmpeg:\n"
                "    brew install ffmpeg  (macOS)\n"
                "    sudo apt install ffmpeg  (Linux)"
            )
