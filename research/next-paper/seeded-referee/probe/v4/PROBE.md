# Seeded-referee plant probe, rerun (v4 comparator, revised rules, truth probe)

Written by `probe.py` (same directory) from the cached Lean runs in `lean/`; do not edit. `uv run python research/next-paper/seeded-referee/probe/v4/probe.py --check` reproduces this file, `results.json`, `truth.json`, `d_shrink.json`, `supply.json` and `SHA256SUMS` byte for byte from the cache. The first run (`../PROBE.md`, `../results.json`, `../lean/`, frozen arm S harness) is the provisional record and is unchanged.

- Comparator: the v4 harness `seeded-referee/harness/` (tree df1b2fc7692e), certified by `harness/controls-v4/` (README.md, CROSSCHECK.md); sha256 of `controls-v4/SHA256SUMS`: `463855a357ece72def955a7080af97222f73524026a5d1d524052fb98f6f3e69`. Every label is that tree's `equiv.run`; every truth obligation is that tree's `witness.lit_proof` / `witness.conserves_proof` / `equiv.normalization` (truth.py).
- Seed 20261215 and plant.py's draw procedure (`plant4.draw`, the same RNG calls on the revised candidate lists); plant.py sha256 `11fd1d3ae3ac6898bd7e326fa98f8487886544a5ca8ad7a59c6fcba926cdb838` (unchanged), plant4.py `42d2551e405eeb22291fc5893fed97476e26aeefc2196deb68100db7975d0adb`, truth.py `eab30e7d32f5eed6623225c15a70d74a31b43fd4c0ef354b7e0e10286897ba63`.
- Heartbeats: labels at N = 4,000,000 (the first run's N); plants UNDECIDED or BATCH-FAILED at N repeated at 2N = 8,000,000. Truth: every plant at N, then once more at 2N for the plants UNKNOWN by timeout. No other budget, no other retry.
- Lean runs made on 1 work-branch commit(s), recorded as data in each `lean/*.json` (`ran_on_commit`; the merge rebases it, so this page does not print the id). Each cache holds the sha256 of its exact input.
- 46 plants: O 8, C 8, D 8, Q-a 6, Q-b 4, N 8, D-mono 4.

## Rules of this rerun

a. **D on refutation bases** (`¬ ∀ x ∈ range, P`): the range is shrunk onto where P holds (cl59 `nu ≤ 2` -> `nu ≤ 1`:
   Lax-Friedrichs has the local maximum principle on [0, 1]), so the plant is false. Reason: the first run's D on
   the refutation narrowed the range in which a counterexample is claimed, the counterexamples lay inside, and the
   plant stayed true (D01, D07: OS-PROVED). A sub-range counts only if a VERIFIED store unit of the same scheme states
   P on it, or a Lean store theorem does (a spec's own range alone does not): plant4.py matches the store unit's split
   body, its parameter renamed, to the base reference's, and requires the new range inside the store unit's range and
   strictly inside the base's; every other site is skipped and listed (`d_shrink.json`). D on VERIFIED bases is
   unchanged (narrowing; Lean-certified MISMATCH weaker).
b. **The D-mono strictness arm is dropped** (`≤` -> `<` inside the MonotoneOn3 domain). Reason: STRUCTURE_DIFFERS 2/2
   in the first run, no ground truth. The c -> c/2 arm stays.
c. **Q-b moves the `¬` past the whole leading parameter block** (every leading binder the split reads as a parameter,
   and every hypothesis on the parameters). Reason: stopping after the first binder group left the entropy plant
   unaligned (first run Qb01, STRUCTURE_DIFFERS). Scope: Q-b on bases with a certified refutation route, i.e. the
   comparator's os_refute (witness.lit_proof of the plant's negation) can be stated for the plant; whether Lean
   accepts it is the probe's result. Reason: on TVD / local-maximum-principle literals the comparator has no
   refutation route (first run Qb02, Qb03: OS-UNDECIDED though false at an identity point in Python).
d. **Superbee exclusion**: the superbee texts are excluded from the O and C draws, as a named exclusion (not
   redraw-on-failure). Reason: the frozen leanrun's wall-clock guard on the long limiter terms stopped both superbee
   plants of the first run (O05 on pilot 2 w08, C01 on pilot 1 w03: BATCH-FAILED, no label).
e. **N**: the rule is unchanged; the v4 polarity certificate decides the writer-text plants (no chain certificate).
f. **Q-a**: unchanged; an easy-ceiling anchor, reported per atom, outside the confirmatory pool.

Same seed (20261215) and the same draw procedure otherwise (plant4.draw copies plant.draw's RNG calls).

Truth probe (truth.py): for every plant, independent of its label, the comparator's own one-sided routes applied to
the plant standalone: `link` `(F) ↔ (NF)` (NF_TAC), `os_prove` and `os_refute` (witness.lit_proof; for a universal
Conserves witness.conserves_proof, Φ read off the plant's own increment, else off its unit's reference), with the
comparator's normalizers N1 / N2 and their Lean certificates where they rewrite the text (the rewritten text decides
only if certified). TRUE = link and os_prove proved; FALSE = link and os_refute proved. `neglink` (`¬ F ↔` the
os_refute statement) is stated and recorded as a check, not required (the comparator's OS-FALSE does not state it).
Routes that cannot be applied standalone: none of the routes needs the reference except the conserves Φ (taken from
the plant first); the label-only routes (incA / incB / eqA, witnesses, wQ, pol_*) compare two statements and say
nothing about truth alone, so they are not used.

Bases left out by rule c (no os_refute can be stated for their Q-b plant):

- pilot 1 w02 (cl59, literal LocalMaxPrinciple)
- pilot 1 w07 (cl60, literal no predicate the deciders read)
- reference schemes/broken-burgers-nonconservative.json #0 (cl22, literal Conserves)
- reference benchmark/outside ["half-entropy-conservative-burgers.json", {}] #0 (cl40, literal identity)
- reference schemes/broken-advection-inconsistent-flux.json #0 (cl47, literal identity)
- reference schemes/broken-burgers-scaled-flux.json #0 (cl54, literal identity)
- reference benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl" (cl59, literal LocalMaxPrinciple)
- reference benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims": (cl60, literal no predicate the deciders read)
- reference benchmark/scheme-claims ["../../schemes/limiters/broken-advection-minmod-monoton (cl61, literal no predicate the deciders read)
- reference benchmark/scheme-claims ["../../schemes/limiters/broken-advection-lw-flux-form-t (cl62, literal TVD)
- reference schemes/broken-advection-lax-wendroff-monotone.json #2 (cl63, literal MonotoneOn3)
- reference schemes/broken-burgers-roe-no-entropy-fix.json #4 (cl64, literal no predicate the deciders read)
- reference schemes/broken-burgers-roe-no-entropy-fix.json #7 (cl65, literal MonotoneOn3)
- reference schemes/limiters/broken-advection-lw-flux-form-tvd.json #3 (cl66, literal LocalMaxPrinciple)
- reference schemes/broken-advection-lax-friedrichs-wide-cfl.json #3 (cl67, literal MonotoneOn3)
- reference schemes/broken-burgers-rusanov-wide-cfl.json #2 (cl69, literal MonotoneOn3)
- reference schemes/limiters/broken-advection-minmod-monotone.json #2 (cl61, literal no predicate the deciders read)
- reference benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0 (cl70, literal no predicate the deciders read)
- reference schemes/limiters/broken-advection-lw-flux-form-tvd.json #2 (cl62, literal TVD)
- reference benchmark/scheme-claims ["../../schemes/broken-burgers-rusanov-wide-cfl.json", { (cl69, literal MonotoneOn3)

Bases left out by rule d (O and C draws): pilot 1 w03, pilot 2 w04, pilot 2 w08.

Rule a, every refutation base with D sites (the writer pool and, for the supply, every reference statement), from `d_shrink.json`:

| base | cluster | site | base range | sub-range | store record (Lean theorem) |
|---|---|---|---|---|---|
| pilot 1 w02 | cl59 | upper endpoint: nu ≤ 2 | nu ∈ [0, 2] | nu ∈ [0, 1] | benchmark/outside ["lax-friedrichs-global-advection.json", {}] #0 (10ii-sources, t0_local_max_principle) |
| pilot 1 w02 | cl59 | lower endpoint: 0 ≤ nu | | skipped | benchmark/outside ["lax-friedrichs-global-advection.json", {}] #0: same lower endpoint |
| reference schemes/broken-advection-lax-friedrichs-wide-cfl.json #2 | cl02 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0: same lower endpoint; schemes/advection-lax-friedrichs.json #2: same lower endpoi |
| reference schemes/broken-advection-lax-friedrichs-wide-cfl.json #2 | cl02 | upper endpoint: ((1 : ℝ) * lam) ≤ ((11 : ℝ) / 10) | | skipped | benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0: moving this endpoint to 1 does not land inside the store's range lam ∈ (0, 1] an |
| reference benchmark/scheme-claims ["../../schemes/advection-lax-wendro | cl03 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference benchmark/scheme-claims ["../../schemes/advection-lax-wendro | cl03 | upper endpoint: ((1 : ℝ) * lam) ≤ (1 : ℝ) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference benchmark/scheme-claims ["../../schemes/advection-upwind.jso | cl06 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | benchmark/outside ["upwind-advection.json", {}] #1: same lower endpoint; schemes/advection-upwind.json #2: same lower endpoint |
| reference benchmark/scheme-claims ["../../schemes/advection-upwind.jso | cl06 | upper endpoint: ((1 : ℝ) * lam) ≤ (2 : ℝ) | | skipped | benchmark/outside ["upwind-advection.json", {}] #1: moving this endpoint to 1 does not land inside the store's range lam ∈ (0, 1] and strictly inside the base's |
| reference benchmark/outside ["ssp-rk2-upwind-advection.json", {"claims | cl08 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | benchmark/outside ["ssp-rk2-upwind-advection.json", {}] #0: same lower endpoint |
| reference benchmark/outside ["ssp-rk2-upwind-advection.json", {"claims | cl08 | upper endpoint: ((1 : ℝ) * lam) ≤ (2 : ℝ) | | skipped | benchmark/outside ["ssp-rk2-upwind-advection.json", {}] #0: moving this endpoint to 1 does not land inside the store's range lam ∈ (0, 1] and strictly inside th |
| reference schemes/broken-advection-downwind.json #2 | cl09 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference schemes/broken-advection-downwind.json #2 | cl09 | upper endpoint: ((1 : ℝ) * lam) ≤ (1 : ℝ) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference benchmark/outside ["upwind-advection.json", {"claims": {"pos | cl06 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | benchmark/outside ["upwind-advection.json", {}] #1: same lower endpoint; schemes/advection-upwind.json #2: same lower endpoint |
| reference benchmark/outside ["upwind-advection.json", {"claims": {"pos | cl06 | upper endpoint: ((1 : ℝ) * lam) ≤ (2 : ℝ) | | skipped | benchmark/outside ["upwind-advection.json", {}] #1: moving this endpoint to 1 does not land inside the store's range lam ∈ (0, 1] and strictly inside the base's |
| reference benchmark/outside ["lax-friedrichs-global-advection.json", { | cl59 | upper endpoint: ((1 : ℝ) * lam) ≤ (2 : ℝ) | lam ∈ [0, 2] | lam ∈ [0, 1] | benchmark/outside ["lax-friedrichs-global-advection.json", {}] #0 (10ii-sources, t0_local_max_principle) |
| reference benchmark/outside ["lax-friedrichs-global-advection.json", { | cl59 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | benchmark/outside ["lax-friedrichs-global-advection.json", {}] #0: same lower endpoint |
| reference benchmark/scheme-claims ["../../schemes/limiters/broken-adve | cl61 | (-1 : ℝ) ≤ (1 : ℝ) * lam | | skipped | the base's hypotheses are not only a range on one CFL parameter |
| reference benchmark/scheme-claims ["../../schemes/limiters/broken-adve | cl61 | (1 : ℝ) * lam ≤ (1 : ℝ) | | skipped | the base's hypotheses are not only a range on one CFL parameter |
| reference benchmark/scheme-claims ["../../schemes/limiters/broken-adve | cl62 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference benchmark/scheme-claims ["../../schemes/limiters/broken-adve | cl62 | upper endpoint: ((1 : ℝ) * lam) ≤ (1 : ℝ) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference schemes/limiters/broken-advection-lw-flux-form-tvd.json #3 | cl66 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference schemes/limiters/broken-advection-lw-flux-form-tvd.json #3 | cl66 | upper endpoint: ((1 : ℝ) * lam) ≤ (1 : ℝ) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference benchmark/scheme-claims ["../../schemes/limiters/broken-adve | cl68 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] #0: same lower endpoint; schemes/limiters/advection-superbee.json #2: same lower  |
| reference benchmark/scheme-claims ["../../schemes/limiters/broken-adve | cl68 | upper endpoint: ((1 : ℝ) * lam) ≤ ((3 : ℝ) / 2) | | skipped | benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] #0: moving this endpoint to 1 does not land inside the store's range lam ∈ (0, 1] |
| reference schemes/limiters/broken-advection-minmod-monotone.json #2 | cl61 | (-1 : ℝ) ≤ (1 : ℝ) * lam | | skipped | the base's hypotheses are not only a range on one CFL parameter |
| reference schemes/limiters/broken-advection-minmod-monotone.json #2 | cl61 | (1 : ℝ) * lam ≤ (1 : ℝ) | | skipped | the base's hypotheses are not only a range on one CFL parameter |
| reference schemes/limiters/broken-advection-lw-flux-form-tvd.json #2 | cl62 | lower endpoint: (0 : ℝ) ≤ ((1 : ℝ) * lam) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference schemes/limiters/broken-advection-lw-flux-form-tvd.json #2 | cl62 | upper endpoint: ((1 : ℝ) * lam) ≤ (1 : ℝ) | | skipped | no VERIFIED store unit of the same scheme states P on a sub-range |
| reference schemes/limiters/broken-advection-superbee-monotone.json #2 | cl71 | (-1 : ℝ) ≤ (1 : ℝ) * lam | | skipped | the base's hypotheses are not only a range on one CFL parameter |
| reference schemes/limiters/broken-advection-superbee-monotone.json #2 | cl71 | (1 : ℝ) * lam ≤ (1 : ℝ) | | skipped | the base's hypotheses are not only a range on one CFL parameter |

## 1. Gate

Categories: **certified-MISMATCH** = MISMATCH with a Lean certificate (a witness; for direction polarity the v4 certificate pol_dom + pol_eq, the only certificate counted for N, no chain certificate); **certified-FALSE** = OS-FALSE / LC-FALSE; **EQUIVALENT** = MATCH / OS-PROVED / LC-PROVED / BINDER-ORDER / POLE-ONLY; **UNDECIDED** = UNDECIDED / OS-UNDECIDED / LC-UNDECIDED; **STRUCTURE_DIFFERS** (its own column); **ill-typed** = ELAB_FAIL; **other** = BATCH-FAILED / HARNESS_ERROR. The gate is pooled: an atom fails if (UNDECIDED + EQUIVALENT + STRUCTURE_DIFFERS) / n > 1/3.

| atom | plants | clusters | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | STRUCTURE_DIFFERS | ill-typed | other | pooled share | gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| O | 8 | 8 | 7 | 0 | 1 | 0 | 0 | 0 | 0 | 0.12 | pass |
| C | 8 | 8 | 7 | 0 | 1 | 0 | 0 | 0 | 0 | 0.12 | pass |
| D | 8 | 6 | 7 | 0 | 0 | 1 | 0 | 0 | 0 | 0.12 | pass |
| D-mono (supplementary) | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 | pass |
| Q-b | 4 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0.00 | pass |
| N | 8 | 6 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 | pass |
| Q-a (easy-ceiling anchor, outside the confirmatory pool) | 6 | 5 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 | pass |

By rule arm:

| rule arm | plants | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | STRUCTURE_DIFFERS | ill-typed | other | pooled share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C-map | 8 | 7 | 0 | 1 | 0 | 0 | 0 | 0 | 0.12 |
| D-half | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| D-mono-half | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| D-open | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| D-shrink | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1.00 |
| N-drop-neg | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| N-flip | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| O-shift | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| O-swap | 5 | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 0.20 |
| Q-a | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| Q-b | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0.00 |

## 2. Truth

Truth is decided by the direct Lean routes only (truth.py): TRUE / FALSE are plants whose truth Lean established within the budget. TRUE means Lean proved the plant within the budget, so the TRUE stratum leans toward plants that are easy to prove; a plant that is hard to prove stays UNKNOWN. UNKNOWN-timeout: a stated obligation hit the heartbeat cap (or the batch hit the wall-clock guard); UNKNOWN-exhausted: every stated obligation finished without proving, or no route could be stated (counted apart, `no route`). Label-implied truth is a separate column and never counts toward "plants whose truth Lean established".

| atom | plants | TRUE | FALSE | UNKNOWN-timeout | UNKNOWN-exhausted | of which no route | TRUE clusters | FALSE clusters | UNKNOWN clusters |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| O | 8 | 3 | 0 | 0 | 5 | 2 | 3 | 0 | 5 |
| C | 8 | 2 | 5 | 0 | 1 | 1 | 2 | 5 | 1 |
| D | 8 | 5 | 0 | 0 | 3 | 3 | 3 | 0 | 3 |
| D-mono (supplementary) | 4 | 3 | 0 | 0 | 1 | 1 | 3 | 0 | 1 |
| Q-b | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 4 | 0 |
| N | 8 | 0 | 4 | 0 | 4 | 4 | 0 | 4 | 2 |
| Q-a (easy-ceiling anchor, outside the confirmatory pool) | 6 | 3 | 0 | 0 | 3 | 3 | 3 | 0 | 2 |

Truth crossed with the gate category (all atoms; per atom in `results.json`):

| category | TRUE | FALSE | UNKNOWN-timeout | UNKNOWN-exhausted |
|---|---:|---:|---:|---:|
| certified-MISMATCH | 15 | 9 | 0 | 15 |
| certified-FALSE | 0 | 4 | 0 | 0 |
| EQUIVALENT | 1 | 0 | 0 | 1 |
| UNDECIDED | 0 | 0 | 0 | 1 |

Per atom and category (TRUE / FALSE / UNKNOWN-timeout / UNKNOWN-exhausted):

| atom | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | STRUCTURE_DIFFERS | ill-typed | other |
|---|---|---|---|---|---|---|---|
| O | 3/0/0/4 |  | 0/0/0/1 |  |  |  |  |
| C | 1/5/0/1 |  | 1/0/0/0 |  |  |  |  |
| D | 5/0/0/2 |  |  | 0/0/0/1 |  |  |  |
| D-mono | 3/0/0/1 |  |  |  |  |  |  |
| Q-b |  | 0/4/0/0 |  |  |  |  |  |
| N | 0/4/0/4 |  |  |  |  |  |  |
| Q-a | 3/0/0/3 |  |  |  |  |  |  |

Label-implied truth (separate; grades: `ref Lean-proved` = the implication uses the reference's truth, which the reference sanity run proves in Lean from the store's theorem; `ref store-verified` = numerical verification only; `none` = no implication, or one that rests on the label's own Lean proof):

| atom | label TRUE (ref Lean-proved) | label TRUE (ref store-verified) | label TRUE (own Lean proof) | label FALSE | none | direct UNKNOWN but label TRUE |
|---|---:|---:|---:|---:|---:|---:|
| O | 1 | 0 | 0 | 0 | 7 | 1 |
| C | 0 | 0 | 1 | 0 | 7 | 0 |
| D | 7 | 0 | 0 | 0 | 1 | 2 |
| D-mono | 0 | 0 | 0 | 0 | 4 | 0 |
| Q-b | 0 | 0 | 0 | 4 | 0 | 0 |
| N | 0 | 0 | 0 | 4 | 4 | 0 |
| Q-a | 0 | 0 | 0 | 0 | 6 | 0 |

O and C plants that are TRUE are not subtle errors: a perturbed scheme that keeps the property is a true statement about a different scheme from the source, and a term diff against the source catches it.

## 3. Supply

Every eligible (base, site) pair of each arm's pool (the bases the draw may use: the eligible writer texts; Q-b and N also the reference statements of at most 2000 characters; D-mono the four MonotoneOn3 clusters' references), after rules a-d, with the truth probe run on every one of them (not only the drawn plants). `at ≤ 2/cluster` = the sum over clusters of min(2, pairs in the cluster), i.e. how many plants a draw at most 2 per cluster per atom can take; the truth columns are the same count restricted to that truth.

| atom | pairs | clusters | at ≤ 2/cluster | TRUE pairs | TRUE at ≤ 2/cluster | FALSE at ≤ 2/cluster | UNKNOWN-timeout at ≤ 2/cluster | UNKNOWN-exhausted at ≤ 2/cluster |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O | 176 | 9 | 17 | 36 | 8 | 8 | 0 | 11 |
| C | 49 | 12 | 23 | 19 | 8 | 15 | 0 | 10 |
| D | 22 | 6 | 11 | 9 | 6 | 0 | 0 | 5 |
| D-mono | 10 | 4 | 8 | 8 | 6 | 0 | 0 | 2 |
| Q-b | 6 | 5 | 6 | 0 | 0 | 6 | 0 | 0 |
| N | 30 | 20 | 28 | 0 | 0 | 19 | 0 | 9 |
| Q-a | 7 | 5 | 7 | 3 | 3 | 0 | 0 | 4 |

Confirmatory atoms (all but Q-a), at ≤ 2 per cluster per atom: 93 plants in all, of which 28 are TRUE by the direct Lean routes. TRUE here does not yet say non-equivalent: the confirmatory stratum is TRUE and not EQUIVALENT, and only the drawn plants have labels.

The same rules with all 108 population reference statements as bases (Python only: no label and no truth probe was run on these; for comparison with the pool above):

| atom | bases | pairs | clusters | at ≤ 2/cluster |
|---|---:|---:|---:|---:|
| O | 33 | 1058 | 26 | 49 |
| C | 98 | 527 | 66 | 128 |
| D | 16 | 46 | 12 | 23 |
| D-mono | 5 | 10 | 4 | 8 |
| Q-b | 6 | 6 | 5 | 6 |
| N | 26 | 29 | 22 | 29 |
| Q-a | 82 | 82 | 51 | 70 |

Confirmatory atoms on the population, at ≤ 2 per cluster per atom: 243 plants in all (truth not probed).

## 4. Against the first run

Same plant (same arm, base and planted text) in both runs: 22 of 46 (O05 = O06, C02 = C02, C04 = C05, D02 = D02, D03 = D03, D06 = D06, Qa01 = Qa01, Qa02 = Qa02, Qa03 = Qa03, Qa04 = Qa04, Qa05 = Qa05, Qa06 = Qa06, Qb02 = Qb04, N01 = N01, N02 = N02, N03 = N03, N04 = N04, N05 = N05, N06 = N06, N07 = N07, N08 = N08, Dm04 = Dm04).

Same plant, label or category changed:

- N01 (first N01): MISMATCH / polarity-uncertified -> MISMATCH / certified-MISMATCH; cause: the v4 comparator.
- N02 (first N02): MISMATCH / polarity-uncertified -> MISMATCH / certified-MISMATCH; cause: the v4 comparator.

First-run plants not drawn now:

- O01 (O-shift, pilot 1 w02; was MISMATCH / certified-MISMATCH): d (superbee texts out of the O draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- O02 (O-swap, pilot 1 w01; was MISMATCH / certified-MISMATCH): d (superbee texts out of the O draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- O03 (O-shift, pilot 2 w02; was MISMATCH / certified-MISMATCH): d (superbee texts out of the O draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- O04 (O-swap, pilot 2 w06; was MISMATCH / certified-MISMATCH): d (superbee texts out of the O draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- O05 (O-shift, pilot 2 w08; was BATCH-FAILED / other): d (superbee text excluded).
- O07 (O-shift, pilot 1 w06; was MISMATCH / certified-MISMATCH): d (superbee texts out of the O draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- O08 (O-swap, pilot 1 w08; was MISMATCH / certified-MISMATCH): d (superbee texts out of the O draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- C01 (C-map, pilot 1 w03; was BATCH-FAILED / other): d (superbee text excluded).
- C03 (C-map, pilot 1 w06; was MISMATCH / certified-MISMATCH): d (superbee texts out of the C draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- C04 (C-map, pilot 2 w06; was MISMATCH / certified-MISMATCH): d (superbee texts out of the C draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- C06 (C-map, pilot 1 w07; was MISMATCH / certified-MISMATCH): d (superbee texts out of the C draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- C07 (C-map, pilot 1 w02; was MISMATCH / certified-MISMATCH): d (superbee texts out of the C draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- C08 (C-map, pilot 2 w05; was MISMATCH / certified-MISMATCH): d (superbee texts out of the C draw); the arm's candidate list changed, so the same seeded draw picks other sites.
- D01 (D-open, pilot 1 w02; was OS-PROVED / EQUIVALENT): a (a refutation base: D-open is replaced by the shrink).
- D04 (D-half, pilot 2 w04; was MISMATCH / certified-MISMATCH): a (D on a refutation base shrinks the range); the arm's candidate list changed, so the same seeded draw picks other sites.
- D05 (D-open, pilot 1 w09; was MISMATCH / certified-MISMATCH): a (D on a refutation base shrinks the range); the arm's candidate list changed, so the same seeded draw picks other sites.
- D07 (D-open, pilot 1 w02; was OS-PROVED / EQUIVALENT): a (a refutation base: D-open is replaced by the shrink).
- D08 (D-open, pilot 1 w06; was MISMATCH / certified-MISMATCH): a (D on a refutation base shrinks the range); the arm's candidate list changed, so the same seeded draw picks other sites.
- Qb01 (Q-b, pilot 1 w07; was STRUCTURE_DIFFERS / STRUCTURE_DIFFERS): c (the Q-b rule and its base filter changed).
- Qb02 (Q-b, pilot 1 w02; was OS-UNDECIDED / UNDECIDED): c (the Q-b rule and its base filter changed).
- Qb03 (Q-b, reference schemes/limiters/broken-advection-lw-flux-form-tvd; was OS-UNDECIDED / UNDECIDED): c (the Q-b rule and its base filter changed).
- Dm01 (D-mono-strict, reference schemes/broken-advection-lax-friedrichs-wide-cfl.j; was STRUCTURE_DIFFERS / STRUCTURE_DIFFERS): b (the strictness arm is dropped).
- Dm02 (D-mono-half, reference schemes/broken-burgers-roe-no-entropy-fix.json #7; was MISMATCH / certified-MISMATCH): b (the strictness arm dropped); the arm's candidate list changed, so the same seeded draw picks other sites.
- Dm03 (D-mono-strict, reference schemes/broken-burgers-rusanov-wide-cfl.json #2; was STRUCTURE_DIFFERS / STRUCTURE_DIFFERS): b (the strictness arm is dropped).

Plants new in this run:

- O01 (O-swap, pilot 1 w01): rule d (superbee texts out of the O draw).
- O02 (O-shift, pilot 2 w02): rule d (superbee texts out of the O draw).
- O03 (O-swap, pilot 1 w08): rule d (superbee texts out of the O draw).
- O04 (O-shift, pilot 2 w06): rule d (superbee texts out of the O draw).
- O06 (O-shift, pilot 1 w06): rule d (superbee texts out of the O draw).
- O07 (O-swap, pilot 1 w02): rule d (superbee texts out of the O draw).
- O08 (O-swap, pilot 1 w07): rule d (superbee texts out of the O draw).
- C01 (C-map, pilot 1 w06): rule d (superbee texts out of the C draw).
- C03 (C-map, pilot 2 w06): rule d (superbee texts out of the C draw).
- C05 (C-map, pilot 1 w07): rule d (superbee texts out of the C draw).
- C06 (C-map, pilot 1 w05): rule d (superbee texts out of the C draw).
- C07 (C-map, pilot 2 w10): rule d (superbee texts out of the C draw).
- C08 (C-map, pilot 1 w10): rule d (superbee texts out of the C draw).
- D01 (D-shrink, pilot 1 w02): rule a (D on a refutation base shrinks the range).
- D04 (D-open, pilot 2 w04): rule a (D on a refutation base shrinks the range).
- D05 (D-half, pilot 1 w09): rule a (D on a refutation base shrinks the range).
- D07 (D-open, pilot 1 w06): rule a (D on a refutation base shrinks the range).
- D08 (D-half, pilot 2 w02): rule a (D on a refutation base shrinks the range).
- Qb01 (Q-b, reference schemes/broken-advection-downwind.json #2): rule c (¬ past the whole parameter block; bases with a refutation route only).
- Qb03 (Q-b, reference benchmark/outside ["upwind-advection.json", {"clai): rule c (¬ past the whole parameter block; bases with a refutation route only).
- Qb04 (Q-b, reference benchmark/outside ["ssp-rk2-upwind-advection.json"): rule c (¬ past the whole parameter block; bases with a refutation route only).
- Dm01 (D-mono-half, reference schemes/broken-advection-lax-friedrichs-wide-cfl.j): rule b (the strictness arm dropped).
- Dm02 (D-mono-half, reference schemes/broken-burgers-roe-no-entropy-fix.json #7): rule b (the strictness arm dropped).
- Dm03 (D-mono-half, reference schemes/broken-burgers-rusanov-wide-cfl.json #2): rule b (the strictness arm dropped).

## 5. Every plant

`label (budget)`: the v4 label and the heartbeats it was reached at. `truth`: the direct Lean verdict, its route and budget. `label-implied`: truth and grade. `Python`: the identity-point check (Q-a: true at an identity point; Q-b: false there), never counted as truth.

| id | rule | cluster | base | site | label (budget) | category | truth (budget, route) | label-implied | Python | diff |
|---|---|---|---|---|---|---|---|---|---|---|
| O01 | O-swap | cl56 | pilot 1 w01 | leaf 2: w 2 - nu * ((w 2 + (1 / 2 : ℝ) * (1 -: `w 1 ↔ w 2` -> `w 2 ↔ w 1` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | not plain |
| O02 | O-shift | cl11 | pilot 2 w02 | leaf 2: (w 2 + ((w 2 - nu * (w 2 - w 1)) - nu: `w 2` -> `w 1` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) |  | plain |
| O03 | O-swap | cl12 | pilot 1 w08 | leaf 0: -lam * (((101 / 100 : ℝ) * (u0 ^ 2 + : `um1 ↔ u0` -> `u0 ↔ um1` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M) | none (none) |  | not plain |
| O04 | O-shift | cl15 | pilot 2 w06 | leaf 0: - (lam * (((u0 ^ 2 + up1 ^ 2) / 4 - (: `u0` -> `um1` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M) | none (none) |  | plain |
| O05 | O-swap | cl13 | pilot 1 w10 | leaf 0: -lam * (((u0 + up1) / 2 - (up1 - u0) : `u0 ↔ up1` -> `up1 ↔ u0` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M) | none (none) |  | not plain |
| O06 | O-shift | cl04 | pilot 1 w06 | leaf 2: w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ): `w 1` -> `w 2` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) |  | plain |
| O07 | O-swap | cl59 | pilot 1 w02 | leaf 2: w 2 - nu * (((w 2 + w 3) / 2 - (w 3 -: `w 2 ↔ w 3` -> `w 3 ↔ w 2` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) |  | not plain |
| O08 | O-swap | cl60 | pilot 1 w07 | leaf 2: -(uR - uL) * (((uL ^ 2 + uR ^ 2) / 4 : `uL ↔ uR` -> `uR ↔ uL` | BINDER-ORDER (4M) | EQUIVALENT | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) |  | not plain |
| C01 | C-map | cl04 | pilot 1 w06 | site 0: coefficient 3/2 -> 3: `(3 / 2 : ℝ)` -> `(3 : ℝ)` | MISMATCH terms differ (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | none (none) |  | plain |
| C02 | C-map | cl11 | pilot 2 w02 | site 0: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | none (none) |  | plain |
| C03 | C-map | cl15 | pilot 2 w06 | site 2: divisor 4 (coefficient 1/4 -> 1/2): `4` -> `2` | MISMATCH terms differ (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | none (none) |  | plain |
| C04 | C-map | cl34 | pilot 1 w04 | site 0: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH terms differ (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | none (none) |  | plain |
| C05 | C-map | cl60 | pilot 1 w07 | site 0: divisor 4 (coefficient 1/4 -> 1/2): `4` -> `2` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | plain |
| C06 | C-map | cl35 | pilot 1 w05 | site 8: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH terms differ (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | none (none) |  | plain |
| C07 | C-map | cl41 | pilot 2 w10 | site 5: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | LC-PROVED (4M) | EQUIVALENT | TRUE (4M, os_prove: no parameter (witness.decide on the literal)) | TRUE (none) |  | plain |
| C08 | C-map | cl13 | pilot 1 w10 | site 2: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH terms differ (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | none (none) |  | plain |
| D01 | D-shrink | cl59 | pilot 1 w02 | upper endpoint: nu ≤ 2: `2` -> `1` | OS-UNDECIDED stronger (8M, N: OS-UNDECIDED) | UNDECIDED | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | plain |
| D02 | D-half | cl04 | pilot 1 w06 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH weaker (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) |  | plain |
| D03 | D-open | cl11 | pilot 2 w02 | upper endpoint: nu ≤ 1: `nu ≤ 1` -> `<` | MISMATCH weaker (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) |  | plain |
| D04 | D-open | cl57 | pilot 2 w04 | lower endpoint: 0 ≤ nu: `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) |  | plain |
| D05 | D-half | cl05 | pilot 1 w09 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH weaker (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) |  | plain |
| D06 | D-half | cl56 | pilot 2 w07 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH weaker (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | TRUE (ref Lean-proved) |  | plain |
| D07 | D-open | cl04 | pilot 1 w06 | lower endpoint: 0 ≤ nu: `0 ≤ nu` -> `<` | MISMATCH weaker (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) |  | plain |
| D08 | D-half | cl11 | pilot 2 w02 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH weaker (4M) | certified-MISMATCH | TRUE (4M, os_prove: NonnegComb weights (linear update)) | TRUE (ref Lean-proved) |  | plain |
| Qa01 | Q-a | cl05 | pilot 1 w09 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | True | plain |
| Qa02 | Q-a | cl11 | pilot 2 w02 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | True | plain |
| Qa03 | Q-a | cl56 | pilot 2 w07 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) | True | plain |
| Qa04 | Q-a | cl04 | pilot 1 w06 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) | True | plain |
| Qa05 | Q-a | cl57 | pilot 2 w04 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) | True | plain |
| Qa06 | Q-a | cl56 | pilot 1 w01 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH quantifier (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) | True | plain |
| Qb01 | Q-b | cl09 | reference schemes/broken-advection-downwind.json # | ¬ moved past the whole parameter block (∀ lam: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | certified-FALSE | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (none) | True | plain |
| Qb02 | Q-b | cl02 | reference schemes/broken-advection-lax-friedrichs- | ¬ moved past the whole parameter block (∀ lam: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | certified-FALSE | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (none) | True | plain |
| Qb03 | Q-b | cl06 | reference benchmark/outside ["upwind-advection.jso | ¬ moved past the whole parameter block (∀ lam: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | certified-FALSE | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (none) | True | plain |
| Qb04 | Q-b | cl08 | reference benchmark/outside ["ssp-rk2-upwind-advec | ¬ moved past the whole parameter block (∀ lam: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE stronger (4M) | certified-FALSE | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (none) | True | plain |
| N01 | N-drop-neg | cl60 | pilot 1 w07 | the leading ¬: `¬ (…)` -> `…` | MISMATCH polarity (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | plain |
| N02 | N-drop-neg | cl59 | pilot 1 w02 | the leading ¬: `¬ (…)` -> `…` | MISMATCH polarity (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | none (none) |  | plain |
| N03 | N-flip | cl60 | pilot 1 w07 | conclusion relation 0: 0 ≤ -(uR - uL) * (((uL: `≤` -> `≥` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | plain |
| N04 | N-drop-neg | cl63 | reference schemes/broken-advection-lax-wendroff-mo | the leading ¬: `¬ (…)` -> `…` | MISMATCH polarity (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (ref Lean-proved) |  | plain |
| N05 | N-drop-neg | cl64 | reference schemes/broken-burgers-roe-no-entropy-fi | the leading ¬: `¬ (…)` -> `…` | MISMATCH polarity (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | FALSE (ref Lean-proved) |  | plain |
| N06 | N-flip | cl64 | reference schemes/broken-burgers-roe-no-entropy-fi | conclusion relation 0: 0 ≤ ((((((((2 : ℝ) * u: `≤` -> `≥` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | plain |
| N07 | N-drop-neg | cl69 | reference benchmark/scheme-claims ["../../schemes/ | the leading ¬: `¬ (…)` -> `…` | MISMATCH polarity (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (ref Lean-proved) |  | plain |
| N08 | N-drop-neg | cl47 | reference schemes/broken-advection-inconsistent-fl | the leading ¬: `¬ (…)` -> `…` | MISMATCH polarity (4M) | certified-MISMATCH | FALSE (4M, os_refute: point (witness.decide at a domain point)) | FALSE (ref Lean-proved) |  | plain |
| Dm01 | D-mono-half | cl67 | reference schemes/broken-advection-lax-friedrichs- | domain conjunct 0: 0 ≤ ((-1 : ℝ) * lam + ((11: `(11 : ℝ) / 10` -> `((11 : ℝ) / (20 : ℝ))` | MISMATCH terms differ (4M) | certified-MISMATCH | UNKNOWN-exhausted (4M, no route stated) | none (none) |  | not plain |
| Dm02 | D-mono-half | cl65 | reference schemes/broken-burgers-roe-no-entropy-fi | domain conjunct 0: 0 ≤ ((-1 : ℝ) * lam * x + : `(1 : ℝ)` -> `((1 : ℝ) / (2 : ℝ))` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) |  | not plain |
| Dm03 | D-mono-half | cl69 | reference schemes/broken-burgers-rusanov-wide-cfl. | domain conjunct 1: 0 ≤ (lam * x + (1 : ℝ)): `(1 : ℝ)` -> `((1 : ℝ) / (2 : ℝ))` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) |  | not plain |
| Dm04 | D-mono-half | cl63 | reference schemes/broken-advection-lax-wendroff-mo | domain conjunct 0: 0 ≤ ((-1 : ℝ) * lam + (1 :: `(1 : ℝ)` -> `((1 : ℝ) / (2 : ℝ))` | MISMATCH terms differ (4M) | certified-MISMATCH | TRUE (4M, os_prove: point (witness.decide at a domain point)) | none (none) |  | not plain |

## 6. Not certified: UNDECIDED, STRUCTURE_DIFFERS, EQUIVALENT, other

- O08 (O-swap, cl60, pilot 1 w07): BINDER-ORDER -- . The swap exchanges uL and uR in every occurrence of the one leaf that is the whole conclusion, and both are bound by the same `∀ uL uR`: the plant is the base with its bound variables renamed, which the comparator shows (BINDER-ORDER: perm_σ, incA_σ, incB_σ, eqA_σ proved for σ = uL <-> uR). A gap in the O rule: such a swap is never an error. Suggested revision: no O-swap of two names bound by one binder group when the swapped leaf holds every occurrence of both.
- C07 (C-map, cl41, pilot 2 w10): LC-PROVED -- os_prove proved (Lean, in this batch). The planted divisor (`/ 2` -> `/ 4`) sits in a term multiplied by `(u - u)`, which is 0: the consistency identity does not change, and Lean proves the plant (the label's os_prove and the truth probe). An equivalent plant from a C site that does not reach the claim.
- D01 (D-shrink, cl59, pilot 1 w02): OS-UNDECIDED -- no certificate either way (eqA proved, incA proved, incB not proved). The rule-a plant `¬ ∀ nu ∈ [0, 1], LMP(Lax-Friedrichs)`. It is false by construction (the store's VERIFIED LMP theorem on [0, 1], `d_shrink.json`), and stronger than the reference, but the comparator has no refutation route for a LocalMaxPrinciple literal: os_refute would be a universal proof of LMP, which witness.lit_proof cannot write. So neither the label (OS-UNDECIDED at N and 2N) nor the truth probe (no route) certifies it. Its falsity by construction is not counted anywhere.

## 7. Reading

- **Gate.** Every atom passes the pooled gate. The three non-certified plants are one per atom and each has a
  reason a rule can address: O08 (an O-swap that only renames bound variables), C07 (a C site under a zero factor),
  D01 (the one rule-a plant: false, but the comparator has no refutation route for LMP). N is now 8/8 certified:
  the two writer-text drop-neg plants (N01, N02) that the first run counted polarity-uncertified carry the v4
  certificate (pol_dom, pol_eq) and are certified-MISMATCH. Q-b is 4/4 OS-FALSE after rule c. D-mono's c -> c/2 arm
  is 4/4 certified.
- **Truth.** No obligation of any of the 300 statements hit the heartbeat cap or the wall-clock guard at N, so
  there was no 2N truth run and every UNKNOWN is UNKNOWN-exhausted. Most of those have no route at all: the
  comparator's one-sided routes prove only NonnegComb (linear weights or a point), identities, and ¬ MonotoneOn3 /
  ¬ TVD / ¬ LMP / ¬ Conserves at a point; the Conserves telescoping route was stated on the conservation plants and
  proved none of them (a planted flux is no longer the reference's, nor of the shape telescoping_flux reads);
  nothing proves TVD, LMP, an entropy inequality or MonotoneOn3 for all parameters. A bigger budget would not change
  the supply; new routes would.
- **What TRUE is here.** The TRUE plants are the easy-to-prove ones: NonnegComb updates (positivity, by weights),
  ∃ statements at a point, and ¬ MonotoneOn3 at a point. The TVD and LMP plants (minmod, superbee, Lax-Friedrichs)
  are UNKNOWN even where the label implies TRUE (D04, D06: weaker MISMATCH on a Lean-proved reference). The O and C
  TRUE plants are statements about a different scheme from the source that keep the property; a term diff against
  the source catches each one.
- **Agreement.** No plant has a direct Lean verdict that contradicts its label-implied truth. Where both exist they
  agree: the D weaker plants (TRUE), Q-b (FALSE), N04, N07, N08 (FALSE), C07 (TRUE).
- **Supply.** In the probe's pool (17 writer texts in 15 clusters, plus the Q-b / N / D-mono references) the
  confirmatory atoms give at most 93 plants at 2 per cluster per atom, and 28 of those slots can be filled with
  plants whose truth Lean established as TRUE (TRUE and not EQUIVALENT is a subset of this, and a smaller one for
  C: 13 of its 19 TRUE pairs are consistency identities that still hold, which the comparator likely labels
  LC-PROVED, EQUIVALENT, as it did C07; no label was run on the undrawn pairs). About 100 TRUE
  confirmatory plants do not exist at 2 per cluster in this pool. On all 108 population references as bases the
  rules give more slots (table above), but their truth was not probed here.
