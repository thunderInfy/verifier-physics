# Round 7, G1 (PREREG_R7.md, entry "Round 7, G1", item 6): build the Trixi.jl round 7 project, the round 3 Trixi
# lockfile plus Convex, ECOS, NLsolve from spike_g1/perk_env.Manifest.toml, with no resolve.
# Usage: bash benchmark/claims_r7/rebuild_env_r7.sh CLONE   (CLONE = a git clone of trixi-framework/Trixi.jl that has
#        the record commit). Resumable: each step writes a done marker in R7 and is skipped when it exists; a failed
#        step stops the script (remove nothing by hand unless retrying that step).
#
# Location: ONE new directory under the probe environment, R7 below. Nothing that already exists under /tmp/w0708 is
# written: the source is exported into R7/src, the project is R7/jl, and Julia runs with its own depot first
# (R7/depot:/tmp/w0708/depot), so packages and caches already in the probe depot are read and everything new goes to
# R7/depot. The Julia binary is the probe environment's (/tmp/w0708/julia, round 6 rebuild, sha256-checked tarball).
set -u
WT=$(cd "$(dirname "$0")/../.." && pwd)
CLONE=${1:?usage: rebuild_env_r7.sh CLONE}
R7=/tmp/w0708/h3/r7/trixi-framework__Trixi.jl
JL=/tmp/w0708/julia/bin/julia
LOCK7="$WT/benchmark/stepmap/out/harvest_env/logs/trixi-framework__Trixi.jl.r7.Manifest.toml"
PIN=$("$WT/.venv/bin/python" -I -c "import json,sys; print(json.load(open(sys.argv[1]))['archives']['trixi-framework/Trixi.jl']['commit'])" \
  "$WT/benchmark/stepmap/population_archives.json") || exit 1
export JULIA_DEPOT_PATH=$R7/depot:/tmp/w0708/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
mkdir -p "$R7/src" "$R7/depot"
echo "=== rebuild_env_r7 start $(date -u +%FT%TZ) pin $PIN"
step() {  # step NAME CMD...
  local n=$1; shift
  if [ -e "$R7/done.$n" ]; then echo "skip $n"; return 0; fi
  echo "== $n start $(date -u +%FT%TZ)"
  local t0; t0=$(date +%s)
  if "$@"; then
    echo "== $n OK $(( $(date +%s) - t0 ))s"; touch "$R7/done.$n"
  else
    echo "== $n FAILED $(( $(date +%s) - t0 ))s"; echo "=== STOP"; exit 1
  fi
}
src() {
  git -C "$CLONE" cat-file -e "$PIN^{commit}" || { echo "record commit not in $CLONE"; return 1; }
  rm -rf "$R7/src"; mkdir -p "$R7/src"
  git -C "$CLONE" archive "$PIN" | tar -x -C "$R7/src" || return 1
  echo "$PIN" > "$R7/src/.h3_commit"
  grep -n '^version' "$R7/src/Project.toml"
}
merge() { "$WT/.venv/bin/python" -I "$WT/benchmark/claims_r7/env_rebuild_r7.py" merge "$R7/jl" "$R7/src"; }
jl() { "$JL" --startup-file=no "$WT/benchmark/claims_r7/install_r7.jl" "$1" "$R7/jl"; }
step src src
step merge merge
step hash jl hash
step instantiate jl instantiate
step precompile jl precompile
step using jl using
if [ ! -e "$LOCK7" ]; then cp "$R7/jl/Manifest.toml" "$LOCK7" && echo "lockfile written: $LOCK7"; fi
cmp "$R7/jl/Manifest.toml" "$LOCK7" && echo "rebuilt Manifest.toml equals the committed round 7 lockfile"
echo "=== rebuild_env_r7 done $(date -u +%FT%TZ)"
