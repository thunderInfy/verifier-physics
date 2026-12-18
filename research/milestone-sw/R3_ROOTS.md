# R3 refutes depth positivity through irrational intermediate roots

**Yes.** With the same rational stencil at state CFL 1, all four parsed
updates give a center depth in **[−0.302500000001, −0.302499999999]**.
The strictly negative upper endpoint refutes the claim that positive
input depths imply positive center depth under the stated CFL bound.
The momentum update is defined in every case, with output in
[−10120.225156250001, −10120.225156249999].
These are outward bounds for one step in real arithmetic.

Run [r3_roots.py](r3_roots.py) from the repository root.

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/r3_roots.py
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B -O research/milestone-sw/r3_roots.py
```

## One point, four parses

The script checks the [Roe file](../../specs/shallow-water/broken-shallow-water-roe-order1.json)
against the SHA-256 in [parsed_history.py](parsed_history.py),
`f2a6031c512179cd7f964d61320a524a414c2a1be673dbd2c03af63259a5a784`.
It compares [schemes.load](../../physverify/schemes/__init__.py) with the
JSON from those bytes. Each case starts from a fresh copy. In memory we
replace `sqrt(g*(hL + hR)/2)` by `(sqrt(g*(hL + hR))/sqrt(2))` in
neither numerical flux row, depth alone, momentum alone or both. The
script checks both spellings' counts in each row (6 sites in depth, 8
in momentum). The file and production pins stay unchanged.

Write A = g(hL + hR). For positive gravity and depths, A > 0 and √2 > 0.
Both √(A/2) and √A / √2 are positive and square to A/2, so they agree.
The new division is defined and twice either root remains positive.
At the two faces A is 338 and 1250. The original roots are 13 and 25.
The new numerators are 13√2 and 25√2, both irrational.

We take [sw_lean.R3](../../physverify/schemes/sw_lean.py) as supplied,
with g = 1 and λ = dt/dx = 2/189. For the claimed bound c, the script
checks g, λ and all depths positive, then tests
r = c/λ − |m/h| ≥ 0 and r² ≥ gh in exact fractions at every cell.
The sign check makes squaring reversible. This includes the center tie.

| Cell | Slot | h | m | r at c = 1 | λ (abs(m/h) + √(gh)) |
|---|---|---:|---:|---:|---:|
| 0 | `m1` | 49 | −7595/2 | 17 | 169/189 |
| 1 | `0` | 289 | −44795/2 | 17 | 1 |
| 2 | `p1` | 961 | 29791/2 | 79 | 31/63 |

## Interval evidence

For each copy [systems.read](../../physverify/schemes/systems.py) builds
both center updates. Starting from point intervals, we evaluate those trees
directly with [rational interval arithmetic](PARSED_HISTORY.md). Products
and roots round outwards on a 2⁻¹²⁸ grid. Every operand is visited.
A possible negative radicand or a divisor interval containing zero stops
the replay. We require the rational upper endpoint of depth to be strictly
negative before rounding for display.

The script also records each distinct divisor from `schemes._denominators`
at every site binding all its variables. Faces 0 and 1 are the ordered pairs
(0, 1) and (1, 2). Each site supplies g and λ. An expression matching no
site fails. The following table combines the four runs, with B denoting
the original root and C the quotient.

| Divisor | Sites | Values or outward bounds in site order |
|---|---|---|
| h | Cells | 49, 289, 961 |
| hL | Faces | 49, 289 |
| √hL | Faces | 7, 17 |
| √hR | Faces | 17, 31 |
| √hL + √hR | Faces | 24, 48 |
| 2B | Faces when either row retains B | 26, 50 |
| √2 | All five sites when C occurs | [1.414213562373, 1.414213562374] at each |
| 2C | Faces when C occurs | [25.999999999999, 26.000000000001], [49.999999999999, 50.000000000001] |

[Rational replay](../../physverify/schemes/replay.py) computes **−121/400**
from the original depth tree. All four intervals contain that fraction,
a cross-check. A non-singleton interval contains many possible values.
Equality here follows from the root identity and the original exact
evaluation. The strict upper bound alone settles the sign.

## Checker observations at `e5dd55c1`

The script prints current observations without requiring future failures.
Depth is `replay.evaluate` on the depth update. The next columns give
`sw_lean.settled_at` and the direct `sw_lean.depth_positivity_exact` status.
The public `depth_positivity_exact` row and named verdict come from
`schemes.check(spec, riemann_grids=(10, 20))`.

| Rewritten rows | Depth | Divisors settled | Direct | Public exact row | `positive_depth_under_cfl` |
|---|---|---|---|---|---|
| Neither | −121/400 | 6 of 6 | REFUTED | REFUTED | REFUTED |
| Depth | None | None | UNKNOWN | UNKNOWN | NOT_REFUTED |
| Momentum | −121/400 | None | REFUTED | UNKNOWN | NOT_REFUTED |
| Both | None | None | UNKNOWN | UNKNOWN | NOT_REFUTED |

With a rewritten depth row, rational replay cannot evaluate the irrational
roots before division. The fallback detail “R3 gives no h <= 0 here”
also covers this failure to obtain a value. It supplies no sign information.

With only momentum rewritten, depth replay still succeeds. The direct
row reports the counterexample, but `settled_at` cannot supply rational
values for every written divisor. Without complete evidence the public
partial-domain rule downgrades the exact row to UNKNOWN. This does not
establish a zero divisor. In all three rewrites the empirical depth study
returns NOT_REFUTED, which the [claim table](../../physverify/schemes/claims.py)
reports when the exact row is inconclusive. Passing those grids proves
no general positivity result.

## Rejection controls and scope

Adding `1/(hL-49)` only to momentum preserves the exact negative depth
but makes face 0 singular. Adding `1/other` instead leaves a divisor
without a binding. Adding `sqrt(hL-50)` passes the divisor checks but
fails during momentum evaluation. Tightening the CFL bound to 188/189
excludes cell 1. Setting the depth flux to zero leaves depth 289.
Each separate control requires its specific rejection, including under
`python -O`.

This research check trusts the parser, stencil mapping, divisor collection
and interval implementation. It searches for no witness and changes no
checker verdict. It establishes no solver correspondence, general
equivalence procedure, Lean proof or checker unsoundness.
