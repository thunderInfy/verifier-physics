# Round 6: probe environment rebuild (ENV_REBUILD_R6)

Written by `benchmark/claims_r6/env_rebuild_r6.py` after `benchmark/claims_r6/rebuild_env_r6.sh` (committed lockfiles only: Julia `Pkg.instantiate` of the committed Manifest.toml, Python `uv pip install --no-deps -r` of the committed freeze).

## Location

- `/tmp/w0708` is a symlink: True; its target is outside /tmp: True (a persistent directory outside every worktree; the path is not written here, sha256 of the path string `eeb3de1aa1e4f3cb3bf861313dfbf8cd77d7a4deff58c3b66ad361fa1f21c932`).

## Binaries

- Julia: `julia version 1.13.4`, `bin/julia` sha256 `43613f711868069fa3603cdef76d4f9c235a9f5dfe7ffd3156793d9993c7e506`; tarball sha256 `cf1658f13b91facccd57d41464d7125a0e48a1d24f49062d71532d04d4ec4130` (pinned in env.sh: equal = True).

- Python of `venv-py`: 3.12.15 (base executable sha256 `eaaa308032c4aa063df5880c4c293cd458b4629d503fbc2c03ec163d71f7f790`)
- Python of `h3/py/gimli-org__pyGIMLi`: 3.12.15 (base executable sha256 `eaaa308032c4aa063df5880c4c293cd458b4629d503fbc2c03ec163d71f7f790`)
- Python of `h3/py/idaholab__moose`: 3.12.15 (base executable sha256 `eaaa308032c4aa063df5880c4c293cd458b4629d503fbc2c03ec163d71f7f790`)

## Environments

| environment | lockfile | packages | result |
|---|---|---|---|
| h3/jl/CliMA__ClimaTimeSteppers.jl | benchmark/stepmap/out/harvest_env/logs/CliMA__ClimaTimeSteppers.jl.Manifest.toml | 71 | identical |
| venv-py | no committed freeze: env.sh PY_PACKAGES + benchmark/stepmap/out/harvest_env/logs/gimli-org__pyGIMLi.freeze.txt | 15 | identical |
| h3/py/gimli-org__pyGIMLi | benchmark/stepmap/out/harvest_env/logs/gimli-org__pyGIMLi.freeze.txt | 13 | identical |
| h3/py/idaholab__moose | benchmark/stepmap/out/harvest_env/logs/idaholab__moose.freeze.txt | 20 | identical |

All identical: **True**

## What the comparison shows, and scope

- Julia: the committed Manifest.toml was copied in, so equality of the file after `Pkg.instantiate` mainly shows that Pkg did not rewrite it. The substance is that instantiate succeeded (Pkg downloads each package by its git-tree-sha1 and checks the tree hash) and that the project hash of the rebuilt Project.toml equals the lockfile's project_hash (checked by rebuild_env_r6.sh after instantiate).
- Python: `uv pip freeze` of the rebuilt venv against the committed freeze (a real comparison; installs were `--no-deps`, then `uv pip check`). venv-py has no committed freeze (install.sh's venv step pins only the top level); it is compared with env.sh's pins plus the round 3 pyGIMLi freeze, which is what we installed. Its round 4 versions of the transitive packages are therefore not proven, only the top-level pins; the 13.5 gate below exercises it (pyGIMLi traces).
- Rebuilt: Julia (install.sh `julia`), the round 2 sources (install.sh `src`), venv-py, and of the round 3 h3 installs the ones round 6 reads: CliMA/ClimaTimeSteppers.jl (the only repository with READY entries in MANIFEST_R6_RUN.json), plus pyGIMLi and moose. Not rebuilt: the other h3 repositories (no READY entry, so neither the run nor its environment check reads them) and install.sh's env-rt/env-cts/env-xcal (round 2 projects, read by neither the gate nor the probe, and with no committed lockfile).

## 13.5 gate (`run_r6.py gate`)

- ok True, items 195, verdict changes 0, differences [] (at 2026-12-08T16:09:51Z; run_r6.py sha256 `d3f3f5c310c0c114cba29e64a705e36518e763ebbac3631b0bc94c63858f3ef0`)
