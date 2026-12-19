# Two Rusanov files and one accepted result

For the raw proposal `1/2` (bytes `[49, 47, 50]`), [Files.lean](Files.lean)
connects the two literal decisions to the [exporter](../rational-formatter/Formatter.lean).

| Input | Depth | Accepted | Checker calls |
| --- | ---: | --- | ---: |
| [half.json](../rational-check/half.json) | 12 | yes | 31 |
| [late.json](../rational-roundtrip/late.json) | 24 | no | 14 |
| `exportCodes (1/2)` | 12 | yes | 31 |

[Witness depth](../rational-certificate/Certificate.lean) is the first prefix
containing all six states. Changing only the step ratio from `1` to `9/10`
keeps depth 12 and stays inside the physical check's interval `6/7 < r ≤ 1`.
Both files pass. [Doubling the original states and halving the ratio](../rational-rescaling/Rescaling.lean)
preserves the CFL products and doubles the positive drop. But `1/3` becomes
`2/3`, which first appears at depth 24. The checker finds an earlier failure
and rejects the file.

`lateFile_reject_bounds` identifies the decoded witness from the canonical
bytes. Its physical check and depth pass, so [rejection](../rational-rejection/Rejection.lean)
requires more than one call. The 12 distinct states in `levels 23` give an
independent [upper bound](../rational-replay-bound/ReplayBound.lean) of
`1 + 12 * 11 = 133`. The separate kernel proof of 13 predecessor calls
gives 14 including the supplied witness.

`halfFile_export_exact` transfers the accepted tuple to the export.
`lateFile_earlier_unique_export` combines the exact rejection with the
[strictly earlier export and uniqueness proofs](../rational-outcomes/Outcomes.lean).
For a fixed proposal, all accepted files agree on the proposal, depth and
call count. Their witnesses and bytes can differ.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [prebuilt packages](../../../lean/lake-manifest.json) for
the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-files/replay.py
```

[Replay](replay.py) checks both [round-trip](../rational-roundtrip/replay.py)
prefixes and runs Lean once with `-j1 -DwarningAsError=true --stdin`.
It retains 62 kernel examples and checks 382 ordered axiom reports and
196 evaluations. The proofs concern Lean lists and checker calls.
External I/O and Python's transfer of fixture bytes are trusted.
Evaluations are regression checks and call counts do not measure runtime.
