# Exact Burgers feasibility for translated character lists

For a prescribed CFL number `c > 0`, [Raw.lean](Raw.lean) characterizes when
there exist `raw : List Char` and `f : Flux` with `translate raw = some f`,
`MonotoneUnderCFL f c` and the following real evaluations for `F p q = eval p q f`.

```text
F(u, u) = u²/2 for every u
F(1, 0) = x    F(0, −1) = y    F(−1, 1) = w    F(1, −1) = k
```

The exact condition is `Optimal.Feasible x y w k ∧ Optimal.cost x y w k ≤ 1 / c`.
Feasibility requires all four values in ℤ[1/210], x and y at least 1/2,
w at most zero and k at least max(x,y). The [tree theorem](../text-optimal/README.md)
gives the cost formula. For feasible data, one translation attains the positive
radius 1/cost at every scale t > 0. Scaling the four input pairs by t scales
their prescribed outputs by t². At each t the comparison includes all consistent
real fluxes matching the data at that scale alone.

## Theorem map

All names are relative to `NumSpec.Text`.

| Theorem | Guarantee |
| --- | --- |
| `parse_complete` | Every expression tree t satisfies `parse t.spell = some t`. |
| `parse_iff` | `parse raw = some t ↔ t.spell = raw`. |
| `spell_injective` | Equal spellings imply equal expression trees, including parentheses. |
| `translate_spell` | `translate t.spell = some t.compile`. |
| `Raw.exists_iff` | The exact unit criterion above holds for each positive c. |
| `Raw.radius_isGreatest` | One raw list and its translation attain the real optimum at all positive scales. |

## Proof

[Complete.lean](Complete.lean) needs only [Checker](../Checker.lean),
[Grammar](../text/Grammar.lean) and [Parser](../text/Parser.lean), in that order.
Induction on expression fuel proves that when the spelling is shorter than the
fuel, the reader returns its tree and leaves a suffix beginning with a comma
or closing parenthesis, or the empty suffix, intact. This lets the atom proof
read both arguments of `max` with the smaller reader. A power can also stop
before any binary operator, and a term can stop before `+` or `-`.

For a chain, reading a prefix reduces to the parser's tail call with that
prefix tree as accumulator and more fuel than the length of the remaining
suffix. Apply this result recursively to the shorter left spelling with the
next operator and operand prepended to the suffix. Consuming the operator
spends one unit of fuel and removes at least one character, preserving the
strict bound. Division uses a finite check that character conversion recovers
the digit. With an empty suffix the expression reader therefore finishes
with the original tree. The existing `parse_spell` gives the converse.

For sufficiency and optimality, spell the witnesses from
[Optimal](../text-optimal/Optimal.lean). Use `translate_spell` to get the
compiled flux, `Tree.correct` to identify its real evaluation with the tree
meaning and `Rigidity.underCFL_eval_iff` for monotonicity. Necessity follows
from `Optimal.translated_necessary`.

These are existence results for the stated character grammar. They give no
guarantee about file decoding, checker acceptance, efficiency or syntactic
agreement with another synthesizer.

## Focused offline replay

From the repository root, set `LEAN_PATH` to absolute library directories
for the pinned toolchain, or use prebuilt dependencies in `lean/.lake/packages`.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/text-complete/replay.py
```

The [driver](replay.py) extends the [optimal tree replay](../text-optimal/replay.py)
in a single module. It runs `lean -j1 -DwarningAsError=true --stdin` with the
repository toolchain and checks for exactly 101 inherited axiom reports followed
by the six above in order. It rejects extra output and axioms outside
`propext`, `Classical.choice` and `Quot.sound`.
