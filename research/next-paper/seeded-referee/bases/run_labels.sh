#!/usr/bin/env bash
# Lean labels of the seeded-referee bases (PREREG.md section 7): the 56 texts of the base writer run (runs/k1..k3) and
# the 20 arm S texts (pilot 1 s1, pilot 2 s2, read from the frozen fresh-writer tree), each against its unit's
# reference, by the pinned harness's equiv.py at its default budget (leanrun.HEARTBEATS = 4,000,000), exactly as
# harness/SCORING.md's "Commands" label a writer run. Outputs go to lean/<run>/ next to this file.
#
# Run from the repository root: bash research/next-paper/seeded-referee/bases/run_labels.sh [run ...]
# (default: k1 k2 k3 s1 s2). It refuses to run unless the checked-out harness/ is the pinned tree (section 13).
# On 2026-12-16 this ran k1, s1 and s2 to completion; k2 and k3 failed as whole batches (leanrun BatchFailed) and were
# labelled by split_labels.py (same equiv.py, batches split around the failing texts; see LABELS.md).
set -euo pipefail
SR=research/next-paper/seeded-referee
FW=research/next-paper/fresh-writer
PINNED=babfdda317dd6f45c3ff6fd42daaceb1b54b81ce
tree=$(git rev-parse HEAD:$SR/harness)
if [ "$tree" != "$PINNED" ]; then echo "refused: HEAD:$SR/harness is $tree, not $PINNED"; exit 1; fi
if [ -n "$(git status --porcelain -- $SR/harness)" ]; then echo "refused: $SR/harness has local changes"; exit 1; fi
echo "harness tree $tree (pinned)"
runs=("$@")
[ ${#runs[@]} -eq 0 ] && runs=(k1 k2 k3 s1 s2)
for r in "${runs[@]}"; do
  case $r in
    k1|k2|k3) src=$SR/bases/runs/$r ;;
    s1) src=$FW/runs/pilot/writer/s1 ;;
    s2) src=$FW/runs/pilot2/writer/s2 ;;
    *) echo "unknown run $r"; exit 1 ;;
  esac
  out=$SR/bases/lean/$r
  mkdir -p "$out"
  echo "== $r ($src) $(date -u +%FT%TZ)"
  uv run python $SR/harness/equiv.py --statements "$src/statements.json" --ids "$src/stage-manifest.json" \
    --out "$out/equiv.json" --errors "$out/equiv-errors.json"
  echo "== $r done $(date -u +%FT%TZ)"
done
