EXPLORATORY: execution-extraction spike, every command run, in order. Not a round-2 result.

Worktree: branch work/w0644-exploratory-exec-extraction-spike-python, rebased on main at 7b522ae (the commit that
landed round1/loader_S6.jsonl). The comparison rules (RULES.md) were committed (9ed493f) before any adapter ran.
Scratch lives in /tmp/w0644 (never committed). The helper scripts are copied under `scripts/` with an EXPLORATORY
first line instead of the shebang; the runs used the originals in /tmp/w0644 (same bodies). cwd is the worktree root
unless stated.

## Sandbox

Every adapter and every Julia precompile ran under bubblewrap without network (`scripts/sb.sh`,
`scripts/jl_precompile.sh`). Exact command (adapter runs; `$OUT` = /tmp/w0644-out/<repository>):

```
bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0644 /tmp/w0644 --bind $OUT $OUT --chdir $OUT \
  --setenv HOME $OUT --setenv MPLCONFIGDIR $OUT/.mpl <command>
```

Precompile: the same with `--bind /tmp/w0644/depot /tmp/w0644/depot --setenv JULIA_DEPOT_PATH /tmp/w0644/depot
--setenv JULIA_NUM_PRECOMPILE_TASKS 2`, under `timeout 3600` and an RSS watchdog (5 GB). Check before use: a
Python one-liner inside the sandbox saw only the `lo` interface and could write only to the bound output directory
(exit 0).

## Sources at the pinned commits

| command | exit |
|---|---|
| `bash archive.sh gimli-org__pyGIMLi:70fbea8fa9422657524123203b232416d6af2627 GeoscienceAustralia__anuga_core:2eb1c9b8731cb3a9999128c81de49762d22be3e0` (git archive of /tmp/harvest/clones/<repo> at the commit, into /tmp/w0644/src/<repo>) | 0 |
| `git -C /tmp/harvest/clones/idaholab__moose archive 3ecc5d2d590b53bdb3087a2c599fed762e918e66 test/tests/time_integrators/explicit_ssp_runge_kutta \| tar -x -C /tmp/w0644/src/idaholab__moose` | 0 |
| `bash archive.sh SciML__RootedTrees.jl:0242c75c60cfa055015d81006060893b8a78bde9 CliMA__ClimaTimeSteppers.jl:70702b2133e965d9c78f4d082e8b16a039b4efe1 mberto79__XCALibre.jl:e22f1a32f6fcf8812041c7fd0b5d740a855e6c45` | 0 |

## Python (part A)

| command | exit | note |
|---|---|---|
| `bash mkvenv.sh` (uv venv py3.12 + `uv pip install pgcore scooby numpy>=2.4.0 setuptools matplotlib scipy`) | 0 | pgcore 1.6.0, numpy 2.5.5 |
| `office detach -- 'bash build_anuga.sh'` (copy of the anuga archive, `uv pip install -v`) | 1 | meson.build:9: no C++ compiler |
| `bash run_py.sh gimli-org__pyGIMLi` | 126 | sb.sh not executable yet (nothing ran); `chmod +x` |
| `bash run_py.sh gimli-org__pyGIMLi` | 0 | |
| `bash run_py.sh idaholab__moose` | 0 | prints the script's three gold values (import runs it) |
| `bash run_py.sh GeoscienceAustralia__anuga_core` | 0 | import fails inside the adapter (unbuilt tree), recorded |
| `bash run_py.sh GeoscienceAustralia__anuga_core` | 0 | rerun after splitting the "not code" bucket (docstring / commented out) |

run_py.sh runs, inside the sandbox:
`/tmp/w0644/venv-py/bin/python -I exec_spike/run_adapter.py exec_spike/adapters/<repo>.py /tmp/w0644/src/<repo> $OUT/<repo>.json`.

## Julia (part B)

| command | exit | note |
|---|---|---|
| `bash get_julia.sh` (versions.json, julia-1.13.4-linux-x86_64.tar.gz, sha256 check, extract to /tmp/w0644/julia) | 0 | |
| `bash jl_env.sh rt /tmp/w0644/src/SciML__RootedTrees.jl` | 0 | Pkg.develop + instantiate |
| `office detach -- 'bash jl_precompile.sh rt'` | 0 | |
| `bash jl_env.sh rt /tmp/w0644/src/SciML__RootedTrees.jl StaticArrays SHA` | 0 | test file needs StaticArrays; runner needs SHA |
| `bash jl_precompile.sh rt` | 0 | |
| `bash run_jl.sh rt SciML__RootedTrees.jl` | 1 | world-age error (StaticArrays loaded mid-run); adapter changed to call the reader with invokelatest |
| `bash run_jl.sh rt SciML__RootedTrees.jl` | 0 | control evaluated here |
| `office detach -- 'bash jl_env.sh cts /tmp/w0644/src/CliMA__ClimaTimeSteppers.jl SHA'` | 0 | |
| `office detach -- 'bash jl_precompile.sh cts'` | 0 | |
| `bash run_jl.sh cts CliMA__ClimaTimeSteppers.jl` | 0 | |
| `office detach -- 'bash jl_env.sh xcal /tmp/w0644/src/mberto79__XCALibre.jl SHA'` | 0 | |
| `office detach -- 'bash jl_precompile.sh xcal'` | 0 | |
| `bash run_jl.sh xcal mberto79__XCALibre.jl` | 1 | `_rk_alpha` lives in submodule XCALibre.Solvers; adapter path fixed |
| `bash run_jl.sh xcal mberto79__XCALibre.jl` | 0 | |

run_jl.sh runs, inside the sandbox: `env JULIA_DEPOT_PATH=/tmp/w0644/depot: julia --startup-file=no
--project=/tmp/w0644/env-<name> exec_spike/run_adapter.jl exec_spike/adapters/<repo>.jl /tmp/w0644/src/<repo>
$OUT/<repo>.json` (depot read-only).

## Assembly

| command | exit |
|---|---|
| `cp /tmp/w0644-out/<repo>/<repo>.json benchmark/artifact_harvest/exec_spike/out/` (6 files) | 0 |
| `python3 -I benchmark/artifact_harvest/exec_spike/build_results.py` (writes results.json, agreement.md) | 0 |
| `uv run pytest -q tests/test_exec_spike.py` | 0 |

The adapter files' sha256 recorded in out/*.json equal the committed adapters (checked by the test).
