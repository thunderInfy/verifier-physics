# One rejection report, opposite witness checks

The raw argument `8/23` is `[56, 47, 50, 51]` with no newline. Save each line
below as a separate ASCII file with exactly one final LF. Each file is 64 bytes.

```json
[64,[8,23],[[16,17],[-1,1],[16,17]],[[16,17],[-16,17],[16,17]]]
```

```json
[64,[8,23],[[15,16],[-1,1],[15,16]],[[15,16],[-15,16],[15,16]]]
```

Both witnesses use the positive ratio `8/23` and ordered triples
`u = (z, -1, z)` and `v = (z, -z, z)` inside the CFL bound.
The [physical check](../Checker.lean) also requires a strictly positive drop.

| z | H(u) − H(v) | Physical check | Full `replayPair` output |
| --- | --- | --- | --- |
| 16/17 | 1/6647 | true | `some (8/23, 64, false, 1)` |
| 15/16 | 0 | false | `some (8/23, 64, false, 1)` |

The first witness refutes the real claim by `sound`. Its declared depth 64
is deliberately too small by the [prefix bound](../rational-cap/Cap.lean).
The second witness gives equality, so it supplies no refutation.
The [certificate checker](../rational-center-validation/CenterValidation.lean)
requires both physical validity and the correct depth before searching for an
earlier failure. Both files stop after one call. The [replay contract](../rational-roundtrip/Roundtrip.lean)
requires a proposal strictly above `8/23` for any compact file to be accepted.

[Ambiguity.lean](Ambiguity.lean) proves `replayPair_cannot_predict_check`.
Any predictor given the argument, file length and full report receives identical
inputs here and must return the same Boolean. The contract permits this loss of
information even for [canonical files](../rational-canonical/Canonical.lean).

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory of
prebuilt packages for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-ambiguity/replay.py
```

[Replay](replay.py) extends the [file checks](../rational-files/replay.py)
once and compares the complete transcript of 393 axiom reports and 198
evaluations. The final two evaluations print byte count, physical check and
report. Lean proves the results on lists of bytes. External file I/O is trusted.
