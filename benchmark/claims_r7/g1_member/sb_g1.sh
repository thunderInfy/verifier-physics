# Round 7, G1 (PREREG_R7.md, entry "Round 7, G1", item 4): benchmark/stepmap/sb.sh for the Trixi.jl #0 / #1 probes
# only. Same sandbox (no network, whole filesystem read-only, private /tmp, /tmp/w0708 and this worktree read-only,
# only <outdir> writable); three differences: the round 7 Trixi depot sits between the work depot and the shared
# depot, and OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=1 are set. sb.sh itself is pinned (PIN_CANDIDATE.md) and is
# not edited; every other key keeps running under it. Usage: bash sb_g1.sh <outdir> <cmd...>
OUT=$1; shift
WT=$(cd "$(dirname "$0")/../../.." && pwd)
R7=/tmp/w0708/h3/r7/trixi-framework__Trixi.jl
mkdir -p "$OUT"
exec bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0708 /tmp/w0708 --ro-bind "$WT" "$WT" --bind "$OUT" "$OUT" --chdir "$OUT" \
  --setenv HOME "$OUT" --setenv MPLCONFIGDIR "$OUT/.mpl" --setenv JULIA_DEPOT_PATH "$OUT/depot:$R7/depot:/tmp/w0708/depot" \
  --setenv OPENBLAS_NUM_THREADS 1 --setenv JULIA_NUM_THREADS 1 \
  --setenv PYTHONDONTWRITEBYTECODE 1 --setenv UV_NO_SYNC 1 "$@"
