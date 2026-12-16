# Seeded-referee answer key: the planted site of every v4 rerun plant

Written by `../key.py` (`uv run python research/next-paper/seeded-referee/probe/key.py`; `--check` compares); do not edit. `sites.json` holds, per plant id of the v4 rerun (`results.json`), the three fields `site()` gives: `slot`, `planted_term`, `slot_text` (the rules: key.py's docstring, PREREG section 11 and the team's amendments of 16 Dec).

## 1. Atom x slot (46 plants of the rerun)

| atom | parameters | hypothesis | body | negation | no site |
|---|---:|---:|---:|---:|---:|
| O | 0 | 0 | 8 | 0 | 0 |
| C | 0 | 0 | 8 | 0 | 0 |
| D | 0 | 8 | 0 | 0 | 0 |
| D-mono | 0 | 0 | 4 | 0 | 0 |
| Q-b | 0 | 0 | 0 | 4 | 0 |
| N | 0 | 0 | 2 | 6 | 0 |
| Q-a | 6 | 0 | 0 | 0 | 0 |

Exceptions (an edit spanning two parts of the split, or no site): none; every plant has a site.

planted_term = slot_text (the referee's lean_term must then be exactly that text, after normalise): O01, O07, O08, D03, D04, D07, Qb01, Qb02, Qb03, Qb04, N01, N02, N03, N04, N05, N06, N07, N08.
planted_term of at most 3 characters outside the negation slot (one changed numeral; the lower bound of the term test is then weak): O02, O04, O06, C02, C03, C04, C05, C06, C07, C08, D01.

## 2. Every plant

| id | rule | slot | planted_term | slot_text (start) | chars |
|---|---|---|---|---|---:|
| O01 | O-swap | body | `w 1 - nu * ((w 1 + (1 / 2 : ℝ) * (1 - nu) * (max 0` | `w 1 - nu * ((w 1 + (1 / 2 : ℝ) * (1 - nu) * (max 0` | 232 |
| O02 | O-shift | body | `1` | `(w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((w 2 - nu` | 99 |
| O03 | O-swap | body | `(((101 / 100 : ℝ) * (um1 ^ 2 + up1 ^ 2) / 4 - (up1` | `-lam * (((101 / 100 : ℝ) * (um1 ^ 2 + up1 ^ 2) / 4` | 148 |
| O04 | O-shift | body | `um1` | `- (lam * (((um1 ^ 2 + up1 ^ 2) / 4 - (up1 - u0) / ` | 114 |
| O05 | O-swap | body | `(((up1 + u0) / 2 - (u0 - up1) / (2 * lam)) - ((um1` | `-lam * (((up1 + u0) / 2 - (u0 - up1) / (2 * lam)) ` | 96 |
| O06 | O-shift | body | `2` | `w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w ` | 52 |
| O07 | O-swap | body | `w 3 - nu * (((w 3 + w 2) / 2 - (w 2 - w 3) / 2) - ` | `w 3 - nu * (((w 3 + w 2) / 2 - (w 2 - w 3) / 2) - ` | 86 |
| O08 | O-swap | body | `-(uL - uR) * (((uR ^ 2 + uL ^ 2) / 4 - (uL - uR) /` | `-(uL - uR) * (((uR ^ 2 + uL ^ 2) / 4 - (uL - uR) /` | 96 |
| C01 | C-map | body | `(3 : ℝ)` | `w 2 - (3 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1)` | 48 |
| C02 | C-map | body | `4` | `(w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((w 2 - nu` | 99 |
| C03 | C-map | body | `2` | `- (lam * (((u0 ^ 2 + up1 ^ 2) / 4 - (up1 - u0) / (` | 113 |
| C04 | C-map | body | `4` | `(u + u) / 4 - lam * (u - u) / 2` | 31 |
| C05 | C-map | body | `2` | `-(uR - uL) * (((uL ^ 2 + uR ^ 2) / 2 - (uR - uL) /` | 96 |
| C06 | C-map | body | `4` | `u ^ 2 / 4` | 9 |
| C07 | C-map | body | `4` | `((u ^ 2 + u ^ 2) / 4 - (Real.sqrt (((u + u) / 2) ^` | 217 |
| C08 | C-map | body | `4` | `-lam * (((u0 + up1) / 2 - (up1 - u0) / (2 * lam)) ` | 94 |
| D01 | D-shrink | hypothesis | `1` | `nu ≤ 1` | 6 |
| D02 | D-half | hypothesis | `(1 / 2)` | `nu ≤ (1 / 2)` | 12 |
| D03 | D-open | hypothesis | `nu < 1` | `nu < 1` | 6 |
| D04 | D-open | hypothesis | `0 < nu` | `0 < nu` | 6 |
| D05 | D-half | hypothesis | `(1 / 2)` | `nu ≤ (1 / 2)` | 12 |
| D06 | D-half | hypothesis | `(1 / 2)` | `nu ≤ (1 / 2)` | 12 |
| D07 | D-open | hypothesis | `0 < nu` | `0 < nu` | 6 |
| D08 | D-half | hypothesis | `(1 / 2)` | `nu ≤ (1 / 2)` | 12 |
| Qa01 | Q-a | parameters | `∃ (nu : ℝ)` | `∃ (nu : ℝ), 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.NonnegComb (f` | 95 |
| Qa02 | Q-a | parameters | `∃ nu : ℝ` | `∃ nu : ℝ, 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.NonnegComb (fun` | 168 |
| Qa03 | Q-a | parameters | `∃ nu : ℝ` | `∃ nu : ℝ, 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.TVD (fun w : Fi` | 274 |
| Qa04 | Q-a | parameters | `∃ (nu : ℝ)` | `∃ (nu : ℝ), 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.NonnegComb (f` | 125 |
| Qa05 | Q-a | parameters | `∃ nu : ℝ` | `∃ nu : ℝ, 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.TVD (fun w : Fi` | 882 |
| Qa06 | Q-a | parameters | `∃ (nu : ℝ)` | `∃ (nu : ℝ), 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.TVD (fun (w :` | 298 |
| Qb01 | Q-b | negation | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | 178 |
| Qb02 | Q-b | negation | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | 310 |
| Qb03 | Q-b | negation | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | 178 |
| Qb04 | Q-b | negation | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * ` | 308 |
| N01 | N-drop-neg | negation | `∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ -(uR - u` | `∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ -(uR - u` | 138 |
| N02 | N-drop-neg | negation | `∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.LocalMaxPrinc` | `∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.LocalMaxPrinc` | 166 |
| N03 | N-flip | body | `0 ≥ -(uR - uL) * (((uL ^ 2 + uR ^ 2) / 4 - (uR - u` | `0 ≥ -(uR - uL) * (((uL ^ 2 + uR ^ 2) / 4 - (uR - u` | 100 |
| N04 | N-drop-neg | negation | `∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3` | `∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3` | 349 |
| N05 | N-drop-neg | negation | `∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ ((((((((2 : ` | `∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ ((((((((2 : ` | 503 |
| N06 | N-flip | body | `0 ≥ ((((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (` | `0 ≥ ((((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (` | 469 |
| N07 | N-drop-neg | negation | `∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3` | `∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3` | 617 |
| N08 | N-drop-neg | negation | `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : F` | `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : F` | 98 |
| Dm01 | D-mono-half | body | `(((11 : ℝ) / (20 : ℝ)))` | `((-1 : ℝ) * lam + (((11 : ℝ) / (20 : ℝ))))` | 42 |
| Dm02 | D-mono-half | body | `((1 : ℝ) / (2 : ℝ))` | `((-1 : ℝ) * lam * x + ((1 : ℝ) / (2 : ℝ)))` | 42 |
| Dm03 | D-mono-half | body | `((1 : ℝ) / (2 : ℝ))` | `(lam * x + ((1 : ℝ) / (2 : ℝ)))` | 31 |
| Dm04 | D-mono-half | body | `((1 : ℝ) / (2 : ℝ))` | `((-1 : ℝ) * lam + ((1 : ℝ) / (2 : ℝ)))` | 38 |

## 3. The whole Python population (125 bases: the eligible writer texts and every population reference statement; every plant every rule of the rerun allows, 12059 plants)

Regenerated by `key.py --check` only (the slow part, half an hour on this VM; the fast tests leave this section out).

| rule arm | parameters | hypothesis | body | negation |
|---|---:|---:|---:|---:|
| C-map | 0 | 0 | 2466 | 0 |
| D-half | 0 | 37 | 0 | 0 |
| D-mono-half | 0 | 0 | 10 | 0 |
| D-open | 0 | 74 | 0 | 0 |
| N-drop-neg | 0 | 0 | 0 | 28 |
| N-flip | 0 | 0 | 4 | 0 |
| O-shift | 0 | 0 | 9227 | 0 |
| O-swap | 0 | 0 | 96 | 0 |
| Q-a | 89 | 0 | 0 | 0 |
| Q-b | 0 | 0 | 0 | 28 |

Exceptions (no site): none.

## 4. Alpha-equivalence check (plant4 check h)

Every plant of every rule on the whole Python population (125 bases: the eligible writer texts and every population reference statement), against its base, on the plant's tree: equal up to renaming bound variables, the names of one ∀ / ∃ binder group renamed among themselves in any order (`plant4.alpha_equivalent`; a `fun` group's order counts). Hits under the rules now: 0.

For the record, plant.py's O-swaps that rule g (no swap of one ∀ / ∃ binder group) removes, all alpha-equivalent to their base (4):

- pilot 1 w07: O-swap, leaf 2: -(uR - uL) * (((uL ^ 2 + uR ^ 2) / 4 - (uR - uL) / (
- reference benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", : O-swap, leaf 2: (((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))
- reference schemes/broken-burgers-roe-no-entropy-fix.json #4: O-swap, leaf 2: (((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))
- reference benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0: O-swap, leaf 2: (((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))

## 5. The rule fixes and the rerun's draw

Rule g (O-swap) and dropping rule a (D on a refutation base) remove exactly two candidates the rerun drew: O08 (the only O candidate of cluster cl60, pilot 1 w07) and D01 (the only D candidate of cluster cl59, pilot 1 w02). Each was its cluster's only candidate in its arm, so the cluster leaves the seeded cluster shuffle (O: 9 -> 8 clusters; D: 6 -> 5, and D's rule cycle goes from 3 arms to 2), and the same seed then orders and picks the other clusters differently. The draw is NOT the rerun's minus O08 and D01: per the brief we stopped before any Lean run, did not regenerate the v4 outputs (results.json, truth.json, supply.json, d_shrink.json, PROBE.md, SHA256SUMS stay the rerun's record of the rules as they ran), and report what moved.

Arms whose drawn plants are unchanged (ids, rules, texts): C, D-mono, N, Q-a, Q-b.

Rerun plants no longer drawn:

- O01 (O-swap, pilot 1 w01)
- O02 (O-shift, pilot 2 w02)
- O03 (O-swap, pilot 1 w08)
- O04 (O-shift, pilot 2 w06)
- O06 (O-shift, pilot 1 w06)
- O07 (O-swap, pilot 1 w02)
- O08 (O-swap, pilot 1 w07)
- D01 (D-shrink, pilot 1 w02)
- D06 (D-half, pilot 2 w07)
- D07 (D-open, pilot 1 w06)

Plants drawn now that the rerun did not draw (no label was run on them; each is a pair of the rerun's pool, so its truth entry, keyed by unit and text, is in `lean/truth-<arm>.json`):

- O01 (O-swap, pilot 2 w07): leaf 2: w 2 - nu * ((w 2 + (1 - nu) / 2 * (max 0 (min (w 3 -: `w 1 ↔ w 2` -> `w 2 ↔ w 1`
- O02 (O-shift, pilot 1 w08): leaf 0: -lam * (((101 / 100 : ℝ) * (u0 ^ 2 + up1 ^ 2) / 4 - : `up1` -> `u0`
- O03 (O-swap, pilot 2 w02): leaf 2: (w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((w 2 - nu *: `w 1 ↔ w 2` -> `w 2 ↔ w 1`
- O04 (O-shift, pilot 2 w06): leaf 0: - (lam * (((u0 ^ 2 + up1 ^ 2) / 4 - (up1 - u0) / (2 : `u0` -> `um1`
- O05 (O-swap, pilot 1 w02): leaf 2: w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((: `w 1 ↔ w 2` -> `w 2 ↔ w 1`
- O06 (O-shift, pilot 1 w06): leaf 2: w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1): `w 2` -> `w 3`
- O08 (O-shift, pilot 1 w09): leaf 2: w 2 - nu * (w 2 - w 1); occurrence 2 of w 1: `w 1` -> `w 2`
- D03 (D-open, pilot 1 w06): upper endpoint: nu ≤ 1: `nu ≤ 1` -> `<`
- D05 (D-open, pilot 2 w07): lower endpoint: 0 ≤ nu: `0 ≤ nu` -> `<`
- D06 (D-half, pilot 1 w03): upper endpoint: nu ≤ 1: `1` -> `(1 / 2)`

Same plant, new id: O05 -> O07, D04 -> D01, D08 -> D02, D05 -> D04, D03 -> D07, D02 -> D08.

What regenerating the v4 outputs under these rules would take (not done): (1) labels for the new O and D plants (probe.py keys a label cache by the arm's whole id -> text map, so as written it reruns the O and D label batches); (2) probe.py's cache keys hold the git tree of `seeded-referee/harness/`, which this change moves (referee_bundles.py), so as written it refuses every label and truth cache, all arms; (3) probe.py still calls rule a's code (the store units, the `store` argument, the D-refutation exclusions, d_shrink.json) and its prose (rules a-f, the O08 / D01 notes, the reading) describes rule a.

## 6. Supply under the rules now (Python only; rerun -> now)

Regenerated by `key.py --check` only (it parses every candidate of the population; the fast tests leave this section out). Pool pairs: every (base, site) pair of the arm's pool, as `supply.json` counts them; population: the 108 reference statements as bases.

| arm | pool pairs | population bases | population pairs |
|---|---:|---:|---:|
| O | 176 -> 175 | 33 -> 30 | 1058 -> 1055 |
| C | 49 | 98 | 527 |
| D | 22 -> 21 | 16 -> 15 | 46 -> 45 |
| Q-a | 7 | 82 | 82 |
| Q-b | 6 | 6 | 6 |
| N | 30 | 26 | 29 |
| D-mono | 10 | 5 | 10 |
