# Exactly 429 bits for compact local Rusanov verdicts near one half

For each rational guard bound $G\le c\le 1/2$, the rounded and exact
checkers agree on **every compact dyadic witness if and only if**
the positive binary precision $p$ is at least **429**. Here

$$
G=\mathtt{macroMissB}=\frac{289443854261878612834538734617945}{2^{109}}.
$$

This is the common guard for [two macro witnesses](../rational-macro-miss/README.md).
It is called $B$ there. In the [guide](../README.md) and here, $B$ instead
denotes [`compactMissB`](../rational-compact-miss/README.md). Write
$A=2/5+4/(5\cdot 2^{107})$ for `asymmetricGuard`.

A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
consists of a step $r$ and two state triples $u,v$. In reduced form the
denominators are powers of two. The denominators and absolute numerators
are below $10^{33}$ for the step and $10^{32}$ for the states.
The [exact check](../Checker.lean) returns true for a positive step,
both triples inside $r|x|\le c$, componentwise $u\le v$ and a strict
drop $H(u)>H(v)$. The [rounded check](../rational-operation-rounding/README.md)
keeps the inputs and guards exact and rounds each arithmetic operation
to nearest with ties to even and unbounded exponents.

## Proof

[HalfVerdict.lean](HalfVerdict.lean) proves five theorems in
`NumSpec.Edge` for `Paper.localFlux`.

1. `compactDyadic_guard_order` proves $B<A$, $A<G$ and $G<1/2$.
2. `compactDyadic_macro_lower` assumes universal agreement at $p\ge1$
   and $c\ge G$. Since $1/4\le G$, the
   [quarter bound](../rational-outer-pointwise/README.md) implies $p\ge214$.
   If $p\le428$, `compactDyadic_macro_range` supplies a compact pair
   with exact true and rounded false, contradicting agreement.
   Thus $p\ge429$ even when $c>1/2$.
3. `compactDyadic_macro_iff` adds $c\le1/2$ and uses
   [`compactDyadic_high_verdict`](../rational-high-verdict/README.md)
   for the converse at **each** $p\ge429$. The proof requires no
   assumption that agreement persists as precision increases.
4. `compactDyadic_macro_least` combines membership at 429 with the
   lower bound on every member of `compactDyadicPrecisions c`.
5. `compactDyadic_half_least` specializes this `IsLeast` result to $c=1/2$.

The upper implication stops at one half. The
[two smaller witnesses](../rational-pair-verdict/README.md) give the
same equivalence for $\mathtt{pairSevenB}\le c\le1/2$.
[Recovering every admissible update](../rational-dyadic-guard/README.md)
on this interval requires 430 bits. A changed endpoint at 429 can
preserve the verdict.

## What the individual pairs show

Let $\Delta=H(u)-H(v)$ and define $\Delta_p$ using the two operation-rounded
updates. With all guards passing, a positive difference gives true.
The table gives both differences in multiples of the unit in each row.
All six pairs pass the guards at one half.

| Pair | Unit | Exact $\Delta$ | Bits $p$ in order | Rounded $\Delta_p$ in order |
| --- | --- | ---: | --- | --- |
| [Asymmetric](../rational-asymmetric-miss/README.md) | $2^{-214}$ | 1 | 319, 320 | 0, 1 |
| [Quadratic](../rational-quadratic-miss/README.md) | $2^{-321}$ | 7 | 421, 422 | 0, 16 |
| [Unit](../rational-unit-miss/README.md) | $2^{-321}$ | 1 | 422, 423, 424, 425, 426 | 0, 0, −4, 0, 1 |
| [Right neighbor](../rational-right-miss/README.md) | $2^{-321}$ | 1 | 426, 427 | 0, 1 |
| [Macro three](../rational-macro-miss/README.md) | $2^{-323}$ | 3 | 427, 428, 429 | 0, 4, 3 |
| [Macro one](../rational-macro-miss/README.md) | $2^{-323}$ | 1 | 427, 428, 429 | 4, 0, 1 |

At 320 bits both asymmetric outputs are too small by $2^{-321}$.
The common error cancels in their difference. In the quadratic example
the linear terms cancel exactly, leaving a difference of squares.
At 422 bits the rounded gap overstates the drop but has the right sign.
For the unit example at 424 bits, rounding the two flux differences
changes the updates by $-1$ and $+4$ units, **reversing the sign**
since $1-1-4=-4$. At 426 bits this pair recovers, while rounding
the right-neighbor pair's upper flux difference loses $2^{-214}$
and erases its entire drop.

For `macroMissThree` the updates tie throughout 214 through 427.
At 427 the lower flux difference rounds up by $2^{-214}$. Multiplying
by $3/2^{109}$ increases the correction by the full three units.
At 428 the second pair, `macroMissOne`, has exact flux differences
but its upper correction rounds down by one unit, raising the upper
update to a tie. Its own box threshold is
$\mathtt{macroMissOneB}=3\cdot94679542947864866473235408207840/2^{109}<G$.
The first pair requires $G$, so the joint lower bound uses $G$.
Detection on one pair cannot establish agreement on every pair.

Write $L=$ `macroMissOneB`. The [cutoff theorem](../rational-penultimate-verdict/README.md#a-cutoff-and-a-single-precision)
uses just the 428-bit miss for $L\le c\le1/2$. Every starting precision
at or below 428 would have to include that miss. Thus 429 is the least
cutoff $p_0$ guaranteeing agreement for every $p\ge p_0$.
The gaps $4,0,1$ at 427, 428 and 429 bits in the last row show why a
miss at 428 alone cannot exclude agreement at 427. Since
$\mathtt{pairSevenB}<L$, the newer result also settles the least
individual precision at 429 throughout $[L,G)$. The
[first guard proof](../rational-first-428/README.md) gives a first
failure $F$ at 428 bits. The [moving witnesses](../rational-precision-brackets/README.md)
give $F\le\mathtt{movingOneB}<\mathtt{movingThreeB}<\mathtt{pairOneB}$
and settle the individual minimum from $\mathtt{movingThreeB}$ through $1/2$.
The [Low proof](../rational-moving-low/README.md) gives the same minimum
of 429 down to $\mathtt{movingOneB}$.
Every $p\ge428$ agrees
for $c<F$. For $F\le c\le1/2$, 429 is the least cutoff. The
[persistent miss theorem](../rational-427-verdict/README.md#a-single-persistent-miss)
gives a single exact drop missed at 428 bits for every $c\ge F$.

[replay.py](replay.py) computes these controls independently of Lean
using Python `Fraction`, the [exact flux](../rational-output-family/replay.py)
and the [nearest-even trace](../rational-operation-rounding/replay.py).
One evaluation checks the three named guard constants. The other 23
compare both outputs, signed differences, all four guards and both
verdicts for the listed precisions and 430 on every pair. At 430
both outputs are exact. Each probe covers one half, the pair's own
threshold and one $2^{-109}$ step below it, where only the upper box
fails and both verdicts are false. The second macro pair also runs
at $G$. These finite checks supply no proof premises.

## Pinned offline replay

Use [Lean v4.30.0-rc1](../../../lean/lean-toolchain) and the prebuilt
[locked packages](../../../lean/lake-manifest.json), including Mathlib
at `f369f66ea08e49c46a2fffaceb6699e6bef11555`. Run from the repository
root, adjusting `LEAN_PACKAGES` to the absolute package directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-half-verdict/replay.py
```

To check the assembly and controls alone, run

```sh
uv run --offline --no-project python3 -B - <<'PY'
from runpy import run_path
d = run_path("research/numspec-semantics/rational-half-verdict/replay.py")
source, expected = d["replay"]()
print(len(source), len(expected))
PY
```

The driver runs the [primary replay](../rational-high-verdict/replay.py)
once and extracts the [shared prefix](../rational-compact-miss/replay.py)
from both streams. Each sibling receives the same cached prefix driver.
[`checked_stage`](../rational-shared-precision/replay.py) compares each
sibling replay with the prefix plus its own suffix. In table order above,
the five suffixes cover asymmetric, quadratic, unit, right and both macro
examples. The driver checks them with the short prefix alone and then
appends them to the entire primary, keeping its upper theorem in scope.
It checks the final suffix against that combined parent with
`checked_stage` as well. [Inventory checks](../rational-outcomes/replay.py)
reject repeated reports or evaluations, and [byte and digest checks](../rational-outer-order/replay.py)
pin both streams.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Shared prefix | 1,010 | 1,474 | 2,613,118 | 111,642 |
| Primary | 1,034 | 1,557 | 2,737,383 | 114,607 |
| Prefix plus five suffixes | 1,077 | 1,877 | 3,416,338 | 119,833 |
| Combined parent | 1,101 | 1,960 | 3,540,603 | 122,798 |
| New suffix | 5 | 24 | 42,906 | 617 |
| Full replay | 1,106 | 1,984 | 3,583,509 | 123,415 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Shared prefix | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| Primary | `1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff` | `8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160` |
| Prefix plus five suffixes | `0cff812197279cbc17a853afd63f54b9b835ae82548b3c1dd029fba5b3473cef` | `19d4daededb9a3064c986648af025f31f36ec80d827d2a93d5c46ddb22cb4669` |
| Combined parent | `33bc17cd94022a93971c241fb375dd0184cc04536e54484144dd5c82a23dd04a` | `8ceaf8d7a3e6620d64faf0b2f781a82521c861103fa4028cff470c7381ac91d8` |
| New suffix | `47ca75a744cf997fa1a3988f2e132738b3dc8564b5e5ae784e51a11e66e2e100` | `e427f56bc210ccb1f65b1e30225eebffa123929e06728756d4ebf7baccc5f2a9` |
| Full replay | `c311d3e325a44890b92a57d049393842b5787c21f72794b00a5b31c92284f1be` | `2670ee4d11af7a336937ef39d8d0753ff97dee76e66715d6d343f60f965c27d6` |

The [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` once with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. Each new
theorem reports only `propext`, `Classical.choice` and `Quot.sound`.
The proof relies on the Lean kernel and pinned libraries. Transcript
reproduction also relies on local files, Python and subprocess transport.
The arithmetic model makes no claim about a hardware implementation.
