# One observation of a Rusanov blend

[Probe.lean](Probe.lean) uses the [real blend family](../README.md) in
`NumSpec.Rigidity.Blend`. Its results live in `NumSpec.Rigidity.Blend.Probe`.

**The caller must know that the observed flux is `Blend.F α` for some real α.**
A single exact value then identifies the entire flux. For an arbitrary black
box the same value only determines a matching blend. The certificate checks
that reconstructed expression and says nothing about the black box elsewhere.

## Why this point works

For any real α and β, `separation_le` bounds the difference on |p|, |q| ≤ 1.
On same-sign inputs the endpoints agree. On opposite signs the magnitude of
their difference is m(M − m)/2, where m and M are the smaller and larger
absolute states. Here m(M − m) ≤ m(1 − m) ≤ 1/4. Taking M = 1 and m = 1/2
attains the bound. By `S_eq`, `inverse`, `separation_eq` and `maximal`,

```text
S α = F α 1 (−1/2) = 17/16 − α/8
α = 17/2 − 8 S α
|F α p q − F β p q| ≤ |S α − S β| = |α − β|/8.
```

For α, β in [0, 1], `radius_stability` gives
|rα − rβ| = 8 rα rβ |S α − S β| ≤ 2 |S α − S β| for r = `Blend.radius`.
`endpoint_jumps` rules out every positive Lipschitz constant K across either
endpoint. Moving outward by 1/K changes the observation by 1/(8K), yet the
radius drops to zero from 1/3 at α = 0 or 1/2 at α = 1.

## Rational recovery

For any rational y, `parameter y` computes 17/2 − 8y. The expression
`flux y` combines `Paper.localFlux` and `Inverse.candidate (3/4) (3/4) (-1/2)`
by rational scaling and addition. By `eval_flux` it evaluates to
`Blend.F (parameter y)` on every real input. Given `S α = y`,
`identify` proves equality with the original `Blend.F α` everywhere.

`recover_complete` proves that `recover y` returns `some (flux y, d)` with
`Discover.burgers (flux y) = .accepted d`, `Center.certify (flux y) d = true`
and exact rational value y at the probe. Comparing `FiniteSpec.sharp` and
`Blend.underCFL_iff` at both radii gives the sharp monotonicity threshold

```text
d.radius = 1/(8y − 11/2)   for 15/16 ≤ y ≤ 17/16
           0               otherwise.
```

The four `#guard` checks run recovery, evaluate the returned flux and check
the certificate. A zero radius rules out every positive CFL box.

| Observation y | Recovered α | Checked radius |
| ---: | ---: | ---: |
| 31/32 | 3/4 | 4/9 |
| 15/16 | 1 | 1/2 |
| 17/16 | 0 | 1/3 |
| 7/8 | 3/2 | 0 |

## Offline replay

With the pinned toolchain and prebuilt dependencies, run from the repository root

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rigidity/inverse/blend/probe/replay.py
```

[replay.py](replay.py) uses `lean/.lake/packages/*/.lake/build/lib/lean` by
default or absolute library directories in `LEAN_PATH`. It extends the parent
assembly in memory and runs `lean -j1 -DwarningAsError=true --stdin` once.
It requires exactly one axiom report by name for each of the 155 inherited
and ten new public theorems, allowing only `propext`, `Classical.choice`
and `Quot.sound`.
