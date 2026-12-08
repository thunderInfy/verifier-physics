#!/bin/bash
# Usage: install_pinned.sh PERK_ENV_MANIFEST   (after setup.sh; scratch dir $G1_SCRATCH, default /tmp/w0933_g1)
set -u
S=${G1_SCRATCH:-/tmp/w0933_g1}
export G1_SCRATCH=$S
export JULIA_DEPOT_PATH=$S/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
cd "$S" || exit 1
/usr/bin/time -v -o "$S/time_install.txt" "$S/julia/bin/julia" --startup-file=no "$(dirname "$(readlink -f "$0")")/install_pinned.jl" "$1"
