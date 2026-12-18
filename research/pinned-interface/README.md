# Six pinned Burgers interface inequalities

[Interface.lean](Interface.lean) proves the six `VERIFIED` instances of
`entropy_stable_tadmor` in the [measured store](../../papers/scheme-claims/lean_measured_b2cafbe.json).
The [assurance table](../../benchmark/sign_cover/ASSURANCE_PIN.md) counts six in
the “exact Python only” row. These are supplementary proofs. The archived
measurements, labels and paper stay unchanged.

## Exact scope

Write `x = uL`, `y = uR`, `Δg = g(y) − g(x)`, `v = η′`, `ψ = v f − q`.
Each of the six theorems in namespace `PinnedInterface` proves convexity on the whole real
line, derivative witnesses for `η′ = v`, `η″ ≥ 0`, `q′ = v f′`, and

```text
Q = Δψ − Δv F(x,y) ≥ 0.
```

This is the semi-discrete interface criterion. Convergence, entropy solution
selection, time integration and fully discrete entropy inequalities are outside
the statement. In particular the separate claim
`selects_entropy_solution_semidiscrete` would require further reasoning.
See [claims.py](../../physverify/schemes/claims.py) for the equivalent check
and [checks.py](../../physverify/schemes/checks.py) for `entropy_pair`,
`_cfl_atoms`, `_convexity` and `entropy_stability`.

| Stored direct id or benchmark component | Theorem | Domain and entropy |
|---|---|---|
| [schemes/burgers-engquist-osher.json](../../specs/generated/burgers/engquist-osher.json) | `engquistOsher` | All real pairs, default |
| [schemes/burgers-lax-friedrichs.json](../../specs/generated/burgers/lax-friedrichs.json) | `laxFriedrichs` | λ > 0, λ abs(x) ≤ 1, λ abs(y) ≤ 1, default |
| [schemes/burgers-rusanov.json](../../specs/generated/burgers/rusanov.json) | `rusanov` | All real pairs, default |
| C09 reading 1 [specs/burgers-engquist-osher-integral.json](../../benchmark/scheme-claims/specs/burgers-engquist-osher-integral.json) | `integralEO` | All real pairs, default |
| C17 reading 2 [specs/burgers-godunov-squared-form.json](../../benchmark/scheme-claims/specs/burgers-godunov-squared-form.json) | `squaredGodunov` | All real pairs, default |
| C20 reading 1 [specs/burgers-rusanov-u-squared.json](../../benchmark/scheme-claims/specs/burgers-rusanov-u-squared.json) | `doubledRusanov` | All real pairs, declared |

The default has `f = η = u²/2`, `q = u³/3`, `v = u`, `ψ = u³/6`.
C20 has `f = η = u²`, `q = 4u³/3`, `v = 2u`, `ψ = 2u³/3`.
Only Lax–Friedrichs uses λ. The other five hold independently of λ.
In particular `monotone_cfl` is irrelevant. Both orientations, zero states,
ties, the diagonal and closed CFL endpoints are included.

The benchmark keys are `benchmark/scheme-claims ["<component path>", {}]`.
[claims.json](../../benchmark/scheme-claims/claims.json) requests just
`entropy_stable_tadmor` for C09 and also `consistent` for C17 and C20.
The proofs here address the entropy component alone. C17 reading 1 (a
different expression, recorded as UNKNOWN) is excluded. C16 reading 1
overrides the LF entropy options to remove the bound and was refuted.

## Certificate

* `standardQ` reduces the criterion to
  `R = (y³ − x³)/6 − (y − x) F`. Doubling the equation and entropy
  doubles the numerical flux and gives `4 R` by `doubledQ`.
  For scale c = 1 or 2, `star_spec` identifies
  `S = c (x² + xy + y²)/6` with `Δψ/Δv` off the diagonal and with
  `f(x)` on it. The two Q identities give `−Δv (F − S)` everywhere.
  This also connects the store-era polynomial quotient to the current
  division-free check. `diagonal` gives Q = 0 for any finite flux there.
* `viscous` factors R for `F = (x² + y²)/4 − a (y − x)/2` as
  `(y − x)² (6a − (y − x))/12`. Both absolute states bounded by a
  suffice. `rootMax` reduces the local speed to the maximum of the two
  magnitudes. LF uses `a = 1/λ`, derives both bounds from its hypotheses
  and proves `2λ > 0` before clearing the denominator.
* `splitFlux` combines `a = max(x,0)` and `b = max(−y,0)`.
  For nonnegative states R is `(y − x)² (2x + y)/6`, for nonpositive
  states `(y − x)² (−2y − x)/6`. Across zero in increasing order the
  flux vanishes. For `x ≥ 0 ≥ y`, the combination is at least
  `(a² + b²)/4`, so R is at least `(x − y)³/12`.
  Both the sum of half squares and half the squared maximum satisfy
  these bounds. The input roots are all square roots of squares.
  Lean checks the root rewrites and `integral_eq` proves the integral
  formula equals the split sum. All remaining divisors are positive constants.

Three Lean controls accompany the proofs. `droppedBound` proves Q < 0
at λ = 2 and (−2, 2) for LF. `wrongDirection` proves Q < 0 when only
the EO flux arguments are reversed at (0, 1). `scaleCheck` proves
Q = 16/3 at (−1, 1) for C20.

## Supplementary LF threshold

The archived `laxFriedrichs` proof uses the bound 1. The unbounded
counterexample `droppedBound` reaches 4 for both scaled states. Neither
settles what happens between them. [LF.lean](LF.lean) gives a separate
hand-derived result for the same `lf` and the default entropy pair.
For each fixed real λ > 0 and real c ≥ 0, `lfThreshold` proves

```text
(∀ x y, λ |x| ≤ c → λ |y| ≤ c → Q(x,y,lf x y λ) ≥ 0)  ↔  c ≤ 3.
```

The Lean statement uses `Interface`, including the already proved
`standardPair`. The key is the exact factorization from `viscous`.
For this flux, `lfFactor` gives

```text
Q = (y − x)² (6/λ − (y − x)) / 12.
```

The largest possible jump is 2c/λ, attained at (−c/λ, c/λ).
For c ≤ 3 the second factor stays nonnegative, with equality at that
corner for c = 3. At c = 0 the only pair is (0, 0) and Q = 0.
For c > 3 the corner has a positive jump and a negative second factor.
`lfFailure` proves strict negativity there.

This optimum applies only to the semi-discrete two-point inequality on
these symmetric state intervals. It gives no fully discrete time-step
guarantee, monotonicity or order-preservation condition, or order of
accuracy. It leaves the six archive entries unchanged. We make no claim
of novelty or automated synthesis.

## Focused replay

From the repository root, run

```sh
uv run --offline --no-cache --no-project python3 -B research/pinned-interface/replay.py
```

Have Git, uv, Python 3.11 or later and the pinned Lean toolchain
(`leanprover/lean4:v4.30.0-rc1`) installed locally. The Git checkout must
include the historical objects listed below. A shallow clone or source
archive may lack them. The replay also needs a Mathlib Git checkout at
`f369f66ea08e49c46a2fffaceb6699e6bef11555` and prebuilt Lean modules for
Mathlib and its dependencies using this toolchain.

The default packages directory is `lean/.lake/packages`. To reuse a
prebuilt cache elsewhere, set `PINNED_INTERFACE_PACKAGES` to the absolute
path of the directory containing `mathlib/` and its sibling dependencies.
The replay sets `LEAN_PATH` from `*/.lake/build/lib/lean` under that directory
and runs `lean -j1 -DwarningAsError=true --stdin` from `lean/`. It reads
the builds without invoking Lake or producing local Lean objects.

The input combines `Interface.lean`, then `LF.lean`, then the six generated
examples in memory. The replay checks the printed axiom reports for the
six proofs, `star_spec`, `diagonal`, the three controls and all three LF
theorems. Only `propext`, `Classical.choice` and `Quot.sound` are allowed.

### What binds the proofs to the archive

[replay.py](replay.py) checks the measured store against
`d95dd93238ca7dce9dbd975f4f0ad31a95df5534`, selects the exact six positive
ids, and checks the assurance count. It compares all six input files
byte for byte with git blobs at that pin, the store collection commit
`1d73a80` and the file commit `b2cafbe`. It prints each SHA-256.
Direct ids go through [replaced.py](../../physverify/spec/replaced.py)
and its digest check. The benchmark claims file must match the archived
bytes after the direct path migrations. The replay checks reading indices,
empty options and the requested claims against the store groups.

The formulas in the Lean file are handwritten. The replay also uses
[the repository parser](../../physverify/expr.py) and a small constructor
printer to append six Lean `example` declarations in memory. Each gives
the named theorem directly as a proof of the independently expanded type,
including every root, arithmetic operation, entropy pair and domain premise.
Lean checks definitional equality. Changing the theorem, its definitions
or the formula in a way that changes this type breaks replay. There is no
assumption about the Python certificate producer.

The manual boundary is the interpretation of the claim, default and option
rules, the mapping to theorem names, and the translation of parsed expressions
to real arithmetic. The Python selection, parser and printer and the provenance
of prebuilt libraries are outside the Lean proof. Git pins guard the inputs,
not future changes to the meaning of the checker. Review those semantics
again before applying this evidence to another revision.
