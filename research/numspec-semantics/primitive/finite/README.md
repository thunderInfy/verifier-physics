# Finite flux samples and primitive lower bounds

At step ratio λ = 1, even exact point values of a consistent flux with a
monotone conservative update can leave preservation of lower bounds undecided.
[Finite.lean](Finite.lean) works in `NumSpec.Primitive.Finite` with the
[parent definitions](../Primitive.lean) and the [isolated peak](../peak/Peak.lean).

* `F0_consistent`, `F0_monoAt`, `F0_vanishes` and `F0_cost` hold for one
  fixed flux. By `F0_lower_iterate`, every admissible primitive has exactly
  the same global lower bounds after any finite number of steps.
* `finite_samples` takes any finite list of real pairs and any ε > 0. A
  second flux agrees at every listed pair and differs by at most a common
  η < ε everywhere. It is consistent, satisfies `MonoAt` at 1 and vanishes
  for p ≤ 0 ≤ q. It violates `Cost` and loses zero as a lower bound in one
  step on a peak with all slopes strictly inside (−1, 1).
* `finite_peaks` gives equality of the entire updated rows for any finite
  list of peak heights t by sampling (0,0), (0,t), (t,−t) and (−t,0).

Thus the answers in any finite point-query transcript on F0 also fit a
flux that loses a lower bound. The theorem quantifies over lists of points.
It does not formalize a query algorithm, address monotonicity at all ratios,
or require fluxes to come from the checker's expression language.

## Construction

Set x = max(p,0), y = max(−q,0), M = max(x,y) and z = min(x,y,1). Use

    F(p,q) = M²/2 + h(z)
    h₀(z) = z − z²/2
    hδ(z) = max(h₀(z), min(z, h₀(δ))).

Both profiles are nondecreasing and 1-Lipschitz on [0,1]. In the box,
the profile increment is bounded by the increment of min(x,y), so
`Peak.G_increment` gives the coordinate bound used in `monoAt`.
For F0, the upper cost bound follows from M²/2 + h₀(M) = M.

Choose 0 < δ < min(1,ε) below every positive sampled z. Clipping keeps
z in [0,1] even for queries outside the box. The profiles agree at zero
and for z ≥ δ, and differ by at most δ throughout. At t = δ/2 we have
hδ(t) = t, so the changed flux gives F(t,−t) = t + t²/2. The peak
center falls from t to −t²/2.

## Offline replay

From the repository root run `bash research/numspec-semantics/primitive/finite/check.sh`.
The script uses the pinned toolchain and prebuilt libraries under
`lean/.lake/packages` or an absolute `LEAN_PATH` override. It checks all four
fragments together with `lean -j1 -DwarningAsError=true --stdin` and compares
the named theorems' axiom reports with `propext`, `Classical.choice` and
`Quot.sound`.
