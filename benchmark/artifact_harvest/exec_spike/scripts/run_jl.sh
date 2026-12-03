# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# run one Julia adapter inside the sandbox (no network, depot read-only); usage: run_jl.sh <env name> <repo dir name>
ENV=$1; R=$2
WT=/home/quetictech/dev/office/worktrees/w0644
SP=$WT/benchmark/artifact_harvest/exec_spike
OUT=/tmp/w0644-out/$R
mkdir -p $OUT
CMD="/tmp/w0644/sb.sh $OUT env JULIA_DEPOT_PATH=/tmp/w0644/depot: /usr/bin/time -v -o $OUT/time.txt /tmp/w0644/julia/bin/julia --startup-file=no --project=/tmp/w0644/env-$ENV $SP/run_adapter.jl $SP/adapters/$R.jl /tmp/w0644/src/$R $OUT/$R.json"
echo "+ $CMD"
$CMD
echo "exit $?"
grep -E "Elapsed|Maximum resident" $OUT/time.txt
