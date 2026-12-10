#!/usr/bin/env bash
# Build main.pdf with tectonic; fail on undefined references or overfull boxes, if numbers.tex or the copied
# inputs are out of date with the long manuscript (sync_numbers.py rewrites them), or if the body (everything
# before the references; its last sentence carries \label{body:end}) runs past page 4.
# The first build of a new package needs network (tectonic fetches it once, then caches it).
set -euo pipefail
cd "$(dirname "$0")"
python3 -I sync_numbers.py --check
TECTONIC=${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}
"$TECTONIC" -X compile main.tex --keep-logs --keep-intermediates
if grep -E 'undefined|Overfull' main.log; then
  echo "build.sh: undefined references or overfull boxes (above)" >&2
  exit 1
fi
python3 -I - <<'EOF'
import re, sys
aux = open("main.aux", encoding="utf-8").read()
m = re.search(r"\\newlabel\{body:end\}\{\{[^{}]*\}\{(\d+)\}", aux)
if not m:
    sys.exit("build.sh: no body:end label in main.aux")
page = int(m.group(1))
print(f"build.sh: body ends on page {page} (limit 4)")
if page > 4:
    sys.exit("build.sh: the body runs past 4 pages")
EOF
