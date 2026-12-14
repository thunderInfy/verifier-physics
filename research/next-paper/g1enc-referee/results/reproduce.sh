#!/usr/bin/env bash
# Check that the committed score files follow from the committed inputs. This is NOT a second scoring: the scoring
# ran once (PREREG.md section 8); this re-runs the same calls on the published files and diffs the output.
# Run from the repository root:  bash research/next-paper/g1enc-referee/results/reproduce.sh
set -euo pipefail
HERE=research/next-paper/g1enc-referee
RES=$HERE/results
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/codex" "$T/claude" "$T/out"

# run -> (engine, bundle), as in each runs/rNN/run.json; checked against the file below.
MAP="r01 codex b0
r02 codex b1
r03 codex b2
r04 codex b3
r05 codex b4
r06 claude b0
r07 claude b1
r08 claude b2
r09 claude b3
r10 claude b4"
while read -r run engine bundle; do
    grep -q "\"engine\": \"$engine\"" "$RES/runs/$run/run.json"
    grep -q "\"bundle\": \"$bundle\"" "$RES/runs/$run/run.json"
    cp "$RES/runs/$run/review.json" "$T/$engine/$bundle.json"
done <<< "$MAP"

echo "inputs (sha256, compare with score-inputs.sha256 and score-located-inputs.sha256):"
sha256sum "$T"/codex/*.json "$T"/claude/*.json "$HERE/mutants/key.json" | sed "s|$T/||"
(cd "$RES" && sha256sum -c score-located-inputs.sha256)

KEY=$HERE/mutants/key.json
uv run python $HERE/score.py --key $KEY --reviews "$T/codex" --second "$T/claude" \
    --json "$T/out/score-codex-first.json" > "$T/out/score.txt"
uv run python $HERE/score.py --key $KEY --reviews "$T/claude" --second "$T/codex" \
    --json "$T/out/score-claude-first.json" > "$T/out/score-swapped.txt"
uv run python $HERE/score.py --key $KEY --reviews "$T/codex" \
    --located "$RES/located/readerA-codex.json" "$RES/located/readerB-codex.json" \
    --json "$T/out/score-located-codex.json" > "$T/out/score-located-codex.txt"
uv run python $HERE/score.py --key $KEY --reviews "$T/claude" \
    --located "$RES/located/readerA-claude.json" "$RES/located/readerB-claude.json" \
    --json "$T/out/score-located-claude.json" > "$T/out/score-located-claude.txt"

status=0
for f in score.txt score-swapped.txt score-located-codex.txt score-located-claude.txt \
         score-codex-first.json score-claude-first.json score-located-codex.json score-located-claude.json; do
    if diff -u "$RES/$f" "$T/out/$f"; then
        echo "same: $f"
    else
        echo "DIFFERS: $f"
        status=1
    fi
done
exit $status
