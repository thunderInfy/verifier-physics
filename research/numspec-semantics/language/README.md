# Supported flux syntax and Burgers consistency

All results are in `NumSpec.Language`. For a flux `f`, `Resolved f` means that
`Sectors.coefficients` returns a rational pair for each of the 16 choices of
orientation, two signs, and magnitude order. This property says nothing about
the signs or bounds of the coefficients. These proofs do not compute a CFL radius.

## Two rational samples

[Consistency.lean](Consistency.lean) proves `Resolved.consistency_iff`. For
**any resolved flux**, the following conditions are equivalent.

* Both rational evaluations at `(1, 1)` and `(-1, -1)` equal `1/2`.
* For every real `x`, the numerical flux satisfies `F(x, x) = x² / 2`.

On a same-sign cone the diagonal has axis weight zero. By
`Rays.quadratic_sound`, only the squared diagonal weight contributes.
`Resolved.diagonal` uses weights `(0, r)` and `(0, 1)` and `eval_cast` to obtain
`F(rs, rs) = r² F(s, s)` for each sign `s` and real `r ≥ 0`, with a rational
sample on the right. Taking `r = |x|` includes the origin. The converse
specializes the real identity and casts back to rationals.

## A sufficient grammar

[Grammar.lean](Grammar.lean) gives inductive predicates on the existing
`Flux` syntax. Here `Z` abbreviates the exact tree `.sub .L .L`, negation
means `.scale (-1)`, and `k` ranges over rationals.

| Predicate | Constructors in mathematical notation |
| --- | --- |
| `Atom` (A, B) | L, R, Z, −A, abs(A), max(A, B) |
| `Linear` (U, V) | A, max(A − B, Z), U + V, U − V, kU |
| `Quadratic` (P, Q) | UV, U², P + Q, P − Q, kP |

`generator_lines` places both input lines in the coordinatewise chain
`(-1,-1) ≤ (0,-1) ≤ (0,0) ≤ (0,1) ≤ (1,1)`.
`Atom.lines` preserves this chain under each atom constructor, also when
the inputs are exchanged. Thus a difference of atoms has both coordinates
nonnegative or both nonpositive. Its maximum with zero always resolves.
`Linear.lines` and `Quadratic.forms` lift this argument through the arithmetic
constructors. `Quadratic.resolved` applies it in both orientations.
This grammar is sufficient and makes no claim of completeness.

## Examples and limits

[Examples.lean](Examples.lean) proves `localFlux_mem` and `challenge_mem` for
`Paper.localFlux` and `Center.Challenge.flux`. In the latter, the final
positive part uses `Linear.posSub` with atoms L and max(R, Z).
`localFlux_consistent` and `challenge_consistent` apply the two-sample theorem
to these membership proofs.

* `signedSquare` is L|L|/2. It belongs to the grammar and gives 1/2 at
  the positive sample but −1/2 at the negative sample.
* `crossing` is |L − 2R|². On L ≥ R ≥ 0 the difference takes values 1 and
  −1 on the two generators. Its absolute value switches inside the cone.
  `crossing_unresolved` proves that the evaluator fails on this syntax
  even though squaring removes the absolute value mathematically.

## Focused replay

From the repository root with the pinned dependencies already built, run

```sh
python3 -B research/numspec-semantics/language/replay.py
```

The script uses `lean/.lake/packages/*/.lake/build/lib/lean` by default.
Set `LEAN_PATH` to a path-separated list of absolute library directories
to override it. The script concatenates the sources through the existing
challenge and these proofs on stdin, runs Lean from `lean/` with `-j1` and
warnings as errors, and checks the axiom reports. Only `propext`,
`Classical.choice`, and `Quot.sound` are allowed.
