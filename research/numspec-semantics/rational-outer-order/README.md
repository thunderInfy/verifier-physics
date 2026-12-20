# Equal-center verdicts from 214 bits

Fix any rational bound `c ≥ 19/64`. On [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean)
with equal centers, **214 is the least starting precision** `P` for which
the two verdicts agree at every precision `p ≥ P`.
[OuterOrder.lean](OuterOrder.lean) proves this in
`NumSpec.Edge` for the [local Rusanov flux](../Checker.lean).

```lean
theorem compactDyadic_outer_cutoff_iff (P : ℕ) (c : ℚ) (lo : 19/64 ≤ c) :
    (∀ p : ℕ, P ≤ p → ∀ w : Witness, CompactDyadicWitness w → w.u.2.1 = w.v.2.1 →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ P
```

The obstruction at 213 rules out every earlier start. The [pointwise theorem](../rational-outer-pointwise/README.md)
also excludes each individual precision from 1 through 213 on this
restricted class for every `c ≥ 1/4`. When centers
may change, [`compactDyadic_false_refutation_213`](../rational-outer-reversal/OuterReversal.lean)
gives a disagreement at each precision from 1 through 213 throughout
`[19/64, 1/3]`. Thus `compactDyadic_verdict_lower_214` requires at least
214 bits for uniform agreement at any positive precision in that setting.
The [full verdict theorem](../rational-verdict-sharp/README.md)
proves sufficiency at 214 for that larger class on `[1/4, 1/3]`. Equal-center agreement gives no
conclusion about whether the unrestricted proposal holds for `c > 1/3`.

## Order and verdicts

Write `u = (a,b,d)` and `v = (a′,b,d′)` with `a ≤ a′` and `d ≤ d′`.
The exact update is `b − r (F(b,d) − F(a,b))`. The
[rounded update](../rational-operation-rounding/OperationRounding.lean)
rounds the operations on rational inputs to nearest with ties to even
and unbounded exponents.

* `compactDyadic_flux_order` proves that the rounded flux is nondecreasing
  in its first argument and nonincreasing in its second for `p ≥ 214`.
  Each [state field](../rational-verdict-margins/VerdictMargins.lean) has
  reduced absolute numerator and denominator below `10^32`, with a power
  of two as denominator. The [grid estimates](../rational-flux-grid/FluxGrid.lean)
  supply the error bound and the exact value before final rounding for
  comparable magnitudes. These discharge both hypotheses of
  [`flux214_order`](../rational-flux-order/FluxOrder.lean).
* `compactDyadic_outer_mono` supplies the same estimates to `flux214_outer`.
  The right flux can only decrease and the left can only increase. Monotone
  rounding preserves the order of the difference and its product with
  `r > 0`. Subtraction from the common center reverses this order, so
  `HRounded u ≤ HRounded v` after final rounding. Any positive rational
  step works, with no CFL box, size limit or dyadic restriction on the step.
* `exact_outer_mono` gives `H u ≤ H v` for arbitrary rational states and
  positive rational steps. For `s < t`, `flux214_quadratic` bounds
  `F(t,y) − F(s,y)` below by `(t−s)²/8`. Equality of inputs is immediate.
  The identity `F(y,x) = F(−x,−y)` from `local_formula` gives the opposite
  order in the second argument.
* `compactDyadic_outer_verdict` proves agreement and both verdicts false
  for every rational `c` when the states are compact dyadic, the centers
  agree and `p ≥ 214`. Any hit would supply positive step and ordered
  triples through the common guards, then contradict the corresponding
  update inequality. Even the step bounds in `CompactDyadicWitness` are
  unnecessary for this direction.

For necessity take `P ≤ 213` and specialize agreement at 213 to
[`compactOuter`](../rational-outer-reversal/OuterReversal.lean). With
`q = 2^(−106)` and `S = 19 · 2^102 − 1`, this witness has step `q/4` and
triples `(−S,S,1)` and `(1−S,S,1)`. The centers coincide by definition.
`compactOuter_fields` supplies compactness including the dyadic step limits
of `10^33`. From `compactOuter_inputs`, the step is positive, the triples
are ordered and both boxes hold at `19/64`. Transitivity widens all six
bounds to `c`. By `compactOuter_gaps` the exact update rises by `q/16`
and the rounded update falls by `q/2`. The verdicts differ for every
such `c`, with no upper bound.

## Controls

[replay.py](replay.py) uses Python `Fraction` with the
[exact update](../rational-output-family/replay.py) and a
[rounding trace](../rational-operation-rounding/replay.py) that locates
binades by repeated scaling. Each Lean evaluation compares the two exact
and two rounded values, their order, the boxes and both verdicts at
`19/64`, `1/3` and `3/8`. It checks the update order independently of the
boxes.

Eight evaluations cover the witness and its reflection. Reflection maps
`(a,b,d)` to `(−d,−b,−a)` and swaps the two triples, moving the change to
the right neighbor. Both orientations give the following rounded changes
from the first triple to the second.

| Precision | 213 | 214 | 215 | 216 |
| --- | ---: | ---: | ---: | ---: |
| Change | `−q/2` | 0 | 0 | `q/16` |

Nine more evaluations at 214, 215 and 219 bits compare equal triples at
step `1/5` and strict increases in both neighbors at steps `7/3` and
`1/(10^40+1)`. They mix both signs and scales from `q` to `10^32−1`.
The `7/3` cases exceed every sampled box.

## Offline replay and trust

From the repository root, point `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-outer-order/replay.py
```

The driver calls [upper](../rational-verdict-upper/replay.py) once inside
a scoped cache of [sharp](../rational-dyadic-sharp/replay.py). It checks
[compact reversal](../rational-compact-reversal/replay.py) against sharp
and [outer reversal](../rational-outer-reversal/replay.py) against compact
reversal, then appends those two suffixes to upper. After checking the
joined streams it appends [flux grid](../rational-flux-grid/replay.py),
[flux order](../rational-flux-order/replay.py) and
[round binade](../rational-round-binade/replay.py) in order. Each uses
cached upper as its parent. [`checked_stage`](../rational-shared-precision/replay.py)
compares both streams with each standalone replay. The driver checks the
combined parent before appending `stage()` and rejects missing or duplicate
[replay commands](../rational-outcomes/replay.py).

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` on one module with a 1,800-second
timeout. Success requires exit zero, exact stdout and empty stderr.
Each of the five new theorems must report exactly `propext`,
`Classical.choice` and `Quot.sound`. The proofs rely on the Lean kernel
and pinned libraries. The transcript comparison also relies on the local
source tree, Python assembly and process transport. The numerical controls
supply no proof premises.

## Replay inventory

| Part | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Upper | 803 | 649 | 940,904 | 85,885 |
| With both reversals | 834 | 712 | 1,035,248 | 90,072 |
| Combined parent | 857 | 780 | 1,129,843 | 92,675 |
| Outer order stage | 5 | 17 | 25,746 | 581 |
| Full module | 862 | 797 | 1,155,589 | 93,256 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Upper | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| With both reversals | `223870f7258b084eaf10f71b7cc914588723fdd6440e178dfbefbe79d5e165cc` | `dc6ea5382e4d9beab5b7bd5936c48675c6fc23683a866d50180bf4acaff76857` |
| Combined parent | `c680c8d0a74b55b7da51d4ce6ebfb6b3eaef409b5933ed7b39516c4665a5a9fd` | `9903383b9bd03584f3fc9a8d9e33a1d49c8edcd453de2574695427319d1fdb17` |
| Outer order stage | `76f7dbe30c5aa9e4196adc1dec8923329a97b40bc73c2fbc6a2fd5df050256ad` | `021b2dbacebe03928a4b0556bafdaf09214b90de19568945083af8d30257fd46` |
| Full module | `a6aaa447a4fa59237d8418b74858a052a28679926186e111acaddd75f06f4803` | `fbb9c280a4535064c9b2b6d5a239bf57ae934e7c82ca176c0bf629cd50e8eb6e` |
