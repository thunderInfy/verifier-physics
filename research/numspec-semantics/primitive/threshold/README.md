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

## Offline replay

From the repository root run
`uv run --offline --no-project python3 research/numspec-semantics/primitive/threshold/replay.py`.
Use absolute prebuilt library directories in `LEAN_PATH` or the default
`lean/.lake/packages`. The driver extends the [Locality replay](../locality/replay.py)
and runs the pinned `lean -j1 -DwarningAsError=true --stdin` once. It checks
the entire ordered output for the inherited reports and all public declarations
above. Each must list exactly `propext`, `Classical.choice` and `Quot.sound`.
