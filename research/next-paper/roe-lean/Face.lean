import RoeProblem
import Mathlib.Topology.Algebra.Order.Field

/-!
# One face: wave speeds and momenta that are zero

The sign cases are proved where both wave speeds and the momentum of the neighbour are nonzero. The two theorems below fill
in the zeros, one face at a time. The middle cell, the depth of the neighbour, the bound `T` and the number on the other
side of the inequality are fixed arguments. Only the momentum of the neighbour moves, and all but at most three of its
values lie in an open sign case. So nothing about the other face is needed.
-/

namespace OneStep

/-- A continuous function that is nonnegative on an open set of numbers except perhaps at finitely many of them is
nonnegative on all of it. -/
theorem fill {G : ℝ → ℝ} (hG : Continuous G) {A N : Set ℝ} (hA : IsOpen A) (hN : N.Finite)
    (H : ∀ m ∈ A, m ∉ N → 0 ≤ G m) : ∀ m ∈ A, 0 ≤ G m := by
  intro m hm
  by_contra hneg
  obtain ⟨x, ⟨hxA, hx⟩, -, hxN⟩ := (dense_univ.diff_finite hN).inter_open_nonempty _
    (hA.inter (isOpen_lt hG continuous_const)) ⟨m, hm, not_le.1 hneg⟩
  exact absurd (H x hxA hxN) (not_le.2 hx)

/-- The momenta at which one of three quantities is zero, two of them strictly increasing. -/
theorem zeros_finite {u : ℝ → ℝ} (hu : Function.Injective u) (k : ℝ) :
    {m : ℝ | m = 0 ∨ u m - k = 0 ∨ u m + k = 0}.Finite := by
  have h1 : {m : ℝ | m = 0}.Subsingleton := fun a ha b hb => ha.trans hb.symm
  have h2 : {m : ℝ | u m - k = 0}.Subsingleton := fun a ha b hb => hu (by
    simp only [Set.mem_setOf_eq] at ha hb; linarith)
  have h3 : {m : ℝ | u m + k = 0}.Subsingleton := fun a ha b hb => hu (by
    simp only [Set.mem_setOf_eq] at ha hb; linarith)
  exact h1.finite.union (h2.finite.union h3.finite)

/-- **The right face.** `U2` is the middle cell and `h` the depth of its right neighbour. If `F ≤ φ` for every momentum `m`
for which the pair is admissible, the neighbour is slower than `T`, and `m` and both wave speeds are nonzero, then the
last three conditions can be dropped. -/
theorem right_face {g h T φ : ℝ} {U2 : State} (h2 : 0 < U2.1) (hh : 0 < h)
    (H : ∀ m, p.Pair g U2 (h, m) → p.speedAt g (h, m) < T → m ≠ 0 →
      uRoe U2.1 U2.2 h m - cRoe g U2.1 h ≠ 0 → uRoe U2.1 U2.2 h m + cRoe g U2.1 h ≠ 0 →
      0 ≤ φ - p.F g U2 (h, m)) :
    ∀ m, p.Pair g U2 (h, m) → p.speedAt g (h, m) < T → 0 ≤ φ - p.F g U2 (h, m) := by
  obtain ⟨d, n⟩ := U2
  simp only [pair_iff, speed_eq] at *
  have ha : 0 < √h := Real.sqrt_pos.2 hh
  have hb : 0 < √d := Real.sqrt_pos.2 h2
  have inj : Function.Injective fun m => uRoe d n h m := fun x y hxy => by
    simp only [uRoe] at hxy
    rw [div_left_inj' (by positivity), add_right_inj, div_left_inj' ha.ne'] at hxy
    exact hxy
  intro m h1 h2
  refine fill (G := fun m => φ - p.F g (d, n) (h, m))
    (A := {m | m / h - n / d < 2 * (√(g * d) + √(g * h)) ∧ |m / h| + √(g * h) < T}) ?_ ?_ (zeros_finite inj (cRoe g d h))
    (fun m hm hN => ?_) m ⟨h1, h2⟩
  · simp only [depth_flux, uRoe]; fun_prop
  · exact (isOpen_lt (f := fun m => m / h - n / d) (by fun_prop) continuous_const).inter
      (isOpen_lt (f := fun m => |m / h| + √(g * h)) (by fun_prop) continuous_const)
  · simp only [Set.mem_setOf_eq, not_or] at hN
    exact H m hm.1 hm.2 hN.1 hN.2.1 hN.2.2

/-- **The left face**, likewise: `h` is the depth of the left neighbour and `K` stands for `T/C1 - φ`. -/
theorem left_face {g h T K : ℝ} {U2 : State} (h2 : 0 < U2.1) (hh : 0 < h)
    (H : ∀ m, p.Pair g (h, m) U2 → p.speedAt g (h, m) < T → m ≠ 0 →
      uRoe h m U2.1 U2.2 - cRoe g h U2.1 ≠ 0 → uRoe h m U2.1 U2.2 + cRoe g h U2.1 ≠ 0 →
      0 ≤ K + p.F g (h, m) U2) :
    ∀ m, p.Pair g (h, m) U2 → p.speedAt g (h, m) < T → 0 ≤ K + p.F g (h, m) U2 := by
  obtain ⟨d, n⟩ := U2
  simp only [pair_iff, speed_eq] at *
  have ha : 0 < √h := Real.sqrt_pos.2 hh
  have hb : 0 < √d := Real.sqrt_pos.2 h2
  have inj : Function.Injective fun m => uRoe h m d n := fun x y hxy => by
    simp only [uRoe] at hxy
    rw [div_left_inj' (by positivity), add_left_inj, div_left_inj' ha.ne'] at hxy
    exact hxy
  intro m h1 h2
  refine fill (G := fun m => K + p.F g (h, m) (d, n))
    (A := {m | n / d - m / h < 2 * (√(g * h) + √(g * d)) ∧ |m / h| + √(g * h) < T}) ?_ ?_ (zeros_finite inj (cRoe g h d))
    (fun m hm hN => ?_) m ⟨h1, h2⟩
  · simp only [depth_flux, uRoe]; fun_prop
  · exact (isOpen_lt (f := fun m => n / d - m / h) (by fun_prop) continuous_const).inter
      (isOpen_lt (f := fun m => |m / h| + √(g * h)) (by fun_prop) continuous_const)
  · simp only [Set.mem_setOf_eq, not_or] at hN
    exact H m hm.1 hm.2 hN.1 hN.2.1 hN.2.2

/-! ## The numerical flux and the flux of the equations -/

/-- **Consistency.** Between two equal states of positive depth, both components of the numerical flux in the file are the
flux of the equations in the file. -/
theorem flux_consistent {g : ℝ} {U : State} (h : p.Positive g U) :
    p.numericalFlux.1.value (pairEnv g U U) = p.flux.1.value (cellEnv g U) ∧
      p.numericalFlux.2.value (pairEnv g U U) = p.flux.2.value (cellEnv g U) := by
  obtain ⟨d, m⟩ := U
  simp [p, Formula.value, pairEnv, cellEnv]

#print axioms right_face
#print axioms left_face
#print axioms flux_consistent
end OneStep
