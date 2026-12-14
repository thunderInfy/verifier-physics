#!/bin/bash
# W9: check RusanovFlagship.lean against the generated u7 gluing file.
#   1. emit the generated gluing files for Rusanov (tools/sign_cover.py emit-gluing) and check that the
#      schemes/burgers-rusanov.json one is the recorded bbdf8f3c127850ddda07 (lean_gluing_results.json);
#   2. compile it, unmodified, to Generated/U7Gluing.olean under $OUT (lean -R/-o; ~40 min on a 4-CPU VM);
#   3. check RusanovFlagship.lean with $OUT on LEAN_PATH, printing its axioms.
# Usage (from the repo root): bash research/next-paper/independent-target/run.sh [OUT]   (default /tmp/w9-olean)
# Needs lean/.lake with Mathlib and PhysVerify.Scheme built (lake exe cache get && lake build PhysVerify.Scheme).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
HERE=$ROOT/research/next-paper/independent-target
OUT=${1:-/tmp/w9-olean}
SHA=bbdf8f3c127850ddda07
mkdir -p "$OUT/emit" "$OUT/Generated"
cd "$ROOT"
uv run python tools/sign_cover.py emit-gluing "$OUT/emit" schemes/burgers-rusanov.json
test -f "$OUT/emit/$SHA.lean" || { echo "generated file is not $SHA.lean: the u7 text changed"; exit 1; }
if [ ! -f "$OUT/Generated/U7Gluing.olean" ] || ! cmp -s "$OUT/emit/$SHA.lean" "$OUT/Generated/U7Gluing.lean"; then
  cp "$OUT/emit/$SHA.lean" "$OUT/Generated/U7Gluing.lean"
  echo "compiling Generated.U7Gluing ($(date -u +%FT%TZ))"
  t0=$(date +%s.%N)
  (cd "$ROOT/lean" && lake env lean -R "$OUT" -o "$OUT/Generated/U7Gluing.olean" "$OUT/Generated/U7Gluing.lean")
  t1=$(date +%s.%N)
  echo "Generated.U7Gluing compiled in $(echo "$t1 - $t0" | bc) s"
fi
echo "checking RusanovFlagship.lean ($(date -u +%FT%TZ))"
t0=$(date +%s.%N)
(cd "$ROOT/lean" && lake env bash -c 'LEAN_PATH="$LEAN_PATH:$0" lean "$1"' "$OUT" "$HERE/RusanovFlagship.lean")
t1=$(date +%s.%N)
echo "RusanovFlagship.lean accepted in $(echo "$t1 - $t0" | bc) s"
