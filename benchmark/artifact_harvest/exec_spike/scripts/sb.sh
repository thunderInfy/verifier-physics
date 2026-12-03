# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# Run a command under bubblewrap with no network: whole FS read-only, private /tmp, the spike tree
# (/tmp/w0644: venvs, sources, scripts) read-only, only $OUT writable. Usage: sb.sh <outdir> <cmd...>
OUT=$1; shift
mkdir -p "$OUT"
exec bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0644 /tmp/w0644 --bind "$OUT" "$OUT" --chdir "$OUT" \
  --setenv HOME "$OUT" --setenv MPLCONFIGDIR "$OUT/.mpl" "$@"
