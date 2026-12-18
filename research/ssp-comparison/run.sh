#!/usr/bin/env bash
# Run from the repository root. Keep the root project off the import path.
set -eu -o pipefail
pilot=research/ssp-comparison
scratch=$PWD/$pilot/.scratch
export UV_CACHE_DIR=$scratch/uv-cache TMPDIR=$scratch/tmp XDG_CACHE_HOME=$scratch/cache
export MPLCONFIGDIR=$scratch/mpl MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH=$scratch/numspec.zip
py=$scratch/env/bin/python
pin=d95dd93238ca7dce9dbd975f4f0ad31a95df5534

case ${1:-} in
    setup)
        mkdir -p "$TMPDIR"
        git archive --format=zip --output="$PYTHONPATH" "$pin" physverify
        if [[ ! -x $py ]]; then
            uv venv --no-project --no-python-downloads --python 3.12.15 "$scratch/env"
        fi
        uv pip sync --python "$py" --only-binary :all: --require-hashes --strict "$pilot/requirements.txt"
        ;;
    test|smoke)
        "$py" -s "$pilot/$1.py"
        ;;
    *) echo "Usage: bash $pilot/run.sh setup|test|smoke" >&2; exit 2 ;;
esac
