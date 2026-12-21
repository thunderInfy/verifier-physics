# Compact verdict agreement through two fifths and the cutoff near one half

For the local Rusanov flux, **every precision $p\ge428$ preserves the verdict
on every compact dyadic witness when $c\le2/5$**. The
[guard grid corollary](#guard-grid-corollary) extends this guarantee to
every $c<D$ where $D=2/5+4/(5\cdot 2^{215})$.
For $\mathtt{macroMissOneB}\le c\le1/2$,
**429** is the least cutoff guaranteeing agreement at that precision and
every higher one.

[PenultimateVerdict.lean](PenultimateVerdict.lean) proves the following results
in `NumSpec.Edge`. Write $B=$ [`compactMissB`](../rational-compact-miss/README.md),
$A=$ [`asymmetricGuard`](../rational-asymmetric-miss/README.md),
$L=$ `macroMissOneB` and $G=$ `macroMissB` for the two
[macro bounds](../rational-macro-miss/README.md).

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_penultimate_verdict` | For $c\le2/5$ and $p\ge428$, `checkRounded` agrees with `check` on every compact dyadic witness. |
| `compactDyadic_penultimate_mem` | $428$ belongs to `compactDyadicPrecisions c` for $c\le2/5$. |
| `compactDyadic_penultimate_bracket` | For $B\le c\le2/5$ the least member exists and lies in $[235,428]$. |
| `compactDyadic_penultimate_guard_order` | $2/5<A$, $A<L$, $L<G$ and $G<1/2$. |
| `compactDyadic_penultimate_miss` | For $c\ge L$ some compact dyadic witness gives exact true and rounded false at 428 bits. |
| `compactDyadic_penultimate_cutoff_iff` | For $L\le c\le1/2$ and positive $p_0$, all $p\ge p_0$ agree on every witness in this class if and only if $p_0\ge429$. |

The reduced denominator of each [compact dyadic](../rational-dyadic-exact/DyadicExact.lean)
is a power of two. Both denominator and absolute numerator are below
$10^{33}$ for the step $r$ and $10^{32}$ for each state. The
[exact checker](../Checker.lean) and [rounded checker](../rational-operation-rounding/README.md)
use the same rational inputs and guards. They require $r>0$, both triples
inside $r|x|\le c$ and componentwise $u\le v$. They return true precisely
when those guards pass and the respective update drops strictly from $u$ to
$v$. Each rounded arithmetic operation uses $p$ binary significand bits,
nearest rounding with ties to even and unbounded exponents.

## Agreement proof

For $p\ge429$, [`compactDyadic_high_verdict`](../rational-high-verdict/README.md)
applies through $1/2$. At 428 bits any failed guard gives two false verdicts.
Assume the guards pass.

* For $r\le2/2^{109}$, `highVerdict_box` puts both triples inside the
  $1/3$ box. At that bound [`compactDyadic_true_verdict_214`](../rational-verdict-sharp/README.md)
  makes both checks false. Since the guards pass there, neither update drops.
* For equal centers, [`exact_outer_mono` and `compactDyadic_outer_mono`](../rational-outer-order/README.md)
  give nondecreasing updates.
* For larger steps and strictly increasing centers, the private helper
  `penultimateVerdict_drop` first handles two unchanged updates by substitution.
  Otherwise [`compactDyadic_penultimate_small`](../rational-penultimate-arithmetic/README.md)
  at a changed endpoint gives $r\in\{3,5\}/2^{109}$ and a neighbor of
  magnitude below $5/4$ there. Either endpoint suffices for the
  [exact gap theorem](../rational-penultimate-secant/README.md). Widening
  each box to $1/2$ gives two applications of `compactDyadic_penultimate_error`.

For this last case write $H$ for the exact update and $R$ for the
operation-rounded update. The bounds give

$$
H(v)-H(u)\ \ge\ 2^{-219}\ >\ 2^{-300}+2^{-300}
  \ge\ |R(u)-H(u)|+|R(v)-H(v)|.
$$

Both updates increase, so neither strict drop test succeeds.
`compactDyadic_high_bracket` supplies the least element and the lower
bound 235. Membership at 428 improves the upper bound by minimality.
This proof uses no assumption of upward closure.
For $1/3\le c\le1/2$, [exact recovery of all admissible updates](../rational-dyadic-guard/README.md)
still holds exactly when $p\ge430$.

## Guard grid corollary

Let $T=2^{215}$. Here $D$ denotes `compactGuardNext (2/5)`. The
[guard grid study](../rational-guard-grid/README.md) uses $D$ for the
next point after `compactStateLimit`. Since $2T\bmod 5=1$, we have

$$
D=\frac{\lfloor 2T/5\rfloor+1}{T}=\frac{2}{5}+\frac{4}{5T}<A.
$$

For $2/5\le c<D$, $\lfloor Tc\rfloor=\lfloor 2T/5\rfloor$. Both box
decisions therefore agree with those at $2/5$ on every compact dyadic
witness. By [`compactDyadic_guard_verdicts`](../rational-guard-grid/GuardGrid.lean),
`check` and `checkRounded` each retain their value at $2/5$ for every
precision. Applying `compactDyadic_penultimate_verdict` at $2/5$ gives
agreement on this interval for every $p\ge428$.

The [427-bit extension](../rational-427-extension/README.md) covers
$D$ and lowers the sufficient cutoff to 427 for $c<E=\mathtt{first428E}$.
It gives $[235,427]$ for the least individual precision when $B\le c<E$.
The [427-bit range theorem](../rational-57-verdict/README.md) extends this bracket
to $B\le c<E+3081003/2^{109}$. The [stronger brackets](../rational-precision-brackets/README.md)
raise the lower bound to 320 and then 405 below $2/5$, and to 423 and
424 at the next two step-three products after $E$.
The [first guard theorem](../rational-first-428/README.md) goes further at 428 bits.
It gives agreement at 428 exactly for $c<F$, where $F$ is the first
failing guard. The [step-three range proof](../rational-three-range-verdict/README.md) places $F$ in
$[E+3081003/2^{109},\mathtt{pairOneB}]$. The moving witness tightens
the upper bound to $\mathtt{movingOneB}$. The precise value of $F$ remains
unknown. A [fixed witness](../rational-427-verdict/README.md#a-single-persistent-miss)
misses a drop at 428 for all $c\ge F$.

## A cutoff and a single precision

At $L=3\cdot94679542947864866473235408207840/2^{109}$,
`macroMissOne` passes all guards. Its exact drop is $2^{-323}$ and its
428-bit updates tie. [`macroMiss_verdicts`](../rational-macro-miss/MacroMiss.lean)
extends that miss to every $c\ge L$. Any proposed cutoff $p_0\le428$
would include this failing precision. Conversely every $p\ge429$
works through $1/2$ by the high verdict theorem.

For this pair, the following gaps are in units of $2^{-323}$ at $L$.

| Evaluation | Update at $u$ minus update at $v$ | Verdict |
| --- | ---: | --- |
| Exact | 1 | true |
| 427 bits | 4 | true |
| 428 bits | 0 | false |
| 429 bits | 1 | true |

Detection at 427 on this pair says nothing conclusive about universal
agreement at 427. The miss at 428 excludes 428 as a single agreeing
precision and rules out all cutoffs at or below it. At $G$ the second
witness `macroMissThree` also fits. The [half verdict theorem](../rational-half-verdict/README.md)
proves agreement at an individual positive $p$ exactly when $p\ge429$
throughout $G\le c\le1/2$. The [two newer witnesses](../rational-pair-verdict/README.md)
extend this equivalence down to $C_7=\mathtt{pairSevenB}<L$, so it also
holds on $[L,G)$. The [moving witnesses](../rational-precision-brackets/README.md)
extend the individual equivalence to $\mathtt{movingThreeB}<\mathtt{pairOneB}$.
On $[\mathtt{movingOneB},\mathtt{movingThreeB})$, 429 is the least
cutoff. The [Low witness](../rational-moving-low/README.md) excludes
the remaining candidates 425 and 426, making 429 the least individual
precision there too.

## Independent controls

[replay.py](replay.py) uses Python `Fraction`, the [exact flux formula](../rational-output-family/replay.py)
and the [operation trace](../rational-operation-rounding/replay.py).
Each evaluation checks four guards, four update values, both signed gaps
and both verdicts against Lean. The 20 cases supply no proof premises.

* For each $k=3,5$ let $r=k/2^{109}$, $s=\lfloor(2/5)/r\rfloor$ and
  $x=(10^{32}-1)/2^{106}$. For $(s,s-1,x)$ and $(s,s,2)$ only the first
  update changes. Its exact value minus the rounded value is $2^{-323}$
  for $k=3$ and $-2^{-323}$ for $k=5$. Negating and reversing the
  coordinates and swapping endpoints moves the loss to the other endpoint
  and neighbor position. Two more cases per step test equal centers with
  a changed update and a genuine drop with two exact updates.
* Two small steps $k=1,2$ give agreement. Four strict drops each fail
  just one of positivity, order or the two box tests.
* Six probes check the table at $L$ and at $L-2^{-109}$. Just below
  the threshold only the upper box fails, making both verdicts false
  at all three precisions.

## Pinned offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked dependencies](../../../lean/lake-manifest.json) including Mathlib
at `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-penultimate-verdict/replay.py
```

To check the assembly and controls alone, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path
driver = run_path("research/numspec-semantics/rational-penultimate-verdict/replay.py")
source, expected = driver["replay"]()
print(len(source), len(expected))
PY
```

The driver evaluates the [half verdict primary](../rational-half-verdict/replay.py)
once. It extracts the pinned [high verdict prefix](../rational-high-verdict/replay.py)
from the start of both streams and verifies that both siblings load the
same cached parent. [`checked_stage`](../rational-shared-precision/replay.py)
reconstructs each replay against that prefix. The driver appends only the
[secant](../rational-penultimate-secant/replay.py) and
[arithmetic](../rational-penultimate-arithmetic/replay.py) suffixes, in
that order, to the entire primary. It also checks the new verdict suffix
against the combined parent with `checked_stage`. All proofs share one
module so the private helpers stay available. [`check_prefix`](../rational-outer-order/replay.py)
pins the [inventories](../rational-outcomes/replay.py), lengths and hashes.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Half verdict primary | 1106 | 1984 | 3583509 | 123415 |
| Shared prefix | 1034 | 1557 | 2737383 | 114607 |
| Secant suffix | 5 | 66 | 69746 | 859 |
| Arithmetic suffix | 14 | 18 | 44813 | 1661 |
| Combined parent | 1125 | 2068 | 3698068 | 125935 |
| Verdict suffix | 7 | 20 | 34678 | 864 |
| Full replay | 1132 | 2088 | 3732746 | 126799 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Half verdict primary | `c311d3e325a44890b92a57d049393842b5787c21f72794b00a5b31c92284f1be` | `2670ee4d11af7a336937ef39d8d0753ff97dee76e66715d6d343f60f965c27d6` |
| Shared prefix | `1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff` | `8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160` |
| Secant suffix | `3fc74157a5c3909563b6f57073582db4b1aa2d5ab338a254fa8550dd8869a29d` | `a150de375a5c10c489310df849aaaa547ce665aaa7917c3098399d504234985f` |
| Arithmetic suffix | `81fb87407e49398537daa1f4287aad7d99193b4efb8cb66a3d2580a0e519f2ab` | `793f725fdc2a20e6dd588ada5fe27dd1b8f471b27a3eb5158e68204158deb438` |
| Combined parent | `18501f904ee378f17c4b9681818870183440a4172f65f2f1e33805dabca1415e` | `29310fff2d9980c0261b10c3a997bb2454f8f8537f24700bc2ff3954e28a5afe` |
| Verdict suffix | `6eee71e04e7bc57b0049936f762f1f8107cd1b219d2f085ace0fc50fd97623a6` | `c2079873fa9acb7c0649fcaae2f4885df7078330d2961462c1f0f3b0aaa0ee46` |
| Full replay | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |

The [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` once with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. The private
helper and all six public theorems must each report only `propext`,
`Classical.choice` and `Quot.sound`. The proof relies on the Lean kernel
and pinned libraries. Reproducing the transcript also relies on local
files, Python and subprocess transport. This rational model makes no
hardware or file acceptance claim.
