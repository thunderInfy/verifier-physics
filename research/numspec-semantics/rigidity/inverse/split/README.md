# Two queries for independent Rusanov weights

[Split.lean](Split.lean) works in `NumSpec.Rigidity.Split`. Assume exact
real point queries and a promise that the flux is `K a b` with a,b ∈ [0,1].
Using the [blend](../blend/README.md) F α = (1−α)L + αG, take F a for
p ≥ 0 and F b for p < 0. By `consistent` and `agreement`, K(p,p) = p²/2
and K = L whenever pq ≥ 0 or |p| = |q|. This includes both axes and both
diagonals at every scale. Treat these observations as free.

## Query count

With a shared weight, one off-ray call suffices (`diagonal`, `shared_probe`).
Zero cannot suffice since L and G have identical free answers and sharp
radii 1/3 and 1/2. With independent weights, `probes`, `identify` and
`two_probes` recover both weights and decide every CFL threshold from

```text
S = K(1,−1/2) = 17/16 − a/8
E = K(−1,1/2) = −7/16 + b/8
sharp radius = 1/(4(S−E) − 3) = 1/(3 − (a+b)/2).
```

Even deciding monotonicity at 1/2 requires two off-ray calls on G = K 1 1.
For any single query (p,q), `one_query` gives a matching alternative,
K 1 0 if p ≥ 0 and K 0 1 otherwise. It agrees on every free input too,
yet fails at 1/2 for every λ > 0. Thus a deterministic procedure stopping
on G after at most one paid call would follow the same transcript and give
the same decision on that alternative. This argument assumes the stated
family and exact answers. It gives no identification result for arbitrary fluxes.

## Certified alternatives and sharpness

Let D(u,v) = m(M−m)/2 with M = max(u,v), m = u+v−M. The two `Flux`
expressions use positive parts and the inverse candidate for G.

| Expression | Real value | Vertex |
| --- | --- | --- |
| `shock` | G − D((−p)₊, q₊) | K 1 0 |
| `expansion` | G + D(p₊, (−q)₊) | K 0 1 |

`grammar`, `eval_shock` and `eval_expansion` prove quadratic syntax and
the identities everywhere. For both, `shock_certified` and
`expansion_certified` give `Discover.burgers` acceptance at 2/5 with
`Center.certify` true for the returned certificate.

Put k = 3 − (a+b)/2. For each λ > 0 and c ≥ 0, `step_iff` proves that
the update preserves order on triples with λ|state| ≤ c exactly when
c ≤ 1/k. The same bound holds uniformly in λ (`underCFL_iff`).
For vertices 00, 10, 01, 11 the costs kᵢ are 3, 5/2, 5/2, 2 and the
weights wᵢ are (1−a)(1−b), a(1−b), (1−a)b, ab. Their weighted cost is k.
Combine the comparisons at λk/kᵢ using weights wᵢkᵢ/k.

Equal neighbors reduce the update to the shared blend at (a+b)/2
(`symmetric_update`). With neighbors −x, raising the center from x to y
for 0 ≤ x ≤ y changes the update by (y−x)(1−λ(y+(k−1)x)) (`center_change`).
Above the bound take y = c/λ and x midway between 1/(λk) and y for a
strict drop. On the original ordered pair (−2/5,2/5,−2/5) ≤ (−2/5,1/2,−2/5)
at λ = 1, `paper_control` gives 2/25 → 7/100 for both alternatives and
2/25 → 9/100 for G.

For a different query type, [Update.lean](Update.lean) recovers the sharp
CFL from one exact update inside the shared box. The
[combined Burgers replay](../../../burgers/README.md) checks that result.

## Offline replay

From the repository root with the pinned toolchain and prebuilt libraries, run

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rigidity/inverse/split/replay.py
```

[replay.py](replay.py) loads the blend replay with `run_path` and assembles
the original sources in memory. It uses absolute directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. One
`lean -j1 -DwarningAsError=true --stdin` invocation checks 155 inherited and
20 new reports exactly once by name, allowing only `propext`,
`Classical.choice` and `Quot.sound`.
