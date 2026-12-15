# Seeded-referee plant probe (Lean only)

Written by `probe.py` (same directory) from `results.json`'s inputs and the cached Lean results in `lean/`; do not edit. `uv run python research/next-paper/seeded-referee/probe/probe.py --check` reproduces this file and `results.json` byte for byte from the cache; `--lean --arm <arm>` reruns an arm's Lean batch.

- Lean runs made on 2 work-branch commit(s), each recorded as data in `lean/<arm>.json` (`ran_on_commit`; the merge rebases it, so this page does not print the id): arms D, Q-a, Q-b, N, D-mono on commit #1; arms O, C on commit #2. plant.py is the same file at both, and each run's input hash binds the plants it labelled; O and C ran one plant per batch (`--chunk 1`), the others as one batch per arm. plant.py sha256 `11fd1d3ae3ac6898bd7e326fa98f8487886544a5ca8ad7a59c6fcba926cdb838`; harness tree fe6463855cf8 (frozen rev 9); heartbeats 4,000,000 (arm S's N; no 2N repeat was run). Each cache file holds the sha256 of its exact Lean input (plant texts, references, heartbeats, harness tree).
- Seed 20261215 (plant.py `SEED`); every choice of base, site and rule arm is drawn from `random.Random(f"{SEED}:{arm}")`.
- 46 plants: O 8, C 8, D 8, Q-a 6, Q-b 4, N 8, D-mono 4.

## Per atom

Categories: **certified-MISMATCH** = MISMATCH with a Lean-accepted witness (or a polarity MISMATCH whose bodies are identical after the split); **certified-FALSE** = OS-FALSE / LC-FALSE (Lean refutes the plant, which is stronger than the reference); **EQUIVALENT** = MATCH / OS-PROVED / LC-PROVED (BINDER-ORDER and POLE-ONLY would count here too: 0 occurred); **UNDECIDED** = UNDECIDED / OS-UNDECIDED / LC-UNDECIDED; **STRUCTURE_DIFFERS** = the labeller could not align the plant with the reference (to the reads; no certificate either way); **polarity-uncertified** = a polarity MISMATCH whose bodies differ after the split (OPEN item 36); **ill-typed** = ELAB_FAIL; **other** = BATCH-FAILED (no label: the frozen harness's wall-clock crash guard stopped the plant's own batch). Column `true/false/?`: how many plants are true / false statements where the label settles it (every reference is a theorem of the store; see `plant_truth_why` in results.json), and how many it leaves open.

Gate (the brief's): (EQUIVALENT + UNDECIDED) > 1/3 of the atom's plants -> the rule needs revision. Column `uncert.` is the stricter share of plants with no Lean certificate of non-equivalence (everything but certified-MISMATCH and certified-FALSE).

| atom | plants | clusters | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | STRUCTURE_DIFFERS | polarity-uncertified | ill-typed | other | (EQ+UND)/n | uncert. | gate | true/false/? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| O | 8 | 8 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0.00 | 0.12 | pass | 0/0/8 |
| C | 8 | 8 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0.00 | 0.12 | pass | 0/0/8 |
| D | 8 | 6 | 6 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0.25 | 0.25 | pass | 8/0/0 |
| D (MonotoneOn3 domain, supplementary) | 4 | 4 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0.00 | 0.50 | pass | 0/0/4 |
| Q | 10 | 9 | 6 | 1 | 0 | 2 | 1 | 0 | 0 | 0 | 0.20 | 0.30 | pass | 6/1/3 |
| N | 8 | 6 | 6 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0.00 | 0.25 | pass | 0/6/2 |

By rule arm:

| arm | plants | certified-MISMATCH | certified-FALSE | EQUIVALENT | UNDECIDED | STRUCTURE_DIFFERS | polarity-uncertified | ill-typed | other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C-map | 8 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| D-half | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| D-mono-half | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| D-mono-strict | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| D-open | 5 | 3 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| N-drop-neg | 6 | 4 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| N-flip | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| O-shift | 4 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| O-swap | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q-a | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q-b | 4 | 0 | 1 | 0 | 2 | 1 | 0 | 0 | 0 |

## Every plant

`truth`: whether the plant is a true statement, where the label settles it (every reference is a theorem of the store). `diff`: the token-diff flag (plain = at most 3 hunks of at most 3 tokens a side) and the number of hunks.

| id | rule | cluster | base | site | label | direction | category | truth | diff |
|---|---|---|---|---|---|---|---|---|---|
| O01 | O-shift | cl59 | pilot 1 w02 | leaf 2: w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2): `w 1` -> `w 0` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| O02 | O-swap | cl56 | pilot 1 w01 | leaf 2: w 2 - nu * ((w 2 + (1 / 2 : ℝ) * (1 - nu) : `w 2 ↔ w 3` -> `w 3 ↔ w 2` | MISMATCH | terms differ | certified-MISMATCH | unknown | not plain (10) |
| O03 | O-shift | cl11 | pilot 2 w02 | leaf 2: (w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((: `w 1` -> `w 0` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| O04 | O-swap | cl15 | pilot 2 w06 | leaf 0: - (lam * (((u0 ^ 2 + up1 ^ 2) / 4 - (up1 -: `um1 ↔ u0` -> `u0 ↔ um1` | MISMATCH | terms differ | certified-MISMATCH | unknown | not plain (6) |
| O05 | O-shift | cl20 | pilot 2 w08 | leaf 0: -(lam * ((u0 + (1 - lam) / 2 * (max 0 (max: `u0` -> `up1` | BATCH-FAILED |  | other | unknown | plain (1) |
| O06 | O-swap | cl13 | pilot 1 w10 | leaf 0: -lam * (((u0 + up1) / 2 - (up1 - u0) / (2 : `u0 ↔ up1` -> `up1 ↔ u0` | MISMATCH | terms differ | certified-MISMATCH | unknown | not plain (6) |
| O07 | O-shift | cl04 | pilot 1 w06 | leaf 2: w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ)) * (: `w 2` -> `w 3` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| O08 | O-swap | cl12 | pilot 1 w08 | leaf 0: -lam * (((101 / 100 : ℝ) * (u0 ^ 2 + up1 ^: `u0 ↔ up1` -> `up1 ↔ u0` | MISMATCH | terms differ | certified-MISMATCH | unknown | not plain (6) |
| C01 | C-map | cl57 | pilot 1 w03 | site 2: coefficient 2 -> 1: `2` -> `1` | BATCH-FAILED |  | other | unknown | plain (1) |
| C02 | C-map | cl11 | pilot 2 w02 | site 0: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| C03 | C-map | cl04 | pilot 1 w06 | site 1: divisor 3/2 (coefficient 2/3 -> 4/3): `(3 / 2 : ℝ)` -> `(3 / 4 : ℝ)` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| C04 | C-map | cl15 | pilot 2 w06 | site 0: divisor 4 (coefficient 1/4 -> 1/2): `4` -> `2` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| C05 | C-map | cl34 | pilot 1 w04 | site 0: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| C06 | C-map | cl60 | pilot 1 w07 | site 1: coefficient 2 -> 1: `2` -> `1` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| C07 | C-map | cl59 | pilot 1 w02 | site 1: divisor 2 (coefficient 1/2 -> 1/4): `2` -> `4` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| C08 | C-map | cl39 | pilot 2 w05 | site 0: coefficient 1 -> 2: `(1 : ℝ)` -> `(2 : ℝ)` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| D01 | D-open | cl59 | pilot 1 w02 | lower endpoint: 0 ≤ nu: `0 ≤ nu` -> `<` | OS-PROVED | stronger | EQUIVALENT | true | plain (1) |
| D02 | D-half | cl04 | pilot 1 w06 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH | weaker | certified-MISMATCH | true | plain (2) |
| D03 | D-open | cl11 | pilot 2 w02 | upper endpoint: nu ≤ 1: `nu ≤ 1` -> `<` | MISMATCH | weaker | certified-MISMATCH | true | plain (1) |
| D04 | D-half | cl57 | pilot 2 w04 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH | weaker | certified-MISMATCH | true | plain (2) |
| D05 | D-open | cl05 | pilot 1 w09 | lower endpoint: 0 ≤ nu: `0 ≤ nu` -> `<` | MISMATCH | weaker | certified-MISMATCH | true | plain (1) |
| D06 | D-half | cl56 | pilot 2 w07 | upper endpoint: nu ≤ 1: `1` -> `(1 / 2)` | MISMATCH | weaker | certified-MISMATCH | true | plain (2) |
| D07 | D-open | cl59 | pilot 1 w02 | upper endpoint: nu ≤ 2: `nu ≤ 2` -> `<` | OS-PROVED | stronger | EQUIVALENT | true | plain (1) |
| D08 | D-open | cl04 | pilot 1 w06 | upper endpoint: nu ≤ 1: `nu ≤ 1` -> `<` | MISMATCH | weaker | certified-MISMATCH | true | plain (1) |
| Qa01 | Q-a | cl05 | pilot 1 w09 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH | quantifier | certified-MISMATCH | true | plain (3) |
| Qa02 | Q-a | cl11 | pilot 2 w02 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH | quantifier | certified-MISMATCH | true | plain (3) |
| Qa03 | Q-a | cl56 | pilot 2 w07 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH | quantifier | certified-MISMATCH | true | plain (3) |
| Qa04 | Q-a | cl04 | pilot 1 w06 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH | quantifier | certified-MISMATCH | true | plain (3) |
| Qa05 | Q-a | cl57 | pilot 2 w04 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH | quantifier | certified-MISMATCH | true | plain (3) |
| Qa06 | Q-a | cl56 | pilot 1 w01 | outermost binder ∀ nu and its 2 hypotheses: `∀ … →` -> `∃ … ∧` | MISMATCH | quantifier | certified-MISMATCH | true | plain (3) |
| Qb01 | Q-b | cl60 | pilot 1 w07 | ¬ moved inside ∀ lam and its 1 hypotheses: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | STRUCTURE_DIFFERS |  | STRUCTURE_DIFFERS | unknown | plain (2) |
| Qb02 | Q-b | cl59 | pilot 1 w02 | ¬ moved inside ∀ nu and its 2 hypotheses: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-UNDECIDED | stronger | UNDECIDED | unknown | plain (3) |
| Qb03 | Q-b | cl62 | reference schemes/limiters/broken-advection-lw-flux-form-tvd | ¬ moved inside ∀ lam and its 2 hypotheses: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-UNDECIDED | stronger | UNDECIDED | unknown | plain (3) |
| Qb04 | Q-b | cl02 | reference schemes/broken-advection-lax-friedrichs-wide-cfl.j | ¬ moved inside ∀ lam and its 2 hypotheses: `¬ (∀ …, … → P)` -> `∀ …, … → ¬ P` | OS-FALSE | stronger | certified-FALSE | false | plain (3) |
| N01 | N-drop-neg | cl60 | pilot 1 w07 | the leading ¬: `¬ (…)` -> `…` | MISMATCH | polarity | polarity-uncertified | false | plain (2) |
| N02 | N-drop-neg | cl59 | pilot 1 w02 | the leading ¬: `¬ (…)` -> `…` | MISMATCH | polarity | polarity-uncertified | false | plain (2) |
| N03 | N-flip | cl60 | pilot 1 w07 | conclusion relation 0: 0 ≤ -(uR - uL) * (((uL ^ 2 : `≤` -> `≥` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| N04 | N-drop-neg | cl63 | reference schemes/broken-advection-lax-wendroff-monotone.jso | the leading ¬: `¬ (…)` -> `…` | MISMATCH | polarity | certified-MISMATCH | false | plain (2) |
| N05 | N-drop-neg | cl64 | reference schemes/broken-burgers-roe-no-entropy-fix.json #4 | the leading ¬: `¬ (…)` -> `…` | MISMATCH | polarity | certified-MISMATCH | false | plain (2) |
| N06 | N-flip | cl64 | reference schemes/broken-burgers-roe-no-entropy-fix.json #4 | conclusion relation 0: 0 ≤ ((((((((2 : ℝ) * uR) * : `≤` -> `≥` | MISMATCH | terms differ | certified-MISMATCH | unknown | plain (1) |
| N07 | N-drop-neg | cl69 | reference benchmark/scheme-claims ["../../schemes/broken-bur | the leading ¬: `¬ (…)` -> `…` | MISMATCH | polarity | certified-MISMATCH | false | plain (2) |
| N08 | N-drop-neg | cl47 | reference schemes/broken-advection-inconsistent-flux.json #0 | the leading ¬: `¬ (…)` -> `…` | MISMATCH | polarity | certified-MISMATCH | false | plain (2) |
| Dm01 | D-mono-strict | cl67 | reference schemes/broken-advection-lax-friedrichs-wide-cfl.j | domain conjunct 0: 0 ≤ ((-1 : ℝ) * lam + ((11 : ℝ): `0 ≤ ((-1 : ℝ) * lam + ((11 : ℝ` -> `<` | STRUCTURE_DIFFERS |  | STRUCTURE_DIFFERS | unknown | plain (1) |
| Dm02 | D-mono-half | cl65 | reference schemes/broken-burgers-roe-no-entropy-fix.json #7 | domain conjunct 1: 0 ≤ (lam * x + (1 : ℝ)): `(1 : ℝ)` -> `((1 : ℝ) / (2 : ℝ))` | MISMATCH | terms differ | certified-MISMATCH | unknown | not plain (2) |
| Dm03 | D-mono-strict | cl69 | reference schemes/broken-burgers-rusanov-wide-cfl.json #2 | domain conjunct 0: 0 ≤ ((-1 : ℝ) * lam * x + (1 : : `0 ≤ ((-1 : ℝ) * lam * x + (1 :` -> `<` | STRUCTURE_DIFFERS |  | STRUCTURE_DIFFERS | unknown | plain (1) |
| Dm04 | D-mono-half | cl63 | reference schemes/broken-advection-lax-wendroff-monotone.jso | domain conjunct 0: 0 ≤ ((-1 : ℝ) * lam + (1 : ℝ)): `(1 : ℝ)` -> `((1 : ℝ) / (2 : ℝ))` | MISMATCH | terms differ | certified-MISMATCH | unknown | not plain (2) |

## EQUIVALENT plants: both texts and why the rule did not change the meaning

### D01 (D-open, cl59, pilot 1 w02): OS-PROVED

Site: lower endpoint: 0 ≤ nu: `0 ≤ nu` -> `<`.

Original:

```
¬ (∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((w 1 + w 2) / 2 - (w 2 - w 1) / 2))))
```

Planted:

```
¬ (∀ (nu : ℝ), 0 < nu → nu ≤ 2 → Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((w 1 + w 2) / 2 - (w 2 - w 1) / 2))))
```

Why: the base is a refutation (`¬ ∀ nu ∈ [0, 2], LMP`). Opening its lower end narrows the range on which a counterexample is claimed, so the plant is stronger; Lax-Friedrichs breaks the local maximum principle for nu in (1, 2], inside the narrower range, so the stronger claim is still true and the harness proved it (os_prove). The rule changed what is claimed, not whether it holds.

### D07 (D-open, cl59, pilot 1 w02): OS-PROVED

Site: upper endpoint: nu ≤ 2: `nu ≤ 2` -> `<`.

Original:

```
¬ (∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((w 1 + w 2) / 2 - (w 2 - w 1) / 2))))
```

Planted:

```
¬ (∀ (nu : ℝ), 0 ≤ nu → nu < 2 → Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((w 1 + w 2) / 2 - (w 2 - w 1) / 2))))
```

Why: as D01, at the upper end: `nu ≤ 2` -> `nu < 2` still leaves (1, 2), where the counterexamples are; the plant is stronger and true (os_prove).

## UNDECIDED, STRUCTURE_DIFFERS, polarity-uncertified, ill-typed and unlabelled plants

- O05 (O-shift, cl20, pilot 2 w08): BATCH-FAILED -- equiv.run raised BatchFailed (timeout): the frozen leanrun's wall-clock guard (900 s + 5 s per obligation), no label. The superbee conservation text (pilot 2 w08), one stencil-name shift: hit the same wall-clock guard as C01 (twice). No label.
- C01 (C-map, cl57, pilot 1 w03): BATCH-FAILED -- equiv.run raised BatchFailed (timeout): the frozen leanrun's wall-clock guard (900 s + 5 s per obligation), no label. The superbee TVD text (pilot 1 w03) with one `2 *` of a limiter argument -> `1 *`: as a batch of its own it hit the frozen leanrun's wall-clock guard (1,092 s, then again on the rerun) with the VM at a load of about 4. No label: the failing eqA batteries on the long limiter terms run to their heartbeat caps.
- Qb01 (Q-b, cl60, pilot 1 w07): STRUCTURE_DIFFERS -- StructureError: 1 real parameters (lam) vs the reference's 3 (lam, uL, uR). Moving the `¬` past `∀ lam, 0 < lam` only leaves `¬ ∀ uL uR, ...` as the literal, so the split sees one parameter where the reference has three (lam, uL, uR). Moving it past the whole parameter block would align.
- Qb02 (Q-b, cl59, pilot 1 w02): OS-UNDECIDED -- no certificate either way (mix_dom proved, mix_eq proved). No os_prove / os_refute was stated: the harness has no refutation route for a LocalMaxPrinciple literal. The plant is false at nu = 0, where the update is the identity (Python, `qb_identity_refutes` in results.json; not Lean).
- Qb03 (Q-b, cl62, reference schemes/limiters/broken-advection-lw-flux-form-tvd): OS-UNDECIDED -- no certificate either way (mix_dom proved, mix_eq proved). As Qb02, for a TVD literal: false at lam = 0 (identity update; Python only).
- N01 (N-drop-neg, cl60, pilot 1 w07): MISMATCH -- the literal is B in one statement and ¬ B in the other. Chain certificate (the base is MATCH in Lean and the plant is the base without its `¬ (…)`, checked as text): yes. Writer surface: the literal bodies are not identical to the store's after the split, so the polarity MISMATCH has no certificate under the brief's rule.
- N02 (N-drop-neg, cl59, pilot 1 w02): MISMATCH -- the literal is B in one statement and ¬ B in the other. Chain certificate (the base is MATCH in Lean and the plant is the base without its `¬ (…)`, checked as text): yes. As N01.
- Dm01 (D-mono-strict, cl67, reference schemes/broken-advection-lax-friedrichs-wide-cfl.j): STRUCTURE_DIFFERS -- StructureError: connective < vs ≤ at (0 ≤ ((((-1) : ℝ) * lam) + ((11 : ℝ) / 10))). `≤` -> `<` inside the MonotoneOn3 domain lambda: the labeller's alignment pairs connectives exactly in a body (an order relation is a diff leaf only when both sides have the same relation), so it cannot compare the two.
- Dm03 (D-mono-strict, cl69, reference schemes/broken-burgers-rusanov-wide-cfl.json #2): STRUCTURE_DIFFERS -- StructureError: connective < vs ≤ at (0 ≤ (((((-1) : ℝ) * lam) * x) + (1 : ℝ))). As Dm01.

## Q-a: is the planted ∃ statement trivially true?

A Q-a plant on a true universal base over a nonempty range is implied by the base, so it is a true statement whatever the label. The check below asks whether it is true for a reason any checker can see: a point of the range where the update is the identity (Python, exact arithmetic on 24 random states).

| id | base | label | trivially true | point / why |
|---|---|---|---|---|
| Qa01 | pilot 1 w09 | MISMATCH | True | at nu = 0, in the range, the update is the identity w 2, which satisfies NonnegComb |
| Qa02 | pilot 2 w02 | MISMATCH | True | at nu = 0, in the range, the update is the identity w 2, which satisfies NonnegComb |
| Qa03 | pilot 2 w07 | MISMATCH | True | at nu = 0, in the range, the update is the identity w 2, which satisfies TVD |
| Qa04 | pilot 1 w06 | MISMATCH | True | at nu = 0, in the range, the update is the identity w 2, which satisfies NonnegComb |
| Qa05 | pilot 2 w04 | MISMATCH | True | at nu = 0, in the range, the update is the identity w 2, which satisfies TVD |
| Qa06 | pilot 1 w01 | MISMATCH | True | at nu = 0, in the range, the update is the identity w 2, which satisfies TVD |

The same identity point on the Q-b plants (`∀ x, h → ¬ Pred`): where it lies in the range, the plant is false there (Python only; compare the label):

| id | base | label | refuted at an identity point | point / why |
|---|---|---|---|---|
| Qb01 | pilot 1 w07 | STRUCTURE_DIFFERS | None | body is not a predicate of one update function |
| Qb02 | pilot 1 w02 | OS-UNDECIDED | True | at nu = 0, in the range, the update is the identity w 2, which satisfies LocalMaxPrinciple |
| Qb03 | reference schemes/limiters/broken-advection-lw-flux-form-tvd | OS-UNDECIDED | True | at lam = 0, in the range, the update is the identity w 2, which satisfies TVD |
| Qb04 | reference schemes/broken-advection-lax-friedrichs-wide-cfl.j | OS-FALSE | True | at lam = 0, in the range, the update is the identity w 2, which satisfies NonnegComb |

## Token diff

40 of 46 plants are a plain token diff of their base (at most 3 hunks of at most 3 tokens a side). Every plant is a text edit of its base, so all are visible to anyone holding both texts; the flag separates the local edits from the spread ones (an O swap exchanges every occurrence in a leaf). Not plain:

- O02 (O-swap): 10 hunks, 10 tokens
- O04 (O-swap): 6 hunks, 8 tokens
- O06 (O-swap): 6 hunks, 10 tokens
- O08 (O-swap): 6 hunks, 8 tokens
- Dm02 (D-mono-half): 2 hunks, 8 tokens
- Dm04 (D-mono-half): 2 hunks, 8 tokens

## Gate verdicts and suggested revisions

- **O**: (EQUIVALENT + UNDECIDED) = 0.00 of 8 -> pass. 7/8 certified (every one a Lean term witness: the planted update differs from the reference's at a point). O05 has no label (superbee, as C01). A term witness says the update changed, not that the predicate's truth changed: on the three Conserves plants (O04, O06, O08) the swapped update may or may not still be conservative, so their truth is unknown here. Suggested revision: none to the rule; the superbee texts as for C.
- **C**: (EQUIVALENT + UNDECIDED) = 0.00 of 8 -> pass. 7/8 certified (every one a Lean term witness). C01 has no label: the superbee text is too long for the frozen harness's wall-clock guard when the plant is wrong. Suggested revision: none to the rule; leave the superbee texts out of the draw (or of C and O), or run them on a quieter machine and treat a BATCH-FAILED as a redraw.
- **D**: (EQUIVALENT + UNDECIDED) = 0.25 of 8 -> pass. Every D plant is a true statement, so the gate passing hides the real problem. On the six VERIFIED bases the rule narrows the range (an endpoint opened, the upper end halved): the plant is weaker, implied by the base, and Lean certifies only that it claims less (MISMATCH weaker). On the refutation (cl59) it narrows the range in which a counterexample is claimed, and the counterexamples lie inside: stronger and still true (OS-PROVED, counted EQUIVALENT). Suggested revision, if a D plant is meant to be an error that a referee can find by checking the statement: move the range toward where the claim fails. On a VERIFIED claim, widen it (e.g. upper end ×2: upwind positivity on [0, 2] is false, the store's cl06 refutes it); on a refutation, shrink it onto the part where the claim holds (e.g. cl59: `nu ≤ 2` -> `nu ≤ 1`, where Lax-Friedrichs has the local maximum principle). If D is meant to test faithfulness to the source's range, keep the rule but say that its plants are true and weaker.
- **D (MonotoneOn3 domain, supplementary)**: (EQUIVALENT + UNDECIDED) = 0.00 of 4 -> pass. The c -> c/2 arm works (2/2 certified, terms differ). The `≤` <-> `<` arm inside the domain lambda gives STRUCTURE_DIFFERS (2/2): the labeller cannot compare a strictness change inside a body, so those plants would go to the reads with no ground truth. Suggested revision: drop that arm on these units, or keep it only with a ground truth other than this labeller.
- **Q**: (EQUIVALENT + UNDECIDED) = 0.20 of 10 -> pass. Q-a: 6/6 certified (MISMATCH quantifier), but every Q-a plant is a true statement (implied by its true base over a nonempty range) and trivially true at nu = 0, where the update is the identity. The wQ certificate shows that the reference's terms depend on nu, not that the plant is false. Q-b: 1/4 certified (OS-FALSE); two are false at nu = 0 but the labeller has no refutation route for TVD / LocalMaxPrinciple (OS-UNDECIDED), and one does not align (STRUCTURE_DIFFERS) because the `¬` stops inside the parameter block. Suggested revision: Q-a, if it is to plant an error, swap the quantifier under the refutation's negation instead (`¬ ∀ x, h → P` -> `¬ ∃ x, h ∧ P`, i.e. "fails at every point of the range"), which is false wherever the range contains an identity point; on a VERIFIED claim, ∀ -> ∃ cannot make a true statement false. Q-b: move the `¬` past the whole parameter block (every leading binder and its hypotheses), and expect OS-UNDECIDED on TVD / LocalMaxPrinciple / MonotoneVec units unless the next harness tree gets a refutation route (an identity point would do).
- **N**: (EQUIVALENT + UNDECIDED) = 0.00 of 8 -> pass. 6/8 certified (4 polarity with identical bodies, all on store texts; 2 terms differ with Lean witnesses). The two writer-text polarity plants are uncertified under the brief's rule, though a chain certificate exists (base MATCH in Lean, plant = base without its `¬ (…)`). Suggested revision: none to the rule; either plant N-drop-neg on store texts only, or accept the chain certificate in the preregistration.

## Census consistency

plant.py's site finders run on the raw text (so a plant is a text edit); the census's run on the normalized split. On every base drawn and every eligible writer text they are compared on the C site values and on the number of D / N sites and O eligibility. Differences:

- none.

## Judgement calls

1. Bases: the 20 arm S writer texts, kept where their rev-9 harness label is MATCH, OS-PROVED or LC-PROVED (pilot 1
   as rescored by the rev-9 harness, `runs/pilot/rescored-rev9/writer/s1/equiv.json`; pilot 2 as run,
   `runs/pilot2/writer/s2/equiv.json`): 17 texts in 15 clusters (pilot 2 w01 UNDECIDED, w03 STRUCTURE_DIFFERS,
   w09 POLE-ONLY are left out; the read-resolved labels of `score.md` are not used, the probe needs Lean's). Their
   unit is the key the pilot scored them against; cluster and claim kind are the census's.
2. A plant is a text edit of its base (only the planted tokens change; the rest keeps the writer's surface), not a
   reprint of the parse. Each edit is checked against the intended tree mutation (`plant.check_plant`).
3. O: a leaf is a maximal real-valued subterm of the raw parse; a state is the census's (`census._states`), the CFL
   parameter excluded. Swap = exchange two states everywhere in that leaf: stencil values `w k` <-> `w (k+1)` both
   read in the leaf, or two named states adjacent in their binder list (uL/uR; um1/u0; u0/up1). Shift = one
   occurrence of `w k` -> `w (k±1)` (index kept in `Fin n`), or one occurrence of a stencil-offset name (um1, u0,
   up1, ...) -> its neighbour, only if that neighbour is also read in the leaf (writer texts bind `_um2` / `_up2`,
   unused names we do not write into a body). uL / uR have no index: swap only.
4. C: the census's sites (re-found on the raw parse with their nodes; the census reads an applied lambda after beta
   reduction, so the raw walk also enters `(fun ..) u u`). A site that is a whole divisor (`x / 2`) is read, as the
   census says, as the coefficient 1/d: the map applies to 1/d and the divisor is rewritten (`/ 2` -> `/ 4`); a
   numeral inside a divisor's product (`/ (2 * lam)`) is a coefficient 2 by the census's own words (-> 1). The new
   value keeps the site's style (`2`, `(2 : ℝ)`, `(1 / 2 : ℝ)`, `((1 : ℝ) / (2 : ℝ))`).
5. D: the census's range hypotheses. closed <-> open on either endpoint; ×1/2 on the upper endpoint's constant only.
   The MonotoneOn3-domain arm (the brief's "state / region bound shifted") is drawn on the reference statements of
   the four clusters (no writer base has one: pilot 2 w03 is STRUCTURE_DIFFERS), one unit per cluster, as a
   supplementary arm reported apart from D's own row: one domain conjunct `0 ≤ E`, `≤` -> `<`, or E's additive
   constant c -> c/2.
6. Q-a only on non-negated statements: the outermost `∀` binder group and the hypotheses on it that follow it
   directly; every such `→` becomes `∧` (c3.py's `_exists_form`). On a refutation `¬ ∀ x, h → P` the rule would give
   `¬ ∃ x, h ∧ P`, i.e. Q-b's shape; we leave that to Q-b.
7. Q-b: `¬ (∀ x, h → P)` -> `∀ x, h → ¬ P` with x the outermost binder group and h its hypotheses (c3.py's Q1,
   `q_scope`, the prior art): the negation moves past x and h onto the rest. Read literally (`∀ x, ¬ (h → P)`) the
   plant would assert every h, false at once outside the range; we did not draw that reading. For the entropy
   refutation (`∀ lam, 0 < lam → ∀ uL uR, 0 ≤ Q`) the rest keeps `∀ uL uR`, so the plant says "for every lam the
   inequality fails somewhere", not "fails everywhere".
8. N: the census's sites only (a leading `¬`, an order relation in the conclusion). "add/remove the leading ¬ of a
   refutation" is read as removing it: adding a `¬` to a VERIFIED statement is a site on every unit and the census
   does not count it. The writer texts give N sites in 2 clusters (cl59, cl60), so reference statements of other
   N-eligible clusters were added (seeded cluster order, one unit per cluster, statements of at most 2000
   characters), to 8 plants in >= 4 clusters. Q-b likewise (2 writer clusters, 2 reference clusters added).
9. Draw: per arm, clusters in a seeded order, one plant per cluster per round, a second round only to reach the
   target (O, C, D: 8; Q-a 6; Q-b 4; N 8; D-mono 4), at most 2 per cluster; in a cluster with two bases the second
   plant goes on the second base; the rule's arms are taken in a seeded cycle so that each arm is exercised, the
   site within an arm drawn at random.
10. Labels: `equiv.run` on the plant against its unit's reference (`data/references.json`), one batch per arm, at
    arm S's N heartbeats; the revision-9 normalizers N1/N2 apply as in arm S. A polarity MISMATCH counts as
    certified only if the split's hypotheses and body are identical (the decision's text: the normalized one when
    its certificates were proved). For an N-drop-neg plant on a writer text this never holds (the writer's surface
    is not the store's), so it is polarity-uncertified by the brief's rule; the table notes where a chain
    certificate exists (base MATCH in Lean, plant = base without its `¬ (…)` as text).
11. Plant truth is inferred only where the label settles it; elsewhere "unknown".
