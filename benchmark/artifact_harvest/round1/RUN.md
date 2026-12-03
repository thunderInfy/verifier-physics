# Round 1 run on the landed T records: what was run

All times UTC, 2026-12-03. Every command ran with cwd = the repository root (a worktree of this repository).

## Code

- main at the start: `99fc1cc23a44dcc12b76f9b84f1bad435dcec6e2`. The PIN line (ARTIFACT_PREREG.md section 12, "PIN
  round-1 loader and runner") is commit `ad29721d7b9eb2a9a246d3c79a2e1c4ed6a08b44`, made on top of it before any of
  the commands below ran.
- sha256 of the scripts as run (equal to the PIN lines):
  - benchmark/artifact_harvest/loader.py `46367d2fd98144a0d14613d019958ae3e6256c3240dfdb9c977d0288b60b6fce`
  - benchmark/artifact_harvest/run_round1.py `14af52d1ea8b8d0aec1bb8f8537f1befc68677e94bc931d40fe97af72739df06`
  - benchmark/artifact_harvest/agreement_exploratory.py `5b85f5f57eda9a70a2a4ae37754372ab169aedddde3876845cc26d13901033f5`
  - benchmark/artifact_harvest/extraction_agreement.py `db416946a3e08d3215368aa5f95188eb6f5fbe688fb42ed328fae58e86d50e90`

## Inputs (built in /tmp, not in the repository)

```
python3 -I /tmp/w0643-stage.py /home/quetictech/dev/office/worktrees/w0643 /tmp/w0643/agree /tmp/w0643/records
```

exit 0. The script is kept here byte-identical as stage_inputs.py. For each of the 31 chunks under benchmark/artifact_harvest/extracted/: e1.json is copied as
`record_<X>.json` with X = `random.Random(f"20261203:pq:{chunk}").choice(["P","Q"])`, e2.json as the other label,
adjudicated.json as is, the landed collected record benchmark/artifact_harvest/collected/<chunk>.json as
record_L.json, readj.json for the 4 chunks of readj_chunks.json. /tmp/w0643/records/<chunk>/adjudicated.json holds
only the adjudicated records (the runner reads every `*.json` under its --records dir, so the extracted/ directory
itself, with e1/e2/readj and the escapes maps, could not be passed). Check against the staged adjudicator inputs
(/tmp/harvest/adj/<chunk>/record_P/Q/L.json): 30 chunks byte-identical for P, Q and L; mdolab__adflow__c1of1 equal as
parsed JSON for P, Q and L (the staged copies there are the unescaped originals). Mismatches: none. e1 got P in 15
chunks and Q in 16.

## Step 2: extraction agreement

```
uv run python benchmark/artifact_harvest/extraction_agreement.py /tmp/w0643/agree --json benchmark/artifact_harvest/round1/agreement.json --md benchmark/artifact_harvest/round1/agreement.md
```

23:19:44 to 23:19:45, exit 0, nothing on stderr; stdout is byte-identical to agreement.md.

```
uv run python benchmark/artifact_harvest/agreement_exploratory.py /tmp/w0643/agree --json benchmark/artifact_harvest/round1/agreement_exploratory.json --md benchmark/artifact_harvest/round1/agreement_exploratory.md
```

exit 0 at 23:19:49, nothing on stderr. Its rows are EXPLORATORY; the headline is agreement.md.

## Step 3: loader and both checkers

One detached shell script (`office detach --log /tmp/w0643/run_all.log -- 'sh /tmp/w0643/run_all.sh'`) ran, each
step only if the previous one exited 0:

| start | end | command | exit |
|---|---|---|---|
| 23:19:58 | 23:20:16 | `uv run python benchmark/artifact_harvest/run_round1.py run --records /tmp/w0643/records --clones /tmp/harvest/clones --out /tmp/w0643/out_S6 --S 6 --jobs 2 --zero-boxes` | 0 |
| 23:20:16 | 23:20:16 | `uv run python benchmark/artifact_harvest/run_round1.py report --out /tmp/w0643/out_S6 --S 6` | 0 |
| 23:20:16 | 23:20:24 | `uv run python benchmark/artifact_harvest/run_round1.py run --records /tmp/w0643/records --clones /tmp/harvest/clones --out /tmp/w0643/out_S4 --S 4 --jobs 2` | 0 |
| 23:20:24 | 23:20:25 | `uv run python benchmark/artifact_harvest/run_round1.py report --out /tmp/w0643/out_S4 --S 4` | 0 |
| 23:20:25 | 23:20:33 | `uv run python benchmark/artifact_harvest/run_round1.py run --records /tmp/w0643/records --clones /tmp/harvest/clones --out /tmp/w0643/out_S10 --S 10 --jobs 2` | 0 |
| 23:20:33 | 23:20:33 | `uv run python benchmark/artifact_harvest/run_round1.py report --out /tmp/w0643/out_S10 --S 10` | 0 |

The report steps' own start/end lines went to /dev/null with their stdout (a mistake in the wrapper script); their
exit 0 follows from the script continuing to the next step, and the times above are those of the neighbouring lines.

Runner output as printed: `S=6: 123 artifacts loaded, 3 typed items, 3 to run (0 done)`, `zero boxes: 0 items, 0
verdicts moved`, `done`; S=4 and S=10: `123 artifacts loaded, 3 typed items, 3 to run (0 done)`, `done`. No commit
was missing from a clone (no refusal), no STOP file was written at any S, nothing crashed.

The zero-box sensitivity run (prereg s3.1) is the `--zero-boxes` flag of the S = 6 run: zero_boxes_S6.json.

Copied from /tmp/w0643/out_S*/ into this directory unchanged: results_S6.jsonl, report_S6.md, loader_S6.jsonl,
id_map.json (identical bytes at S = 4, 6, 10), zero_boxes_S6.json, results_S4.jsonl, report_S4.md, results_S10.jsonl,
report_S10.md.

## EXPLORATORY: default-kind Fortran literals (not pinned, outside the runner)

```
uv run python benchmark/artifact_harvest/round1/default_kind_fortran.py --loader /tmp/w0643/out_S6/loader_S6.jsonl --json benchmark/artifact_harvest/round1/default_kind_fortran.json > benchmark/artifact_harvest/round1/default_kind_fortran.md
```

exit 0. It printed 0 entries. The only type-T entries in Fortran files are the 1468 of
jacobwilliams/Fortran-Astrodynamics-Toolkit (counted with a scratch script, /tmp/w0643/fortran_peek.py, not kept),
and the rule found none of them without a kind suffix.
