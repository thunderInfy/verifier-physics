# Route (b), round 2: what was run, in order (2026-12-04)

Rules: benchmark/ARTIFACT_PREREG.md s12, 2026-12-04 DESIGN round 2 (b) and the 2026-12-04 AMENDMENT route (b)
(committed alone, 41312c3, before any adapter was built or run). Built against the ROUND-1 records only
(extracted/, collected/, round1/) and the source at the pinned commits. No file under extracted_v2/ was opened, and
no adapter or script here was run on a round-2 record. run_route_b.py, the runner that compares with the v2
adjudicated records, was tested on synthetic records only; it is to run after the PIN line that names its hash.

Scratch: /tmp/w0708 (never committed). Scripts: scripts/ (copies of exec_spike/scripts/, rooted at /tmp/w0708, with
the Julia and Python versions pinned in scripts/env.sh).

## Install (network on)

`office detach -- 'bash scripts/install.sh'` (exit 0):

| step | result | time |
|---|---|---|
| src | git archive of 6 repositories at the record commits (moose: only test/tests/time_integrators/explicit_ssp_runge_kutta) | 21 s |
| julia | 1.13.4, julia-1.13.4-linux-x86_64.tar.gz, sha256 cf1658f1...c4130 checked (`sha256sum -c` OK) | 47 s |
| venv | uv venv (CPython 3.12) + pgcore 1.6.0, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, scooby 0.12.1, setuptools 84.2.1 | 2 s |
| env-rt | RootedTrees v2.27.0 (developed from the archive) + StaticArrays v1.9.26 + SHA | 7:22 (General registry download), peak RSS 1.72 GB |
| env-cts | ClimaTimeSteppers v1.0.1 + SHA | 0:14 |
| env-xcal | XCALibre v0.7.1 + SHA | 0:25 |

Dependencies were resolved by Pkg on 2026-12-04, not at each commit's date (as in the spike).

## Precompile (bubblewrap, no network; stop rule 5 GB RSS / 60 min)

`scripts/jl_precompile.sh rt|cts|xcal`: all exit 0, PRECOMPILE OK.

| env | wall | max RSS (time -v) |
|---|---|---|
| rt | 1:05 | 0.44 GB |
| cts | 6:04 | 1.19 GB |
| xcal | 4:40 | 0.68 GB |

Trixi.jl: not precompiled. Its only type-T artifact, T1007.2 (src/time_integration/methods_SSP.jl:41-47), is a comment
block (checked at the commit, AMENDMENT (6)), so it is 'not code' and there is nothing to run; the brief's "Trixi
first" measurement was for an artifact that could run.

## Adapter runs (bubblewrap, no network; scripts/sb.sh)

| command | exit | wall | max RSS |
|---|---|---|---|
| `bash scripts/run_py.sh gimli-org__pyGIMLi` | 0 | 6.4 s | 69 MB |
| `bash scripts/run_py.sh idaholab__moose` | 0 | 1.0 s | 36 MB |
| `bash scripts/run_jl.sh rt SciML__RootedTrees.jl` | 0 | 15.5 s | 361 MB |
| `bash scripts/run_jl.sh cts CliMA__ClimaTimeSteppers.jl` | 0 | 12.6 s | 393 MB |
| `bash scripts/run_jl.sh xcal mberto79__XCALibre.jl` | 0 | 14.4 s | 500 MB |

No network was available inside the sandbox (--unshare-net), so no artifact used one.

## Control and exploratory row

`uv run python control.py` -> control.json: T0015.1 6/6 positions and T0019.1 12/12 reproduced (both Float64:
COMPUTED), no extra coefficient; c-control: pyGIMLi T0002.2 c = (0, 0, 0) read from the time arguments (the
order-4 branch reads (0, 1/2, 1/2, 1), so the probe does see nonzero times). route_b = CONTINUE.
exploratory_probe_r1.json: the 6 probe-run artifacts (pyGIMLi T0002.1-3, moose T0030.1-3) reproduce all their
round-1 adjudicated positions (2, 8, 11, 3, 8, 15), no extra coefficient. EXPLORATORY, not gating.

`uv run python build_manifest.py` -> manifest.json (74 rows): ACCEPTING 9, NON-ACCEPTING 12, not executable with exact
types 1, not executable on this VM 42, not code 10; seen_by_spike 21.
