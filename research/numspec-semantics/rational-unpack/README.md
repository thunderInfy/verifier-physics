# Unique decoding of compact Rusanov certificates

[Unpack.lean](Unpack.lean) takes only a list of byte values. Its scanners
recover the prefix and witness from decimal fields. For every prefix and
witness, `unpackCertificate_certificateBytes` proves the round trip through
[the existing encoder](../rational-canonical/Canonical.lean) without digit
bounds. The decoder compares the entire re-encoding with the input, including
the final LF. Thus `unpackCertificate_iff` characterizes the exact spelling
and `certificateBytes_injective` proves both fields unique.

For [half.json](../rational-check/half.json), `halfFile_unpacked` derives
`some (12, halfWitness)` from `halfFile_accepted` and `checkCanonical_iff`.
[Witness validity](../Checker.lean) remains a separate check. For example,
changing the first rational to `[0,1]` preserves canonical spelling but fails
that check. The proof covers compact bytes only. General JSON parsing,
[command limits](../rational-check/check.py) and Python I/O are outside its scope.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-unpack/replay.py
```

[Replay](replay.py) extends the [canonical replay](../rational-canonical/replay.py)
once with 15 axiom reports and eight evaluations. Controls include a changed
delimiter, missing LF, unreduced fraction, two noncanonical zeros and a
31-digit prefix. Warnings and any deviation from the ordered transcript fail replay.
