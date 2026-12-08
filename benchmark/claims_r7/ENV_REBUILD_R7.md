# Round 7, G1: Trixi.jl PERK member channel environment (ENV_REBUILD_R7)

Written by `benchmark/claims_r7/env_rebuild_r7.py report` after `benchmark/claims_r7/rebuild_env_r7.sh` (PREREG_R7.md, entry "Round 7, G1", item 6). No resolve anywhere: the manifest is the union of two committed manifests, then `Pkg.instantiate`.

## Lockfiles

- round 3 (kept unchanged, round 3's record): `benchmark/stepmap/out/harvest_env/logs/trixi-framework__Trixi.jl.Manifest.toml` sha256 `edc683b6858927a13be658064b41a57fe74861b2a975cfe2d8af6df45fc101f9`
- spike manifest (source of the added entries): `benchmark/claims_r7/spike_g1/perk_env.Manifest.toml` sha256 `6d739753acce1c8c5482e79aa6cf246a120f170902630fb9b445c9c2153f3dd0`
- round 7 (new): `benchmark/stepmap/out/harvest_env/logs/trixi-framework__Trixi.jl.r7.Manifest.toml` sha256 `90e28c78d2195cff8dc69880fcfa47abef54e171f47af7febe4083e68f8964c4`

## Merge (round 3 lockfile + perk_env entries)

- round 3 entries 255, perk_env entries 276, shared 255, added from perk_env 21, round 3 entries absent from perk_env 0
- version / tree / uuid / deps conflicts on shared packages: 0; header differences: 0
- same content, different TOML form: InverseFunctions (weakdeps)
- added: AMD, AbstractTrees, BenchmarkTools, Bzip2_jll, CodecBzip2, Convex, Distances, ECOS, ECOS_jll, FiniteDiff, JSON, LDLFactorizations, LineSearches, MathOptInterface, MutableArithmetics, NLSolversBase, NLsolve, Parsers, Profile, StructUtils, Test
- round 7 lockfile: 276 entries; round 3 entries carried with equal content: 255 of 255 (Trixi compared without its path)

## Rebuilt project against the committed round 7 lockfile

| entries (committed) | entries (rebuilt) | equal | missing | extra | version differs | tree hash differs | other field differs | header differs | result |
|---|---|---|---|---|---|---|---|---|---|
| 276 | 276 | 276 | 0 | 0 | 0 | 0 | 0 | none | identical |

## Versions (recorded by install_r7.jl in the rebuilt project)

- Julia 1.13.4; OpenBLAS_jll 0.3.30+1; libblastrampoline_jll 5.15.0+0; BLAS config `LBTConfig([ILP64] libopenblas64_.so)`
- Trixi 0.18.7-DEV, Convex 0.16.7, ECOS 1.2.0, NLsolve 5.0.2
- project hash recomputed for the new Project.toml: `59ca605197ae77169f4f2560c5f9d690ca80c633` (equals the lockfile's: True); `using Trixi, Convex, ECOS, NLsolve`: True; extensions loaded: TrixiBaseMPIExt, TrixiConvexECOSExt, TrixiNLsolveExt
- CPU: Intel(R) Xeon(R) CPU @ 2.20GHz (4 threads)

## What the comparison shows, and scope

- As in ENV_REBUILD_R6: the merged Manifest.toml was written before `Pkg.instantiate`, so equality after it mainly shows that Pkg did not rewrite it. The substance is that instantiate succeeded (Pkg fetches each package by its git-tree-sha1 and checks the tree hash), that the recomputed project hash equals the one in the manifest, and that precompile and `using` succeeded.
- Location: one new directory, `/tmp/w0708/h3/r7/trixi-framework__Trixi.jl` (Trixi source `src/` exported with `git archive` at the record commit of population_archives.json; project `jl/`; its own depot `depot/`). Julia ran with `JULIA_DEPOT_PATH=<r7>/depot:/tmp/w0708/depot`: packages and caches already in the probe depot are read from it, and everything new (packages, artifacts, compile caches, Pkg logs) is written to the r7 depot. One side effect we did not foresee: `Pkg.instantiate` takes a pidlock next to every package it finds already installed in a writable depot, also the second one (Pkg Operations.jl:1622-1634: it creates and removes `packages/<Name>/<slug>.pid`), so the directory mtime of each such `packages/<Name>` in the probe depot moved; their entries and every file are unchanged (see the mtime check below). Running Pkg with the probe depot read-only would avoid it. A later probe of #0 / #1 has to put the r7 depot on its depot path.
- The stdlib compile caches already in the probe depot were not reused: the first Pkg call compiled them again into the r7 depot (about 3 min, the `hash` step). We did not find out why.
- Trixi's `path` is the r7 source directory, not round 3's `/tmp/w0708/h3/src/trixi-framework__Trixi.jl` (that directory does not exist since the /tmp sweep, and this task may add only one directory).

## 13.5 gate (`run_r6.py gate`), after the change

- after the round 7 Trixi project (fresh scratch RUN): ok True, items 195, verdict changes 0, differences [] (at 2026-12-08T23:28:57Z; run_r6.py sha256 `d3f3f5c310c0c114cba29e64a705e36518e763ebbac3631b0bc94c63858f3ef0`)
  - `gate_r6.json` sha256 `5d94002e9737dfbeb457bb17c15d39216b7136def799bc944c0d6c21b9176df7`
  - `gate_score.json` sha256 `39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6`
  - `py_pygimli.jsonl` sha256 `33da80757a4deded5ec212dfa2125827fc0c3173d3fc3a1424cd79d05900dccf`
  - `py_moose.jsonl` sha256 `ee6ec781fe30ced0958121a33dad61b1c70cea1026fb3a043677d15cbff94ffa`
  - `py_fixtures.jsonl` sha256 `867e0c0d590b56103955e9d73b92be29594af54ec409a20f44d79ba91b01f205`
  - `jl_fixtures.jsonl` sha256 `9996757b43db5f0700bd736ad2b31b82cc94fee08d3a53d64c4f4edfc2827ce4`
  - `jl_mutants.jsonl` sha256 `a268da26c2ad58bd0d2d20e998d8c55b933586344283995e74a757ac85026461`
  - against ENV_REBUILD_R6's last record (probe rerun, fresh scratch RUN (archived as run_r6/)): gate score unchanged (ok / items / verdict changes / differences equal, gate_score.json byte-identical)
- ENV_REBUILD_R6's last record (probe rerun, fresh scratch RUN (archived as run_r6/), at 2026-12-08T17:21:22Z): `gate_score.json` sha256 `39ca63da0b3a7139068944ee55a50d8b54613ed9ef91e2d17ebb0e2cd21744f6`, `gate_r6.json` sha256 `005b8cc784b341e57bd5c93420970ce0f4fdffc4a3f3b087e3aebab910ab05dd`
- Gate traces against run_r6/ (ENV_REBUILD_R6's last record) [checked by hand, 2026-12-08]: py_pygimli.jsonl, py_moose.jsonl and gate_score.json are byte-identical. jl_mutants.jsonl differs only in each record's 'file' field, the RUN directory: with that prefix replaced, both files hash to the same sha256. py_fixtures.jsonl and jl_fixtures.jsonl differ only in path strings (the RUN directory and the worktree the gate ran from); every record is equal after normalising those paths. gate_r6.json carries the time and the RUN path.

## /tmp/w0708 mtime check (snapshot taken before our first step, compared at report time)

- pre-existing paths: 90466; missing now: 0; mtime moved: 22, of which directories with an unchanged list of entries: 21; new paths outside the r7 directory (and its parents): 0
- mtime moved (directory, same entries): `/tmp/w0708/depot/packages/Adapt`, `/tmp/w0708/depot/packages/Crayons`, `/tmp/w0708/depot/packages/DataAPI`, `/tmp/w0708/depot/packages/DataValueInterfaces`, `/tmp/w0708/depot/packages/ExprTools`, `/tmp/w0708/depot/packages/FastClosures`, `/tmp/w0708/depot/packages/IteratorInterfaceExtensions`, `/tmp/w0708/depot/packages/JLLWrappers`, `/tmp/w0708/depot/packages/LaTeXStrings`, `/tmp/w0708/depot/packages/LoggingExtras`, `/tmp/w0708/depot/packages/OrderedCollections`, `/tmp/w0708/depot/packages/PrecompileTools`, `/tmp/w0708/depot/packages/Preferences`, `/tmp/w0708/depot/packages/PrettyTables`, `/tmp/w0708/depot/packages/Reexport`, `/tmp/w0708/depot/packages/StaticArrays`, `/tmp/w0708/depot/packages/StaticArraysCore`, `/tmp/w0708/depot/packages/StringManipulation`, `/tmp/w0708/depot/packages/TableTraits`, `/tmp/w0708/depot/packages/Tables`, `/tmp/w0708/depot/packages/TimerOutputs`
- mtime moved because the new r7 directory was created in it (allowed): `/tmp/w0708/h3`
