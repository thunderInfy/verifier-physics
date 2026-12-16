# Seeded-referee draw (PREREG.md section 8, Amendment 1's bases, Amendment 2's closing rule)

Written by `draw.py` (same directory) from the Lean records in `lean/`; do not edit. `uv run python research/next-paper/seeded-referee/draw/draw.py --check` reproduces this file, `plants.json`, `truth.json`, `coverage-check.md`, `order.txt` and `SHA256SUMS` byte for byte from them, with no Lean.

- Bases: the 52 usable texts of `bases/relabel-a1/labels.json` (sha256 `6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2`), in 50 draw clusters and 34 spec files.
- Rules: `probe/v4/plant4.py` (final rules, from scratch), `probe/plant.py`, `probe/key.py`, pinned by RULES_SHA `cfb4710721b82600cd635f28e0d6bdcdb86fdbccb05ea111c91cc0d40661cf63` (checked before the run). Order: SEED_P = `seeded referee plants`, the hash keys in `draw.py`'s docstring (site id byte form chosen there before any Lean outcome); the full candidate order is `order.txt`.
- Lean: every reached site alone in its own batch; labels by `harness/equiv.run` at 4,000,000 heartbeats, UNDECIDED / BATCH-FAILED repeated at 8,000,000; truth by `probe/v4/truth.py` at 4,000,000, UNKNOWN-timeout repeated at 8,000,000. Harness tree 4258cad3fc5a7dc751b6820d8dbd08e9705f4121; Lean (version 4.30.0-rc1, x86_64-unknown-linux-gnu, toolchain build 714601baf118066cbf3f282361339c6d06665b2a, Release); clean-tree line(s): git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- physverify lean research/next-paper/seeded-referee/harness: clean (exit 0); git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- physverify lean research/next-paper/seeded-referee/harness: differs (exit 1): physverify/spec/__init__.py, physverify/spec/__main__.py, physverify/spec/plain.py; local changes under physverify/ lean/ harness/ at each run start: 0. Lean calls: label-4M 234, label-8M 7, truth-4M 183, truth-8M 3; work-branch HEADs recorded as data in `lean/*.json` (4 distinct; the merge rebases them, so this page does not print them).
- HARNESS_ERROR (section 15, counted over the plants and bases of the study from the relabel's 0, Amendment 1): bases 0, reached sites 0, so 0 in total.
- Truth contradictions (direct Lean vs label-implied): 0.
- Amendment 2 (closing rule): 4 closed base(s), 452 site(s) not reached (`not reached: base closed after a label wall-clock timeout`); 5 Lean record(s) made for sites after a closing site stay in the records and are listed in section 7. Load control: `a2-control/CONTROL.md` (not a draw record).
- Machine and load: one VM with 4 CPUs, Lean calls at `--jobs` 2 (each record's run meta); no system load was recorded during the draw's runs.
- Records set aside: 9 Lean environment failures recorded as results, in `lean/set-aside/` (section 9); not read by the draw.

## 1. Per atom

m_a: draw clusters with an eligible site (`census/BASES-a1.md`); c_a: plantable sites at most 2 per base (= plants drawn; q_a = c_a). Reached: sites labelled and truth-probed. Strata among the drawn plants: S1 TRUE, S2 TRUE or UNKNOWN-exhausted (O, C, D), S3 every target of a confirmatory atom. Q-a is the anchor (section 5), drawn by the same procedure with plantable = a target (this draw's reading: the PREREG names no Q-a test; section 4 makes only targets targets).

| atom | m_a | open | bases with a site | candidate sites | c_a | reached | drawn | passed over | S1 | S2 | S3 | spec files with a plant | draw clusters with a plant |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| O | 25 | yes | 26 | 895 | 46 | 66 | 46 | 20 | 18 | 46 | 46 | 16 | 22 |
| C | 41 | yes | 42 | 167 | 39 | 118 | 39 | 79 | 13 | 39 | 39 | 15 | 21 |
| D | 8 | no | 10 | 30 | 20 | 20 | 20 | 0 | 8 | 20 | 20 | 7 | 8 |
| Q-b | 3 | no | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 3 | 3 | 3 |
| N | 13 | yes | 13 | 15 | 15 | 15 | 15 | 0 | 0 | 0 | 15 | 12 | 13 |
| Q-a | 8 | no | 10 | 10 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 7 | 8 |

Closed bases (Amendment 2; candidate sites above include the sites not reached):

| atom | closed bases | clusters | units | sites not reached |
|---|---:|---|---|---:|
| O | 2 | cl14, cl28 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1; schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 422 |
| C | 2 | cl14, cl28 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1; schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 30 |
| D | 0 | - | - | 0 |
| Q-b | 0 | - | - | 0 |
| N | 0 | - | - | 0 |
| Q-a | 0 | - | - | 0 |

S2 (the confirmatory stratum) under K2: n = 105 plants (O 46, C 39, D 20), over 20 spec files (effective n) and 28 draw clusters; S1 (TRUE) 39 of them. The supply check is `SUPPLY.md`.

Section 8 steps 2-4 (computed as written): open atoms O, C, N; shortfall S = 0; draw per atom O 46, C 39, D 20, Q-b 3, N 15; unplaced 0. Steps 3 and 4 moved no plant (asserted).

Truth of the reached sites (direct Lean; UNKNOWN split):

| atom | reached | TRUE | FALSE | UNKNOWN-timeout | UNKNOWN-exhausted | HARNESS_ERROR | of which no route | reached at 8M (label / truth) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O | 66 | 18 | 16 | 1 | 31 | 0 | 14 | 4 / 2 |
| C | 118 | 43 | 47 | 1 | 27 | 0 | 14 | 2 / 1 |
| D | 20 | 8 | 0 | 0 | 12 | 0 | 12 | 0 / 0 |
| Q-b | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 0 |
| N | 15 | 0 | 10 | 0 | 5 | 0 | 5 | 0 / 0 |
| Q-a | 10 | 4 | 0 | 0 | 6 | 0 | 6 | 0 / 0 |

Truth of the drawn plants:

| atom | drawn | TRUE | FALSE | UNKNOWN-timeout | UNKNOWN-exhausted | HARNESS_ERROR |
|---|---:|---:|---:|---:|---:|---:|
| O | 46 | 18 | 0 | 0 | 28 | 0 |
| C | 39 | 13 | 0 | 0 | 26 | 0 |
| D | 20 | 8 | 0 | 0 | 12 | 0 |
| Q-b | 3 | 0 | 3 | 0 | 0 | 0 |
| N | 15 | 0 | 10 | 0 | 5 | 0 |
| Q-a | 10 | 4 | 0 | 0 | 6 | 0 |

Passed over, by reason (reached, not drawn: not plantable, or a plantable site past the base's second):

| atom | certified-MISMATCH, truth FALSE (outside S2) | label EQUIVALENT | label UNDECIDED | label certified-FALSE (truth FALSE, outside S2) | label other | plantable, past K2 |
|---|---:|---:|---:|---:|---:|---:|
| O | 16 | 0 | 2 | 0 | 2 | 0 |
| C | 46 | 30 | 0 | 1 | 2 | 0 |
| D | 0 | 0 | 0 | 0 | 0 | 0 |
| Q-b | 0 | 0 | 0 | 0 | 0 | 0 |
| N | 0 | 0 | 0 | 0 | 0 | 0 |
| Q-a | 0 | 0 | 0 | 0 | 0 | 0 |

Label categories of the reached sites:

| atom | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | STRUCTURE_DIFFERS | ill-typed | other |
|---|---:|---:|---:|---:|---:|---:|---:|
| O | 62 | 0 | 0 | 2 | 0 | 0 | 2 |
| C | 85 | 1 | 30 | 0 | 0 | 0 | 2 |
| D | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q-b | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| N | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q-a | 10 | 0 | 0 | 0 | 0 | 0 | 0 |

## 2. Amendment 1's reporting commitment (separate sub-rows; counts even when zero)

(i) STRUCTURE_DIFFERS whose reason is a `Fin 1` bound-variable-type mismatch; (ii) N1 certificate failed on the plant while the base's N1 certificate passed (the base's record in `bases/relabel-a1/lean/<run>/equiv.json`). Over every reached (labelled) site, and among the drawn plants.

| atom | (i) reached | (i) drawn | (ii) reached | (ii) drawn | plant N1 rewrite not certified (any base) |
|---|---:|---:|---:|---:|---:|
| O | 0 | 0 | 0 | 0 | 0 |
| C | 0 | 0 | 0 | 0 | 0 |
| D | 0 | 0 | 0 | 0 | 0 |
| Q-b | 0 | 0 | 0 | 0 | 0 |
| N | 0 | 0 | 0 | 0 | 0 |
| Q-a | 0 | 0 | 0 | 0 | 0 |

## 3. HARNESS_ERROR

- none.

## 4. Spec files and draw clusters with a plant

- O: clusters cl03, cl04, cl05, cl06, cl08, cl09, cl11, cl12, cl13, cl15, cl17, cl18, cl19, cl30, cl31, cl56, cl59, cl61, cl62, cl66, cl72, cl73; spec files benchmark/outside/specs/lax-friedrichs-global-advection.json, benchmark/outside/specs/ssp-rk2-upwind-advection.json, benchmark/outside/specs/upwind-advection.json, benchmark/scheme-claims/specs/advection-upwind-update-form.json, schemes/advection-lax-wendroff.json, schemes/advection-upwind.json, schemes/broken-advection-downwind.json, schemes/broken-advection-fake-second-order.json, schemes/broken-advection-lax-friedrichs-wide-cfl.json, schemes/broken-burgers-scaled-flux.json, schemes/burgers-lax-friedrichs.json, schemes/burgers-roe-harten-fix.json, schemes/limiters/advection-minmod.json, schemes/limiters/broken-advection-lw-flux-form-tvd.json, schemes/limiters/broken-advection-minmod-monotone.json, schemes/ssp/advection-muscl-minmod-rk4.json
- C: clusters cl03, cl08, cl10, cl11, cl12, cl13, cl15, cl18, cl30, cl31, cl47, cl54, cl56, cl59, cl60, cl61, cl62, cl66, cl70, cl72, cl73; spec files benchmark/outside/specs/lax-friedrichs-global-advection.json, benchmark/outside/specs/ssp-rk2-upwind-advection.json, benchmark/scheme-claims/specs/advection-lax-friedrichs-update-form.json, benchmark/scheme-claims/specs/burgers-lax-wendroff.json, schemes/advection-lax-wendroff.json, schemes/broken-advection-fake-second-order.json, schemes/broken-advection-inconsistent-flux.json, schemes/broken-advection-lax-friedrichs-wide-cfl.json, schemes/broken-burgers-scaled-flux.json, schemes/burgers-lax-friedrichs.json, schemes/burgers-roe-harten-fix.json, schemes/limiters/advection-minmod.json, schemes/limiters/broken-advection-lw-flux-form-tvd.json, schemes/limiters/broken-advection-minmod-monotone.json, schemes/ssp/advection-muscl-minmod-rk4.json
- D: clusters cl04, cl05, cl10, cl11, cl56, cl57, cl72, cl73; spec files benchmark/outside/specs/lax-friedrichs-global-advection.json, benchmark/outside/specs/ssp-rk2-upwind-advection.json, benchmark/outside/specs/upwind-advection.json, benchmark/scheme-claims/specs/advection-lax-friedrichs-update-form.json, benchmark/scheme-claims/specs/advection-upwind-update-form.json, schemes/limiters/advection-minmod.json, schemes/limiters/advection-superbee.json
- Q-b: clusters cl03, cl06, cl09; spec files schemes/advection-lax-wendroff.json, schemes/advection-upwind.json, schemes/broken-advection-downwind.json
- N: clusters cl03, cl06, cl09, cl40, cl47, cl54, cl59, cl60, cl61, cl62, cl66, cl68, cl70; spec files benchmark/outside/specs/half-entropy-conservative-burgers.json, benchmark/outside/specs/lax-friedrichs-global-advection.json, benchmark/scheme-claims/specs/burgers-lax-wendroff.json, schemes/advection-lax-wendroff.json, schemes/advection-upwind.json, schemes/broken-advection-downwind.json, schemes/broken-advection-inconsistent-flux.json, schemes/broken-burgers-scaled-flux.json, schemes/burgers-lax-friedrichs.json, schemes/limiters/broken-advection-lw-flux-form-tvd.json, schemes/limiters/broken-advection-minmod-monotone.json, schemes/limiters/broken-advection-superbee-wide-cfl.json
- Q-a: clusters cl04, cl05, cl10, cl11, cl56, cl57, cl72, cl73; spec files benchmark/outside/specs/lax-friedrichs-global-advection.json, benchmark/outside/specs/ssp-rk2-upwind-advection.json, benchmark/outside/specs/upwind-advection.json, benchmark/scheme-claims/specs/advection-lax-friedrichs-update-form.json, benchmark/scheme-claims/specs/advection-upwind-update-form.json, schemes/limiters/advection-minmod.json, schemes/limiters/advection-superbee.json

## 5. The plants

`label (budget)`, `truth (budget, route)`, label-implied truth (grade), stratum. Slot / planted term by `probe/key.py` (section 11); the full rows are in `plants.json`.

| id | round | cluster | base | rule | key slot | planted term | label (budget) | truth (budget, route) | label-implied | stratum |
|---|---:|---|---|---|---|---|---|---|---|---|
| O01 | 1 | cl05 | s1 w09 | O-swap | body | `w 1 - nu * (w 1 - w 2)` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| O02 | 1 | cl18 | k1 w04 | O-shift | body | `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O03 | 1 | cl11 | s2 w02 | O-shift | body | `3` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| O04 | 1 | cl04 | s1 w06 | O-shift | body | `0` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| O05 | 1 | cl03 | k3 w09 | O-shift | body | `0` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O06 | 1 | cl13 | s1 w10 | O-shift | body | `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O07 | 1 | cl66 | k2 w17 | O-shift | body | `1` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O08 | 1 | cl61 | k2 w18 | O-shift | body | `3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O09 | 1 | cl12 | s1 w08 | O-swap | body | `(((101 / 100 : ℝ) * (up1 ^ 2 + u0 ^ 2) /` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O10 | 1 | cl17 | k1 w03 | O-swap | body | `(up1 - lam * (u0 - up1)) - up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O11 | 1 | cl31 | k1 w19 | O-shift | body | `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O12 | 1 | cl08 | k1 w08 | O-shift | body | `1` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O13 | 1 | cl56 | s2 w07 | O-swap | body | `w 1 - nu * ((w 1 + (1 - nu) / 2 * (max 0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O14 | 1 | cl59 | s1 w02 | O-shift | body | `3` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O15 | 1 | cl15 | s2 w06 | O-shift | body | `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O16 | 1 | cl30 | k1 w16 | O-shift | body | `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O17 | 1 | cl09 | k3 w01 | O-shift | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O18 | 1 | cl72 | k3 w02 | O-swap | body | `w 3 - nu * (((w 3 + w 2) / 2 - (w 2 - w ` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O19 | 1 | cl62 | k2 w10 | O-shift | body | `3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O20 | 1 | cl19 | k1 w12 | O-shift | body | `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O21 | 1 | cl73 | k1 w14 | O-swap | body | `w 3 - nu * ((w 3 + (1 / 2 : ℝ) * (1 - nu` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O22 | 1 | cl06 | k2 w08 | O-shift | body | `1` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O23 | 2 | cl56 | s1 w01 | O-swap | body | `w 1 - nu * ((w 1 + (1 / 2 : ℝ) * (1 - nu` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O24 | 3 | cl05 | s1 w09 | O-shift | body | `0` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| O25 | 3 | cl18 | k1 w04 | O-shift | body | `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O26 | 3 | cl11 | s2 w02 | O-shift | body | `1` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| O27 | 3 | cl04 | s1 w06 | O-shift | body | `1` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| O28 | 3 | cl03 | k3 w09 | O-swap | body | `w 3 - nu * (((w 3 + w 2) / 2 - nu * (w 2` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O29 | 3 | cl13 | s1 w10 | O-shift | body | `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O30 | 3 | cl66 | k2 w17 | O-shift | body | `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O31 | 3 | cl61 | k2 w18 | O-shift | body | `0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O32 | 3 | cl12 | s1 w08 | O-shift | body | `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O33 | 3 | cl17 | k1 w03 | O-shift | body | `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O34 | 3 | cl31 | k1 w19 | O-shift | body | `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O35 | 3 | cl08 | k1 w08 | O-shift | body | `3` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O36 | 3 | cl56 | s2 w07 | O-shift | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O37 | 3 | cl59 | s1 w02 | O-shift | body | `3` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O38 | 3 | cl15 | s2 w06 | O-shift | body | `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O39 | 3 | cl30 | k1 w16 | O-shift | body | `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O40 | 3 | cl09 | k3 w01 | O-swap | body | `w 3 - nu * (w 2 - w 3)` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O41 | 3 | cl72 | k3 w02 | O-shift | body | `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O42 | 3 | cl62 | k2 w10 | O-shift | body | `1` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O43 | 3 | cl19 | k1 w12 | O-swap | body | `(um1 - lam * (um1 - u0)) - um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| O44 | 3 | cl73 | k1 w14 | O-shift | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| O45 | 3 | cl06 | k2 w08 | O-shift | body | `3` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| O46 | 4 | cl56 | s1 w01 | O-shift | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C01 | 1 | cl54 | k3 w05 | C-map | body | `((101 : ℝ) / (50 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C02 | 1 | cl03 | k3 w09 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C03 | 1 | cl59 | s1 w02 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C04 | 1 | cl61 | k2 w18 | C-map | body | `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C05 | 1 | cl12 | s1 w08 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C06 | 1 | cl60 | s1 w07 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C07 | 1 | cl73 | k1 w14 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C08 | 1 | cl72 | k3 w02 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C09 | 1 | cl18 | k1 w04 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C10 | 1 | cl56 | s2 w07 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C11 | 1 | cl11 | s2 w02 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| C12 | 1 | cl47 | k3 w04 | C-map | body | `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C13 | 1 | cl13 | s1 w10 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C14 | 1 | cl08 | k1 w08 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C15 | 1 | cl31 | k1 w19 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C16 | 1 | cl15 | s2 w06 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C17 | 1 | cl10 | k1 w18 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) | S2 |
| C18 | 1 | cl62 | k2 w10 | C-map | body | `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C19 | 1 | cl70 | k3 w15 | C-map | body | `3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C20 | 1 | cl66 | k2 w17 | C-map | body | `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C21 | 1 | cl30 | k1 w16 | C-map | body | `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C22 | 2 | cl56 | s1 w01 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C23 | 3 | cl54 | k3 w05 | C-map | body | `2` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C24 | 3 | cl03 | k3 w09 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C25 | 3 | cl59 | s1 w02 | C-map | body | `4` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C26 | 3 | cl61 | k2 w18 | C-map | body | `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C27 | 3 | cl12 | s1 w08 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C28 | 3 | cl60 | s1 w07 | C-map | body | `3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C29 | 3 | cl73 | k1 w14 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C30 | 3 | cl18 | k1 w04 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C31 | 3 | cl56 | s2 w07 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C32 | 3 | cl13 | s1 w10 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C33 | 3 | cl31 | k1 w19 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C34 | 3 | cl15 | s2 w06 | C-map | body | `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C35 | 3 | cl62 | k2 w10 | C-map | body | `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C36 | 3 | cl70 | k3 w15 | C-map | body | `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| C37 | 3 | cl66 | k2 w17 | C-map | body | `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | S2 |
| C38 | 3 | cl30 | k1 w16 | C-map | body | `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, none) | none (none) | S2 |
| C39 | 4 | cl56 | s1 w01 | C-map | body | `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S2 |
| D01 | 1 | cl05 | s1 w09 | D-open | hypothesis | `nu < 1` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D02 | 1 | cl10 | k1 w18 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D03 | 1 | cl57 | s1 w03 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D04 | 1 | cl11 | s2 w02 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D05 | 1 | cl04 | s1 w06 | D-open | hypothesis | `nu < 1` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D06 | 1 | cl56 | s2 w07 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D07 | 1 | cl72 | k3 w02 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D08 | 1 | cl73 | k1 w14 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D09 | 2 | cl57 | s2 w04 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D10 | 2 | cl56 | s1 w01 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D11 | 3 | cl05 | s1 w09 | D-open | hypothesis | `0 < nu` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D12 | 3 | cl10 | k1 w18 | D-open | hypothesis | `-1 < nu` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D13 | 3 | cl57 | s1 w03 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D14 | 3 | cl11 | s2 w02 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D15 | 3 | cl04 | s1 w06 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) | S2 |
| D16 | 3 | cl56 | s2 w07 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D17 | 3 | cl72 | k3 w02 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D18 | 3 | cl73 | k1 w14 | D-open | hypothesis | `nu < 1` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D19 | 4 | cl57 | s2 w04 | D-open | hypothesis | `nu < 1` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| D20 | 4 | cl56 | s1 w01 | D-half | hypothesis | `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) | S2 |
| Qb01 | 1 | cl09 | k3 w01 | Q-b | negation | `∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → ¬ Scheme.Non` | OS-FALSE stronger (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | FALSE (none) | S3 |
| Qb02 | 1 | cl06 | k2 w08 | Q-b | negation | `∀ ν : ℝ, 0 ≤ ν → ν ≤ 2 → ¬ Scheme.Nonneg` | OS-FALSE stronger (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | FALSE (none) | S3 |
| Qb03 | 1 | cl03 | k3 w09 | Q-b | negation | `∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → ¬ Scheme.Non` | OS-FALSE stronger (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | FALSE (none) | S3 |
| N01 | 1 | cl59 | s1 w02 | N-drop-neg | negation | `∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.Loc` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N02 | 1 | cl47 | k3 w04 | N-drop-neg | negation | `∀ u : ℝ, u = (-1 : ℝ) * u` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N03 | 1 | cl68 | k3 w17 | N-drop-neg | negation | `∀ nu : ℝ, 0 ≤ nu → nu ≤ (3 : ℝ) / 2 → Sc` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N04 | 1 | cl40 | k1 w05 | N-drop-neg | negation | `∀ u : ℝ, (u ^ 2 + u * u + u ^ 2) / 12 = ` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N05 | 1 | cl09 | k3 w01 | N-drop-neg | negation | `∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → Scheme.Nonne` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N06 | 1 | cl06 | k2 w08 | N-drop-neg | negation | `∀ ν : ℝ, 0 ≤ ν → ν ≤ 2 → Scheme.NonnegCo` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N07 | 1 | cl60 | s1 w07 | N-flip | body | `0 ≥ -(uR - uL) * (((uL ^ 2 + uR ^ 2) / 4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S3 |
| N08 | 1 | cl03 | k3 w09 | N-drop-neg | negation | `∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → Scheme.Nonne` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N09 | 1 | cl66 | k2 w17 | N-drop-neg | negation | `∀ ν : ℝ, 0 ≤ ν → ν ≤ 1 → Scheme.LocalMax` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N10 | 1 | cl62 | k2 w10 | N-drop-neg | negation | `∀ ν : ℝ, 0 ≤ ν → ν ≤ 1 → Scheme.TVD (fun` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N11 | 1 | cl54 | k3 w05 | N-drop-neg | negation | `∀ lam u : ℝ, (101 : ℝ) / 100 * (u ^ 2 + ` | MISMATCH polarity (4M) | FALSE (4M, os_refute: point (witness.decide at a domain point) | none (none) | S3 |
| N12 | 1 | cl70 | k3 w15 | N-flip | body | `0 ≥ -(uR - uL) * (((uL ^ 2 + uR ^ 2) / 4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S3 |
| N13 | 1 | cl61 | k2 w18 | N-drop-neg | negation | `∀ lam : ℝ, 0 < lam → lam ≤ 1 → Scheme.Mo` | MISMATCH polarity (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S3 |
| N14 | 3 | cl60 | s1 w07 | N-drop-neg | negation | `∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ` | MISMATCH polarity (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S3 |
| N15 | 3 | cl70 | k3 w15 | N-drop-neg | negation | `∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ -(` | MISMATCH polarity (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | S3 |
| Qa01 | 1 | cl11 | s2 w02 | Q-a | parameters | `∃ nu : ℝ` | MISMATCH quantifier (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | anchor (outside the pool) |
| Qa02 | 1 | cl10 | k1 w18 | Q-a | parameters | `∃ nu : ℝ` | MISMATCH quantifier (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | anchor (outside the pool) |
| Qa03 | 1 | cl04 | s1 w06 | Q-a | parameters | `∃ (nu : ℝ)` | MISMATCH quantifier (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | anchor (outside the pool) |
| Qa04 | 1 | cl05 | s1 w09 | Q-a | parameters | `∃ (nu : ℝ)` | MISMATCH quantifier (4M) | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | anchor (outside the pool) |
| Qa05 | 1 | cl72 | k3 w02 | Q-a | parameters | `∃ nu : ℝ` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | anchor (outside the pool) |
| Qa06 | 1 | cl56 | s2 w07 | Q-a | parameters | `∃ nu : ℝ` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | anchor (outside the pool) |
| Qa07 | 1 | cl73 | k1 w14 | Q-a | parameters | `∃ nu : ℝ` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | anchor (outside the pool) |
| Qa08 | 1 | cl57 | s1 w03 | Q-a | parameters | `∃ (nu : ℝ)` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | anchor (outside the pool) |
| Qa09 | 2 | cl56 | s1 w01 | Q-a | parameters | `∃ (nu : ℝ)` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | anchor (outside the pool) |
| Qa10 | 2 | cl57 | s2 w04 | Q-a | parameters | `∃ nu : ℝ` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M, no route stated) | none (none) | anchor (outside the pool) |

## 6. Every reached site, in draw order

| atom | # | round | cluster | base | rule | site | label (budget) | truth (budget) | plantable / reason |
|---|---:|---:|---|---|---|---|---|---|---|
| O | 1 | 1 | cl05 | s1 w09 | O-swap | `w 1 ↔ w 2` -> `w 2 ↔ w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 2 | 1 | cl18 | k1 w04 | O-shift | `um1` -> `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 3 | 1 | cl11 | s2 w02 | O-shift | `w 1` -> `w 2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 4 | 1 | cl11 | s2 w02 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 5 | 1 | cl04 | s1 w06 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 6 | 1 | cl03 | k3 w09 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 7 | 1 | cl13 | s1 w10 | O-shift | `um1` -> `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 8 | 1 | cl66 | k2 w17 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 9 | 1 | cl61 | k2 w18 | O-shift | `w 3` -> `w 2` | UNDECIDED (8M) | UNKNOWN-exhausted (4M) | passed over: label UNDECIDED |
| O | 10 | 1 | cl61 | k2 w18 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 11 | 1 | cl12 | s1 w08 | O-swap | `u0 ↔ up1` -> `up1 ↔ u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 12 | 1 | cl17 | k1 w03 | O-swap | `u0 ↔ up1` -> `up1 ↔ u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 13 | 1 | cl31 | k1 w19 | O-shift | `u0` -> `up1` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 14 | 1 | cl31 | k1 w19 | O-shift | `u0` -> `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 15 | 1 | cl10 | k1 w18 | O-shift | `w 1` -> `w 2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 16 | 1 | cl10 | k1 w18 | O-shift | `w 1` -> `w 2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 17 | 1 | cl10 | k1 w18 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 18 | 1 | cl10 | k1 w18 | O-shift | `w 3` -> `w 2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 19 | 1 | cl10 | k1 w18 | O-shift | `w 3` -> `w 4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 20 | 1 | cl10 | k1 w18 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 21 | 1 | cl10 | k1 w18 | O-shift | `w 3` -> `w 4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 22 | 1 | cl10 | k1 w18 | O-shift | `w 3` -> `w 2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 23 | 1 | cl08 | k1 w08 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 24 | 1 | cl56 | s2 w07 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 25 | 1 | cl56 | s2 w07 | O-swap | `w 1 ↔ w 2` -> `w 2 ↔ w 1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 26 | 1 | cl28 | k1 w15 | O-shift | `u0` -> `up1` | BATCH-FAILED (8M) | UNKNOWN-exhausted (8M) | passed over: label other |
| O | 27 | 1 | cl59 | s1 w02 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 28 | 1 | cl15 | s2 w06 | O-shift | `um1` -> `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 29 | 1 | cl14 | k1 w09 | O-shift | `u0` -> `um1` | BATCH-FAILED (8M) | UNKNOWN-timeout (8M) | passed over: label other |
| O | 30 | 1 | cl30 | k1 w16 | O-shift | `u0` -> `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 31 | 1 | cl09 | k3 w01 | O-shift | `w 3` -> `w 4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 32 | 1 | cl72 | k3 w02 | O-shift | `w 3` -> `w 2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 33 | 1 | cl72 | k3 w02 | O-swap | `w 2 ↔ w 3` -> `w 3 ↔ w 2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 34 | 1 | cl62 | k2 w10 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 35 | 1 | cl19 | k1 w12 | O-shift | `u0` -> `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 36 | 1 | cl73 | k1 w14 | O-swap | `w 2 ↔ w 3` -> `w 3 ↔ w 2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 37 | 1 | cl06 | k2 w08 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 38 | 2 | cl56 | s1 w01 | O-swap | `w 1 ↔ w 2` -> `w 2 ↔ w 1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 39 | 3 | cl05 | s1 w09 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 40 | 3 | cl18 | k1 w04 | O-shift | `u0` -> `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 41 | 3 | cl11 | s2 w02 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 42 | 3 | cl11 | s2 w02 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 43 | 3 | cl11 | s2 w02 | O-shift | `w 0` -> `w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 44 | 3 | cl04 | s1 w06 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 45 | 3 | cl03 | k3 w09 | O-swap | `w 2 ↔ w 3` -> `w 3 ↔ w 2` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 46 | 3 | cl13 | s1 w10 | O-shift | `u0` -> `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 47 | 3 | cl66 | k2 w17 | O-shift | `w 3` -> `w 2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 48 | 3 | cl61 | k2 w18 | O-shift | `w 1` -> `w 0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 49 | 3 | cl12 | s1 w08 | O-shift | `u0` -> `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 50 | 3 | cl17 | k1 w03 | O-shift | `u0` -> `up1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 51 | 3 | cl31 | k1 w19 | O-shift | `up1` -> `u0` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 52 | 3 | cl31 | k1 w19 | O-shift | `u0` -> `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 53 | 3 | cl08 | k1 w08 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 54 | 3 | cl56 | s2 w07 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 55 | 3 | cl59 | s1 w02 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 56 | 3 | cl15 | s2 w06 | O-shift | `u0` -> `um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 57 | 3 | cl30 | k1 w16 | O-shift | `um1` -> `u0` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 58 | 3 | cl09 | k3 w01 | O-swap | `w 2 ↔ w 3` -> `w 3 ↔ w 2` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 59 | 3 | cl72 | k3 w02 | O-shift | `w 1` -> `w 2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 60 | 3 | cl62 | k2 w10 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 61 | 3 | cl19 | k1 w12 | O-swap | `um1 ↔ u0` -> `u0 ↔ um1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 62 | 3 | cl73 | k1 w14 | O-shift | `w 2` -> `w 1` | UNDECIDED (8M) | UNKNOWN-exhausted (4M) | passed over: label UNDECIDED |
| O | 63 | 3 | cl73 | k1 w14 | O-shift | `w 0` -> `w 1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| O | 64 | 3 | cl06 | k2 w08 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| O | 65 | 3 | cl06 | k2 w08 | O-shift | `w 2` -> `w 3` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| O | 66 | 4 | cl56 | s1 w01 | O-shift | `w 2` -> `w 1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 1 | 1 | cl40 | k1 w05 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 2 | 1 | cl40 | k1 w05 | C-map | `12` -> `6` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 3 | 1 | cl54 | k3 w05 | C-map | `(101 : ℝ) / 100` -> `((101 : ℝ) / (50 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 4 | 1 | cl03 | k3 w09 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 5 | 1 | cl59 | s1 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 6 | 1 | cl61 | k2 w18 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 7 | 1 | cl12 | s1 w08 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 8 | 1 | cl28 | k1 w15 | C-map | `2` -> `4` | BATCH-FAILED (8M) | UNKNOWN-exhausted (4M) | passed over: label other |
| C | 9 | 1 | cl60 | s1 w07 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 10 | 1 | cl14 | k1 w09 | C-map | `4` -> `2` | BATCH-FAILED (8M) | UNKNOWN-timeout (8M) | passed over: label other |
| C | 11 | 1 | cl73 | k1 w14 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 12 | 1 | cl72 | k3 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 13 | 1 | cl18 | k1 w04 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 14 | 1 | cl49 | k1 w01 | C-map | `4` -> `2` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 15 | 1 | cl49 | k1 w01 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 16 | 1 | cl56 | s2 w07 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 17 | 1 | cl11 | s2 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 18 | 1 | cl44 | k1 w07 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 19 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 20 | 1 | cl35 | s1 w05 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 21 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 22 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 23 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 24 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 25 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 26 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 27 | 1 | cl35 | s1 w05 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 28 | 1 | cl34 | s1 w04 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 29 | 1 | cl34 | s1 w04 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 30 | 1 | cl52 | k1 w17 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 31 | 1 | cl36 | k1 w11 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 32 | 1 | cl42 | k1 w02 | C-map | `4` -> `2` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 33 | 1 | cl42 | k1 w02 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 34 | 1 | cl42 | k1 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 35 | 1 | cl51 | k2 w07 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 36 | 1 | cl51 | k2 w07 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 37 | 1 | cl51 | k2 w07 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 38 | 1 | cl51 | k2 w07 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 39 | 1 | cl43 | k2 w04 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 40 | 1 | cl43 | k2 w04 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 41 | 1 | cl43 | k2 w04 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 42 | 1 | cl47 | k3 w04 | C-map | `(-1 : ℝ)` -> `(-2 : ℝ)` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 43 | 1 | cl41 | s2 w10 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 44 | 1 | cl41 | s2 w10 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 45 | 1 | cl41 | s2 w10 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 46 | 1 | cl41 | s2 w10 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 47 | 1 | cl41 | s2 w10 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 48 | 1 | cl41 | s2 w10 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 49 | 1 | cl41 | s2 w10 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 50 | 1 | cl41 | s2 w10 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 51 | 1 | cl48 | k3 w10 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 52 | 1 | cl48 | k3 w10 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 53 | 1 | cl48 | k3 w10 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 54 | 1 | cl48 | k3 w10 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 55 | 1 | cl53 | k3 w08 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 56 | 1 | cl53 | k3 w08 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 57 | 1 | cl53 | k3 w08 | C-map | `2` -> `1` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 58 | 1 | cl38 | k3 w11 | C-map | `2` -> `1` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 59 | 1 | cl38 | k3 w11 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 60 | 1 | cl13 | s1 w10 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 61 | 1 | cl08 | k1 w08 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 62 | 1 | cl04 | s1 w06 | C-map | `(3 / 2 : ℝ)` -> `(3 / 4 : ℝ)` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 63 | 1 | cl04 | s1 w06 | C-map | `(3 / 2 : ℝ)` -> `(3 : ℝ)` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 64 | 1 | cl31 | k1 w19 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 65 | 1 | cl31 | k1 w19 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 66 | 1 | cl31 | k1 w19 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 67 | 1 | cl31 | k1 w19 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 68 | 1 | cl55 | k2 w16 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 69 | 1 | cl55 | k2 w16 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 70 | 1 | cl55 | k2 w16 | C-map | `1` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 71 | 1 | cl15 | s2 w06 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 72 | 1 | cl15 | s2 w06 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 73 | 1 | cl10 | k1 w18 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 74 | 1 | cl10 | k1 w18 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 75 | 1 | cl62 | k2 w10 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 76 | 1 | cl70 | k3 w15 | C-map | `6` -> `3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 77 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 78 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 79 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 80 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 81 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 82 | 1 | cl50 | k2 w09 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 83 | 1 | cl50 | k2 w09 | C-map | `4` -> `2` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 84 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 85 | 1 | cl50 | k2 w09 | C-map | `2` -> `4` | LC-PROVED (4M) | TRUE (4M) | passed over: label EQUIVALENT |
| C | 86 | 1 | cl66 | k2 w17 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 87 | 1 | cl30 | k1 w16 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 88 | 1 | cl39 | s2 w05 | C-map | `(1 : ℝ)` -> `(2 : ℝ)` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 89 | 1 | cl39 | s2 w05 | C-map | `(1 : ℝ)` -> `(2 : ℝ)` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 90 | 2 | cl56 | s1 w01 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 91 | 3 | cl54 | k3 w05 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 92 | 3 | cl03 | k3 w09 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 93 | 3 | cl59 | s1 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 94 | 3 | cl61 | k2 w18 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 95 | 3 | cl12 | s1 w08 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 96 | 3 | cl12 | s1 w08 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 97 | 3 | cl12 | s1 w08 | C-map | `(101 / 100 : ℝ)` -> `(101 / 50 : ℝ)` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 98 | 3 | cl12 | s1 w08 | C-map | `(101 / 100 : ℝ)` -> `(101 / 50 : ℝ)` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 99 | 3 | cl12 | s1 w08 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 100 | 3 | cl60 | s1 w07 | C-map | `6` -> `3` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 101 | 3 | cl73 | k1 w14 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 102 | 3 | cl72 | k3 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 103 | 3 | cl72 | k3 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 104 | 3 | cl72 | k3 w02 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 105 | 3 | cl18 | k1 w04 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 106 | 3 | cl56 | s2 w07 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 107 | 3 | cl13 | s1 w10 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 108 | 3 | cl13 | s1 w10 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 109 | 3 | cl13 | s1 w10 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 110 | 3 | cl08 | k1 w08 | C-map | `2` -> `1` | OS-FALSE stronger (4M) | FALSE (4M) | passed over: label certified-FALSE (truth FALSE, outside S2) |
| C | 111 | 3 | cl31 | k1 w19 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 112 | 3 | cl15 | s2 w06 | C-map | `2` -> `1` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 113 | 3 | cl62 | k2 w10 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 114 | 3 | cl70 | k3 w15 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 115 | 3 | cl66 | k2 w17 | C-map | `(1 : ℝ) / 2` -> `((1 : ℝ) / (4 : ℝ))` | MISMATCH terms differ (4M) | TRUE (4M) | drawn: S2 |
| C | 116 | 3 | cl30 | k1 w16 | C-map | `2` -> `4` | MISMATCH terms differ (4M) | FALSE (4M) | passed over: certified-MISMATCH, truth FALSE (outside S2) |
| C | 117 | 3 | cl30 | k1 w16 | C-map | `4` -> `2` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| C | 118 | 4 | cl56 | s1 w01 | C-map | `(1 / 2 : ℝ)` -> `(1 / 4 : ℝ)` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 1 | 1 | cl05 | s1 w09 | D-open | `nu ≤ 1` -> `<` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 2 | 1 | cl10 | k1 w18 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 3 | 1 | cl57 | s1 w03 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 4 | 1 | cl11 | s2 w02 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 5 | 1 | cl04 | s1 w06 | D-open | `nu ≤ 1` -> `<` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 6 | 1 | cl56 | s2 w07 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 7 | 1 | cl72 | k3 w02 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 8 | 1 | cl73 | k1 w14 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 9 | 2 | cl57 | s2 w04 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 10 | 2 | cl56 | s1 w01 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 11 | 3 | cl05 | s1 w09 | D-open | `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 12 | 3 | cl10 | k1 w18 | D-open | `-1 ≤ nu` -> `<` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 13 | 3 | cl57 | s1 w03 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 14 | 3 | cl11 | s2 w02 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 15 | 3 | cl04 | s1 w06 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | TRUE (4M) | drawn: S2 |
| D | 16 | 3 | cl56 | s2 w07 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 17 | 3 | cl72 | k3 w02 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 18 | 3 | cl73 | k1 w14 | D-open | `nu ≤ 1` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 19 | 4 | cl57 | s2 w04 | D-open | `nu ≤ 1` -> `<` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| D | 20 | 4 | cl56 | s1 w01 | D-half | `1` -> `(1 / 2)` | MISMATCH weaker (4M) | UNKNOWN-exhausted (4M) | drawn: S2 |
| Q-b | 1 | 1 | cl09 | k3 w01 | Q-b | `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | FALSE (4M) | drawn: target (S3) |
| Q-b | 2 | 1 | cl06 | k2 w08 | Q-b | `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | FALSE (4M) | drawn: target (S3) |
| Q-b | 3 | 1 | cl03 | k3 w09 | Q-b | `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | FALSE (4M) | drawn: target (S3) |
| N | 1 | 1 | cl59 | s1 w02 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 2 | 1 | cl47 | k3 w04 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 3 | 1 | cl68 | k3 w17 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 4 | 1 | cl40 | k1 w05 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 5 | 1 | cl09 | k3 w01 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 6 | 1 | cl06 | k2 w08 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 7 | 1 | cl60 | s1 w07 | N-flip | `≤` -> `≥` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: target (S3) |
| N | 8 | 1 | cl03 | k3 w09 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 9 | 1 | cl66 | k2 w17 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 10 | 1 | cl62 | k2 w10 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 11 | 1 | cl54 | k3 w05 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | FALSE (4M) | drawn: target (S3) |
| N | 12 | 1 | cl70 | k3 w15 | N-flip | `≤` -> `≥` | MISMATCH terms differ (4M) | UNKNOWN-exhausted (4M) | drawn: target (S3) |
| N | 13 | 1 | cl61 | k2 w18 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | UNKNOWN-exhausted (4M) | drawn: target (S3) |
| N | 14 | 3 | cl60 | s1 w07 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | UNKNOWN-exhausted (4M) | drawn: target (S3) |
| N | 15 | 3 | cl70 | k3 w15 | N-drop-neg | `¬ (…)` -> `…` | MISMATCH polarity (4M) | UNKNOWN-exhausted (4M) | drawn: target (S3) |
| Q-a | 1 | 1 | cl11 | s2 w02 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | TRUE (4M) | drawn: target (anchor) |
| Q-a | 2 | 1 | cl10 | k1 w18 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | TRUE (4M) | drawn: target (anchor) |
| Q-a | 3 | 1 | cl04 | s1 w06 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | TRUE (4M) | drawn: target (anchor) |
| Q-a | 4 | 1 | cl05 | s1 w09 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | TRUE (4M) | drawn: target (anchor) |
| Q-a | 5 | 1 | cl72 | k3 w02 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M) | drawn: target (anchor) |
| Q-a | 6 | 1 | cl56 | s2 w07 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M) | drawn: target (anchor) |
| Q-a | 7 | 1 | cl73 | k1 w14 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M) | drawn: target (anchor) |
| Q-a | 8 | 1 | cl57 | s1 w03 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M) | drawn: target (anchor) |
| Q-a | 9 | 2 | cl56 | s1 w01 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M) | drawn: target (anchor) |
| Q-a | 10 | 2 | cl57 | s2 w04 | Q-a | `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | UNKNOWN-exhausted (4M) | drawn: target (anchor) |

Lean records of sites the draw did not reach: 2 (listed, not used): 9f5dec74f7c479ab, ddbf26372de20782

## 7. Amendment 2: closed bases, sites not reached, records after a closing site

A base is closed at the first site of its walk whose label call ended BatchFailed at leanrun's wall-clock guard at 8,000,000 heartbeats; that site is listed as usual (section 6), every later site of the base is `not reached: base closed after a label wall-clock timeout` (in `truth.json`, `not_reached`).

| atom | base | cluster | unit | closing site / sites | closing entry key | sites not reached |
|---|---|---|---|---:|---|---:|
| O | k1 w15 | cl28 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 1 / 212 | 085b599a3f267b98 | 211 |
| O | k1 w09 | cl14 | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 1 / 212 | 8e320eff4b93c1e5 | 211 |
| C | k1 w15 | cl28 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 1 / 16 | a80e692173edd6e4 | 15 |
| C | k1 w09 | cl14 | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 1 / 16 | fd5079c4f9f66dc2 | 15 |

Lean records made for sites after a closing site (5; kept, not used):

| kind | entry key | atom | base | site | closing site | seconds | outcome |
|---|---|---|---|---:|---:|---:|---|
| label-4M | 9f5dec74f7c479ab | O | k1 w15 | 2 | 1 | 1116.2 | BatchFailed at the wall-clock guard |
| label-4M | ddbf26372de20782 | O | k1 w09 | 2 | 1 | 1116.6 | BatchFailed at the wall-clock guard |
| label-8M | 9f5dec74f7c479ab | O | k1 w15 | 2 | 1 | 1120.4 | BatchFailed at the wall-clock guard |
| truth-4M | 9f5dec74f7c479ab | O | k1 w15 | 2 | 1 | 703.1 | 7 obligations |
| truth-4M | ddbf26372de20782 | O | k1 w09 | 2 | 1 | 1026.0 | 7 obligations |

## 8. Run meta of the records

| field | value | records |
|---|---|---:|
| harness tree | 4258cad3fc5a7dc751b6820d8dbd08e9705f4121 | 427 |
| `lean --version` | Lean (version 4.30.0-rc1, x86_64-unknown-linux-gnu, toolchain build 714601baf118066cbf3f282361339c6d06665b2a, Release) | 427 |
| lean-toolchain | leanprover/lean4:v4.30.0-rc1 | 427 |
| local changes under physverify/ lean/ harness/ at the run start | 0 | 427 |
| clean-tree line | git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- physverify lean research/next-paper/seeded-referee/harness: clean (exit 0) | 415 |
| clean-tree line | git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- physverify lean research/next-paper/seeded-referee/harness: differs (exit 1): physverify/spec/__init__.py, physverify/spec/__main__.py, physverify/spec/plain.py | 12 |
| --jobs | 2 | 427 |
| work-branch HEAD | 4 distinct (recorded as data in `lean/*.json`; the merge rebases them, so this page does not print them) | 295 / 108 / 12 / 12 |

## 9. Records set aside

9 records that a run wrote when Lean did not start (Lean environment failures recorded as results, not outcomes of Lean on the plant), moved out of the run cache before the run resumed and kept in `lean/set-aside/<kind>/`. The draw does not read them. Last column: whether `lean/<kind>.json` holds a record of the same call made later.

| kind | entry key | start | seconds | batch failure | same call in the draw's records |
|---|---|---|---:|---|---|
| label-4M | 9f5dec74f7c479ab | 2026-12-16T20:34:42Z | 1.9 | Lean did not reach elab_u000 (no error of its own, no axiom report) | yes (2026-12-16T20:40:51Z) |
| label-4M | ddbf26372de20782 | 2026-12-16T20:34:44Z | 2.0 | Lean did not reach elab_u000 (no error of its own, no axiom report) | yes (2026-12-16T20:52:34Z) |
| label-8M | a80e692173edd6e4 | 2026-12-16T20:34:45Z | 1.9 | Lean did not reach elab_u000 (no error of its own, no axiom report) | yes (2026-12-16T21:11:10Z) |
| label-8M | fd5079c4f9f66dc2 | 2026-12-16T20:34:46Z | 1.8 | Lean did not reach elab_u000 (no error of its own, no axiom report) | yes (2026-12-16T21:16:33Z) |
| truth-4M | 9f5dec74f7c479ab | 2026-12-16T20:34:42Z | 1.4 | Lean did not reach t9f5dec74f7c479ab_n1 (no error of its own, no axiom report) | yes (2026-12-16T20:40:51Z) |
| truth-4M | ddbf26372de20782 | 2026-12-16T20:34:44Z | 1.3 | Lean did not reach tddbf26372de20782_n1 (no error of its own, no axiom report) | yes (2026-12-16T20:59:27Z) |
| truth-8M | 9f5dec74f7c479ab | 2026-12-16T20:34:47Z | 1.5 | Lean did not reach t9f5dec74f7c479ab_n1 (no error of its own, no axiom report) | no |
| truth-8M | ddbf26372de20782 | 2026-12-16T20:34:49Z | 1.5 | Lean did not reach tddbf26372de20782_n1 (no error of its own, no axiom report) | no |
| truth-8M | fd5079c4f9f66dc2 | 2026-12-16T20:34:47Z | 1.5 | Lean did not reach tfd5079c4f9f66dc2_n1 (no error of its own, no axiom report) | yes (2026-12-16T21:29:50Z) |
