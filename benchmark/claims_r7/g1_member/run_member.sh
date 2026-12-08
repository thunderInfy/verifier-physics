# Round 7, G1: run member.jl once, in a fresh process, in the round 7 Trixi project (rebuild_env_r7.sh).
# Usage: bash benchmark/claims_r7/g1_member/run_member.sh OUTDIR
# The environment is set here, not inherited: OPENBLAS_NUM_THREADS=1 and JULIA_NUM_THREADS=1 (PREREG_R7.md, entry
# "Round 7, G1", item 4: the pin applies to the #0 / #1 member only), offline Pkg, the r7 depot before the probe depot.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:?usage: run_member.sh OUTDIR}
R7=/tmp/w0708/h3/r7/trixi-framework__Trixi.jl
mkdir -p "$OUT"
env -i PATH=/usr/bin:/bin HOME="$OUT" JULIA_DEPOT_PATH="$R7/depot:/tmp/w0708/depot" JULIA_PKG_OFFLINE=true \
  OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=1 \
  /usr/bin/time -v -o "$OUT/time.txt" \
  /tmp/w0708/julia/bin/julia --startup-file=no --history-file=no --project="$R7/jl" "$HERE/member.jl" \
  "$R7/src/docs/src/time_integration.md" "$OUT" > "$OUT/stdout.txt" 2> "$OUT/stderr.txt"
rc=$?
echo "member.jl exit $rc"; tail -3 "$OUT/stdout.txt"; tail -5 "$OUT/stderr.txt"
exit $rc
