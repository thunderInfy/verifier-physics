#!/bin/bash
set -u
S=/tmp/w0933_g1
export JULIA_DEPOT_PATH=$S/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
cd "$S" || exit 1
for run in 1 2; do
  echo "=== run $run start $(date -u +%T)"
  /usr/bin/time -f "wall %e s, maxrss %M KB" "$S/julia/bin/julia" --startup-file=no --project="$S/proj" "$S/construct.jl" "$S/out$run"
  echo "=== run $run exit $?"
done
sha256sum $S/out1/* $S/out2/*
for f in coefficients.txt order_conditions.txt number_types.txt; do cmp "$S/out1/$f" "$S/out2/$f" && echo "IDENTICAL $f"; done
