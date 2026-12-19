# Compact Rusanov round trip

[`replayPair`](Roundtrip.lean) decodes the [proposal](../rational-proposal/Proposal.lean)
from the argument and runs [compact verification](../rational-compact/Compact.lean)
on the supplied file. It never searches for or generates a certificate.
Malformed or out-of-policy inputs give `none`. A well-formed pair returns
`some (c, N, ok, calls)`, preserving the checker count even when `ok` is false.

`replayPair_iff` gives both exact byte spellings, all input bounds and the
`checkFirstCenter` result. Positivity is a separate condition because
`proposalBytes` uses the numerator magnitude. From a true return alone,
`replayPair_sound` recovers the argument spelling, refutes the local flux
claim and proves that `N` is the least failing prefix.

For every argument and rational `c`, `replayPair_exists_iff` and
`replayPair_roundtrip_iff` equate three conditions.

- Some file is accepted with returned value `c`.
- The argument decodes to `some c` and `8/23 < c`.
- The [Lean formatter](../rational-formatter/Formatter.lean) output `exportCodes c` is accepted with returned value `c`.

`replayPair_exportCodes` uses [producer fit](../rational-fit/Fit.lean) and
the [byte budget](../rational-byte-budget/ByteBudget.lean) to recover the
producer's prefix and witness from its output with the exact checker count.
Other accepted files may use different witnesses.

For `[49, 47, 50]` and [half.json](../rational-check/half.json), the kernel
proof gives `some (1/2, 12, true, 31)` and derives refutation and minimality.
The proofs cover Lean lists of naturals. They trust external I/O, including
argument encoding, Python's transfer of fixture bytes and writing the
exporter's final LF.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory of
the [pinned prebuilt packages](../../../lean/lake-manifest.json) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-roundtrip/replay.py
```

[Replay](replay.py) combines the compact and formatter transcripts once,
including the [exporter's](../rational-export/export.py) `LEAN_FORMAT`,
then adds the proposal and pair checks. It runs the [pinned Lean](../../../lean/lean-toolchain)
with `-j1 -DwarningAsError=true --stdin` and checks 62 kernel examples,
343 ordered axiom reports and 178 evaluations. Controls include a proposal
with LF, `2/4`, a missing file LF, a false decision at `1/3`, acceptance at
`15/43` and rejection of depth 80 at `8/23`.
