# Pilot 2 (run s2): reader A's located reads (PREREG-S section 7 (d))

Written 2026-12-15 ~18:20 UTC, before seeing reader B's. Inputs read: `runs/pilot2/writer/s2/statements.json`,
`equiv.json` (route only), and the reference text as C1 stores it (`harness/controls-v3c/c1_statements.json`, same
reference keys). No referee data exists.

## w01 — `schemes/limiters/broken-advection-superbee-monotone.json #2` (refutation, monotonicity); route UNDECIDED

**Label: MATCH.** Direction: none.

Located differences (all equivalences, none changes the proposition):
1. Hypotheses on lam. Fresh: `0 < lam → |lam| ≤ 1 →`. Reference: `0 < lam → (-1 : ℝ) ≤ (1 : ℝ) * lam → (1 : ℝ) * lam ≤ (1 : ℝ) →`.
   `|lam| ≤ 1 ↔ -1 ≤ lam ∧ lam ≤ 1` (abs_le), and curried vs one hypothesis is the same. Equal hypothesis sets.
2. The limited slope. Fresh writes min/max directly:
   `A = max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))` (= minmod(2Δ+, Δ-)),
   `B` the same with `(w 3 - w 2)` and `(2 * (w 2 - w 1))` (= minmod(Δ+, 2Δ-)), slope `max 0 (max A B) + min 0 (min A B)`
   (superbee's maxmod). The reference writes the same tree with `max a b = ((a+b) + Real.sqrt ((a-b)^2))/2`,
   `min a b = ((a+b) - Real.sqrt ((a-b)^2))/2`, `max 0 X = ((0 + X) + Real.sqrt ((0 - X)^2))/2`, `min 0 X` likewise
   with `-`. Since `Real.sqrt (t^2) = |t|`, each sqrt form equals the min/max it encodes, leaf by leaf; the tree
   shapes (minmod twice, then maxmod with 0) are the same. Left slope uses `w 2, w 1, w 0` in both.
3. Coefficients: fresh `w 2 + (1 - lam) / 2 * σ`; reference `(1 : ℝ) * (w 2) + ((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - (1 : ℝ) * lam) * σ`. Equal.
Outer form `¬ (∀ lam, … → Scheme.MonotoneVec (fun w : Fin 5 → ℝ => w 2 - lam * (F₊ - F₋)))` identical.
Sqrt watch: here the REFERENCE has sqrt and the fresh text has plain max/min (the reverse of the watch item's case).
Why the harness stopped: one differing hypothesis leaf (`leaves_differ 1`) plus a sqrt-heavy reference; not a
meaning difference.

## w03 — `schemes/broken-burgers-roe-no-entropy-fix.json #7` (refutation, monotonicity); route STRUCTURE_DIFFERS

**Label: MATCH.** Direction: none.

Located difference (one):
1. The state predicate of `MonotoneOn3`. Fresh: `(fun u : ℝ => lam * |u| ≤ 1)`. Reference:
   `(fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ)))`, i.e. `-1 ≤ lam * x ≤ 1`, i.e.
   `|lam * x| ≤ 1`. With `0 < lam` (a hypothesis in scope in both, before `MonotoneOn3`), `|lam * x| = lam * |x|`,
   so the two predicates are equal as functions for every lam the statement quantifies over, and `MonotoneOn3 P f ↔
   MonotoneOn3 P' f` by congruence. This is exactly equiv's `connective ≤ vs ∧` detail.
Update function: fresh `u0 - lam * (((u0 ^ 2 + up1 ^ 2) / 4 - Real.sqrt (((u0 + up1) / 2) ^ 2) * (up1 - u0) / 2) - (…um1, u0…))`
equals the reference's term for term (`a * b / 2 = (a * b) / 2`; `^ 2` with ℕ exponent in both).
Sqrt watch: sqrt appears in the flux of BOTH texts (the Roe speed |avg|), so it is not a fresh-sqrt-vs-no-sqrt leaf;
the differing leaf (the predicate) uses `|·|` in the fresh text, not sqrt. The unit is routed, so the
symmetric-gate trigger (on UNDECIDED) is not engaged by it either way.

## Atoms
None (no MISMATCH, no OS-FALSE).

## Numerical cross-check (tested, not proved; supports the reads above, does not replace them)
A small parser (`/tmp/jreads/leval.py`, my scratch, not in the repo) evaluated both update bodies as written,
Real.sqrt included. w01: max |reference − fresh| = 4.4e-16 over 5,000 random (w, lam) samples, lam up to 1.2;
both give 13/8 at (0,1,2,2,2) and 3/2 at (1,1,2,2,2), lam = 1/2, which is the writer's witness. w03: max difference
0 over 20,000 samples; both give 1 at (−1,1,1) and 1/2 at (0,1,1), lam = 1. The predicate and hypothesis
equivalences (abs_le; |lam·x| = lam·|x| for lam > 0) are one-line algebra and were not sampled.
