#!/usr/bin/env bash
# Build main.pdf, then companion.pdf, with tectonic; fail on undefined references or overfull boxes.
# main.tex is built with its intermediate files kept: companion.tex reads main.lor (the paper's reproducibility
# markers) and main.aux (its labels). The first build of a new package needs network (tectonic fetches it once,
# then caches it).
set -euo pipefail
cd "$(dirname "$0")"
TECTONIC=${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}
for doc in main companion; do
  "$TECTONIC" -X compile "$doc.tex" --keep-logs --keep-intermediates
  if grep -E 'undefined|Overfull' "$doc.log"; then
    echo "build.sh: undefined references or overfull boxes in $doc (above)" >&2
    exit 1
  fi
done
