# Install step (network on), resumable: sources at the pinned commits, Julia (sha256-checked), the Python venv and
# the three Julia environments. Usage: bash install.sh [step...]   (steps: src julia venv env-rt env-cts env-xcal;
# default all). Each step writes $ROOT/done.<step> when it succeeds and is skipped if that file exists.
set -u
source "$(dirname "$0")/env.sh"
mkdir -p $ROOT
STEPS="${*:-src julia venv env-rt env-cts env-xcal}"

step_src() {
  mkdir -p $ROOT/src
  for spec in $SOURCES; do
    name=$(echo "$spec" | cut -d: -f1); commit=$(echo "$spec" | cut -d: -f2); sub=$(echo "$spec" | cut -s -d: -f3)
    rm -rf $ROOT/src/$name && mkdir -p $ROOT/src/$name
    git -C $CLONES/$name archive --format=tar $commit $sub | tar -x -C $ROOT/src/$name || return 1
    echo "src $name $(git -C $CLONES/$name rev-parse $commit) ${sub:-(whole tree)}"
  done
}

step_julia() {
  mkdir -p $ROOT/dl
  curl -sSL -o $ROOT/dl/julia.tar.gz "$JULIA_URL" || return 1
  echo "$JULIA_SHA256  $ROOT/dl/julia.tar.gz" | sha256sum -c || return 1
  rm -rf $ROOT/julia && mkdir -p $ROOT/julia
  tar -xzf $ROOT/dl/julia.tar.gz -C $ROOT/julia --strip-components=1 || return 1
  $ROOT/julia/bin/julia --version
}

step_venv() {
  # interpreter pinned to round 2's recorded one (exec_r2/out/*.json "python": "3.12.3"; tests/test_env_rebuild_r6.py
  # checks the pin against that record). `--python 3.12` drifted: on 2026-12-08 it picked uv's managed 3.12.15.
  uv venv --python 3.12.3 $ROOT/venv-py || return 1
  [ "$($ROOT/venv-py/bin/python -c 'import platform; print(platform.python_version())')" = 3.12.3 ] || return 1
  VIRTUAL_ENV=$ROOT/venv-py uv pip install $PY_PACKAGES || return 1
  VIRTUAL_ENV=$ROOT/venv-py uv pip freeze
}

jl_env() {  # name, source dir name, extra packages
  local name=$1 src=$2; shift 2
  mkdir -p $ROOT/env-$name
  cat > $ROOT/env-$name.jl <<EOF
using Pkg
Pkg.develop(path="$ROOT/src/$src")
for p in split("$*")
    Pkg.add(String(p))
end
Pkg.instantiate()
Pkg.status()
EOF
  JULIA_DEPOT_PATH=$ROOT/depot JULIA_PKG_PRECOMPILE_AUTO=0 /usr/bin/time -v -o $ROOT/time_env_$name.txt \
    $ROOT/julia/bin/julia --startup-file=no --project=$ROOT/env-$name $ROOT/env-$name.jl || return 1
  grep -E "Elapsed|Maximum resident" $ROOT/time_env_$name.txt
}
step_env-rt() { jl_env rt SciML__RootedTrees.jl StaticArrays SHA; }
step_env-cts() { jl_env cts CliMA__ClimaTimeSteppers.jl SHA; }
step_env-xcal() { jl_env xcal mberto79__XCALibre.jl SHA; }

for s in $STEPS; do
  if [ -e $ROOT/done.$s ]; then echo "skip $s (done)"; continue; fi
  echo "=== $s start $(date -u +%FT%TZ)"
  if step_$s; then touch $ROOT/done.$s; echo "=== $s ok $(date -u +%FT%TZ)"; else echo "=== $s FAILED"; exit 1; fi
done
echo "install done"
