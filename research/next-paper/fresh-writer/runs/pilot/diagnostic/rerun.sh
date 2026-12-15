#!/usr/bin/env bash
# EXPLORATORY: not part of the preregistered analysis. Re-check the diagnostic's Lean files with the repository's
# Lean project (lean/, Mathlib built: `lake exe cache get && lake build PhysVerify.Scheme` there first).
# Usage, from the repository root:
#   bash research/next-paper/fresh-writer/runs/pilot/diagnostic/rerun.sh [FILE.lean ...]
# With no argument it checks every lean/*.lean of the diagnostic. Prints one line per file: OK or FAIL, the
# wall time, and Lean's messages for a failure. Exit status: the number of files that failed.
set -u
root="$(git rev-parse --show-toplevel)"
diag="$root/research/next-paper/fresh-writer/runs/pilot/diagnostic"
if [ "$#" -eq 0 ]; then
  set -- "$diag"/lean/*.lean
fi
fails=0
for f in "$@"; do
  f="$(readlink -f "$f")"
  start=$(date +%s)
  out="$(cd "$root/lean" && lake env lean "$f" 2>&1)"
  rc=$?
  secs=$(( $(date +%s) - start ))
  if [ "$rc" -eq 0 ] && ! grep -q "error" <<<"$out"; then
    echo "OK   $(basename "$f") (${secs}s)"
  else
    echo "FAIL $(basename "$f") (${secs}s)"
    echo "$out" | head -40
    fails=$((fails + 1))
  fi
  grep -i "declaration uses .sorry" <<<"$out" && fails=$((fails + 1))
done
exit "$fails"
