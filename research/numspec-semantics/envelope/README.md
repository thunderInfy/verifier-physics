# Shock flux envelopes with a prescribed diagonal

In shock coordinates `G(x,y) = F(x,-y)`, take `x,y ≥ 0` and `0 ≤ θ ≤ 1`.
`NumSpec.Envelope.Admissible θ G` requires three properties.

- `Slots` bounds the increase from `a` to `b` in either coordinate by
  `0` and `max(b,y)(b-a)` for `0 ≤ a ≤ b` and fixed other coordinate `y ≥ 0`.
- `Axes` fixes `G(t,0) = G(0,t) = t²/2` for `t ≥ 0`.
- `Diagonal` fixes `G(t,t) = (1+θ)t²/2` for `t ≥ 0`.

With `M = max(x,y)` and `m = min(x,y)`, `extrema` gives the least and
greatest possible values at every point.

```text
L θ x y = max(M²/2, xy - (1-θ)M²/2)
U θ x y = (M² + θm²)/2
```

`L_admissible` and `U_admissible` show that each function attains its
respective bound throughout the quadrant. The comparison `bounds` assumes
no symmetry, homogeneity or polynomial form. The module leaves the
connection to a CFL condition on the numerical update to separate work.

The axes and slot monotonicity give `M²/2 ≤ G(x,y)` (`axis_bound`). Moving
the smaller coordinate to `M` costs at most `M(M-m)`, giving the other
lower bound. For the upper bound, fix the smaller coordinate and put
`g(t) = G(t,m) - t²/2`, transposing the arguments if needed. On each
subinterval of `[m,M]`, the slot estimate gives `g(b)-g(a) ≤ (b-a)²/2`.
After n bisections the total increase is at most `(M-m)²/(2·2ⁿ)`, so
`g(M) ≤ g(m)` by `quadratic_increment`.

At `(2,1)` the values are `2` and `2 + θ/2` (`gap`). Convex mixtures
preserve all three properties (`Admissible.mix`). For θ = 1/2,
`intermediate` checks the diagonal of the [extra-cut formula](../extracut/)
directly and places its value at `(3/2,1)` strictly between the endpoints,
`9/8 < 19/16 < 11/8`.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/envelope/replay.py
```

The script runs `lean -j1 -DwarningAsError=true --stdin` from `lean/` on
`Envelope.lean` alone. It uses `LEAN_PATH` if set, otherwise the library
directories under `lean/.lake/packages`. All nine axiom reports must match
exactly, allowing only `propext`, `Classical.choice` and `Quot.sound`.
