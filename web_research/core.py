# -*- coding: utf-8 -*-
"""Web Research Capabilities — Core module.

Provides a central registry of all channels and a CLI entry point
for health checking (doctor).
"""

import importlib
import pkgutil
import sys
from typing import Dict, List, Optional, Type

from web_research.config import Config
from web_research.channels.base import Channel


# Forward declarations — populated by channel registration
_CHANNEL_REGISTRY: Dict[str, Type[Channel]] = {}


def register_channel(cls: Type[Channel]) -> Type[Channel]:
    """Decorator to register a channel class."""
    _CHANNEL_REGISTRY[cls.name] = cls
    return cls


def _discover_channels():
    """Lazy discovery: import all channel modules to trigger registration."""
    if _CHANNEL_REGISTRY:
        return  # Already discovered
    channels_pkg = importlib.import_module("web_research.channels")
    # Import each module in the channels package
    for importer, modname, ispkg in pkgutil.iter_modules(channels_pkg.__path__):
        if modname == "base":
            continue
        try:
            importlib.import_module(f"web_research.channels.{modname}")
        except Exception:
            pass  # Skip channels with missing dependencies


def get_all_channels(config: Optional[Config] = None) -> List[Channel]:
    """Instantiate and return all registered channels."""
    _discover_channels()
    return [cls() for cls in _CHANNEL_REGISTRY.values()]


def get_channel(name: str, config: Optional[Config] = None) -> Optional[Channel]:
    """Get a specific channel by name."""
    _discover_channels()
    cls = _CHANNEL_REGISTRY.get(name)
    if cls:
        return cls()
    return None


def find_channel_for_url(url: str, config: Optional[Config] = None) -> Optional[Channel]:
    """Find the first channel that can handle a given URL."""
    _discover_channels()
    for ch in get_all_channels(config):
        if ch.can_handle(url):
            return ch
    return None


def format_report(config: Optional[Config] = None) -> str:
    """Format doctor report as a readable text string.

    Returns a structured report showing health status of all channels,
    grouped by tier (zero-config, optional configured, optional inactive).
    """
    channels = get_all_channels(config)
    results = {}
    for ch in channels:
        try:
            status, message = ch.check(config)
            active = getattr(ch, "active_backend", None)
        except Exception as e:
            status, message, active = "error", f"Check failed: {e}", None
        results[ch.name] = {
            "status": status,
            "name": ch.description,
            "message": message,
            "tier": ch.tier,
            "backends": ch.backends,
            "active_backend": active,
        }

    ok_count = sum(1 for r in results.values() if r["status"] == "ok")
    total = len(results)

    lines = []
    lines.append("Web Research Capabilities Status")
    lines.append("=" * 50)
    lines.append("Legend: OK = working, WARN = needs config, OFF = not installed")

    # Tier 0 — zero config
    lines.append("")
    lines.append("Ready to use (zero config):")
    for key, r in results.items():
        if r["tier"] == 0:
            icon = {"ok": "OK", "warn": "WARN", "off": "OFF", "error": "ERR"}.get(r["status"], r["status"])
            lines.append(f"  [{icon}] {r['name']}: {r['message']}")

    # Tier 1/2 — optional
    tier1_active = {k: r for k, r in results.items() if r["tier"] == 1 and r["status"] == "ok"}
    tier1_inactive = {k: r for k, r in results.items() if r["tier"] == 1 and r["status"] != "ok"}
    tier2_active = {k: r for k, r in results.items() if r["tier"] == 2 and r["status"] == "ok"}
    tier2_inactive = {k: r for k, r in results.items() if r["tier"] == 2 and r["status"] != "ok"}

    all_active = {**tier1_active, **tier2_active}
    all_inactive = {**tier1_inactive, **tier2_inactive}

    if all_active:
        lines.append("")
        lines.append("Optional channels (active):")
        for key, r in all_active.items():
            icon = "OK"
            lines.append(f"  [{icon}] {r['name']}")

    if all_inactive:
        inactive_names = [r["name"] for r in all_inactive.values()]
        lines.append("")
        lines.append(f"Optional channels (inactive, {len(all_inactive)} total):")
        for key, r in all_inactive.items():
            icon = {"off": "OFF", "warn": "NEEDS CONFIG", "error": "ERR"}.get(r["status"], r["status"])
            lines.append(f"  [{icon}] {r['name']}: {r['message']}")

    lines.append("")
    status_color = "green" if ok_count == total else "yellow" if ok_count > 0 else "red"
    lines.append(f"Overall: {ok_count}/{total} channels available")

    # Security check: config file permissions
    import os as _os
    import stat as _stat
    config_path = Config.CONFIG_DIR / "config.yaml"
    if config_path.exists() and sys.platform != "win32":
        try:
            mode = config_path.stat().st_mode
            if mode & (_stat.S_IRGRP | _stat.S_IROTH):
                lines.append("")
                lines.append("WARNING: config.yaml has overly permissive permissions")
                lines.append("  Fix: chmod 600 ~/.web-research/config.yaml")
        except OSError:
            pass

    return "\n".join(lines)


def doctor_command(config: Optional[Config] = None) -> str:
    """Run doctor check and return formatted report."""
    return format_report(config)
