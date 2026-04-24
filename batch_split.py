#!/usr/bin/env python3
"""Batch-split all PDFs in a directory into panel images.

Usage:
    .venv/bin/python batch_split.py [--input input] [--output output] [--dpi 300] [--format jpg]

Behavior:
    - Scans the input directory for ``*.pdf``.
    - Invokes ``split_panels.py`` once per PDF.
    - Writes each volume to ``<output>/<pdf_stem>/`` and uses ``pdf_stem`` as filename prefix.
    - Exits with status 1 if no PDFs are found or if any volume fails.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Batch split manga PDFs into panels")
    parser.add_argument(
        "--input", default="input", help="input directory (default: input)"
    )
    parser.add_argument(
        "--output", default="output", help="output root directory (default: output)"
    )
    parser.add_argument(
        "--dpi", type=int, default=300, help="render resolution (default: 300)"
    )
    parser.add_argument("--format", choices=["jpg", "png"], default="jpg")
    parser.add_argument(
        "--scale",
        type=float,
        default=0.5,
        help="output image scale factor (default: 0.5)",
    )
    parser.add_argument(
        "--min-ratio",
        type=float,
        default=0.03,
        help="minimum panel area as fraction of page (default: 0.03)",
    )
    parser.add_argument(
        "--ltr",
        action="store_true",
        help="use left-to-right reading order (default: RTL)",
    )
    args = parser.parse_args()

    input_dir = Path(args.input)
    output_dir = Path(args.output)
    pdfs = sorted(input_dir.glob("*.pdf"))

    if not pdfs:
        print(f"No PDF files found in {input_dir}/")
        sys.exit(1)

    print(f"Found {len(pdfs)} PDF(s) in {input_dir}/\n")

    failed = []
    for pdf in pdfs:
        prefix = pdf.stem
        out = output_dir / prefix
        print(f"=== {prefix} ===")
        split_script = Path(__file__).parent / "split_panels.py"
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    str(split_script),
                    str(pdf),
                    "-o",
                    str(out),
                    "--prefix",
                    prefix,
                    "--dpi",
                    str(args.dpi),
                    "--format",
                    args.format,
                    "--scale",
                    str(args.scale),
                    "--min-ratio",
                    str(args.min_ratio),
                    *(["--ltr"] if args.ltr else []),
                ],
            )
            if result.returncode != 0:
                failed.append(prefix)

    print(f"\n{'=' * 40}")
    print(f"Done: {len(pdfs) - len(failed)}/{len(pdfs)} succeeded")
    if failed:
        print(f"Failed: {', '.join(failed)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
