# Compact step-three exclusions through 423 bits

[ThreeExclusions.lean](ThreeExclusions.lean) proves two lower exclusions
for `Paper.localFlux`. Each gives a compact dyadic witness on which
`check` returns true and `checkRounded p` returns false.

| Theorem | Precision | Guard |
| --- | --- | --- |
| `compactDyadic_three_miss_range` | `320 ≤ p ≤ 422` | `c ≥ E + 3U` |
| `compactDyadic_three_miss_423` | `p = 423` | `c ≥ E + 6U` |

Both bounds include equality. Neither theorem asserts that a guard
is optimal or that a higher precision suffices.

## Witnesses

Use the [first-428 constants](../rational-first-428/First428.lean).
Write `B = 2^106`, `U = 2^(-109)`, `S = first428Lower = 86538280975580460475508272153669`,
`r = first428Step = 3U` and `E = first428E = rS`.
Measure gaps as the upper update minus the lower update in units of
`q = 2^(-323)`. For each row take

```text
u = (X/B,     S,   k-S)
v = ((X+n)/B, S+h, k-S)
w = ⟨r,u,v⟩
```

| Pair | X | n | h | k | Reduced left denominator exponents in u and v | Exact gap |
| --- | --- | --- | --- | --- | --- | --- |
| A | `-(2B+16)/3` | 5 | 1 | 1 | 102, 106 | -85 |
| B | `(B-31)/3` | 5 | 1 | 0 | 106, 102 | -235 |
| C | `-(5B+16)/3` | 10 | 2 | 4 | 102, 105 | -20 |

Lean checks the reduced fields using
[`macroMiss_states`](../rational-macro-miss/MacroMiss.lean).
For C the raw numerator has magnitude above `10^32`, but both
reduced left fields meet the limits. For each pair Lean checks the
signed gap, the attaining product `r |v₂| = E + 3hU` and the exact
Boolean at that guard. This includes box admission and order.

Through 422 bits, `tExPick` chooses B when `p mod 6` is 5 or 0 and A
otherwise. In seven finite blocks, `decide +kernel` checks that the
actual rounded update at `u` is at most the one at `v`. This covers
ties and reversals without assuming monotonicity in precision.
At 423 bits Lean proves the two rounded values for C are equal.
[`pair_verdicts`](../rational-pair-verdict/PairVerdict.lean) widens
the exact box and uses the rounded comparison to rule out a strict drop.

## Diagnostics

[replay.py](replay.py) computes exact endpoints with Python `Fraction`
and rounds each operation with the independent
[nearest-even trace](../rational-operation-rounding/replay.py).
The selected pairs through 422 give 53 ties and 50 reversals.
The rounded gaps for the additional precisions are in the same units.

| Pair | 423 | 424 | 425 | 426 | 427 | 428 | 429 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | -64 | -96 | -96 | -88 | -84 | -84 | -85 |
| B | -256 | -224 | -224 | -232 | -236 | -236 | -235 |
| C | 0 | -32 | -16 | -16 | -20 | -20 | -20 |

The 104 selected cases and 21 table entries share C at 423.
For each of the 124 distinct cases the driver also reverses the pair
and maps each triple `(a,b,d)` to `(-d,-b,-a)`. Six Lean evaluations
group the 248 rows by pair and orientation. Each group gives both
exact outputs once and records each rounded endpoint as an offset
in units of `q`. Lean checks the witness fields, compactness, order,
products, endpoint values and both signed gaps.

Each row compares both box tests and both Boolean verdicts at the
attaining product, one cell `2^(-215)` below it and at `801/2000`.
Swapping the endpoints violates order and both checks reject it.
These evaluations are diagnostics. The proofs use the kernel and
do not depend on the Python results.

## Offline replay

From the repository root use the [pinned toolchain](../../../lean/lean-toolchain)
and [prebuilt packages](../../../lean/lake-manifest.json). Set
`LEAN_PACKAGES` to the absolute package directory.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-exclusions/replay.py
```

The driver loads and replays the [sole parent](../rational-three-427-verdict/replay.py)
once. [Prefix checks](../rational-outer-order/replay.py) enforce distinct
commands, counts, lengths and SHA-256 hashes.
[`checked_stage`](../rational-shared-precision/replay.py) reconstructs
the suffix and checks both concatenations. The full command runs
[Lean verification](../rational-diagnosis/replay.py) with
`-j1 -DwarningAsError=true --stdin` and a 5400-second timeout,
requiring exit zero, empty stderr and byte-identical stdout.

All ten private helpers and both exported theorems report only
`propext`, `Classical.choice` and `Quot.sound`. The inventories below
describe the assembled source and expected output. Full combined
Lean execution is deferred to integration.

| Part | Reports | Evaluations | Source bytes | Expected bytes |
| --- | --- | --- | --- | --- |
| Parent | 1614 | 4130 | 8647718 | 188232 |
| Suffix | 12 | 6 | 34774 | 1225 |
| Combined | 1626 | 4136 | 8682492 | 189457 |

| Part | Source SHA-256 | Expected output SHA-256 |
| --- | --- | --- |
| Parent | `499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301` | `0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4` |
| Suffix | `3864583df01fa0e70fd8d75059fd2a7105b14580dd97d806f4837a96ef117150` | `ecd27c512ac0ee1e47a8e9c3f14f7c43d7501b05edbffa3b3c36964eccecb493` |
| Combined | `5d13693d874ac4d685747f4be22e4c21612f8e963bdaf9828990cf9d7085b116` | `029e358e5fd9d50fc7e7046056345f9ee0ae0c9133c9ca6afc926d4c67b38115` |
