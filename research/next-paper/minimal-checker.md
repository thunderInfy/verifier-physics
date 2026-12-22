# Smallest verified checker for the Python-only verdicts

**Recommendation: build a smaller thing.** Build one byte reader and one fixed Lean statement per claim kind, and prove
each verdict in a small generated file with `ring`/`norm_num`. Start with linear three-point schemes: 14 of the 62
and 8 of the 13. Do not build a general certificate checker now.

**Reason.** The gap is the hand-made link from spec to statement. The mathematics is small. Once the statement is a fixed
`Holds bytes claim`, a wrong generator can only make a file fail, so a generated proof and a checker give the same
theorem with the same trust. The checker's soundness proof is extra work that closes no extra verdict.

Labels: **[proven]** checked by Lean on record, **[tested]** computed by a script here, **[estimated]** my judgement.
No Lean was run for this memo; every Lean statement below is unchecked.

## 1. The verdicts, by certificate type
From the measured store, by `minimal_checker_groups.py` (output: `minimal_checker_groups.txt`) **[tested]**. It stops
unless the totals are 62 and 13. `*` = a copy of the same spec and claim also counted; "done" = the whole
claim is proved in `Closed.lean`, `Periodic.lean` or `Error.lean`, with the statement matched to the spec by hand.

**Exact Python only: 62 = 47 with no cited theorem + 15 that also cite one.** 5 are copies.

| Type | No. | Units and claims | Decider | Fact established | Certificate | Done |
|---|---|---|---|---|---|---|
| L three-point linear | 14 | `consistent_order_p`: LF, LW, LW*, upwind, upwind*, FTCS. `von_neumann_stable_under_cfl`: LF, LW, upwind, outside upwind. `stable_for_small_cfl`: LF, LW, upwind. `consistent`: upwind in update form | `linear.truncation_order`, `von_neumann`, `von_neumann_small_cfl`; `checks.consistency` | moments `sum c_k k^j = (-nu)^j`; `nu^2 <= d <= 1` on an interval, `d = c_-1 + c_1` | none for the moments; split points for the signs | 7 |
| V variational Taylor | 9 | `consistent_order_p`: anharmonic, central-quartic, free-particle-2d, mixed-quadrature, oscillator midpoint, oscillator rectangle (2 claims), position-dependent mass (midpoint, rectangle) | `variational.judge_order` | the coefficients of `h^0..h^(p-1)` in `DEL/h + EL` vanish | none (expand and compare) | 0 |
| I rational identity | 7 | `stated_identity`: amplification, 2 entropy balances, entropy-conservative flux (also as outside `tecno`), entropy pair, LF viscosity | `identity.stated_identity` | LHS - RHS has zero numerator | none, or the denominators | 0 |
| S piecewise sign | 6 | `entropy_stable_tadmor`: Burgers EO, LF, Rusanov, EO integral, Godunov squared, Rusanov `u^2` | `checks.entropy_stability` | a cubic has one sign on each sign cell | per cell: a nonnegative combination | 0 |
| R Runge-Kutta form | 5 | `ssp_preserves`: MUSCL (SSPRK33 for TVD and max principle, SSPRK54), upwind (SSPRK33, RK4) | `ssp.ssp`; RK4 only by `ssp.ssp_linear` | a Shu-Osher form with weights >= 0, plus the Euler step's property | the weights | 0 |
| H 2x2 discriminant | 3 | `hyperbolic`: 3 shallow-water specs | `systems.hyperbolicity` | `tr^2 - 4 det > 0` for `h, g > 0` | none | 0 |
| C limiter class | 2 | `tvd_limiter_class`: Sweby, van Leer | `harten_class.limiter_class` | univariate inequalities on pieces | split points | 0 |
| W WENO series | 1 | `reconstruction_order_p`: WENO5-M | `reconstruction.decide` | low series coefficients vanish | none, but 1168 monomials | 0 |
| X cites a theorem | 15 | next table | | hypotheses only | | 4 |

**The 15 that cite a theorem.** A checker closes their hypotheses only; none becomes end to end.

| Cited | No. | Units and claims | What a checker could close |
|---|---|---|---|
| Lax-Richtmyer | 4 | `converges_order_p`: LF, LW, LW*, upwind | order and von Neumann (type L) |
| Crandall-Majda | 7 | `correct_shock_speed`: EO, LF, LF*. `selects_entropy_solution`: EO, EO*, LF, Rusanov | monotonicity, conservation, consistency, Lipschitz flux |
| Tadmor | 3 | `selects_entropy_solution_semidiscrete`: EO, LF, Rusanov | the entropy inequality (type S) |
| Lax-Wendroff | 1 | `limit_is_weak_solution`: LF | conservation, consistency |

`Error.lean` proves a rate for the 4 Lax-Richtmyer rows without that theorem, for its fixed test (`nu = 1/2`, `T = 1/4`,
even `n`) **[proven]**. I still count them here, since the verdict itself cites the theorem.

**Restricted Lean statements: 13, none citing a theorem.** 3 are copies. All leave out part of the claimed range
(`nu = 0`, or `lam < 0`). Deciders: `checks.positivity` (`c_k(nu) >= 0`), `harten.tvd` (Harten's lemma, in Lean). Certificate: split points.
- **L, three-point linear: 8, all done.** `positive_under_cfl`: LF, LF*, upwind, LF and upwind in update form, harten-q, outside upwind. `tvd_under_cfl`: harten-q.
- **N, wider or non-linear: 5, 3 done.** `positive_under_cfl`: ssp-rk2 (5 points). `tvd_under_cfl`: minmod, minmod*, and superbee, superbee* (not done).

## 2. What one design can honestly cover
| Step | Adds, of the 62 | Adds, of the 13 | Cited rows made end to end |
|---|---|---|---|
| 1. Type L | 14 | 8 | 0 of 15 |
| 2. Types I, H, V | 19 (running total 33) | 0 | 0 of 15 |
| Not covered | 14 (S 6, R 5, C 2, W 1) | 5 | 15 |

Step 1 has little new mathematics: 15 of its 22 verdicts are already done. What it adds is bytes in for all 22, and
proofs of 7 new ones (6 orders, 1 consistency). Step 2 is mostly new. Types S and R need case splits or stage data; W is too large.

**Bytes in: what the reader must gain.** `Pipeline.lean` reads two fixed layouts of Burgers fluxes, so it is the wrong base.
Start from the milestone branch's `SpecReader.lean`: general JSON, expression trees, and a 21,762-byte spec read by
`decide +kernel` **[proven there, not on main]**. Every spec in L, I, H and V is under 1,700 bytes **[tested]**.

| Family | Additions to `SpecReader.lean` |
|---|---|
| L (22) | single-spec layout (no `schemes` list); `params` as rationals (`"3/2"`, `"433/500"`); names `lam`, `a`, `um1`, `u0`, `up1`; the `update` form; division by an expression (`/(2*lam)`); `named_claims`, order and range fields |
| I (7) | the `stated_identity` block, `let` substitution, unary minus, `z^-1`, a symbolic derivative (`eta'`) |
| H (3) | vector fluxes, state names, the domain, symbolic derivatives for 2x2 Jacobians |
| V (9) | the variational layout, `x_0`, `x_1`, `x_dot`, dimensions ignored explicitly, derivatives of both Lagrangians |
| Not planned | S and Burgers X rows: `abs`, `max`, `min`. N, C: limiters, 5-point names. R: Runge-Kutta tables. W: the weights |

## 3. The design for step 1
**Input.** The file's bytes as numerals, and a claim `k`. **Certificate.** A list of rational split points per range, else
nothing: the coefficients are recomputed. On each piece the Bernstein coefficients must be `>= 0`.

```lean
-- UNCHECKED. F and f are the meanings of the two trees that the reader returns; a is the parsed speed.
inductive Claim | consistent | order (p : ℕ) | fourier (lo hi : ℚ) | smallCfl | positive (lo hi : ℚ) | tvd (lo hi : ℚ)
def Spec.step (s : Spec) (lam l u r : ℝ) : ℝ := u - lam * (s.F lam u r - s.F lam l u)  -- or the update as written
def Order (s : Spec) (p : ℕ) : Prop :=
  ∀ (v : ℝ → ℝ) (M : ℝ), ContDiff ℝ (p+1) v → (∀ x, |iteratedDeriv (p+1) v x| ≤ M) → ∀ lam : ℝ, lam ≠ 0 →
    ∃ C, ∀ h x, 0 < h → |v (x - s.a*lam*h) - s.step lam (v (x-h)) (v x) (v (x+h))| ≤ C * h^(p+1)
theorem sound (bytes : List ℕ) (k : Claim) (c : Cert) (h : check bytes k c = true) :
    ∃ s, readSpec bytes = some s ∧ k ∈ s.claims ∧ s.a ≠ 0 ∧ Holds s k   -- Holds s (.order p) = Order s p, and so on
```

The recommended route proves the conclusion of `sound` directly: a generated file has the bytes, `readSpec bytes = some s`
by `decide +kernel`, and `Holds s k` by `ring`/`norm_num` plus one general lemma per claim kind.

**The point `lam = 0`.** Lean sets `x/0 = 0`, so LF's flux read literally gives `step = u` at `lam = 0`, not the limit
`(l+r)/2`. For ranges containing 0, `Holds` must speak of the continuous extension of the step, as `Closed.lean` does.

**Trusted.** The Lean kernel and its three standard axioms; the definitions of `readSpec` and `Holds`, read once by a person;
the comparison of the byte list with the file on disk, which is outside Lean. **Not trusted:** Python, the generator, certificates.

**Lemmas needed.** Taylor with remainder (`smooth_remainder` in `Error.lean` does `p = 1, 2`, enough for these specs);
`fourier_iff` and `of_coefficients` (`Periodic.lean`); `three_bounds` (`Closed.lean`) **[all proven]**. New: moments imply `Order`.
Only the checker route also needs a polynomial normaliser with an evaluation lemma, and Bernstein nonnegativity.

**Worked example: `schemes/advection-lax-wendroff.json`, order 2** (572 bytes; by hand, arithmetic **[tested]** by script).
1. Bytes to spec: flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/2`, PDE flux `a*u`, `a = 1`, claim `order 2`.
2. Flux coefficients in `lam`: `uL: 1/2 + lam/2`, `uR: 1/2 - lam/2`.
3. Step coefficients, `nu = lam`: `c_-1 = (nu + nu^2)/2`, `c_0 = 1 - nu^2`, `c_1 = (nu^2 - nu)/2`.
4. Moments: `c_-1 + c_0 + c_1 = 1`; `c_1 - c_-1 = -nu`; `c_1 + c_-1 = nu^2`. These are `(-nu)^j` for `j = 0, 1, 2`: **accepted**, empty certificate.
5. Control: for `order 3`, `c_1 - c_-1 - (-nu)^3 = nu^3 - nu`, not zero: **rejected**.

**When a certificate is needed: harten-q on `[0, 433/500]`.** Here `c_1 = (nu - 1/2)^2 / 2`, with a double root inside the range.
Its degree-2 Bernstein coefficients are `1/8, -183/2000, 33489/500000`, so the plain test fails. Splitting at `1/2`
gives `1/8, 0, 0` and `0, 0, 33489/500000`: accepted **[tested]**.

## 4. Checker or one generated file per verdict
| | Verified checker | Generated file (recommended) |
|---|---|---|
| Final theorem and trust | `Holds bytes k`; kernel, reader, `Holds` | the same |
| Verdicts it would close, steps 1 and 2 **[estimated]** | 33 of 62, 8 of 13; 0 of 15 cited | the same |
| Extra proof work | normaliser, Bernstein test, soundness | none |
| Better when | hundreds of specs, or unseen ones | tens of known specs, as here |

The cheap route is as good for these 75 verdicts. What today's generated files lack is the fixed `Holds bytes k`: build that.
Case splits are what cost: monotonicity files took 3.7-24 s for 1-8 cells but 675-709 s for Rusanov's 32 **[on record]**, so S waits.

**Kernel cost.** For L, I, H and V, the Python deciders make at most 734 monomial products, and no polynomial exceeds 38
terms **[tested; a proxy]**. So I expect the kernel to cope without `native_decide` **[estimated]**. WENO5-M (1168 monomials) stays out.

## 5. First experiment, and what would falsify the plan
One Lean file per item, `lake env lean` under `/usr/bin/time -v`, with cost taken above an imports-only file. Limits are my choice.

| Verdict | Operation | Pass | Fail |
|---|---|---|---|
| A. LW `consistent_order_p`, `p = 2` | `readSpec bytes = some s` by `decide +kernel` (572 bytes), then `Holds s (.order 2)` by `ring` | <= 10 s and <= 4 GB | anything more, or `native_decide` needed |
| B. `position-dependent-mass-midpoint`, `p = 2` (largest: 734 products) | the `h^0` and `h^1` coefficients are zero, twice: normaliser by `decide +kernel`, and `ring` | <= 60 s and <= 8 GB | anything more |

A decides whether to go on at all. B decides the proof method: if only `ring` passes, the checker is dead; if only the
normaliser passes, build it; if both pass, stay with generated files. B can be run without a soundness proof.

The plan is wrong if:
- A fails after the reader uses only structural or fuelled recursion;
- `Holds` needs a side condition that differs from spec to spec, so a person must read each file again;
- one proof template closes fewer than 20 of the 22 step 1 verdicts;
- changing one coefficient, range end or claimed order in the bytes does not make the file fail.

## 6. Prior work (short search, no novelty claim)
I read these only through a page-summary tool: one abstract, one package page, and the Lean part of one paper. I did not check their proofs.
- [`sos` for Lean](https://reservoir.lean-lang.org/@leanprover/sos): sum-of-squares certificates over the rationals, checked with
  `decide +kernel`. The page gives no timings. It is a candidate for type S.
- [Bronder, arXiv 2612.10117](https://arxiv.org/html/2612.10117): a polynomial identity checked in the Lean kernel without `native_decide`,
  using binary trees; expansions reach 937 monomials; the three largest steps raise the heartbeat limit. No time or memory given.
- [Tekriwal, Duraisamy, Jeannin, arXiv 2103.13534](https://arxiv.org/abs/2103.13534): the Lax equivalence theorem in Coq, applied to one scheme.

**Not checked:** any Lean statement here; kernel time or memory; the reader additions; type V's remainder lemma, perhaps step 2's hardest part.
