# Round 5 stage B: adapter-pipeline tooling

Tooling for the adapter sequence of benchmark/ARTIFACT_PREREG.md s15 (15.B3 ADAPTER, and the 2026-12-06 s15
CLARIFICATION, ADAPTER BLINDNESS). Built and tested on synthetic repositories and 13.5 fixtures only: no claim
exists yet, no population repository's code has been called, no probe has run, no adapter is frozen.

## The sequence and the file for each step

1. Inputs. `make_adapter_inputs.py build --repo R --function F --out DIR` cuts the source subtree at the record
   commit (tree sha256 checked against benchmark/stepmap/population_archives.json first), adds the template(s),
   `CONTRACT.md`, `pack_output.py`, `FUNCTION.txt` (the function string only) and `MANIFEST.json` (sha256 of
   every file). Deterministic.
2. Blind writer. `office spawn --clean --task-file ADAPTER_WRITER_BRIEF.md --file <inputs> --output
   adapter_r5.json --save-as ...`. The session reads, writes `adapter.py|jl` + `resolution.json`, and packs them
   with `pack_output.py` (the only program it runs) into its one output file. `manifest_r5.py unpack` writes
   `adapters/<key>/attempt1/`.
3. Smoke check (normal session). `smoke.py --adapter .../attempt1/adapter.py --repo R --out .../attempt1/smoke.json`
   under `benchmark/stepmap/sb.sh`, in the round-4 environments of /tmp/w0708 exactly as harvest_r4.py uses them.
   Commit the log.
4. On failure only: `make_adapter_inputs.py build ... --traceback .../attempt1/smoke.json` (adds TRACEBACK.txt;
   nothing else from attempt 1), a fresh session with `REWRITE_BRIEF.md`, unpack to `attempt2/`, smoke, commit. A
   second failure is UNKNOWN (adapter).
5. Freeze. `manifest_r5.py collect` writes `manifest_r5.json`; commit it (the freeze commit); `manifest_r5.py
   check` must print ok before the first probe.

`dry_run.md`: the one DEV ONLY clean-room dry run on a fake repository (the team runs it).
`SUBTREE_SIZES.md` / `.json`: what step 1 hands a writer for each of the 19 in-scope repositories.

## Size of the inputs (no size rule applied)

Rule S keeps 54.1 MB of moose (11,216 files; 813.5 MB tracked): C/C++ is 50.8 MB of it (framework/src 11.2 MB,
framework/include 7.7 MB, framework/contrib 5.8 MB, then modules/*), Python 3.3 MB (502 files). No other repository
exceeds 50 MB; code_saturne is next at 44.6 MB (C/C++ 38 MB, Python 6.1 MB), then adflow 12.0 MB (Fortran 10.8 MB)
and PSyclone 8.3 MB. Every other repository is under 8 MB. Full table and per-directory detail: SUBTREE_SIZES.md.

Two candidate rules for the team (computed per repository in SUBTREE_SIZES.md; neither applied):

- Rule A, probe language only: hand over only .py / .jl files. moose 3.3 MB, code_saturne 6.1 MB, adflow 0.5 MB.
  Cost: a function whose step runs in compiled code can no longer be resolved to its compiled file, so it becomes
  NOT REACHED (resolution) instead of OUT OF DOMAIN 'compiled' (the CLARIFICATION's LANGUAGE clause); counts move
  between the two strata.
- Rule B, rule A plus a listing: as A, plus one file listing every other source file of the subtree (path, bytes,
  lines; no content). moose 4.1 MB (10,714 files listed), code_saturne 6.1 MB, adflow 0.5 MB. A writer can still
  cite a compiled file and its language, but not a line in it, so `step_site.line` would need to allow null for a
  listed file (a schema change the team would make before freeze).

For scale: the clean-room session reads files on demand (Grep/Glob/Read), so the subtree's size bounds what it can
search, not what it must read; the copy into /work is the main cost (54 MB for moose).

## S15-OPEN points (narrowest reading taken; each marked `# S15-OPEN:` in the code)

1. Compiled sources are in the subtree (make_adapter_inputs.py rule S (a)): needed so a resolution can cite a
   compiled file (LANGUAGE clause). This is what makes moose 54 MB.
2. Excluded directories: test(s), example(s), doc(s), benchmark(s) at any depth, case-insensitive, and hidden
   directories; files are not excluded by name (a `test_*.py` outside those directories stays). Rule S cuts
   population candidates that live in those directories (e.g. all of Kinetic.jl's 2 and 85 of anuga_core's 111);
   listed in SUBTREE_SIZES.md. The 2026-12-06 s15 ADAPTER RULES line fixes this subtree. EXCLUDED DIRECTORY:
   `make_adapter_inputs.py excluded` writes EXCLUDED_CANDIDATES.json from population.json (never handed to a
   writer); `manifest_r5.py collect` gives a NOT REACHED resolution the status `NOT REACHED (excluded_dir)` with
   sub-code `excluded_dir: <dir>` when the function string's name (last component of its leading dotted name;
   # S15-OPEN) matches a candidate inside an excluded directory and none the subtree keeps; otherwise sub-code
   `resolution`. The manifest carries SUBTREE_SIZES.json's per-repository counts (`excluded_dir_candidates`).
3. Template language from the subtree (rule L), both templates when it holds both or neither; not from the
   population's candidates (Kinetic.jl's are Python files under example/, its package source is Julia).
4. Cython (.pyx/.pxd) and "other" step sites count as compiled (pack_output.py COMPILED): no adapter, OUT OF
   DOMAIN 'compiled'.
5. Method/order the string does not name (CONTRACT.md "What the adapter must not choose"): the code's default is
   used and recorded as a non-forced choice; no default means NOT REACHED with reason "step needs a method/order the
   function string does not name". The resolution is always recorded as a choice (`what: "resolution"`). A
   default taken this way is recorded as `what: "default method/order"` with a cite; the manifest entry then has
   `default_config: true` and the verdict is labelled DEFAULT-CONFIG (s15 ADAPTER RULES; claims_r5/verdict_r5.py).
6. One configuration per adapter (`maps(src)` returns exactly one entry).
7. Smoke harness values: t0 = 0.0, dt = 0.125, a Float64 state of ones (1.0 for a scalar SHAPE); pass = state
   built, one call returned, output shape-correct and finite. The declared CONTRACT is recorded, not checked.
8. The rewrite's traceback lists frames as file, line and function without source text (Python); Julia stack
   traces carry no source anyway. That keeps "never the failing code" even for frames inside the adapter.
9. A repository whose round-4 environment is not OK at smoke time: NOT RUN (environment), neither a pass nor an
   adapter failure, no rewrite (harvest_r4 would give its maps UNKNOWN 'environment').
10. "Committed before the freeze" is read as a strictly earlier commit: a smoke log committed in the freeze commit
    itself is refused.

## Office mechanics (not s15 rules)

`office spawn --clean` copies one output file out of the session, so the session packs `adapter.py|jl` and
`resolution.json` into `adapter_r5.json` with `pack_output.py`, which also checks the record; `manifest_r5.py
unpack` writes them back byte for byte. A `--file` repo path keeps its path under /work, so the briefs tell the
session to find the folder that holds FUNCTION.txt.

## Stage B driver (after the freeze)

`benchmark/claims_r5/run_r5.py` probes the READY entries of the frozen manifest, maps them through verdict_r5 and
writes the stage B report; the command sequence and its non-forced choices are in `benchmark/claims_r5/RUN_R5.md`.
The 15.B5 controls (positive: pyGIMLi order=3; negative: the round-4 ACCEPTED maps) are probed with the ROUND-4
adapters of `benchmark/stepmap/adapters/harvest_r4/manifest.json` (hash-checked against that manifest), never with an
adapter from this folder; the label-to-map table is `NEGATIVE_MAPS` in run_r5.py.
