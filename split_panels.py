#!/usr/bin/env python3
"""Split manga PDF pages into individual panel images.

Usage:
    .venv/bin/python split_panels.py <input.pdf> [options]

Behavior:
    - Renders each PDF page at the requested DPI via PyMuPDF.
    - Detects panel candidates with OpenCV contour extraction.
    - Sorts panels in RTL order by default (or LTR with ``--ltr``).
    - Falls back to full-page output if no panels are detected.
    - Saves files as ``{prefix}-p{page:03d}-{panel:02d}.{format}``.
"""

import argparse
import sys
from pathlib import Path

import cv2
import fitz  # pymupdf
import numpy as np
from PIL import Image


def panel_detect(
    img_bgr: np.ndarray, min_ratio: float, page_h: int, page_w: int
) -> list[tuple[int, int, int, int]]:
    """Detect manga panels; return list of (x, y, w, h) in reading order (RTL)."""
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # Invert so panel contents become white on black background
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Morphological closing fills gaps caused by speech bubbles and text
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=3)

    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    page_area = page_h * page_w
    min_area = page_area * min_ratio
    max_area = page_area * 0.98  # exclude the page boundary contour itself

    boxes = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        if area < min_area or area > max_area:
            continue
        aspect = w / h
        if aspect < 0.1 or aspect > 10:
            continue
        boxes.append((x, y, w, h))

    if not boxes:
        return []

    return _sort_rtl(boxes, page_h)


def _sort_rtl(
    boxes: list[tuple[int, int, int, int]], page_h: int
) -> list[tuple[int, int, int, int]]:
    """Japanese reading order: rows top-to-bottom, panels within each row right-to-left."""
    row_tol = (
        page_h * 0.05
    )  # Y-coordinate tolerance for grouping panels into the same row

    # Sort by Y then cluster into rows
    sorted_by_y = sorted(boxes, key=lambda b: b[1])
    rows: list[list[tuple[int, int, int, int]]] = []
    for box in sorted_by_y:
        placed = False
        for row in rows:
            row_y = sum(b[1] for b in row) / len(row)
            if abs(box[1] - row_y) <= row_tol:
                row.append(box)
                placed = True
                break
        if not placed:
            rows.append([box])

    result = []
    for row in rows:
        row.sort(key=lambda b: b[0], reverse=True)  # right-to-left within each row
        result.extend(row)
    return result


def _sort_ltr(
    boxes: list[tuple[int, int, int, int]], page_h: int
) -> list[tuple[int, int, int, int]]:
    """Left-to-right reading order."""
    row_tol = page_h * 0.05
    sorted_by_y = sorted(boxes, key=lambda b: b[1])
    rows: list[list[tuple[int, int, int, int]]] = []
    for box in sorted_by_y:
        placed = False
        for row in rows:
            row_y = sum(b[1] for b in row) / len(row)
            if abs(box[1] - row_y) <= row_tol:
                row.append(box)
                placed = True
                break
        if not placed:
            rows.append([box])

    result = []
    for row in rows:
        row.sort(key=lambda b: b[0])
        result.extend(row)
    return result


def process_pdf(
    pdf_path: Path,
    output_dir: Path,
    dpi: int,
    min_ratio: float,
    prefix: str,
    fmt: str,
    ltr: bool,
    scale: float = 0.5,
) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    total = 0

    for page_num in range(len(doc)):
        page = doc[page_num]
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat, alpha=False)

        img_pil = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img_bgr = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
        page_h, page_w = img_bgr.shape[:2]

        boxes = panel_detect(img_bgr, min_ratio, page_h, page_w)

        # Fall back to full page when no panels are detected (e.g. cover pages)
        if not boxes:
            boxes = [(0, 0, page_w, page_h)]

        if ltr:
            boxes = _sort_ltr(boxes, page_h)

        for i, (x, y, w, h) in enumerate(boxes, start=1):
            panel_img = img_pil.crop((x, y, x + w, y + h))
            if scale != 1.0:
                panel_img = panel_img.resize(
                    (round(panel_img.width * scale), round(panel_img.height * scale)),
                    Image.LANCZOS,
                )
            filename = f"{prefix}-p{page_num + 1:03d}-{i:02d}.{fmt}"
            out_path = output_dir / filename
            panel_img.save(str(out_path), quality=90 if fmt == "jpg" else None)
            print(f"  saved: {filename}  ({w}×{h}px)")
            total += 1

        print(f"[page {page_num + 1}/{len(doc)}] {len(boxes)} panel(s) detected")

    doc.close()
    return total


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Split manga PDF pages into individual panel images"
    )
    parser.add_argument("input", type=Path, help="path to input PDF")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output"),
        help="output directory (default: ./output)",
    )
    parser.add_argument(
        "--dpi", type=int, default=300, help="render resolution (default: 300)"
    )
    parser.add_argument(
        "--min-ratio",
        type=float,
        default=0.03,
        help="minimum panel area as fraction of page (default: 0.03)",
    )
    parser.add_argument(
        "--prefix",
        type=str,
        default=None,
        help="output filename prefix (default: PDF filename)",
    )
    parser.add_argument(
        "--format",
        choices=["jpg", "png"],
        default="jpg",
        help="output format (default: jpg)",
    )
    parser.add_argument(
        "--ltr",
        action="store_true",
        help="use left-to-right reading order (default: RTL)",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=0.5,
        help="output image scale factor (default: 0.5)",
    )
    args = parser.parse_args()

    if not args.input.exists():
        print(f"error: file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    prefix = args.prefix or args.input.stem
    print(f"input:  {args.input}")
    print(
        f"output: {args.output}/  prefix: {prefix}  dpi: {args.dpi}  format: {args.format}"
    )
    print(f"order:  {'left-to-right' if args.ltr else 'right-to-left (Japanese)'}")
    print(f"scale:  {args.scale}")
    print()

    total = process_pdf(
        pdf_path=args.input,
        output_dir=args.output,
        dpi=args.dpi,
        min_ratio=args.min_ratio,
        prefix=prefix,
        fmt=args.format,
        ltr=args.ltr,
        scale=args.scale,
    )
    print(f"\ndone! {total} panels saved → {args.output}/")


if __name__ == "__main__":
    main()
