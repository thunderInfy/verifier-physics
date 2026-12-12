#!/usr/bin/env bash
# Build the supplement's main.pdf with tectonic into a directory under /tmp (OUT=... to choose it). Fails if its
# numbers.tex or its copies of the paper's inputs are out of date (../workshop-exact-checker/sync_numbers.py rewrites
# them; tools/sign_cover.py writes assurance_by_kind.tex), on undefined references, or on an overfull box over 5pt.
set -euo pipefail
cd "$(dirname "$0")"
python3 -I ../workshop-exact-checker/sync_numbers.py --check
TECTONIC=${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}
OUT=${OUT:-/tmp/workshop-exact-checker-supplement-build}
mkdir -p "$OUT"
"$TECTONIC" -X compile main.tex --outdir "$OUT" --keep-logs
OUT="$OUT" python3 -I - <<'EOF'
import os, re, sys
log = open(os.path.join(os.environ["OUT"], "main.log"), encoding="utf-8", errors="replace").read()
bad = [l for l in log.splitlines() if "undefined" in l]
bad += [m.group(0) for m in re.finditer(r"Overfull \\[hv]box \(([\d.]+)pt too (?:wide|high)\)[^\n]*", log)
        if float(m.group(1)) > 5]
if bad:
    print("\n".join(bad))
    sys.exit("build.sh: undefined references or overfull boxes over 5pt (above)")
pages = re.search(r"Output written on \S+ \((\d+) pages?", log).group(1)
print(f"build.sh: supplement, {pages} pages")
EOF
