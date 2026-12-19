# Search-free compact Rusanov acceptance

[TableReplay.lean](TableReplay.lean) characterizes the existing
[raw replay](../rational-roundtrip/Roundtrip.lean) using the
[finite table](../rational-table/Table.lean).

* `replayPair_table_iff` says that some file returns `(c, N, true, k)` exactly
  when the raw argument decodes to `c` and the table returns `(N, k)`.
  By `replayPair_export_table_iff` the same test works for `exportCodes c`.
* `replayPair_file_table_iff` also checks the supplied file. It must fit
  4096 bytes, decode at depth `N`, meet the [compact limits](../rational-compact/Compact.lean)
  and pass `check` with [witness depth](../rational-certificate/Certificate.lean)
  exactly `N`. The table supplies least failure without a predecessor search.
  [Different witnesses](../rational-outcomes/Outcomes.lean) can pass.
  For `1/2` the table gives `(12, 31)`, while [late.json](../rational-roundtrip/late.json)
  claims depth 24 and is rejected.

The cutoff `8/23` concerns [finite safety through 64 slots](../rational-cap/Cap.lean)
only. On acceptance the original [checkFirstCenter](../rational-center-validation/CenterValidation.lean)
makes at most **1191** calls to `check`. The raw export for `15/43` attains
this maximum at depth 62. The kernel proof uses the argument digits and
table lookup without evaluating the exporter. No bound on rejection costs
or runtime is claimed.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [prebuilt packages](../../../lean/lake-manifest.json)
for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-table-replay/replay.py
```

[Replay](replay.py) extends the [table replay](../rational-table/replay.py)
once and runs `lean -j1 -DwarningAsError=true --stdin`. It retains 62 kernel
examples and checks 417 ordered axiom reports and 214 evaluations, including
both file comparisons above. The proofs concern Lean lists. Reading fixture
bytes in Python is trusted.
