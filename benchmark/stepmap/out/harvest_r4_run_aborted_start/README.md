# Aborted start of the round-4 scored rerun (invocation error; no map code ran)

On 2026-12-06 at 00:27:13Z we launched `harvest_r4.py run benchmark/stepmap/out/harvest_r4_run` with a RELATIVE
run directory, at the run-record commit (harvest_r4.py, harvest.py and manifest sha256 equal to RUN_RECORD.json;
82 pinned files matched, `pins_start0.json`). sb.sh hands the working directory to bwrap, which cannot create a
relative bind target, so every one of the 52 adapter configurations (9 maps) stopped at sandbox set-up before the
probe started:

    bwrap: Can't mkdir parents for benchmark/stepmap/out/harvest_r4_run/w/<id>/<k>: Read-only file system

(52 of 52 stderr.txt files, one line each; `stderr_example.txt` is one of them). No repository code and no adapter
was executed; the driver recorded each as UNKNOWN 'crash'. The other 50 maps are decided without a call ('no
adapter' or 'environment'). `run.log` and `detach.log` are that attempt's logs.

The code was not changed. We moved that attempt's state out of `out/harvest_r4_run/` and started the scored run
once more with the absolute run directory, as the first round-4 run (since voided) was launched. That run, in
`out/harvest_r4_run/`, is the scored run; this directory is kept only as a disclosure of the aborted start.
