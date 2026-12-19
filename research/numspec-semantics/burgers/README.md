# Can another flux match three local Rusanov values and reach CFL 1/2?

Yes. [Local Rusanov](../../../papers/sclit-2027/local.json) reaches **1/3**.
A matching flux reaches **1/2**, the optimum. Run from the repository root.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/burgers/replay.py
```

Use [pinned Lean](../../../lean/lean-toolchain) with prebuilt packages in
`lean/.lake/packages` or absolute library directories in `LEAN_PATH`.
[Python](replay.py) assembles 68 sources and checks five decisions and
554 distinct axiom reports by name (511 inherited, 10 Probe, 20 Split,
13 Update). It allows only `propext`, `Classical.choice` and `Quot.sound`.
One serial Lean process checks the proofs, the four rational probe examples
and equality of the supplied bytes with `Decision.localBytes`.

The [Workshop working draft](../../../papers/workshop-numspec-inverse/README.md)
asks for the largest CFL bound compatible with three flux values. The same
flux must give a monotone update at every positive step ratio.

These two proofs have separate replay commands outside the 68-source combined replay.

* The [independent inverse statement](../inverse-target/README.md) covers general
  feasibility, the optimal radius and simultaneous attainment at all scales.
* The [fourth-value proof](../fourth-value/README.md) treats the local Rusanov
  example separately. Among consistent real fluxes matching `F(1,0) = F(0,−1) = 3/4`
  and `F(−1,1) = −1/2` at the optimal radius `1/2`, the exact range of
  `F(1,−1)` is `[3/4, 3/2]`.

| Question | Start here | Follow through to |
| --- | --- | --- |
| Which match does best? | [Joint defects](../rigidity/joint/Joint.lean) | [Synthesis](../rigidity/inverse/Inverse.lean) |
| How many observations determine the radius? | [Flux probes](../rigidity/inverse/split/README.md) | [One update](../rigidity/inverse/split/Update.lean) |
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

### Recover the sharp CFL from one update

A **flux call** returns one exact real value F(p,q). An **update call**
returns one exact real value H at a chosen ratio and triple. It combines
two interface values, F(x,r) and F(l,x). Count calls of each type separately.

For the [shared blend](../rigidity/inverse/blend/probe/README.md), one
flux value S at (1,−1/2) determines α = 17/2 − 8S (`Probe.inverse`).
For rational S, `Probe.recover_complete` certifies the constructed expression.
Identifying it with the unknown flux requires the family promise
(`Probe.identify`). The certificate cannot establish membership.

Now assume the flux belongs to the [split family](../rigidity/inverse/split/Split.lean)
K(a,b), with independent a,b ∈ [0,1]. These weights are separate from
the defects above. K uses blend weight a when p ≥ 0 and b when p < 0.
One flux call therefore sees at most one weight. Two suffice by
`Split.probes` and `Split.two_probes`.

```text
S = K(a,b)(1,−1/2) = 17/16 − a/8
E = K(a,b)(−1,1/2) = −7/16 + b/8
sharp CFL = 1/(4(S−E) − 3)
```

For an [update](../rigidity/inverse/split/Update.lean), fix λ = 1/3 and
(l,x,r) = (−1/2,1,−1/2). The right interface uses a and the left uses b.
`Split.common_box` places this input in the c = 1/3 box and proves order
preservation there for every promised flux. No prior radius is needed.
The proof of `observation_eq` starts with center 1/2, where the two
diagonal flux values give output 1/3, and applies `Split.center_change`
to raise the center to 1. By `observation_from_probes`, the left interface
at (−1/2,1) contributes the same value E as the probe at (−1,1/2).
The exact output alone gives

```text
h = H(−1/2,1,−1/2) = 1 − (S−E)/3 = 1/2 + (a+b)/24
a+b = 24h − 12
cost = 3 − (a+b)/2 = 9 − 12h
```

For every λ > 0 and c ≥ 0, `step_iff_observation` proves that the update
preserves order on the box λ|state| ≤ c iff **c ≤ 1/(9 − 12h)**. The
same bound holds uniformly in λ. At c = 1/2 this reduces to h = 7/12.
That yes/no test alone cannot recover the radius. For example, K(0,0)
and K(0,1) both fail it, with radii 1/3 and 2/5 respectively.

The second paper input at λ = 1 also yields the cost,
17/4 − 25H(−2/5,1/2,−2/5), but lies outside the common box
(`paper_observation`).

The sum is all equal-neighbor updates can distinguish. By
`symmetric_of_sum_eq`, equal sums give identical outputs for **every**
(r,s,r) at every ratio. K(0,1) and K(1,0) both give h = 13/24, yet differ
at the first flux probe (`different_fluxes`).

**Why the call counts are sharp.** Lean proves the following witnesses.
Even granting all values with pq ≥ 0 or |p| = |q| for free, K(0,0) and
K(1,1) agree there with sharp radii 1/3 and 1/2 (`zero_queries`).
For any single flux pair, `Split.one_query` gives K(1,0) or K(0,1)
matching K(1,1) there and on all free pairs, yet failing at c = 1/2.
The fixed update distinguishes them, returning 13/24 versus 7/12
(`one_flux_ambiguous`).

The query bound is an interpretation of these witnesses. A deterministic
procedure receiving identical answers must return the same decision. Thus
in the worst case the square requires two flux calls or one update call
to determine the radius. The shared blend requires one flux call.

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
