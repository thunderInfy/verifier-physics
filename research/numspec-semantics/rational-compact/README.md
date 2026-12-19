# First-prefix verification from compact bytes

[`replayCompact`](Compact.lean) takes a proposed rational bound `c` and a list of
byte values. It rejects inputs over 4096 entries before
[decoding](../rational-unpack/Unpack.lean). The bytes must reproduce the
[compact spelling](../rational-canonical/Canonical.lean) exactly, including LF.

Before any levels search, the verifier requires `1 ≤ N ≤ 64` and `0 < c`.
As in [the file checker](../rational-check/check.py), the reduced numerator
magnitude and denominator must each be below `10^32` for the proposal and
all six states, and below `10^33` for the step ratio. Spelling or policy
failures return `none`. Otherwise one call to
[`checkFirstCenter`](../rational-center-validation/CenterValidation.lean)
gives `some (N, decision, calls)`. A canonical zero step gives `false` with
one checker call. The count measures checker calls only.

`replayCompact_iff` characterizes both decisions and the count by byte
equality and the guards. `replayCompact_sound` proves that acceptance refutes
the real claim and that `N` is the least failing prefix. For proposals within
the component limits, `replayCompact_exists_iff` proves that some file passes
exactly when `8/23 < c`. Its reverse direction uses the
[producer fit](../rational-fit/Fit.lean) and [byte bound](../rational-byte-budget/ByteBudget.lean).
The stronger producer state bounds apply only in that construction.

For [half.json](../rational-check/half.json) at `1/2`, Lean proves
`some (12, true, 31)` and derives refutation and minimality from that result.
The proof trusts Python to read the disk bytes and pass them faithfully as
a Lean literal. It covers only the compact encoding.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory of
the [pinned prebuilt packages](../../../lean/lake-manifest.json) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-compact/replay.py
```

[Replay](replay.py) extends the [byte budget transcript](../rational-byte-budget/replay.py)
with the [decoder checks](../rational-unpack/replay.py) and compact checks.
It verifies 62 kernel examples and the exact ordered output of 312 axiom
reports and 143 evaluations. Controls include missing LF, an unreduced pair,
a wrong proposal, depth `10^1000` and a `15/43` round trip.
