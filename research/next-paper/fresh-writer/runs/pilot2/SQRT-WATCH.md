# Pilot 2 (run s2): the sqrt watch (PREREG-S section 14; `OPEN.md` item 32), recounted from the records

Command: `uv run python research/next-paper/fresh-writer/runs/pilot2/tools/sqrt_watch.py` (stdlib only;
`tools/sqrt_watch.py` sha256 `824eb998595b641fad6827df48e9a4d5f417925792141eeb1c34952116739cb0`; two runs gave the same
output). Inputs: `writer/s2/statements.json` (fresh text), `writer/s2/stage-manifest.json` (writer id -> unit key),
`harness/data/references.json` (reference text, field `statement`) and `score.json` (labels; the script checks that
its `units` texts equal the two records).

Each side's leading negation, binders and hypotheses (the `¬ (...)`, `∀ x,` and `P →` chain) are stripped first, then
the remaining body is split into top-level conjuncts and equation sides (`=`) and the two sides' leaves are paired by
index; a predicate application with no top-level `=` (`Scheme.TVD (...)`, `Scheme.Conserves (...) (...)`, ...) is one
leaf, so for 8 of the 10 units the whole body is the one leaf.

Output, verbatim:

| unit | key | label | sqrt fresh | sqrt ref | leaves fresh/ref | aligned | fresh-sqrt, ref-none leaves | reverse (ref-sqrt, fresh-none) leaves |
|---|---|---|---:|---:|---|---|---|---|
| w01 | `schemes/limiters/broken-advection-superbee-monotone.json #2` | MATCH | 0 | 204 | 1/1 | yes | 0 | leaf 0 (ref 204) |
| w02 | `benchmark/outside ["ssp-rk2-upwind-advection.json", {}] #0` | MATCH | 0 | 0 | 1/1 | yes | 0 | 0 |
| w03 | `schemes/broken-burgers-roe-no-entropy-fix.json #7` | MATCH | 2 | 2 | 1/1 | yes | 0 | 0 |
| w04 | `schemes/limiters/advection-superbee.json #2` | MATCH | 0 | 204 | 1/1 | yes | 0 | leaf 0 (ref 204) |
| w05 | `schemes/ssp/advection-upwind-ssprk33.json #0` | LC-PROVED | 0 | 0 | 2/2 | yes | 0 | 0 |
| w06 | `schemes/burgers-lax-friedrichs.json #1` | LC-PROVED | 0 | 0 | 1/1 | yes | 0 | 0 |
| w07 | `benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1` | MATCH | 0 | 12 | 1/1 | yes | 0 | leaf 0 (ref 12) |
| w08 | `schemes/limiters/broken-advection-superbee-monotone.json #1` | LC-PROVED | 0 | 204 | 1/1 | yes | 0 | leaf 0 (ref 204) |
| w09 | `benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0` | POLE-ONLY | 0 | 0 | 1/1 | yes | 0 | 0 |
| w10 | `schemes/burgers-roe-harten-fix.json #0` | LC-PROVED | 4 | 4 | 2/2 | yes | 0 | 0 |

Total, aligned units: equation leaves with Real.sqrt on the fresh side and none on the reference side: **0**.
UNALIGNED units with Real.sqrt on the fresh side and none on the reference side: none.
Reverse case (reference has Real.sqrt where the fresh side has none): w01, w04, w07, w08.
