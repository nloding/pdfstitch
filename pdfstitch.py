#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
import fitz  # PyMuPDF


def merge_pdf(input_path: Path, direction: str, output_path: Path) -> None:
    src = fitz.open(input_path)
    n = len(src)

    if n == 0:
        sys.exit("Error: PDF has no pages.")

    if n == 1:
        print("Warning: only 1 page — output will be a copy.", file=sys.stderr)

    page0 = src[0]
    w, h = page0.rect.width, page0.rect.height

    # Warn if pages have different sizes
    for i in range(1, n):
        r = src[i].rect
        if abs(r.width - w) > 1 or abs(r.height - h) > 1:
            print(f"Warning: page {i + 1} has different dimensions ({r.width}x{r.height} vs {w}x{h}); it will be stretched to fit.", file=sys.stderr)

    out = fitz.open()

    if direction == "vertical":
        out_page = out.new_page(width=w, height=h * n)
        for i in range(n):
            dest = fitz.Rect(0, i * h, w, (i + 1) * h)
            out_page.show_pdf_page(dest, src, i)
    else:  # horizontal
        out_page = out.new_page(width=w * n, height=h)
        for i in range(n):
            dest = fitz.Rect(i * w, 0, (i + 1) * w, h)
            out_page.show_pdf_page(dest, src, i)

    out.save(output_path, garbage=4, deflate=True)
    print(f"Saved: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge all pages of a PDF into a single page."
    )
    parser.add_argument("input", type=Path, help="Path to the input PDF")
    parser.add_argument(
        "-d", "--direction",
        choices=["vertical", "horizontal"],
        default="vertical",
        help="Merge direction: vertical (stacked, default) or horizontal (side-by-side)",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Output PDF path (default: <input>_merged.pdf)",
    )
    args = parser.parse_args()

    if not args.input.exists():
        sys.exit(f"Error: file not found: {args.input}")
    if args.input.suffix.lower() != ".pdf":
        sys.exit(f"Error: input must be a PDF file: {args.input}")

    output = args.output or args.input.with_stem(args.input.stem + "_stitched")
    merge_pdf(args.input, args.direction, output)


if __name__ == "__main__":
    main()
