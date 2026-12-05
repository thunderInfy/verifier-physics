# Round 3, s13.5 soundness run 2: every step, both languages, each under bwrap without network (sb.sh). Resumable:
# a step whose output exists is skipped. Usage: bash run_round3.sh RUN_DIR   (scratch; nothing in the worktree is
# written: install the outputs afterwards with install_round3.sh). Logs to RUN_DIR/run.log.
set -u
RUN=$1
WT=$(cd "$(dirname "$0")/../.." && pwd)
SM=$WT/benchmark/stepmap
PY=$WT/.venv/bin/python          # this worktree's venv (physverify and its dependencies)
VPY=/tmp/w0708/venv-py/bin/python  # the route (b) venv (pyGIMLi's compiled core)
JL=/tmp/w0708/julia/bin/julia
SRC=/tmp/w0708/src
SB="bash $SM/sb.sh $RUN"
mkdir -p "$RUN"
exec >>"$RUN/run.log" 2>&1
step() { name=$1; out=$2; shift 2
  if [ -e "$RUN/$out" ]; then echo "skip $name ($out exists)"; return 0; fi
  echo "=== $name start $(date -u +%FT%TZ)"
  if "$@"; then echo "=== $name ok $(date -u +%FT%TZ)"; else echo "=== $name FAILED"; exit 1; fi
}
echo "run 2 at $(git -C "$WT" rev-parse HEAD) $(date -u +%FT%TZ)"
# layer 1, Python maps (i) and the exploratory moose reads
step pyg-probe pygimli_raw.json $SB $VPY -I $SM/run_maps.py $SM/adapters/pygimli.py $SRC/gimli-org__pyGIMLi $RUN/pygimli_raw.json --no-verdicts
step pyg-judge pygimli.json $SB $PY -I $SM/judge.py $RUN/pygimli_raw.json $RUN/pygimli.json
step moose-probe moose.json $SB $PY -I $SM/run_maps.py $SM/adapters/moose.py $SRC/idaholab__moose $RUN/moose.json
# layer 2 (13.4), same public-API maps, plain doubles
step pyg-layer2 layer2_pygimli.json $SB $VPY -I $SM/run_layer2.py $SM/adapters/pygimli.py $SRC/gimli-org__pyGIMLi $RUN/layer2_pygimli.json
step moose-layer2 layer2_moose.json $SB $PY -I $SM/run_layer2.py $SM/adapters/moose.py $SRC/idaholab__moose $RUN/layer2_moose.json
# (iii) Python mutants, regenerated from the pinned sources (mutants.json must come out identical) and re-scored
step py-mutate mut_py/mutants.json $SB $PY -I $SM/mutants/mutate.py $SRC/gimli-org__pyGIMLi $SRC/idaholab__moose $RUN/mut_py $RUN/mut_py/mutants.json
step py-mutate-same mut_py/SAME cmp $RUN/mut_py/mutants.json $SM/mutants/mutants.json
touch "$RUN/mut_py/SAME"
step py-mutants results_run2.json $SB $PY -I $SM/mutants/run_mutants.py $RUN/mut_py $RUN/results_run2.json $SM/mutants/results.json
# (ii)/(ii') Julia fixtures
step jl-fixtures jl_fixtures.jsonl $SB $JL --startup-file=no $SM/julia/run_probe.jl $RUN/jl_fixtures.jsonl $SM/julia/false_accept/adaptive.jl $SM/julia/false_accept/branch.jl $SM/julia/false_accept/branch_norm.jl $SM/julia/false_accept/h_dependent.jl $SM/julia/false_accept/implicit_midpoint_tol.jl $SM/julia/false_accept/increment_as_state.jl $SM/julia/false_accept/limiter.jl $SM/julia/false_accept/state_leak.jl $SM/julia/equivalent/composition_heun.jl $SM/julia/equivalent/implicit_midpoint_fixed.jl $SM/julia/equivalent/richardson_euler.jl $SM/julia/equivalent/richardson_euler_reuse.jl
# (iii) Julia mutants
step jl-mutate mut_jl/mutants_jl.json $SB $PY -I $SM/mutants/mutate_jl.py $SRC/CliMA__ClimaTimeSteppers.jl $RUN/mut_jl $RUN/mut_jl/mutants_jl.json
step jl-mutate-same mut_jl/SAME cmp $RUN/mut_jl/mutants_jl.json $SM/mutants/mutants_jl.json
touch "$RUN/mut_jl/SAME"
step jl-tasks jl_tasks.txt $SB $PY -I $SM/mutants/run_mutants_jl.py tasks $RUN/mut_jl $RUN/jl_tasks.txt
step jl-mutants jl_mutants.jsonl $SB $JL --startup-file=no $SM/julia/run_mutants.jl $RUN/jl_mutants.jsonl $RUN/mut_jl $(cat $RUN/jl_tasks.txt)
step jl-score results_jl.json $SB $PY -I $SM/mutants/run_mutants_jl.py score $RUN/jl_mutants.jsonl $RUN/results_jl.json
# assemble (Python (ii)/(ii') run here)
step assemble soundness_report.json $SB $PY -I $SM/run_soundness.py $RUN
echo "run 2 done $(date -u +%FT%TZ)"
