# Signed closed Courant intervals for eleven workshop verdicts

## Offline replay

Use a Git checkout with the original history. The replay reads historical
files with `git show` and compares them with the current inputs. A source
archive or a shallow clone missing any of these commits or their input
blobs is insufficient.

| Input | Required commit |
|---|---|
| Original collection | `1d73a80e0d344eefb250d34cc0ba3649686009d1` |
| Retry | `b2cafbebed25a0aab659616eaafcd8db90c49426` |
| Public artifact, Lean sources and dependency pins | `d95dd93238ca7dce9dbd975f4f0ad31a95df5534` |

Have Git, uv, Python 3 with assertions enabled, and elan with
`leanprover/lean4:v4.30.0-rc1` already installed. Use a local Lake packages
directory prepared for [the manifest](../../lean/lake-manifest.json) with
that toolchain. It must contain the `mathlib` Git checkout at
`f369f66ea08e49c46a2fffaceb6699e6bef11555` and the prebuilt modules for
Mathlib and its imports under each package's `.lake/build/lib/lean`.
The replay checks the Mathlib Git revision and trusts the local compiled
artifacts.

From the repository root, use the default `lean/.lake/packages` directory
with this command.

```sh
uv run --offline --no-project python -B research/closed-cfl/replay.py
```

To reuse another local cache, set `CLOSED_CFL_PACKAGES` to the directory
**containing** `mathlib` and its sibling packages. Relative paths resolve
from the repository root. For example, for a cache in `cache/packages` run

```sh
CLOSED_CFL_PACKAGES=cache/packages uv run --offline --no-project python -B research/closed-cfl/replay.py
```

The replay uses `elan run` without installation and never runs a Lake build,
updates the cache or downloads dependencies. It sets `LEAN_PATH` to a
temporary directory followed by the manifest packages' compiled library
directories. It compiles `PhysVerify/Harten.lean` and `PhysVerify/Scheme.lean`
into the temporary directory, then checks [Closed.lean](Closed.lean) on
standard input with one appended type check per row. All proof checks use
`lean -j1 -DwarningAsError=true`. Only for the unmodified Harten dependency,
the replay turns off `linter.unusedSectionVars` because
`monotone_max_principle` has an unused ordered-ring instance.

A successful run reports 11 rows passed and 11 axiom reports checked.
The only permitted axioms are `propext`, `Classical.choice` and `Quot.sound`.

## What the rows identify

At `d95dd93238ca7dce9dbd975f4f0ad31a95df5534`, see
`papers/workshop-exact-checker-supplement/main.tex` lines 321–358 and
`benchmark/sign_cover/ASSURANCE_PIN.md`. The corresponding submitted text is in
`papers/sclit-2027/{evaluation,supp-audit}.tex`. This is separate research
evidence for the 8 positivity and 3 TVD verdicts classified as restricted.
The archived results and assurance classification are unchanged.

[rows.py](rows.py) is the occurrence map. It selects VERIFIED whole-statement
rows of these two kinds from the pinned `lean_measured_b2cafbe.json` using
the distinction in `tools/sign_cover.py` between whole statements and per-cell
records. It compares the entire ordered selection against `ROWS`, including
the zero-based claim index, deciding check, old theorem tag and stored
20-hex-digit file key. It checks the accepted records, including the separate
minmod square-root result. These records identify the previous evidence.
The new proofs depend only on the replayed Lean definitions and lemmas.

For each of the 10 units, the script checks the spec bytes at collection
(`1d73a80`), retry (`b2cafbe`), public artifact and current checkout against
a full SHA-256 digest. It reconstructs the benchmark names in first-occurrence
order from the archived `claims.json` and `dev_readings.json`, grouping by
relative path **and override** as in `measure_lean.bench_specs`. All selected
overrides are `{}`. The outside upwind and SSPRK2 positivity overrides for
`[0,2]` are separate refutations. Multiple readings of the same grouped claim
give one verdict. LF flux and minmod each occur in two suites. The two
speed-one upwind files have different bytes. The quadratic file contributes
two claims.

## What Lean checks

The formula translation from JSON to [Closed.lean](Closed.lean) is **manual**.
The script checks the file identities and supplies the actual speed, bounds
and property in Lean type ascriptions against those translations. It does
not verify the parser or prove that a spec string denotes a particular Lean
term. The stencil is `[um2, um1, u0, up1, up2]`. Following `checks.update`,
fluxes give `u0 - lam * (F_right - F_left)` with the second interface shifted
left one cell. Each PDE has flux `a*u`.

| Lean result | Verdicts | a | Signed ν | Previously omitted | ν = 0 |
|---|---:|---:|---|---|---|
| `lfFlux_closed` | 2 positivity | 1 | [−1,1] | [−1,0] | neighbor average by extension |
| `lfUpdate_closed` | 1 positivity | −1/2 | [−1,1] | [0,1] | neighbor average directly |
| `upFlux_closed` | 2 positivity | 1 | [0,1] | 0 | identity |
| `upUpdate_closed` | 1 positivity | 3/2 | [0,1] | 0 | identity |
| `rk_closed` | 1 positivity | 1 | [0,1] | 0 | identity |
| `minmod_closed` | 2 TVD | 1 | [0,1] | 0 | identity |
| `q_positive`, `q_tvd` | 1 positivity, 1 TVD | 1 | [0,433/500] | 0 | smoothing by extension |

The original `lean_cert.positivity_statement` and `_tvd_head` require
`0 < lam` and both closed bounds on `a * lam`. For a physical step with
positive dt and dx, ν has the sign of a. Each `Closed` proof establishes
nonzero speed, equality for every λ in the formula's domain, continuity in
ν for each stencil, the displayed zero value, and the property for **every**
real ν between the bounds. Thus `Closed.onSource` gives the original
conclusion for any admissible physical step. Signed algebraic coverage
includes zero and, for LF, the opposite sign without interpreting these as
positive time steps.

* The two singular sources require λ ≠ 0 before evaluating either interface
  (denominator 2λ). Cancellation uses this hypothesis. The extended **step**
  has left, center and right weights `(q+ν)/2, 1-q, (q-ν)/2`. LF takes q = 1.
  For q = ν² + 1/4 the zero step is `u0 + (up1 - 2*u0 + um1)/8`.
  Neither written flux is defined at zero. The regular LF update uses the
  same weights for a = −1/2, including λ = 0.
* `Positive` includes both `Scheme.NonnegComb` and its nonnegative-input
  consequence. Upwind uses q = ν. The two SSPRK2 stages yield the three
  weights `ν²/2, ν(1-ν), (1+(1-ν)²)/2` starting at um2.
* `Scheme.TVD` compares total variation on every positive periodic size and
  every real state. Both TVD proofs use `Scheme.tvd_of_incremental`.
  For quadratic viscosity the two interface coefficients sum to q ≤ 1.
  For minmod, `roots` checks the square-root expansion in `expr.piecewise`
  (all radicands are squares). Each limited slope is a factor in [0,1]
  times the common jump, including a separate flat-jump case. This gives
  C = 0 and 0 ≤ D ≤ 1. The earlier closed local maximum principle record
  alone does not state TVD.
* `zero_control` distinguishes the identity patch on a center impulse from LF
  (0) and quadratic viscosity (3/4). `sign_control` distinguishes ν = −1
  from its absolute value on a right impulse. Both are checked equalities.
