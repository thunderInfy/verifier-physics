# One valley and all peak heights characterize preservation

Fix a single step ratio λ > 0 and write R = 1/λ. Assume a real two-state
flux F with Burgers consistency `Consistent F` (F(x,x) = x²/2) and
`MonoAt F λ` (the conservative update is componentwise monotone on
[−R,R]³). Both hypotheses use [the parent definitions](../Primitive.lean).

For P : ℤ → ℝ, write D P j = P j − P (j−1) and
T P j = P j − λ F(D P j, D P (j+1)). Admissibility means |D P j| ≤ R
at every site. `Preserves F λ P` means that P and T P have exactly the
same lower bounds, i.e. for every real r,

```text
(∀ j, r ≤ T P j) ↔ (∀ j, r ≤ P j).
```

[Converse.lean](Converse.lean) proves that each row below is equivalent to
`Cost F λ`, the inequality 0 ≤ λ F(u,v) ≤ max(u,−v,0) on [−R,R]².
The theorems are in `NumSpec.Primitive.Converse`.

| Theorem | Equivalent condition |
| --- | --- |
| `cost_iff_flux` | F(u,v) = 0 for −R ≤ u ≤ 0 ≤ v ≤ R **and** λ F(t,−t) ≤ t for every 0 ≤ t ≤ R |
| `cost_iff_preserves` | Preservation on every admissible P |
| `cost_iff_tests` | Preservation on the valley V and every peak Qₜ below |
| `cost_iff_finite` | Preservation on every admissible P with finite support of D P |
| `cost_iff_iterates` | Equality of lower bounds for P and Tⁿ P for every admissible P and every natural n |

The valley V is zero at 0, R at ±1 and 2R elsewhere. Qₜ is t at 0 and
zero elsewhere, with t ranging over the entire real interval [0,R].
The nonzero differences of V occur at −1, 0, 1, 2 with values −R, −R, R, R.
Those of Qₜ are confined to 0 and 1 with values t and −t. Thus each profile
is admissible and has finitely supported differences, even though the
family of heights is infinite.

## Proof

Varying the leftmost state in a conservative update shows that F is
nondecreasing in its first argument. Varying the rightmost state shows
that F is nonincreasing in its second argument (`flux_le`). For any
(u,v) in the box, M = max(u,−v,0) lies in [0,R] and

```text
F(−R,R) ≤ F(u,v) ≤ F(M,−M).
```

The two flux conditions therefore imply `Cost`. Conversely the upper
bound in `Cost` is zero on the mixed rectangle and equals t at (t,−t).
Together with the lower bound and λ > 0 this gives both conditions.
This equivalence needs no consistency assumption.

The parent's `lower_step` gives preservation from `Cost`, in particular
on all the test profiles. To recover the flux conditions from those
profiles, apply preservation of the lower bound zero at each peak's
center. This gives t − λ F(t,−t) ≥ 0 (`peak_bound`).

For the valley, the updated center c = −λ F(−R,R) is also nonnegative.
At ±1, consistency gives R − λ R²/2 = R/2. At every other site away
from 0 the old value is 2R and the decrement is at most λ F(R,−R) ≤ R
by comparison and the peak of height R (`valley_away`).
Consequently min(c,R/2) is a lower bound after the step. It must have
been a lower bound before the step, so it is at most V(0) = 0.
Since R > 0, c = 0 and F(−R,R) = 0 (`valley_corner`). Comparison
now bounds F on the mixed rectangle between F(−R,R) and F(0,0), both
zero (`flux_of_tests`).

The finite-support restriction still includes all these profiles.
The iterate statement follows from `lower_iterate` and implies the
one-step statement by taking n = 1.

## Scope and source

Ignat, Pozo & Zuazua, [*Large-time asymptotics, vanishing viscosity and
numerics for 1-D scalar conservation laws*](https://arxiv.org/pdf/1306.4831v3),
Theorem 2.1, pp. 7–9, use conditions (2.13a,b) for invariance of extrema
of discrete cumulative sums. `FluxConditions` expresses those two
conditions at the fixed ratio. The converse here concerns lower bounds
of arbitrary discrete primitives. It requires neither summability nor an
attained minimum. It makes no claim about infinite series, large-time
asymptotics or priority for the converse.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```bash
bash research/numspec-semantics/primitive/converse/check.sh
```

[The script](check.sh) uses a nonempty `LEAN_PATH` if supplied and otherwise
uses the libraries under `lean/.lake/packages`. It prepends Mathlib imports
and concatenates [Checker.lean](../../Checker.lean), [Primitive.lean](../Primitive.lean)
and [Converse.lean](Converse.lean) for one `lean -j1 -DwarningAsError=true --stdin`
run. It checks all named axiom reports against `propext`, `Classical.choice`
and `Quot.sound`.
