#!/usr/bin/env bash
# Every Lean step of the rerun, one at a time, resumable (a step whose cache exists is skipped; probe.py keeps
# finished chunks of an interrupted step). Run from the repository root:
#   office detach --log /tmp/<log> -- 'bash research/next-paper/seeded-referee/probe/v4/run_all.sh'
set -u
PR=research/next-paper/seeded-referee/probe/v4/probe.py
L=research/next-paper/seeded-referee/probe/v4/lean
step() {  # step <cache file> <args...>
  local f=$1; shift
  if [ -f "$L/$f" ]; then echo "skip $f (cached)"; return 0; fi
  echo "=== $(date -u +%H:%M:%S) $*"
  uv run python "$PR" "$@" || echo "!!! step failed: $*"
}
for arm in Q-b D-mono Q-a N D; do step "labels-$arm.json" --lean labels --arm "$arm"; done
for arm in O C; do step "labels-$arm.json" --lean labels --arm "$arm" --chunk 2; done
for arm in Q-b D-mono Q-a N D O C; do step "labels-$arm-2N.json" --lean labels2n --arm "$arm" --chunk 1; done
for arm in Q-b D-mono Q-a N D; do step "truth-$arm.json" --lean truth --arm "$arm"; done
for arm in C O; do step "truth-$arm.json" --lean truth --arm "$arm" --chunk 10; done
for arm in Q-b D-mono Q-a N D C O; do step "truth-$arm-2N.json" --lean truth2n --arm "$arm" --chunk 5; done
echo "=== $(date -u +%H:%M:%S) assemble"
uv run python "$PR"
echo "=== $(date -u +%H:%M:%S) all done"
