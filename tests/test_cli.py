# -*- coding: utf-8 -*-
"""Tests for the CLI module."""

import subprocess
import sys


class TestCLI:
    """Test CLI commands via subprocess."""

    def _run(self, args):
        result = subprocess.run(
            [sys.executable, "-m", "web_research.cli"] + args,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result

    def test_doctor_command(self):
        result = self._run(["doctor"])
        assert result.returncode == 0
        assert "Web Research Capabilities Status" in result.stdout

    def test_channels_command(self):
        result = self._run(["channels"])
        assert result.returncode == 0
        assert "youtube" in result.stdout

    def test_check_command(self):
        result = self._run(["check", "youtube"])
        assert result.returncode == 0
        assert "youtube" in result.stdout.lower()

    def test_version(self):
        result = self._run(["--version"])
        assert result.returncode == 0
        assert "Web Research" in result.stdout
