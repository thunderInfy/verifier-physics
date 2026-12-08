# Round 6: probe environment rebuild (ENV_REBUILD_R6)

Written by `benchmark/claims_r6/env_rebuild_r6.py` after `benchmark/claims_r6/rebuild_env_r6.sh` (committed lockfiles only: Julia `Pkg.instantiate` of the committed Manifest.toml, Python `uv pip install --no-deps -r` of the committed freeze).

## Location

- `/tmp/w0708` is a symlink: True; its target is outside /tmp: True (a persistent directory outside every worktree; the path is not written here, sha256 of the path string `eeb3de1aa1e4f3cb3bf861313dfbf8cd77d7a4deff58c3b66ad361fa1f21c932`).

## Binaries

- Julia: `julia version 1.13.4`, `bin/julia` sha256 `43613f711868069fa3603cdef76d4f9c235a9f5dfe7ffd3156793d9993c7e506`; tarball sha256 `cf1658f13b91facccd57d41464d7125a0e48a1d24f49062d71532d04d4ec4130` (pinned in env.sh: equal = True).

- Python of `venv-py`: 3.12.3 (base executable sha256 `6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410`)
- Python of `h3/py/gimli-org__pyGIMLi`: 3.12.15 (base executable sha256 `eaaa308032c4aa063df5880c4c293cd458b4629d503fbc2c03ec163d71f7f790`)
- Python of `h3/py/idaholab__moose`: 3.12.15 (base executable sha256 `eaaa308032c4aa063df5880c4c293cd458b4629d503fbc2c03ec163d71f7f790`)

## Environments

| environment | lockfile | packages | result |
|---|---|---|---|
| h3/jl/CliMA__ClimaTimeSteppers.jl | benchmark/stepmap/out/harvest_env/logs/CliMA__ClimaTimeSteppers.jl.Manifest.toml | 71 | identical |
| venv-py | no committed freeze: env.sh PY_PACKAGES + benchmark/stepmap/out/harvest_env/logs/gimli-org__pyGIMLi.freeze.txt | 15 | identical |
| h3/py/gimli-org__pyGIMLi | benchmark/stepmap/out/harvest_env/logs/gimli-org__pyGIMLi.freeze.txt | 13 | identical |
| h3/py/idaholab__moose | benchmark/stepmap/out/harvest_env/logs/idaholab__moose.freeze.txt | 20 | identical |

## Interpreters (fail closed: no committed record = not identical)

| environment | rebuilt | committed record | sha256 | result |
|---|---|---|---|---|
| h3/jl/CliMA__ClimaTimeSteppers.jl | 1.13.4 | env.sh JULIA_VERSION: 1.13.4; exec_r2/out/*.json 'julia': 1.13.4; CliMA__ClimaTimeSteppers.jl.Manifest.toml julia_version: 1.13.4 | tarball: recorded `cf1658f13b91facccd57d41464d7125a0e48a1d24f49062d71532d04d4ec4130`, rebuilt `cf1658f13b91facccd57d41464d7125a0e48a1d24f49062d71532d04d4ec4130` | ok |
| venv-py | 3.12.3 | exec_r2/out/*.json 'python': 3.12.3 | no recorded sha256 (version only) | ok |
| h3/py/gimli-org__pyGIMLi | 3.12.15 | harvest_env/logs/gimli-org__pyGIMLi.log: 3.12.15 | no recorded sha256 (version only) | ok |
| h3/py/idaholab__moose | 3.12.15 | harvest_env/logs/idaholab__moose.log: 3.12.15 | no recorded sha256 (version only) | ok |

All identical: **True**

## What the comparison shows, and scope

- Julia: the committed Manifest.toml was copied in, so equality of the file after `Pkg.instantiate` mainly shows that Pkg did not rewrite it. The substance is that instantiate succeeded (Pkg downloads each package by its git-tree-sha1 and checks the tree hash) and that the project hash of the rebuilt Project.toml equals the lockfile's project_hash (checked by rebuild_env_r6.sh after instantiate).
- Python: `uv pip freeze` of the rebuilt venv against the committed freeze (a real comparison; installs were `--no-deps`, then `uv pip check`). venv-py has no committed freeze (install.sh's venv step pins only the top level); it is compared with env.sh's pins plus the round 3 pyGIMLi freeze, which is what we installed. Its round 4 versions of the transitive packages are therefore not proven, only the top-level pins; the 13.5 gate below exercises it (pyGIMLi traces).
- Rebuilt: Julia (install.sh `julia`), the round 2 sources (install.sh `src`), venv-py, and of the round 3 h3 installs the ones round 6 reads: CliMA/ClimaTimeSteppers.jl (the only repository with READY entries in MANIFEST_R6_RUN.json), plus pyGIMLi and moose. Not rebuilt: the other h3 repositories (no READY entry, so neither the run nor its environment check reads them) and install.sh's env-rt/env-cts/env-xcal (round 2 projects, read by neither the gate nor the probe, and with no committed lockfile).

## 13.5 gate (`run_r6.py gate`)

- first build (venv-py on 3.12.15), the committed RUN: ok True, items 195, verdict changes 0, differences [] (at 2026-12-08T16:09:51Z; run_r6.py sha256 `d3f3f5c310c0c114cba29e64a705e36518e763ebbac3631b0bc94c63858f3ef0`)
  - `gate_r6.json` sha256 `336d5d881b0fc68dffc6c0b1893a071582435aa82c0e4791a3ada2490ddf6e0a`
  - `gate_score.json` sha256 `39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6`
  - `jl_fixtures.jsonl` sha256 `83de7ceb8aefaa930389e0364daf82eeae57966dd442a9c728fb0960fcf622fd`
  - `jl_mutants.jsonl` sha256 `356f47807a53bd09e3babd80db063aea6f7240ee0dbaf14606371b105bc413ec`
  - `py_fixtures.jsonl` sha256 `537ebf462af6a35f18e17fd0860486bdae5bdc1892393bdbf03a6d7bc616b4b5`
  - `py_moose.jsonl` sha256 `ee6ec781fe30ced0958121a33dad61b1c70cea1026fb3a043677d15cbff94ffa`
  - `py_pygimli.jsonl` sha256 `33da80757a4deded5ec212dfa2125827fc0c3173d3fc3a1424cd79d05900dccf`
- after the venv-py rebuild on 3.12.3, fresh scratch RUN: ok True, items 195, verdict changes 0, differences [] (at 2026-12-08T16:39:39Z; run_r6.py sha256 `d3f3f5c310c0c114cba29e64a705e36518e763ebbac3631b0bc94c63858f3ef0`)
  - `gate_r6.json` sha256 `07afecce385f3855f4ce92ddbbb0f8ce959d91e6fd0df036a8a63cbca9e5df51`
  - `gate_score.json` sha256 `39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6`
  - `jl_fixtures.jsonl` sha256 `83de7ceb8aefaa930389e0364daf82eeae57966dd442a9c728fb0960fcf622fd`
  - `jl_mutants.jsonl` sha256 `85a0949c6a0b075ac590faf65a4d00e82821bd65e6958303d685a7d01a00d1d4`
  - `py_fixtures.jsonl` sha256 `537ebf462af6a35f18e17fd0860486bdae5bdc1892393bdbf03a6d7bc616b4b5`
  - `py_moose.jsonl` sha256 `ee6ec781fe30ced0958121a33dad61b1c70cea1026fb3a043677d15cbff94ffa`
  - `py_pygimli.jsonl` sha256 `33da80757a4deded5ec212dfa2125827fc0c3173d3fc3a1424cd79d05900dccf`
- probe rerun, fresh scratch RUN (archived as run_r6/): ok True, items 195, verdict changes 0, differences [] (at 2026-12-08T17:21:22Z; run_r6.py sha256 `d3f3f5c310c0c114cba29e64a705e36518e763ebbac3631b0bc94c63858f3ef0`)
  - `gate_r6.json` sha256 `005b8cc784b341e57bd5c93420970ce0f4fdffc4a3f3b087e3aebab910ab05dd`
  - `gate_score.json` sha256 `39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6`
  - `jl_fixtures.jsonl` sha256 `d2583ddb60f0e5309f1eeda3696ea7e33e76b2fe8fd40750e1bf5dbd0505b8a5`
  - `jl_mutants.jsonl` sha256 `2826a8d202b427003adb5ee1635bd8e09482a1cbc999c0d1aa576314817e04d4`
  - `py_fixtures.jsonl` sha256 `1c3757284b267410e363e9b4c3ebd90c87c985653cff4050f2ccc17a9ce358ab`
  - `py_moose.jsonl` sha256 `ee6ec781fe30ced0958121a33dad61b1c70cea1026fb3a043677d15cbff94ffa`
  - `py_pygimli.jsonl` sha256 `33da80757a4deded5ec212dfa2125827fc0c3173d3fc3a1424cd79d05900dccf`

## History of this rebuild (interpreter of venv-py)

- First build (2026-12-08 ~15:55 UTC): venv-py was created with install.sh's own interpreter request (`uv venv --python 3.12`), which today picks uv's managed CPython 3.12.15. The lockfile comparison did not check interpreters then, and found 4 of 4 identical; the 13.5 gate (195 / 0) and the round 6 probe (archived first as run_r6/, now run_r6_first/) ran on that build; the first gate record below is that RUN's.
- The full test suite afterwards ran tests/test_exec_r2_manifest.py's adapter reruns, which skip when /tmp/w0708 is absent: 2 failures, only in the 'python' field (3.12.15 against the committed 3.12.3 of benchmark/artifact_harvest/exec_r2/out/*.json). On 2026-12-04 the same request had given the system CPython 3.12.3. So the first build's venv-py differed from round 2's in the interpreter patch version.
- venv-py was rebuilt on the system CPython 3.12.3 (rebuild_env_r6.sh now names it), the comparison now checks interpreters (venv-py against exec_r2/out, the h3 venvs against their round 3 install logs), and the gate was run again in a fresh scratch RUN: 195 / 0, and its pyGIMLi traces and gate score are byte-identical to the first run's (sha256 below). The probe was NOT rerun. jl_mutants.jsonl differs only in each record's 'file' field, which names the RUN directory (/tmp/r6_run_r5claims against the scratch RUN); every other field of all 60 records is equal.
- What venv-py touches: harvest.VPY is read only by the gate step py_pygimli.jsonl (harvest.gate). The probe of the 10 READY keys (all CliMA/ClimaTimeSteppers.jl) runs Julia with the h3 project; no probe record read venv-py. The h3 Python venvs were on 3.12.15 in round 3 and are now.
- Then (PREREG_R6_SAMPLE.md, 2026-12-08 entry 'interpreter deviation found after the round 5 claims probe', committed before the rerun): the comparison checks the interpreter of every environment, fail closed (table above), the install scripts pin the recorded interpreters, and the probe was rerun in a fresh scratch RUN on this environment: gate 195 / 0 (third gate record below), then the probe, archived as run_r6/ (the result of record). RERUN_COMPARE_R6.md compares it with run_r6_first/ claim by claim. The rerun gate's pyGIMLi traces and gate score are byte-identical to the first run's; py_fixtures.jsonl and jl_fixtures.jsonl differ from it only in the raise sites of 6 traces each, which name the source file under the worktree the gate ran from (another worktree directory), and jl_fixtures/jl_mutants also in the 'file' field (the RUN directory); every other field is equal.
- 2026-12-08 (round 7 housekeeping): the full freeze of venv-py is now committed as benchmark/claims_r7/env/venv-py.freeze.txt (15 lines; `uv pip freeze --python /tmp/w0708/venv-py/bin/python`, since the uv-made venv has no pip, so `pip freeze --all` cannot run in it) with benchmark/claims_r7/env/venv-py.interpreter.txt (sys.version and the interpreter's sha256). It is byte-identical to the rebuild's own /tmp/w0708/venv-py.freeze.txt and to the 15 pins installed (env.sh PY_PACKAGES plus the round 3 pyGIMLi freeze), so the transitive packages of venv-py are now recorded, not only the top-level pins. tests/test_venv_py_freeze_r7.py checks the live env against both files (skipped where /tmp/w0708 is absent). This line was appended by hand; env_rebuild_r6.py's HISTORY and ENV_REBUILD_R6.json do not carry it.
