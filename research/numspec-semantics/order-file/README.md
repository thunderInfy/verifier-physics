# Checked Burgers files with radius below one half

For every `Allowed W` (an integer divided by a power of 210) with `W > 2`,
[`NumSpec.Pipeline.order_file`](Family.lean) gives one expression tree and
one certificate for both file layouts. With `P u = max u 0`, the tree means

```text
F(p,q) = (P(p)² + P(−q)²)/2 + (W − 1) P(p) P(−q).
```

For all real u, `F(u,u) = u²/2`. The center checker accepts the positive
radius `1/W`. For every real `c > 0`, the update satisfies `UnderCFL`
exactly when `c ≤ 1/W`. The bytes `Decode.layout flag (t.spell.map Char.toNat)`
decode to `(flag, t)` and run to that certificate. The `true` layout gets
`some false` for its proposed 1/2. The `false` layout gets `none`.

## Proof map

* [`checked_tree`](../four-file/File.lean) at `(1/2, 1/2, 0, W)` gives
  cost W and equality with the [explicit flux](../four-explicit/Explicit.lean)
  everywhere. Its cap and core target are one. The lowering coefficient
  vanishes and the joint flux reduces to the two squared terms.
* [Byte roundtrip](../byte-roundtrip/Roundtrip.lean) and `certified_iff`
  give both runs. [Burgers discovery](../discover/Burgers.lean),
  `Tree.correct` and `underCFL_eval_iff` transfer consistency and sharpness.
* `order_weight` uses numerator `2·210ⁿ + 1` for `W = 2 + 1/210ⁿ`.
  For every ε > 0, `order_weight_close` chooses n with `210ⁿ > 1/ε`,
  giving `2 < W < 2 + ε` and hence `1/(2 + ε) < 1/W < 1/2`.

The two [literal layouts](../decode/Decode.lean) retain the fixed header
`Local Rusanov flux for Burgers`. The proof concerns the expression and
establishes no method identity from that label. It proves existence of
byte lists, with no serializer, resource bound or general JSON guarantee.

## Offline replay

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages under `lean/.lake/packages`, or supply their absolute
library directories in `LEAN_PATH`.

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/order-file/replay.py
```

[replay.py](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` once.
It checks 101 inherited reports, nine exact synthesis evaluations, 141 more
inherited reports and the three new reports in order. It rejects unexpected
output and permits only `propext`, `Classical.choice` and `Quot.sound`.
