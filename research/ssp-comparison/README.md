# Explicit Runge–Kutta absolute monotonicity pilot

This is a proposed comparison frozen before cohort measurements. All 12 inputs
are known pilot cases, including the smoke inputs. There is no held-out set.
Only setup, input checks, synthetic tests and the smoke calls below have run.

## Reproduce from the repository root

Use Linux x86-64 with compatible manylinux wheels (glibc 2.28 or newer),
CPython 3.12.15 already available to uv, Git history containing the pin, and
access to PyPI or a populated wheel cache. Tested with uv 0.13.4. Run separately.

```bash
bash research/ssp-comparison/run.sh setup
bash research/ssp-comparison/run.sh test
bash research/ssp-comparison/run.sh smoke
```

Setup archives only `physverify` from NumSpec commit
`d95dd93238ca7dce9dbd975f4f0ad31a95df5534` into an importable zip and syncs a
dedicated environment from `requirements.txt` with wheel-only SHA-256 checks.
The checkout's package differs. Both calls use the same interpreter, with the
script directory and archive on the import path. The scripts check the archive
commit, module locations and versions. The environment, archive and caches
stay in ignored `.scratch/`. No root project sync is involved.

The unmodified PyPI wheel is `nodepy-1.1.1-py3-none-any.whl`, SHA-256
`3c7833b65a3977ab683ec9d21bdc865b0e2337a786a3f7d152d0e73a3ec4531d`.
The installed distribution metadata says 1.1.1, while `nodepy.__version__`
says 1.0.1. Installing only the declared dependencies initially gave
`ModuleNotFoundError: No module named 'six'` at `nodepy/snp.py` line 8.
The lock explicitly includes six 1.17.0. A fresh hash-checked wheel reinstall
succeeded. This lock selects one wheel per package for this platform.

## Smoke observations

At the native defaults (`acc=1e-10`, `tol=3e-16`, `rmax=200`), NodePy returned
`0.9999999999308784` for SSPRK22 and `0` for explicit midpoint. NumSpec
returned exact `C=1` with a lower certificate and witness, and exact `C=0`
with a witness and no positive lower certificate, respectively. Smoke checks
presence only. These methods share the scalar stability polynomial
`1 + z + z²/2`, yet midpoint has a negative output entry `P[2,0] = -r²/2`
for every positive r. This distinguishes the tableau question.

The separate NodePy forward Euler control changed only `rmax`. At 0.5 it
returned `inf` and at 2 it returned `1.0`. The output weight on the input
state is `1-r`, so the exact radius is 1. The first return is cap-censored.
Even the second return is a numerical estimate.

## Common mathematical target

Use an explicit s-stage tableau with rational A strictly lower triangular,
b a length-s vector and e all ones. Index from zero. Row 0 is the input stage,
rows 1 through s−1 are internal stages and row s is the output. Retain every
row and the zero final column. In particular keep signed coefficients.
At the negative real argument `z = -r` use a **nonnegative** radius r.

```text
K = [[A, 0], [bᵀ, 0]]             X = I + rK
B = X⁻¹ K = K X⁻¹                  P = rB
v = X⁻¹ e = (I - P)e
C = sup {R ≥ 0 | for every r in [0,R], v(r) ≥ 0 and P(r) ≥ 0 entrywise}
```

For r > 0 the signs of B and P agree in exact arithmetic. Feasibility at
one positive r implies it at every t in [0,r]. Both B(t) and v(t) equal
their r counterparts left-multiplied by `(I - (r-t)B(r))⁻¹`, a finite sum
of nonnegative powers by strict triangularity. Thus a point predicate and
an interval search target the same boundary here. At zero P vanishes even
for signed K, whereas B(0) = K. A negative K entry precludes any positive
interval. This distinction matters for point checks at the origin.

The comparison concerns the supplied tableau, with no stage reduction,
implicit systems, downwind operators or scheme-specific evolution. Interpreting
the radius as an optimal SSP ratio can require irreducibility. No such
assumption is needed for the matrix question. Exclude the unused zero method,
which NumSpec rejects. Neither stability-polynomial radii nor output-only
monotonicity answer this question.

### Native paths and evidence

* In `physverify/schemes/ssp.py`, `method_K` calls `butcher_K` on the supplied
  strings. `am_polys` uses nilpotence and Fraction arithmetic. `am_at`
  evaluates v and P at a rational point. `coefficient` uses `_entries` and
  `first_sign_change` to find a negative leading term at zero or isolate the
  first positive odd-multiplicity root via square-free factors and Sturm
  counts. Keep a non-null `C` as an exact rational, including zero. When
  `C is None`, retain rational `[lo,hi]` and its width (root isolation target
  below 2⁻⁶⁴). The lower certificate may use a simpler `r < lo`. Even with
  exact positive C, `hi` can be a point strictly above C for a witness.
* `shu_osher_certificate` folds v into column 0 of P, takes beta = P/r,
  checks signs and ratio, and reconstructs K. This proves a lower bound
  under the forward Euler hypothesis. `class_witness` attempts an admissible
  scalar right-hand side with a negative stage at a larger step. Record
  whether it reaches the output and the actual step (for zero C this is
  positive even though hi is zero). A witness at one larger step alone
  does not establish the exact threshold. Keep the sign argument, certificate,
  optional witness and independent replay status separate.
* In `nodepy/runge_kutta_method.py`, `ExplicitRungeKuttaMethod(A,b)` accepts
  object arrays normalized by `nodepy/snp.py`. The inherited
  `RungeKuttaMethod.absolute_monotonicity_radius` calls
  `nodepy/utils.py:bisect` with `_is_absolutely_monotonic`. The implementation
  augments A **and b**, casts to binary64 even on symbolic inputs, rejects
  `abs(det(X)) < tol` (exact determinant 1 here), solves for B and computes
  v as row sums of I−rB. It rejects minima of **B** or v below −tol.
  This permits P entries down to −r·tol. Floating solves and tolerances
  need not preserve the exact interval property.
* Bisection starts with lower endpoint 0 without checking it, tests midpoints,
  and returns the lower endpoint once the width is at most acc. A return
  at least `rmax-acc` becomes `np.inf`. Preserve that sentinel and the cap.
  It supplies no evidence of mathematical infinity. A finite estimate,
  including zero, has no certified error bound from acc alone.
  `canonical_shu_osher_form` is a separate diagnostic. A synthetic test
  produced mixed SymPy floats with a Python Fraction radius. Use a SymPy
  Rational radius and check types before treating its entries as exact.
  The native radius routine always follows its own numerical path.

## Frozen inputs and precision

`known-pilot.json` (SHA-256
`91e2a57a3da22d7685ebc9b994720aba5feced697cb08e41b1d9ffc3ea1be272`)
contains only identifiers and dense A,b arrays of reduced rational strings.
The adapters receive arrays and settings without identifiers or target values.
`prepare` compares the full exact NumSpec K and NodePy's symbolic A,b
against the strings parsed as Fractions before the native numerical cast.

* The five standard inputs are forward Euler, SSPRK22, SSPRK33, explicit
  midpoint and classical RK4. NumSpec's named K matrices are structural
  cross-checks where available. All calls use explicit Butcher data.
* For s = 3, 4, 6, 8, 12, SSP(s,2) uses `A[i,j] = 1/(s-1)` for j < i and
  zero elsewhere, with `b[j] = 1/s`. This follows by taking s−1 forward
  Euler substeps of size h/(s−1), then mixing one more such substep with
  the input in proportions (s−1)/s and 1/s. Hence `c[i] = i/(s-1)`,
  `sum(b) = 1` and `bᵀc = 1/2`. Tests match the exact A,b of NodePy's
  `SSPRK2(s)` for each s, ignoring dense output. To see the bound, put
  `q = 1-r/(s-1)`. Internal `v[i] = q^i` and
  `B[i,j] = q^(i-1-j)/(s-1)` for j < i. Output
  `v[s] = (1+(s-1)q^s)/s` and `B[s,j] = q^(s-1-j)/s`.
  These stay nonnegative up to s−1, then v[1] becomes negative.
* The boundary pair perturbs midpoint with `A[1,0] = 1/2` and
  `b = (t,1-t)` for `t = ±1/10^10`. It preserves consistency, with no
  second-order requirement. Output `B[2,0] = t-r(1-t)/2` is immediately
  negative for the minus case. For the plus case it binds at
  `2t/(1-t) = 2/9999999999`. Up to there the other B entries are
  nonnegative, `v[1] = 1-r/2` and `v[2] = 1-r+r²(1-t)/2` are positive.

`conversion_errors` subtracts each exact coefficient from the exact rational
value of its binary64 cast. The test prints every nonzero per-array maximum
absolute error. Across the manifest the largest A error was
1/54043195528445952 (1/3) and the largest b error was 1/27021597764222976
(2/3). Both boundary b arrays had maximum 45487/5497558138880000000000.
The smoke and cap inputs are exactly representable. These figures describe
input conversion only, without solve, tolerance or search errors.

The seventh test isolates tolerance without any radius search. For a
synthetic two-stage input with `A[1,0]=2`, `b=(3/4,1/4)` at the dyadic
`r=1/2+2^-35`, exact v[1] is −2⁻³⁴. The native point predicate rejected
it at tol 3e−16 and accepted it at 1e−9.

## After review only

1. **Primary comparison.** Preserve all 12 cases in manifest order and use
   the native settings from smoke. Save the raw return, settings, evidence
   and status of each side. Report signed and absolute estimate differences
   from exact C using the exact binary value returned. For enclosures report
   the signed difference interval `[estimate-hi, estimate-lo]` and distance
   to the interval. Keep zero distinct from a small positive estimate.
   Do not infer correctness from agreement. Report exceptions, unsupported
   inputs, missing baselines, input mismatches, timeouts, nonfinite failures
   and cap censoring separately. Keep these in the denominator without
   counting them as incorrect. Report comparable pairs out of 12 and list
   every exclusion. No case replacement or selective retries.
2. **Controls.** Repeat the two forward Euler cap settings separately.
   On all 12 inputs hold rmax at 200 and cross tol in {3e−16, 1e−9} with
   acc in {1e−10, 1e−13}. Reuse the primary cell, leaving 36 additional
   NodePy calls per repetition. Compare changes at fixed acc and at fixed
   tol separately. No selection of whichever setting agrees best.
3. **Point diagnostics.** Use exact offsets δ = 1/10¹². Probe forward
   Euler, SSPRK22 and SSPRK33 around 1, the five family members around s−1,
   and boundary_plus around 2/9999999999. At each bound R take R−δ, R,
   R+δ. For midpoint, RK4 and boundary_minus take 0, δ, 2δ (no negative
   radii). This gives 36 points. RK4 has internal `P[2,0] = -r²/4`.
   Preserve row and column indices, internal versus output minima and signs
   including exact zeros. Record the origin conventions separately.

   Use `probes.canonical(data, r)` with a Fraction for independent rational
   forward substitution on `[e | K]`. Check `nonnegative(v,P)` and
   `nonnegative(v,B)` separately. Compare every v,P entry to
   `ssp.am_at(K,r)` and NodePy's auxiliary canonical form with a SymPy
   Rational argument, flagging mixed precision. Record the native
   `_is_absolutely_monotonic(float(r), tol)` at both tolerances. Save the
   signed r cast error. Recheck the rounded A,b,r as exact binary rationals
   by converting floats with `Fraction.from_float` before forward substitution.
   This separates data rounding from numerical predicate effects. A few
   point checks cannot certify a supremum.
4. **Evidence and costs.** Use four repetitions per case, alternating first
   tool by case index plus repetition parity, two starts each. Run fresh
   processes serially on one host, with the same thread settings as
   `run.sh`. Record platform, CPU, BLAS, interpreter, lock and input hashes.
   Apply a 120 s wall timeout per process, including setup and serialization,
   with the same limit for separate replay jobs. Report 48 attempted pairs
   (96 primary calls), eight cap controls and 144 additional sensitivity
   calls as separate budgets. Run point diagnostics once outside timings.
   Preserve per-attempt elapsed wall time, user and system CPU, peak RSS,
   exit status, artifact bytes and partial costs even on failure. Report
   totals across all attempts alongside per-case spread and paired completion
   counts. Include imports, preparation, calculation, serialization, controls,
   diagnostics and replay in overall cost accounting.

   Record native calculation time separately from process startup and I/O.
   NumSpec bundles proof generation with its search. Keep that inclusive
   time and separately instrument certificate and witness calls in a
   diagnostic pass (one per case, charged separately, no source edits).
   Replay saved evidence in independent processes, checking exact row sums,
   signs, ratios, reconstructed K, the witness function and all stage values.
   Track missing or failed replay and the proof of the upper bound separately.
   NodePy provides an estimate with no native proof to replay. Mark that
   phase unavailable. Do not rank speed across different evidence levels.
