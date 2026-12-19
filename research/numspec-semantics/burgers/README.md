# Can another flux match three local Rusanov values and reach CFL 1/2?

Yes. [Local Rusanov](../../../papers/sclit-2027/local.json) reaches **1/3**.
A matching flux reaches **1/2**, the optimum. Run from the repository root.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/burgers/replay.py
```

Use [pinned Lean](../../../lean/lean-toolchain) with prebuilt packages in
`lean/.lake/packages` or absolute library directories in `LEAN_PATH`.
[Python](replay.py) reads the file, assembles 65 sources and checks 511
distinct axiom reports and five decisions. One serial Lean process checks
the proofs, including equality of the supplied bytes with `Decision.localBytes`.

| Question | Start here | Follow through to |
| --- | --- | --- |
| Which match does best? | [Joint defects](../rigidity/joint/Joint.lean) | [Synthesis](../rigidity/inverse/Inverse.lean) |
| What does CFL one force? | [Eight cones](../unitradius/Segment.lean) | [Shock fluxes](../shock/Shock.lean) |
| Which bounds persist? | [Byte decision](../primitive/decision/Decision.lean) | [Infinite rows](../primitive/invariant/Invariant.lean) |

Write `H(l,x,r) = x − λ(F(x,r) − F(l,x))`. Consistency means
`F(x,x) = x²/2`. For c ≥ 0, [`UnderCFL F c`](../rigidity/Rigidity.lean)
requires H to preserve componentwise order between triples in the box
`λ|state| ≤ c` for **every** λ > 0 with the same F.

## 1. Optimize over consistent real fluxes

Normalize at one scale t > 0.

```text
a = 2F(t,0)/t² − 1     b = 2F(0,−t)/t² − 1     z = −2F(−t,t)/t².
```

A positive CFL is feasible exactly when all three defects are nonnegative.
Then `Joint.radius_isGreatest` gives the attained maximum
**1 / (1 + max(a, b, (a + b + z)/2))**. For rational observations at
t = 1, `Inverse.synthesize` returns an optimal expression and checked
certificate, or `none` exactly when no positive CFL is feasible.

Rusanov gives (3/4, 3/4, −1/2), hence defects (1/2, 1/2, 1).
[`Examples.synthesized_half`](../rigidity/inverse/Inverse.lean) separates
the fluxes off the sampled rays.

| Flux | Sharp CFL | F(1,−1/2) |
| --- | ---: | ---: |
| Local Rusanov L | 1/3 | 17/16 |
| Synthesized G | 1/2 | 15/16 |

The [real blend](../rigidity/inverse/blend/Blend.lean) `(1−α)L + αG` agrees
with L on both axes and both diagonals at every scale. Its sharp CFL is
1/(3−α) for 0 ≤ α ≤ 1 and zero otherwise. At **α = 3/4**, the supplied
test at λ = 1, c = 1/2 raises the center from 2/5 to 1/2 between neighbors
−2/5. Both outputs equal 2/25. The pair passes even though the sharp CFL
is **4/9** (`paper_gap`).

[Reconstruction](../reconstruct/Samples.lean) assumes a rational homogeneous
quadratic on each closed cone. Of its 16 samples, eight lie inside the cones.
Each interior sample fixes the mixed coefficient left open by the two rays.

## 2. Identify the fluxes attaining one

Consistency caps the all-ratio CFL at one. Put X = max(p,0), Y = max(−q,0),
M = max(X,Y) and m = min(X,Y).

* **Consistent rational eight-cone tables.** [`formula_iff`](../unitradius/Formula.lean)
  gives exactly `F(p,q) = (M² + θm²)/2` for a unique rational θ in [0,1].
* **Any fixed real flux.** [`Shock.characterize`](../shock/Shock.lean)
  characterizes consistency and CFL one by F(p,q) = g(X,Y) with two
  conditions. First, g(t,0) = g(0,t) = t²/2 for t ≥ 0. Second, moving
  either input from a to b (0 ≤ a ≤ b) with the other fixed at y ≥ 0
  changes g by an amount in [0, max(b,y)(b−a)].
  Even fixing g(t,t) = (1+θ)t²/2 for 0 < θ ≤ 1
  leaves a gap between [sharp envelopes](../envelope/Envelope.lean) at
  (2,1). An [extra cut](../extracut/ExtraCut.lean) at 2m = M gives CFL
  one outside the table family.
* **One ratio.** [`MonoAt F λ`](../primitive/Primitive.lean) tests only
  the box at that λ and c = 1. It cannot supply the all-ratio hypothesis.

## 3. Track bounds and where they are attained

For summable u on ℤ, sum through k for prefix P(k) and from k for suffix
Q(k). [Conserved mass](../primitive/cumulative/Cumulative.lean) links them
by Q(k) = mass − P(k−1). One step subtracts λF(u(k),u(k+1)) from P(k).

`Decision.run` abstains unless the pipeline certifies a positive radius ρ.
On success it returns `(ρ, w, w = 0)` with w = F(−1,1). Homogeneity scales
this test to the [corner](../primitive/prefix/Prefix.lean) (−c/λ,c/λ).
For each λ > 0 and 0 < c ≤ ρ, `Invariant.sound` says the bit is true
iff **every** summable row with λ|u(j)| ≤ c has unchanged sets of prefix
lower bounds and suffix upper bounds at every finite iterate. Old bounds
persist either way. The endpoint example returns `(1/2, 0, true)`. Zero
radius and malformed inputs give no decision.

For Rusanov, w = −1/2. At λ = 1, c = 1/3 put (−1/3, −1/3, 1/3, 1/3)
at sites −1 through 2 and zero elsewhere. Initially P(0) = −2/3 and
Q(1) = 2/3. One step **gains** global bounds P ≥ −11/18 and Q ≤ 11/18.

**Contacts stabilize after one step.** Fix a consistent F with
`UnderCFL F 1`, λ > 0 and R = 1/λ. Take any primitive P with successive
differences bounded in magnitude by R and any lower bound h. By
[`eq_lower_initial_iff`](../primitive/persistence/Persistence.lean), at
every time n ≥ 1 the original sites at h remain there. A site joins them
iff it started at h + R, both neighbors started at h and F(R,−R) = R².
No summability or attained minimum is required. For [certified radius-one
files](../primitive/certified/Certified.lean) the flux equality means θ = 1.

**Why fixed-step tests can miss a loss.** At λ = 1 a consistent flux
monotone at that ratio can match a bound-preserving reference on the
whole grid for [finitely many trajectories](../primitive/trajectories/Trajectories.lean)
yet send an untested [peak](../primitive/peak/Peak.lean) below zero.
Choose any finite horizon and finitely many admissible primitives with
summable or finite-range differences. The flux can depend on those tests.
The loss rules out `UnderCFL F 1`.

For a separate [perturbation](../primitive/locality/Locality.lean) of a
consistent CFL-one flux, set 0 < K < R² and a = K²/(16R⁴).
[`fixed_thresholds`](../primitive/threshold/FixedBox.lean) separates three
sharp cutoffs. With s★ from [`root_spec`](../primitive/threshold/Threshold.lean),
they satisfy 0 < r = s★/R < 2a < √(2a) < 1.

| Guarantee | Largest c |
| --- | ---: |
| Order at every ratio | r |
| Same primitive lower bounds at λ | √(2a) |
| Order at λ | 1 |
