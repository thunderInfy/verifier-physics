# Where 428-bit local Rusanov verdicts can disagree

[ThreeLocalization.lean](ThreeLocalization.lean) compares the [exact checker](../Checker.lean)
with [operation-by-operation rounding](../rational-operation-rounding/OperationRounding.lean)
at 428 significant bits. Rounding uses nearest with ties to even and unbounded
exponents. Both checkers use the same exact guards and test for a strict
drop from the lower triple $u$ to the upper triple $v$.

The three theorems in `NumSpec.Edge` apply to [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean)
with $c\le 21/50$ and flux `Paper.localFlux`. Write $r$ for the step and
$2^{109}r$ for its index.

* `compactDyadic_three_localization` proves that a disagreement forces index
  three, a positive step, both box guards, coordinatewise order and strictly
  increasing centers. At least one endpoint has a changed update **and**
  a neighbor of magnitude below $5/4$ at that same endpoint. The magnitude
  of the exact update difference is at most $2/2^{300}$.
* `compactDyadic_non_three_verdict` gives equality of the Boolean verdicts
  whenever $r\ne 3/2^{109}$, including witnesses that fail a guard.
* `compactDyadic_three_guard` requires $2/5<c$ for a disagreement, by
  [agreement through two fifths](../rational-penultimate-verdict/PenultimateVerdict.lean).

These conditions are necessary. [The witness One](../rational-pair-verdict/README.md)
has an exact drop that 428-bit rounding misses at $C_1=\mathtt{pairOneB}$.
The [joint exclusion](../rational-427-verdict/README.md#excluding-spurious-drops)
uses the small neighbor to rule out false positives through $21/50$.
The [first guard theorem](../rational-first-428/README.md) counts either
kind of disagreement and locates the first at a grid point $F$ with
$\mathtt{first428E}\le F\le C_1$.
The [boundary proof](../rational-E-verdict/README.md) improves the
lower bound to $\mathtt{first428E}+3/2^{109}$. A [single witness](../rational-427-verdict/README.md#a-single-persistent-miss)
misses a drop for all $c\ge F$, even beyond the localization range.

## Proof

Peeling off a common conjunct from two inequivalent conjunctions proves
the conjunct and leaves inequivalent remainders. Four applications give
the guards and inequivalent strict comparisons. At index at most two,
[the compact size estimate](../rational-high-verdict/HighVerdict.lean)
puts both triples in the $1/3$ box. The [214-bit result](../rational-verdict-sharp/VerdictSharp.lean)
then rules out either strict drop at 428 bits. Equal centers would also
rule out both drops by [outer monotonicity](../rational-outer-order/OuterOrder.lean).

If both updates were exact the comparisons would agree. Choose a changed
endpoint and widen its box to $1/2$. The [arithmetic reduction](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
restricts its index to three, five or seven, supplies the small neighbor
and forces either the exact correction or the exact update to exceed
$2^{105}$ in magnitude. The [index-five theorem](../rational-five-verdict/FiveVerdict.lean)
excludes five directly. At seven, $21/50<7/16=r2^{105}$, so
`penultimateArithGuard` in the $21/50$ box bounds both magnitudes by
$2^{105}$. Only three remains.

Write $x,y$ for the exact updates and $a,b$ for the rounded updates.
Each error has magnitude at most $e=2^{-300}$ by the same arithmetic
reduction. If $y<x$ and $a\le b$, then
$x-y=(x-a)+(a-b)+(b-y)\le 2e$. If $b<a$ and $x\le y$, then
$y-x=(y-b)+(b-a)+(a-x)\le 2e$. Both weak comparisons include ties.

## Computational controls

[replay.py](replay.py) compares 16 Lean evaluations against Python
`Fraction` computations of the [exact updates](../rational-output-family/replay.py),
[rounded traces](../rational-operation-rounding/replay.py),
[guards and verdicts](../rational-state-classification/replay.py).
The controls supply no premises to the proofs.

The local literal uses $B=2^{106}$, $r=3/2^{109}$, $u=(-a/B,s,-d)$ and
$v=(-b/B,t,-d)$. Its box threshold is
$rt=259614844438826543884572798146127/2^{109}$. At that threshold
and at $21/50$, the exact update drops by $2^{-323}$ and the rounded
updates tie. Only the update at $v$ changes. Reflecting each triple by
$(x,y,z)\mapsto(-z,-y,-x)$ and exchanging endpoints moves the change
to the lower triple. At $rt-2^{-109}$ one box guard fails in each
orientation and both checkers return false.

The remaining controls cover distinct triples with equal centers, a
strict drop blocked by failed order, agreement on false at indices one
and two, and agreement on both true and false at each of four, five
and seven at $c=21/50$.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked packages](../../../lean/lake-manifest.json) with Mathlib revision
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
point `LEAN_PACKAGES` at the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-three-localization/replay.py
```

1. Run the [primary replay](../rational-penultimate-verdict/replay.py) once.
   Reconstruct the arithmetic parent using the high-verdict prefix and the
   arithmetic suffix. The half-open byte slices are `[:2737383]` and
   `[3653255:3698068]` for source, `[:114607]` and `[124274:125935]` for stdout.
2. Load the [arithmetic driver](../rational-penultimate-arithmetic/replay.py)
   with the cached [high-verdict driver](../rational-high-verdict/replay.py).
   Compare its checked stage with both suffix slices. Load the
   [index-five driver](../rational-five-verdict/replay.py) with the reconstructed
   arithmetic parent and check its stage against that parent. Both loads
   check dependency identity, single cached calls and restoration.
3. Append only the index-five suffix to the primary, then the localization
   stage. Check inventories, uniqueness, byte counts and SHA-256 digests.
   The [inherited verifier](../rational-diagnosis/replay.py) runs one module
   to share private proofs, with one Lean thread, warnings as errors and a
   3600-second timeout. Success requires exit zero, empty stderr and
   byte-exact stdout.

The three private helpers and three exported theorems each have an axiom
report. The expected dependencies are `propext`, `Classical.choice` and
`Quot.sound`. The evaluations compare concrete computations separately
from Lean's kernel checks.

## Replay pins

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Primary | 1132 | 2088 | 3732746 | 126799 |
| High prefix | 1034 | 1557 | 2737383 | 114607 |
| Arithmetic suffix | 14 | 18 | 44813 | 1661 |
| Arithmetic parent | 1048 | 1575 | 2782196 | 116268 |
| Five suffix | 13 | 14 | 30547 | 1484 |
| Joint parent | 1145 | 2102 | 3763293 | 128283 |
| Localization suffix | 6 | 16 | 25808 | 710 |
| Full module | 1151 | 2118 | 3789101 | 128993 |

| Part | Stream | SHA-256 |
| --- | --- | --- |
| Primary | Source | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` |
| Primary | Stdout | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| High prefix | Source | `1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff` |
| High prefix | Stdout | `8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160` |
| Arithmetic suffix | Source | `81fb87407e49398537daa1f4287aad7d99193b4efb8cb66a3d2580a0e519f2ab` |
| Arithmetic suffix | Stdout | `793f725fdc2a20e6dd588ada5fe27dd1b8f471b27a3eb5158e68204158deb438` |
| Arithmetic parent | Source | `7046889396c9dc269a005a092b8e8adf17f3ca215312281075f9e19ae35c7445` |
| Arithmetic parent | Stdout | `f5a316b80e64b7ae00df122cc7dd4496bb1558b8cd070702550f5aaa89a69811` |
| Five suffix | Source | `032d40557c34688e33def2ad923f0fe891cfbddbfc244c5fe0132b87d718841f` |
| Five suffix | Stdout | `0eb61e4b75394a6063b198fe57a5b6976be8a8742859ee3b9a5b04846bd1e934` |
| Joint parent | Source | `200e1d34d5a82153a5a53dc36bb5c9aaf58a44c3386ebd0203ca003d563d0e55` |
| Joint parent | Stdout | `6fbde00856e7002725ce1e176970867ce8850cc706b70b804d15e1ca14a5c329` |
| Localization suffix | Source | `a38c9313f5177fc7d20f7f4ebda30324548f4ce2e1e330ecc442e9bb84057549` |
| Localization suffix | Stdout | `82e7c75d7bbe39437dfe278eff3313e660a419821a8769777ec8d166c3a780c2` |
| Full module | Source | `3e1552298ade1443315eab53362e9df228cd9d20c2a6b7f27c61c2dbfb9d985e` |
| Full module | Stdout | `cf06a9fae37251ea8f0e9d08b6290753ea7dacec30880cb0d6111e232fd49380` |
