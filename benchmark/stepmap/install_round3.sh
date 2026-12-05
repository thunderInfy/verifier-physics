# Copy the outputs of a run_round3.sh run into the worktree (run 2; run 1's files are not touched).
# Usage: bash install_round3.sh RUN_DIR
set -eu
RUN=$1
SM=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$SM/out/run2"
for f in pygimli.json moose.json layer2_pygimli.json layer2_moose.json jl_fixtures.jsonl run.log; do
  cp "$RUN/$f" "$SM/out/run2/$f"
done
cp "$RUN/results_run2.json" "$SM/mutants/results_run2.json"
cp "$RUN/results_jl.json" "$SM/mutants/results_jl.json"
cp "$RUN/soundness_report.json" "$SM/soundness_report.json"
