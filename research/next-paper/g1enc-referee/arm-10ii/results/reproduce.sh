#!/usr/bin/env bash
# Check that the committed score files follow from the committed inputs. This is NOT a second scoring: the scoring
# ran once (PREREG-10ii.md; see RUNLOG.md); this re-runs the same call on the published files and diffs the output.
# Run from the repository root:  bash research/next-paper/g1enc-referee/arm-10ii/results/reproduce.sh
set -euo pipefail
ARM=research/next-paper/g1enc-referee/arm-10ii
RES=$ARM/results
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/codex" "$T/claude" "$T/out"

# run -> (engine, bundle), as in each runs/rN/run.json; checked against the file below.
MAP="r1 codex b10p
r2 codex b10f
r3 claude b10p
r4 claude b10f"
while read -r run engine bundle; do
    grep -q "\"engine\": \"$engine\"" "$RES/runs/$run/run.json"
    grep -q "\"bundle\": \"$bundle\"" "$RES/runs/$run/run.json"
    cp "$RES/runs/$run/review.json" "$T/$engine/$bundle.json"
done <<< "$MAP"
cp "$ARM/key.json" "$T/key.json"

echo "inputs (sha256, checked against score-inputs.sha256):"
(cd "$T" && sha256sum codex/b10p.json codex/b10f.json claude/b10p.json claude/b10f.json key.json)
cp "$RES/score-inputs.sha256" "$T/score-inputs.sha256"
(cd "$T" && sha256sum -c score-inputs.sha256)

uv run python $ARM/score_10ii.py --reviews "$T/codex" --second "$T/claude" \
    --json "$T/out/score.json" > "$T/out/score.txt"
uv run python $ARM/score_10ii.py --reviews "$T/claude" --second "$T/codex" \
    --json "$T/out/score-swapped.json" > "$T/out/score-swapped.txt"

# Located catches (PREREG-10ii section 5): --located reads the two readers' files for the --reviews referee only, so
# each referee is --reviews once, with its own readers' files. Reader files checked against score-located-inputs.sha256.
(cd "$RES" && sha256sum -c score-located-inputs.sha256)
uv run python $ARM/score_10ii.py --reviews "$T/codex" --second "$T/claude" \
    --located "$RES/located/readerA-codex.json" "$RES/located/readerB-codex.json" \
    --json "$T/out/score-located-codex.json" > "$T/out/score-located-codex.txt"
uv run python $ARM/score_10ii.py --reviews "$T/claude" --second "$T/codex" \
    --located "$RES/located/readerA-claude.json" "$RES/located/readerB-claude.json" \
    --json "$T/out/score-located-claude.json" > "$T/out/score-located-claude.txt"

echo "score.json sha256 (the one scoring, RUNLOG.md: e4c2b24808722351fd2d5a16bb1554f027a10dad38873753aa01499e983b9c31):"
sha256sum "$T/out/score.json" | cut -d' ' -f1
status=0
for f in score.txt score.json score-swapped.txt score-swapped.json \
         score-located-codex.txt score-located-codex.json score-located-claude.txt score-located-claude.json; do
    if diff -u "$RES/$f" "$T/out/$f"; then
        echo "same: $f"
    else
        echo "DIFFERS: $f"
        status=1
    fi
done
exit $status
