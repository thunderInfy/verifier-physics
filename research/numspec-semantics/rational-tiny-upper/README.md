# A sufficient precision at tiny CFL

For the local Rusanov flux, **107 bits suffice when $c\le 2^{-450}$**.
The step may be any rational number. Both state triples must have
[compact dyadic coordinates](../rational-dyadic-exact/DyadicExact.lean).
Each reduced denominator is a power of two, and both that denominator
and the absolute reduced numerator are strictly below $10^{32}$.

[TinyUpper.lean](TinyUpper.lean) proves the following theorem in `NumSpec.Edge`.

```lean
theorem compactDyadic_tiny_upper {p : ℕ} (hp : 107 ≤ p) {c : ℚ}
    (hc : c ≤ (1:ℚ)/2^450) {w : Witness} (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = false
```

The [rounded check](../rational-operation-rounding/OperationRounding.lean)
uses rational inputs, binary nearest-even rounding at each specified
operation, and unbounded exponents. A refutation requires a positive step
$r$, the inequalities $r|x|\le c$ for every coordinate, componentwise
order $u\le v$, and a strict decrease in the rounded update. Failure of
any guard gives false immediately. This covers negative bounds as well.
At $c=0$ a positive step forces all guarded coordinates to vanish.

The [exact check](../Checker.lean) also returns false in this range by
[exact safety](../rational-state-limit/StateLimit.lean). The two update
values can differ. The cutoff is conservative. This result establishes
neither its sharpness nor a necessary precision.

## Proof

For $p\ge214$ the result follows from
[`compactDyadic_states_verdict_214`](../rational-state-classification/StateClassification.lean).
For $107\le p\le213$, write a triple as $(a,b,d)$ and let
$M=\max(|a|,|b|,|d|)$. The rounded update is $RN_p(b-J)$, where $J$
is the [rounded correction](../rational-center-bounds/CenterBounds.lean).

* [Scaled integer exactness](../rational-scaled-integer/ScaledInteger.lean)
  fixes each coordinate. The [relative error and monotonicity lemmas](../rational-round-bounds/RoundBounds.lean)
  give $|RN_p(z)|\le 2|z|$ and preserve weak order. The
  [binary shifts](../rational-flux-grid/FluxGrid.lean) by a quarter
  and a half are exact on rounded values. Bounding the rounded square sum
  and diffusion product by $8M^2$ each gives a flux bound of $12M^2$.
  The two faces, rounded subtraction and rounded step product then give
  $|J|\le96(rM)M\le 2^{-333}$ since $rM\le c$ and $M<2^{107}$.
* For strictly ordered centers the
  [coordinate spacing](../rational-verdict-margins/VerdictMargins.lean)
  exceeds $10^{-32}$. It dominates the sum of the correction magnitudes,
  including when just one center is zero. The final rounding preserves order.
* For equal nonzero centers write $b=n/2^k$, where $k\le106$ and
  $1\le|n|<10^{32}$. In particular $|b|\ge 2^{-106}$.
  [Scale the argument](../rational-round-binade/RoundBinade.lean) to
  $z=2^k(b-J)$. Now $|z-n|\le 2^{-227}$ and $1/2\le|z|<2^{107}$.
  The exponent of **$z$** lies between $-1$ and $106$. Its spacing
  $2^{e+1-p}$ is therefore a reciprocal power of two between $2^{-213}$
  and $1$. The integer $n$ lies on that grid and is strictly closer
  than half a spacing. The [nearest-even rule](../rational-operation-law/OperationLaw.lean)
  returns $n$ even if the perturbation moved below a power of two.
  Scaling back gives $b$ for both triples.
* For two zero centers let $G$ denote the rounded face flux and
  $S=RN_p(x^2)$. The rounded jump at $(x,0)$ is exactly $-x$.
  Sign symmetry gives a rounded diffusion product of $-S$ for $x\ge0$
  and $S$ for $x\le0$. Thus $G(x,0)$ equals $RN_p(3S/4)$ on the
  nonnegative side and $RN_p(-S/4)$ on the nonpositive side. These
  branches are nondecreasing and agree at zero. By reflection
  $G(0,x)=G(-x,0)$ is nonincreasing. With $r>0$ the remaining rounded
  operations preserve the required update order.

## Independent controls

[replay.py](replay.py) computes the [exact updates](../rational-output-family/replay.py)
and [rounded traces](../rational-operation-rounding/replay.py) in Python
with `Fraction`. The Python rounding routine normalizes by repeated
scaling and rounds the scaled rational to an even integer at a tie.
Lean compares all four guards, the reduced step denominator, coordinate
exactness, both exact updates, both 23-operation traces including the
rounded updates, the final input exponents and both verdicts.
The exponent comparison uses a zero placeholder for a zero argument.

The 49 evaluations include 14 cases apiece at 107, 213 and 214 bits.
They cover perturbations on either side of signed powers of two,
neighbors of one, the largest allowed integer and smallest nonzero
magnitude, mixed centers and zero centers with neighbors on both sides
of zero. The step $2^{-450}/(10^{32}-1)$ has a large nondyadic
denominator and saturates the box at the maximum magnitude. Other
cases include a smaller bound and a dyadic step outside the compact
step range. Seven further checks cover a large positive step on the
zero triple, zero and negative steps, reversed order, each box failing
alone and a negative bound. The controls supply no proof premises.

## Offline replay

From the repository root use prebuilt packages for the
[pinned Lean toolchain](../../../lean/lean-toolchain).
Set `LEAN_PACKAGES` to the absolute package directory if it is external.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-tiny-upper/replay.py
```

The driver loads the [classification parent](../rational-state-classification/replay.py)
once and appends this stage to the same module. For each pair below,
[`check_prefix`](../rational-outer-order/replay.py) verifies lengths
and SHA-256 hashes and calls the [inventory check](../rational-outcomes/replay.py)
for command counts and duplicates.

| Part | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Classification parent | 968 | 1,326 | 2,318,865 | 106,739 |
| Tiny suffix | 12 | 49 | 238,914 | 1,506 |
| Complete | 980 | 1,375 | 2,557,779 | 108,245 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Classification parent | `8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603` | `a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e` |
| Tiny suffix | `ba6cd561822002748e916e74b5d06947d8678e90e57983cde1aebd7688c85eff` | `57db794f7026cc60cc6268a496f17050467452af9ae8b84a2923aad40ddc05ee` |
| Complete | `953869688b17bc46cf8d552f6de38b29e3f48b160cba52591547c45daa471fb1` | `5e3c81d3237baceeda68e20091e49aa277d8740762d1cc850f64dc7354eccee4` |

To check composition separately, the following uses
[`load_driver`](../rational-mixed-precision/replay.py) to inject the
cached classification pair and [`checked_stage`](../rational-shared-precision/replay.py)
to compare the driver's result with the independently assembled suffix.

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path
from unittest.mock import Mock

parent = run_path("research/numspec-semantics/rational-state-classification/replay.py")
pair = parent["replay"]()
cached = dict(parent, replay=Mock(return_value=pair))
sharp = parent["SHARP"]
driver = sharp["load_driver"]("rational-tiny-upper", cached)
assert driver["CLASSIFICATION"] is cached
suffix = sharp["MINIMUM"]["checked_stage"](driver, "TinyUpper.lean", *pair)
cached["replay"].assert_called_once_with()
assert suffix == driver["stage"]()
PY
```

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 2,400 second timeout.
It requires exit zero, byte-exact stdout and empty stderr. The public
theorem and all eleven private helpers must each report exactly
`propext`, `Classical.choice` and `Quot.sound`. The proof relies on
the Lean kernel and its libraries. Replay also relies on the local
sources, Python and subprocess transport.
