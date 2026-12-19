# Sharp comparison boxes for the Locality flux

[Threshold.lean](Threshold.lean) works in `NumSpec.Primitive.Threshold`.
Fix a real two-state flux F with `Rigidity.Consistent F` and
`Rigidity.UnderCFL F 1`. Take λ > 0, R = 1/λ, 0 < K < R²,
t = K/(2R) and δ = `shift R K` = t²/(4R). Throughout,
H is exactly [`Locality.perturb F R δ K`](../locality/Locality.lean).
There are no regularity, symmetry, homogeneity or expression grammar assumptions.

## API

Write s★ = `root F R K` and D(s) = `gap F R δ s` = s²/2 + R(s−δ) − F(s,−s).
The root is independent of the step ratio μ and CFL bound c.

- `root_spec` proves δ ≤ s★ < 2δ, s★ ∈ [δ,t], D(s★) = 0 and uniqueness on [δ,t].
- For μ > 0 and c ≥ 0, `box_iff` says `Primitive.update H μ` preserves order
  for all ordered triples u ≤ v with both in `inBox μ c` exactly when
  **c ≤ 1 and (μ ≤ λ or c ≤ μs★)**.
- For μ > 0, `monoAt_iff` gives `Primitive.MonoAt H μ` iff μ ≤ λ or μ ≥ 1/s★.
- For c ≥ 0, `underCFL_iff` gives `Rigidity.UnderCFL H c` iff c ≤ s★/R.

Thus c = 0 always works. At c = 1 both endpoints of the excluded open
interval (λ, 1/s★) are allowed. For c ≤ 1 a box of radius c/μ = s★ is allowed.

## Proof

Two applications of [`Shock.slots`](../../shock/Shock.lean) give
(R−2t)(b−a) ≤ D(b)−D(a) ≤ (R+t)(b−a) for δ ≤ a ≤ b ≤ t.
Since 2δ < t < R/2, D is continuous and strictly increasing there.
The bounds s²/2 ≤ F(s,−s) ≤ s² give D(δ) ≤ 0 < D(2δ).
The intermediate value theorem supplies the unique zero.

For c ≤ 1 and μ ≤ λ, restrict `Locality.mono_small` to the requested box.
For radius S = c/μ ≤ s★, H equals F throughout the box. Indeed, let M and m
be the larger and smaller of max(p,0) and max(−q,0). For M ≤ δ use
`Locality.unchanged`. Otherwise, raising m to M increases F by at most
M(M−m) ≤ R(M−m) by `Shock.exterior` and the appropriate slot bound.
Hence M²/2 + R(m−δ) − F(p,q) ≤ D(M) ≤ 0.

If μ > λ and S > s★, put u = min(S,t) and h = min(u−δ,D(u)/R) > 0.
On [u−h,u] the cap is inactive and H(x,−u) = u²/2 + R(x−δ).
Raising the center of (0,u−h,−u) to u changes the update by h(1−μR) < 0.
For c > 1, comparing (0,1/μ,0) to (0,c/μ,0) gives a change of
−(c−1)²/(2μ) by the axis values. Finally, if c > s★/R, any μ strictly
between λ and c/s★ violates the box condition.

## Quantitative radius and local agreement

[Radius.lean](Radius.lean) uses the same namespace and baseline hypotheses.
For any R > 0 and 0 < K < R², `radius_bounds` identifies the sharp all-ratio
CFL radius r = s★/R of the perturbation H above. With a = δ/R = K²/(16R⁴),
it proves 0 < a, r < 2a and

    0 ≤ r − a = (F(s★,−s★) − s★²/2) / R² ≤ r²/2 < 2a².

The identity follows by dividing D(s★) = 0 by R². The diagonal bounds on F
control the numerator, and s★ < 2δ gives the strict upper bounds.

For every λ > 0, independent ε > 0 and ρ > 0, and every finite list of real
pairs, `small_radius` gives **one flux H and one radius 0 < r < ρ** satisfying
all of the following.

- H is consistent on all real states, vanishes for p ≤ 0 ≤ q, and satisfies
  0 ≤ H(p,q) − F(p,q) < ε for all real p,q.
- For each listed (p₀,q₀) there is a d > 0 such that H = F throughout
  |p−p₀| < d, |q−q₀| < d.
- For every c ≥ 0, `Rigidity.UnderCFL H c` holds iff c ≤ r.
- For every μ > 0, `Primitive.MonoAt H μ` holds iff μ ≤ λ or μ ≥ λ/r.
- `Primitive.Cost H λ` fails. For some 0 < t < R/2, the isolated peak P
  of height t at zero is nonnegative and λ|D P j| < 1 at every integer j,
  yet `T H λ P 0` = −λt²/4 < 0.

Here R = 1/λ. A single application of `Locality.sample_cap` with
min(ε, R², ρR²) makes K small enough for all the neighborhoods and both
tolerances. With q = K/R² we have 0 < q < min(1, ρ), so r < 2a = q²/8 < ρ.

Thus even exact agreement near every listed pair and a global error below ε
allow an arbitrarily small largest CFL bound valid at **all** positive ratios.
At a **fixed** μ, `MonoAt` asks for comparison on the unit-CFL box of state
radius 1/μ. That comparison still holds at λ and returns at λ/r, including
both endpoints. The peak loss occurs at λ itself.

## Lower bounds at the fixed ratio

[FixedBox.lean](FixedBox.lean) keeps H and λ fixed. For every P : ℤ → ℝ
with λ|D P j| ≤ c at every j, `Good H λ c` requires that for every real b,

    (∀ j, b ≤ T H λ P j) ↔ (∀ j, b ≤ P j).

For every c ≥ 0, `good_iff` proves this holds exactly when c² ≤ 2a.
With a = δ/R and r = s★/R, `fixed_thresholds` proves
**0 < r < 2a < √(2a) < 1** and collects the three sharp bounds for this H.

| Property | Exact range for c ≥ 0 |
| --- | --- |
| Order preservation on `inBox μ c` for every μ > 0 | c ≤ r |
| Preservation of all primitive lower bounds at λ | c ≤ √(2a) |
| Order preservation on `inBox λ c` | c ≤ 1 |

Let w = R√(2a), so w²/2 = Rδ and w < t < R. For consecutive slopes p,q
let M and m be the maximum and minimum of max(p,0) and max(−q,0).
When c² ≤ 2a, we have M ≤ cR ≤ w, so `Shock.bounds` gives
0 ≤ F(p,q) ≤ M² ≤ RM. The added term before clipping is at most Rm since
M²/2 ≤ Rδ. Thus 0 ≤ λH(p,q) ≤ M, giving

    min(P(j−1), P(j), P(j+1)) ≤ T H λ P j ≤ P(j).

Both implications follow, even at c = 0. Comparing slope triples with the
constant triples at ±cR propagates the slope bound. Hence `iterate_iff`
gives the same cutoff for preservation at every natural iterate.

At height w, `peak_at_cutoff` gives zero at the updated center. For c > √(2a),
`peak_above` takes u = min(cR,t). Then w < u ≤ t, λu < 1 and the nonnegative
isolated peak of height u satisfies the slope constraint. At (u,−u) the added
term u²/2 + Ru − Rδ exceeds Ru ≥ F(u,−u) and is at most 2Rt = K.
The updated center is therefore negative, including for c = 1 and all larger c.

## Offline replay

From the repository root run
`uv run --offline --no-project python3 research/numspec-semantics/primitive/threshold/replay.py`.
Use absolute prebuilt library directories in `LEAN_PATH` or the default
`lean/.lake/packages`. The driver extends the [Locality replay](../locality/replay.py)
and runs the pinned `lean -j1 -DwarningAsError=true --stdin` once. It checks
the entire ordered output for the 100 earlier reports and all six public
declarations in FixedBox. Each must list exactly `propext`, `Classical.choice`
and `Quot.sound`.
