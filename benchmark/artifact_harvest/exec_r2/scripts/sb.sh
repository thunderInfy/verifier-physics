# Run a command under bubblewrap with no network: whole FS read-only, private /tmp, the scratch root (julia,
# venvs, sources, depot) read-only, only <outdir> writable. Usage: bash sb.sh <outdir> <cmd...>
# (Same sandbox as the spike's scripts/sb.sh, rooted at /tmp/w0708; the worktree is read-only like the rest of /.)
OUT=$1; shift
mkdir -p "$OUT"
exec bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0708 /tmp/w0708 --bind "$OUT" "$OUT" --chdir "$OUT" \
  --setenv HOME "$OUT" --setenv MPLCONFIGDIR "$OUT/.mpl" "$@"
