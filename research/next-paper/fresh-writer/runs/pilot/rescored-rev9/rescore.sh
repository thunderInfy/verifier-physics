#!/usr/bin/env bash
# EXPLORATORY (README.md): pilot 1's frozen writer outputs through the revision 9 harness at N and 2N, then score.py.
# Usage, from the repository root: bash research/next-paper/fresh-writer/runs/pilot/rescored-rev9/rescore.sh
# Resumable: an equiv output that exists is not recomputed.
set -eu
root="$(git rev-parse --show-toplevel)"
fw="$root/research/next-paper/fresh-writer"
here="$fw/runs/pilot/rescored-rev9"
src="$fw/runs/pilot/writer/s1"
w="$here/writer/s1"
mkdir -p "$w"
export PYTHONDONTWRITEBYTECODE=1
for f in statements.json stage-manifest.json statements.clean.json; do
  [ -f "$w/$f" ] || cp "$src/$f" "$w/$f"
  cmp "$src/$f" "$w/$f"
done
cd "$root"
for spec in ":4000000" "_2N:8000000"; do
  sfx="${spec%%:*}"; hb="${spec##*:}"
  [ -f "$w/equiv$sfx.json" ] && { echo "skip equiv$sfx.json (exists)"; continue; }
  start=$(date +%s)
  uv run python research/next-paper/fresh-writer/harness/equiv.py --statements "$w/statements.json" \
      --ids "$w/stage-manifest.json" --heartbeats "$hb" --out "$w/equiv$sfx.json" --errors "$w/equiv-errors$sfx.json"
  echo "equiv$sfx done in $(( $(date +%s) - start ))s"
done
uv run python research/next-paper/fresh-writer/harness/score.py --run "$here" --phase pilot
