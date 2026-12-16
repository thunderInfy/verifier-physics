#!/usr/bin/env bash
# PREREG.md Amendment 1 (2026-12-16): the full relabel of the 76 seeded-referee bases on the amended harness tree
# (harness/CODED_ERRORS.md: leanrun reads Lean's coded error lines). Exactly as run_labels.sh labelled them the first
# time: the 56 texts of the base writer run (runs/k1..k3) and the 20 arm S texts (pilot 1 s1, pilot 2 s2, read from the
# frozen fresh-writer tree), each against its unit's reference, by equiv.py at its default budget
# (leanrun.HEARTBEATS = 4,000,000), ONE batch per writer run, no splitting. Outputs go to relabel-a1/lean/<run>/
# (equiv.json, equiv-errors.json, and equiv.py's own output in equiv.out); the first labelling in lean/ is not touched.
#
# Run from the repository root: bash research/next-paper/seeded-referee/bases/run_relabel_a1.sh [run ...]
# (default: k1 k2 k3 s1 s2). It refuses to run unless the checked-out harness/ is the amended tree. A run whose batch
# fails as a whole exits non-zero and is left for the team (no split, no harness change).
set -euo pipefail
SR=research/next-paper/seeded-referee
FW=research/next-paper/fresh-writer
AMENDED=4258cad3fc5a7dc751b6820d8dbd08e9705f4121
tree=$(git rev-parse HEAD:$SR/harness)
if [ "$tree" != "$AMENDED" ]; then echo "refused: HEAD:$SR/harness is $tree, not $AMENDED"; exit 1; fi
if [ -n "$(git status --porcelain -- $SR/harness)" ]; then echo "refused: $SR/harness has local changes"; exit 1; fi
echo "harness tree $tree (amended, PREREG Amendment 1)"
runs=("$@")
[ ${#runs[@]} -eq 0 ] && runs=(k1 k2 k3 s1 s2)
for r in "${runs[@]}"; do
  case $r in
    k1|k2|k3) src=$SR/bases/runs/$r ;;
    s1) src=$FW/runs/pilot/writer/s1 ;;
    s2) src=$FW/runs/pilot2/writer/s2 ;;
    *) echo "unknown run $r"; exit 1 ;;
  esac
  out=$SR/bases/relabel-a1/lean/$r
  mkdir -p "$out"
  echo "== $r ($src) $(date -u +%FT%TZ)"
  # run.txt: what the run ran on (HEAD, harness tree, local changes under physverify/ lean/ harness/, toolchain)
  {
    echo "run $r, source $src"
    echo "start $(date -u +%FT%TZ)"
    echo "HEAD $(git rev-parse HEAD)"
    echo "harness tree $tree"
    echo "local changes under physverify/ lean/ $SR/harness/: $(git status --porcelain -- physverify lean $SR/harness | wc -l)"
    echo "lean-toolchain $(cat lean/lean-toolchain)"
    echo "mathlib rev $(grep -o '"rev": "[0-9a-f]*"' lean/lake-manifest.json | head -1)"
  } > "$out/run.txt"
  uv run python $SR/harness/equiv.py --statements "$src/statements.json" --ids "$src/stage-manifest.json" \
    --out "$out/equiv.json" --errors "$out/equiv-errors.json" | tee "$out/equiv.out"
  echo "end $(date -u +%FT%TZ), exit 0" >> "$out/run.txt"
  echo "== $r done $(date -u +%FT%TZ)"
done
