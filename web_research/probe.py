# -*- coding: utf-8 -*-
"""Lightweight upstream command probing.

Distinguishes the three failure modes that look identical to shutil.which():
  - missing: command not on PATH
  - broken: command exists but cannot execute — most commonly a stale venv
    shebang after a system Python upgrade
  - timeout/error: command runs but misbehaves

Channels use probe_command() inside check() so doctor reports real health,
not just file existence.
"""

import shutil
import subprocess
from dataclasses import dataclass, field
from typing import Optional, Sequence

from web_research.utils.process import utf8_subprocess_env

#: Exit codes shells use for "found but not executable" / "not found".
_BROKEN_EXIT_CODES = (126, 127)


@dataclass
class ProbeResult:
    status: str  # "ok" | "missing" | "broken" | "timeout" | "error"
    output: str = ""
    hint: str = ""
    ok: bool = False


def probe_command(
    cmd: str,
    args: Sequence[str],
    timeout: int = 10,
    retries: int = 0,
    package: str = "",
) -> ProbeResult:
    """Probe an upstream command for real health.

    Returns a ProbeResult with status, output, hint, and ok flag.

    Args:
        cmd: Command name (e.g. "yt-dlp", "twitter").
        args: Arguments to pass (e.g. ["--version"]).
        timeout: Seconds to wait before timeout.
        retries: Number of retries on timeout.
        package: Human-readable package name for hints.
    """
    # Check if command exists
    which = shutil.which(cmd)
    if not which:
        hint = ""
        if package:
            hint = f"Install: pipx install {package} or uv tool install {package}"
        return ProbeResult(status="missing", hint=hint)

    last_error = None
    for attempt in range(1 + retries):
        try:
            result = subprocess.run(
                [cmd] + list(args),
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                env=utf8_subprocess_env(),
            )
            output = result.stdout + result.stderr
            ok = result.returncode == 0

            if result.returncode in _BROKEN_EXIT_CODES:
                hint = (
                    f"{cmd} exists but cannot execute — "
                    "likely a stale venv after Python upgrade.\n"
                    f"Fix: pipx uninstall {package}; pipx install {package}"
                    if package else
                    f"Fix: reinstall {cmd}"
                )
                return ProbeResult(
                    status="broken", output=output, hint=hint
                )

            return ProbeResult(
                status="ok" if ok else "error",
                output=output,
                ok=ok,
            )

        except subprocess.TimeoutExpired:
            last_error = f"{cmd} timed out after {timeout}s"
            if attempt < retries:
                continue
            hint = f"Install: pipx install {package}" if package else ""
            return ProbeResult(status="timeout", hint=hint)

        except OSError as e:
            hint = f"{cmd} exists but exec failed: {e}\n"
            if package:
                hint += f"Fix: pipx uninstall {package}; pipx install {package}"
            return ProbeResult(status="broken", hint=hint)

    return ProbeResult(status="error", output=last_error or "unknown")
