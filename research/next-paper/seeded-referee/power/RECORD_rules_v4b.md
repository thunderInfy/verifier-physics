# Record: the power simulation's structure under the current planting rules (v4b)

A record row, not a pinned input. Nothing in this folder was edited or rerun for it: `sim.py`, `structure.py`,
`structure.json`, `DECISION_RULE.md` and every output listed in `SHA256SUMS` / `EXTRA_SHA256SUMS` are unchanged.

## Question

`structure.json` was built by `structure.py` with the probe rerun's `plant4.py` (sha256 42d2551e..., the file at
commit dd96a2e1, as its `inputs` record). That `plant4.py` still had rule a and had no rule g or check h, so
`structure.py` applied two filters of its own before the simulation: it removed D rule-a plants (D on a refutation
base) in `sites()`, and O-swaps that are bound-variable renames (`is_rename`). Since then `plant4.py` was changed
(RULES_SHA cfb47107..., `../probe/v4/RULES.SHA256SUMS`): rule a was dropped (no D plant on a refutation base), rule g
was added (no O-swap within one ∀ / ∃ binder group), and check h (no plant alpha-equivalent to its base) now runs
on every plant. With the current `plant4.py`, are the per-base, per-atom kept site lists the same as in
`structure.json`?

## Method

`structure.py` was imported unchanged and its own functions were called: `study_bases`, `is_rename`, `route_class`,
`equivalent_if_true`, `calibration`'s steps and `certification`. The current `plant4.py` has no `store` argument and no
`verified_store_units`, so `structure.sites()` and `structure.calibration()` can no longer be called as written. Their
loops were run in a scratch script with `plant4.candidates([b], arm, refs)` (rules a-h inside it) in place of the
4-argument call. The scratch script applied the same removals in the same order and counted them.

Every list was recomputed and compared with `structure.json`: the 73 bases × 5 confirmatory atoms (O, C, D with its
MonotoneOn3 arm, Q-b, N), the calibration table on the probe's pool (Lean truth from `../probe/v4/supply.json`), and
the certification counts (from `../probe/v4/results.json`, which does not involve plant4). No Lean was run. The kept
lists took about 6 min and the calibration about 3 min.

## Result: identical

- The kept site lists (rule, route class) are identical for all 73 bases and all 5 atoms: O 688, C 327, D 45, Q-b 5,
  N 23 sites, as in `SIM.md`. So are every other field of every base record, the calibration table and the
  certification counts.
- The only difference is in the `removed` counts. The four plants `structure.py` removed itself are now removed
  inside `plant4.candidates`, before they reach its filters:
  - pilot 1 w02, D: "D rule a (refutation base)" 1 -> 0 (the current rules give no D plant on that base).
  - pilot 1 w07, unit `schemes/broken-burgers-roe-no-entropy-fix.json :: refutation :: entropy_stability ::
    REFUTED`, unit `benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] :: refutation ::
    entropy_stability :: REFUTED`, O: "O-swap bound-variable rename" 1 -> 0 each (rule g removes the `uL ↔ uR`
    swap).

  The "true literal equal to the reference's (EQUIVALENT)" counts are unchanged.
- `sim.py` and `extra.py` read `bases[*].sites[*].kept`, `calibration` and `certification`. They read `removed` only
  for the "removed" column of `SIM.md`'s inputs table. A `structure.json` rebuilt with the current rules would differ
  in that column only (O "none" for "O-swap bound-variable rename 3", D "none" for "D rule a (refutation base) 1"),
  and in its `inputs` sha256 of `plant4.py`.

The planning numbers are therefore unaffected by construction. The simulation draws from the same structure, so it
gives the same decision. The pinned run (R = 1000, B = 2000) stands: **S2 under K2, the fallback**, planning power
0.664 (MC SE 0.015). No rerun was needed, and none was made.
