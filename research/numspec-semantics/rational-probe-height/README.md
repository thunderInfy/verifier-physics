# Minimum state height for decoded local Rusanov bounds

**The least height is 8164965809277262.** One list attains both this
height and the [minimum of three distinct signed states](../rational-probe/README.md).
In `NumSpec.Edge`, [`capturesLocal_height_isLeast`](ProbeHeight.lean) proves

```lean
IsLeast {H : ℕ | ∃ xs, CapturesLocal xs ∧ HeightBound xs H} 8164965809277262
```

[`HeightBound xs H`](../rational-height/Height.lean) requires a representation
of each state magnitude as `p/q` with natural `p ≤ H` and `1 ≤ q ≤ H`.
The sign costs no digits. `capturesLocal_sixteen_digits` gives a three-state
list at height at most `10^16 − 1`. By `no_capturesLocal_fifteen_digits`,
no list of any length suffices at `10^15 − 1`.

[`CapturesLocal`](../rational-probe/Probe.lean) requires agreement between
[`HoldsOn`](../rational-levels/Levels.lean) on the fixed list and the
global real claim for every bound accepted by the
[proposal decoder](../rational-proposal/Proposal.lean). These bounds are
positive reduced ASCII fractions with up to 32 digits per component.

## Locating the minimum

Write `M = 10^32 − 1` and `T(k) = k²/(3k² − 2)` for `k ≥ 2`.
The [height theorem](../rational-height/README.md) gives safety through
`T(k)` for every list of height at most `k + 1`. At that height the
three states below attain the cutoff exactly.

```text
n = 8164965809277261
x = (n − 1)/n
y = n/(n + 1)
minHeightLevels = [−x, x, y]
```

By `height_three` and `local_height_iff`, this list has height at most
`n + 1` and passes exactly when `c ≤ T(n)`. Global monotonicity restricts
to the list. Conversely, a [global failure](../rational-gap/Gap.lean)
requires `c > 1/3`. For a decoded `c = p/q`, the integer `3p − q` is then
at least one and `q ≤ M`. Thus [`refutation_gap`](../rational-refutation/Refutation.lean)
gives `c ≥ (1 + 1/M)/3`. We chose the first integer `n` with
`3n² > 2(M + 1)`, so even the bottom of this interval exceeds `T(n)`.

To rule out every smaller height, take the raw argument

```text
33333333333333333333333333333333/99999999999999999999999999999998
```

Its value `w = (M/3)/(M − 1)` has `3p − q = 1`. The full comparison is

```text
1/3 < T(n) < (1 + 1/M)/3 < w ≤ T(n − 1).
```

The two critical comparisons reduce by cross multiplication to
`3n² − 2(M + 1) = 32954245514986363 > 0` and
`2(M/3) − (n − 1)² = 5345183113559066 ≥ 0`.
By `HeightBound.mono` and `local_height_safe` at index `n − 1`, every
list of height at most `n` passes at `w`. The real claim fails there.
`heightProposal_missed` proves decoding of the canonical bytes and both
semantic outcomes. No enumeration of lists or deep level prefixes is needed.

## Scope and replay

Only physical states are bounded. `HoldsOn` still quantifies over all
positive real step ratios. The proof gives no compact encoding guarantee
for a witnessing step ratio. The existing probe and command are unchanged.
The minimum applies to fixed state lists under `CapturesLocal` and gives
no lower bound for arbitrary decision algorithms.

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-probe-height/replay.py
```

[The driver](replay.py) extends the [probe replay](../rational-probe/replay.py)
once and runs `lean -j1 -DwarningAsError=true --stdin`. It requires zero exit
status, empty standard error and the exact ordered transcript with 452
distinct axiom reports and 223 distinct evaluations. All 11 new reports
use only `propext`, `Classical.choice` and `Quot.sound`. Five new evaluations
check the list, both cutoffs, raw decoding and the witness value above
one third. Python independently computes the index by integer square root
and the cutoffs from the state ratios using exact fractions.

The kernel proofs start with Lean lists of natural numbers. External
input handling, ASCII conversion and the replay harness are trusted.
The executable controls supplement the proofs.
