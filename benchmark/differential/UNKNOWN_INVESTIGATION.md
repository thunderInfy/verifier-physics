# Why the checker answers UNKNOWN on 20 cases the solvers decide

Investigation only: no verdict, no checker code, no encoding and no stored row is changed by this file.

The full differential run (RESULTS_FULL.md) has 20 compared cases where `physverify/schemes` answered UNKNOWN
and z3 and cvc5 decided a sentence the encoding calls EQUIVALENT: 18 `entropy_stable_tadmor` (11 fails, 7 holds)
and 2 `positive_under_cfl` (fails). This file says, case by case, where and why the checker gives up.

Line numbers are at e91b53f. `physverify/` is the same at e91b53f as at dda51a7, the commit the run used
(`git diff --stat dda51a7 e91b53f -- physverify/` is empty).

How each statement was obtained. **Run**: we re-ran `schemes.check` on each spec, rebuilt by `gen.cases()`,
and printed the raw check rows. We then called the checker's own functions (`P.inverse`, `sign_cells`,
`certify_nonneg`, `_entropy_producing_point`, `replay.unit_response`) from throwaway scripts in /tmp and
evaluated the solvers' witnesses exactly. **Read**: from the code. **Conjecture**: a hand argument that no
program has checked.

## Summary

| Class | Cause | Cases | Solvers |
|---|---|---|---|
| A | Q is a polynomial, but the code first builds F* = [psi]/[v], and that division by a sum is outside `poly.py` | 9 | 7 holds, 2 fails |
| B | The declared pair is not an entropy pair (q' != eta' f'). The checker proves this exactly and then answers UNKNOWN on purpose | 6 | 6 fails |
| B | eta'' >= 0 is not shown "by form". Here it is false (eta = -u^2/2, or u^3/3) | 3 | 3 fails |
| C | Positivity: the refuting point is nu = 0, where the spec divides by lam = 0. Replay finds no value there, so the refutation is withdrawn | 2 | 2 fails |

**The encoding's "equivalent" is in doubt for all 9 class-B cases.** The sentence puts the pair conditions
`q'(w) = eta'(w) f'(w)` and `eta''(w) >= 0` into the conclusion (encode.py:384-392, ENCODING.md section 3), so a
wrong or non-convex pair turns into `fails`. For one case, g465, that is the only reason it fails: there
Q = 8*lam*(uR - uL)^2 >= 0 at every state (run, certified by `certify_nonneg`), and the solvers say `fails` only
because eta = -u^2/2 is concave. See "Equivalence" below.

## The 20 cases

The spec summary gives the PDE flux f, the numerical flux F (params substituted in words) and the declared pair
(eta, q), with the CFL bound if one is given. GU = give-up point.

| Case | Kind | Spec summary | Solvers | GU (file:function:line) | Class | Reason |
|---|---|---|---|---|---|---|
| g426 | entropy_stable_tadmor | Burgers; Engquist-Osher (abs); (u^4/4, u^5/5) | holds | checks.py:entropy_stability:465 -> poly.py:inverse:124 (caught 469-470) | A | [v]/(uR-uL) = uL^2+uL uR+uR^2 is a sum; `P.inverse` refuses it |
| g433 | entropy_stable_tadmor | Burgers; Rusanov r=1 (max/abs); (u^4/4, u^5/5) | holds | same | A | same |
| g437 | entropy_stable_tadmor | Burgers; Rusanov r=1/2 (sqrt spelling); (u^4/4, u^5/5) | holds | same | A | same |
| g439 | entropy_stable_tadmor | Burgers; Engquist-Osher (abs); (u^4/4, u^5/5), cfl 1 | holds | same | A | same |
| g441 | entropy_stable_tadmor | Burgers; Lax-Friedrichs q=1/2, F has 1/lam; (u^4/4, u^5/5), cfl 3/2 | holds | same | A | same |
| g442 | entropy_stable_tadmor | Burgers; Rusanov r=1/2 (sqrt); (u^4/4, u^5/5), cfl 1 | holds | same | A | same |
| g450 | entropy_stable_tadmor | Burgers; Lax-Friedrichs q=3/4; (u^4/4, u^5/5), cfl 909/400 | holds | same | A | same |
| g471 | entropy_stable_tadmor | Burgers; Engquist-Osher times 6/5 (factor); (u^4/4, u^5/5), cfl 1 | fails | same | A | same |
| g480 | entropy_stable_tadmor | Burgers; Engquist-Osher with sign flipped; (u^4/4, u^5/5) | fails | same | A | same |
| g464 | entropy_stable_tadmor | a=2; viscosity q=1/4 (1/lam); (-u^2/2, -u^2), cfl 1 | fails | checks.py:entropy_stability:457-458 | B (convexity) | eta'' = -1: not "non-negative by form", and in fact negative |
| g465 | entropy_stable_tadmor | a=2; Lax-Wendroff with sign flipped, s=4; (-u^2/2, -u^2), cfl 1 | fails | checks.py:entropy_stability:457-458 | B (convexity) | eta'' = -1. **Q >= 0 holds; the solvers fail it only on eta'' >= 0** |
| g474 | entropy_stable_tadmor | Burgers; Lax-Friedrichs with sign flipped, q=1/2; (u^3/3, u^4/4) | fails | checks.py:entropy_stability:457-458 | B (convexity) | eta'' = 2u, negative for u < 0 |
| g473 | entropy_stable_tadmor | a=2; viscosity times 6/5 (factor); (u^2/2, -u^2) | fails | checks.py:entropy_stability:455-456 | B (pair) | q' - eta' f' = -4u != 0 (decided exactly) |
| g475 | entropy_stable_tadmor | a=2; viscosity without lam, q=1; (u^2/2, -u^2), cfl 1 | fails | checks.py:entropy_stability:455-456 | B (pair) | q' - eta' f' = -4u |
| g476 | entropy_stable_tadmor | a=1/3; Lax-Wendroff s=1/4; (u^2/2, -u^2/6) | fails | checks.py:entropy_stability:455-456 | B (pair) | q' - eta' f' = -2u/3 |
| g479 | entropy_stable_tadmor | a=1/3; viscosity without lam, q=1/4; (u^2/2, -u^2/6), cfl 1 | fails | checks.py:entropy_stability:455-456 | B (pair) | q' - eta' f' = -2u/3 |
| g482 | entropy_stable_tadmor | Burgers; Rusanov with sign flipped, r=1/3 (sqrt); (u^2/2, -u^3/3) | fails | checks.py:entropy_stability:455-456 | B (pair) | q' - eta' f' = -2u^2 |
| g484 | entropy_stable_tadmor | a=1/3; Lax-Wendroff times 6/5 (factor), s=16/9; (u^2/2, -u^2/6) | fails | checks.py:entropy_stability:455-456 | B (pair) | q' - eta' f' = -2u/3 |
| g067 | positive_under_cfl | a=1/3; viscosity q=25/16 (1/lam); nu in [0, 101/100] | fails | checks.py:positivity:648-649 picks nu = lo = 0; 659 `replay.unit_response` -> replay.py:value:82 `Failed`; caught 662-663 (`unconfirmed`) | C | coefficient of u0 = -9/16 < 0 at every nu; the first grid point is nu = 0, where 1/lam has no value |
| g094 | positive_under_cfl | a=1/3; viscosity with sign flipped, q=25/16; nu in [0, 1] | fails | same | C | coefficient of um1 = nu/2 - 25/32 < 0 on the whole range; witness nu = 0 again |

(Case ids are short for the full ids in full_rows.jsonl, e.g. `g426-entropy_stable_tadmor`.)

## Per cause

### A. Division by a sum when building F* (9 cases: 7 holds, 2 fails)

**What happens** (run): for eta = u^4/4, v = u^3 and [v]/(uR - uL) = uL^2 + uL*uR + uR^2. `entropy_stability` forms
`Fstar = P.mul(h, P.inverse(g))` at checks.py:465. `poly.py:inverse` (line 124) accepts only a single monomial
and raises `Undecided("division by a sum is outside the polynomial fragment")`. The `except` at 469-470 turns
that into UNKNOWN before any certificate is tried. With the default pair (u^2/2) this never happens: there
[v]/(uR - uL) = 1.

**Why it need not happen** (read): the code never needs F* as a polynomial. Q = -[v](F - F*), and [v]*F* = [psi]
exactly, so Q = [psi] - [v]*F, a polynomial in uL, uR (and lam). ENCODING.md 4.5 writes it this way. F* is used
only in the witness text (`F_star`), and at 466-467, where the code multiplies [v] back in.

**What the smallest fix would decide** (run, in /tmp: the checker's own `sign_cells`, `certify_nonneg` and
`_entropy_producing_point` applied to Q = [psi] - [v]F_cell on each sign cell, with the CFL atoms):

- certified on every sign cell: g426, g433, g437, g439, g442 (5 of the 7 holds);
- a point with Q < 0 found by the existing search: g480 (it would still go through `replay` before REFUTED; we
  did not run that step);
- still undecided: g441, g450 (holds) and g471 (fails).

Sketch of the fix: drop F*, compute Q directly, and print F* only when g is a monomial.

```
Q = jpsi - jv*F            # per sign cell: jpsi - jv*F_cell
```

Cost: none to speak of. Trade-off: no loss of exactness. It removes a fragment limit and leaves the existing
form-based certificate and grid search unchanged, so 3 of the 9 stay UNKNOWN.

What the remaining three would need (conjecture, hand computation):

- **g441, g450** (Lax-Friedrichs, F with 1/lam, a CFL bound c): D = Q/(uR - uL)^2 mixes lam^-1 terms of degree 2
  with lam^0 terms of degree 3. With x = lam*uL, y = lam*uR, lam^3*D is a polynomial P(x, y) and the bound is the
  box |x|, |y| <= c. So the claim is "a bivariate polynomial is >= 0 on a box". That is decidable: CAD in 2
  variables, or Bernstein subdivision on the box. Trade-off: subdivision cannot certify near a zero where P
  touches 0 (here at the origin, where the quadratic part x^2 + xy + y^2 is positive definite). That needs a
  local argument (the lowest-degree form is positive definite, so P > 0 on a small punctured disc) or CAD, which
  is exact but costly and has no Lean replay in this repo. The scaling step only works when Q is weighted-
  homogeneous in (lam, uL, uR), as here.
- **g471** (fails): on the cell uL, uR >= 0, Q vanishes on the diagonal uL = uR to first order only. Q/(uR - uL)
  restricted to uL = uR = t is -3t^4/10, which is non-zero, so Q < 0 just off the diagonal (z3's witness:
  uL = 1, uR = 9/8). The grid in `_entropy_producing_point` (steps of 1/2 and more) misses this thin region.
  Smallest procedure: if (uR - uL) divides Q but (uR - uL)^2 does not, take a rational t on the cell where
  Q/(uR - uL) is non-zero at (t, t), step off the diagonal by a small rational eps of the right sign, and replay.
  Exact and cheap. It covers only sign changes across the diagonal.

### B. A premise of the entropy pair is not met (9 cases, all fails)

**What happens** (run, read):

- **pair** (6): checks.py:454-456 computes q' - eta' f' exactly as a polynomial. For the generator's `q-sign`
  pairs it is non-zero (-4u, -2u/3, -2u^2), and the check returns UNKNOWN with "not an entropy pair". The
  premise is decided (false), and UNKNOWN is the deliberate answer.
- **convexity** (3): checks.py:457-458 asks `P.nonneg_by_form(eta'')`. For eta'' = -1 (g464, g465) and 2u (g474)
  the form test fails, and the check returns UNKNOWN with "eta'' >= 0 not shown by form". The premise is
  decidable here: eta'' is a univariate polynomial, and whether it is >= 0 on R is exact (sign at a sample point
  plus real-root counting; `univariate.nonneg_on` already does this on an interval). For these three it is
  plainly false.

This is not the convexity gap in docs/FAULTS.md (2026-11-30). That row is about the convexity of the PDE flux f
for `selects_entropy_solution_semidiscrete`. Here the premise is the convexity of the entropy eta, and this check
does test it, by form only.

**What the solvers decided** (run, exact evaluation of their witnesses): the sentence's conclusion is
`Q >= 0 and q'(w) = eta'(w) f'(w) and eta''(w) >= 0` for all w. Several witnesses break only a premise conjunct:
z3's witnesses for g464, g465, g473 and g474 have uL = uR (Q = 0), and its witnesses for g476, g482 and g484
have Q > 0. Judged on Q >= 0 alone (the premises dropped):

- 8 of the 9 still fail. The existing point search finds Q < 0 for each, and cvc5's witnesses have Q < 0 for
  g464, g473, g474, g475, g476, g479, g482 and g484;
- **g465 holds**: Q = -16 lam uL uR + 8 lam uL^2 + 8 lam uR^2 = 8 lam (uR - uL)^2 >= 0 for lam > 0.

**Proposed fix: check the premise, then decide what a failed premise means.** Checking it is cheap and exact.
The pair identity is already decided, and eta'' >= 0 on R is a univariate decision (`univariate.nonneg_on` after
a reduction to R, or the leading coefficient plus real roots). Trade-off: exact, cheap, adds one more replayed
step. The hard part is not computing the answer but choosing what it means. See below.

### C. The refuting point is where the spec has no value (2 cases, both fails)

**What happens** (run): `positivity` finds a negative Bernstein coefficient. It then walks the grid
`[lo, hi] + interior points` (checks.py:648) and takes the first nu with a negative coefficient (649). Both
ranges start at lo = 0, and both coefficients are negative there, so the witness is nu = 0. That means lam = 0,
but both numerical fluxes divide by lam (`q*(uR - uL)/(2*lam)`). `replay.unit_response` (659) cannot evaluate
the update at lam = 0 (replay.py:value:82, `Failed: no value at the point`), and the refutation becomes
`unconfirmed` -> UNKNOWN (662-663).

**Evidence that this is the whole cause** (run, inputs changed only in /tmp): with the range starting at 1/64
instead of 0, the unchanged checker answers REFUTED on both. g067: "coefficient of u0 = -9/16 is -9/16 < 0 at
nu = 1/64". g094: "coefficient of um1 ... is -99/128 < 0 at nu = 1/64". `replay.unit_response` gives the
coefficients at nu = 1/64 and 1/2 exactly, all matching the symbolic ones.

This is not a missing decision procedure. The decision (Bernstein, then the grid) is made correctly. Only the
choice of witness is wrong, which is why the class is C.

**Proposed fix**: take the first grid point at which the update has a value, or skip nu = 0 when a denominator
in lam vanishes there. That matches ENCODING.md convention 1 and the checker's own reading of a lam denominator
as an assumption (nothing is claimed at lam = 0). Trade-off: none for exactness. If the coefficient is negative
only at nu = 0, the walk finds no point and the case stays UNKNOWN, which is the honest answer. (Conjecture,
not checked: `_on_the_domain` keeps a refutation at nu != 0 for these specs, since they have no state
denominators. The run above at lo = 1/64 is consistent with that.)

## Equivalence: how the 9 class-B cases should be counted

ENCODING.md section 3 marks `entropy_stable_tadmor` "equivalent" and makes the pair conditions part of the
conclusion. PREREG_FULL.md (line 114) predicts `fails` for the `q-sign` and `nonconvex` pairs for exactly
that reason, so the reading was chosen deliberately and before the run. But docs/claim-kinds.md states the claim
as "entropy stable in Tadmor's sense **for the declared entropy pair** ... for all states uL, uR: Q >= 0". There
are three ways to read a claim whose declared pair is not a convex entropy pair:

1. the premises are part of the claim, so the claim is false (the encoding);
2. the premises are presuppositions, so the claim is malformed: neither true nor false, like an empty domain
   (ENCODING.md section 2) or a vanishing denominator (convention 1). In convention 1 the encoding itself refuses
   to "make a malformed input a refutation";
3. the premises are ignored and only Q >= 0 counts.

Readings 1 and 3 agree on 8 of the 9 cases and differ on g465. Reading 2 removes all 9 from the comparison. The
checker's UNKNOWN is closest to reading 2. So of the 18 `entropy_stable_tadmor` cases, **only the 9 of class A
are cleanly "the checker missed a decision on an equivalent sentence"**. The 9 of class B are a difference of
reading. We recommend counting them separately in the paper ("premise of the entropy pair not met: the encoding
reads it as false, the checker as undecided") rather than as a coverage loss. If they stay in the coverage-loss
count, g465 at least should be footnoted: its `fails` rests on eta'' >= 0 alone.

We found nothing that puts the equivalence of the class A or class C sentences in doubt. Class A uses the same Q
as the checker, [psi] - [v]F. Class C uses the linear update, where ENCODING.md 4.1 holds, and the solvers'
lam > 0 points (nu = 1, 2/3, 1/2) are where the spec is defined.

## What is NOT known after this investigation

- Whether the class-A fix, once implemented, gives VERIFIED/REFUTED through the full `check` path (replay, the
  Lean step, `_on_the_domain`). We called the inner functions only; no checker code was changed.
- Whether g441 and g450 really hold. Only the two solvers say so; we have no certificate. The bivariate-box
  argument above is a sketch.
- Which reading of a failed pair premise the team intends. docs/claim-kinds.md does not say, and the choice
  decides how 9 of the 20 cases are counted.
- Whether the nu = 0 witness problem (class C) affects other checks that walk a grid starting at lo
  (`von_neumann`, the linear TVD and maximum-principle checks) on specs that divide by lam. We did not look.
- How often each cause occurs on a fresh generated set. These counts come from one seed (20261201), and a fix
  must be judged on a new set, not on these 20.
- The 14 emptying-spelling UNKNOWNs and the 37 other not-compared cases. They are outside this task.
- encode.py was read only for `entropy_stable_tadmor` (lines 375-393). The positivity sentence was not re-audited.
