# Sharp local Rusanov update drop

For rational `1/3 ≤ c ≤ 1` and `r > 0`, take any componentwise ordered
rational triples `u ≤ v` with `r |t| ≤ c` for each of their six states.
Write `H(u)` for the [exact update](../Checker.lean) with
`Paper.localFlux` and step ratio `r`. In `NumSpec.Edge`,
[local_drop_bound](DropEnvelope.lean) proves

```text
8 r (H(u) − H(v)) ≤ (3c − 1)².
```

`local_drop_attained` proves the guards and equality for every such
`c` at `r = 1`. Choose `x = (c + 1)/4`, `u = (−x, x, −x)` and
`v = (−x, c, −x)`. The drop is `(c − x)(c + 2x − 1)`, which equals
`(3c − 1)²/8`. At `c = 1/3` the triples coincide and the maximum is zero.

## Why the bound is sharp

[Outer flux monotonicity](../rational-strict/Strict.lean) lets us
replace the neighbors of `v` by those of `u`. This can only decrease
`H(v)`. With centers `p ≤ q` and a fixed neighbor `z`, write

```text
s(t) = max(|t|, |z|)
g(t) = s(t) (t − z)
d = q − p.
```

By [center_change](../rational-three/Three.lean), the resulting drop
is the average of `r (g(q) − g(p)) − d` over the two neighbors.

Order the centers by speed, calling the slower endpoint `x` and the
faster one `y`, with ties allowed. Set `S = s(x)`, `T = s(y)` and
`D = T − S`. The speed is 1-Lipschitz, so `0 ≤ D ≤ d`. Factoring
out the faster speed gives `g(y) − g(x) = T (y − x) + D (x − z)`.
Since `|x − z| ≤ 2S`, either orientation satisfies

```text
r |g(q) − g(p)| − d ≤ (rT − 1) d + 2r S D
                     ≤ (3c − 1) D − 2r D².
```

The second step uses `rT ≤ c ≤ 1` and `S = T − D`. After multiplying
the quadratic by `8r`, its gap from the bound is exactly
`(4rD − (3c − 1))²`. The attaining pair makes that square vanish
on both sides.

## Compact witnesses at the height proposal

[compact_heightProposal_drop](DropEnvelope.lean) applies to every witness
`w` whose two triples satisfy [CompactStates](../rational-compact/Compact.lean)
and whose physical `check` succeeds for the local flux at
[`heightProposal`](../rational-probe-height/ProbeHeight.lean).
It proves `2^107 (H(w.u) − H(w.v)) < 1` at `r = w.lam`.
There is no field limit on the ratio, depth requirement or rounding model.

Each reduced numerator has magnitude at most
[`M = 10^32 − 1`](../rational-refutation/Refutation.lean) and each
denominator is at least one. If `r M ≤ 1/3`, both triples still fit
at `1/3`, with order and strict drop unchanged. The same check would
succeed there, contradicting [sound](../Checker.lean) and
[local_holds_iff](../rational-gap/Gap.lean). Hence `r M > 1/3`.
Writing `c = heightProposal` gives `3c − 1 = 1/(M − 1)`, so

```text
0 < H(w.u) − H(w.v) ≤ (3c − 1)² / (8r)
                     < 3M / (8 (M − 1)²) < 2^(−107).
```

The kernel checks the last numerical comparison. This absolute bound
alone does not determine whether rounding the two outputs preserves
their strict order.

## Offline replay

From the repository root use the [pinned toolchain](../../../lean/lean-toolchain)
and point `LEAN_PACKAGES` at the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-drop-envelope/replay.py
```

The [driver](replay.py) uses the [output family replay](../rational-output-family/replay.py)
once as the exact prefix of both the Lean module and expected transcript.
It checks counts and duplicate commands for the prefix (569 axiom reports
and 372 evaluations), the extension (6 and 10) and the combined module
(575 and 382). All six new theorems, including the three private helpers,
report only `propext`, `Classical.choice` and `Quot.sound`. The inherited
verifier requires successful exit, empty stderr and exact stdout from
`lean -j1 -DwarningAsError=true --stdin`.

Independent Python `Fraction` controls compute both interface fluxes
directly and compare the two outputs, guards, drop and checker result
with Lean. They cover equality at `1/3`, the height proposal, `1/2` and
`1`, both speed orientations, moving outer states and a constant speed
step. A compact example uses `x = M − 1`, `y = M` and
`r = (heightProposal − 1/(20M))/M`. Its reduced ratio denominator
exceeds the 33-digit limit. The controls supply no proof premises.
