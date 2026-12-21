# Compact dyadic verdict agreement from 429 bits

For every rational guard bound $c\le1/2$ and every $p\ge429$, the
[operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
and the [exact checker](../Checker.lean) give the same Boolean answer
on every compact dyadic witness for the local Rusanov flux.
[HighVerdict.lean](HighVerdict.lean) proves three results in `NumSpec.Edge`.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_high_verdict` | `checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w` under the hypotheses above |
| `compactDyadic_high_mem` | $429$ belongs to `compactDyadicPrecisions c` for $c\le1/2$ |
| `compactDyadic_high_bracket` | For $B\le c\le1/2$ with $B=$ `compactMissB`, the least positive precision giving agreement on all such witnesses lies in $[235,429]$ |

A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
consists of a step $r$ and two triples $u,v$. Reduced denominators are
powers of two. Both the absolute numerator and the denominator are
strictly below $10^{33}$ for the step and $10^{32}$ for each state.
Inputs and guards stay exact. Each arithmetic operation rounds to nearest
with ties to even, $p$ binary significand bits and unbounded exponents.
The result concerns these two rational checkers. It makes no claim about
hardware arithmetic or file acceptance.

The [sample bracket](../rational-compact-miss/README.md) supplies a least
element and its lower bound. Membership of 429 improves the upper bound
by minimality, without assuming that agreement is monotone in precision.
The [asymmetric bound](../rational-asymmetric-miss/README.md) requires
at least 320 bits for $c\ge A$ with $A=$ `asymmetricGuard`.
The [macro witnesses](../rational-half-verdict/README.md) give a least
precision of 429 on $\mathtt{macroMissB}\le c\le1/2$. The
[two smaller witnesses](../rational-pair-verdict/README.md) extend this
down to $\mathtt{pairSevenB}$. The [moving witnesses and precision brackets](../rational-precision-brackets/README.md)
extend the result to $\mathtt{movingThreeB}\le c\le1/2$.
Put $E=\mathtt{first428E}$, $r=3/2^{109}$ and $L=E+1027001r$.
The [first failing guard](../rational-first-428/README.md) satisfies
$L\le F\le\mathtt{movingOneB}<\mathtt{movingThreeB}$.
For $F\le c\le1/2$, 429 is the least uniform cutoff.
The [Low witness](../rational-moving-low/README.md) excludes 425 and
426 as well, giving least individual precision 429 throughout
$\mathtt{movingOneB}\le c\le1/2$.

Below $L$ the [427-bit range theorem](../rational-57-verdict/README.md)
bounds the least precision from above. The lower bound reaches 405
already at $\mathtt{earlySpuriousGuard}$, 423 at $E+r$ and 424 at $E+2r$.
For $L\le c<F$ the bracket is $[424,428]$.

For each $1/3\le c\le1/2$,
[exact recovery of every admissible update](../rational-dyadic-guard/README.md)
on compact dyadic steps and states holds exactly when $p\ge430$.

## Why the two strict comparisons agree

For $p\ge430$, `compactDyadic_guarded_verdict` already gives the result.
At 429 bits, both checks require $r>0$, $r|x|\le c$ for every coordinate
and componentwise order $u\le v$. If any guard fails both return false.
Assume they all pass. A true verdict then means a strict drop from $u$
to $v$.

* If $r\le2/2^{109}$, `highVerdict_box` uses
  [`sharp_state`](../rational-dyadic-sharp/DyadicSharp.lean) to bound
  every $|x|$ by $10^{32}$. The kernel checks
  $(2/2^{109})10^{32}<1/3$. Both triples therefore pass the boxes at
  $1/3$, even when $c$ is larger. At that bound the
  [214-bit theorem](../rational-verdict-sharp/VerdictSharp.lean) makes
  both checks false for every $p\ge214$ on compact dyadic states.
  Positivity, both boxes and order then exclude both strict drops.
* If $r>2/2^{109}$, widen each passing box to $1/2$.
  [`compactDyadic_high_arithmetic`](../rational-high-arithmetic/README.md)
  identifies each operation-rounded update with $R(H(w))$, where $H$
  is the exact update and $R$ rounds once at 429 bits.

In the second case `highVerdict_drop` uses
[monotonicity of $R$](../rational-round-bounds/README.md) in both
directions. If $H(u)\le H(v)$, a rounded drop is impossible, including
at an exact tie. If $H(v)<H(u)$ and the rounded check misses it, then
$R(H(u))\le R(H(v))$ while monotonicity gives the reverse inequality.
The two rounded values tie.

At least one endpoint changed, since two unchanged values would give an
exact tie. For a changed endpoint $w=(a,b,d)$ the arithmetic result gives

$$
r=3/2^{109},\qquad |H(w)|\ge2^{106},\qquad |a|<2\ \text{or}\ |d|<2.
$$

If $u$ changed, use the first alternative of
[`compactDyadic_high_order`](../rational-high-geometry/README.md).
If $u$ stayed fixed, $v$ changed and supplies the second alternative.
In each case both size conditions hold at the same endpoint. With the
original order and the tie, the theorem gives $H(u)\le H(v)$, contradicting
the exact drop.

## Independent controls

[replay.py](replay.py) runs 14 cases at each of 428, 429 and 430 bits.
The [Fraction controls](../rational-state-classification/replay.py)
use the [exact formula](../rational-output-family/replay.py) and a
[separate rounding trace](../rational-operation-rounding/replay.py)
that finds binary exponents by repeated scaling. Lean compares all four
guards, the reduced step denominator, all four update values and both
verdicts against the rational calculations. These samples supply no proof
premises or lower bound at 428 bits.

Writing $k=2^{109}r$, one pair increases at $k=1,2$ and drops at $k=3$.
At $k=3$ the drop passes at $c=1/2$ and fails both boxes at $c=1/3$.
Other cases include a tie on distinct triples and a drop on the box
boundary at $k=4$, an increase at $k=5$ and four strict drops suppressed
by one failed guard each.

In particular, let $m=10^{32}-1$, $u=(m,m,-2^{-106})$ and $v=(m,m,0)$.
At $k=3$ and $c=1/2$ all guards pass. The 429-bit update at $u$ is
$H(u)-2^{-323}$, while $v$ stays fixed. Both comparisons give an increase
and both verdicts are false. For the reflected pair in reverse order,
only the upper endpoint changes under rounding. Pairing $u$ with itself
changes both outputs and preserves the tie.

## Pinned offline replay

Use the [Lean toolchain](../../../lean/lean-toolchain) at `v4.30.0-rc1` and
[locked dependencies](../../../lean/lake-manifest.json) including Mathlib
at `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-high-verdict/replay.py
```

The driver evaluates the [shared prefix](../rational-compact-miss/replay.py)
once and passes the same cached parent to both sibling drivers.
[`checked_stage`](../rational-shared-precision/replay.py) compares each
driver's full replay with that prefix plus its own suffix, on both
streams. Only the [geometry](../rational-high-geometry/replay.py) and
[arithmetic](../rational-high-arithmetic/replay.py) suffixes are appended,
in that order. This keeps private lemmas available in one Lean module.
To check the verdict suffix against the assembled parents independently,
run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-high-verdict/replay.py")
with patch.dict(d["PARENT"], replay=cache(d["PARENT"]["replay"])):
    joint = d["parents"]()
    suffix = d["checked_stage"](d, "HighVerdict.lean", *joint)
    if suffix != d["stage"]():
        raise ValueError("Unexpected verdict suffix.")
PY
```

[`check_prefix`](../rational-outer-order/replay.py) checks command counts,
byte counts and hashes at each step.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Shared prefix | 1,010 | 1,474 | 2,613,118 | 111,642 |
| Geometry suffix | 9 | 27 | 45,264 | 1,100 |
| Arithmetic suffix | 10 | 14 | 31,752 | 1,139 |
| Assembled parents | 1,029 | 1,515 | 2,690,134 | 113,881 |
| Verdict suffix | 5 | 42 | 47,249 | 726 |
| Full replay | 1,034 | 1,557 | 2,737,383 | 114,607 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Shared prefix | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| Geometry suffix | `f2bc693b5d645b041ff8eaa150c3c9b7d04005d49819f28a1f091b162d6d7b70` | `000ae8287e8d5e2c52b9267ba956ce9d4e8374408cdd781ee61ec2dca58a23fc` |
| Arithmetic suffix | `e38dc41ef3e4f95d0aaf72f04315dd1c545c821db3fd7fe7f8c52677996b5693` | `b8537239609732b30f9b6ed204bf430d12d9c77f043e5b831210a71d583cf4d4` |
| Assembled parents | `59aaeb97ebdb2fa39f2f40b56c9ad767e86430acdbbce75b0c295031ebfc9373` | `9f70a03ce629e81d8e51fa884fe56eae2418e9a9c9d0c8c29bc87ed4d1f0fcc9` |
| Verdict suffix | `bc5cdaac12acfe8a97154edd99cc850f3011c382d63554e83185d6e011f62684` | `09bbb09000935aabe2628b4f35b21721c96438a6a6f98681052ad9d2ef9d9116` |
| Full replay | `1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff` | `8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160` |

The [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-for-byte stdout agreement.
The two private lemmas and three public theorems each report only
`propext`, `Classical.choice` and `Quot.sound`. The proof relies on
the Lean kernel and pinned libraries. Reproducing the transcript also
relies on the local sources, Python and subprocess transport.
