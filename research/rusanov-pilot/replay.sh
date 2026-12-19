#!/bin/sh
# Run from lean/ with the precompiled dependencies on LEAN_PATH.
set -eu
pilot=../research/rusanov-pilot
pin=leanprover/lean4:v4.30.0-rc1
test "$(cat lean-toolchain)" = "$pin" || { echo "Expected $pin" >&2; exit 1; }
: "${LEAN_PATH:?Set LEAN_PATH to the compiled Mathlib and dependency directories}"
elan run "$pin" lean --version

if command -v sha256sum >/dev/null; then
  set -- sha256sum -c
else
  set -- shasum -a 256 -c
fi
"$@" <<HASHES
80420e329504c5fef901461154433707f0f5ea4a362bf1651c41e3d495c57a66  ../research/next-paper/independent-target/full/target.lean
f39f2e53585232418204c44e2295a40fb6fb2b589e1b2c1be40b5c314da4427a  $pilot/Goals.lean
HASHES

out=$(mktemp -d "$pilot/.replay.XXXXXX")
trap 'rm -rf "$out"' EXIT
export LEAN_PATH="$out:$LEAN_PATH"
elan run "$pin" lean --root="$pilot" -o "$out/Goals.olean" "$pilot/Goals.lean"
elan run "$pin" lean --root="$pilot" "$pilot/Direct.lean" > "$out/report" ||
  { cat "$out/report"; exit 1; }
cat "$out/report"
diff -u - "$out/report" <<'REPORT'
RusanovPilot.Direct.positive : RusanovPilot.Positive
RusanovPilot.Direct.sharp : RusanovPilot.Sharp
RusanovPilot.Direct.pair : RusanovPilot.Pair
'RusanovPilot.Direct.positive' depends on axioms: [propext, Classical.choice, Quot.sound]
'RusanovPilot.Direct.sharp' depends on axioms: [propext, Classical.choice, Quot.sound]
'RusanovPilot.Direct.pair' depends on axioms: [propext, Classical.choice, Quot.sound]
REPORT
