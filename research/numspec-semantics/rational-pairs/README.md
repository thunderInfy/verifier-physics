# One neighbor pair per suffix

[Pairs.lean](Pairs.lean) extends [rational search](../rational-search/README.md)
with a reduction for arbitrary scores `L R : ℚ → ℚ`. In one right-to-left scan,
`bestPairs` keeps the first maximizer of each score for every nonempty suffix.
The two choices can differ. Each step reuses the tail result and compares
the new entry with its two head choices, if present.

`bestPairs_length` gives one pair per input entry and `bestPairs_mem` puts
both coordinates in the input. By `bestPairs_head`, the first pair maximizes
both scores independently on any nonempty list, regardless of order.

For `bestPairs_cover`, order the input by nonincreasing absolute value.
If both neighbors occur in the tail, apply induction there. Otherwise one
neighbor equals the head, so every entry has magnitude at most the larger
neighbor magnitude. The first pair therefore preserves or improves both
scores without increasing that bound. Equal magnitudes and duplicates are
allowed. This reduction leaves the CFL algebra and bit costs open.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the [pinned](../../../lean/lean-toolchain) prebuilt packages, separated
by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-pairs/replay.py
```

[replay.py](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` and
checks exactly 13 inherited axiom reports followed by five new ones in
source order. The definition and length proof use no axioms. Membership
uses only `propext`. The head and coverage proofs use `propext`,
`Classical.choice` and `Quot.sound`. Kernel examples check distinct
maximizing entries, ties, duplicates and the empty list.
