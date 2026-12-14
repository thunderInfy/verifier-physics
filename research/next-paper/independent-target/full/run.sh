#!/bin/bash
# W9-full: check RusanovFull.lean against the generated u7 gluing file and the generated sharpness theorems.
#   1. check that target.lean is the clean-room output (sha256 = target.lean.clean.json's output_sha256) and that
#      RusanovFull.lean pastes it byte for byte;
#   2. emit the generated gluing files for Rusanov (tools/sign_cover.py emit-gluing) and check that the
#      schemes/burgers-rusanov.json one is the recorded bbdf8f3c127850ddda07 (lean_gluing_results.json);
#   3. emit the sharpness theorems (emit_sharp.py: recomputed by physverify.parametric, equal to the record
#      parametric/burgers-rusanov-monotone-sharp.record.json) and check the file's sha256;
#   4. compile both, unmodified, to Generated/U7Gluing.olean and Generated/RusanovSharp.olean under $OUT
#      (lean -R/-o; the gluing file takes ~40-60 min on a 4-CPU VM, skipped if the .olean is there for the same text);
#   5. check RusanovFull.lean with $OUT on LEAN_PATH, printing its axioms.
# Usage (from the repo root): bash research/next-paper/independent-target/full/run.sh [OUT]   (default /tmp/w9full-olean)
# Needs lean/.lake with Mathlib and PhysVerify.Scheme built (lake exe cache get && lake build PhysVerify.Scheme).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../../../.." && pwd)
HERE=$ROOT/research/next-paper/independent-target/full
OUT=${1:-/tmp/w9full-olean}
SHA=bbdf8f3c127850ddda07
SHARP_SHA=cb16dcec1cce2601d5ef9db6f711e5e569f2b767b398db0d49f39f28cc3edaa2
mkdir -p "$OUT/emit" "$OUT/Generated"
cd "$ROOT"
uv run python - "$HERE" <<'EOF'
import hashlib, json, sys
from pathlib import Path
here = Path(sys.argv[1])
target = (here / "target.lean").read_text()
want = json.loads((here / "target.lean.clean.json").read_text())["output_sha256"]
assert hashlib.sha256(target.encode()).hexdigest() == want, "target.lean is not the clean-room output"
assert f"noncomputable section\n\n{target}\nend\n" in (here / "RusanovFull.lean").read_text(), "target not pasted verbatim"
print(f"target.lean sha256 {want} (manifest), pasted verbatim in RusanovFull.lean")
EOF
uv run python tools/sign_cover.py emit-gluing "$OUT/emit" schemes/burgers-rusanov.json
test -f "$OUT/emit/$SHA.lean" || { echo "generated file is not $SHA.lean: the u7 text changed"; exit 1; }
uv run python "$HERE/emit_sharp.py" "$OUT/emit/RusanovSharp.lean"
echo "$SHARP_SHA  $OUT/emit/RusanovSharp.lean" | sha256sum -c -
compile() {  # compile $OUT/emit/$1.lean to Generated/$2.olean unless that is already done for the same text
  if [ ! -f "$OUT/Generated/$2.olean" ] || ! cmp -s "$OUT/emit/$1.lean" "$OUT/Generated/$2.lean"; then
    cp "$OUT/emit/$1.lean" "$OUT/Generated/$2.lean"
    echo "compiling Generated.$2 ($(date -u +%FT%TZ))"
    t0=$(date +%s.%N)
    (cd "$ROOT/lean" && lake env lean -R "$OUT" -o "$OUT/Generated/$2.olean" "$OUT/Generated/$2.lean")
    t1=$(date +%s.%N)
    echo "Generated.$2 compiled in $(echo "$t1 - $t0" | bc) s"
  else
    echo "Generated.$2: .olean already built from the same text, reused"
  fi
}
compile RusanovSharp RusanovSharp
compile "$SHA" U7Gluing
echo "checking RusanovFull.lean ($(date -u +%FT%TZ))"
t0=$(date +%s.%N)
(cd "$ROOT/lean" && lake env bash -c 'LEAN_PATH="$LEAN_PATH:$0" lean "$1"' "$OUT" "$HERE/RusanovFull.lean")
t1=$(date +%s.%N)
echo "RusanovFull.lean accepted in $(echo "$t1 - $t0" | bc) s"
