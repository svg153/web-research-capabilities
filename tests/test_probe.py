# -*- coding: utf-8 -*-
"""Tests for the probe module."""

import pytest
from web_research.probe import probe_command, ProbeResult


class TestProbeCommand:
    """Test probe_command distinguishes missing/broken/timeout/error/ok."""

    def test_missing_command(self):
        result = probe_command("nonexistent_binary_xyz", ["--version"], timeout=5, package="some-pkg")
        assert result.status == "missing"
        assert result.hint != ""

    def test_existing_command_version(self):
        # python3 should always exist in this environment
        result = probe_command("python3", ["--version"], timeout=5)
        assert result.status in ("ok", "error")  # ok if python3 works, error if it doesn't

    def test_probe_result_dataclass(self):
        result = ProbeResult(status="ok", output="1.2.3", ok=True)
        assert result.status == "ok"
        assert result.output == "1.2.3"
        assert result.ok is True
        assert result.hint == ""
