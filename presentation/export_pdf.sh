#!/usr/bin/env bash
# Exporta la presentación reveal.js a PDF usando Chrome en modo headless.
set -euo pipefail

cd "$(dirname "$0")"
CHROME_BIN="${CHROME_BIN:-google-chrome}"

if ! command -v "$CHROME_BIN" >/dev/null 2>&1; then
  echo "No se encontró $CHROME_BIN. Instala Chrome/Chromium o define CHROME_BIN." >&2
  exit 1
fi

rm -f presentacion.pdf
"$CHROME_BIN" \
  --headless=new \
  --no-sandbox \
  --disable-gpu \
  --no-pdf-header-footer \
  --run-all-compositor-stages-before-draw \
  --virtual-time-budget=60000 \
  --print-to-pdf=presentacion.pdf \
  "file://$(pwd)/presentacion.html?print-pdf" >/dev/null 2>&1

echo "PDF generado: presentation/presentacion.pdf"
