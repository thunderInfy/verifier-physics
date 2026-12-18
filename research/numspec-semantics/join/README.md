# Joining ternary interface witnesses

The two constructors in `NumSpec.Join` return executable `Rays.Certificate`
data. Neither searches for a witness or requires proofs as input.
`positive_ternary` and `zero_ternary` prove that every coordinate of
`z`, `l` and `r` is −1, 0 or 1 for **all** inputs.

## Positive radius

[Positive.lean](Positive.lean) uses the following argument order.

```lean
positive i e jF firstF diagF jR firstR diagR M
```

Here `i` is the center sign and `e` is the common center magnitude
(false for zero, true for one). Each side supplies its outer sign, triangle
and vertex. Given the hypotheses below, apply
`positive_check hF eF hR eR hs hp` to prove `Rays.check` returns true.

```lean
hF : Sectors.coefficients f false i jF firstF = some (uF, vF)
eF : (firstF || diagF) = e
hR : Sectors.coefficients f true i jR firstR = some (uR, vR)
eR : (firstR || diagR) = e
hs : M = (if diagF then vF else uF) + (if diagR then vR else uR)
hp : 0 < M
```

In coordinate order (left, center, right) the outer lines are the reverse
and forward `Transfer.qLine` respectively. The center endpoints are
`pL i` and `pR i`, with gap one. The balance is incoming minus outgoing.
The signed reverse flux already negates incoming, so both selected slopes
are subtracted. `positive_delta hF eF hR eR hs` gives a resolved delta
`some (0, -M, a)` for some rational `a`. This yields radius `1/M`.

Supply one more argument `lo : Center.lower f (1/M) = true` to
`positive_certify` or `positive_sharp` after the same six proofs.
The former proves acceptance by `Center.certify`. The latter gives
`Sharp f (1/M)`, which packages both conclusions of `Center.sharp`.
For every nonnegative CFL value, monotonicity holds exactly up to the
radius. Above it, every positive time-step ratio has a counterexample.
Selecting compatible maximizers and proving `lo` remain the caller's work.

## Zero radius

In [Zero.lean](Zero.lean), `zero rev i j first diag` varies the left
coordinate when `rev = false` and the right when `rev = true`. Here
`i` is the varying outer sign. The center follows `qLine j first diag`
on both rays and the far coordinate stays zero.

Use `zero_certify all h hk` for acceptance or `zero_sharp all h hk` for
`Sharp f 0`, with the following premises.

```lean
all : Resolved f
h : Sectors.coefficients f rev i j first = some (u, v)
hk : (if diag then v else u) < 0
```

`Resolved f` requires a coefficient pair in every signed sector, with
no sign restriction. `stationary` restricts the sector at `rev j false true`
to its axis by nonnegative substitution. This resolves the unchanged
interface even when its line vanishes. It cancels in `zero_delta all h diag`,
leaving the selected slope as the mixed coefficient. The center gap
is zero and `Center.lower f 0` succeeds unconditionally.

## Replay

From the repository root with the pinned toolchain installed and packages
prebuilt under `lean/.lake/packages`, run

```bash
bash research/numspec-semantics/join/check.sh
```

To use another prebuilt tree, set `LEAN_PACKAGES=/absolute/path/to/packages`.
[check.sh](check.sh) constructs `LEAN_PATH`, reads `lean/lean-toolchain` and
pipes one concatenated module to `lean -j1 -DwarningAsError=true --stdin`.
It checks the complete output including the axiom lists against
`propext`, `Classical.choice` and `Quot.sound`.
[Examples.lean](Examples.lean) covers the local flux at 1/3, the center
challenge at 1/2, both outer directions at zero, ties and rejection cases.
