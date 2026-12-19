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

## Check a supplied file

Run [check.py](check.py) from `research/numspec-semantics` with the
[pinned Lean](../../../lean/lean-toolchain) and prebuilt packages. Set
`LEAN_PATH` as [below](#offline-replay) if the packages are outside
`lean/.lake/packages`.

```sh
python3 -B rational-roundtrip/check.py 1/2 rational-check/half.json
```

```text
accepted c=1/2 N=12 checker_calls=31
```

Supply the proposal separately as a positive reduced ASCII fraction `p/q`
without signs, leading zeros or a final LF. The compact file spells
`[N,lam,u,v]` in ASCII with **exactly one final LF** and no other whitespace.
Write the step ratio `lam` and each of the three states in each triple as
a reduced `[numerator,denominator]` with positive denominator, no leading
zeros and zero written as `[0,1]`. Each component has at most 32 digits
for proposals and states, or 33 for `lam`. The
[older checker](../rational-check/README.md) still accepts JSON whitespace.

Acceptance (exit 0) refutes monotonicity for the local Rusanov flux and
confirms the least failing prefix `N` in 1 through 64. Rejection (exit 1)
can occur even for a valid counterexample. For example, try
[late.json](late.json) at the same proposal.

```sh
python3 -B rational-roundtrip/check.py 1/2 rational-roundtrip/late.json
```

```text
rejected c=1/2 N=24 checker_calls=14
```

Compared with [half.json](../rational-check/half.json), `late.json` doubles
each state and halves the step ratio. This preserves the order and the CFL
bound. The updates are `H(u) = -1/6` and `H(v) = -2/9`, a drop of `1/18`.
The witness has depth 24, but the first failure was at 12. The checker
spends one call on the supplied witness and 13 more finding an earlier
failure. The [two-file proof](../rational-files/README.md) connects this
rejection to the earlier export. Every accepted file for `1/2` returns
`some (1/2, 12, true, 31)`, even when the witness bytes differ.

A rejection after one call can indicate an incorrect depth or a failed
witness check. Declaring depth 23 in `late.json` gives the first case.
Setting the step ratio to zero gives the second. Rejection alone never
establishes monotonicity. The [diagnostic command](../rational-diagnosis/README.md)
distinguishes these cases and reports whether the witness refutes the claim.

Exit 2 gives no verdict and distinguishes invalid input from a replay error
on stderr. Within the proposal limits,
some compact file succeeds exactly when `c > 8/23` under the
[64-slot cap](../rational-cap/README.md). The [sharp bound on real states](../README.md)
is **1/3**.

The kernel checks the generic implication `replayPair_sound`. For a supplied
pair, the command trusts the OS and Python to recover POSIX argument bytes
with `os.fsencode`, read the file in binary mode, enforce the 65-byte and
4096-byte limits and send both lists as decimal literals to the pinned Lean
process. Lean handles both decoders. The concrete verdict relies on Lean's
`#eval` and printing, plus Python's process handling, transcript checks
and reporting. The command requires all 114 ordered axiom reports, one
result line, empty stderr and successful completion within 180 seconds.
Python compares the returned fraction to the argument byte for byte.
For `d` distinct states in the preceding prefix, the checker makes at most
`1 + d * (d - 1)` calls and must reach that count on acceptance.

Run the [fast tests](test_check.py) with
`python3 -B -O rational-roundtrip/test_check.py`. Set `RUN_LEAN=1` to include
the real controls in one Lean process.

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
