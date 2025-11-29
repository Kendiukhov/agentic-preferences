#!/usr/bin/env python3
"""CLI for running the Agentic Process Preference Test analysis."""

from __future__ import annotations

import argparse
from pathlib import Path

from agentic_preferences import analyze_sessions, load_sessions, save_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze agentic preference session logs")
    parser.add_argument(
        "log_path",
        type=Path,
        help="Path to JSON file containing session logs",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("report.md"),
        help="Where to write the markdown report",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sessions = load_sessions(args.log_path)
    analysis = analyze_sessions(sessions)
    save_report(args.output, analysis)
    print(f"Wrote report to {args.output}")


if __name__ == "__main__":
    main()
