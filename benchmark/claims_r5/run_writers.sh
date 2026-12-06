#!/bin/sh
# Round 5 stage A (benchmark/ARTIFACT_PREREG.md s15, 15.A3): start ONE clean-room writer for one repository.
#
#   sh benchmark/claims_r5/run_writers.sh <owner/name> <1|2>
#
# The writer sees only the docs bundle benchmark/claims_r5/docs/<owner>__<name>/ (made by make_docs.py, committed
# and hashed before any writer starts) and gets WRITER_BRIEF.md as its task, the same file for every writer. Its one
# output, claims.json, is committed by the office to benchmark/claims_r5/out/<owner>__<name>/w<i>/claims.json.
# 15.A3: `office audit <id>` must show no path outside the folder, else the output is void and is rerun once.
# The repository must be one of the 26 rows of benchmark/claims_r5/REPOS.md. Run from the repository root.
set -eu

if [ $# -ne 2 ]; then
    echo "usage: sh benchmark/claims_r5/run_writers.sh <owner/name> <1|2>" >&2
    exit 2
fi
repo=$1
w=$2
case "$w" in
    1|2) ;;
    *) echo "writer index must be 1 or 2, got '$w'" >&2; exit 2 ;;
esac
if ! grep -q "^| [0-9]* | $repo | " benchmark/claims_r5/REPOS.md; then
    echo "'$repo' is not a repository of benchmark/claims_r5/REPOS.md" >&2
    exit 2
fi
dir=$(printf '%s' "$repo" | sed 's#/#__#')
bundle=benchmark/claims_r5/docs/$dir
if [ ! -f "$bundle/MANIFEST.json" ]; then
    echo "no bundle at $bundle (run make_docs.py and commit it first)" >&2
    exit 2
fi
exec office spawn --clean \
    --title "r5 writer $repo w$w" \
    --task-file benchmark/claims_r5/WRITER_BRIEF.md \
    --file "$bundle" \
    --output claims.json \
    --save-as "benchmark/claims_r5/out/$dir/w$w/claims.json"
