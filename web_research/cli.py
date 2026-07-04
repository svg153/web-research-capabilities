# -*- coding: utf-8 -*-
"""Web Research Capabilities — CLI entry point."""

import sys
import argparse
import json

from web_research import __version__
from web_research.config import Config
from web_research.core import format_report, get_all_channels, get_channel


def main():
    parser = argparse.ArgumentParser(
        prog="web-research",
        description="Multi-backend web research capabilities for AI Agents",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Show debug logs")
    parser.add_argument("--version", action="version", version=f"Web Research v{__version__}")

    sub = parser.add_subparsers(dest="command", help="Available commands")

    # ── doctor ──
    sub.add_parser("doctor", help="Check health of all channels")

    # ── channels ──
    p_channels = sub.add_parser("channels", help="List all available channels")
    p_channels.add_argument("--json", action="store_true", help="Output as JSON")

    # ── check ──
    p_check = sub.add_parser("check", help="Check a specific channel")
    p_check.add_argument("channel", help="Channel name (e.g. youtube, twitter)")

    # ── search ──
    p_search = sub.add_parser("search", help="Search across channels")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("--channel", "-c", default="", help="Channel to search (default: all)")

    # ── read ──
    p_read = sub.add_parser("read", help="Read a URL")
    p_read.add_argument("url", help="URL to read")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "doctor":
        config = Config()
        print(format_report(config))

    elif args.command == "channels":
        channels = get_all_channels()
        if args.json:
            data = [
                {
                    "name": ch.name,
                    "description": ch.description,
                    "tier": ch.tier,
                    "backends": ch.backends,
                }
                for ch in channels
            ]
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print(f"Available channels ({len(channels)}):")
            for ch in channels:
                tier_label = {0: "zero-config", 1: "needs config", 2: "needs setup"}.get(ch.tier, "?")
                print(f"  {ch.name:20s} [{tier_label}] {ch.description} — backends: {', '.join(ch.backends)}")

    elif args.command == "check":
        config = Config()
        ch = get_channel(args.channel, config)
        if not ch:
            print(f"Unknown channel: {args.channel}")
            print(f"Available: {', '.join(c.name for c in get_all_channels())}")
            sys.exit(1)
        status, message = ch.check(config)
        active = getattr(ch, "active_backend", None)
        print(f"Channel: {ch.name} ({ch.description})")
        print(f"Status: {status}")
        print(f"Message: {message}")
        if active:
            print(f"Active backend: {active}")

    elif args.command == "search":
        config = Config()
        if args.channel:
            ch = get_channel(args.channel, config)
            if not ch:
                print(f"Unknown channel: {args.channel}")
                sys.exit(1)
            if hasattr(ch, "search"):
                results = ch.search(args.query)
                print(json.dumps(results, indent=2, ensure_ascii=False))
            else:
                print(f"Channel '{args.channel}' does not support search")
        else:
            print("Specify a channel with --channel for search")

    elif args.command == "read":
        config = Config()
        from web_research.core import find_channel_for_url
        ch = find_channel_for_url(args.url, config)
        if not ch:
            print(f"No channel found for URL: {args.url}")
            sys.exit(1)
        if hasattr(ch, "read"):
            result = ch.read(args.url)
            if isinstance(result, str):
                print(result)
            else:
                print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"Channel '{ch.name}' does not support read")


if __name__ == "__main__":
    main()
