# Uniform verdict precision for local Rusanov updates

Let $N=10^{32}$ and $C=N/(3N-2)$. With compact dyadic states and an
arbitrary rational step, **one positive precision works for every witness
if and only if $c\le C$**. This holds for every rational bound $c$.
For $c\ge 1/4$ the following classification is sharp at each positive precision $p$.

| Bound | Verdict agreement for arbitrary rational steps |
| --- | --- |
| $1/4\le c\le C$ | Exactly $p\ge214$ |
| $c>C$ | No positive $p$ works for every witness. |
| $c<1/4$ | Every $p\ge214$ suffices. |

For $0<c<1/4$ the table gives only a sufficient precision. For $c\le0$
both checks return false at every positive precision. A positive step
cannot satisfy the box guards when $c<0$. At $c=0$ the guards force
$u=v=(0,0,0)$, so a strict drop is impossible.

[StateClassification.lean](StateClassification.lean) proves the following
results in `NumSpec.Edge` for `Paper.localFlux`.

* `compactDyadic_states_classification` gives the fixed-precision
  equivalence for $c\ge1/4$.
* `compactDyadic_states_exists_precision_iff` puts the existential
  precision **before** the universal witness and needs no lower bound on $c$.
* `compactDyadic_states_verdict_214` gives equality and two false verdicts
  whenever $p\ge214$ and $c\le C$.
* `compactDyadic_verdict_to_limit_iff` gives the same sharp 214-bit
  threshold on $[1/4,C]$ when the step must also be a compact dyadic.

## Domains and guards

For [compact dyadic states](../rational-dyadic-exact/DyadicExact.lean),
each coordinate in both triples has a power-of-two reduced denominator.
That denominator and the absolute reduced numerator are strictly below
$N$. A compact dyadic witness additionally requires a dyadic step with
both sizes strictly below $10^{33}$.

The [exact check](../Checker.lean) and the
[rounded check](../rational-operation-rounding/OperationRounding.lean)
test the same exact guards. The step $r$ must be positive, each
coordinate $x$ of each triple must satisfy $r|x|\le c$, and $u\le v$
must hold componentwise. A failed guard gives two false verdicts.
When all guards pass, a check returns true precisely for a strict drop
from the update at $u$ to the update at $v$. The rounded update reads
the rational inputs directly and rounds the specified operations to
nearest with ties to even and unbounded binary exponents. Verdict
equality allows different update values.

The [real-input CFL threshold](../rational-gap/Gap.lean) is $1/3$.
The [finite-state exact safety limit](../rational-state-limit/StateLimit.lean)
exceeds it by $2/(3(3N-2))$. Thus for $1/3<c\le C$ the real claim fails
even though no compact dyadic state pair yields an exact refutation.
Through $C$, `compactDyadic_exact_safe_iff` excludes every exact hit and
[`compactDyadic_strip_rounded_false`](../rational-strip-upper/StripUpper.lean)
excludes every rounded hit at $p\ge214$. Choosing 214 proves existence.

## Two ways the verdicts differ

* **Spurious drop.** At each $1\le p\le213$ an
  [equal-center compact witness](../rational-outer-pointwise/OuterPointwise.lean)
  gives exact false and rounded true at $1/4$. Increasing $c$ keeps
  the guards valid. Restricting agreement to these compact witnesses
  gives the precision lower bound for both step domains.
* **Missed drop.** For any $c>C$ and $p\ge214$ the
  [missed reversal](../rational-state-miss/StateMiss.lean) gives exact
  true and rounded false. Put $s=(N-1)/2$ and $t=N/2$. Between
  $u=(-s,s,-s)$ and $v=(-s,t,-s)$ the exact difference is
  $H(u)-H(v)=(t-s)(r(t+2s)-1)$. At $r=1/(t+2s)$ the maximum box
  product is $C$ and the updates tie. A sufficiently small increase
  in $r$ produces a strict exact drop while the rounded updates still tie.

For $c>C$ and arbitrary rational steps, **no positive precision** preserves
every verdict. The disagreeing witness can depend on both $p$ and $c$.

With compact dyadic steps, uniform agreement holds even above $C$.
[`compactDyadic_verdict`](../rational-dyadic-sharp/DyadicSharp.lean)
gives agreement for $p\ge538$ at every rational $c$, and
[`compactDyadic_guarded_verdict`](../rational-dyadic-guard/DyadicGuard.lean)
gives it for $p\ge430$ when $c\le1/2$. The
[joint verdict proof](../rational-high-verdict/README.md) extends the
latter guarantee to $p\ge429$. For $c<\mathtt{first428E}$ the
[first guard theorem](../rational-first-428/README.md) gives agreement
for $p\ge428$. The [427-bit extension](../rational-427-extension/README.md)
covers the same explicit range for $p\ge427$. The
[joint verdict theorem](../rational-three-427-verdict/README.md) reaches
$c<\mathtt{first428E}+15/2^{110}$ from 427 bits.
The [step-three range proof](../rational-three-range-verdict/README.md) gives agreement for every
$p\ge428$ and $c<\mathtt{first428E}+3081003/2^{109}$.
For compact dyadic steps and states the
[guard grid](../rational-guard-grid/README.md) also extends the sharp
214-bit classification just above $C$, up to but excluding the next
grid point.

## Independent controls

[replay.py](replay.py) uses Python `Fraction` arithmetic for the
[exact update](../rational-output-family/replay.py) and
[operation-by-operation rounding](../rational-operation-rounding/replay.py).
Lean compares all four guards, the reduced step denominator, both pairs
of update values and both Boolean verdicts. The 31 checks supply no
proof premises.

* Twelve checks use compact witnesses at 1, 213 and 214 bits for
  $1/4$, $1/3$, $C$ and $C+10^{-200}$. The same witness gives a
  spurious drop at 213 bits and a rounded tie at 214 bits.
* Fourteen checks use centers $s,t$ and neighbors $-s$ with $r=c/t$
  at 214 and 512 bits.
  They cover $1/4-1/1024$, $1/4$, $1/3$, the midpoint of $1/3$ and $C$,
  $C$, $C+10^{-200}$ and $1/2$. The missed drop just above $C$ uses
  a nondyadic step with a 264-digit reduced denominator. At $1/2$
  both checks detect the drop.
* Five checks isolate a zero step, a negative step, reversed order and
  each failed box. The last four retain strict drops in both updates.

## Pinned offline replay

Run from the repository root with prebuilt packages matching the
[pinned Lean toolchain](../../../lean/lean-toolchain). For an external
package tree, use its absolute path for `LEAN_PACKAGES`.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-state-classification/replay.py
```

The driver computes the [verdict prefix](../rational-verdict-sharp/replay.py)
once. All three dependent drivers receive the same local copy with that
result cached. The [full strip](../rational-strip-upper/replay.py) must
start with the prefix in both source and expected stdout. Keeping the
whole strip preserves its four intermediate stages exactly once.
[`checked_stage`](../rational-shared-precision/replay.py) compares the
standalone [limit](../rational-state-limit/replay.py) and
[miss](../rational-state-miss/replay.py) replays against that same
prefix plus their respective suffixes. The sibling check combines
those suffixes with the verdict prefix alone. The actual parent appends
them in order to the full strip. Finally `stage()` adds the
four classification proofs and their controls to the same Lean module.

[`check_prefix`](../rational-outer-order/replay.py) checks both byte
counts and SHA-256 digests and calls the
[inventory check](../rational-outcomes/replay.py) to count commands
and reject duplicates.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 922 | 1,052 | 1,681,225 | 100,639 |
| Full strip | 947 | 1,269 | 2,209,068 | 104,229 |
| Sibling check | 939 | 1,078 | 1,750,140 | 102,552 |
| Combined parent | 964 | 1,295 | 2,277,983 | 106,142 |
| Classification suffix | 4 | 31 | 40,882 | 597 |
| Full replay | 968 | 1,326 | 2,318,865 | 106,739 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Combined parent | `96ece705deb7c73f867b5e2a76b92b53fa42cbef92fd83ec931ebce0620c524c` | `4675b2dfec9a1d0d5757b1c4923bb4d7308f9b4c30b2eeef5b16b02a8ae2e364` |
| Classification suffix | `a021a4ab6d54aae90c838cf83c50f70e05aff94f21c95167b55766e99a9ebe39` | `ef0af19fbcdd058a2ca8766ad830706588350c552c4caddc1dc2372a042bad7e` |
| Full replay | `8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603` | `a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e` |

The inherited [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` with a timeout of 1,800 seconds.
It requires exit zero, byte-exact stdout and empty stderr. Each new
theorem must report exactly `propext`, `Classical.choice` and `Quot.sound`.
The proofs rely on the Lean kernel and pinned libraries. Replay also
relies on local files, Python and subprocess transport.
