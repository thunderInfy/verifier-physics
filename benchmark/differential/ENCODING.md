# From a spec and a claim kind to one first-order sentence

This is the translation `encode.py` carries out, written so that it can be checked line by line against that
file. It is the trusted step of the differential test: a solver's answer is about the sentence written here,
and is worth what this page is worth. The sentences were written from the statement of each kind
(`docs/claim-kinds.md`, `docs/spec-format.md`), not from the checker's checks.

Shared with the checker, and so not tested by this comparison: the parser of an expression string
(`physverify.expr.parse`), which `encode.py` calls to get a tree; with it the way `abs`, `min`, `max`, `minmod`
are spelt as square roots of squares (2.2 of `docs/spec-format.md`). A parser fault gives both sides the same
wrong expression. Nothing else of `physverify` is imported.

## 1. Sentences

A sentence is

    for all x_1, ..., x_n real:  h_1 and ... and h_m  ->  c

with terms built from rational numbers, variables, `+ - * /` and `abs`, and formulas from `<=`, `<`, `=`, `and`,
`or`, `not`. The solvers are asked whether its negation, `h_1 and ... and h_m and not c`, has a solution.

Conventions that could be read two ways:

1. **Division** (corrected on 2026-12-01; the first form is quoted at the end of this item). Division by a
   non-zero constant is multiplication. Every other denominator d is one of two sorts:
   - **d has no variable but `lam`** (for example `2*lam` in Lax-Friedrichs): the quantifier runs over the
     step ratios at which d is non-zero. lam = dt/dx is the scheme's own parameter, and a spec that divides by
     it defines no scheme at that ratio; the checker reads such a denominator as an assumption, and so does
     the row of 2026-11-29 in `docs/FAULTS.md`. So a spec that divides by `lam` says nothing at `lam = 0`.
   - **any other d** (a state, `w`, `t`, a product with a state, a constant expression such as `uL - uL` that
     the parser has not folded): a **well-formedness question** (section 2), not a narrowing. Each solver is
     asked the existential sentence "some point of the domain (every hypothesis has a value and holds) has
     d = 0" (`encode.smt_zero`). `sat`, with a rational witness at which exact substitution gives every
     hypothesis true and d = 0 (`encode.zero_at`): d **vanishes**; `unsat`: d is fine; otherwise undecided.
     Where d vanishes the sentence, read over the whole domain the claim names, has a term with no value, so
     it has no truth value: there is no un-narrowed sentence to ask, and the `holds` column reads
     `not_defined` (neither solver is asked the sentence). Where every such d is fine, the narrowed and the
     un-narrowed sentence are the same sentence (no point of the domain is removed), and it is asked.

   Why this choice: the claim is about every point of its domain; a sentence restricted to the points where
   d is non-zero is a narrower claim under the same word, which is the misformalization recorded in
   `docs/FAULTS.md` (2026-11-29, a flux that divides by a state). Reading `n/d` at d = 0 as some value (0, as
   Lean does) would invent a scheme; reading the claim as false there would make a malformed input a
   refutation. So a vanishing denominator is a fault of the input, reported as one, and never a verdict.

   In the SMT-LIB text the quotient `n/d` is still a new variable q with `d != 0 and q*d = n`, and division by
   the constant 0 makes the negation `false`; for a d of the second sort that is asked only once the
   denominator question has shown that `d != 0` removes no point of the domain.

   The first form (2026-11-30), for the record: "The quantifier runs over the points at which every term of
   the sentence has a value, that is, where every denominator the spec writes is non-zero", for every d.
2. **`abs`, and with it `min`, `max`, `minmod`, `sqrt(x^2)`: the case split.** The parser has already written
   max(a, b) = (a + b + abs(a - b))/2, min(a, b) = (a + b - abs(a - b))/2, minmod(a, b) = max(0, min(a, b)) +
   min(0, max(a, b)) and abs(x) = sqrt(x^2). Each distinct `abs(x)` is replaced by a new variable t with
   `(x >= 0 and t = x) or (x <= 0 and t = -x)`. With k such terms the negation is a disjunction of at most 2^k
   polynomial systems (one per choice of signs); the solver walks them, we do not enumerate them. A square root
   of anything but a square is not encoded.
3. **Powers.** `x^n` with n a non-negative integer is the product; `x^-n` is `1/(x^n)` (convention 1). Other
   powers are not encoded.
4. **Params** are substituted as exact rationals (`Fraction` of the string; of a JSON float, its binary value,
   as in 2.4 of the spec format).
5. **The update.** For a spec with `scheme.numerical_flux` F(uLL, uL, uR, uRR):
   H = u0 - lam*(F(um1, u0, up1, up2) - F(um2, um1, u0, up1)), with um2..up2 = u_{i-2}..u_{i+2}. For a spec
   with `scheme.update`, H is that expression. "The stencil" of H is the set of the names um2..up2 that occur in
   H after this substitution (for the minmod flux: um2, um1, u0, up1).
6. **nu and the sign of the wave speed.** For the keys `positive_cfl`, `von_neumann_cfl`, `tvd_cfl` the range
   `[lo, hi]` is closed at both ends and bounds nu = a*lam with the sign of a, where a = f(1) - f(0). The
   hypotheses are `lo <= nu`, `nu <= hi`, `nu = a*lam`; lam > 0 is NOT assumed. That f is a*u is a conjunct of
   the conclusion (`f(w) = a*w` for all w), so for another flux the sentence fails.
7. **Bounds** (`monotone_cfl`, `entropy_stability.cfl`): c bounds lam*abs(.) with `<=`, and `0 < lam` is a
   hypothesis.
8. **Witnesses.** A solver's model is put back into the sentence as it is written above (with `abs` and `/`,
   not with the new variables) in exact rational arithmetic, when every value of the model is rational.

## 2. Well-formedness is a separate rule

A universal sentence over an empty set is true. "The scheme is positive for nu in [1, 0]" is, as a sentence,
vacuously true; as a claim it is malformed. The rule: **a claim is well-formed only if its quantified domain
(the points where every term has a value and every hypothesis holds) is shown non-empty by a member.**
`encode.well_formed` decides it before any solver is asked, by exact evaluation, and it is never part of a
solver's answer:

- `no`, with the reason, when a key empties the domain by its form: a range with lo > hi; a negative bound c
  (lam*abs(.) <= c with lam > 0 has no solution); a list (`hypotheses`) with no entry. The last is not an empty
  domain in the logical sense (no hypothesis is a larger domain); the rule asks for an entry all the same;
- `yes`, with the member, when one of a short list of candidate points lies in the domain: nu at lo, hi and the
  midpoint with lam = nu/a (a bound: lam in 1, 1/2, c, c/2, c/4, 1/100), every other variable equal to one of
  0, 1, -1, 1/2 (von Neumann: theta = 0; the max principle: m = -1, M = 1);
- `no`, "no member among the points tried (emptiness not shown)", otherwise.

Before the list above is tried, and only when no key has emptied the domain by its form, the denominators of
the second sort of convention 1 are asked of the two solvers (`run.well_formed`; this part is not exact
evaluation alone, it rests on a solver's `sat` and an exact check of its witness, or on a solver's `unsat`):

- `no`, "denominator d vanishes at <witness>", when one solver gives a witness that passes the exact check
  (whatever the other solver says: the check settles it);
- `undecided`, with the solvers' outcomes, when no witness was found and neither solver said `unsat` for some
  denominator (`unknown`, `timeout`, `memory`). The `holds` column of such a case is still asked and
  reported, but it is not compared: whether its sentence is the claim is not known;
- otherwise the list above decides.

The checks of the form of a key (a range with lo > hi, a negative bound, an empty list) are unchanged.

What each side answers on an empty domain: a solver finds the negation unsatisfiable, so `holds`; the report
shows `well_formed: no` beside it. The differential test compares the `holds` column only. A malformed domain is
a fault of the description language, and no decision procedure can find it from the sentence.

## 3. The kinds

Below, `range(key)` stands for the three hypotheses of convention 6 and `flin` for its conjunct; H(s) is the
update at the stencil values s. Relation: how the sentence stands to the claim.

| Kind | Variables | Hypotheses | Conclusion | Relation |
|---|---|---|---|---|
| `consistent` (a flux spec) | w, lam if F has it | none | F(w, w, w, w) = f(w) | equivalent |
| `positive_under_cfl` | nu, lam, the stencil states, w | range(`positive_cfl`); u_k >= 0 for each stencil state | H >= 0; flin | equivalent for an update that is linear in the states (see 4.1) |
| `local_max_principle_under_cfl` | nu, lam, the stencil states, m, M, w | range(`tvd_cfl`); m <= u_k <= M for each stencil state | m <= H <= M; flin | equivalent |
| `tvd_under_cfl`, sentence `grid`, N cells (default 5) | nu, lam, v_0..v_{N-1}, w | range(`tvd_cfl`) | sum_i abs(v'_{i+1} - v'_i) <= sum_i abs(v_{i+1} - v_i), indices mod N, v'_i = H at (v_{i-2}, .., v_{i+2}); flin | necessary: the claim is for every N |
| `tvd_under_cfl`, sentence `harten_upwind` | nu, lam, the stencil states, w | range(`tvd_cfl`) | with D = u0 - um1, G = u0 - H: 0 <= G*D <= D*D, and D = 0 -> G = 0; flin | sufficient (Harten's lemma with the coefficient of u_{i+1} - u_i equal to 0: H = u0 - C*(u0 - um1), 0 <= C <= 1) |
| `von_neumann_stable_under_cfl` | nu, lam, c, s, x_k, y_k for each stencil state, w | range(`von_neumann_cfl`); c*c + s*s = 1 | H(cos)^2 + H(sin)^2 <= 1, where cos and sin put cos(k theta), sin(k theta) at u_{i+k} as polynomials in c = cos theta, s = sin theta (k = -2..2: c*c - s*s, c, 1, c, c*c - s*s and -2sc, -s, 0, s, 2sc); H(x + y) = H(x) + H(y); flin | equivalent: for an additive polynomial H, g = H(cos) + i H(sin) |
| `consistent_order_p`, p = `consistent_order` | nu, lam, w | nu = a*lam | for j = 0..p: H at u_{i+k} = k^j equals (-nu)^j; flin | equivalent, by a lemma (4.4) |
| `monotone_under_cfl`, c = `monotone_cfl` | lam, the stencil states, t | 0 < lam; lam*abs(f'(u_k)) <= c for each stencil state; lam*abs(f'(t)) <= c | for each stencil state u_k: t < u_k, or H <= H with u_k replaced by t | equivalent |
| `entropy_stable_tadmor`, a two-point flux | lam, uL, uR, w | 0 < lam; with a `cfl` c: lam*abs(uL) <= c, lam*abs(uR) <= c | (psi(uR) - psi(uL)) - (v(uR) - v(uL))*F(uL, uR) >= 0 with v = eta', psi = v*f - q; q'(w) = eta'(w) f'(w); eta''(w) >= 0. Default pair u^2/2, u^3/3 | equivalent |
| `cell_average_max_principle` (reconstruction layer), `lam` = [lo, hi] | lam, m, M, the coefficients p_{j,0..k} of one polynomial of degree <= k per cell j | lo <= lam <= hi; m <= M; m <= h <= M for each entry h of `hypotheses` | m <= `update` <= M, where a value `[j, y]` is sum_d p_{j,d} y^d and `[j, "avg"]` is sum over even d of p_{j,d} (1/2)^d/(d + 1) | equivalent |

f' and eta', q', eta'' are derivatives of polynomials, taken by `encode.d` (sum, product and constant-quotient
rules).

## 4. Where the reading could be wrong

These are the places a misreading shared with the checker would hide, or one of ours would show as a
disagreement.

1. `positive_under_cfl`: the registry says "every stencil weight is >= 0". We wrote "non-negative stencil
   values give a non-negative new value", which needs no weights. The two agree when H is linear in the states;
   linearity of H is not part of this sentence.
2. "Its stencil" in the local maximum principle: we take the states H reads (convention 5). A wider stencil
   (all five points) would be a weaker claim.
3. `tvd_under_cfl` is a claim for every periodic grid; no single sentence with finitely many real variables
   says it. `grid` can refute and `harten_upwind` can confirm; neither is the claim. `harten_upwind` takes the
   upwind side to be u_{i-1}, which is the side for a > 0 and dt > 0. Its variables are the states H reads and
   always u_{i-1}, u_i (D reads them; until 2026-12-01 they were left out when H did not read them, an encoding
   error found by the full run, RESULTS_FULL.md).
4. `consistent_order_p`: for a linear scheme sum_k c_k u_{i+k}, truncation error O(dx^p) per unit time at fixed
   nu is the same as exactness on the solutions (x - a t)^j, j = 0..p, which at x = 0, dx = 1 reads
   sum_k c_k k^j = (-nu)^j. The lemma is ours and is not checked by anything here; nu ranges over all reals.
5. `entropy_stable_tadmor`: lam > 0 is assumed whether or not a `cfl` is given, and a `cfl` is read even for a
   flux without `lam` (the checker does not read it then). The sign: Q = -[v](F - F*) with F* = [psi]/[v] is
   [psi] - [v] F.
6. `monotone_under_cfl`: both points of a comparison lie in the CFL region, and they differ in one argument.
7. `von_neumann_stable_under_cfl`: additivity is part of the sentence, so an update with a constant term or a
   limiter fails it, where the checker answers `NOT_APPLICABLE`.
8. nu = 0 (dt = 0) is in a range that contains it, except for a spec that divides by `lam` (convention 1).
9. Convention 1 (corrected 2026-12-01) narrows the quantifier only for a denominator in `lam` alone; one in a
   state variable (`uR/uR`) is a well-formedness question, and where it vanishes in the domain the `holds`
   column is `not_defined`. The checker on main answers `UNKNOWN` for a claim about all states on such a
   spec, and reads a denominator in `lam` or a param as an assumption; the two now draw the line in the same
   place for `lam` and for a state. Two places they may differ: a param is substituted before the sentence is
   written, so a denominator in a param is a constant here (0 or not); and a denominator in `lam` and a state
   together (`lam*uR`) is of the second sort here. Until 2026-12-01 every denominator narrowed the
   quantifier, so a `holds` on `uR/uR` was about the states where uR is non-zero: an encoding error, listed in
   `RESULTS.md`.

## 5. Out of scope

| Kinds | Why |
|---|---|
| `selects_entropy_solution`, `selects_entropy_solution_semidiscrete`, `limit_is_weak_solution`, `correct_shock_speed` | statements about the limit dx -> 0 |
| `converges_order_p`, `converges_order_p_l1`, `converges_order_p_linf`, `converges_to_riemann_solution` | convergence on a test problem; float grid studies |
| `truncation_order_smooth_data` | every smooth solution and every grid placement |
| `stable_for_small_cfl` | "there is nu0 such that for all": a quantifier alternation, not tried here |
| `conservative` | every periodic grid of any size (a fixed grid would be a necessary sentence; not written) |
| `ssp_preserves`, `ssp_class_preserves`, `ssp_coefficient`, `tvd_monotone_class`, `tvd_limiter_class` | every state of every grid, or every function in a class |
| `stated_identity` | not written here: a rational identity, with z = e^{i theta} for one form |
| `hyperbolic`, `positive_depth_under_cfl` | systems are not read by `encode.py` (the second needs sqrt(g h)) |
| a spec with `sin`, `cos`, `exp`, `log`, `pi`, a rational power, a square root of a non-square | outside real polynomial arithmetic |
