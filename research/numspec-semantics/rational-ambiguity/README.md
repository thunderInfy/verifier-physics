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

## Recovering the diagnosis with one validity bit

[Distinguish.lean](Distinguish.lean) proves `diagnosePair_tag` for every
raw pair with a [diagnosis](../rational-diagnosis/Diagnosis.lean). It recovers
the original witness and the exact compact report. Acceptance determines
`accepted`. A rejection with more than one call determines `nonminimal`.
For a one-call rejection the physical check separates the two remaining tags.

| File | Physical check | Diagnosis | Refutes the claim |
| --- | --- | --- | --- |
| [drop.json](drop.json) | true | `wrongDepth` | yes |
| [tie.json](tie.json) | false | `invalidWitness` | no |

The drop refutes the claim at `8/23` by `diagnosePair_refutes`. The tie
supplies no refutation even though the same claim is false.

The bit is true exactly when the tag differs from `invalidWitness`.
Thus a predictor of the tag from the report alone would contradict
`replayPair_cannot_predict_check`, even given the argument and byte count.
One additional Boolean suffices to recover the tag and the report alone
is insufficient. This result concerns information in the report. It adds
no checker call and makes no claim about optimal cost or bit complexity.

With the same `LEAN_PATH` as above, run the [combined replay](distinguish.py)
from the repository root.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-ambiguity/distinguish.py
```

The driver checks both [diagnosis](../rational-diagnosis/replay.py) and
[ambiguity](replay.py) against the same file checks, includes that prefix
once and compares 412 ordered axiom reports and 206 evaluations. File I/O
and transfer of raw bytes to decimal Lean lists are trusted. The kernel
proves each list equals its canonical certificate and proves both exact
diagnoses on the raw argument.
