# A sharp 115-byte budget for compact certificates

In [OptimalFiles.lean](OptimalFiles.lean), Lean verified
`replayPair_file_budget_isLeast` for the fixed canonical certificate format.
The least uniform certificate budget for decoded local table hits is
**115 bytes including the final LF**. This budget excludes the proposal bytes.

```lean
IsLeast {m : ℕ | ∀ (arg : List ℕ) (c : ℚ) (N k : ℕ),
  unpackProposal arg = some c → localTable c = some (N, k) →
  ∃ file : List ℕ, file.length ≤ m ∧ replayPair arg file = some (c, N, true, k)} 115
```

Every decoded [proposal](../rational-proposal/Proposal.lean) with a
[local table hit](../rational-table/Table.lean) has a certificate of at
most 115 bytes that [`replayPair`](../rational-roundtrip/Roundtrip.lean) accepts
with the table's depth and call count. The first admissible proposal above
`3/7` needs all 115 bytes. The
[compact input policy](../rational-compact/Compact.lean) allows up to
4096 bytes, and the replay accepted two 117-byte files for this proposal.

The table gives the first failing prefix `N` through 64 slots and the
number `k` of calls to `check` on acceptance. It returns `none` for
`c ≤ 8/23`. That cutoff concerns [finite safety](../rational-cap/Cap.lean)
only. The bound applies to Lean lists under this encoding alone. It leaves
runtime and the shortest file for other proposals open.

## One fixed file per depth

[FixedFiles.lean](FixedFiles.lean) chooses a witness by depth alone.
`fixedFile N` returns its [canonical bytes](../rational-canonical/Canonical.lean)
at each of the eleven table depths and `[]` elsewhere. The file uses
113 bytes at depth 4, 114 at depths 6 and 9, and 115 at depths 12, 16,
28, 29, 35, 48, 55 and 62. The [exporter](../rational-formatter/README.md)
can choose a different witness for the same proposal.

A proposal spells a positive reduced fraction `a/b` in decimal ASCII
without leading zeros or a final LF. Both fields must be below `10^32`.
For each strict lower cut `p/q`, the construction supplies a fraction
`P/B` with `qP − pB = 1`. If `p/q < a/b < P/B`, both coefficients in
this determinant identity are positive integers.

```text
(a, b) = (qa − pb) (P, B) + (Pb − Ba) (p, q)
```

Then `a ≥ P + p` and `b ≥ B + q`. At least one sum reaches `10^32`,
so every decoded proposal above the cut satisfies `c ≥ P/B`.
Each row checks its witness at `P/B`, including depth, field limits and
file length. Increasing the bound widens both boxes in [`check`](../Checker.lean)
while preserving the order and strict drop. The
[file criterion](../rational-table-replay/TableReplay.lean) supplies
least failure and the accepted count.

Thus `replayPair_fixedFile_bound` gives the size and accepted result for
every decoded hit. By `replayPair_fixedFile_table_iff`, decoding and that
table row are also necessary for the exact result. For example, `1/2`
selects depth 12 with 31 calls. At `3/7` the same file fails the box
check after one call and the table selects depth 16.

## Why 114 bytes cannot suffice

The first admissible proposal above `3/7` is `firstAboveThreeSevenths`.
Its 65 argument bytes spell

```text
42857142857142857142857142857140/99999999999999999999999999999993
```

Write this as `c = P/B`. Here `7P − 3B = 1` and `B + 7 = 10^32`, so
the same determinant argument gives firstness. The table returns
`some (12, 31)`. The file criterion and [decoder](../rational-unpack/Unpack.lean)
force any accepted file to equal `certificateBytes 12 w` for a checked
witness of [depth 12](../rational-certificate/Certificate.lean).

### Six possible speed pairs

Write the positive step as `r`. By [flux monotonicity](../rational-strict/Strict.lean),
increasing the two outer coordinates first cannot decrease the update.
The center change from `p` to `q` must therefore give a strict drop.
By the [center identity](../rational-three/Three.lean), at least one
neighbor `z` gives the following inequality. Order the two speeds
`max |p| |z|` and `max |q| |z|` as `s ≤ t`, and put `h = q − p`.

```text
h < r (t h + (t − s) e),    t − s ≤ h,    e ≤ 2s
```

Here `e = p − z` if the speed at `p` is smaller, and `e = z − q` in the
reverse orientation. Since the box gives `rt ≤ c ≤ 1/2`, the correction
`(t − s)e` must exceed `th`. Hence `s < t` and `t < e ≤ 2s`.
Depth 12 allows just four magnitudes, so the six increasing pairs are
`(0, 1/3)`, `(0, 1/2)`, `(0, 1)`, `(1/3, 1/2)`, `(1/3, 1)` and `(1/2, 1)`.
Only `(1/3, 1/2)` satisfies `t < 2s`.

The inequality gives `1 < r(t + 2s)`, and the box gives `rt ≤ c`.
Together these force `6/7 < r ≤ 2c`. Also `e > s` forces either `z < 0`
or `q < 0` in the upper triple. Coordinatewise order then forces a
negative entry in the lower triple too.

### Counting digits and signs

For the reduced step `r = n/d`, the positive integer `7n − 6d` is at
least one. Using `nB ≤ 2Pd` and `7P − 3B = 1` gives

```text
B ≤ B(7n − 6d) ≤ 2d
```

Thus `d ≥ B/2` and `n > 6d/7`, so both are at least `10^31`.
In `firstAboveThreeSevenths_step_digits` each field needs at least 32
digits. The step `[n,d]` costs at least 67 bytes. Each triple needs
three fractions of at least five bytes each, one minus sign, two brackets
and two commas, for at least 20 bytes. The depth `12`, outer brackets,
three commas and final LF add eight. This gives `8 + 67 + 20 + 20 = 115`
in `replayPair_firstAboveThreeSevenths_lower`.

For this proposal, the replay returned these results after
`.map Prod.snd` removed the decoded proposal from the output.

| File | Bytes | Observed result |
| --- | ---: | --- |
| `fixedFile 12` | 115 | `some (12, true, 31)` |
| Same step with triples `(-1/3, 1/3, -1/3)` and `(-1/3, 1/2, -1/3)` | 117 | `some (12, true, 31)` |
| Original triples with step `(6D + 1)/(7D)` for `D = 2·10^32 + 4` | 117 | `some (12, true, 31)` |
| `(fixedFile 12).dropLast` | 114 | `none` |

The reflected triples add two minus signs. The longer step has two
33-digit fields after reduction. Removing the LF breaks canonical decoding.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [prebuilt packages](../../../lean/lake-manifest.json)
for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-fixed-files/replay.py
```

[Replay](replay.py) appends both sources and their checks to the
[table replay](../rational-table-replay/replay.py) in one module so
the proofs can use private declarations. It runs one
`lean -j1 -DwarningAsError=true --stdin` process with a 600-second
timeout. In the offline run, Lean checked 62 kernel examples and exited
with status zero, empty stderr and exactly 44066 bytes on stdout matching
the expected output for 427 ordered axiom reports and 225 evaluations.
