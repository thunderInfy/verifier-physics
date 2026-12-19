# One flux value decides preservation of primitive lower bounds

Fix a real Burgers flux `F` with `Rigidity.Consistent F` and
`Rigidity.UnderCFL F c` for `c > 0`. For any `λ > 0`, set `R = c/λ`.
`AdmissibleAt c λ P` means `λ |D P j| ≤ c` at every integer site.
The physical step is always `T F λ`.

In `NumSpec.Primitive.Corner`, `corner_iff_preserves` proves that
**`F (−R) R = 0`** exactly when every admissible primitive has the same
real lower bounds before and after one step. `corner_iff_iterates` gives
the same test for all iterates. `admissible_iterate` keeps slopes in the
box, and `minimum_fixed` keeps every old minimizing site at its old value
when the test passes.

* `peak_upper` gives `c F(t,−t) ≤ t²` for all `t ≥ 0`. Two center
  comparisons bound each increment by `y(y−x)` after scaling by `c`.
  Bisection then controls `c F(t,−t) − t²` without a regularity assumption.
  Outer monotonicity and the corner test give
  `0 ≤ λ F(p,q) ≤ max(p,−q,0)` throughout the box.
* If the corner is nonzero, `valley_witness` gives a new positive lower
  bound `min(−λ F(−R,R), R/2)` for `Converse.valley (λ/c)` after one step.
  Its old heights are zero at the center, `R` at the neighbors and `2R`
  elsewhere. Only four slopes are nonzero.
* `homogeneous_iff_preserves` and `homogeneous_iff_iterates` reduce the test
  to `F (−1) 1 = 0` under positive homogeneity of degree two. For general
  certified fluxes, `diagonal_iff_all_ratios` characterizes preservation at
  every positive ratio by `F (−t) t = 0` for all `t ≥ 0`.

The certificate covers every positive ratio for the same flux. A single
`MonoAt` hypothesis does not supply the center comparisons at all radii.
This is an analytic criterion. A file checker would still need to verify
the hypotheses and evaluate the corner exactly.

## Offline replay

From the repository root, run
`research/numspec-semantics/primitive/corner/check.sh` with the pinned
toolchain and prebuilt packages. It uses `LEAN_PATH` if set and otherwise
looks under `lean/.lake/packages`. It checks the named axiom reports for
Checker, Rigidity, Primitive, Converse and Corner.
