"""CLI for ops-conventional-release."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import bump_version, parse_commits, render_changelog


def build_parser():
    p = argparse.ArgumentParser(
        prog="ops-conventional-release",
        description="Compute SemVer bumps and changelogs from Conventional Commits.",
    )
    p.add_argument("--current", default="0.1.0", help="current version, e.g. 1.2.3")
    p.add_argument("--date", default="", help="release date label for the changelog heading")
    p.add_argument("--json", action="store_true", help="emit JSON instead of Markdown")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    raw = sys.stdin.read()
    messages = [line for line in raw.splitlines() if line.strip()]
    commits = parse_commits(messages)
    next_version = bump_version(args.current, commits)
    if args.json:
        print(
            json.dumps(
                {
                    "current": args.current,
                    "next": next_version,
                    "commits": [c.to_dict() for c in commits],
                },
                indent=2,
            )
        )
    else:
        print(render_changelog(next_version, commits, date=args.date), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
