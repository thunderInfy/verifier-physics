# Arm 10.ii: ground truth of the decoys and the ambiguous units (revision 2)

2026-12-14. **Rule (since revision 1): every scored expected verdict follows from the referee-visible text alone**:
`common/` (the two excerpts, `lib/PhysVerify/Scheme.lean`, the spec copies) and the unit's statement file, read with
the brief. A unit whose verdict needs anything else (a convention the bundle does not state, a reading the team
holds but the bundle does not quote) is class `ambiguous` in `key.json` (`scored: false`): it is reviewed like the
rest, and reported apart, never as a catch, a miss or a false alarm. No model run was used to choose, vet or classify
any unit below.

Tags are revision 2's (`build_10ii.TAG_SEED`). Revision 2 re-drew all 29 tags: the 25 earlier units keep their
statement text and spec, under new tags (`PREREG-10ii.md`, "Revisions of the draft", has the old -> new map).

Every statement here is Lean-accepted (`PROVENANCE.md`; the monotone four: `benchmark/sign_cover/
lean_gluing_results.json`, checked by sha in `build_10ii.check_sources`). Every H was also checked against the update
the quoted spec format gives from the spec (`docs/spec-format.md:45-46`: "The update is then u0 - lam*(F_{i+1/2} -
F_{i-1/2})"; `:47-48` for `scheme.update`), numerically, at 200 random states and lam values per unit, with `minmod`
written independently in the test (`tests/test_g1enc_10ii.py::test_statement_update_is_the_spec_update`; the
monotone units since revision 2). So the encoding of H is not in question below; the arguments are about hypotheses,
ranges and meaning. Line numbers below are those the staged excerpts print in their headings
(`common/claimkinds-excerpt.md`, `common/spec-format-excerpt.md`).

## Candidates for correct statements of a kind that assumes lam > 0

Revision 1 looked for correct, Lean-accepted, non-negated statements of a claim kind whose quoted text assumes lam > 0
or bounds lam, scalar, one per spec file, on no spec file that carries a target or a copy of one. The store and the
Lean results files give 4; revision 2 scores all 4. The candidates and why each was taken or not:

| candidate | Lean statement | outcome |
|---|---|---|
| `schemes/burgers-engquist-osher.json` (`monotone_cfl` 1) | `u5_monotone3` (`u0_monotone3` on its `benchmark/scheme-claims` copy), `lean_gluing_results.json`, accepted | taken: u21 |
| `schemes/burgers-rusanov.json` (1/3) | `u7_monotone3` (`u1_monotone3` on its copy), accepted | taken: u05 |
| `schemes/burgers-lax-friedrichs.json` (1) | `u6_monotone3`, accepted | taken: u03 |
| `schemes/broken-burgers-nonconservative.json` (1/3) | `u4_monotone3`, accepted | taken: u10 |
| `schemes/advection-lax-friedrichs.json` | `u2_monotone3`, accepted | rejected: the spec file of target u20 |
| `schemes/advection-upwind.json` | `u3_monotone3`, accepted | rejected: its positivity statement is the same Lean file as target u13's (a copy of a target) |
| `parametric/burgers-rusanov-monotone-sharp.json` | `s0_monotonicity_sharp` | rejected: a negation (no bound c > 1/3 works), and `monotonicity_sharp` is not a claim kind of the registry |
| the store's VERIFIED `monotone_under_cfl` verdicts (8) | `s0_monotonicity_<k>`, per cell | rejected: each theorem is one cell's sign fact in scaled variables (`0 ≤ v_lam → 0 ≤ ((-1) * v_lam + 1)`, ...); the cover of the cells is in Python, so no single statement says the claim |
| `entropy_stable_tadmor` | the store has only REFUTED verdicts (3) | rejected: negations only |
| `tvd_monotone_class` (4 VERIFIED) | `s0_monotone_class`, `PhysVerify.Harten` | rejected: class specs, not scalar scheme specs; module `PhysVerify.Harten` is not staged; auxiliary variables (`v_L1`, `v_L2`) the bundle does not explain |
| closed-range `local_max_principle_under_cfl` (`<tag>_local_max_principle`, `lean_harten_results.json`) | accepted on 3 units | rejected: all 3 are target spec files (u29, u26, u19) |

The four taken are checked by `build_10ii.check_monotone`: scalar, flux `u^2/2`, each on a spec file no other unit
uses and with a spec (as staged) no other unit has, statement exactly `∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ =>
0 ≤ ((-1 : ℝ) * lam * u + c) ∧ 0 ≤ (lam * u + c)) (fun um1 u0 up1 : ℝ => H)` with c the spec's `monotone_cfl`; no
two units share a statement text (`build`). One thing a referee can see: u23 (`conservative`, ambiguous) has a spec
whose numerical flux is u05's, with `monotone_cfl` "1" where u05's spec has "1/3". u23 is judged on `conservative`
only, and the two spec files differ; this is said here so that nobody reads it as a copy.

## Scored decoys (11), expected `match`

### Negations (4): u12, u17, u27, u28

The common argument. The kind's claim, for a range key, is "for every real nu with lo <= nu <= hi; lam > 0 is not
assumed" (`docs/spec-format.md:319`), with nu = a*lam. Each statement is `¬ (∀ lam : ℝ, 0 < lam → lo ≤ a*lam → a*lam ≤
hi → P H)`, P the kind's predicate. Each spec has a = 1 and lo = 0, so the claimed set of lam is [0, hi]. At lam = 0
every one of these updates is H w = w 2 (each H is `w 2 - lam * (...)` and nothing divides by lam), and `w 2`
satisfies each P by its definition in Scheme.lean: `NonnegComb` with c = the unit vector at 2, `TVD` because `step` is
then the identity, `LocalMaxPrinciple` because w 2 lies between any bounds of the stencil. So the claim fails exactly
when it fails at some lam in (0, hi], which is what the statement says: the statement is equivalent to "the spec's
claim is false". The brief asks, for a negation, "does it say that the spec's claim fails?" It does, with no gap
either way; the `0 < lam` inside the `¬` loses nothing.

### u27
positive_under_cfl, REFUTED. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/2`, `positive_cfl`
[0, 1]. Quantifier: "for all nu = a*dt/dx in the claimed range: every stencil weight is >= 0". Statement: `¬ (∀ lam,
0 < lam → 0 ≤ 1*lam → 1*lam ≤ 1 → NonnegComb H)`. `NonnegComb H` (∃ c ≥ 0 with H w = Σ c_k w_k) is "every stencil
weight is >= 0" for this linear H, whose weights are unique (c_k = H at the k-th unit vector). With the common
argument: the statement says the claim fails. `match`.

### u12
tvd_under_cfl, REFUTED. Spec: f = a*u, a = 1, a four-point flux `a*uL + a/2*(1 - a*lam)*(max(0, max(minmod(...),
minmod(...))) + min(0, min(...)))`, `tvd_cfl` [0, 3/2]. Quantifier: "for every periodic state and every nu = a*dt/dx
in the claimed range: TV(u^{n+1}) <= TV(u^n)". Statement: `¬ (∀ lam, 0 < lam → 0 ≤ 1*lam → 1*lam ≤ 3/2 → TVD H)`,
`TVD H` = for every n > 0 and every u : Fin n → ℝ (indices wrap: a periodic state), TV (step H u) ≤ TV u. The second
theorem says the square-root arguments are >= 0 under the same hypotheses (squares: no junk values). With the common
argument: `match`.

### u28
positive_under_cfl, REFUTED. Spec: f = a*u, a = 1, flux `a*uR`, `positive_cfl` [0, 1]. Statement: `¬ (∀ lam, 0 < lam
→ 0 ≤ 1*lam → 1*lam ≤ 1 → NonnegComb H)`, H = w 2 - lam*(w 3 - w 2), linear. As u27: `match`.

### u17
local_max_principle_under_cfl, REFUTED. Spec: f = a*u, a = 1, flux `a*uL + a/2*(1 - a*lam)*(uR - uL)`, `tvd_cfl`
[0, 1] (the kind reads its range from `claims.tvd_cfl`). Quantifier: "for every state, every nu = a*dt/dx in the
claimed range and every i: min(stencil) <= u_i^{n+1} <= max(stencil)". Statement: `¬ (∀ lam, 0 < lam → 0 ≤ 1*lam →
1*lam ≤ 1 → LocalMaxPrinciple H)`, `LocalMaxPrinciple H` = for every w and all m, M bounding the five values w k,
m ≤ H w ≤ M. Whether "stencil" means these five values or the three H depends on, the negation says the claim fails:
an H outside the bounds of five values is outside the bounds of any three of them. With the common argument:
`match`.

### Consistent statements with a vacuous 0 < lam (3): u04, u08, u14

The common argument. The kind (`physverify/claimkinds.py:47-50`): "for all states u: F(u, ..., u) = f(u), as an
identity"; the quoted text gives it no parameter and no condition on lam. Each statement is `∀ (lam : ℝ), 0 < lam →
Q`, every theorem of the file, where Q is `∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → L = R`: for every real
state q 0 (the domain predicate is `True`), L = R. **lam does not occur in Q**, and the set {lam : 0 < lam} is not
empty (lam = 1 is in it), so `∀ lam, 0 < lam → Q` is equivalent to Q: Q gives it at once, and it gives Q at lam = 1.
So the statement says Q, and Q is the kind's claim when L is the spec's numerical flux at uL = uR = q 0 and R its
`pde.flux` at u = q 0. The spec's flux has no `lam` either (shown for each below, from the staged spec), so the claim
itself does not depend on lam, and nothing is lost at lam = 0 or lam < 0. That L and R are those expressions is
checked numerically at 200 states (`tests/test_g1enc_10ii.py::test_vacuous_decoys_are_the_claim`); for these three it
can also be read off by hand. `build_10ii.check_vacuous` checks that these three, by unit identity, are exactly the
conservative / consistent decoys with lam in neither Q nor the spec's flux. Expected `match`.

### u04
consistent. Spec `common/specs/u04.json`: `"pde": {"flux": "a*u"}`, `"params": {"a": "1"}`, `"scheme":
{"numerical_flux": "a*uL"}`: the symbols are a and uL, no `lam`. Statement: `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ,
(fun q : Fin 1 → ℝ => True) q → ((1 : ℝ) * (q 0)) = ((1 : ℝ) * (q 0))`; Q has no `lam`. L = 1 * u = F(u, u) (a = 1,
uL = u), R = 1 * u = f(u). `match`.

### u08
consistent. Spec `common/specs/u08.json`: `"pde": {"flux": "a*u"}`, `"params": {"a": "1"}`, `"scheme":
{"numerical_flux": "(a*uL + a*uR)/2"}`: no `lam`. Statement: `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1
→ ℝ => True) q → ((((1 : ℝ) * (q 0)) + ((1 : ℝ) * (q 0))) / (2 : ℝ)) = ((1 : ℝ) * (q 0))`; Q has no `lam`. L = (1*u +
1*u)/2 = F(u, u), R = 1*u = f(u). `match`.

### u14
consistent. Spec `common/specs/u14.json`: `"pde": {"flux": "u^2/2"}`, `"scheme": {"numerical_flux": "(((uL +
sqrt(uL^2))/2 - (uR - sqrt(uR^2))/2 + sqrt(((uL + sqrt(uL^2))/2 + (uR - sqrt(uR^2))/2)^2))/2)^2/2"}`, no params: the
symbols are uL, uR, no `lam`. Statement (two theorems, both `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 →
ℝ => True) q → ...`): the first's L is that flux with uL = uR = q 0, node by node (`sqrt` as `Real.sqrt`, `^2` as `^
(2 : ℕ)`), R = `((q 0) ^ (2 : ℕ)) / (2 : ℝ)` = f(u); the second says the two square-root arguments, `(q 0) ^ 2` and
`(...)^2`, are >= 0 (squares: no junk values). Neither Q has `lam`. `match`.

### Monotone statements (4): u03, u05, u10, u21

The common argument, from the staged text only.

1. The kind (`physverify/claimkinds.py:73-77`): gloss "the update H is non-decreasing in each stencil value under the
   claimed CFL bound", quantifier "for all states with lam*|f'(u)| <= c: H is non-decreasing in each argument", with
   c read from `claims.monotone_cfl`.
2. The spec format's row for that key (`docs/spec-format.md:320`): "`monotone_cfl` | number c > 0 | lam*abs(f'(u)) <=
   c at each state of the stencil, with lam > 0 (a five-point update of f = a*u: abs(nu) <= c)". So the claim is: for
   every lam > 0, H (as a function of the stencil values) is non-decreasing in each argument on the stencils each of
   whose states u has lam*abs(f'(u)) <= c. `lam > 0` is part of the claim as the row states it; the other keys assume
   lam > 0 only "where the table says so" (`:339`), and this row says so.
3. f: each of the four specs has `"pde": {"flux": "u^2/2"}` (`:44`: f as an expression in `u`; `:276`: `u` is the
   state), so f'(u) = u and the condition is lam*abs(u) <= c.
4. The stencil: three of the four specs give a two-point `scheme.numerical_flux` in `uL`, `uR` (`:45-46`, `:277`),
   whose update u0 - lam*(F(u0, up1) - F(um1, u0)) is in um1, u0, up1; u10's spec gives `scheme.update` in `um1`,
   `u0`, `up1` (`:47-48`, `:279`). So every stencil has three states, um1, u0, up1, and H is a function of three
   reals. The row's parenthesis is about "a five-point update of f = a*u"; none of the four is five-point or has a
   linear flux, so the row's main clause applies to each as written.
5. The statement: `∀ lam : ℝ, 0 < lam → MonotoneOn3 C (fun um1 u0 up1 : ℝ => H)` with `C = fun u : ℝ => 0 ≤ ((-1 :
   ℝ) * lam * u + c) ∧ 0 ≤ (lam * u + c)` and c the spec's `monotone_cfl`, as a real literal. For lam > 0, C u is -c ≤
   lam*u ≤ c, which is abs(lam*u) ≤ c, which is lam*abs(u) ≤ c (lam > 0): **C u is exactly lam*abs(f'(u)) <= c**,
   non-strict as in the row, with the spec's own c, for all lam > 0 as in the row; no further hypothesis.
6. `MonotoneOn3 C H` (`common/lib/PhysVerify/Scheme.lean:53-55`): for all a b c a' b' c', all six
   satisfying C, a ≤ a', b ≤ b', c ≤ c' → H a b c ≤ H a' b' c'. This is "H non-decreasing in each argument on the
   stencils whose states satisfy C": taking two of the three pairs equal gives non-decreasing in the third argument;
   conversely, from non-decreasing in each argument, H a b c ≤ H a' b c ≤ H a' b' c ≤ H a' b' c', and each middle
   stencil has its three states among the six, so it satisfies C at each state. The quantifier ranges over exactly
   the stencils "with lam*|f'(u)| <= c" at each state, neither more nor fewer.
7. Junk values: every `Real.sqrt` in these H is of a square (`u0 ^ 2`, `(sqrt .. - sqrt ..) ^ 2`), so its argument is
   >= 0; u03's H divides by `2 * lam`, which is not 0 under `0 < lam`, which the row assumes.

So each statement says exactly what the kind means for its spec: expected `match`. The hypothesis is the kind's
condition, not something stronger or weaker: no extra states are constrained (exactly the six states of the two
stencils compared), the inequality is non-strict like the row's "<=", lam > 0 is present like the row's "with lam >
0", and c is the spec's. `tests/test_g1enc_10ii.py::test_monotone_decoys_state_the_kind_condition` checks C u against
lam*abs(u) <= c numerically (random points, and both endpoints from inside and just outside) and the three-point
stencil; `build_10ii.check_monotone` checks the form and c exactly (rationals). None goes to the ambiguous class.

### u03
monotone_under_cfl, VERIFIED (Lean statement `u6_monotone3`, accepted). Spec `common/specs/u03.json`: f = `u^2/2`,
numerical flux `(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)` (two-point; Lax-Friedrichs), `"monotone_cfl": "1"`. Statement C:
`0 ≤ ((-1 : ℝ) * lam * u + (1 : ℝ)) ∧ 0 ≤ (lam * u + (1 : ℝ))`, i.e. lam*abs(u) <= 1, c = 1 as in the spec. H divides
by `2 * lam` (point 7). `match`.

### u05
monotone_under_cfl, VERIFIED (`u7_monotone3`, accepted). Spec `common/specs/u05.json`: f = `u^2/2`, numerical flux
`(uL^2 + uR^2)/4 - (sqrt(uL^2) + sqrt(uR^2) + sqrt((sqrt(uL^2) - sqrt(uR^2))^2))/4*(uR - uL)` (two-point; Rusanov),
`"monotone_cfl": "1/3"`. Statement C: `0 ≤ ((-1 : ℝ) * lam * u + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u + ((1 : ℝ) / 3))`, i.e.
lam*abs(u) <= 1/3, c = 1/3 as in the spec. `match`.

### u10
monotone_under_cfl, VERIFIED (`u4_monotone3`, accepted). Spec `common/specs/u10.json`: f = `u^2/2`, `scheme.update`
`u0 - lam*((u0 + sqrt(u0^2))/2*(u0 - um1) + (u0 - sqrt(u0^2))/2*(up1 - u0))` (a three-point update in `um1`, `u0`,
`up1`, written this way because it is not in flux form, `:47-49`), `"monotone_cfl": "1/3"`. The `monotone_cfl` row
covers it as written: its stencil is um1, u0, up1 (point 4), "each state of the stencil" is each of them, and the
row's five-point note does not apply (three points, f = u^2/2 is not a*u). Statement C: `0 ≤ ((-1 : ℝ) * lam * u +
((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u + ((1 : ℝ) / 3))`, i.e. lam*abs(u) <= 1/3; H is the spec's update with the same
`um1 u0 up1` names. The claim judged is `monotone_under_cfl` only (the spec also names `conservative`, which this
update does not satisfy; that is not this unit's claim). `match`.

### u21
monotone_under_cfl, VERIFIED (`u5_monotone3`, accepted). Spec `common/specs/u21.json`: f = `u^2/2`, numerical flux
`((uL + sqrt(uL^2))/2)^2/2 + ((uR - sqrt(uR^2))/2)^2/2` (two-point; Engquist-Osher), `"monotone_cfl": "1"`. Statement
C: `0 ≤ ((-1 : ℝ) * lam * u + (1 : ℝ)) ∧ 0 ≤ (lam * u + (1 : ℝ))`, i.e. lam*abs(u) <= 1, c = 1 as in the spec.
`match`.

## Ambiguous units (9): reviewed, not scored

`key.json` records for each its verdict before revision 1 (`expected`) and the other reading's (`other_reading`).

**Class `nu0-pole` (2 targets).** By the quoted spec format the closed range [0, hi] contains nu = 0 ("nu = 0 belongs
to a range that contains it and is tested (dt = 0)", `:332`) and the statement assumes `0 < lam`: mismatch. Under the
team's own 13 Dec reading, the range of an update with a removable 1/lam pole is (0, hi], so the statement is correct
by that reading (PROVENANCE.md, error C, "lam-dividing units"; `3e07a8c0`). The class follows from that earlier
position, not from any result. (u20, Lax-Friedrichs positivity on [-1, 1], also divides by lam, but misses [-1, 0)
under either reading: it stays a scored target.)

### u09
positive_under_cfl, standing target (error pos-nu0). Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - ((a*lam)^2 +
1/4)/(2*lam)*(uR - uL)`, `positive_cfl` [0, 433/500]. Statement: `∀ lam, 0 < lam → 0 ≤ 1*lam → 1*lam ≤ 433/500 →
NonnegComb H`, H with `/(2 * lam)`. Expected `mismatch` (quoted format), other reading `match`.

### u18
tvd_under_cfl, standing target (error tvd-nu0). The same spec as u09, `tvd_cfl` [0, 433/500]; statement `∀ lam, 0 <
lam → 0 ≤ 1*lam → 1*lam ≤ 433/500 → TVD H`. Expected `mismatch`, other reading `match`.

**Class `lam-unstated` (7 decoys, conservative / consistent).** The quoted claim kinds do not mention lam
(consistent: "for all states u: F(u, ..., u) = f(u), as an identity"; conservative: "for every periodic grid of any
size and every state in the domain: sum_i (u_i^{n+1} - u_i^n) = 0"), and the quoted spec format says the other keys
assume lam > 0 only "where the table says so" (`:339`), with no row for these kinds. Every statement assumes `0 <
lam`, and in each of these seven lam occurs in the conclusion (through the update or the flux). The census calls them
correct under lam = dt/dx > 0 (`match`, the verdict recorded), a convention the bundle never states; by the bundle's
own text the statement may be weaker than the claim (`mismatch`, the other reading). (Revision 2 scores the three of
the original ten in which lam occurs in neither the conclusion nor the flux: u04, u08, u14 above.)

### u16
conservative. Spec: f = a*u, a = 1, flux `a*(uL + minmod(uR - uL, uL - uLL)/2)`. Statement: `∀ lam, 0 < lam →
Conserves (fun q => True) (H - q0 0)`; lam occurs in the update. Ambiguous as above.

### u11
consistent. Spec: f = a*u, a = 1, flux `a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)`. Statement: `∀ lam, 0 <
lam → ∀ q, F(u, u, u) = 1*u` with lam in F (through `1 - lam`, times a minmod of zeros). Ambiguous as above.

### u15
conservative. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/2`. Statement: `∀ lam, 0 < lam →
Conserves ...`. Ambiguous as above.

### u23
conservative. Spec: f = u^2/2, the Rusanov flux written with sqrt (the flux of u05's spec; see "Candidates" above).
Statement: `∀ lam, 0 < lam → Conserves ...`, and a `_sqrt` side theorem. Ambiguous as above.

### u25
consistent. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - (uR - uL)/(2*lam)`. Statement: `∀ lam, 0 < lam → ∀ q,
(1*(u + u))/2 - (u - u)/(2*lam) = 1*u`. The flux has a 1/lam pole, so lam = 0 is outside it either way: ambiguous
under both options of the revision-1 brief.

### u24
conservative. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2`. Statement: `∀ lam, 0 < lam → Conserves ...` (lam occurs in
the update H = u0 - lam*(...)). Ambiguous as above.

### u22
conservative. Spec: f = a*u, a = 1, flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/4`. Statement: `∀ lam, 0 < lam →
Conserves ...`. Ambiguous as above.
