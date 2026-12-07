#!/bin/sh
# Assemble the dashboard artifact folder from the repo: index, manifest, calls, edition HTML, PDFs.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:-/home/claude/dash_out}
rm -rf "$OUT"; mkdir -p "$OUT/editions" "$OUT/pdf"
cp "$HERE/dashboard/index.html" "$HERE/manifest.json" "$HERE/calls.json" "$OUT/"
cp "$HERE"/editions/*.html "$OUT/editions/"
cp "$HERE"/pdf/*.pdf "$OUT/pdf/"
find "$OUT" -type f | sort
