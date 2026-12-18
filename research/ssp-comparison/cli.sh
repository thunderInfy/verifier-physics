#!/usr/bin/env bash
# From the repository root. Keep all generated files in the pilot sandbox.
set -eu -o pipefail
umask 077
p=research/ssp-comparison
s=$PWD/$p/.scratch
if [[ ${1:-} == setup ]]; then
    printf '%s  %s\n' \
        bc0ca2768c8083f0d47d646e287eb428e7ab1d55ba9c4e1e8521d78eee1afd18 "$p/run.sh" \
        f1bd36ba9803cc6e573ff2baf11a2b2ab5d999826287356167908c3975281644 "$p/requirements.txt" | sha256sum --check --status
    exec bash "$p/run.sh" setup
fi
exec env -i PATH=/usr/bin:/bin TMPDIR="$s/tmp" XDG_CACHE_HOME="$s/cache" \
    MPLCONFIGDIR="$s/mpl" MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 "$s/env/bin/python" -I -B "$p/runner.py" "$@"
