#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! poetry -C "$SCRIPT_DIR" run pdfstitch --help &>/dev/null; then
    echo "Error: pdfstitch not available." >&2
    echo "Run 'poetry install' from $SCRIPT_DIR first." >&2
    exit 1
fi

run_pdfstitch() {
    poetry -C "$SCRIPT_DIR" run pdfstitch "$@"
}

if [[ $# -ne 1 || ! -d "$1" ]]; then
    echo "Usage: $0 <directory>" >&2
    exit 1
fi

input_dir="${1%/}"
output_dir="${input_dir}_stitched"

echo "Input:  $input_dir"
echo "Output: $output_dir"
echo ""

count=0
errors=0

while IFS= read -r pdf; do
    rel_path="${pdf#"$input_dir"/}"
    rel_dir="$(dirname "$rel_path")"
    stem="$(basename "$pdf" .pdf)"

    if [[ "$rel_dir" == "." ]]; then
        out_subdir="$output_dir"
    else
        out_subdir="$output_dir/$rel_dir"
    fi

    mkdir -p "$out_subdir"

    vertical_out="$out_subdir/${stem}_vertical.pdf"
    horizontal_out="$out_subdir/${stem}_horizontal.pdf"

    echo "Stitching: $rel_path"

    failed=0
    run_pdfstitch "$pdf" -d vertical   -o "$vertical_out"   || failed=1
    run_pdfstitch "$pdf" -d horizontal -o "$horizontal_out" || failed=1

    if [[ $failed -eq 0 ]]; then
        echo "  → ${vertical_out#"$output_dir"/}"
        echo "  → ${horizontal_out#"$output_dir"/}"
        count=$((count + 1))
    else
        echo "  ✗ Failed: $rel_path" >&2
        errors=$((errors + 1))
    fi
done < <(find "$input_dir" -type f -iname "*.pdf" | sort)

echo ""
echo "Done: $count PDF(s) stitched, $errors failure(s)."
[[ $errors -eq 0 ]] || exit 1
