# Byte bound for canonical Rusanov certificates

Let `c` be rational with reduced numerator magnitude and denominator each
below `10^32`. If [the center producer](../rational-center-producer/CenterProducer.lean)
returns `some (N, bs, w)` with `N ≤ 64`, [`localDirectCenter_byte_budget`](ByteBudget.lean)
proves that [`certificateBytes N w`](../rational-canonical/Canonical.lean)
contains at most **121 bytes** including the final LF. Every entry is below 128.

Under the same input bounds, `localDirectCenter_canonical_iff` proves that
**`8/23 < c`** holds exactly when the producer returns a witness with
`1 ≤ N ≤ 64` whose canonical spelling is ASCII, fits 4096 bytes and passes
`checkCanonical`. The proof uses the [fit and cap theorems](../rational-fit/Fit.lean).

## Counting the bytes

For supplied fields, `certificateBytes_length` uses the [width bounds](../rational-width/Width.lean)
and positivity of the step ratio. Each state pair takes at most six bytes
including a possible minus sign. Three pairs and four delimiters take 22.
The positive ratio needs at most 33 digits per field and three delimiters.
Two prefix digits, the ratio, two triples, five outer delimiters and LF give
`2 + 69 + 2 × 22 + 5 + 1 = 121`. This is an upper bound with no sharpness claim.
`certificateBytes_ascii` holds for all supplied fields.

The proofs cover Lean's spelling. They establish no general equality with
[exporter output](../rational-export/export.py) or guarantee about arbitrary
CLI inputs or runtime. The [raw file proof](../rational-canonical/README.md)
trusts Python to read and transmit [half.json](../rational-check/half.json) faithfully.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of the [pinned prebuilt packages](../../../lean/lake-manifest.json) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-byte-budget/replay.py
```

[Replay](replay.py) checks 62 kernel examples and the exact ordered output
of 290 axiom reports and 117 evaluations in one Lean run with warnings as
errors. The final evaluations check ASCII and acceptance for the 53-byte
file and the 117-byte [near-boundary result](../rational-width/README.md) at `N = 62`.
