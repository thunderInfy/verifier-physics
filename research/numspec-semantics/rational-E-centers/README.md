# Fixed neighbors at the step-three boundary

[ECenters.lean](ECenters.lean) proves two statements in `NumSpec.Edge` for
the exact local flux. Write `S = first428Lower` as a rational,
`r = first428Step`, `B = 2^106` and `q = 2^-323`. The boundary guard is
`E = r S`.

Both statements compare `(a,s,d)` with `(a,t,d)` for `s < t`. All four
fields satisfy `MarginState` and have magnitude at most `S`. At least one
magnitude is strictly below `5/2`. The gap hypothesis is one-sided,

```text
H(a,t,d) − H(a,s,d) ≤ 64q.
```

In a comparison with moving neighbors, take both fixed neighbors from
the same indicated endpoint. Outer monotonicity makes the remaining
increase nonnegative, so an upper bound on the total increase also
bounds this fixed-neighbor part.

* `compactDyadic_E_sign` proves `0 < s ∨ t < 0`.
* `compactDyadic_E_centers` assumes `0 < s` and proves that the gap
  scaled by `2/r` is at least `−6`. It also gives `s = S − i` and
  `t = S`. Either neighbor can be the small field `x`. The other
  equals `k − S` with natural deficits as listed below.

| Lower center deficit i | Far neighbor deficit k |
| --- | --- |
| 1 | 1, 2, 3, 4 |
| 2 | 2 |

The [verdict proof](../rational-E-verdict/README.md) reflects negative
centers in the exact comparison. The lower bound of `−6` leaves at
most seven for [neighbor motion](../rational-E-motion/README.md).

## Proof

Let `h = t − s` and `G(b,y) = max(|b|,|y|)(b − y)`. For each neighbor
write `C(y) = (G(t,y) − G(s,y))/h`. The [flux cancellation](../rational-center-geometry/CenterGeometry.lean)
gives the scaled gap `W = h(5S − 11/3 − C(a) − C(d))`, using
`2/r = 5S − 11/3`. The allowed error in this scale is
`128q/r = 32/(3B²)`. Multiplication by `10^32` leaves it below
`1/3`. The [spacing lemma](../rational-verdict-margins/VerdictMargins.lean)
gives `h > 1/10^32`, so `C(a) + C(d) > 5S − 4`.

With `m = min(|s|,|t|)`, the [secant estimate](../rational-427-secant/Secant427.lean)
bounds each coefficient by `S + m + |y|`. A small center would bound
their sum by `4S + 5`. Hence a neighbor is small, giving the sharper
bound `3S + 2m + 5/2` and forcing `m > S − 4`. If the interval contained
zero, its midpoint would have magnitude at most two. The midpoint
estimate `margin_neighbor` would then bound the sum by `4S + 4`.

For positive centers the small neighbor contributes at most `2S + 3`.
The far neighbor therefore loses less than `7h` from the upper bound
`3Sh` on its increment of `G`. Apply `center214_neighbor` with
`M = S` and `L = 4h`. Its two size bounds follow from `h < 4`,
`16 < S²/10^62` and `4 < S/10^29`. This puts the far neighbor below
`−99S/100` with magnitude at most `s`, including equality at the
speed switch.

The reduced numerator limit forces denominator one above magnitude
`10^32/2`. Write the centers as `S − i` and `S − j`, and the far
neighbor as `k − S`. Then `j < i ≤ k`. Both speeds now follow the
center, giving `C(y) = s + t − y`. The strict sum bound and
`x > −5/2` give `2(i + j) + k < 7`. Thus `j = 0` and only the five
pairs in the table remain. Substituting into
`W = i(2i + k − 11/3 + x)` gives the lower bound by splitting on
`i = 1` or `i = 2`.

## Examples and controls

[replay.py](replay.py) evaluates both faces directly with exact Python
fractions and compares both updates, the scaled gap, the one-sided
test and the sign test with Lean. With `x = −19/8` all five rows meet
the gap hypothesis. For example `(i,k) = (2,2)` gives `W = −1/12`.
Each row runs with the small neighbor on either side and with both
center signs. Further cases cover a speed switch inside the interval,
constant outer speed, the excluded pair `(1,5)`, intervals touching
zero and crossings at both large and tiny scales. A separate control
checks the constants.

## Offline replay

From the repository root with the pinned toolchain and prebuilt
dependencies available locally, run

```sh
packages="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$packages"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-E-centers/replay.py
```

The sole direct parent is [Directions428](../rational-428-directions/replay.py).
The driver checks unique report and evaluation inventories, lengths
and SHA-256 digests on both streams. It reconstructs the suffix with
[checked_stage](../rational-shared-precision/replay.py). All seven private
lemmas and both public theorems have axiom reports limited to
`propext`, `Classical.choice` and `Quot.sound`. The controls test
examples independently of the proofs. The [verifier](../rational-diagnosis/replay.py)
runs Lean on one thread with warnings as errors and a 3600 second
timeout. Success requires exit zero, empty stderr and exact stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Directions428 parent | 1294 | 2573 | 4698121 | 145229 |
| ECenters suffix | 9 | 31 | 35071 | 1098 |
| Full module | 1303 | 2604 | 4733192 | 146327 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Directions428 parent | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
| ECenters suffix | `59a72a6314860cbd128788715279845c135775feef56260a98b5c5f4a6ffd65d` | `1a4713fb865dfd396f427e82a881967e9c67ee4e099153eb2ba5e2db99089a7d` |
| Full module | `cd9be7d210734e2b1b74d9aae07e87b83140836bdcdecab5b97c9f905c31656b` | `af4036bc63b332c2f69371af61d363545878f79724f45b1bcefdf4a4bb84cc22` |
