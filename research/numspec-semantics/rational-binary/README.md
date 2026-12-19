# Fixed local Rusanov lists need exactly 106 binary significand bits

[`capturesLocal_binary_isLeast`](Binary.lean) proves that 106 is the least
precision at which a fixed list detects every false
[decoded proposal](../rational-proposal/Proposal.lean). Three distinct
states suffice. At 105 bits or fewer, a single false proposal escapes
every list, regardless of length.

[`CapturesLocal`](../rational-probe/Probe.lean) means that for each decoded
bound, monotonicity on ordered pairs of triples drawn from the list
is equivalent to monotonicity on all real triples, subject to the same CFL box.

`BinaryStates xs p` requires each magnitude to equal `m · 2^e` for a natural
`m < 2^p` and an unrestricted integer `e`. Zero is allowed. This bounds only
state significands. [Rational height](../rational-probe-height/README.md)
bounds both numerator magnitude and denominator by one limit. The proposal
remains an exact fraction with at most 32 decimal digits per component.
[The list check](../rational-levels/Levels.lean) quantifies over all positive
real step ratios. All arithmetic is exact. The theorem gives no guarantee
for a solver with rounded inputs or operations.

## Why the boundary falls between 105 and 106

Let `K = 2^p`. Factor the smaller power of two out of two strictly ordered
magnitudes. The resulting naturals `A < B` include at least one original
significand, so `A < K`. Then `K A ≤ (K − 1)(A + 1) ≤ (K − 1) B`.
By [spacing](../rational-spacing/Spacing.lean), every such list passes at
all bounds up to and including

```text
T(p) = 1 / (1 + 2(1 − 1/K)) = K / (3K − 2).
```

For positive `p`, take `x = (K − 1)/K`. The [three-state theorem](../rational-three/Three.lean)
shows that `[−x, x, 1]` passes exactly when `c ≤ T(p)`.

The [global claim](../rational-gap/Gap.lean) fails exactly when `c > 1/3`.
For a decoded failure `c = a/b`, we have `3a − b ≥ 1` and `b ≤ M = 10^32 − 1`.
Thus [every decoded failure](../rational-refutation/Refutation.lean) has
`c ≥ (1 + 1/M)/3`. Lean verifies the two key inequalities `T(106) < (1 + 1/M)/3` and
`q < T(105)` by kernel reduction.

```text
q = 33333333333333333333333333333333 / 99999999999999999999999999999998
1/3 < T(106) < (1 + 1/M)/3 < q < T(105) < T(53)
```

At 106 bits every decoded failure exceeds the three-state cutoff.
At 105 bits the decoded [`heightProposal`](../rational-probe-height/ProbeHeight.lean)
shown as `q` passes on every list. Every lower-precision list also fits
in 105 bits, including the 53-bit case.

## Offline replay

From `research/numspec-semantics`, set `LEAN_PACKAGES` to the absolute
directory containing prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B rational-binary/replay.py
```

The [driver](replay.py) extends the [fixed witness replay](../rational-fixed-witness/replay.py)
once and runs `lean -j1 -DwarningAsError=true --stdin`. It requires
exit zero, empty standard error and an exact ordered
transcript of 480 distinct axiom reports and 250 distinct evaluations.
Python fractions independently check the cutoffs at 53, 105 and 106 bits.
Lean compares the update difference and refutation verdict for
`(−x, x, −x)` and `(−x, 1, −x)` at the cutoff, at `T(p) + 1/K²` and at
`q`, using each bound as the step ratio for these controls.
