#!/usr/bin/env bash
# Re-run the diff baseline (NOT PREREGISTERED; see DIFFBASE.md) and diff every output against the committed files.
# Stages each bundle as the referees saw it (stage_run.py), runs the frozen checker twice per bundle (the two outputs
# must be byte-identical), then re-scores and re-lists. Run from the repository root:
#   bash research/next-paper/g1enc-referee/results/diffbase/reproduce.sh
set -euo pipefail
HERE=research/next-paper/g1enc-referee
D=$HERE/results/diffbase
RUNS=$HERE/results/runs
CHK=$HERE/diffbase/diffbase.py
FROZEN=44d9c152f57eff67149d1af852d41e83d9eb258d43f51a86986dbf07e5a4bb1d
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/reviews" "$T/codex" "$T/claude"

echo "$FROZEN  $CHK" | sha256sum -c -
# the clean-room manifest records the same sha for the file it produced
grep -q "\"output_sha256\": \"$FROZEN\"" $HERE/diffbase/manifest.json
echo "manifest output_sha256: OK"

i=0
for b in b0 b1 b2 b3 b4; do
    uv run python $HERE/stage_run.py --held . --bundle "$b" --out "$T/stage/run$i" > /dev/null
    python3 -I "$CHK" --bundle "$T/stage/run$i" --out "$T/reviews/$b.json"
    python3 -I "$CHK" --bundle "$T/stage/run$i" --out "$T/again.json"
    cmp "$T/reviews/$b.json" "$T/again.json"
    i=$((i+1))
done

while read -r run engine bundle; do
    grep -q "\"engine\": \"$engine\"" "$RUNS/$run/run.json"
    grep -q "\"bundle\": \"$bundle\"" "$RUNS/$run/run.json"
    cp "$RUNS/$run/review.json" "$T/$engine/$bundle.json"
done <<'EOF'
r01 codex b0
r02 codex b1
r03 codex b2
r04 codex b3
r05 codex b4
r06 claude b0
r07 claude b1
r08 claude b2
r09 claude b3
r10 claude b4
EOF

uv run python $HERE/score.py --reviews "$D/reviews" --json "$T/score.json" > "$T/score.txt"
uv run python $HERE/score.py --reviews "$D/reviews" --second "$T/codex" > "$T/agreement-codex.txt"
uv run python $HERE/score.py --reviews "$D/reviews" --second "$T/claude" > "$T/agreement-claude.txt"
uv run python $D/mutant_issues.py > "$T/mutant-issues.txt"

status=0
for f in reviews/b0.json reviews/b1.json reviews/b2.json reviews/b3.json reviews/b4.json score.txt score.json \
         agreement-codex.txt agreement-claude.txt mutant-issues.txt; do
    if diff -u "$D/$f" "$T/$f"; then echo "same: $f"; else echo "DIFFERS: $f"; status=1; fi
done
exit $status
