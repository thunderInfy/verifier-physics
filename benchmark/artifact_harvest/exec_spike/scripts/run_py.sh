# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# run one Python adapter inside the sandbox; usage: run_py.sh <repo dir name>
R=$1
WT=/home/quetictech/dev/office/worktrees/w0644
SP=$WT/benchmark/artifact_harvest/exec_spike
OUT=/tmp/w0644-out/$R
mkdir -p $OUT
echo "+ /tmp/w0644/sb.sh $OUT /usr/bin/time -v -o $OUT/time.txt /tmp/w0644/venv-py/bin/python -I $SP/run_adapter.py $SP/adapters/$R.py /tmp/w0644/src/$R $OUT/$R.json"
/tmp/w0644/sb.sh $OUT /usr/bin/time -v -o $OUT/time.txt /tmp/w0644/venv-py/bin/python -I $SP/run_adapter.py $SP/adapters/$R.py /tmp/w0644/src/$R $OUT/$R.json
echo "exit $?"
