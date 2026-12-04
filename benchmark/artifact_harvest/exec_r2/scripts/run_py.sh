# Run one Python adapter inside the sandbox (no network); usage: bash run_py.sh <repo dir name>
# Writes out/<repo>.json under exec_r2 (copied out of the sandbox's writable dir).
source "$(dirname "$0")/env.sh"
R=$1
OUT=$ROOT/out/$R
mkdir -p $OUT
bash $R2/scripts/sb.sh $OUT /usr/bin/time -v -o $OUT/time.txt $ROOT/venv-py/bin/python -I $R2/run_adapter.py \
  $R2/adapters/$R.py $ROOT/src/$R $OUT/$R.json
RC=$?
echo "exit $RC"
grep -E "Elapsed|Maximum resident" $OUT/time.txt
[ $RC -eq 0 ] && cp $OUT/$R.json $R2/out/$R.json
exit $RC
