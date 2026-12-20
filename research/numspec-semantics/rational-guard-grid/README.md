# Compact dyadic guard intervals

Put $N=10^{32}$, $C=N/(3N-2)$, $T=2^{215}$ and
$D=(\lfloor TC\rfloor+1)/T$. The interval $C<c<D$ is nonempty.
For the local Rusanov flux, the choice of step domain changes whether
one positive precision can preserve every verdict there.

| Step domain with compact dyadic states | Agreement for all witnesses at $C<c<D$ |
| --- | --- |
| Compact dyadic steps | Exactly the precisions $p\ge214$ |
| Arbitrary rational steps | No positive precision |

[GuardGrid.lean](GuardGrid.lean) proves this separation in `NumSpec.Edge`.
The definitions `compactStateLimit` and `compactGuardNext` give $C$ and
the next grid point above any rational bound, so $D$ is
`compactGuardNext compactStateLimit`.

## Why both verdicts are constant

For [compact dyadic inputs](../rational-dyadic-exact/DyadicExact.lean),
reduced denominators are powers of two. Both the absolute numerator
and denominator are strictly below $10^{33}$ for the step $r$ and
$10^{32}$ for each state coordinate $x$. Since $10^{33}<2^{110}$
and $10^{32}<2^{107}$, the denominators divide $2^{109}$ and
$2^{106}$ respectively. The [integer grid lemma](../rational-verdict-margins/VerdictMargins.lean)
then gives integers $i=2^{109}r$ and $j=2^{106}x$.
Thus $Tr|x|=i|j|$ is an integer even for a negative step.

For every integer $k$ and rational $y$, $k\le\lfloor y\rfloor$ iff
$k\le y$. Applying this with $k=i|j|$ gives

$$
r|x|\le c \quad\Longleftrightarrow\quad i|j|\le\lfloor Tc\rfloor.
$$

* `compactDyadic_guard_product` and `compactDyadic_inBox_iff` prove
  integrality and box equivalence for any two bounds with equal floors.
* `compactDyadic_guard_verdicts` transfers the
  [exact check](../Checker.lean) and the
  [rounded check](../rational-operation-rounding/OperationRounding.lean)
  for every flux and every natural precision. Only the two boxes read
  the bound. For each fixed witness both verdicts are constant on every
  interval $[k/T,(k+1)/T)$, including those below zero.
* `compactDyadic_below_grid_false` proves both verdicts false whenever
  $c<1/T$. A nonpositive step fails the step guard. A positive step and
  a passing box imply $c\ge0$. For $0\le c<1/T$ the floor equals zero,
  so passing both boxes forces all six coordinates to vanish. Equal
  triples preclude a strict drop in either update.
* `compactDyadic_guard_unit` takes $r=2^{-109}$ and $u=(2^{-106},0,0)$.
  The box passes exactly when $1/T\le c$. This establishes attainment
  for the guard alone.

## Extending the precision interval

`compactStateLimit_lt_next` follows from $TC<\lfloor TC\rfloor+1$.
On $[1/4,C]$, `compactDyadic_verdict_to_grid_iff` applies the
[previous classification](../rational-state-classification/StateClassification.lean)
directly. For $C<c<D$ it transfers both checks back to $C$ because
$\lfloor Tc\rfloor=\lfloor TC\rfloor$. Hence at **every** rational
$c\in[1/4,D)$ and positive $p$, agreement on all compact dyadic
witnesses is equivalent to $214\le p$.

`compactDyadic_step_domains` combines agreement at 214 with
`compactDyadic_states_exists_precision_iff` on the open interval.
With arbitrary rational steps a [missed drop](../rational-state-miss/README.md)
can occur arbitrarily close above $C$. The witness may depend on $p$.
This argument leaves open whether a compact product reaches $D$ and
whether 214 bits suffice there. The [429-bit guarantee](../rational-high-verdict/README.md)
covers $D$ and every rational $c\le1/2$ on compact dyadic witnesses.
The [427-bit proof](../rational-427-verdict/README.md#agreement-from-427-bits)
uses this floor argument again at $2/5$. The [guide](../README.md#bounds-for-one-precision)
uses $D$ for that larger successor. The [extension](../rational-427-extension/README.md)
covers both successors at every $p\ge427$ since both are below
$\mathtt{first428E}$. The 214-bit question at the successor of $C$
remains separate. At and above [the sample guard](../rational-compact-miss/README.md),
agreement on this domain requires at least 235 bits.

## Independent controls

[replay.py](replay.py) computes floors and successor bounds with Python
`Fraction` and uses the [parent controls](../rational-state-classification/replay.py)
for guard values, reduced step denominators, exact and rounded updates
and both verdicts. Lean compares the results in 20 evaluations. These
supply no proof premises.

* Five evaluations cover $-1/T$, zero, $1/T-1/T^2$ and $1/T$, including
  all-zero states just below the first positive grid point.
* Two use a negative step with passing boxes at $-1/T$ and $-1/(2T)$.
  Two more keep a failed lower box at $C$ and $M=(C+D)/2$ despite
  strict drops in both updates.
* Nine compare compact witnesses at $C$, $M$ and $D$ for 1, 213 and
  214 bits. At 213 bits rounding reverses a strict increase. At 214
  bits the rounded values tie for the same witness.
* Two fix $s=(N-1)/2$, $t=N/2$, $u=(-s,s,-s)$, $v=(-s,t,-s)$ and
  $r=(C+(M-C)/T)/t$. This unrestricted step puts $rt$ strictly between
  $C$ and $M$. The upper box fails at $C$ and passes at $M$, exposing
  an exact drop and a rounded tie at 214 bits.

## Pinned offline replay

Run from the repository root with prebuilt libraries for the
[pinned toolchain](../../../lean/lean-toolchain). Set `LEAN_PACKAGES`
to the absolute package directory if using another prebuilt tree.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-guard-grid/replay.py
```

The driver calls the [classification replay](../rational-state-classification/replay.py)
once and appends one suffix compatible with
[`checked_stage`](../rational-shared-precision/replay.py).
[`check_prefix`](../rational-outer-order/replay.py) checks both byte streams
and the [inventory](../rational-outcomes/replay.py) rejects duplicate commands.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Classification parent | 968 | 1,326 | 2,318,865 | 106,739 |
| Guard grid suffix | 13 | 20 | 37,966 | 1,423 |
| Full replay | 981 | 1,346 | 2,356,831 | 108,162 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Classification parent | `8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603` | `a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e` |
| Guard grid suffix | `cefe1c809c2e60d2994f8a09f8cf055827fea7790fb256abca8f636d9d00e206` | `fb50490cf05f9ab1a74a78e2059db5f07fe57effb212b4fded8b282336266e2c` |
| Full replay | `1bc96d6f409a945c8e921c6fcc08b06f8fc4731fc6fe76c97f3912df35879db0` | `8bb4711d5906bbcb83d7f7d010c2239e3d490f51ffe05e7edfa6209bc3ed36e0` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. All 13 new
declarations, including two definitions and three private lemmas, must
report exactly `propext`, `Classical.choice` and `Quot.sound`. The proofs
rely on the Lean kernel and pinned libraries. Replay additionally relies
on local files, Python and subprocess transport.
