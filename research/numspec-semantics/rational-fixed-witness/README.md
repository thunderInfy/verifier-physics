# One fixed file detects every false decoded local Rusanov proposal

The same [297 bytes](fixed.json) work for every proposal accepted by the
[decoder](../rational-proposal/Proposal.lean). Both triples **and the step
ratio** stay fixed. In [FixedWitness.lean](FixedWitness.lean),
`fixedWitness_check_iff` proves that the physical check returns true exactly
when the [real monotonicity claim](../Checker.lean) for `Paper.localFlux`
fails at the decoded bound.

For this file, claim and decoder, a failed physical check therefore proves
monotonicity. An arbitrary failed witness gives no such conclusion. The
decoder requires positive reduced ASCII fractions with at most 32 digits
per component. Without the denominator bound, even a finite list of states
can [miss a false proposal](../rational-probe/README.md).

## Choosing a single step ratio

Write `M = 10^32 − 1`. For any decoded `c = p/q > 1/3`, the integer
`3p − q` is at least one and `q ≤ M`. Thus
[`refutation_gap`](../rational-refutation/Refutation.lean) gives
`3c ≥ 1 + 1/M`. Use the following states and open interval.

```text
n = 8164965809277261
x = (n − 1)/n
y = n/(n + 1)
u = (−x, x, −x)
v = (−x, y, −x)
L = 1/(y + 2x)
U = (1 + 1/M)/(3y)
r = 33134227998383292813557318480717/99402683995149866266379212880292
```

The three signed values form `minHeightLevels`. This list attains both
the [minimum count of three](../rational-probe/Probe.lean) and the
[minimum height of 8164965809277262](../rational-probe-height/README.md)
for fixed lists satisfying `CapturesLocal`. Neither minimum concerns
file size or the digits of the step ratio.

The height calculation gives `y/(y + 2x) < (1 + 1/M)/3`, so `L < U`.
To reproduce `r`, take the exact midpoint and use Python's
`Fraction.limit_denominator(M)` to approximate it. Both the kernel and
the independent fraction calculation verify `L < r < U` strictly.
The triples are ordered and their largest magnitude is `y`. The upper
inequality gives `r y < (1 + 1/M)/3 ≤ c`, placing both triples in the
CFL box for every decoded false claim. The lower inequality gives a
strict drop in the local update

```text
H(r,u) − H(r,v) = (y − x) (r (y + 2x) − 1) > 0.
```

By [`local_holds_iff`](../rational-gap/Gap.lean), every false claim has
`c > 1/3`, so the argument covers all decoded failures. Conversely,
`sound` turns any successful physical check into a refutation of the
real claim.

## Reading the two verdicts

`fixedWitness_fields` checks the state and ratio field limits and proves
`witnessDepth fixedWitness > 64`. The declared depth is 64, the policy
maximum. **The certificate always fails for a decoded proposal.** No
predecessor search runs.

| Raw input | `diagnosePair arg fixedFileBytes` | `replayPair arg fixedFileBytes` |
| --- | --- | --- |
| Decoded, claim holds | `some (c, 64, .invalidWitness, 1)` | `some (c, 64, false, 1)` |
| Decoded, claim fails | `some (c, 64, .wrongDepth, 1)` | `some (c, 64, false, 1)` |
| Decoding fails | `none` | `none` |

`diagnosePair_fixedFile` gives the diagnostic as an `Option.map` over
`probeProposal arg` for every raw list. `replayPair_fixedFile` maps the
decoder directly to the rejection fields. The separate
[probe command](../rational-probe/probe.py) already decides the claim
using a different witness with step ratio `c`. It takes no file.
[The explanation command](../rational-diagnosis/explain.py) reports the
supplied witness and exits according to certificate acceptance.

## Offline replay

From `research/numspec-semantics`, set `LEAN_PACKAGES` to the absolute
directory of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B rational-fixed-witness/replay.py
python3 -B -O rational-probe/test_probe.py
python3 -B rational-diagnosis/explain.py 1/3 rational-fixed-witness/fixed.json
python3 -B rational-diagnosis/explain.py 33333333333333333333333333333333/99999999999999999999999999999998 rational-fixed-witness/fixed.json
```

Each explanation exits 1 with empty standard error. In order, their
standard output lines are

```text
witness=no_refutation certificate=invalidWitness c=1/3 N=64 checker_calls=1
witness=refutes certificate=wrongDepth c=33333333333333333333333333333333/99999999999999999999999999999998 N=64 checker_calls=1
```

The [driver](replay.py) extends the [height replay](../rational-probe-height/replay.py)
once. It runs `lean -j1 -DwarningAsError=true --stdin` and requires exit
zero, empty standard error and the exact ordered transcript of 464 distinct
axiom reports and 235 distinct evaluations. The byte definition and length
theorem need no axioms. The other ten new reports list only `propext`,
`Classical.choice` and `Quot.sound`. Python independently computes the
interval and ratio with exact fractions and evaluates the flux at both
triples. Two Lean evaluations compare the ratio, bounds and drop with
these results. Ten check both result tuples for `1/3`, `8/23`, `1/2`,
the 32-digit case above with `3p − q = 1` and malformed `01/2`.

The file has one final LF and SHA-256
`4695c940d9ebc94e4842cf9984a0420b9d34a8825b5bf4e9046905820992a05a`.
The driver checks length and digest and inserts every byte as a decimal
natural number in `fixedFileBytes`. The kernel proves equality to
`certificateBytes 64 fixedWitness` and length 297. A negative control
changes 64 to 63 in a same-length copy in memory and proves inequality to
the original canonical encoding. We trust the filesystem, Python byte
transfer, source assembly, pinned toolchain and process transport. The
proofs begin at Lean lists of natural numbers.
