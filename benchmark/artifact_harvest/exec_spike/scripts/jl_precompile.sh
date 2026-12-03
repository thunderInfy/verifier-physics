# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# Precompile /tmp/w0644/env-<name> inside bubblewrap (no network), depot writable; 60 min timeout, 5 GB RSS cap.
# usage: jl_precompile.sh <name>
NAME=$1
OUT=/tmp/w0644-out/jl-$NAME
mkdir -p $OUT
LOG=$OUT/precompile.log
echo "precompile $NAME start $(date -u +%FT%TZ)" > $LOG
timeout 3600 bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0644 /tmp/w0644 --bind /tmp/w0644/depot /tmp/w0644/depot --bind $OUT $OUT --chdir $OUT \
  --setenv HOME $OUT --setenv JULIA_DEPOT_PATH /tmp/w0644/depot --setenv JULIA_NUM_PRECOMPILE_TASKS 2 \
  /usr/bin/time -v -o $OUT/time_precompile.txt \
  /tmp/w0644/julia/bin/julia --startup-file=no --project=/tmp/w0644/env-$NAME -e 'using Pkg; Pkg.precompile(); println("PRECOMPILE OK")' >> $LOG 2>&1 &
PID=$!
PEAK=0
while kill -0 $PID 2>/dev/null; do
  # total RSS (kB) of all julia processes under this user started for this env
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
du -sb /tmp/w0644/depot >> $LOG
