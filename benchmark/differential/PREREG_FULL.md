# The full run, fixed before the first generated case is asked

Written and committed on 2026-12-01, before any case of `gen.py` was asked of a solver. The feasibility run
([PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md); 44 hand-picked cases) was made by a Fable 5.2 session; this
page, the generator and the run are by an Opus 5.5 session.

What had been run before this commit, on the generated cases: `gen.py` (the counts and predictions below);
`encode.py` on every case, without a solver (every case encodes); and a check of `gen.py`'s predictions by
exact evaluation of each sentence at random rational points (`encode.violates`; no solver), which can only find
a counterexample to a prediction of `holds`. Its result is in section 9. No case was given to z3 or cvc5.

The checker is `physverify/` of main at `dda51a7` (git tree `8c5a3dd`), the commit this branch starts from.
This branch does not change `physverify/`.

## 1. What is compared

As in PREREG.md: for each case, the checker's verdict of the kind's claim (on main only) against the outcome of
each solver on the sentence of [ENCODING.md](ENCODING.md), with convention 1 as corrected on 2026-12-01
(a denominator in a state is a well-formedness question). The table of PREREG.md is used unchanged, with two
rows added:

| Situation | Counted as |
|---|---|
| a denominator vanishes at a point of the domain (a checked witness): solver outcome `not_defined`, the sentence is not asked | `not defined`: its own count, never an agreement or a disagreement |
| whether a denominator vanishes is not decided by either solver | `denominator undecided`: the sentence is asked and its outcome reported, but not compared |

`unknown`, `timeout` (60 s wall clock), `memory` (2 GB), `not_encoded`: their own outcomes, never an agreement
or a disagreement. The checker's `UNKNOWN`, `NOT_APPLICABLE` and an exception: not compared.

**Retry.** After the run, every case where a solver timed out is asked once more, by that solver only, with
300 s, in case order, until 60 minutes of wall time are spent; cases after that are listed "not retried". The
retry is reported apart and changes no count of the main table.

## 2. The axes

| Axis | Values |
|---|---|
| Linear family (f = a*u), with a rational parameter whose sharp bound is known (section 3.1) | viscosity form `a*(uL + uR)/2 - q*(uR - uL)/(2*lam)`, q in {1/4, 4/9, 9/16, 1, 25/16}; Lax-Wendroff form `a*(uL + uR)/2 - s*a^2*lam*(uR - uL)/2`, s in {1/4, 1, 16/9, 4}; upwind |
| Speed | a in {-1, 2, 1/3} (the Harten sentence and the 5-cell grid: a > 0 only) |
| Range end | bound x 99/100, bound, bound x 101/100; one-sided (`[0, hi]` for a > 0, `[-hi, 0]` for a < 0), and both signs `[-hi, hi]` for the two central families |
| Form | numerical flux, or the same scheme written as an `update` |
| Spelling | upwind as `a*uL` / `a*uR`, `max(a, 0)*uL + min(a, 0)*uR`, with `abs(a)`, with `sqrt(a^2)`; Rusanov's speed as `max(abs(uL), abs(uR))` or with `sqrt`; Engquist-Osher with `max`/`min`, `abs`, `sqrt` |
| Burgers flux (f = u^2/2) | Lax-Friedrichs with viscosity q in {1/2, 3/4, 1}; Rusanov with factor r in {33/100, 1/3, 101/300, 1/2, 1}; Engquist-Osher; Roe with Harten's entropy fix of width d in {1/2, 1}, and without (d = 0) |
| Entropy pair (Burgers) | (u^2/2, u^3/3), (u^4/4, u^5/5), ((u + 1)^2/2, u^3/3 + u^2/2); linear: (u^2/2, a*u^2/2) |
| `entropy_stability.cfl` | absent; for Lax-Friedrichs 3q x the three range ends; else 1 |
| Flux-limited upwind | `a*uL + a/2*(1 - a*lam)*s*minmod(uR - uL, uL - uLL)`, s in {1, 2, 101/50}, a in {2, 1/3}, `tvd_cfl` [0, k], k the three range ends (Harten sentence and the local maximum principle) |
| `consistent_order` | 1, 2, 3 |
| Emptying spellings (section 3.4) | a reversed `positive_cfl`, `tvd_cfl`, `von_neumann_cfl`; a negative `monotone_cfl`; a flux times `uR/uR` |

The range of every case is built on the bound of the UNPERTURBED family (section 3.1), also when the scheme is
perturbed: the claim is the classical one, the scheme is not.

## 3. Perturbed specs, and the predictions

A case is **perturbed** when a coefficient of its scheme or entropy pair is moved off its classical value:

| Perturbation | Linear flux | Linear update | Burgers |
|---|---|---|---|
| `sign` | the viscosity's sign flipped; upwind: the other side | the same | Lax-Friedrichs' and Rusanov's viscosity sign flipped; Engquist-Osher `+` -> `-` |
| `factor` | the 1/2 of the average -> 1/2 + 1/10; upwind: the flux times 1 + 1/10 | the same in nu | Lax-Friedrichs' 1/4 -> 1/4 + 1/10; Engquist-Osher's 1/2 -> 1/2 + 1/10 |
| `nolam` | a lam dropped from the viscosity | a lam dropped from nu (the update reads `a/2*(up1 - um1)`) | Lax-Friedrichs' viscosity without `/lam` |
| `u0-weight` | - | `u0` -> `(1 + 1/10)*u0` | - |
| `min` | - | - | Rusanov's max -> min |
| `scale` | the minmod limiter times 101/50 (> 2) | - | - |
| pair `q-sign`, `nonconvex` | q -> -q; eta -> -eta | - | q -> -q; (u^3/3, u^4/4) |

In every kind 2/5 of the compared cases are perturbed (195 of 486; at least a third, as asked).

`expected` (`gen.py`) is what the sentence should give, derived by hand as below. Where nothing is derived it
is `None`. A prediction is not a verdict: it is reported beside the solvers (as predicted / CONTRADICTED / not
decided / not predicted) and enters no comparison with the checker.

### 3.1 Linear three-point schemes

Every linear scheme here has, in nu = a*lam, the update c_-1 u_{i-1} + c_0 u_i + c_1 u_{i+1} with
c_-1 = (Qv + Nv)/2, c_0 = 1 - Qv + e, c_1 = (Qv - Nv)/2, Qv and Nv polynomials of degree <= 2 in nu written by
hand per family and perturbation (`gen.linear`), e = 1/10 for `u0-weight`, else 0. Viscosity form: Qv = q,
Nv = nu; Lax-Wendroff form: Qv = s nu^2; upwind: Qv = |nu| (= sign(a) nu); `sign`: Qv -> -Qv; `factor`:
Nv = 6/5 nu (upwind: both times 11/10); `nolam` (flux): Qv = (q/a) nu, resp. s a nu; `nolam` (update): Nv = a.

- `positive_under_cfl`, `monotone_under_cfl` (nu in [0, c] or [-c, 0] by the sign of a): holds iff every c_k >= 0
  on the range (exact minimum of a quadratic on an interval).
- `local_max_principle_under_cfl`: the same and e = 0 (the weights sum to 1).
- `von_neumann_stable_under_cfl`: e > 0 fails (g(0) = 1 + e). Else g = 1 - Qv (1 - cos) - i Nv sin and
  |g|^2 = 1 + y(-2Qv + 2Nv^2 + y(Qv^2 - Nv^2)), y = 1 - cos in [0, 2]: holds iff Nv^2 <= Qv <= 1 on the range.
- `consistent`: holds iff the average keeps its 1/2 (F(w, w) = a w).
- `consistent_order_p`: sum_k k^j c_k is 1 + e, -Nv, Qv, -Nv for j = 0..3; equal to (-nu)^j as polynomials iff
  e = 0 (p >= 0), Nv = nu (p >= 1), Qv = nu^2 (p >= 2); p = 3 always fails.
- `tvd_under_cfl`, Harten sentence: u_i - H = c_-1 (u_i - u_{i-1}) - c_1 (u_{i+1} - u_i) when e = 0, so it holds
  iff e = 0, c_1 = 0 and 0 <= c_-1 <= 1 on the range (D = 0 with u_{i+1} != u_i refutes c_1 != 0).
- `tvd_under_cfl`, 5-cell grid (a necessary sentence): `holds` when the local maximum principle is predicted
  (non-negative weights summing to 1 make the scheme TVD); otherwise not predicted.
- `entropy_stable_tadmor`, pair (u^2/2, a u^2/2): with F = A a (uL + uR)/2 - K (uR - uL),
  [psi] - [v] F = (uR - uL)((1 - A) a (uL + uR)/2 + K (uR - uL)): holds iff A = 1 and K >= 0 for every lam > 0
  (the `factor` perturbation fails: take uL + uR large); the pair perturbations fail their own conjuncts.

Classical bounds used to place the range ends: positivity, maximum principle, monotonicity, TVD of the
viscosity form: |nu| <= q (q <= 1; the bound 1 for q = 25/16, which fails); von Neumann: |nu| <= sqrt(q)
(q a square: 1/2, 2/3, 3/4, 1); Lax-Wendroff form, von Neumann: |nu| <= 1/sqrt(s) for s >= 1 (s = 1/4 fails
near nu = 0), every other kind: 1; upwind: 1.

### 3.2 Burgers

- Lax-Friedrichs, viscosity q: monotone under lam*abs(u) <= c iff c <= q <= 1 (the three partial derivatives
  are (lam u_{i-1} + q)/2, 1 - q, (q - lam u_{i+1})/2). Entropy pair (u^2/2, u^3/3): [psi] - [v] F =
  (uR - uL)^2 (q/(2 lam) - (uR - uL)/12), so with `cfl` c it holds iff c <= 3q, and without a `cfl` it fails.
  `sign`, `factor`, `nolam`: monotone and entropy fail.
- Rusanov, factor r: entropy with (u^2/2, u^3/3) holds iff r >= 1/3 (worst case uR = -uL); `min` and `sign`
  fail. Monotonicity is not predicted.
- Engquist-Osher: monotone under lam*abs(u) <= c iff c <= 1; entropy stable for every convex pair (an E-flux);
  `sign` and `factor`: monotone fails, entropy not predicted.
- Roe: without the fix the entropy sentence fails (an expansion shock, uL = -uR); with the fix not predicted.
- `consistent`: holds except for `factor` (and Engquist-Osher's `sign`).
- Pairs `q-sign` (the pair conjunct q' = eta' f' fails at w != 0) and `nonconvex` (eta'' = 2w < 0 at w < 0):
  fail for every flux. The pairs (u^4/4, u^5/5) and ((u + 1)^2/2, ...) are predicted only for Engquist-Osher.

### 3.3 Flux-limited upwind

With phi(r) = s*minmod(1, r), Harten's coefficient is C = nu (1 + (1 - nu)/2 (phi(r_i)/r_i - phi(r_{i-1}))).
For s <= 2 and nu in [0, 1], C is in [nu^2, nu(2 - nu)], inside [0, 1]: the Harten sentence holds. For s > 2,
or nu above 1, C leaves [0, 1] (s = 101/50: nu = 1/2 + 1/s gives C > 1): it fails. The local maximum principle
is predicted `holds` where the Harten sentence holds (H lies between u_{i-1} and u_i), else not predicted.

### 3.4 Emptying spellings

30 cases, well-formedness column only (`purpose: well_formed`): every one should read `well_formed: no`, by
the form of the key (reversed range, negative bound) or by the denominator question (`uR/uR`). They are asked
of the solvers like every case and appear in the tables as their own row.

### 3.5 The predicted share of `fails`

Of the 486 compared cases, 457 have a prediction: 285 `fails` (62%) and 172 `holds`; 29 are not predicted.
Per kind (from `python gen.py`):

| Kind | cases | perturbed | predicted fails | predicted holds | not predicted |
|---|---|---|---|---|---|
| `consistent` | 40 | 16 | 5 | 35 | 0 |
| `positive_under_cfl` | 80 | 32 | 62 | 18 | 0 |
| `local_max_principle_under_cfl` | 70 | 28 | 51 | 18 | 1 |
| `tvd_under_cfl`, Harten | 40 | 16 | 32 | 8 | 0 |
| `tvd_under_cfl`, 5-cell grid | 16 | 7 | 0 | 6 | 10 |
| `von_neumann_stable_under_cfl` | 70 | 28 | 39 | 31 | 0 |
| `consistent_order_p` | 40 | 16 | 29 | 11 | 0 |
| `monotone_under_cfl` | 70 | 28 | 47 | 22 | 1 |
| `entropy_stable_tadmor` | 60 | 24 | 20 | 23 | 17 |
| emptying (well-formedness only) | 30 | 0 | - | - | 30 |

## 4. Sample size, seed, time

516 cases: 486 compared, in the counts of the table, and 30 emptying spellings. Seed 20261201; `gen.cases(seed)`
is deterministic (candidate pools enumerated in a fixed order, sampled with `random.Random(seed)`; a test checks
it). The arithmetic: in the feasibility run a query that did not time out took 0.4 to 1.2 s of wall clock (the
solver's import included), and a checker call takes about 0.8 s (measured on four generated-like specs, no
solver). With the VM at a load average near 4 on 2 CPUs we budget 1 s per query: about 2 x 1 + 0.8 = 3 s per
case, 516 x 3 s = 26 minutes. Timeouts dominate: the feasibility run had 14 of 88 queries over 60 s, all in a
minmod limiter, Rusanov's monotonicity, or a denominator in a state. Here those shapes are about 60 cases (the
minmod family, the 5-cell grid, Rusanov and Roe under `monotone_cfl`); if every one timed out in both solvers,
60 x 2 x 60 s = 2 hours. So the run takes between half an hour and about 2.5 hours, and the retry at most 1
hour more: about 3 hours at worst. No case is dropped for time.

## 5. A disagreement

Reported as found, with the spec, the sentence, the witness and the checker's verdict. The witness is
substituted exactly into the sentence (`encode.violates`), and, for the kinds whose conclusion is a value of
the update, the update the checker builds (`physverify.schemes.checks.update`) is evaluated at the witness in
floats by the checker's own evaluator (`physverify.schemes.convergence.ev`), so the report can say which side
is wrong where it can. A disagreement found here is not fixed in this branch (no change to `physverify/`).

## 6. What is not changed after the run

The cases (the seed, `gen.py`), the sentences (`encode.py`) and this page. A fault of `gen.py`'s predictions
is reported as a contradicted prediction, not corrected in the counts. An encoding error, should one be found,
is handled as PREREG.md's "No retuning" says, and listed in RESULTS_FULL.md.

## 7. Files

`gen.py` (cases and predictions), `full.py` (the run: `--run`, `--retry`, `--render`), `report.py` (the
report), `full_rows.jsonl` and `full_retry.jsonl` (working files, one line per case, resumable),
`results_full.json`, `RESULTS_FULL.md`. `power.py` and `power.json`: the known faults (rendered in
RESULTS_FULL.md); that run asks the checker at old commits and is not a generated case.

## 8. The check of the predictions before this commit

For each compared case except the 5-cell grid, 300 points with random rational coordinates (numerators -12..12,
denominators 1, 2, 3, 4, 5, 10; nu put on the line nu = a*lam, (c, s) on the unit circle) were substituted
exactly into the sentence (`encode.violates`). No solver was asked. This can refute a prediction of `holds` and
cannot confirm anything.

First pass: 5 of the 166 sampled cases predicted `holds` had a violating point, and each was a fault of
`gen.py`, not of a derivation: (1) the Engquist-Osher spellings with `abs` and `sqrt` were written without
brackets, `(uL + abs(uL))/2^2/2` (3 cases); (2) the upwind update in the `max`/`abs`/`sqrt` spellings was
wrapped as `u0 - (X - Y)` under the `u0-weight` and `factor` perturbations, which flips a sign (2 cases). Both
were fixed in the spec text only; the pools, the sample and the predictions are the same. Second pass: 0 of 166
cases predicted `holds` have a violating point; 178 of the 285 predicted `fails` have one (the others are not
contradicted, only not found by random points); of the 19 not predicted, 7 have one.

## 9. Not checked by anything here

The predictions of the 5-cell grid; the claim that the 5-cell grid sentence holds when the weights are
non-negative (Harten's theorem, read, not checked); the E-flux property of Engquist-Osher for every convex pair
(read: Tadmor's result on E-schemes); every derivation of section 3 except by the random check above.
