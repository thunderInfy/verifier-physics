#!/usr/bin/env bash
# Revision 9: rerun the harness controls (C1-C5, D1) at N and 2N, the same way signing/ did (signing/compare.py's
# header): harness/equiv.py on the committed harness/controls-v3c/<c>_statements.json and <c>_ids.json, read in
# place, each output written under signing-rev9/controls/ (never under harness/). Resumable: a run whose output
# exists is skipped. Runs P at a time (default 3). Usage, from the repository root:
#   bash research/next-paper/fresh-writer/signing-rev9/run_controls.sh [P]
set -u
root="$(git rev-parse --show-toplevel)"
fw="$root/research/next-paper/fresh-writer"
out="$fw/signing-rev9/controls"
mkdir -p "$out"
export PYTHONDONTWRITEBYTECODE=1
P="${1:-3}"
jobs=()
for c in c1 d1 c2 c3 c4 c5; do
  jobs+=("$c N 4000000" "$c 2N 8000000")
done
one() {
  c="$1"; hb="$3"
  sfx=""
  [ "$2" = "2N" ] && sfx="_2N"
  if [ -f "$out/${c}_equiv${sfx}.json" ]; then echo "skip $c$sfx (exists)"; return 0; fi
  start=$(date +%s)
  (cd "$root" && uv run python research/next-paper/fresh-writer/harness/equiv.py \
      --statements "$fw/harness/controls-v3c/${c}_statements.json" --ids "$fw/harness/controls-v3c/${c}_ids.json" \
      --out "$out/${c}_equiv${sfx}.json" --errors "$out/${c}_errors${sfx}.json" --heartbeats "$hb")
  echo "done $c$sfx rc=$? $(( $(date +%s) - start ))s"
}
export -f one
export root fw out
printf '%s\n' "${jobs[@]}" | xargs -P "$P" -L 1 bash -c 'one "$0" "$1" "$2"' 2>&1
