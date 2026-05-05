#!/usr/bin/env python3
"""CLI entry point for the extraction pipeline."""

import argparse
import sys
from pathlib import Path

from src.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract Mandi/Garo climate knowledge from .txt or .pdf files."
    )
    parser.add_argument("input", help="Path to a .txt or .pdf input file")
    parser.add_argument(
        "--output-dir", default="output",
        help="Directory for output files (default: output/)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    if input_path.suffix.lower() not in (".txt", ".pdf"):
        print("Error: input must be a .txt or .pdf file", file=sys.stderr)
        sys.exit(1)

    summary = run_pipeline(str(input_path), args.output_dir)

    print(
        f"Done.  {summary['accepted']} accepted | "
        f"{summary['rejected']} rejected | "
        f"{summary['duplicates']} duplicate pair(s)"
    )
    print(f"Outputs written to: {args.output_dir}/")


if __name__ == "__main__":
    main()
