# Round 6: rebuild the probe environment /tmp/w0708 after the 2026-12-08 /tmp sweep deleted it, from the COMMITTED
# lockfiles only (no fresh resolve). Resumable: every step writes a done marker and is skipped when it exists.
# Usage: bash benchmark/claims_r6/rebuild_env_r6.sh [REPO__DIR ...]   (default: the three below)
#
# Location: the environment lives at $W0708_REAL (outside /tmp, so the sweep cannot reach it); /tmp/w0708 is a symlink to it,
# so every committed path that names /tmp/w0708 (harvest.py, sb.sh, exec_r2/scripts/env.sh, the lockfiles' develop
# paths) works unchanged.
#
# What comes from where:
#   julia, src/   exec_r2/scripts/install.sh steps `src` and `julia`, run unchanged (git archive at pinned commits; the
#                 Julia tarball sha256-checked). Neither step resolves anything.
#   venv-py/      install.sh step `venv` would resolve the transitive dependencies fresh (`uv pip install $PY_PACKAGES`)
#                 and no freeze of venv-py was committed. We install env.sh's PY_PACKAGES pins plus, for every
#                 transitive dependency, the version of the committed round 3 pyGIMLi freeze (the same top-level pins,
#                 resolved the same week), --no-deps, then `uv pip check`. This venv is compared with that union.
#   h3/           install_harvest_envs.sh's jlenv/pipi would resolve fresh (Pkg.add / unpinned pip installs). We reuse
#                 its checkout (same commands), then: Julia: a Project.toml with the two direct deps of the round 3
#                 project (the repository, developed, and SHA) and the [sources] path Pkg.develop writes (so the
#                 project hash equals the lockfile's project_hash, checked after instantiate), the committed <repo>.Manifest.toml copied in as
#                 Manifest.toml, Pkg.instantiate (no resolve, update or add), Pkg.precompile, the same `using` check;
#                 Python: uv venv as the script does, `uv pip install --no-deps -r <repo>.freeze.txt`, `uv pip check`,
#                 the same import check. A freeze with a local (`@ file://`) line is refused (needs a build step).
# Any failure stops that repository (failed marker removed by hand to retry); nothing is substituted.
set -u
WT=$(cd "$(dirname "$0")/../.." && pwd)
# the real directory comes from the environment (its path is outside the repository and not written here)
REAL=${W0708_REAL:?set W0708_REAL to the real directory behind /tmp/w0708 (outside /tmp)}
case $REAL in /tmp/*) echo "STOP: W0708_REAL must be outside /tmp"; exit 1 ;; esac
ROOT=/tmp/w0708
LOCK="$WT/benchmark/stepmap/out/harvest_env/logs"
R2S="$WT/benchmark/artifact_harvest/exec_r2/scripts"
H3=$ROOT/h3
CLONES=/tmp/harvest/clones
JL=$ROOT/julia/bin/julia
export JULIA_DEPOT_PATH=$ROOT/depot
export JULIA_PKG_PRECOMPILE_AUTO=0

echo "=== rebuild start $(date -u +%FT%TZ) args: $*"
mkdir -p "$REAL"
if [ -L "$ROOT" ]; then
  [ "$(readlink "$ROOT")" = "$REAL" ] || { echo "STOP: $ROOT links to $(readlink "$ROOT"), not $REAL"; exit 1; }
elif [ -e "$ROOT" ]; then
  echo "STOP: $ROOT exists and is not our symlink"; exit 1
else
  ln -s "$REAL" "$ROOT"
fi
echo "location: $ROOT -> $(readlink -f "$ROOT")"

# ---- julia and the round 2 sources: the committed install.sh, unchanged
bash "$R2S/install.sh" src julia || { echo "STOP: install.sh src/julia failed"; exit 1; }

# ---- venv-py (REDO containing "venv-py" rebuilds it; logged)
case " ${REDO:-} " in *" venv-py "*) echo "== venv-py marker removed by REDO $(date -u +%FT%TZ)"; rm -f "$ROOT/done.venv" ;; esac
if [ ! -e "$ROOT/done.venv" ]; then
  . "$R2S/env.sh"
  req=$ROOT/venv-py.requirements.txt
  "$WT/.venv/bin/python" -I - "$LOCK/gimli-org__pyGIMLi.freeze.txt" "$PY_PACKAGES" > "$req" <<'EOF' || exit 1
import sys
pins = dict(l.strip().split("==") for l in open(sys.argv[1]) if l.strip())
top = dict(p.split("==") for p in sys.argv[2].split())
for k, v in top.items():
    if k in pins and pins[k] != v:
        sys.exit(f"STOP: env.sh pins {k}=={v} but the pyGIMLi freeze has {pins[k]}")
pins.update(top)
print("\n".join(f"{k}=={v}" for k, v in sorted(pins.items())))
EOF
  echo "venv-py requirements:"; cat "$req"
  # interpreter: install.sh asks `--python 3.12`, which on 2026-12-04 gave the system CPython 3.12.3 (the committed
  # exec_r2/out/*.json record "python": "3.12.3"); today the same request picks uv's managed 3.12.15, so we name it
  uv venv --clear --python-preference only-system --python 3.12.3 "$ROOT/venv-py" \
    && [ "$("$ROOT/venv-py/bin/python" -c 'import platform; print(platform.python_version())')" = 3.12.3 ] \
    && VIRTUAL_ENV=$ROOT/venv-py uv pip install --no-deps -r "$req" \
    && VIRTUAL_ENV=$ROOT/venv-py uv pip check \
    && PYTHONPATH="$ROOT/src/gimli-org__pyGIMLi" "$ROOT/venv-py/bin/python" -c "import pygimli, scooby, matplotlib, scipy; print('venv-py import ok', pygimli.__file__)" \
    && VIRTUAL_ENV=$ROOT/venv-py uv pip freeze > "$ROOT/venv-py.freeze.txt" \
    && touch "$ROOT/done.venv" || { echo "STOP: venv-py failed"; exit 1; }
fi

# ---- h3 repositories
mkdir -p "$H3/src" "$H3/py" "$H3/jl" "$H3/logs"
SUM="$H3/install.log"
commit_of() {
  "$WT/.venv/bin/python" -I -c "import json,sys; print(json.load(open(sys.argv[1]))['archives'][sys.argv[2]]['commit'])" \
    "$WT/benchmark/stepmap/population_archives.json" "$1"
}
checkout() {  # the committed install_harvest_envs.sh checkout, verbatim
  local repo=$1 d=$2 c
  c=$(commit_of "$repo")
  if [ -e "$H3/src/$d/.h3_commit" ]; then return 0; fi
  rm -rf "$H3/src/$d"; mkdir -p "$H3/src/$d"
  GIT_INDEX_FILE="$H3/src/.$d.index" git --git-dir="$CLONES/$d/.git" read-tree "$c" || return 1
  GIT_INDEX_FILE="$H3/src/.$d.index" git --git-dir="$CLONES/$d/.git" --work-tree="$H3/src/$d" checkout-index -a -f || return 1
  rm -f "$H3/src/.$d.index"
  echo "$c" > "$H3/src/$d/.h3_commit"
}
jl_locked() {  # jl_locked DIR MODULE
  local d=$1 m=$2 p=$H3/jl/$1
  mkdir -p "$p"
  "$WT/.venv/bin/python" -I - "$LOCK/$d.Manifest.toml" "$m" > "$p/Project.toml" <<'EOF' || return 1
import sys, tomllib
deps = tomllib.load(open(sys.argv[1], "rb"))["deps"]
out = {}
for name in (sys.argv[2], "SHA"):
    (e,) = deps[name]
    out[name] = e["uuid"]
print("[deps]")
for k in sorted(out):
    print(f'{k} = "{out[k]}"')
# Pkg.develop(path=...) on Julia 1.13 records the path under [sources]; the lockfile's project_hash includes it
print("\n[sources]")
print(f'{sys.argv[2]} = {{path = "{deps[sys.argv[2]][0]["path"]}"}}')
EOF
  cat "$p/Project.toml"
  cp "$LOCK/$d.Manifest.toml" "$p/Manifest.toml" || return 1
  "$JL" --startup-file=no --project="$p" -e 'using Pkg; Pkg.instantiate(); Pkg.precompile(); Pkg.status()
    env = Pkg.Types.EnvCache(); h = Pkg.Types.project_resolve_hash(env, VERSION)
    println("project hash ", h, " manifest project_hash ", env.manifest.project_hash)
    string(env.manifest.project_hash) == h || error("project hash differs from the lockfile")' || return 1
  "$JL" --startup-file=no --project="$p" -e "using $m; println(\"using $m ok \", pathof($m))" || return 1
  cp "$p/Manifest.toml" "$H3/jl/$d.Manifest.toml"
}
py_locked() {  # py_locked DIR PYTHONPATH_EXTRA MODULE...
  local d=$1 extra=$2 f=$LOCK/$1.freeze.txt mod; shift 2
  if grep -q '@ file://' "$f"; then echo "REFUSED: $f has a local package line (needs a build step)"; return 1; fi
  # interpreter pinned to round 3's recorded 3.12.15 (harvest_env/logs/<repo>.log; tests/test_env_rebuild_r6.py)
  uv venv -q --clear --managed-python --python 3.12.15 "$H3/py/$d" \
    && uv pip install --python "$H3/py/$d/bin/python" --no-deps -r "$f" \
    && uv pip check --python "$H3/py/$d/bin/python" || return 1
  for mod in "$@"; do
    PYTHONPATH="$extra" "$H3/py/$d/bin/python" -c "import $mod; print('import $mod ok', getattr($mod, '__file__', ''))" || return 1
  done
  uv pip freeze --python "$H3/py/$d/bin/python" > "$H3/py/$d.freeze.txt"
}
install_one() {
  local d=$1
  case $d in
    CliMA__ClimaTimeSteppers.jl) jl_locked $d ClimaTimeSteppers ;;
    FiniteVolumeTransportPhenomena__JFVTool.jl) jl_locked $d JFVTool ;;
    SciML__FiniteVolumeMethod.jl) jl_locked $d FiniteVolumeMethod ;;
    SciML__RootedTrees.jl) jl_locked $d RootedTrees ;;
    WIAS-PDELib__VoronoiFVM.jl) jl_locked $d VoronoiFVM ;;
    mberto79__XCALibre.jl) jl_locked $d XCALibre ;;
    sintefmath__Jutul.jl) jl_locked $d Jutul ;;
    trixi-framework__Trixi.jl) jl_locked $d Trixi ;;
    gimli-org__pyGIMLi) py_locked $d "$H3/src/$d" pygimli pygimli.solver.solver ;;
    idaholab__moose) py_locked $d "$H3/src/$d/python" numpy mooseutils ;;
    code-saturne__code_saturne) py_locked $d "$H3/src/$d/python" PyQt5 code_saturne code_saturne.model.XMLengine ;;
    *) echo "no locked recipe for $d"; return 1 ;;
  esac
}
ALL="CliMA__ClimaTimeSteppers.jl gimli-org__pyGIMLi idaholab__moose"
[ $# -gt 0 ] && ALL="$*"
# REDO="DIR ..." removes those repositories' done/failed markers first (logged), so they are installed again
for d in ${REDO:-}; do
  [ "$d" = venv-py ] && continue
  echo "== $d markers removed by REDO $(date -u +%FT%TZ)" | tee -a "$SUM"; rm -f "$H3/done.$d" "$H3/failed.$d"
done
for d in $ALL; do
  if [ -e "$H3/done.$d" ] || [ -e "$H3/failed.$d" ]; then echo "skip $d" | tee -a "$SUM"; continue; fi
  repo=$(echo "$d" | sed 's/__/\//')
  log="$H3/logs/$d.log"
  echo "== $d start $(date -u +%FT%TZ) (rebuild_env_r6.sh, locked)" | tee -a "$SUM"
  t0=$(date +%s)
  if { checkout "$repo" "$d" && install_one "$d"; } >> "$log" 2>&1; then
    echo "== $d OK $(( $(date +%s) - t0 ))s commit $(cat "$H3/src/$d/.h3_commit")" | tee -a "$SUM"; touch "$H3/done.$d"
  else
    echo "== $d FAILED $(( $(date +%s) - t0 ))s (see logs/$d.log: $(tail -1 "$log" | cut -c1-200))" | tee -a "$SUM"
    touch "$H3/failed.$d"
  fi
done
echo "=== rebuild done $(date -u +%FT%TZ)"
