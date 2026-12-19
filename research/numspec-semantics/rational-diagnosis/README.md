# Does this Rusanov witness refute the claim?

From `research/numspec-semantics`, run [explain.py](explain.py) on each
file with the raw argument `8/23`. See [offline setup](#offline-setup)
for the Lean prerequisites.

```sh
python3 -B rational-diagnosis/explain.py 8/23 rational-ambiguity/drop.json
python3 -B rational-diagnosis/explain.py 8/23 rational-ambiguity/tie.json
```

Both commands exit **1** with empty stderr because both certificates
are rejected. Their stdout lines appear below in the same order.

```text
witness=refutes certificate=wrongDepth c=8/23 N=64 checker_calls=1
witness=no_refutation certificate=invalidWitness c=8/23 N=64 checker_calls=1
```

## Why the answers differ

**Does the witness refute monotonicity?** The [physical check](../Checker.lean)
requires a positive step ratio, ordered triples within the CFL bound and a
strict drop in the update. In [drop.json](../rational-ambiguity/drop.json),
`H(u) − H(v) = 1/6647`. This single counterexample refutes the local
Rusanov claim over the reals. In [tie.json](../rational-ambiguity/tie.json),
the updates are equal. `no_refutation` describes only that witness.
Rejection never establishes monotonicity.

**Does the file certify the first failure?** `N` is the depth declared in
the file. A compact certificate must give a witness at exactly that depth
and show that `N` is the least failing prefix of [levels](../rational-levels/Levels.lean).
At `8/23` the claim holds throughout the [first 64 slots](../rational-cap/README.md).
The drop needs more than 64 slots, so its declaration is too small.
Since compact files can declare at most 64, [no compact certificate can
be accepted at this bound](../rational-ambiguity/Ambiguity.lean).

For both files, the [original checker](../rational-roundtrip/check.py)
prints `rejected c=8/23 N=64 checker_calls=1`. Its underlying
`replayPair` result is `some (8/23, 64, false, 1)` in both cases.
The [one-bit reconstruction theorem](../rational-ambiguity/Distinguish.lean)
`diagnosePair_tag` shows that the report plus the physical check's Boolean
result determines the diagnosis. The report alone cannot distinguish these
[two cases](../rational-ambiguity/README.md).

## Reading a verdict

For a decoded pair within policy, the command checks the supplied witness
once. Failed physical validation takes priority even if the depth is also
wrong. Only a valid witness at its [actual depth](../rational-certificate/Certificate.lean)
triggers a [search](../rational-center-validation/CenterValidation.lean)
for an earlier failure in the prefix of length `N - 1`. `checker_calls` counts
physical checks, including those in the search.

| Certificate tag | Witness | Meaning | Exit |
| --- | --- | --- | --- |
| `invalidWitness` | `no_refutation` | The physical check failed. | 1 |
| `wrongDepth` | `refutes` | The witness depth differs from `N`. | 1 |
| `nonminimal` | `refutes` | The depth matches, but an earlier prefix already fails. | 1 |
| `accepted` | `refutes` | The depth matches and `N` is the least failing prefix. | 0 |

The exit status follows the certificate. Exit **0** means acceptance and
exit **1** means rejection. Exit **2** gives no verdict. The command reports
usage errors, malformed or out-of-policy input, and execution errors on stderr.

Supply a positive reduced ASCII [proposal](../rational-proposal/Proposal.lean)
`p/q` of at most 65 bytes and a [canonical compact file](../rational-roundtrip/README.md#check-a-supplied-file)
of at most 4096 bytes with exactly one final LF. The [compact limits](../rational-compact/Compact.lean)
allow depths 1 through 64. Each numerator and denominator allows 32 digits
for the proposal and states, or 33 for the step ratio. The command reads
the supplied file without loading any example files.

## Offline setup

Use the [pinned Lean](../../../lean/lean-toolchain) and its
[prebuilt packages](../../../lean/lake-manifest.json). The command looks
in `lean/.lake/packages` by default. For packages elsewhere, set
`LEAN_PACKAGES` to their absolute parent directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
```

From `research/numspec-semantics`, run the [fast tests](test_explain.py)
or include the real controls in one Lean process.

```sh
python3 -B -O rational-diagnosis/test_explain.py
RUN_LEAN=1 python3 -B -O rational-diagnosis/test_explain.py
```

## What Lean proves

For Lean lists of bytes, [`diagnosePair_sound`](Diagnosis.lean) recovers the
canonical inputs and characterizes each tag. `diagnosePair_refutes` proves
refutation for all tags except `invalidWitness`. `diagnosePair_projection`
recovers [`replayPair`](../rational-roundtrip/Roundtrip.lean) exactly,
including `none` and every checker count. Separate [proofs for the two
literal lists](../rational-ambiguity/Distinguish.lean) establish both
diagnoses at `8/23`.

The command checks the generic theorems and uses Lean `#eval` for the
supplied pair. A concrete run trusts the OS and Python to recover argument
and file bytes and transfer them as decimal lists. It also trusts Lean
evaluation and printing, and Python's process handling, transcript checks
and reporting. The command requires successful Lean completion within
180 seconds, empty stderr, 118 ordered axiom reports and one result line.

## Offline replay

With the same package paths, run the full replay or the isolated proofs
from the repository root.

```sh
uv run --offline --no-cache --no-project python3 -B research/numspec-semantics/rational-diagnosis/replay.py
uv run --offline --no-cache --no-project python3 -B -c 'import runpy
d=runpy.run_path("research/numspec-semantics/rational-diagnosis/replay.py")
d["verify"](*d["proof_replay"]())'
```

[Replay](replay.py) extends the [file checks](../rational-files/replay.py)
once and compares 390 ordered axiom reports and 202 evaluations byte for
byte. Isolation checks 122 reports without evaluations. Each command runs
Lean with `-j1 -DwarningAsError=true --stdin`.
