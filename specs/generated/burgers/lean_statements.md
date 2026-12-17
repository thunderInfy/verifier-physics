<!-- generated, untrusted: written by physverify.spec from the spec with sha256 4461ad50b0c3806be8a9df6f546beddda2791a5747a019d0143c1d95fe00d868; do not edit -->

# Lean statements of the scheme rows (generated, untrusted)

How to read an entry. The heading names the theorem; then the scheme, the check whose exact verdict the
theorem would certify, the guarantee label certify gives that check when the kernel accepts every theorem of its
group (the check's own caveats kept), and the named claims of the scheme whose rows in
the relation table (physverify/schemes/claims.py) read that check. "Statement" is the plain form; "Lean" is the text
the kernel is given, which is what counts. The generator runs no Lean: nothing here says whether the kernel accepted
a statement (`python -m physverify.schemes --lean` on the scheme rows does that).

The plain form only changes notation: type ascriptions are dropped ((1 : ℝ) is 1), brackets that the precedence of
the operators makes redundant are dropped, Real.sqrt is sqrt, (-1)*x is -x, * is ·, a `fun` applied to arguments is
applied ((fun q => True) u is True), hypotheses that are True are dropped, the namespaces PhysVerify.Scheme. and
PhysVerify. are dropped, and the cell states of a scalar scheme are named by their cell: qm2 0, qm1 0, q0 0, qp1 0,
qp2 0 (vectors of one component, Fin 1 → ℝ) are u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}, and q 0 is u. A variable
v_x of a per-cell statement is x: there lam is dt/dx and w_m1, w_0, w_p1 stand for lam·u_{j-1}, lam·u_j,
lam·u_{j+1} (checks._scaled). A name is renamed only where its new name is no other name of the statement, and a
`fun` is applied only where no name of an argument would be captured by a binder of its body. A theorem ending in _sqrt says that every square-root argument of its companion is >= 0
on the companion's domain (Lean's sqrt is 0 below 0, so the companion alone could say less than it seems).

Generated, untrusted: this rendering is evidence for a human reader, not a proof.

Predicates (definitions in lean/PhysVerify/Scheme.lean):

- `Conserves D g`: on every periodic grid whose cells all lie in D, the changes g(u_{j-2}, ..., u_{j+2}) = H - u_j sum to 0 over the cells (PhysVerify.Scheme.Conserves)
- `MonotoneOn3 C H`: H(u_{j-1}, u_j, u_{j+1}) is non-decreasing in each argument on the states satisfying C (PhysVerify.Scheme.MonotoneOn3)
- `NonnegComb H`: H is a combination of its five stencil values with non-negative weights
- `TVD H`: one step of H never increases the total variation, on any periodic grid
- `LocalMaxPrinciple H`: H lies between any bounds of its stencil values
- `MonotoneVec H`: H is non-decreasing in every stencil value

| scheme | theorems | checks not stated |
|---|---|---|
| engquist-osher | 28 | 0 |
| lax-friedrichs | 5 | 0 |
| roe-harten-fix | 6 | 0 |
| rusanov | 100 | 0 |
| godunov | 40 | 0 |
| godunov-max-form | 76 | 0 |
| broken-nonconservative | 8 | 0 |
| broken-roe-no-entropy-fix | 12 | 0 |
| broken-rusanov-wide-cfl | 6 | 0 |
| broken-scaled-flux | 2 | 0 |

## engquist-osher: Engquist-Osher, Burgers

### s0_consistency_0

scheme `engquist-osher`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then ((u + sqrt(u^2)) / 2)^2 / 2 + ((u - sqrt(u^2)) / 2)^2 / 2 = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) + (((((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s0_consistency_0_sqrt

scheme `engquist-osher`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then 0 ≤ u^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((q 0) ^ (2 : ℕ))
```

### s0_conservation_0

scheme `engquist-osher`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · (((u_j + sqrt(u_j^2)) / 2)^2 / 2 + ((u_{j+1} - sqrt(u_{j+1}^2)) / 2)^2 / 2 - (((u_{j-1} + sqrt(u_{j-1}^2)) / 2)^2 / 2 + ((u_j - sqrt(u_j^2)) / 2)^2 / 2)) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) + (((((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) - ((((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) + (((((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)))))) - q0 0)
```

### s0_conservation_0_sqrt

scheme `engquist-osher`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ u_j^2
      - 0 ≤ u_{j+1}^2
      - 0 ≤ u_{j-1}^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((q0 0) ^ (2 : ℕ)) ∧ 0 ≤ ((qp1 0) ^ (2 : ℕ)) ∧ 0 ≤ ((qm1 0) ^ (2 : ℕ))
```

### s0_monotonicity_0

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s0_monotonicity_1

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s0_monotonicity_2

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_3

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_4

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s0_monotonicity_5

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_6

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s0_monotonicity_7

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s0_monotonicity_8

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s0_monotonicity_9

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_10

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s0_monotonicity_11

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s0_monotonicity_12

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s0_monotonicity_13

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s0_monotonicity_14

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_15

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_16

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s0_monotonicity_17

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_18

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s0_monotonicity_19

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s0_monotonicity_20

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s0_monotonicity_21

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s0_monotonicity_22

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s0_monotonicity_23

scheme `engquist-osher`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

## lax-friedrichs: Lax-Friedrichs, Burgers

### s1_consistency_0

scheme `lax-friedrichs`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (u^2 + u^2) / 4 - (u - u) / (2 · lam) = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((((q 0) ^ (2 : ℕ)) + ((q 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((q 0) - (q 0)) / ((2 : ℝ) * lam))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s1_conservation_0

scheme `lax-friedrichs`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((u_j^2 + u_{j+1}^2) / 4 - (u_{j+1} - u_j) / (2 · lam) - ((u_{j-1}^2 + u_j^2) / 4 - (u_j - u_{j-1}) / (2 · lam))) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((qp1 0) - (q0 0)) / ((2 : ℝ) * lam))) - (((((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((q0 0) - (qm1 0)) / ((2 : ℝ) * lam)))))) - q0 0)
```

### s1_monotonicity_0

scheme `lax-friedrichs`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_m1 + 1/2
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2))
```

### s1_monotonicity_1

scheme `lax-friedrichs`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s1_monotonicity_2

scheme `lax-friedrichs`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_p1 + 1/2
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 + ((1 : ℝ) / 2))
```

## roe-harten-fix: Roe flux for Burgers with Harten's entropy fix, delta = 1/2

### s2_consistency_0

scheme `roe-harten-fix`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (u^2 + u^2) / 4 - (sqrt(((u + u) / 2)^2) + ((1/2 - sqrt(((u + u) / 2)^2) + sqrt((1/2 - sqrt(((u + u) / 2)^2))^2)) / 2)^2 / (2 · (1/2))) · (u - u) / 2 = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((((q 0) ^ (2 : ℕ)) + ((q 0) ^ (2 : ℕ))) / (4 : ℝ)) - ((((Real.sqrt ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ))) + (((((((1 : ℝ) / 2) - (Real.sqrt ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ)))) + (Real.sqrt ((((1 : ℝ) / 2) - (Real.sqrt ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / ((2 : ℝ) * ((1 : ℝ) / 2)))) * ((q 0) - (q 0))) / (2 : ℝ))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s2_consistency_0_sqrt

scheme `roe-harten-fix`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then all of:
      - 0 ≤ ((u + u) / 2)^2
      - 0 ≤ (1/2 - sqrt(((u + u) / 2)^2))^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((1 : ℝ) / 2) - (Real.sqrt ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

### s2_conservation_0

scheme `roe-harten-fix`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((u_j^2 + u_{j+1}^2) / 4 - (sqrt(((u_j + u_{j+1}) / 2)^2) + ((1/2 - sqrt(((u_j + u_{j+1}) / 2)^2) + sqrt((1/2 - sqrt(((u_j + u_{j+1}) / 2)^2))^2)) / 2)^2 / (2 · (1/2))) · (u_{j+1} - u_j) / 2 - ((u_{j-1}^2 + u_j^2) / 4 - (sqrt(((u_{j-1} + u_j) / 2)^2) + ((1/2 - sqrt(((u_{j-1} + u_j) / 2)^2) + sqrt((1/2 - sqrt(((u_{j-1} + u_j) / 2)^2))^2)) / 2)^2 / (2 · (1/2))) · (u_j - u_{j-1}) / 2)) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - ((((Real.sqrt ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ))) + (((((((1 : ℝ) / 2) - (Real.sqrt ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ)))) + (Real.sqrt ((((1 : ℝ) / 2) - (Real.sqrt ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / ((2 : ℝ) * ((1 : ℝ) / 2)))) * ((qp1 0) - (q0 0))) / (2 : ℝ))) - (((((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ))) / (4 : ℝ)) - ((((Real.sqrt ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ))) + (((((((1 : ℝ) / 2) - (Real.sqrt ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ)))) + (Real.sqrt ((((1 : ℝ) / 2) - (Real.sqrt ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / ((2 : ℝ) * ((1 : ℝ) / 2)))) * ((q0 0) - (qm1 0))) / (2 : ℝ)))))) - q0 0)
```

### s2_conservation_0_sqrt

scheme `roe-harten-fix`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ ((u_j + u_{j+1}) / 2)^2
      - 0 ≤ (1/2 - sqrt(((u_j + u_{j+1}) / 2)^2))^2
      - 0 ≤ ((u_{j-1} + u_j) / 2)^2
      - 0 ≤ (1/2 - sqrt(((u_{j-1} + u_j) / 2)^2))^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((1 : ℝ) / 2) - (Real.sqrt ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ)) ∧ 0 ≤ ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((1 : ℝ) / 2) - (Real.sqrt ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

### s2_entropy_stability_ref

scheme `roe-harten-fix`, check `entropy_stability` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean); semi-discrete inequality only, time stepping not certified"; bears on: selects_entropy_solution_semidiscrete (SUFFICIENT)

Statement:

```text
it is not the case that:
  for all real lam:
    if 0 < lam
    for all real uL, uR:
      then 0 ≤ 2 · uR · 2 / 2^2 · (uR^2 / 2) - uR^3 / 3 - (2 · uL · 2 / 2^2 · (uL^2 / 2) - uL^3 / 3) - (2 · uR · 2 / 2^2 - 2 · uL · 2 / 2^2) · ((uL^2 + uR^2) / 4 - (sqrt(((uL + uR) / 2)^2) + ((1/2 - sqrt(((uL + uR) / 2)^2) + sqrt((1/2 - sqrt(((uL + uR) / 2)^2))^2)) / 2)^2 / (2 · (1/2))) · (uR - uL) / 2)
```

Lean:

```lean
¬ (∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ ((((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uR ^ (2 : ℕ)) / (2 : ℝ))) - ((uR ^ (3 : ℕ)) / (3 : ℝ))) - ((((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uL ^ (2 : ℕ)) / (2 : ℝ))) - ((uL ^ (3 : ℕ)) / (3 : ℝ)))) - ((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) - ((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ)))) * ((((uL ^ (2 : ℕ)) + (uR ^ (2 : ℕ))) / (4 : ℝ)) - ((((Real.sqrt (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ))) + (((((((1 : ℝ) / 2) - (Real.sqrt (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ)))) + (Real.sqrt ((((1 : ℝ) / 2) - (Real.sqrt (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / ((2 : ℝ) * ((1 : ℝ) / 2)))) * (uR - uL)) / (2 : ℝ))))))
```

### s2_entropy_stability_ref_sqrt

scheme `roe-harten-fix`, check `entropy_stability` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean); semi-discrete inequality only, time stepping not certified"; bears on: selects_entropy_solution_semidiscrete (SUFFICIENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all real uL, uR:
    then all of:
      - 0 ≤ ((uL + uR) / 2)^2
      - 0 ≤ (1/2 - sqrt(((uL + uR) / 2)^2))^2
```

Lean:

```lean
∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((1 : ℝ) / 2) - (Real.sqrt (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

## rusanov: Rusanov (local Lax-Friedrichs), Burgers

### s3_consistency_0

scheme `rusanov`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (u^2 + u^2) / 4 - (sqrt(u^2) + sqrt(u^2) + sqrt((sqrt(u^2) - sqrt(u^2))^2)) / 4 · (u - u) = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((((q 0) ^ (2 : ℕ)) + ((q 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((q 0) ^ (2 : ℕ))) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((q 0) ^ (2 : ℕ))) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((q 0) - (q 0)))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s3_consistency_0_sqrt

scheme `rusanov`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then all of:
      - 0 ≤ u^2
      - 0 ≤ (sqrt(u^2) - sqrt(u^2))^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((q 0) ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt ((q 0) ^ (2 : ℕ))) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

### s3_conservation_0

scheme `rusanov`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((u_j^2 + u_{j+1}^2) / 4 - (sqrt(u_j^2) + sqrt(u_{j+1}^2) + sqrt((sqrt(u_j^2) - sqrt(u_{j+1}^2))^2)) / 4 · (u_{j+1} - u_j) - ((u_{j-1}^2 + u_j^2) / 4 - (sqrt(u_{j-1}^2) + sqrt(u_j^2) + sqrt((sqrt(u_{j-1}^2) - sqrt(u_j^2))^2)) / 4 · (u_j - u_{j-1}))) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((q0 0) ^ (2 : ℕ))) + (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((q0 0) ^ (2 : ℕ))) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((qp1 0) - (q0 0)))) - (((((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((qm1 0) ^ (2 : ℕ))) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((qm1 0) ^ (2 : ℕ))) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((q0 0) - (qm1 0))))))) - q0 0)
```

### s3_conservation_0_sqrt

scheme `rusanov`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ u_j^2
      - 0 ≤ u_{j+1}^2
      - 0 ≤ (sqrt(u_j^2) - sqrt(u_{j+1}^2))^2
      - 0 ≤ u_{j-1}^2
      - 0 ≤ (sqrt(u_{j-1}^2) - sqrt(u_j^2))^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((q0 0) ^ (2 : ℕ)) ∧ 0 ≤ ((qp1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt ((q0 0) ^ (2 : ℕ))) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) ^ (2 : ℕ)) ∧ 0 ≤ ((qm1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt ((qm1 0) ^ (2 : ℕ))) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

### s3_monotonicity_0

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_1

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + -1 / 2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_2

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_3

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_4

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -2 · w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_5

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_6

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_7

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_8

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_9

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_10

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -2 · w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_11

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_12

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_13

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_14

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_15

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_16

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1/2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_17

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_18

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_19

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_20

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_21

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_22

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1/2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_23

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_24

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_25

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + -1 / 2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_26

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_27

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_28

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -2 · w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_29

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_30

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_31

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_32

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_33

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_34

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -2 · w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_35

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_36

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_37

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_38

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_39

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_40

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_41

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_42

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_43

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_44

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_45

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_46

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_47

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_48

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_49

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_50

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_51

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_52

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 2 · w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_53

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_54

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_55

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + 1/2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_56

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_57

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_58

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 2 · w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_59

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_60

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_61

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_62

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_63

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_64

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_65

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_66

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_67

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_68

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_69

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_70

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_71

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_72

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_73

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_74

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_75

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_76

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 2 · w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_77

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_78

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_79

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + 1/2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_80

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_81

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_82

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 2 · w_0 + -1 / 2 · w_m1 + -1 / 2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_83

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + -1 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_84

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 3/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_85

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_86

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_87

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_88

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + -1 / 2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_89

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_90

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -1 / 2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_91

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_92

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

### s3_monotonicity_93

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -1 / 2 · w_0 + 1/2 · w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1)
```

### s3_monotonicity_94

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0 + -1 / 2 · w_m1 + 1/2 · w_p1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ))
```

### s3_monotonicity_95

scheme `rusanov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_0 + w_m1
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 1/2 · w_0 + -3 / 2 · w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1)
```

## godunov: Godunov (exact Riemann solver), Burgers: F = ((p - q + |p + q|)/2)^2/2 with p = max(uL, 0), q = min(uR, 0), the square of max(|p|, |q|) halved; written so on the identities flux-equality-godunov-square-form and flux-equality-godunov-max-form-square-form

### s4_consistency_0

scheme `godunov`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (((u + sqrt(u^2)) / 2 - (u - sqrt(u^2)) / 2 + sqrt(((u + sqrt(u^2)) / 2 + (u - sqrt(u^2)) / 2)^2)) / 2)^2 / 2 = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((((((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) - (((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s4_consistency_0_sqrt

scheme `godunov`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then all of:
      - 0 ≤ u^2
      - 0 ≤ ((u + sqrt(u^2)) / 2 + (u - sqrt(u^2)) / 2)^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((q 0) ^ (2 : ℕ)) ∧ 0 ≤ (((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))
```

### s4_conservation_0

scheme `godunov`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((((u_j + sqrt(u_j^2)) / 2 - (u_{j+1} - sqrt(u_{j+1}^2)) / 2 + sqrt(((u_j + sqrt(u_j^2)) / 2 + (u_{j+1} - sqrt(u_{j+1}^2)) / 2)^2)) / 2)^2 / 2 - (((u_{j-1} + sqrt(u_{j-1}^2)) / 2 - (u_j - sqrt(u_j^2)) / 2 + sqrt(((u_{j-1} + sqrt(u_{j-1}^2)) / 2 + (u_j - sqrt(u_j^2)) / 2)^2)) / 2)^2 / 2) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((((((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) - (((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - ((((((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) - (((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))))) - q0 0)
```

### s4_conservation_0_sqrt

scheme `godunov`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ u_j^2
      - 0 ≤ u_{j+1}^2
      - 0 ≤ ((u_j + sqrt(u_j^2)) / 2 + (u_{j+1} - sqrt(u_{j+1}^2)) / 2)^2
      - 0 ≤ u_{j-1}^2
      - 0 ≤ ((u_{j-1} + sqrt(u_{j-1}^2)) / 2 + (u_j - sqrt(u_j^2)) / 2)^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((q0 0) ^ (2 : ℕ)) ∧ 0 ≤ ((qp1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((qm1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))
```

### s4_monotonicity_0

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s4_monotonicity_1

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s4_monotonicity_2

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_3

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_4

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s4_monotonicity_5

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_6

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_7

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s4_monotonicity_8

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_9

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_10

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s4_monotonicity_11

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s4_monotonicity_12

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s4_monotonicity_13

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s4_monotonicity_14

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_15

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_16

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s4_monotonicity_17

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_0 + w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_18

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s4_monotonicity_19

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s4_monotonicity_20

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s4_monotonicity_21

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_22

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s4_monotonicity_23

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -w_0 + (-w_p1)
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s4_monotonicity_24

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s4_monotonicity_25

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s4_monotonicity_26

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_27

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_28

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s4_monotonicity_29

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_30

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s4_monotonicity_31

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s4_monotonicity_32

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ w_0 + w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s4_monotonicity_33

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s4_monotonicity_34

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s4_monotonicity_35

scheme `godunov`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ w_m1
  if 0 ≤ -w_0 + (-w_m1)
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

## godunov-max-form: Godunov, Burgers, in its max form F = max(f(max(uL, 0)), f(min(uR, 0))) with max(a, b) = (a + b + |a - b|)/2: the same flux as the godunov row (flux-equality-godunov-max-form-square-form), kept because its verdicts differ: how the flux is written moves them

### s5_consistency_0

scheme `godunov-max-form`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (((u + sqrt(u^2)) / 2)^2 / 2 + ((u - sqrt(u^2)) / 2)^2 / 2 + sqrt((((u + sqrt(u^2)) / 2)^2 / 2 - ((u - sqrt(u^2)) / 2)^2 / 2)^2)) / 2 = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((((((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) + (((((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) + (Real.sqrt (((((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - (((((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s5_consistency_0_sqrt

scheme `godunov-max-form`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then all of:
      - 0 ≤ u^2
      - 0 ≤ (((u + sqrt(u^2)) / 2)^2 / 2 - ((u - sqrt(u^2)) / 2)^2 / 2)^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((q 0) ^ (2 : ℕ)) ∧ 0 ≤ (((((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - (((((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) ^ (2 : ℕ))
```

### s5_conservation_0

scheme `godunov-max-form`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((((u_j + sqrt(u_j^2)) / 2)^2 / 2 + ((u_{j+1} - sqrt(u_{j+1}^2)) / 2)^2 / 2 + sqrt((((u_j + sqrt(u_j^2)) / 2)^2 / 2 - ((u_{j+1} - sqrt(u_{j+1}^2)) / 2)^2 / 2)^2)) / 2 - (((u_{j-1} + sqrt(u_{j-1}^2)) / 2)^2 / 2 + ((u_j - sqrt(u_j^2)) / 2)^2 / 2 + sqrt((((u_{j-1} + sqrt(u_{j-1}^2)) / 2)^2 / 2 - ((u_j - sqrt(u_j^2)) / 2)^2 / 2)^2)) / 2) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((((((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) + (((((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) + (Real.sqrt (((((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - (((((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) - ((((((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) + (((((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) + (Real.sqrt (((((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - (((((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - q0 0)
```

### s5_conservation_0_sqrt

scheme `godunov-max-form`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ u_j^2
      - 0 ≤ u_{j+1}^2
      - 0 ≤ (((u_j + sqrt(u_j^2)) / 2)^2 / 2 - ((u_{j+1} - sqrt(u_{j+1}^2)) / 2)^2 / 2)^2
      - 0 ≤ u_{j-1}^2
      - 0 ≤ (((u_{j-1} + sqrt(u_{j-1}^2)) / 2)^2 / 2 - ((u_j - sqrt(u_j^2)) / 2)^2 / 2)^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((q0 0) ^ (2 : ℕ)) ∧ 0 ≤ ((qp1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - (((((qp1 0) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((qm1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((((((qm1 0) + (Real.sqrt ((qm1 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) - (((((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ))) ^ (2 : ℕ))
```

### s5_monotonicity_0

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_1

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s5_monotonicity_2

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_3

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_4

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_5

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_6

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_7

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s5_monotonicity_8

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_9

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_10

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_11

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s5_monotonicity_12

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_13

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_14

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_15

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_16

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s5_monotonicity_17

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_18

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_19

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_20

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_21

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_22

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s5_monotonicity_23

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ w_p1
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_24

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_25

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s5_monotonicity_26

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_27

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_28

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s5_monotonicity_29

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_30

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_31

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_32

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_33

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_34

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_35

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ w_p1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_36

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_37

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s5_monotonicity_38

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_39

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_40

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ))
```

### s5_monotonicity_41

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_42

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_43

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_44

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s5_monotonicity_45

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_46

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_47

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s5_monotonicity_48

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_49

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_50

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_51

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_52

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s5_monotonicity_53

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_54

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_55

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_56

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_57

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_58

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s5_monotonicity_59

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ -1 / 2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_60

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_m1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_m1)
```

### s5_monotonicity_61

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_62

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ -1 / 2 · w_0^2 + 1/2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s5_monotonicity_63

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_64

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s5_monotonicity_65

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ w_m1
  if 0 ≤ 1/2 · w_0^2 + -1 / 2 · w_m1^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ (v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ) + ((-1 : ℝ) / 2) * v_w_m1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s5_monotonicity_66

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_67

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((1 : ℝ))
```

### s5_monotonicity_68

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ -1 / 2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

### s5_monotonicity_69

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s5_monotonicity_70

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ w_0 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + (1 : ℝ))
```

### s5_monotonicity_71

scheme `godunov-max-form`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_p1
  if 0 ≤ 1/2 · w_p1^2
  if 0 ≤ -w_m1
  if 0 ≤ 1/2 · w_0^2
  if 0 ≤ -w_m1 + 1
  if 0 ≤ w_m1 + 1
  if 0 ≤ -w_0 + 1
  if 0 ≤ w_0 + 1
  if 0 ≤ -w_p1 + 1
  if 0 ≤ w_p1 + 1
  if 0 ≤ lam
  then 0 ≤ -w_p1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (((1 : ℝ) / 2) * v_w_p1 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 ^ (2 : ℕ)) → 0 ≤ ((-1 : ℝ) * v_w_m1 + (1 : ℝ)) → 0 ≤ (v_w_m1 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_0 + (1 : ℝ)) → 0 ≤ (v_w_0 + (1 : ℝ)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + (1 : ℝ)) → 0 ≤ (v_w_p1 + (1 : ℝ)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_p1)
```

## broken-nonconservative: BROKEN: non-conservative upwind for Burgers, u_t + u u_x = 0 discretized directly

### s6_conservation_0

scheme `broken-nonconservative`, check `conservation` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
it is not the case that:
  for all real lam:
    if 0 < lam
    then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((u_j + sqrt(u_j^2)) / 2 · (u_j - u_{j-1}) + (u_j - sqrt(u_j^2)) / 2 · (u_{j+1} - u_j)) - u_j)
```

Lean:

```lean
¬ (∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((((q0 0) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) * ((q0 0) - (qm1 0))) + ((((q0 0) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) / (2 : ℝ)) * ((qp1 0) - (q0 0)))))) - q0 0))
```

### s6_conservation_0_sqrt

scheme `broken-nonconservative`, check `conservation` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then 0 ≤ u_j^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((q0 0) ^ (2 : ℕ))
```

### s6_monotonicity_0

scheme `broken-nonconservative`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), monotone_under_cfl (EQUIVALENT), selects_entropy_solution (SUFFICIENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ w_0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0)
```

### s6_monotonicity_1

scheme `broken-nonconservative`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), monotone_under_cfl (EQUIVALENT), selects_entropy_solution (SUFFICIENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -2 · w_0 + w_m1 + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + v_w_m1 + (1 : ℝ))
```

### s6_monotonicity_2

scheme `broken-nonconservative`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), monotone_under_cfl (EQUIVALENT), selects_entropy_solution (SUFFICIENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ w_0
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s6_monotonicity_3

scheme `broken-nonconservative`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), monotone_under_cfl (EQUIVALENT), selects_entropy_solution (SUFFICIENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (0)
```

### s6_monotonicity_4

scheme `broken-nonconservative`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), monotone_under_cfl (EQUIVALENT), selects_entropy_solution (SUFFICIENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ 2 · w_0 + (-w_p1) + 1
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1 + (1 : ℝ))
```

### s6_monotonicity_5

scheme `broken-nonconservative`, check `monotonicity` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean, per cell; cover in exact Python)"; bears on: correct_shock_speed (SUFFICIENT), monotone_under_cfl (EQUIVALENT), selects_entropy_solution (SUFFICIENT)

Statement:

```text
for all real lam, w_0, w_m1, w_p1:
  if 0 ≤ -w_0
  if 0 ≤ -w_m1 + 1/3
  if 0 ≤ w_m1 + 1/3
  if 0 ≤ -w_0 + 1/3
  if 0 ≤ w_0 + 1/3
  if 0 ≤ -w_p1 + 1/3
  if 0 ≤ w_p1 + 1/3
  if 0 ≤ lam
  then 0 ≤ -w_0
```

Lean:

```lean
∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0)
```

## broken-roe-no-entropy-fix: BROKEN: Roe (Murman) flux for Burgers without an entropy fix

### s7_consistency_0

scheme `broken-roe-no-entropy-fix`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (u^2 + u^2) / 4 - sqrt(((u + u) / 2)^2) · (u - u) / 2 = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((((q 0) ^ (2 : ℕ)) + ((q 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ))) * ((q 0) - (q 0))) / (2 : ℝ))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s7_consistency_0_sqrt

scheme `broken-roe-no-entropy-fix`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then 0 ≤ ((u + u) / 2)^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((((q 0) + (q 0)) / (2 : ℝ)) ^ (2 : ℕ))
```

### s7_conservation_0

scheme `broken-roe-no-entropy-fix`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((u_j^2 + u_{j+1}^2) / 4 - sqrt(((u_j + u_{j+1}) / 2)^2) · (u_{j+1} - u_j) / 2 - ((u_{j-1}^2 + u_j^2) / 4 - sqrt(((u_{j-1} + u_j) / 2)^2) · (u_j - u_{j-1}) / 2)) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ))) * ((qp1 0) - (q0 0))) / (2 : ℝ))) - (((((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ))) * ((q0 0) - (qm1 0))) / (2 : ℝ)))))) - q0 0)
```

### s7_conservation_0_sqrt

scheme `broken-roe-no-entropy-fix`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT), correct_shock_speed (required by its monotonicity, tvd_harten rows), selects_entropy_solution (required by its monotonicity row)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ ((u_j + u_{j+1}) / 2)^2
      - 0 ≤ ((u_{j-1} + u_j) / 2)^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((((q0 0) + (qp1 0)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((qm1 0) + (q0 0)) / (2 : ℝ)) ^ (2 : ℕ))
```

### s7_entropy_stability_ref

scheme `broken-roe-no-entropy-fix`, check `entropy_stability` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean); semi-discrete inequality only, time stepping not certified"; bears on: entropy_stable_tadmor (EQUIVALENT), selects_entropy_solution_semidiscrete (SUFFICIENT)

Statement:

```text
it is not the case that:
  for all real lam:
    if 0 < lam
    for all real uL, uR:
      then 0 ≤ 2 · uR · 2 / 2^2 · (uR^2 / 2) - uR^3 / 3 - (2 · uL · 2 / 2^2 · (uL^2 / 2) - uL^3 / 3) - (2 · uR · 2 / 2^2 - 2 · uL · 2 / 2^2) · ((uL^2 + uR^2) / 4 - sqrt(((uL + uR) / 2)^2) · (uR - uL) / 2)
```

Lean:

```lean
¬ (∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ ((((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uR ^ (2 : ℕ)) / (2 : ℝ))) - ((uR ^ (3 : ℕ)) / (3 : ℝ))) - ((((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uL ^ (2 : ℕ)) / (2 : ℝ))) - ((uL ^ (3 : ℕ)) / (3 : ℝ)))) - ((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) - ((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ)))) * ((((uL ^ (2 : ℕ)) + (uR ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ))) * (uR - uL)) / (2 : ℝ))))))
```

### s7_entropy_stability_ref_sqrt

scheme `broken-roe-no-entropy-fix`, check `entropy_stability` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean); semi-discrete inequality only, time stepping not certified"; bears on: entropy_stable_tadmor (EQUIVALENT), selects_entropy_solution_semidiscrete (SUFFICIENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all real uL, uR:
    then 0 ≤ ((uL + uR) / 2)^2
```

Lean:

```lean
∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ (((uL + uR) / (2 : ℝ)) ^ (2 : ℕ))
```

### s7_monotonicity_ref

scheme `broken-roe-no-entropy-fix`, check `monotonicity` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
it is not the case that:
  for all real lam:
    if 0 < lam
    then MonotoneOn3((x) ↦ 0 ≤ -lam · x + 1 ∧ 0 ≤ lam · x + 1, (um1, u0, up1) ↦ u0 - lam · ((u0^2 + up1^2) / 4 - sqrt(((u0 + up1) / 2)^2) · (up1 - u0) / 2 - ((um1^2 + u0^2) / 4 - sqrt(((um1 + u0) / 2)^2) · (u0 - um1) / 2)))
```

Lean:

```lean
¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((u0 + up1) / (2 : ℝ)) ^ (2 : ℕ))) * (up1 - u0)) / (2 : ℝ))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((um1 + u0) / (2 : ℝ)) ^ (2 : ℕ))) * (u0 - um1)) / (2 : ℝ))))))))
```

### s7_monotonicity_ref_sqrt

scheme `broken-roe-no-entropy-fix`, check `monotonicity` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: correct_shock_speed (SUFFICIENT), selects_entropy_solution (SUFFICIENT), monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all real um1, u0, up1:
    then all of:
      - 0 ≤ ((u0 + up1) / 2)^2
      - 0 ≤ ((um1 + u0) / 2)^2
```

Lean:

```lean
∀ lam : ℝ, 0 < lam → ∀ um1 u0 up1 : ℝ, 0 ≤ (((u0 + up1) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ (((um1 + u0) / (2 : ℝ)) ^ (2 : ℕ))
```

### s7_steady_nonentropy_step_ref

scheme `broken-roe-no-entropy-fix`, check `steady_nonentropy_step` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: selects_entropy_solution (NECESSARY)

Statement:

```text
all of:
  - all of:
      - -1 < 1
      - -1 < 1
  - for all real lam:
      if 0 < lam
      then all of:
        - -1 - lam · (((-1)^2 + (-1)^2) / 4 - sqrt(((-1 + (-1)) / 2)^2) · (-1 - (-1)) / 2 - (((-1)^2 + (-1)^2) / 4 - sqrt(((-1 + (-1)) / 2)^2) · (-1 - (-1)) / 2)) = -1
        - 1 - lam · ((1^2 + 1^2) / 4 - sqrt(((1 + 1) / 2)^2) · (1 - 1) / 2 - ((1^2 + 1^2) / 4 - sqrt(((1 + 1) / 2)^2) · (1 - 1) / 2)) = 1
        - -1 - lam · (((-1)^2 + 1^2) / 4 - sqrt(((-1 + 1) / 2)^2) · (1 - (-1)) / 2 - (((-1)^2 + (-1)^2) / 4 - sqrt(((-1 + (-1)) / 2)^2) · (-1 - (-1)) / 2)) = -1
        - 1 - lam · ((1^2 + 1^2) / 4 - sqrt(((1 + 1) / 2)^2) · (1 - 1) / 2 - (((-1)^2 + 1^2) / 4 - sqrt(((-1 + 1) / 2)^2) · (1 - (-1)) / 2)) = 1
```

Lean:

```lean
((-1 : ℝ) < (1 : ℝ) ∧ ((-1 : ℝ)) < ((1 : ℝ))) ∧ ∀ lam : ℝ, 0 < lam → ((-1 : ℝ) - (lam * ((((((-1 : ℝ) ^ (2 : ℕ)) + ((-1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (-1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((-1 : ℝ) - (-1 : ℝ))) / (2 : ℝ))) - (((((-1 : ℝ) ^ (2 : ℕ)) + ((-1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (-1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((-1 : ℝ) - (-1 : ℝ))) / (2 : ℝ)))))) = (-1 : ℝ) ∧ ((1 : ℝ) - (lam * ((((((1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (1 : ℝ))) / (2 : ℝ))) - (((((1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (1 : ℝ))) / (2 : ℝ)))))) = (1 : ℝ) ∧ ((-1 : ℝ) - (lam * ((((((-1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (-1 : ℝ))) / (2 : ℝ))) - (((((-1 : ℝ) ^ (2 : ℕ)) + ((-1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (-1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((-1 : ℝ) - (-1 : ℝ))) / (2 : ℝ)))))) = (-1 : ℝ) ∧ ((1 : ℝ) - (lam * ((((((1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (1 : ℝ))) / (2 : ℝ))) - (((((-1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (-1 : ℝ))) / (2 : ℝ)))))) = (1 : ℝ)
```

### s7_steady_nonentropy_step_ref_sqrt

scheme `broken-roe-no-entropy-fix`, check `steady_nonentropy_step` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: selects_entropy_solution (NECESSARY)

Statement:

```text
for all real lam:
  if 0 < lam
  then all of:
    - 0 ≤ ((-1 + (-1)) / 2)^2
    - 0 ≤ ((1 + 1) / 2)^2
    - 0 ≤ ((-1 + 1) / 2)^2
```

Lean:

```lean
∀ lam : ℝ, 0 < lam → 0 ≤ ((((-1 : ℝ) + (-1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((-1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))
```

### s7_steady_nonentropy_step_semidiscrete_ref

scheme `broken-roe-no-entropy-fix`, check `steady_nonentropy_step_semidiscrete` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: selects_entropy_solution_semidiscrete (NECESSARY)

Statement:

```text
all of:
  - all of:
      - -1 < 1
      - -1 < 1
  - for all real lam:
      if 0 < lam
      then all of:
        - ((-1)^2 + 1^2) / 4 - sqrt(((-1 + 1) / 2)^2) · (1 - (-1)) / 2 = ((-1)^2 + (-1)^2) / 4 - sqrt(((-1 + (-1)) / 2)^2) · (-1 - (-1)) / 2
        - (1^2 + 1^2) / 4 - sqrt(((1 + 1) / 2)^2) · (1 - 1) / 2 = ((-1)^2 + 1^2) / 4 - sqrt(((-1 + 1) / 2)^2) · (1 - (-1)) / 2
```

Lean:

```lean
((-1 : ℝ) < (1 : ℝ) ∧ ((-1 : ℝ)) < ((1 : ℝ))) ∧ ∀ lam : ℝ, 0 < lam → (((((-1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (-1 : ℝ))) / (2 : ℝ))) = (((((-1 : ℝ) ^ (2 : ℕ)) + ((-1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (-1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((-1 : ℝ) - (-1 : ℝ))) / (2 : ℝ))) ∧ (((((1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (1 : ℝ))) / (2 : ℝ))) = (((((-1 : ℝ) ^ (2 : ℕ)) + ((1 : ℝ) ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt ((((-1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))) * ((1 : ℝ) - (-1 : ℝ))) / (2 : ℝ)))
```

### s7_steady_nonentropy_step_semidiscrete_ref_sqrt

scheme `broken-roe-no-entropy-fix`, check `steady_nonentropy_step_semidiscrete` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: selects_entropy_solution_semidiscrete (NECESSARY)

Statement:

```text
for all real lam:
  if 0 < lam
  then all of:
    - 0 ≤ ((-1 + 1) / 2)^2
    - 0 ≤ ((-1 + (-1)) / 2)^2
    - 0 ≤ ((1 + 1) / 2)^2
```

Lean:

```lean
∀ lam : ℝ, 0 < lam → 0 ≤ ((((-1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((-1 : ℝ) + (-1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ)) ∧ 0 ≤ ((((1 : ℝ) + (1 : ℝ)) / (2 : ℝ)) ^ (2 : ℕ))
```

## broken-rusanov-wide-cfl: BROKEN: Rusanov for Burgers claimed monotone for dt/dx*max|u| <= 1 (the sharp bound is 1/3)

### s8_consistency_0

scheme `broken-rusanov-wide-cfl`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then (u^2 + u^2) / 4 - (sqrt(u^2) + sqrt(u^2) + sqrt((sqrt(u^2) - sqrt(u^2))^2)) / 4 · (u - u) = u^2 / 2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((((q 0) ^ (2 : ℕ)) + ((q 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((q 0) ^ (2 : ℕ))) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((q 0) ^ (2 : ℕ))) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((q 0) - (q 0)))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ))
```

### s8_consistency_0_sqrt

scheme `broken-rusanov-wide-cfl`, check `consistency` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u:
    then all of:
      - 0 ≤ u^2
      - 0 ≤ (sqrt(u^2) - sqrt(u^2))^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((q 0) ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt ((q 0) ^ (2 : ℕ))) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

### s8_conservation_0

scheme `broken-rusanov-wide-cfl`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · ((u_j^2 + u_{j+1}^2) / 4 - (sqrt(u_j^2) + sqrt(u_{j+1}^2) + sqrt((sqrt(u_j^2) - sqrt(u_{j+1}^2))^2)) / 4 · (u_{j+1} - u_j) - ((u_{j-1}^2 + u_j^2) / 4 - (sqrt(u_{j-1}^2) + sqrt(u_j^2) + sqrt((sqrt(u_{j-1}^2) - sqrt(u_j^2))^2)) / 4 · (u_j - u_{j-1}))) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((q0 0) ^ (2 : ℕ))) + (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((q0 0) ^ (2 : ℕ))) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((qp1 0) - (q0 0)))) - (((((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((qm1 0) ^ (2 : ℕ))) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((qm1 0) ^ (2 : ℕ))) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((q0 0) - (qm1 0))))))) - q0 0)
```

### s8_conservation_0_sqrt

scheme `broken-rusanov-wide-cfl`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:
    then all of:
      - 0 ≤ u_j^2
      - 0 ≤ u_{j+1}^2
      - 0 ≤ (sqrt(u_j^2) - sqrt(u_{j+1}^2))^2
      - 0 ≤ u_{j-1}^2
      - 0 ≤ (sqrt(u_{j-1}^2) - sqrt(u_j^2))^2
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((q0 0) ^ (2 : ℕ)) ∧ 0 ≤ ((qp1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt ((q0 0) ^ (2 : ℕ))) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) ^ (2 : ℕ)) ∧ 0 ≤ ((qm1 0) ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt ((qm1 0) ^ (2 : ℕ))) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) ^ (2 : ℕ))
```

### s8_monotonicity_ref

scheme `broken-rusanov-wide-cfl`, check `monotonicity` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: monotone_under_cfl (EQUIVALENT)

Statement:

```text
it is not the case that:
  for all real lam:
    if 0 < lam
    then MonotoneOn3((x) ↦ 0 ≤ -lam · x + 1 ∧ 0 ≤ lam · x + 1, (um1, u0, up1) ↦ u0 - lam · ((u0^2 + up1^2) / 4 - (sqrt(u0^2) + sqrt(up1^2) + sqrt((sqrt(u0^2) - sqrt(up1^2))^2)) / 4 · (up1 - u0) - ((um1^2 + u0^2) / 4 - (sqrt(um1^2) + sqrt(u0^2) + sqrt((sqrt(um1^2) - sqrt(u0^2))^2)) / 4 · (u0 - um1))))
```

Lean:

```lean
¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1))))))))
```

### s8_monotonicity_ref_sqrt

scheme `broken-rusanov-wide-cfl`, check `monotonicity` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: monotone_under_cfl (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  for all real um1, u0, up1:
    then all of:
      - 0 ≤ u0^2
      - 0 ≤ up1^2
      - 0 ≤ (sqrt(u0^2) - sqrt(up1^2))^2
      - 0 ≤ um1^2
      - 0 ≤ (sqrt(um1^2) - sqrt(u0^2))^2
```

Lean:

```lean
∀ lam : ℝ, 0 < lam → ∀ um1 u0 up1 : ℝ, 0 ≤ (u0 ^ (2 : ℕ)) ∧ 0 ≤ (up1 ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)) ∧ 0 ≤ (um1 ^ (2 : ℕ)) ∧ 0 ≤ (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ))
```

## broken-scaled-flux: BROKEN: Lax-Friedrichs for Burgers with the physical flux scaled by 1.01

### s9_consistency_0

scheme `broken-scaled-flux`, check `consistency` (REFUTED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: consistent (EQUIVALENT)

Statement:

```text
it is not the case that:
  for all real lam:
    if 0 < lam
    for all states u:
      then 101/100 · (u^2 + u^2) / 4 - (u - u) / (2 · lam) = u^2 / 2
```

Lean:

```lean
¬ (∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((((101 : ℝ) / 100) * (((q 0) ^ (2 : ℕ)) + ((q 0) ^ (2 : ℕ)))) / (4 : ℝ)) - (((q 0) - (q 0)) / ((2 : ℝ) * lam))) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ)))
```

### s9_conservation_0

scheme `broken-scaled-flux`, check `conservation` (VERIFIED in exact Python), label if every theorem of this check's group is accepted: "proven (Lean)"; bears on: conservative (EQUIVALENT)

Statement:

```text
for all real lam:
  if 0 < lam
  then Conserves((u) ↦ True, (u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}) ↦ u_j - lam · (101/100 · (u_j^2 + u_{j+1}^2) / 4 - (u_{j+1} - u_j) / (2 · lam) - (101/100 · (u_{j-1}^2 + u_j^2) / 4 - (u_j - u_{j-1}) / (2 · lam))) - u_j)
```

Lean:

```lean
∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((101 : ℝ) / 100) * (((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ)))) / (4 : ℝ)) - (((qp1 0) - (q0 0)) / ((2 : ℝ) * lam))) - (((((101 : ℝ) / 100) * (((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ)))) / (4 : ℝ)) - (((q0 0) - (qm1 0)) / ((2 : ℝ) * lam)))))) - q0 0)
```
