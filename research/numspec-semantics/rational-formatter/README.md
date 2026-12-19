# Exact spelling of exported Rusanov certificates

[Formatter.lean](Formatter.lean) defines `exportCodes c` as the character codes
of the actual [Lean exporter](../rational-export/export.py) string followed by
one LF code (10) to model `IO.println`.

Whenever [`localDirectCenter c`](../rational-center-producer/CenterProducer.lean)
returns `some (N, bs, w)`, `exportCodes_eq` proves that these codes equal
[`certificateBytes N w`](../rational-canonical/Canonical.lean). The proof follows
string concatenation and decimal formatting of the prefix and each reduced
numerator and denominator, including minus signs. It needs no bounds on the
fields, positivity assumptions or threshold on `c`.

Every code is [ASCII](../rational-byte-budget/ByteBudget.lean).
[`unpackCertificate`](../rational-unpack/Unpack.lean) recovers exactly
`some (N, w)` and `checkCanonical c (exportCodes c) N w` returns `true`.
The probe trace `bs` is omitted from the certificate.

The Python exporter separately guards inputs, checks the output limits and
field structure, and compares the line with its compact JSON re-encoding.
The Lean proofs leave those Python checks, process launch, UTF-8 encoding and
external I/O unverified.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory of
the [pinned prebuilt packages](../../../lean/lake-manifest.json) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-formatter/replay.py
```

[Replay](replay.py) extends the [byte budget replay](../rational-byte-budget/replay.py)
with the [decoder and its checks](../rational-unpack/replay.py). It loads
`LEAN_FORMAT` directly with `runpy`, rejects embedded `#eval` and inserts it
once before the proof in the same Lean module. The run checks 62 kernel
examples and the exact ordered output of 317 axiom reports and 127 evaluations
with warnings as errors. For `c = 1/2` it compares the full line with
[half.json](../rational-check/half.json) and checks the decoded prefix 12,
coordinates `-1/2` and `-1/3`, and acceptance.
