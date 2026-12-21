# Two compact witnesses just above two fifths

For the local Rusanov checker, **429 bits is the least agreeing precision**
for $C_7 \le c \le 1/2$. It is also **the least cutoff** for the larger
interval $C_1 \le c \le 1/2$. The guards are

$$
C_1 = \frac{259614844438826543884572798146127}{2^{109}},
\qquad
C_7 = \frac{259614854461831024754826741242727}{2^{109}}.
$$

A precision agrees if the rounded and exact Boolean verdicts coincide on
**every** compact dyadic witness at the given bound $c$. A cutoff $p_0$
requires agreement for every $p\ge p_0$. All precisions under discussion
are positive. A single failure at 428 excludes all cutoffs through 428,
while a claim about the least agreeing precision must exclude each smaller
precision separately.

## Kernel results

[PairVerdict.lean](PairVerdict.lean) works in `NumSpec.Edge`.
The [compact dyadic condition](../rational-dyadic-exact/DyadicExact.lean)
requires power-of-two reduced denominators. The absolute reduced numerator
and denominator are each below $10^{33}$ for the step and $10^{32}$ for each
state. The [exact](../Checker.lean) and [rounded](../rational-operation-rounding/OperationRounding.lean)
checks both require a positive step $r$, the two boxes $r|x|\le c$ and
componentwise order $u\le v$. They test a strict drop in the update from
$u$ to $v$. Rounding acts on individual operations with $p$ significand bits,
nearest rounding, ties to even and unbounded exponents.

Write $A$ for `asymmetricGuard` and $M$ for
[`macroMissOneB`](../rational-macro-miss/MacroMiss.lean). Then
`compactDyadic_pair_guard_order` proves

$$
2/5 < A < C_1 < C_7 < 2/5 + 1/50000000 < M,
\qquad C_1 < 2/5 + 1/400000000.
$$

Here $C_1$ and $C_7$ are `pairOneB` and `pairSevenB`. The two witnesses
are `pairOne` and `pairSeven`, called One and Seven below. The
`_compact` and `_exact` theorems certify compactness, the two boxes,
attainment at the upper center, the exact gaps and exact acceptance at
the respective guards. The `_gaps` theorems give the five rounded columns
below. Entries are the lower update minus the upper update in units of
$q=2^{-323}$.

| Witness | Exact | 425 | 426 | 427 | 428 | 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One | 1 | 16 | 8 | 0 | 0 | 1 |
| Seven | 7 | 0 | 0 | 8 | 8 | 7 |

Both witnesses matter. Only Seven misses at 426 and only One misses at
428 when both fit. The 22 entries of `pairExceptions` are

$$
\begin{gathered}
323,330,331,337,341,342,357,358,366,375,378,379,\\
389,393,397,398,403,407,408,419,425,426.
\end{gathered}
$$

`pairSelect` uses Seven there and One elsewhere. In six blocks of
16 and a final block of 13, `pair_selected` checks one chosen pair per
precision with `decide +kernel` over `Fin`. It proves the rounded lower
update is at most the upper one. `pair_verdicts` widens the boxes and
uses this inequality to exclude a rounded strict drop, covering both
ties and reversals.

| Theorem | Result |
| --- | --- |
| `compactDyadic_pair_range` | At $c\ge C_7$ every $320\le p\le428$ has a compact witness accepted by the exact checker and rejected by the rounded checker. |
| `compactDyadic_pair_candidates` | At $c\ge C_1$ agreement implies $p\ge429$ or membership in the list. |
| `compactDyadic_pair_lower` | At $c\ge C_7$ agreement implies $p\ge429$. |
| `compactDyadic_pair_iff` and `compactDyadic_pair_least` | For $C_7\le c\le1/2$, agreement holds exactly at $p\ge429$. The least member of `compactDyadicPrecisions c` is 429. |
| `compactDyadic_pair_cutoff_iff` | For $C_1\le c\le1/2$, $p_0$ is a cutoff exactly when $p_0\ge429$. |

The [asymmetric lower bound](../rational-asymmetric-miss/AsymmetricMiss.lean)
already excludes 1 through 319 at both guards. For the candidates theorem,
outside the list the same selected inequality specializes to One, which
fits even at $C_1$. This necessary condition gives no guarantee of
agreement at any listed precision. The cutoff proof uses just One's tie
at 428 for necessity. The [high verdict theorem](../rational-high-verdict/HighVerdict.lean)
supplies sufficiency in both results for $c\le1/2$. Neither argument
assumes monotonicity in precision. The
[first guard theorem](../rational-first-428/README.md) locates the first
428-bit failure at $F=3n/2^{109}$ with $\mathtt{first428E}\le F\le C_1$.
The [boundary proof](../rational-E-verdict/README.md) improves the
lower bound to $\mathtt{first428E}+3/2^{109}$.
For $c\le1/2$ the least cutoff is 429 exactly when $c\ge F$.
The [persistent miss](../rational-427-verdict/README.md#a-single-persistent-miss)
starts at $F$ itself. The [moving witnesses](../rational-precision-brackets/README.md)
give $F\le\mathtt{movingOneB}<\mathtt{movingThreeB}<C_1$. They prove
the individual equivalence from $\mathtt{movingThreeB}$ through $1/2$.
The [Low proof](../rational-moving-low/README.md) extends the equivalence
down to $\mathtt{movingOneB}$.
This excludes all 22 entries even at $C_1$ and preserves the earlier
necessary condition.

## Constructing the samples

The following calculations explain the inputs. The Lean proofs use the
explicit witnesses directly. Set $B=2^{106}$, $r=3/(8B)$, $L=1/(4B^2)$
and $q=1/(32B^3)$. Take

$$
u=(-a/B,s,-d),\qquad v=(-b/B,t,-d).
$$

For $(x,y)=(a,s)$ or $(b,t)$ the center $y$ exceeds both $x/B$ and $d$.
Thus the maximum speed on each face is $y$. The upper center attains
the largest box product $rt$. For the flux $F$ the two faces satisfy

$$
4B^2 F(y,-d)=B^2(3y^2+2yd+d^2),\qquad
4B^2 F(-x/B,y)=x^2-2xyB-y^2 B^2.
$$

Write $D(x,y)$ for the right flux minus the left. Then
$D/L=B^2(4y^2+2yd+d^2)+2xyB-x^2$ and
$H(-x/B,y,-d)/q=32B^3 y-3D/L$. Subtracting with
$j=a-b$, $k=t-s$, $P=12s+6k+3d-16B$ and $m=3js-k(PB+3b)$ gives

$$
\begin{aligned}
\frac{H(u)-H(v)}q
 &= -32B^3 k + 3B^2 k(8s+4k+2d) + 6B(bk-js) + 3j(2b+j)\\
 &= 3j(2b+j)-2mB.
\end{aligned}
$$

To reproduce both constructions, take the row for the desired gap $g$.

| Witness | $g$ | $j$ | $k$ | $P$ | $m$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| One | 1 | 233428527 | 4 | 186742820 | 627375049 |
| Seven | 7 | 3250665 | 1 | 10402127 | 4753066 |

Solve successively for the three integers

$$
b=\frac{2mB+g-3j^2}{6j},\qquad
s=\frac{m+k(PB+3b)}{3j},\qquad
d=\frac{P+16B-12s-6k}{3}.
$$

All divisions are exact for both rows. Set $a=b+j$ and $t=s+k$.
The [replay](replay.py) goes in the other direction. From the explicit
integers it computes both scaled faces, both scaled updates and the
factored gap with integer arithmetic, then checks against rational updates.

## Where the drops disappear

These are operation traces from the independent calculations. Write
$C=rD$ for the correction. The errors below are rounded minus exact.
The error in $C$ includes the effect of rounding $D$. Both faces are
exact at the five precisions and the last subtraction of the computed
correction is exact. Thus the rounded gap in $q$ units is
$g-\Delta C_u/q+\Delta C_v/q$.

| Witness | Bits | $(\Delta D_u,\Delta D_v)/L$ | $(\Delta C_u,\Delta C_v)/q$ |
| --- | ---: | ---: | ---: |
| One | 425 | $(0,1)$ | $(-4,11)$ |
| One | 426 | $(0,1)$ | $(-4,3)$ |
| One | 427, 428 | $(0,0)$ | $(0,-1)$ |
| Seven | 425, 426 | $(1,0)$ | $(3,-4)$ |
| Seven | 427, 428 | $(0,0)$ | $(-1,0)$ |
| Both | 429 | $(0,0)$ | $(0,0)$ |

The integers $D/L$ have 427 bits and $C/q=3D/L$ has 429 bits. Residues
modulo 32 suffice to follow the two decisive ties.

* At 426 bits for Seven, the two differences in $L$ units end in residues
  15 and 28. With spacing 2 the first rounds to 16 by ties to even.
  The correction residues 13 and 20 therefore enter the next rounding
  as 16 and 20. With spacing 8 the second rounds to 16 by ties to even.
  The lower update falls by $3q$ and the upper rises by $4q$.
* At 428 bits for One, both differences are exact. The correction
  residues 20 and 21 round to 20 and 20 at spacing 2. Only the upper
  update changes, rising by $q$ and closing the gap.

## Independent checks and offline replay

[replay.py](replay.py) checks compactness, order, guard maxima and both
constructions with integers and Python `Fraction`. It uses the
[exact flux](../rational-output-family/replay.py) and the
[operation trace](../rational-operation-rounding/replay.py).
The 35 Lean evaluations compare the following results.

* Two exact runs compare the inputs, bounds, faces, differences,
  corrections and updates at both endpoints.
* Ten sets of three evaluations cover both witnesses from 425 through
  429. Each set checks the binade and rounded value of each distinct
  nonzero operand, the complete rounded update traces, and all four
  guards and both verdicts at six bounds. These are $C_1$ and $C_7$ and
  the points $2^{-109}$ below and above each. Just below a witness's own
  bound only its upper box fails.
* Two batches compare every signed gap from 320 through 430 in $q$ units.
  One final evaluation checks the list and the selected inequalities.
  From 320 through 428, One has positive gaps exactly at the listed
  precisions. The selection gives 87 ties and 22 reversals.

The evaluations and arithmetic explanations supply no proof premises.
For an offline run use [Lean v4.30.0-rc1](../../../lean/lean-toolchain)
with the [locked packages](../../../lean/lake-manifest.json) including
Mathlib revision `f369f66ea08e49c46a2fffaceb6699e6bef11555`.
From the repository root, point `LEAN_PACKAGES` at the absolute directory
of prebuilt packages. To run the controls and check assembly alone use

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path
driver = run_path("research/numspec-semantics/rational-pair-verdict/replay.py")
source, expected = driver["replay"]()
print(len(source), len(expected))
PY
```

For the full replay use

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-pair-verdict/replay.py
```

The driver calls the [parent replay](../rational-penultimate-verdict/replay.py)
once, then appends the new stage. [checked_stage](../rational-shared-precision/replay.py)
reconstructs the suffix against the cached streams. The direct `PARENT`
dependency also supports a caller with a cached parent.
[check_prefix](../rational-outer-order/replay.py) pins both inventories,
lengths and SHA-256 digests at each step.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Pair suffix | 21 | 35 | 140142 | 2073 |
| Full | 1153 | 2123 | 3872888 | 128872 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Pair suffix | `0a693db38fba6652dbb7ca745ab2b6705fdc94cb1ade6f2ba4a9b3c0db4c9cea` | `56310da171cfc866fa5dbba5f1f252c7852c31ff8406b4ed2666f4efdc0ee542` |
| Full | `a7f356ee8c329a386492b5d00695a4fce6986234dc729093fc88263f242f5487` | `77d086e270a78e98b211ee11efbd41c9cc57fba4944a34de021deca814b90ccd` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` once with a 3600-second timeout.
It requires exit zero, empty stderr and byte-for-byte matching stdout.
All 21 new declarations have axiom reports. `pairExceptions` uses no
axioms. The other 20 report only `propext`, `Classical.choice` and
`Quot.sound`. The proof relies on the kernel and pinned libraries.
The transcript additionally relies on the local inputs, Python and
subprocess transport. These results concern the rational rounding model.
