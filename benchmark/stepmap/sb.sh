# Run a command under bubblewrap with no network, for the round-3 soundness runs (s13.3 amendment item (7) asks it
# for the harvest; the 13.5 re-run tests it here). Whole filesystem read-only, a private /tmp, the route (b) scratch
# root (/tmp/w0708: Julia, the pyGIMLi venv, the pinned sources, the depot) read-only, this worktree read-only, and
# only <outdir> writable. Usage: bash sb.sh <outdir> <cmd...>
OUT=$1; shift
WT=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$OUT"
exec bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0708 /tmp/w0708 --ro-bind "$WT" "$WT" --bind "$OUT" "$OUT" --chdir "$OUT" \
  --setenv HOME "$OUT" --setenv MPLCONFIGDIR "$OUT/.mpl" --setenv JULIA_DEPOT_PATH "$OUT/depot:/tmp/w0708/depot" \
  --setenv PYTHONDONTWRITEBYTECODE 1 --setenv UV_NO_SYNC 1 "$@"
