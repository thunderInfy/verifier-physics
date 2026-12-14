#!/usr/bin/env bash
# Re-run the frozen term-diff checker on arm 10.ii (NOT PREREGISTERED; see DIFFBASE-10ii.md) and diff every output
# against the committed files. Stages b10p and b10f as the referees saw them (stage_10ii.py), runs the frozen checker
# twice per bundle (the two outputs must be byte-identical and stderr empty), then re-scores with score_10ii.py, alone
# and with --second against each referee's reviews. Run from the repository root:
#   bash research/next-paper/g1enc-referee/arm-10ii/results/diffbase/reproduce.sh
set -euo pipefail
G1=research/next-paper/g1enc-referee
ARM=$G1/arm-10ii
RES=$ARM/results
D=$RES/diffbase
FROZEN=44d9c152f57eff67149d1af852d41e83d9eb258d43f51a86986dbf07e5a4bb1d
# The checker lands on main at $G1/diffbase/diffbase.py through another branch. When this file was written it was not
# on main yet, and the run used the clean-room copy at /tmp/diffbase-commit/diffbase.py. Either path is accepted
# only at the frozen sha256.
CHK=$G1/diffbase/diffbase.py
[ -f "$CHK" ] || CHK=/tmp/diffbase-commit/diffbase.py
echo "$FROZEN  $CHK" | sha256sum -c -
# The predictions written before the run (DIFFBASE-10ii.md) are kept byte-identical.
echo "e2e834089f391fcdd3faaf24131081c3174c536307f1aad3637ee9d8007b3e72  $D/PREDICTIONS.md" | sha256sum -c -

T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/reviews" "$T/codex" "$T/claude" "$T/stage"

i=0
for b in b10p b10f; do
    uv run python $ARM/stage_10ii.py --bundle "$b" --out "$T/stage/run$i" > /dev/null
    python3 -I "$CHK" --bundle "$T/stage/run$i" --out "$T/reviews/$b.json" 2> "$T/err1"
    python3 -I "$CHK" --bundle "$T/stage/run$i" --out "$T/again.json" 2> "$T/err2"
    cmp "$T/reviews/$b.json" "$T/again.json"
    [ ! -s "$T/err1" ] && [ ! -s "$T/err2" ]
    echo "$b: two runs byte-identical, stderr empty"
    i=$((i+1))
done

while read -r run engine bundle; do
    grep -q "\"engine\": \"$engine\"" "$RES/runs/$run/run.json"
    grep -q "\"bundle\": \"$bundle\"" "$RES/runs/$run/run.json"
    cp "$RES/runs/$run/review.json" "$T/$engine/$bundle.json"
done <<'EOF'
r1 codex b10p
r2 codex b10f
r3 claude b10p
r4 claude b10f
EOF

uv run python $ARM/score_10ii.py --reviews "$D/reviews" --json "$T/score.json" > "$T/score.txt"
uv run python $ARM/score_10ii.py --reviews "$D/reviews" --second "$T/codex" \
    --json "$T/agreement-codex.json" > "$T/agreement-codex.txt"
uv run python $ARM/score_10ii.py --reviews "$D/reviews" --second "$T/claude" \
    --json "$T/agreement-claude.json" > "$T/agreement-claude.txt"

status=0
for f in reviews/b10p.json reviews/b10f.json score.txt score.json \
         agreement-codex.txt agreement-codex.json agreement-claude.txt agreement-claude.json; do
    if diff -u "$D/$f" "$T/$f"; then echo "same: $f"; else echo "DIFFERS: $f"; status=1; fi
done
exit $status
