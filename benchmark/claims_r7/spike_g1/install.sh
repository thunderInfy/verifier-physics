#!/bin/bash
set -u
S=/tmp/w0933_g1
export JULIA_DEPOT_PATH=$S/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
cd "$S" || exit 1
/usr/bin/time -v -o "$S/time_install.txt" "$S/julia/bin/julia" --startup-file=no "$S/install.jl" "$1"
