#!/bin/bash
# G1 spike part 2 (b): spectrum.jl in fresh processes under thread variations, then a bytewise comparison.
# After setup.sh and install_pinned.sh. Scratch dir $G1_SCRATCH (default /tmp/w0933_g1).
set -u
S=${G1_SCRATCH:-/tmp/w0933_g1}
D=$(dirname "$(readlink -f "$0")")
export JULIA_DEPOT_PATH=$S/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
unset JULIA_NUM_THREADS OPENBLAS_NUM_THREADS OMP_NUM_THREADS
J="$S/julia/bin/julia --startup-file=no --project=$S/proj"
cd "$S" || exit 1
run() {  # name, env assignments..., then -- extra args
  local name=$1; shift
  echo "=== $name start $(date -u +%T)"
  /usr/bin/time -f "wall %e s, maxrss %M KB" env "$@" $J "$D/spectrum.jl" "$S/sp_$name" ${EXTRA:-}
  echo "=== $name exit $?"
}
EXTRA= run default1
EXTRA= run default2
EXTRA= run jthreads1 JULIA_NUM_THREADS=1
EXTRA= run jthreads4 JULIA_NUM_THREADS=4
EXTRA=blas1 run blas1
EXTRA=blas1 run jthreads4_blas1 JULIA_NUM_THREADS=4
EXTRA=blas4 run blas4
EXTRA=blas1 run blas1_again
echo "=== construct.jl (part 1's script) start $(date -u +%T)"
/usr/bin/time -f "wall %e s" $J "$D/construct.jl" "$S/construct_out"
sha256sum "$S"/construct_out/*.txt
$J "$D/compare.jl" "$S" default1 default2 jthreads1 jthreads4 blas1 jthreads4_blas1 blas4 blas1_again
$J "$D/compare.jl" "$S" blas1 jthreads4_blas1 blas1_again blas4
echo "all done $(date -u +%T)"
