# Kernel replay of the 53-byte Rusanov certificate

[Canonical.lean](Canonical.lean) spells the prefix and supplied witness as
compact ASCII in [export order](../rational-export/export.py), with reduced
numerator and denominator pairs and one final LF. The bound is supplied
separately. For any rational bound, `checkCanonical_iff` characterizes
acceptance by exact byte equality, a successful [witness check](../Checker.lean),
membership of both triples in the prefix and [least failure](../rational-certificate/Certificate.lean).

At bound `1/2`, `halfWitness_drop` proves the rational update drops by
`1/36`. The proof of `halfWitness_replay` uses [safety through prefix 11](../rational-first/First.lean)
and the [exact center replay cost](../rational-center-validation/CenterValidation.lean).
Six distinct predecessor states give `1 + 6 * 5 = 31` checker calls.

[replay.py](replay.py) reads [half.json](../rational-check/half.json) verbatim,
requires 53 bytes and sends one list of decimal byte values to Lean.
`halfFile_accepted` proves the spelling equality by kernel computation and
applies `halfWitness_replay`. From that acceptance, `halfFile_refutation`
uses `checkCanonical_sound` to refute real monotonicity for `Paper.spec` and
prove that 12 is the least failing prefix. `halfFile_missing_lf` proves
rejection after removing the last byte.

The link to the file relies on Python reading and transmitting the bytes
faithfully. The proofs use neither JSON decoding nor a discovery result.
[check.py](../rational-check/check.py) also accepts noncompact JSON.
This comparison with a supplied witness proves no general parsing or unique
decoding result and makes no claim about coverage of the command's input limits.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-canonical/replay.py
```

The [inherited replay](../rational-center-producer/replay.py) contributes
61 kernel examples, 253 axiom reports and 108 evaluations. The file proofs
follow those evaluations. Replay checks the ordered transcript including
13 new axiom reports and treats warnings as errors.
