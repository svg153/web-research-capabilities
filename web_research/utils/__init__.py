# -*- coding: utf-8 -*-
"""Process utilities for web research tools."""

import os
import sys


def utf8_subprocess_env() -> dict:
    """Return a subprocess environment with UTF-8 encoding.

    Ensures LANG/LC_ALL are set to UTF-8 so subprocess output
    is always decodable.
    """
    env = os.environ.copy()
    env["LANG"] = "en_US.UTF-8"
    env["LC_ALL"] = "en_US.UTF-8"
    # Fix Windows console encoding for CLI runtime only.
    if sys.platform != "win32":
        return env
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return env
    try:
        import io
        if hasattr(sys.stdout, "buffer"):
            sys.stdout = io.TextIOWrapper(
                sys.stdout.buffer, encoding="utf-8", errors="replace"
            )
        if hasattr(sys.stderr, "buffer"):
            sys.stderr = io.TextIOWrapper(
                sys.stderr.buffer, encoding="utf-8", errors="replace"
            )
    except Exception:
        pass
    return env
