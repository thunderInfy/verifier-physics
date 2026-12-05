# Round 4 population (s14 R4-(iii) with its AMENDMENT one-level delegation): pin candidate

Candidate for the team's PIN line; this file does not edit `benchmark/ARTIFACT_PREREG.md`. Written after one
development check (`dev_check_r4.json`, committed before this run) and one population run of the committed gate, and
before any round-4 probe, layer 1 or layer 2 run on a listed map. The gate was not changed after the development check.

## Files

- `benchmark/stepmap/population_r4.py` sha256 `ac80bc4edfa5e5c191c968055d18b818a30d55c1d6b221b72d61d59530ad4cd8`: the gate; its docstring is the rule text (own body as first committed, plus ONE LEVEL).
- `benchmark/stepmap/population_r4_jl.jl` sha256 `cdd25b96c6ff1a67d80aa73e06992b1bc64c5a459729d71b236ddec708145beb`: the Julia side (Julia's own parser, Base only; decides nothing).
- `benchmark/stepmap/population_r4.json` sha256 `33823c27464b7e013f6291ada785652cba7b480839cb98f74cedbf5363e96ab0`: the output of one run over the 1365 in-scope 13.2 candidates.
- `benchmark/stepmap/sample_delegate_r4.py` sha256 `69592d162c5166dc3469f269f16474c4b970acc69184e5dacef10415a238374e`: the DELEGATE draw (a copy of `sample_delegate.py`'s logic, seed `20261205:deleg4`; `sample_delegate.py` is unchanged).
- `benchmark/stepmap/delegate_sample_r4.json` sha256 `c1e4f0275c9d45eac55513dc68f1a4e5ba2d5977cc45e4d1a448b7e60b80c046`: its output.

Also written by the same runs (not part of the pin set asked for): `population_r4.md` sha256
`e82a40d2e44dd22b8102a0db753800c962dab86ed7ea9ffc973ff8ceaa4a38ea`, `dev_check_r4.json` sha256
`916bacc628edb33a6ecea033b1657d67369dd55e9a1b0eda72b40893e39aed53`, `dev_check_r4.md` sha256
`d5940d7aba84bed9d4ffcc92920b0325390edce023454e796f57addd2f42e310`.

Inputs, by sha256 in `population_r4.json` `inputs`: `population.py` `533fff76...`, `population.json` `955ce516...`,
`population_archives.json` `8bdf992d...`, `adapters/harvest/reasons.json` `a70e7deb...` (used only for the
seen-in-round-3 column); Python 3.12, Julia 1.13.4.

Commands: `uv run python benchmark/stepmap/population_r4.py population --clones /tmp/harvest/clones --julia
/tmp/w0708/julia/bin/julia --out benchmark/stepmap`, then `uv run python benchmark/stepmap/sample_delegate_r4.py`.

## Development check (run once, before the population run)

| round-3 group | maps | kept | own body | one level | excluded |
|---|---|---|---|---|---|
| got an adapter | 7 | 7 | 6 | 1 | 0 |
| not a step map | 346 | 13 | 3 | 10 | 333 |
| needs mesh/solver set-up | 33 | 2 | 0 | 2 | 31 |
| f not a RHS | 6 | 1 | 0 | 1 | 5 |

HARD 7/7: held (a consistency check only; the amendment was written after reading these 7 sources). Trixi.jl PERK2
`step!` is the one adapter map kept through one level. Predictions: at least 250 of 346 'not a step map' excluded:
MET (333); most of the 33 'needs mesh/solver set-up' kept: MISSED (2 of 33).

## Population counts (from `population_r4.json` `counts`)

| | in scope | kept | own body | one level |
|---|---|---|---|---|
| all | 1365 | 59 | 19 | 40 |
| DIRECT (adapter_kind != delegate) | 242 | 14 | 9 | 5 |
| DELEGATE (adapter_kind == delegate) | 1123 | 45 | 10 | 35 |
| seen in round 3 | 392 | 23 | 9 | 14 |
| new | 973 | 36 | 10 | 26 |
| Python | 566 | 31 | 7 | 24 |
| Julia | 799 | 28 | 12 | 16 |

All 14 DIRECT kept maps were seen in round 3 (every DIRECT map was harvested); of the 45 DELEGATE kept, 9 were in the
round-3 DELEGATE sample and 36 are new. Prediction '1365 -> roughly 150 to 450': MISSED (59, below the range).
Kept by repository: pyGIMLi 21, Trixi.jl 13, ClimaTimeSteppers.jl 12, simpeg 5, VoronoiFVM.jl 3, moose 2, fipy 2,
adflow 1; the other 11 repositories 0 (`population_r4.md`). Kept with a STEP_NAME match: 38 of 59.

DELEGATE draw: the stratum has 45 maps (<= 150), so all 45 are taken and no draw is made (`delegate_sample_r4.json`
`take_all` true). Round-4 harvest set under this population: 14 DIRECT + 45 DELEGATE = 59 maps.

## Read before use

- Every kept map records `passed_on` ('own body' or 'one level'), the own-body result (`own`), and for a condition met
  through one level the callee (definition path:line) and the call site (`via`).
- Callee resolution is by simple name and positional arity over every file of the same repository; Julia dispatch on
  types is not resolved, so a call is read through every same-named definition that accepts its argument count.
- Observed in the development check and not acted on: the own-body rule (unchanged from the first gate) counts a loop
  index that iterates over an RHS buffer (`for i in eachindex(integrator.du)`) as an RHS result, so a product with an
  element indexed by it (`integrator.dt * integrator.k1[i]`) meets (c). PERK2 `step!`'s (c) evidence is recorded via
  `PERK_k2!` for this reason; `PERK_ki!` meets (c) through `integrator.du` itself, so the 7/7 keep does not depend on it.
- The prediction missed by a wide margin on the low side: the gate is much narrower than predicted, so round-4 13.8
  rates describe a small population (59 maps); the report should say so rather than compare them with round 3's.
