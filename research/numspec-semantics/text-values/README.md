# Four unit observations with digit division

In [Values.lean](Values.lean), `NumSpec.Text.Values.four_iff` gives the exact
range of real values at `(1,0), (0,-1), (-1,1), (1,-1)`, in that order.
One `Text.Tree .expr` attains `(x,y,w,k)` and satisfies
`Tree.meaning u u t = u^2/2` for **every real** `u` iff each value belongs
to ℤ[1/210]. Here `Allowed a` means `a * 210^n = z` for some natural
`n` and integer `z`. For example, `(1/2, -1/9, 0, 7/8)` is attainable.

## Proof and scope

All theorem names below are in `NumSpec.Text.Values`.

- `meaning_allowed` proves closure for every grammar category on allowed
  inputs. Each divisor from 1 through 9 divides `210^3`.
- `scale_exists` builds multiplication by any allowed coefficient using
  repeated addition, subtraction from `uL-uL` and chains of `/2/3/5/7`.
  With `P(a) = max(a,0)` and `s = p+q`, the functions
  `P(s), P(-s), P(q), P(p)-P(s)` evaluate to the four coordinate vectors
  on the observations. The construction adds their linear combination
  with coefficients `x, y, -(w+1/2)/2, (k+1/2)/2`, multiplied by `p-q`,
  to `p*q/2`. The correction vanishes on the diagonal.
- `translated_allowed` uses `Text.sound` to give necessity for every
  successful raw translation, even without consistency.
  `not_allowed_seventeen_elevenths` uses `210 ≡ 1` modulo 11.
  `translated_fourth_ne` rules out a fourth value of `17/11` alone.
- `flux_example` proves that the internal `Flux` expression
  `p*q/2 + (45/44)*(p-q)` is consistent and reaches `17/11` at `(1,-1)`
  using rational `.scale`.

Sufficiency concerns grammar trees only. No claim is made that the parser
accepts every `Tree.spell`. Consistency and interpolation give no
monotonicity or solver acceptance guarantee.

## Replay

From the repository root, use prebuilt dependencies under
`lean/.lake/packages` or set `LEAN_PATH` to absolute library directories.

```bash
uv run --offline --no-project --no-cache python -B research/numspec-semantics/text-values/replay.py
```

The driver runs the pinned Lean once on Checker, Grammar, Parser and Values
with warnings as errors. It checks all six inherited and seven new axiom
reports exactly once, permitting only `propext`, `Classical.choice` and
`Quot.sound`.
