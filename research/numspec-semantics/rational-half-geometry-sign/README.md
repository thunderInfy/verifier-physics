# The common exact output at indices three and seven

[`NumSpec.Edge.compactDyadic_half_geometry_sign`](HalfGeometrySign.lean)
bounds the common rational update of two ordered compact dyadic triples
in the half box. Write `u = (b,s,c)`, `v = (a,t,d)` and
`r = k/2^109` for `k ∈ {3,7}`. The hypotheses require `s < t`, an
exact tie, and a positive correction `t − H(v) > 2^105`. At least one
upper neighbor must have magnitude below `5/4`. When `t > 2`, the
right neighbor must meet that bound.

The conclusion is `2^105 < |H(v)| < 2^106`. The proof excludes index
seven under these hypotheses and obtains a positive output at three.
The theorem concerns exact geometry only. It assumes the small-neighbor
conditions and the orientation. Reflection, parity arguments and any
claim about agreement of 428-bit verdicts are outside its scope.
The [combined proof](../rational-428-directions/README.md#why-step-five-is-necessary-through-half)
supplies these hypotheses in both orientations and excludes the open
output interval for a spurious drop.

## Proof

Set `B = 2^106`, `L = B/2`, `N = 10^32` and
`T = min(N, 1/(2r))`. The reduced numerator bound and the two boxes
give a common magnitude cap `T`. This is `N` at three and `4B/7` at
seven. Write `D = center214Delta a t d` and
`G(x,y) = max(|x|,|y|)(x−y)`. The [flux identity](../rational-three/Three.lean)
gives

```text
H(v) = t − rD
4D = d² − a² + 2G(t,d) + 2G(t,a).
```

1. If `t ≤ 2`, then `G(t,y) ≤ T(2+|y|)`. First increase the signed
   factor to a nonnegative bound, then use the speed cap. This includes
   large negative centers. Either placement of the small neighbor gives
   `|a|+|d| ≤ T+2`, hence `4D ≤ 3T²+12T`. At both indices this forces
   `rD < L`, a contradiction.
2. Thus `t > 2` and `d ≥ −2`. Whenever `M ≥ t` and `a ≥ −M`,
   [outer monotonicity](../rational-strict/Strict.lean) bounds the
   difference from above by its value at `(−M,t,−2)`. The two speeds
   are `M` and `t`. Consequently
   `4D ≤ M²+2Mt+2t²+4t+4 ≤ 5M²+4M+4`. Taking `M = T` rules out seven
   because the resulting correction is below `L`.
3. At three, suppose `a < −t`. Then `G(t,a)−G(s,a) ≤ T(t−s)`.
   For `s ≤ a` use the speed cap on both terms, reversing the inequality
   on the nonpositive jump `s−a`. For `s ≥ a` the upper speed is
   `|a|` and the lower speed is at least `|a|`. The
   [right increment](../rational-penultimate-secant/PenultimateSecant.lean)
   is at most `(2T+2)(t−s)`. The
   [center identity](../rational-center-geometry/CenterGeometry.lean)
   and `r(3T+2) < 2` now give `H(a,s,d) < H(v)`. Raising the neighbors
   of `u` gives `H(u) ≤ H(a,s,d)`, contradicting the tie.
4. We have `a ≥ −t`. If `t ≤ B`, taking `M = B` again forces `rD < L`.
   Otherwise take `M = t` to obtain `H(v) ≥ f(t)` for
   `f(x) = x − r(5x²+4x+4)/4`. On `[B,N]` the chord is
   `f(N) + (N−t)(r(5(B+N)+4)/4−1)`. The difference between `f(t)`
   and this line is `5r(t−B)(N−t)/4 ≥ 0`. The line is at least
   `f(N) > L`. The upper bound follows from `H(v) < t−L ≤ N−L < B`.

## Exact controls

[The replay](replay.py) compares Python `Fraction` arithmetic with 41
Lean evaluations. The controls supply no proof premises.

* Two checks compare the field and box caps and the two correction bounds.
* Twenty-seven stencils check exact flux differences, corrections, updates
  and guards. They include the most negative tested center, zero and two
  with either small neighbor, the excluded magnitude `5/4`, the last
  in-box integer and the next integer at seven, and states near `B` and
  the field limit. Three stencils are explicitly **noncompact**.
  The triple `(−N,N,−2)` fails the numerator limit. The box-face probes
  `(0,0,−4B/3)` and `(−4B/7,4B/7,−2)` have nondyadic fields. The first
  box-face probe has correction exactly `L`.
* Eight center comparisons test both increments and the strict gap.
  They move across the speed changes at `s = a` and `|s| = |d|`,
  include a sign change and test equality at `a = −t`.
* Three polynomial checks compare the quadratic to its chord at the
  endpoints and midpoint. The endpoint `N` is noncompact.
* A compact exact tie at three uses `s = (16B−420)/13`,
  `u = (−s−24,s,0)` and `v = (−s,s+72,0)`. Both updates coincide
  strictly inside the predicted interval.

## Offline replay

The starting revision is `658b2e8ec29d0d210c68d9690e7d151adde378cf`.
Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json). From the repository
root, point `LEAN_PACKAGES` at the absolute prebuilt package directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-half-geometry-sign/replay.py
```

The sole [parent](../rational-penultimate-verdict/replay.py) and suffix
form one Lean module. The driver checks the inventories and hashes and
reconstructs the suffix with
[`checked_stage`](../rational-shared-precision/replay.py).
The [verifier](../rational-diagnosis/replay.py) uses
`lean -j1 -DwarningAsError=true --stdin` with a 3,600-second timeout
and requires exit zero, empty stderr and byte-exact stdout.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,132 | 2,088 | 3,732,746 | 126,799 |
| Suffix | 6 | 41 | 39,679 | 848 |
| Full | 1,138 | 2,129 | 3,772,425 | 127,647 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Suffix | `a376a81b36dc8daaf819f3f2c313bc111c462097fe8c74232da7d59fc9023397` | `8304ba228bfc67b4e5f7f576f4a6a1176aac5cfbe5acb5ed79dc85a5f24617b7` |
| Full | `caea7ace90681b10bf6d4a1b1968b990270b6003bd1782b872b401effd5de515` | `e6937d3bccce21e43e3a46132f4636bf9832567e158e42d7c16b3d719034fef6` |

The reports cover `halfSign_low`, `halfSign_corner`, `halfSign_far`,
`halfSign_strict`, `halfSign_interval` and the public theorem. Each
uses only `propext`, `Classical.choice` and `Quot.sound`.
