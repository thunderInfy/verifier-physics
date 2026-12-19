# A finite Burgers CFL history can conceal radius zero

[BurgersHistory.lean](BurgersHistory.lean) starts with the [flux F](../rational-attainment/Attainment.lean)
of sharp CFL radius one. For rational `K ≥ 1` and `P(x) = max(x, 0)`, set

```text
G_K(p,q) = F(p,q) + P(q) P(p − Kq).
```

The product vanishes on the diagonal, so both fluxes give `x²/2` there.
Both scale by `t²` for every `t ≥ 0`. Thus agreement at a probe extends
to its whole nonnegative ray.

For any real `c > 0`, take `λ = c/(K+1)`. The ordered move from
`(0,K+1,0)` to `(0,K+1,1)` stays in the CFL box. The incoming flux and
the outgoing part from `F` stay fixed. The added product rises from zero
to one, so the update drops by `λ`. Hence `G_K` preserves order exactly
for `c ≤ 0`. The same move forces [optimum](../rational-optimum/Optimum.lean)
value `some 0` on every rational list containing `0, K+1, 1`.

## What the observations determine

`finite_history` fixes an index `A` from which the [history](../rational-history/History.lean)
of `F` always reads `some 1`. For any length `L` and finite list of real
probe pairs, combine the probes with every pair in the square of
[`levels (A+L)`](../rational-search/Search.lean). Choose one rational
`K ≥ 1` bounding all ratios `p/q` with `q > 0` in this list. The product
vanishes throughout the list. Nested levels give identical values through
`A+L`, including any `none` entries. At some later index and forever after,
`G_K` returns `some 0`.

`no_sound_signal` concerns deterministic decisions using only the value
prefix through the decision index. A signal that fires even once on `F`
also fires on a matching `G_K`. It cannot certify CFL one for all
Burgers-consistent flux expressions homogeneous of degree two under
nonnegative scaling.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-burgers-history/replay.py
```

[The replay](replay.py) checks 97 exact axiom reports and 16 evaluations.
On the explicit list `[0, 1/2, 1, −1]`, `G_2` gives `some 1`.
Appending `3` changes its value to `some 0`.
