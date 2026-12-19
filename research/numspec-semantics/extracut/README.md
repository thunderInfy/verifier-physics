# Sharp CFL one with an extra shock comparison

`NumSpec.ExtraCut.f` is a radius-one Burgers flux in the expression language of
[`Checker.lean`](../Checker.lean). Write `X = max(p, 0)`, `Y = max(-q, 0)`,
`m = min(X, Y)` and `M = max(X, Y)`. The expression uses `X + Y - M` for `m`.
The theorems `eval_f` and `consistent` give

```text
F(p,q) = G(X,Y) = M²/2 + max(2m - M, 0)²/4
F(p,p) = p²/2.
```

## Why the cones matter

The axes and diagonals divide the plane into eight cones. In the shock
quadrant `p ≥ 0 ≥ q`, the comparison `2m = M` adds the rays `p = -2q` and
`-q = 2p`. On just the cone `p ≥ -q ≥ 0`, the values at `(1,0)`, `(2,-1)`
and `(3,-1)` are `1/2`, `2` and `9/2`. These force a homogeneous quadratic
`A p² + B p q + C q²` to be `p²/2`, but `F(1,-1) = 3/4` (`no_quadratic`).

In the family `(M² + θm²)/2`, θ = 0 gives Godunov and θ = 1 gives
Engquist–Osher. The point `(2,-1)` forces θ = 0 while `(1,-1)` forces
θ = 1/2 (`no_theta`). Thus consistency and sharp CFL one alone do not
force membership in that family. The proof uses no classification theorem.

## Sharp bound

For `0 ≤ a ≤ b` and `y ≥ 0`, `secant` bounds `G(b,y) - G(a,y)` between zero
and `(b² - a²)/2`. The proof splits at `y` and uses that taking a positive
part cannot increase the distance between two inputs. Symmetry gives the
other coordinate. Increasing either outer state can only increase the
update. For centers `b ≤ b'` in `[-s,s]`, the outgoing and incoming flux
changes cost at most `s` times the changes in the positive and negative
parts, respectively. Those two distances sum to `b' - b`.

With `s = c/λ`, this proves `monotone` for `c ≤ 1`. For every `c > 1` and
`λ > 0`, `failure` uses the ordered in-box triples `(0,1/λ,0)` and
`(0,c/λ,0)`. The second update minus the first is `-(c-1)²/(2λ)`.
Together they give `sharp`, the equivalence `MonotoneUnderCFL f c ↔ c ≤ 1`.
For negative `c` the boxes are empty.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/extracut/replay.py
```

The script honors `LEAN_PATH` and otherwise uses library directories under
`lean/.lake/packages`. It checks the original checker and `ExtraCut.lean` in
one module with `lean -j1 -DwarningAsError=true --stdin` from `lean/`.
It requires the exact axiom reports for the checker and all eight results
above, allowing only `propext`, `Classical.choice` and `Quot.sound`.
