# Run one Julia adapter inside the sandbox (no network, depot read-only); usage: bash run_jl.sh <env name> <repo dir>
# Writes out/<repo>.json under exec_r2 (copied out of the sandbox's writable dir).
source "$(dirname "$0")/env.sh"
ENV=$1; R=$2
OUT=$ROOT/out/$R
mkdir -p $OUT
bash $R2/scripts/sb.sh $OUT env JULIA_DEPOT_PATH=$ROOT/depot: /usr/bin/time -v -o $OUT/time.txt \
  $ROOT/julia/bin/julia --startup-file=no --project=$ROOT/env-$ENV $R2/run_adapter.jl $R2/adapters/$R.jl \
  $ROOT/src/$R $OUT/$R.json
RC=$?
echo "exit $RC"
grep -E "Elapsed|Maximum resident" $OUT/time.txt
[ $RC -eq 0 ] && cp $OUT/$R.json $R2/out/$R.json
exit $RC
