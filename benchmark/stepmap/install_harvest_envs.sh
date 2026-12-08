# Round 3 harvest: install the environments of the harvested repositories, OUTSIDE the sandbox and before the run
# (benchmark/ARTIFACT_PREREG.md s13; the harvest runs under sb.sh with no network). Resumable: a repository whose
# done marker exists is skipped. Usage: bash install_harvest_envs.sh [REPO__DIR ...]   (default: all)
#
# Layout (under /tmp/w0708, the root sb.sh binds read-only inside the sandbox):
#   h3/src/<owner>__<name>   every tracked file at the record commit of population_archives.json (ls-tree +
#                            checkout-index with a private index: export-ignore is not applied)
#   h3/py/<owner>__<name>    one Python 3.12 venv per Python repository
#   h3/jl/<owner>__<name>    one Julia project per Julia repository (Pkg.develop of the source + SHA, which the
#                            probe uses), packages and precompile caches in /tmp/w0708/depot (sb.sh's second depot)
#   h3/logs/<repo>.log       one log per repository; h3/install.log the summary (OK / FAILED and the reason)
# Each repository ends with an import check; a repository whose check fails is FAILED and all its maps are UNKNOWN
# cause 'environment'. Nothing third-party is written into the worktree.
# Python: a uv-managed CPython 3.12 (the system Python has no C headers, which anuga's and discretize's meson builds
# need). A repository is redone only after its done./failed. marker is removed by hand (logged in install.log).
set -u
SM=$(cd "$(dirname "$0")" && pwd)
H3=/tmp/w0708/h3
CLONES=/tmp/harvest/clones
JL=/tmp/w0708/julia/bin/julia
export JULIA_DEPOT_PATH=/tmp/w0708/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
mkdir -p "$H3/src" "$H3/py" "$H3/jl" "$H3/logs"
SUM="$H3/install.log"

commit_of() {
  "$SM/../../.venv/bin/python" -I -c "import json,sys; print(json.load(open(sys.argv[1]))['archives'][sys.argv[2]]['commit'])" \
    "$SM/population_archives.json" "$1"
}

checkout() {  # checkout REPO DIR
  local repo=$1 d=$2 c
  c=$(commit_of "$repo")
  if [ -e "$H3/src/$d/.h3_commit" ]; then return 0; fi
  rm -rf "$H3/src/$d"; mkdir -p "$H3/src/$d"
  GIT_INDEX_FILE="$H3/src/.$d.index" git --git-dir="$CLONES/$d/.git" read-tree "$c" || return 1
  GIT_INDEX_FILE="$H3/src/.$d.index" git --git-dir="$CLONES/$d/.git" --work-tree="$H3/src/$d" checkout-index -a -f || return 1
  rm -f "$H3/src/.$d.index"
  echo "$c" > "$H3/src/$d/.h3_commit"
}

venv() {  # venv DIR -> creates h3/py/DIR
  # interpreter pinned to the one round 3 recorded (logs/*.log "Using Python 3.12.15 environment at"; checked by
  # tests/test_env_rebuild_r6.py); this was `--python 3.12`, which drifts with uv's managed releases
  uv venv -q --clear --managed-python --python 3.12.15 "$H3/py/$1"
}

pipi() {  # pipi DIR args...
  local d=$1; shift
  uv pip install --python "$H3/py/$d/bin/python" "$@"
}

pycheck() {  # pycheck DIR PYTHONPATH_EXTRA MODULE...
  local d=$1 extra=$2 m; shift 2
  for m in "$@"; do
    PYTHONPATH="$extra" "$H3/py/$d/bin/python" -c "import $m; print('import $m ok', getattr($m, '__file__', ''))" || return 1
  done
  uv pip freeze --python "$H3/py/$d/bin/python" > "$H3/py/$d.freeze.txt"
}

jlenv() {  # jlenv DIR [EXTRA PKGS...]
  local d=$1; shift
  mkdir -p "$H3/jl/$d"
  cat > "$H3/jl/$d.setup.jl" <<EOF
using Pkg
Pkg.activate("$H3/jl/$d")
Pkg.develop(path="$H3/src/$d")
Pkg.add("SHA")
for p in split("$*")
    Pkg.add(String(p))
end
Pkg.instantiate()
Pkg.precompile()
Pkg.status()
EOF
  "$JL" --startup-file=no "$H3/jl/$d.setup.jl" || return 1
}

jlcheck() {  # jlcheck DIR MODULE
  "$JL" --startup-file=no --project="$H3/jl/$1" -e "using $2; println(\"using $2 ok \", pathof($2))" || return 1
  cp "$H3/jl/$1/Manifest.toml" "$H3/jl/$1.Manifest.toml"
}

install_one() {
  local d=$1
  case $d in
    GeoscienceAustralia__anuga_core)
      venv $d && pipi $d meson-python meson ninja Cython pybind11 numpy dill matplotlib netCDF4 scipy meshpy pymetis pyproj xarray pytest \
        && pipi $d --no-build-isolation "$H3/src/$d" && pycheck $d "" anuga ;;
    code-saturne__code_saturne)
      venv $d && pipi $d PyQt5 numpy && pycheck $d "$H3/src/$d/python" PyQt5 code_saturne code_saturne.model.XMLengine ;;
    gimli-org__pyGIMLi)
      venv $d && pipi $d pgcore==1.6.0 numpy scipy matplotlib && pycheck $d "$H3/src/$d" pygimli pygimli.solver.solver ;;
    idaholab__moose)
      venv $d && pipi $d numpy scipy matplotlib pytest PyQt5 vtk && pycheck $d "$H3/src/$d/python" numpy mooseutils ;;
    mdolab__adflow)
      venv $d && pipi $d numpy scipy mpi4py && pipi $d "$H3/src/$d" && pycheck $d "" adflow ;;
    simpeg__discretize)
      # the clone has no tags and setuptools_scm needs a version: the release notes in the tree end at 0.13.0
      export SETUPTOOLS_SCM_PRETEND_VERSION=0.13.0+g73504b2
      venv $d && pipi $d meson-python meson ninja Cython setuptools_scm numpy scipy pytest \
        && pipi $d --no-build-isolation "$H3/src/$d" && pycheck $d "" discretize ;;
    simpeg__simpeg)
      # fix (w0734): the global SETUPTOOLS_SCM_PRETEND_VERSION also reached the pymatsolver sdist build (its metadata
      # then disagreed with the requested 0.5.1, install aborted). The global variable is now set only for the
      # discretize build (its meson.build calls get_version() with no distribution name, so the per-distribution
      # variable does not reach it); simpeg gets 0.26.0 by its per-distribution variable (its tree's release notes
      # end at 0.26.0-notes.rst; the clone has no tags).
      checkout simpeg/discretize simpeg__discretize || return 1
      export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_SIMPEG=0.26.0+gfcfe6c4
      venv $d && pipi $d meson-python meson ninja Cython setuptools_scm numpy scipy pytest pymatsolver h5py dask scikit-learn matplotlib \
        && SETUPTOOLS_SCM_PRETEND_VERSION=0.13.0+g73504b2 pipi $d --no-build-isolation "$H3/src/simpeg__discretize" \
        && pipi $d "$H3/src/$d" && pycheck $d "$H3/src/$d" discretize simpeg ;;
    stfc__PSyclone)
      venv $d && pipi $d "$H3/src/$d" pytest && pycheck $d "$H3/src/$d/src" psyclone fparser ;;
    usnistgov__fipy)
      venv $d && pipi $d "$H3/src/$d" scipy && pycheck $d "$H3/src/$d" fipy ;;
    vavrines__Kinetic.jl)
      # pyjulia needs a julia on PATH and PyCall in the Julia depot (julia.install() fetches it)
      export PATH="/tmp/w0708/julia/bin:$PATH"
      # fix (w0734): the uv-managed Python links libpython statically, which pyjulia only supports with
      # compiled_modules=False; the repository's own Python examples call it that way (example/python/advection.py:6).
      # They import KitBase (advection.py:7), which is added to the depot's default Julia environment pyjulia uses.
      venv $d && pipi $d numpy matplotlib julia && "$H3/py/$d/bin/python" -c "import julia; julia.install()" \
        && "$JL" --startup-file=no -e 'using Pkg; Pkg.add("KitBase")' \
        && "$H3/py/$d/bin/python" -c "from julia.api import Julia; Julia(compiled_modules=False); from julia import Main, KitBase; print('julia Main ok', Main.eval('1+1'))" \
        && pycheck $d "" julia ;;
    CliMA__ClimaTimeSteppers.jl) jlenv $d && jlcheck $d ClimaTimeSteppers ;;
    FiniteVolumeTransportPhenomena__JFVTool.jl) jlenv $d && jlcheck $d JFVTool ;;
    SciML__FiniteVolumeMethod.jl) jlenv $d && jlcheck $d FiniteVolumeMethod ;;
    SciML__RootedTrees.jl) jlenv $d && jlcheck $d RootedTrees ;;
    WIAS-PDELib__VoronoiFVM.jl) jlenv $d && jlcheck $d VoronoiFVM ;;
    mberto79__XCALibre.jl) jlenv $d && jlcheck $d XCALibre ;;
    sintefmath__Jutul.jl) jlenv $d && jlcheck $d Jutul ;;
    trixi-framework__Trixi.jl) jlenv $d && jlcheck $d Trixi ;;
    *) echo "no recipe for $d"; return 1 ;;
  esac
}

ALL="GeoscienceAustralia__anuga_core code-saturne__code_saturne gimli-org__pyGIMLi idaholab__moose mdolab__adflow
simpeg__discretize simpeg__simpeg stfc__PSyclone usnistgov__fipy vavrines__Kinetic.jl SciML__RootedTrees.jl
CliMA__ClimaTimeSteppers.jl FiniteVolumeTransportPhenomena__JFVTool.jl SciML__FiniteVolumeMethod.jl
WIAS-PDELib__VoronoiFVM.jl mberto79__XCALibre.jl sintefmath__Jutul.jl trixi-framework__Trixi.jl"
[ $# -gt 0 ] && ALL="$*"
for d in $ALL; do
  if [ -e "$H3/done.$d" ] || [ -e "$H3/failed.$d" ]; then echo "skip $d" >> "$SUM"; continue; fi
  repo=$(echo "$d" | sed 's/__/\//')
  unset SETUPTOOLS_SCM_PRETEND_VERSION SETUPTOOLS_SCM_PRETEND_VERSION_FOR_DISCRETIZE SETUPTOOLS_SCM_PRETEND_VERSION_FOR_SIMPEG
  log="$H3/logs/$d.log"
  echo "== $d start $(date -u +%FT%TZ)" >> "$SUM"
  t0=$(date +%s)
  if { checkout "$repo" "$d" && install_one "$d"; } >> "$log" 2>&1; then
    echo "== $d OK $(( $(date +%s) - t0 ))s commit $(cat "$H3/src/$d/.h3_commit")" >> "$SUM"; touch "$H3/done.$d"
  else
    echo "== $d FAILED $(( $(date +%s) - t0 ))s (see logs/$d.log: $(tail -1 "$log" | cut -c1-200))" >> "$SUM"
    touch "$H3/failed.$d"
  fi
done
echo "install pass done $(date -u +%FT%TZ)" >> "$SUM"
