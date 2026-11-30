# Reconstructions: WENO order, cell-average steps, ENO jumps, the scaling limiter

Run: `uv run python -m physverify.reconstruction` (bench `benchmark/reconstruction/`). Every verdict here is
exact Python (`Fraction` arithmetic); what Lean adds is stated per kind.
The fields of a spec, its formulas and the keys of each claim: [reconstruction-spec-format.md](reconstruction-spec-format.md).

## `reconstruction_order_p` (`physverify/reconstruction.py`)

A WENO-type reconstruction is written as expressions over the stencil values: candidates q_k, linear weights
d_k, indicators beta_k, with Jiang–Shu, WENO-Z or WENO-M (Henrick's mapping) weights. The claim: the error is
O(dx^p) for every smooth f in a regime (f' != 0, or a critical point of order n_cp), for eps = c dx^m or
eps = 0, for one reconstruction or for the conservative difference.

The error is a power series in dx^(1/L) whose coefficients are polynomials in the Taylor jet. The weights'
denominators are cleared; their leading terms must be positive for every jet in the regime, shown by form,
otherwise the answer is `UNKNOWN`. `VERIFIED`: every coefficient below dx^p is the zero polynomial; no jet is
sampled. `REFUTED`: a rational jet, the order k < p and the exact dx^k coefficient. Tests re-check every
`REFUTED` witness, and every eps = 0 `VERIFIED` row on sampled jets, by evaluating the formulas at rational dx.

WENO-Z's tau = |beta_i - beta_j| is not a power series, so the checker decides every sign branch, dropping
only branches the leading term rules out by form; `VERIFIED` needs every branch, and a `REFUTED` jet is checked
exactly to lie in its branch. This needs tau of order at least every eps + beta_k (true for WENO5-Z in every
regime below).

Lean replay (`reconstruction_lean.py`, judge; `reconstruction_planner.py`, planner;
`lean/PhysVerify/Recon.lean`): the statement builds every quantity from the spec's own q_k, d_k, beta_k as
truncated power series and states that the numerator's coefficients below dx^p are 0 for all real jets
(`VERIFIED`, one theorem per sign branch) or that the first non-zero coefficient at the witness's jet is the
stated rational (`REFUTED`). What stays exact Python: the series model and the clearing (that these lists are
the expansions of the error and of the weights), the truncation argument, positivity by form, the WENO-Z sign
branches and the WENO-M conditions. The label is therefore "coefficient identities Lean-checked", not "proven
(Lean)", and the kind has no meaning theorem. Claims whose weight denominators exceed 500 monomials are not
stated in Lean (one: WENO-M at eps = dx^4). The measured run:
[lean-certificates.md](lean-certificates.md#the-stored-measurement).

Bench: 70 claims, expected verdicts committed before the checker supported them (43 for v1, 27 WENO-Z/M rows
for v2); all 70 agree, including the 7 marked unsure. Leading orders, flux form:

| WENO5-JS: form | regime | eps | leading order |
|---|---|---|---|
| point or difference | f' != 0 | 10^-6, dx^2 or 0 | 5 |
| difference | f' = 0, f'' != 0 | 0 or dx^4 | 3 (the drop Henrick, Aslam and Powers found) |
| difference | f' = 0, f'' != 0 | dx^2 or 10^-6 fixed | 5 |
| point (one reconstruction) | f' = 0, f'' != 0 | 0 | 5 |
| point / difference | f' = f'' = 0 | 0 | 3 / 2 |

| weights | f' != 0, eps = 0 | n_cp = 1, eps = 0 | n_cp = 1, other eps | n_cp = 2, eps = 0 |
|---|---|---|---|---|
| WENO-M (Henrick, Aslam and Powers) | 5 | 5 (one reconstruction 5) | 5 for eps = dx^4 | 2 (one reconstruction 3) |
| WENO-Z, q = 1 (Borges, Carmona, Costa and Don) | 5 | 4 (one reconstruction 5) | 5 for dx^3 and 10^-6; 4 for dx^4 | 2 (one reconstruction 4) |
| WENO-Z, q = 2 | 5 | 5 | | 2 |

Also: WENO3-JS drops to 1 at critical points (eps = 0); the linear weights give 5 everywhere; a typo of 1/3
for 1/4 in beta_1 is invisible with fixed eps and gives order 3 with eps = 0 where f' != 0.

Sources: Henrick et al. were read directly (5 at n_cp = 1, p. 557; rate 2 at n_cp = 2 for r = 3, eq. (60) and
Table 10). Borges et al. (q = 1 gives 4 at n_cp = 1, q = 2 gives 5) and Don and Borges's eps range were checked
only through secondary sources; the papers were not accessible to us. The original Jiang–Shu measurement
(2.20) is fifth order where f' != 0; why their tables show sub-fifth orders is in
`benchmark/outside/notes/jiang-shu-tables.md`.

## `cell_average_max_principle` (`physverify/cellaverage.py`)

This kind, the ENO kinds and the scaling limiter were chosen by how many outside dev items they cover
(`benchmark/outside/notes/reconstruction-survey.md`), so the dev readings that use them are made with a checker
tuned on those items. Their bench specs and expected verdicts were committed first.

Claim: one step of a cell-average scheme fed by polynomials of degree <= k keeps the new average in [m, M]
whenever stated linear functionals of the polynomials (point values, averages) lie in [m, M], for every
lam = dt/dx in a range. With hypotheses that are 1 on constant data and independent, this holds iff the update
is a convex combination of them with unique polynomial weights mu_i(lam). `VERIFIED`: the weights are >= 0 on
the range (square-free part and Sturm count). `REFUTED`: polynomials whose hypotheses lie in [0, 1] and whose
update does not, checked by evaluation. A hypothesis that is a non-negative combination of earlier ones is
dropped; any other dependent set is `UNKNOWN` (it needs a linear programme, not done).

| spec | lam | verdict |
|---|---|---|
| k = 1, 2-point GL | [0, 1/2] / [0, 1] | VERIFIED / REFUTED |
| k = 2, 3, 3-point GL | [0, 1/6] / [0, 1/5], [0, 1/4] | VERIFIED / REFUTED |
| k = 2, Lax–Friedrichs with a = 2 | [0, 1/9] / [0, 1/6] | VERIFIED / REFUTED |
| k = 2, p(x*) form (survey (5.1)) | [0, 1/6] / [0, 1/3] | VERIFIED / REFUTED |
| k = 2, edge values only | [0, 1/6] | REFUTED |
| k = 4, 3-point GL | [0, 1/12] | REFUTED |

This agrees with Zhang and Shu's Gauss–Lobatto condition and their Remark 2.3. Lean:
`PhysVerify.CellAverage.cell_average_max_principle_meaning` states what `VERIFIED` rests on (a convex
combination of values in [m, M] is in [m, M]). That the update is that combination, and that the weights are
>= 0 on the range, stays the exact Python check.

## `eno_sign_property`, `eno_jump_ratio_at_most` (`physverify/eno.py`)

For ENO interpolation of point values of order k with a tie rule, or a fixed stencil, over all real data: the
jump J = w^-_{i+1} - w^+_i has the sign of D = w_{i+1} - w_i in the weak sense (J D >= 0, and J = 0 where
D = 0; the strict sign fails on linear data for k >= 2), and J / D <= c. The selection splits the data space
into finitely many polyhedral branches; on each, a failure is a feasible system of linear inequalities, decided
by Fourier–Motzkin elimination over the rationals. A `REFUTED` witness is a rational solution, re-checked by
recomputing the ENO choices directly.

- Sign property: holds for k = 1, 2, 3 with either tie rule; fails for the linear stencils {i-1, i} and
  {i-1, i, i+1}; `UNKNOWN` above order 3.
- Ratio: the exact supremum of J / D is 1, 2 and 7/2 for k = 1, 2, 3, attained on the closure of a selection
  branch. For k >= 4 the checker does not enumerate (4^6 branch pairs; the elimination takes minutes).
- The enumeration rests on a cover: every data vector lies in a selection branch on which the branch's linear
  forms are the real jump and difference. The cover holds by construction and is checked on 24000 exact data
  sets including tie-heavy integer data (`tests/test_eno.py`); it is not proven in Lean.
- Orders 4 to 8, ratio with the ENO selection: before answering `UNKNOWN` the checker evaluates an explicit
  one-parameter family of data (a zigzag, `eno.zigzag`) and answers `REFUTED` with a member that has
  J / D > c by direct evaluation. The family is a lower bound of sup J / D only: this path can refute and
  cannot verify, and a bound at or above the family's limit stays `UNKNOWN`. The stencil choices are shown
  constant on the family's parameter interval exactly (`eno.zigzag_limit`), not sampled. Its limits are 6, 83/8
  and 73/4 for k = 4, 5, 6, approached and not attained. Fixed-stencil specs above order 3 are `UNKNOWN`.

Literature. Fjordholm, Mishra and Tadmor, "ENO reconstruction and ENO interpolation are stable", Found.
Comput. Math. 13 (2013) 139–159, arXiv:1112.1131, Theorem 4.5 with Table 2, give the upper bounds 1, 2, 3.5,
6, 10.375, 18.25 for orders 1 to 6 on a uniform mesh. Our 1, 2, 7/2 were computed by exact search without
having read those constants, and the zigzag limits give the same numbers for k = 2, 3 by a second route
(`tests/test_eno_witness.py`). For k = 4, 5, 6 their upper bound and our lower bound together give the
supremum; the checker states the lower bound only, and no verdict is taken from a cited theorem. Sharpness is
not a new claim: the preprint says "it may be shown that these bounds are sharp", without a proof there. Not
done: we read the arXiv version (v1), not the journal's; its selection rule extends the stencil to the right
on a tie, and we have not compared it with our two tie rules beyond reading that. The witness family was
pointed out to us by an outside reader of this repository.

Lean: `PhysVerify.Eno.eno_sign_meaning` proves the weak sign property itself for orders 1, 2 and 3 with either
tie rule, over any linearly ordered field, on the standard axioms (`tests/test_eno_lean_defs.py` checks the
Lean interpolants against `eno.py`). It is the claim, not a replay of the elimination. Not covered in Lean: the
fixed-stencil specs and the ratio bound. Choosing the stencil on a tie by either side would be false at order
3 (data w = (0, -3/4, 0, 1/4, 1, 0) from w_{i-2}), so the theorem follows the tie rule.

## The scaling limiter (`physverify/limiter.py`)

Zhang and Shu's limiter p~ = ubar + theta (p - ubar), theta = min(1, |M - ubar|/|M_x - ubar|,
|m - ubar|/|m_x - ubar|), with M_x, m_x the extrema of p over the cell or over the Gauss–Lobatto points. Three
claims, decided for every polynomial of degree k <= 3 and all m <= M; none has a Lean meaning theorem.

- `limiter_keeps_average`: an identity when the centre is the average functional.
- `limiter_bounds` (on a set of points or the cell): `VERIFIED` when theta has both ratio terms, ubar is in
  [m, M] and the set is dominated by the extrema set at degree k.
- `limiter_accuracy`: max |p~ - p| <= C max dist(p, [m, M]). `VERIFIED` when the 1 is in theta and the average
  is a non-negative combination of the values on S. The certified upper bound C (polynomial inequalities
  decided by Sturm) and the lower bound from a witness polynomial agree, so the suprema 1, 3, 5 for
  k = 1, 2, 3 are exact; the Newton–Cotes bounds 1, 5, 7 are still computed (`newton_cotes_K`).

A `REFUTED` verdict comes with a datum (p, m, M) from a fixed list of simple candidates, checked by exact
evaluation; when no candidate works the verdict is `UNKNOWN`. Results (`benchmark/reconstruction/limiter/`,
with typo variants): every Zhang–Shu claim is `VERIFIED` for k = 1, 2, 3. The bounds fail without ubar in
[m, M]. The Gauss–Lobatto limiter bounds the points but not the whole cell for k = 2, 3. Dropping the 1 breaks
the accuracy, dropping the lower term breaks the bounds, scaling about p(0) breaks the average, and the two
cell ends alone break the accuracy and the whole-cell bound for k = 2. The accuracy clause does not need ubar
in [m, M], which the sources assume.
