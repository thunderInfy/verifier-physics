# Does this Rusanov witness refute the claim?

[Diagnosis.lean](Diagnosis.lean) checks the supplied witness once. A passing
[physical check](../Checker.lean) refutes the real local Rusanov claim at
the supplied bound, even if the declared depth is wrong. Only `accepted`
certifies the least failing prefix of [levels](../rational-levels/Levels.lean).
An invalid witness leaves the claim undecided.

| Proposal | File or change to [half.json](../rational-check/half.json) | Diagnosis | Refutes | First failure certified | Calls |
| --- | --- | --- | --- | --- | ---: |
| `1/2` | Original at depth 12 | `accepted` | yes | yes | 31 |
| `1/2` | [late.json](../rational-roundtrip/late.json) at depth 24 | `nonminimal` | yes | no | 14 |
| `1/2` | Declare depth 13 | `wrongDepth` | yes | no | 1 |
| `1/2` | Declare depth 13 and set ratio to `6/7` | `invalidWitness` | no | no | 1 |
| `1/2` | Drop the final byte | `none` | — | — | — |
| `1/3` | Original at depth 12 | `invalidWitness` | no | no | 1 |

`diagnosePair_sound` recovers both canonical byte strings and characterizes
each verdict on the decoded witness. `diagnosePair_refutes` proves refutation
for every verdict except `invalidWitness`. Only a valid witness at its
[actual depth](../rational-certificate/Certificate.lean) triggers one
[center search](../rational-center-validation/CenterValidation.lean) at
`N - 1`. A hit proves an earlier failure. A miss establishes minimality.
`diagnosePair_projection` recovers [replayPair](../rational-roundtrip/Roundtrip.lean)
exactly, including `none` and every checker count.

Malformed or out-of-policy inputs return `none`. The [compact limits](../rational-compact/Compact.lean)
allow up to 4096 file bytes and depths 1 through 64. The [proposal](../rational-proposal/Proposal.lean)
is a reduced positive `p/q` of at most 65 bytes. Each numerator and denominator
allows 32 digits for the proposal and states, or 33 for the step ratio.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of [prebuilt packages](../../../lean/lake-manifest.json) for the
[pinned Lean](../../../lean/lean-toolchain). Run the full replay or the
isolated [checker context](../rational-roundtrip/check.py) with the proofs.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-cache --no-project python3 -B research/numspec-semantics/rational-diagnosis/replay.py
uv run --offline --no-cache --no-project python3 -B -c 'import runpy
d=runpy.run_path("research/numspec-semantics/rational-diagnosis/replay.py")
d["verify"](*d["proof_replay"]())'
```

[Replay](replay.py) extends the [file checks](../rational-files/replay.py)
once and compares 390 ordered axiom reports and 202 evaluations byte for
byte. Isolation checks 122 reports without evaluations. Each command runs
Lean with `-j1 -DwarningAsError=true --stdin`. The proofs cover Lean lists.
File I/O and byte transfer are trusted. Evaluations test examples.
Checker counts measure calls to the physical check.
