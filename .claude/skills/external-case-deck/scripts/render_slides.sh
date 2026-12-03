#!/usr/bin/env bash
# Render every slide of a .pptx to PNG for visual QA.
# Usage: bash render_slides.sh deck.pptx [out_dir]
# Needs LibreOffice (soffice) and poppler (pdftoppm).
set -euo pipefail
DECK="$1"; OUT="${2:-rendered}"
mkdir -p "$OUT"
soffice --headless --convert-to pdf --outdir "$OUT" "$DECK" >/dev/null 2>&1
PDF="$OUT/$(basename "${DECK%.*}").pdf"
pdftoppm -png -r 80 "$PDF" "$OUT/slide"
ls "$OUT"/slide-*.png
