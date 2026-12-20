# Pointwise equal-center agreement from 214 bits

Fix any rational CFL bound `c ≥ 1/4` and any positive precision `p`.
For the [local Rusanov flux](../Checker.lean), the exact and
[operation-rounded](../rational-operation-rounding/OperationRounding.lean)
verdicts agree on **every compact dyadic witness with equal centers if
and only if `p ≥ 214`**. [OuterPointwise.lean](OuterPointwise.lean)
proves the following in `NumSpec.Edge`.

```lean
theorem compactDyadic_outer_pointwise_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ) (lo : 1/4 ≤ c) :
    (∀ w : Witness, CompactDyadicWitness w → w.u.2.1 = w.v.2.1 →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ p
```

The [outer order result](../rational-outer-order/README.md) gives a least
starting precision for agreement at every later precision when `c ≥ 19/64`.
Here a separate witness rules out agreement at **each** individual precision
from 1 through 213, down to the bound `1/4`. The upper direction uses
[`compactDyadic_outer_verdict`](../rational-outer-order/OuterOrder.lean)
directly. At 214 bits and above both verdicts are false on this class.

If centers may differ, `compactDyadic_quarter_lower` restricts any uniform
agreement hypothesis to equal centers and concludes `214 ≤ p`. The [sharp verdict proof](../rational-verdict-sharp/README.md)
gives sufficiency for that larger class at 214 on `[1/4, 1/3]`. For
`c ≥ compactMissB` a [missed drop](../rational-compact-miss/README.md)
rules out 214. Precision zero and
bounds below `1/4` are outside the theorem.

## One witness per precision

Write `u = (a,b,z)`, `v = (d,b,z)`, `r = lam` and `h = 2^(−p)`.
Only the left neighbor changes. The small cases of `outerPoint p` are

| Precision | a | d | b | z | r |
| --- | --- | --- | --- | --- | --- |
| 1 | −1 | −1/2 | 1 | 1/2 | 1/4 |
| 2 | −1 | −3/4 | 3/2 | −2 | 1/8 |
| 3, 6–9 | −1+3h | −1+4h | 1 | −6h | 1/4 |
| 4, 5 | −1+3h | −1+4h | 1 | 2h | (20−p)/64 |

For `10 ≤ p ≤ 213` put `n = ⌊p/2⌋`. Take `S = 6·2^(n−3) − 1` at even
precisions and `S = 9·2^(n−3) − 1` at odd precisions. Use
`(a,d,b) = (−S,1−S,S)`, with `z = 3` except for `z = −1` at 11 bits.
The step `r = 2^(−n−2−(p mod 2))` has an extra denominator bit at odd
precisions. This keeps `rS` below a quarter even when `S > 2^n`.

* `pointTest` checks the reduced numerator and denominator budgets, power
  of two denominators, all seven input fixed points under `RN p`, the strict
  left increase, the two equalities, the strict exact update increase and
  the two checker results at `1/4`.
* `pointRange` uses `decide +kernel` on seven consecutive blocks of at most
  32 precisions. The quotient and remainder of `p−1` by 32 locate the block
  and the entry. A local heartbeat budget covers these reductions.
* `outerPoint_data` uses the integer logarithm of each reduced denominator
  as its exponent witness. The checked equality `den = 2^den.log2` supplies
  the existential in [`DyadicField`](../rational-dyadic-exact/DyadicExact.lean).
  The strict limits are `10^32` for state fields and `10^33` for the step.
* `outerPoint_verdict` extracts positivity, both boxes, order and the strict
  rounded decrease from the rounded hit. Transitivity widens all six box
  inequalities to `c`. The strict exact increase rules out an exact hit.
  Neither the witness nor the updates depend on `c`.
* For `1/4 ≤ c ≤ 1/3`, `outerPoint_false_refutation` combines this disagreement
  with [`local_holds_iff`](../rational-gap/Gap.lean). The rounded checker
  refutes a true proposal. Above `1/3` the lower result asserts only
  disagreement on the exhibited witness.

## Independent numerical checks

[replay.py](replay.py) reconstructs all 213 witnesses with Python
`Fraction`. It checks input sizes, dyadic denominators, fixed points,
order and guards. It computes the [exact updates](../rational-output-family/replay.py)
and the [rounded traces](../rational-operation-rounding/replay.py) using
nearest-even rounding with unbounded exponents. Since `b ≥ max(|a|,|d|)`,
the speed at both left interfaces is `b`. Subtracting their fluxes cancels
the common terms and gives

```text
H(v) − H(u) = r (d−a) (2b+a+d) / 4 > 0.
```

The driver compares the exact gap with this formula and the rounded drop
`HRounded(u) − HRounded(v)` with `h` through 9 bits and `4r` from 10 through
213. The following details explain the latter drop for those 204 traces.
They are finite checks of intermediate values.

1. At the changed interface the square sum `(1−S)² + S²` rounds down by
   one at 11–213 bits. The product `S(2S−1)` rounds up by one. Their
   contributions to the flux error are `−1/4` and `−1/2`, turning the exact
   rise of `1/4` into a fall of `1/2`. At 10 bits the square sum is exact,
   and the flux subtraction gives `−1059/4`, a tie rounding to `−265`.
   In both cases the two rounded left fluxes are `−S²/2` and `−S²/2−1/2`.
2. With the same right flux, the first difference is exact and the second
   rounds up by `1/2` to an even integer. The rounded differences thus
   differ by one.
3. Before final rounding the two updates differ by `r`. In units of `r`
   they have residues 3 and 2 modulo 8, with spacing 4. The first rounds
   up by one unit. The second sits halfway and rounds down by two units
   to the even index. This leaves a four-unit drop.

Twenty Lean evaluations compare inputs, exact updates, rounded interface
fluxes, rounded differences, final updates, boxes and verdicts. They cover
1–13, 106–107 and 210–213 bits and reuse the 213-bit witness at 214 bits,
where the rounded updates coincide. Each evaluation uses `1/4`, `1/3`,
`3/8`, the tight box bound `B = r max(|a|,|b|,|z|,|d|)` and the adjacent
outside value `B − r·2^(−p)` on that grid. At the outside value both
checkers miss even when the rounded updates reverse.

## Offline replay and trust

Run from the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages. Set `LEAN_PACKAGES` to their absolute directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-outer-pointwise/replay.py
```

The driver calls the [outer order replay](../rational-outer-order/replay.py)
once, checks both stream lengths and SHA-256 hashes against its published
inventory, then appends `stage()`. The stage exposes `REPORTS` and `CASES`
for [`checked_stage`](../rational-shared-precision/replay.py).
[Inventory checks](../rational-outcomes/replay.py) reject missing or
duplicate commands in both the suffix and the complete module.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
Success requires exit zero, exact stdout and empty stderr. Each of the
nine new declarations must report exactly `propext`, `Classical.choice`
and `Quot.sound`. The proofs rely on the Lean kernel and pinned libraries.
The transcript check also relies on the local sources, Python assembly
and process transport. The numerical comparisons supply no proof premises.

## Replay inventory

| Part | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Outer order | 862 | 797 | 1,155,589 | 93,256 |
| Pointwise stage | 9 | 20 | 30,072 | 989 |
| Full module | 871 | 817 | 1,185,661 | 94,245 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Outer order | `a6aaa447a4fa59237d8418b74858a052a28679926186e111acaddd75f06f4803` | `fbb9c280a4535064c9b2b6d5a239bf57ae934e7c82ca176c0bf629cd50e8eb6e` |
| Pointwise stage | `cd64e51560e269006b09cada6463f212437d3d54b47a49a89101337ce08eb27d` | `8ad05190cac2b53e839509efdc5caa76bc790e392f46589a6d804097e9faa252` |
| Full module | `2fc4fa7956236dbb12431c631961e1184c0b4fcff0f2276f6eb9b420ef55bf93` | `af6c0b2329ff1e22cfd3428d962067bc92ff28b1ad0b191da7b44d04c74ed89a` |
