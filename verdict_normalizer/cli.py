"""CLI: verdict-normalizer [--preset acceptance|claim|yesno] [TEXT ...]

Reads TEXT from arguments, or stdin when no arguments are given.
Prints exactly one verdict word. Exit code 0 always on success.
"""
from __future__ import annotations

import argparse
import sys

from .core import PRESETS, VerdictSpec, normalize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="verdict-normalizer",
        description="Normalize free-form LLM verdict output to a strict enum.",
    )
    parser.add_argument(
        "--preset",
        choices=sorted(PRESETS),
        default="acceptance",
        help="verdict enum preset (default: acceptance)",
    )
    parser.add_argument(
        "--verdicts",
        help="custom comma-separated enum, cautious verdict first "
        "(overrides --preset); last-resort default is the first entry",
    )
    parser.add_argument("text", nargs="*", help="raw LLM output; stdin if omitted")
    args = parser.parse_args(argv)

    if args.verdicts:
        verdicts = tuple(v.strip().lower() for v in args.verdicts.split(",") if v.strip())
        spec = VerdictSpec(verdicts=verdicts, default=verdicts[0])
    else:
        spec = PRESETS[args.preset]

    raw = " ".join(args.text) if args.text else sys.stdin.read()
    print(normalize(raw, spec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
