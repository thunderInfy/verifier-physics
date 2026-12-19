# Checked digit-division spellings

For a successful `Synthesis.synthesize A B C W = some (f, d)`, the four
rational inputs lie in ℤ[1/210] exactly when a single grammar tree `t`
meets all three conditions in [`Synthesis.checked_spelling_iff`](Spelling.lean).

1. Translating `t.spell` returns `t.compile`.
2. The compiled flux agrees with `f` at every real pair.
3. Burgers discovery accepts the compiled flux with a certificate of
   radius `d.radius` that passes `Center.certify`.

## Proof map

* `Spelling.represent` handles literal-free fluxes with allowed scale
  factors. For a factor z/210ⁿ, integer copies start at `t - t` and
  negative multiples subtract from that same zero. This preserves both
  linear and quadratic analysis, including failure even for a zero factor.
  Each division by 210 uses the grammar's /2/3/5/7 chain.
* `Preserves` gives equality of the sector polynomials and coefficients.
  Resolution and diagonal consistency transfer discovery acceptance.
  Sharpness for the two equal real flux functions gives both radius bounds.
* `Synthesis.candidate_spellable` checks the coefficients in every branch.
  The [parser theorem](../text-complete/Complete.lean) recovers the tree
  from its spelling. Necessity follows from [`tree_iff`](../four-guide/Link.lean).

The witness is a tree with a character-list spelling. The result makes no
claim about byte encodings, identical flux syntax, identical certificate
rays, expression size or execution time.

## Offline replay

From the repository root, use the pinned toolchain with prebuilt libraries
under `lean/.lake/packages` or absolute library directories in `LEAN_PATH`.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/checked-spelling/replay.py
```

The [driver](replay.py) checks the 208 guide reports, six additional
translation and feasibility reports, seven new theorem reports and nine
synthesis evaluations in one module. It permits only `propext`,
`Classical.choice` and `Quot.sound`.
