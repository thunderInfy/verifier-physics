#!/bin/sh
# Round 5 stage A (benchmark/ARTIFACT_PREREG.md s15, 15.A3): start ONE clean-room writer for one repository.
#
#   sh benchmark/claims_r5/run_writers.sh <owner/name> <1|2>
#   sh benchmark/claims_r5/run_writers.sh --dev <owner/name> <1|2>     (dev dry run; never a REPOS.md repository)
#
# The writer sees only the docs bundle benchmark/claims_r5/docs/<owner>__<name>/ (made by make_docs.py, committed
# and hashed before any writer starts) and gets WRITER_BRIEF.md as its task, the same file for every writer. The bundle
# is a repo path, so the office stages it from main with git archive: the whole directory lands in the clean room at
# /work/benchmark/claims_r5/docs/<owner>__<name>/ (MANIFEST.json included; evidence paths are relative to it). Its one
# output, claims.json, is committed by the office to benchmark/claims_r5/out/<owner>__<name>/w<i>/claims.json.
# 15.A3: `office audit <id>` must show no path outside the folder, else the output is void and is rerun once.
# The repository must be one of the 26 rows of benchmark/claims_r5/REPOS.md. Run from the repository root.
# --dev: the bundle is benchmark/claims_r5/dev/docs/<owner>__<name>/ (make_docs.py --dev), the output goes to
# benchmark/claims_r5/dev/out/<owner>__<name>/w<i>/claims.json, and the repository must NOT be in REPOS.md.
# Check an output with: claims_v0.load(<claims.json>, repo=<owner/name>, bundle_dir=<bundle>) (check_evidence is the
# default evidence checker).
set -eu

usage() {
    echo "usage: sh benchmark/claims_r5/run_writers.sh [--dev] <owner/name> <1|2>" >&2
    exit 2
}
base=benchmark/claims_r5
dev=0
if [ $# -ge 1 ] && [ "$1" = "--dev" ]; then
    dev=1
    shift
fi
[ $# -eq 2 ] || usage
repo=$1
w=$2
case "$w" in
    1|2) ;;
    *) echo "writer index must be 1 or 2, got '$w'" >&2; exit 2 ;;
esac
if grep -q "^| [0-9]* | $repo | " $base/REPOS.md; then
    if [ $dev -eq 1 ]; then
        echo "'$repo' is a population repository of $base/REPOS.md: no dev run on it" >&2
        exit 2
    fi
elif [ $dev -eq 0 ]; then
    echo "'$repo' is not a repository of $base/REPOS.md" >&2
    exit 2
fi
dir=$(printf '%s' "$repo" | sed 's#/#__#')
if [ $dev -eq 1 ]; then
    bundle=$base/dev/docs/$dir
    out=$base/dev/out/$dir/w$w/claims.json
    title="r5 DEV writer $repo w$w"
else
    bundle=$base/docs/$dir
    out=$base/out/$dir/w$w/claims.json
    title="r5 writer $repo w$w"
fi
if [ ! -f "$bundle/MANIFEST.json" ]; then
    echo "no bundle at $bundle (run make_docs.py and commit it first)" >&2
    exit 2
fi
exec office spawn --clean \
    --title "$title" \
    --task-file $base/WRITER_BRIEF.md \
    --file "$bundle" \
    --output claims.json \
    --save-as "$out"
