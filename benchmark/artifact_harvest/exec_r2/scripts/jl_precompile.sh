# Precompile $ROOT/env-<name> inside bubblewrap (no network), depot writable; stop rule (spike): 60 min timeout,
# 5 GB RSS cap. usage: bash jl_precompile.sh <name>. Copied from exec_spike/scripts/jl_precompile.sh, rooted at $ROOT.
source "$(dirname "$0")/env.sh"
NAME=$1
OUT=$ROOT/out/jl-$NAME
mkdir -p $OUT
LOG=$OUT/precompile.log
echo "precompile $NAME start $(date -u +%FT%TZ)" > $LOG
timeout 3600 bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind $ROOT $ROOT --bind $ROOT/depot $ROOT/depot --bind $OUT $OUT --chdir $OUT \
  --setenv HOME $OUT --setenv JULIA_DEPOT_PATH $ROOT/depot --setenv JULIA_NUM_PRECOMPILE_TASKS 2 \
  /usr/bin/time -v -o $OUT/time_precompile.txt \
  $ROOT/julia/bin/julia --startup-file=no --project=$ROOT/env-$NAME -e 'using Pkg; Pkg.precompile(); println("PRECOMPILE OK")' >> $LOG 2>&1 &
PID=$!
PEAK=0
while kill -0 $PID 2>/dev/null; do
  RSS=$(ps -u $(id -u) -o rss=,args= | grep "env-$NAME" | grep -v grep | awk '{s+=$1} END {print s+0}')
  [ "$RSS" -gt "$PEAK" ] && PEAK=$RSS
  if [ "$RSS" -gt 5242880 ]; then
    echo "RSS CAP HIT: ${RSS} kB > 5 GB, stopping" >> $LOG
    pkill -u $(id -u) -f "env-$NAME"
  fi
  sleep 3
done
wait $PID
RC=$?
echo "precompile exit $RC peak_sampled_rss_kB $PEAK end $(date -u +%FT%TZ)" >> $LOG
grep -E "Elapsed|Maximum resident" $OUT/time_precompile.txt >> $LOG
cat $LOG
