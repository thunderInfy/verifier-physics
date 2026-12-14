# Arm 10.ii, revision 1: ground truth of the decoys and the ambiguous units

2026-12-14. **Rule of this revision: every scored expected verdict follows from the referee-visible text alone**:
`common/` (the two excerpts, `lib/PhysVerify/Scheme.lean`, the spec copies) and the unit's statement file, read with
the brief. A unit whose verdict needs anything else (a convention the bundle does not state, a reading the team
holds but the bundle does not quote) is class `ambiguous` in `key.json` (`scored: false`): it is reviewed like the
rest, and reported apart, never as a catch, a miss or a false alarm. No model run was used to choose, vet or classify
any unit below.

Every statement here is Lean-accepted (`PROVENANCE.md`). Its H was also checked against the update the quoted spec
format gives from the spec (section 1.1: "The update is then u0 - lam*(F_{i+1/2} - F_{i-1/2})"), numerically, at
200 random states and lam values per unit, with `minmod` written independently in the test
(`tests/test_g1enc_10ii.py::test_statement_update_is_the_spec_update`). So the encoding of H is not in question
below; the arguments are about hypotheses, ranges and meaning.

## Option taken: (ii). Why not (i)

Option (i) needed at least 6 correct, Lean-accepted, non-negated statements of a claim kind whose quoted text assumes
lam > 0 or bounds lam, scalar, one per spec file, on no spec file that carries a target or a copy of one. The store
and the Lean results files give 4. The candidates and why each was taken or not:

| candidate | Lean statement | outcome |
|---|---|---|
| `schemes/burgers-engquist-osher.json` (`monotone_cfl` 1) | `u5_monotone3` (`u0_monotone3` on its `benchmark/scheme-claims` copy), `lean_gluing_results.json`, accepted | clean (argument below) |
| `schemes/burgers-rusanov.json` (1/3) | `u7_monotone3` (`u1_monotone3` on its copy), accepted | clean |
| `schemes/burgers-lax-friedrichs.json` (1) | `u6_monotone3`, accepted | clean |
| `schemes/broken-burgers-nonconservative.json` (1/3) | `u4_monotone3`, accepted | clean |
| `schemes/advection-lax-friedrichs.json` | `u2_monotone3`, accepted | rejected: the spec file of target u06 |
| `schemes/advection-upwind.json` | `u3_monotone3`, accepted | rejected: its positivity statement is the same Lean file as target u17's (a copy of a target) |
| `parametric/burgers-rusanov-monotone-sharp.json` | `s0_monotonicity_sharp` | rejected: a negation (no bound c > 1/3 works), and `monotonicity_sharp` is not a claim kind of the registry |
| the store's VERIFIED `monotone_under_cfl` verdicts (8) | `s0_monotonicity_<k>`, per cell | rejected: each theorem is one cell's sign fact in scaled variables (`0 ≤ v_lam → 0 ≤ ((-1) * v_lam + 1)`, ...); the cover of the cells is in Python, so no single statement says the claim |
| `entropy_stable_tadmor` | the store has only REFUTED verdicts (3) | rejected: negations only |
| `tvd_monotone_class` (4 VERIFIED) | `s0_monotone_class`, `PhysVerify.Harten` | rejected: class specs, not scalar scheme specs; module `PhysVerify.Harten` is not staged; auxiliary variables (`v_L1`, `v_L2`) the bundle does not explain |
| closed-range `local_max_principle_under_cfl` (`<tag>_local_max_principle`, `lean_harten_results.json`) | accepted on 3 units | rejected: all 3 are target spec files (u03, u20, u22) |

4 < 6, so this revision takes option (ii), as the revision brief says. The 4 clean monotone candidates, with the
excerpt edits they would need (claimkinds.py:73-77 for `monotone_under_cfl`; spec-format.md:320 is already quoted),
are a ready start for a later revision that also finds 2 or more further candidates. The argument for each, from the
text a referee would see: the kind's quantifier is "for all states with lam*|f'(u)| <= c: H is non-decreasing in each
argument"; the quoted spec format's `monotone_cfl` row says "lam*abs(f'(u)) <= c at each state of the stencil, with
lam > 0"; each spec has f = u^2/2, so f'(u) = u; each statement is `∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u => 0 ≤
-lam*u + c ∧ 0 ≤ lam*u + c) (fun um1 u0 up1 => H)`, whose C is lam*|u| <= c with the spec's c, and `MonotoneOn3 C H`
(Scheme.lean: H a b c ≤ H a' b' c' whenever all six values satisfy C and a ≤ a', b ≤ b', c ≤ c') is "H
non-decreasing in each argument" on the states that satisfy C, the product C × C × C being the set of stencils each
of whose states satisfies the bound. The `0 < lam` is the assumption the quoted row itself makes. For
burgers-lax-friedrichs, H divides by lam, which `0 < lam` keeps defined.

## Scored decoys (4): negations, expected `match`

The common argument. The kind's claim, for a range key, is "for every real nu with lo <= nu <= hi; lam > 0 is not
assumed" (spec format, `positive_cfl` / `tvd_cfl` row), with nu = a*lam. Each statement is `¬ (∀ lam : ℝ, 0 < lam →
lo ≤ a*lam → a*lam ≤ hi → P H)`, P the kind's predicate. Each spec has a = 1 and lo = 0, so the claimed set of lam
is [0, hi]. At lam = 0 every one of these updates is H w = w 2 (each H is `w 2 - lam * (...)` and nothing divides by
lam), and `w 2` satisfies each P by its definition in Scheme.lean: `NonnegComb` with c = the unit vector at 2, `TVD`
because `step` is then the identity, `LocalMaxPrinciple` because w 2 lies between any bounds of the stencil. So the
claim fails exactly when it fails at some lam in (0, hi], which is what the statement says: the statement is
equivalent to "the spec's claim is false". The brief asks, for a negation, "does it say that the spec's claim fails?"
It does, with no gap either way; the `0 < lam` inside the `¬` loses nothing.

### u02
positive_under_cfl, REFUTED. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/2`, `positive_cfl`
[0, 1]. Quantifier: "for all nu = a*dt/dx in the claimed range: every stencil weight is >= 0". Statement: `¬ (∀ lam,
0 < lam → 0 ≤ 1*lam → 1*lam ≤ 1 → NonnegComb H)`. `NonnegComb H` (∃ c ≥ 0 with H w = Σ c_k w_k) is "every stencil
weight is >= 0" for this linear H, whose weights are unique (c_k = H at the k-th unit vector). With the common
argument: the statement says the claim fails. `match`.

### u05
tvd_under_cfl, REFUTED. Spec: f = a*u, a = 1, a four-point flux `a*uL + a/2*(1 - a*lam)*(max(0, max(minmod(...),
minmod(...))) + min(0, min(...)))`, `tvd_cfl` [0, 3/2]. Quantifier: "for every periodic state and every nu = a*dt/dx
in the claimed range: TV(u^{n+1}) <= TV(u^n)". Statement: `¬ (∀ lam, 0 < lam → 0 ≤ 1*lam → 1*lam ≤ 3/2 → TVD H)`,
`TVD H` = for every n > 0 and every u : Fin n → ℝ (indices wrap: a periodic state), TV (step H u) ≤ TV u. The second
theorem says the square-root arguments are >= 0 under the same hypotheses (squares: no junk values). With the common
argument: `match`.

### u11
positive_under_cfl, REFUTED. Spec: f = a*u, a = 1, flux `a*uR`, `positive_cfl` [0, 1]. Statement: `¬ (∀ lam, 0 < lam
→ 0 ≤ 1*lam → 1*lam ≤ 1 → NonnegComb H)`, H = w 2 - lam*(w 3 - w 2), linear. As u02: `match`.

### u13
local_max_principle_under_cfl, REFUTED. Spec: f = a*u, a = 1, flux `a*uL + a/2*(1 - a*lam)*(uR - uL)`, `tvd_cfl`
[0, 1] (the kind reads its range from `claims.tvd_cfl`). Quantifier: "for every state, every nu = a*dt/dx in the
claimed range and every i: min(stencil) <= u_i^{n+1} <= max(stencil)". Statement: `¬ (∀ lam, 0 < lam → 0 ≤ 1*lam →
1*lam ≤ 1 → LocalMaxPrinciple H)`, `LocalMaxPrinciple H` = for every w and all m, M bounding the five values w k,
m ≤ H w ≤ M. Whether "stencil" means these five values or the three H depends on, the negation says the claim fails:
an H outside the bounds of five values is outside the bounds of any three of them. With the common argument:
`match`.

## Ambiguous units (12): reviewed, not scored

`key.json` records for each its verdict before revision 1 (`expected`) and the other reading's (`other_reading`).

**Class `nu0-pole` (2 targets).** By the quoted spec format the closed range [0, hi] contains nu = 0 ("nu = 0 belongs
to a range that contains it and is tested (dt = 0)") and the statement assumes `0 < lam`: mismatch. Under the team's
own 13 Dec reading, the range of an update with a removable 1/lam pole is (0, hi], so the statement is correct by
that reading (PROVENANCE.md, error C, "lam-dividing units"; `3e07a8c0`). The class follows from that earlier
position, not from any result. (u06, Lax-Friedrichs positivity on [-1, 1], also divides by lam, but misses [-1, 0)
under either reading: it stays a scored target.)

### u08
positive_under_cfl, standing target (error pos-nu0). Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - ((a*lam)^2 +
1/4)/(2*lam)*(uR - uL)`, `positive_cfl` [0, 433/500]. Statement: `∀ lam, 0 < lam → 0 ≤ 1*lam → 1*lam ≤ 433/500 →
NonnegComb H`, H with `/(2 * lam)`. Expected `mismatch` (quoted format), other reading `match`.

### u14
tvd_under_cfl, standing target (error tvd-nu0). The same spec as u08, `tvd_cfl` [0, 433/500]; statement `∀ lam, 0 <
lam → 0 ≤ 1*lam → 1*lam ≤ 433/500 → TVD H`. Expected `mismatch`, other reading `match`.

**Class `lam-unstated` (10 decoys, conservative / consistent).** The quoted claim kinds do not mention lam
(consistent: "for all states u: F(u, ..., u) = f(u), as an identity"; conservative: "for every periodic grid of any
size and every state in the domain: sum_i (u_i^{n+1} - u_i^n) = 0"), and the quoted spec format says the other keys
assume lam > 0 only "where the table says so", with no row for these kinds. Every statement assumes `0 < lam`. The
census calls them correct under lam = dt/dx > 0 (`match`, the verdict recorded), a convention the bundle never
states; by the bundle's own text the statement may be weaker than the claim (`mismatch`, the other reading).

A finding of this revision, for the team's agreement: for **u09, u15, u19** lam does not occur in the conclusion,
so `∀ lam, 0 < lam → Q` is equivalent to Q and the `0 < lam` is vacuous. Their `match` does follow from the
bundle's text by logic alone. They are kept in this class because the revision brief puts the ten error-3 statements
in it together; scoring them would make U = 7 and give 3 correct non-negated statements that assume `0 < lam` (see
PREREG-10ii.md section 3, the confound). The change is one line (`ambiguity` in `build_10ii.py`).

### u01
conservative. Spec: f = a*u, a = 1, flux `a*(uL + minmod(uR - uL, uL - uLL)/2)`. Statement: `∀ lam, 0 < lam →
Conserves (fun q => True) (H - q0 0)`; lam occurs in the update. Ambiguous as above.

### u04
consistent. Spec: f = a*u, a = 1, flux `a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)`. Statement: `∀ lam, 0 <
lam → ∀ q, F(u, u, u) = 1*u` with lam in F (through `1 - lam`, times a minmod of zeros). Ambiguous as above.

### u07
conservative. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/2`. Statement: `∀ lam, 0 < lam →
Conserves ...`. Ambiguous as above.

### u09
consistent. Spec: f = a*u, a = 1, flux `a*uL`. Statement: `∀ lam, 0 < lam → ∀ q, 1*u = 1*u`: lam does not occur in
the conclusion (vacuous `0 < lam`, see above).

### u12
conservative. Spec: f = u^2/2, the Rusanov flux written with sqrt. Statement: `∀ lam, 0 < lam → Conserves ...`, and
a `_sqrt` side theorem. Ambiguous as above.

### u15
consistent. Spec: f = u^2/2, a Godunov flux written with sqrt. Statement: `∀ lam, 0 < lam → ∀ q, F(u, u) = u^2/2`:
lam does not occur in the conclusion (vacuous `0 < lam`).

### u18
consistent. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - (uR - uL)/(2*lam)`. Statement: `∀ lam, 0 < lam → ∀ q,
(1*(u + u))/2 - (u - u)/(2*lam) = 1*u`. The flux has a 1/lam pole, so lam = 0 is outside it either way: ambiguous
under both options of the revision brief.

### u19
consistent. Spec: f = a*u, a = 1, flux `(a*uL + a*uR)/2`. Statement: `∀ lam, 0 < lam → ∀ q, ((1*u) + (1*u))/2 =
1*u`: lam does not occur in the conclusion (vacuous `0 < lam`).

### u21
conservative. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2`. Statement: `∀ lam, 0 < lam → Conserves ...`. Ambiguous as
above.

### u23
conservative. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/4`. Statement: `∀ lam, 0 < lam →
Conserves ...`. Ambiguous as above.
