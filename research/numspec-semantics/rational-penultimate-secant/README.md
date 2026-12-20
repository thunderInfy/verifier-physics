# Exact center gap through two fifths CFL

[PenultimateSecant.lean](PenultimateSecant.lean) proves
`NumSpec.Edge.compactDyadic_penultimate_gap` for the
[exact local Rusanov update](../Checker.lean). Write $H_r(w)$ for
`H Paper.localFlux r w`. For $r=3/2^{109}$ or $5/2^{109}$ the conclusion is

$$
H_r(v)-H_r(u)\ \ge\ 2^{-219}.
$$

Both triples must have [compact dyadic states](../rational-dyadic-exact/DyadicExact.lean).
Each reduced denominator is a power of two, and the denominator and absolute
numerator are each below $10^{32}$. Every coordinate must satisfy
$r|x|\le 2/5$. The triples are ordered componentwise with strictly increasing
centers. At least one of the four outer coordinates must have magnitude
strictly below $5/4$. Any tighter CFL box implies this box.

This estimate concerns exact updates. The [428-bit arithmetic proof](../rational-penultimate-arithmetic/README.md)
bounds each rounding error by $2^{-300}$ and supplies the required step
and small neighbor whenever rounding changes an update in this box at
$r>2/2^{109}$ on a compact dyadic step.
[`compactDyadic_penultimate_verdict`](../rational-penultimate-verdict/README.md)
combines both estimates to prove agreement for every $p\ge428$ through
$c=2/5$. The [six-index estimate](../rational-427-secant/README.md)
also allows a small center, as needed for the
[427-bit proof](../rational-427-verdict/README.md#agreement-from-427-bits).

## Where the positive slope comes from

Set $B=2^{106}$, $N=10^{32}$, $r=k/(8B)$ and $S=\lfloor16B/(5k)\rfloor$.
The integer cutoff matters because replacing $S$ by the real box radius
would make $1-r(5S+5/4)/2$ negative.

| $k$ | $S$ | $16B/(5k)-S$ | $1-r(5S+5/4)/2$ |
| --- | ---: | ---: | ---: |
| 3 | 86538280975580460475508272153668 | $4/15$ | $1/(64B)$ |
| 5 | 51922968585348276285304963292200 | $24/25$ | $71/(64B)$ |

`penSec_limits` checks positivity, $N/2\le S$, rejection of $S+1$ and
the common slope lower bound $1/(64B)$ by kernel computation.
`penSec_bound` uses [`abs_fraction`](../rational-encoding/Encoding.lean)
to show $|x|\le S$. A reduced denominator of at least two gives
$|x|<N/2$. With denominator one, the box gives $|x|<S+1$ and the
absolute numerator is an integer.

Fix centers $s<t$ and a neighbor $y$, all in $[-S,S]$. Write
$m(x)=\max(|x|,|y|)$ and $G(x,y)=m(x)(x-y)$.
`penSec_neighbor` uses $|m(t)-m(s)|\le t-s$ and $|s-y|\le S+|y|$ to get

$$
\begin{aligned}
G(t,y)-G(s,y)
 &=m(t)(t-s)+(m(t)-m(s))(s-y)\\
 &\le (t-s)(2S+|y|).
\end{aligned}
$$

For fixed neighbors $a,d$ with one small, $|a|+|d|\le S+5/4$.
By [`center214_change`](../rational-center-geometry/CenterGeometry.lean),
the sum of the two increments of $G$ equals twice the change in the
flux difference. Thus `penSec_center` gives

$$
H_r(a,t,d)-H_r(a,s,d)
\ge (t-s)\left(1-\frac r2(5S+5/4)\right)
\ge \frac{t-s}{64B}.
$$

[`margin_spacing`](../rational-verdict-margins/VerdictMargins.lean)
gives $t-s>1/N$, and $1/(64BN)>2^{-219}$.
If the small neighbor belongs to $u$, first increase the center, then
increase the neighbors at center $t$. If it belongs to $v$, increase
the neighbors at center $s$ first. In either order
[`exact_outer_mono`](../rational-outer-order/OuterOrder.lean) shows
that the change of neighbors preserves the lower bound.

## Independent controls

[replay.py](replay.py) computes both floors and exact slopes with
`Fraction` and checks the constants against Lean. For each step it also
checks 32 ordered or deliberately perturbed pairs using the
[independent flux formula](../rational-output-family/replay.py).
Lean compares the exact center difference and update gap, the gap test,
compact fields, step positivity, both boxes, order, strict center increase
and each of the four smallness tests.

Each of eight pairs is tested with both neighbor placements and with
both signs by negating and swapping endpoints. The cases cover

* centers $S-1,S$ with a neighbor $1-S$ at the speed switch and another
  at $-5/4+2/B$,
* centers $(N-2)/B,(N-1)/B$ at the minimum spacing $1/B$, since
  $B<N\le 2B$ and all reduced denominators are powers of two,
* both neighbors changing with only the lower or only the upper
  endpoint supplying the small neighbor,
* rejection of the next integer, a reversed outer order, equal centers
  and a neighbor exactly at the excluded threshold.

## Offline replay

The starting revision was `751d59c9090cbcd9cbc268e3c6127796a5464a34`.
Use the [pinned Lean toolchain](../../../lean/lean-toolchain) at
`v4.30.0-rc1` and [locked packages](../../../lean/lake-manifest.json)
including Mathlib at `f369f66ea08e49c46a2fffaceb6699e6bef11555`.
Run from the repository root with `LEAN_PACKAGES` set to the absolute
directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-penultimate-secant/replay.py
```

The driver appends one suffix to the [high verdict replay](../rational-high-verdict/replay.py).
All declarations share one Lean module so private results remain available.
[`check_prefix`](../rational-outer-order/replay.py) pins both streams
and counts the reports and evaluations.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,034 | 1,557 | 2,737,383 | 114,607 |
| Secant suffix | 5 | 66 | 69,746 | 859 |
| Full replay | 1,039 | 1,623 | 2,807,129 | 115,466 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff` | `8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160` |
| Secant suffix | `3fc74157a5c3909563b6f57073582db4b1aa2d5ab338a254fa8550dd8869a29d` | `a150de375a5c10c489310df849aaaa547ce665aaa7917c3098399d504234985f` |
| Full replay | `fb526378e64940e8fba57ef481939506a2481fa5a4b14a9f7bab140dfd9de7a1` | `14a9750e0a1e2121f1d68d7fb300ecd8c59c3822abf4fa396aaf5fa4aec2134a` |

To check that [`checked_stage`](../rational-shared-precision/replay.py)
reconstructs the same suffix and both concatenated streams, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-penultimate-secant/replay.py")
with patch.dict(d["PARENT"], replay=cache(d["PARENT"]["replay"])):
    prefix = d["PARENT"]["replay"]()
    suffix = d["checked_stage"](d, "PenultimateSecant.lean", *prefix)
    if suffix != d["stage"]():
        raise ValueError("Unexpected secant suffix.")
PY
```

The inherited [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.
Each of `penSec_limits`, `penSec_bound`, `penSec_neighbor`,
`penSec_center` and `compactDyadic_penultimate_gap` reports only
`propext`, `Classical.choice` and `Quot.sound`. The proof relies on
the Lean kernel and pinned libraries. Reproducing the transcript also
relies on local source files, Python and subprocess transport. The
sample evaluations supply no proof premises.
