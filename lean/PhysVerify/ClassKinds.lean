import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import PhysVerify.Harten

/-!
# Class theorems for two more claim kinds

The claim kinds `godunov_order_barrier` and `conservation_class` (physverify/schemes/class_theorems.py)
are statements about every scheme of a class; these are their meaning theorems.

* `second_moment_identity`: for weights `c` with `Σ c = 1` and `Σ j c = -ν`,
  `Σ j² c - ν² = Σ c (j + ν)²` (the variance of the offsets about the shift `-ν`).
* `godunov_order_barrier_meaning`: a linear scheme `v_i = Σ_k c_k u_{i + j_k}` with `c ≥ 0`,
  `Σ c = 1` and `Σ j c = -ν` (monotone and consistent with `u_t + a u_x = 0`, `ν = a Δt / Δx`)
  has `Σ j² c ≠ ν²`, so it is not second order, as soon as no offset is `-ν`: the scheme is
  then not the exact shift. For integer offsets that holds for every `ν` that is not an integer.
* `conservation_class_meaning`: a scheme in conservation form `v_i = u_i - λ (G_i - G_{i-1})`,
  with `G_i` the flux at `i + 1/2` computed in any way at all, keeps `Σ_i u_i` on the periodic
  grid.
-/

namespace PhysVerify.ClassKinds

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

omit [LinearOrder α] [IsStrictOrderedRing α] in
/-- The second moment of consistent weights about their shift. -/
theorem second_moment_identity {ι : Type*} (s : Finset ι) (j c : ι → α) (ν : α)
    (h1 : ∑ k ∈ s, c k = 1) (h2 : ∑ k ∈ s, j k * c k = -ν) :
    ∑ k ∈ s, j k ^ 2 * c k - ν ^ 2 = ∑ k ∈ s, c k * (j k + ν) ^ 2 := by
  have hs : ∑ k ∈ s, c k * (j k + ν) ^ 2 =
      ∑ k ∈ s, j k ^ 2 * c k + 2 * ν * ∑ k ∈ s, j k * c k + ν ^ 2 * ∑ k ∈ s, c k := by
    simp only [Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun k _ => by ring
  rw [hs, h1, h2]
  ring

/-- **Godunov's order barrier.** A monotone (`c ≥ 0`) linear scheme consistent with linear
advection (`Σ c = 1`, `Σ j c = -ν`) whose offsets all differ from `-ν` is not second order:
`Σ j² c ≠ ν²`. -/
theorem godunov_order_barrier_meaning {ι : Type*} (s : Finset ι) (j c : ι → α) (ν : α)
    (hν : ∀ k ∈ s, j k + ν ≠ 0) (hc : ∀ k ∈ s, 0 ≤ c k)
    (h1 : ∑ k ∈ s, c k = 1) (h2 : ∑ k ∈ s, j k * c k = -ν) :
    ∑ k ∈ s, j k ^ 2 * c k ≠ ν ^ 2 := by
  intro h
  have hz : ∑ k ∈ s, c k * (j k + ν) ^ 2 = 0 := by
    rw [← second_moment_identity s j c ν h1 h2, h, sub_self]
  have hall := (Finset.sum_eq_zero_iff_of_nonneg
    (fun k hk => mul_nonneg (hc k hk) (sq_nonneg (j k + ν)))).mp hz
  have h0 : ∀ k ∈ s, c k = 0 := fun k hk =>
    (mul_eq_zero.mp (hall k hk)).resolve_right (pow_ne_zero 2 (hν k hk))
  rw [Finset.sum_eq_zero h0] at h1
  exact zero_ne_one h1

omit [LinearOrder α] [IsStrictOrderedRing α] in
/-- **Every scheme in conservation form conserves.** On the periodic grid `ZMod N`, the update
`v_i = u_i - λ (G_i - G_{i-1})` keeps `Σ_i u_i` for every interface flux `G` (`G i` is the flux
at `i + 1/2`, computed from the data by any stencil and any formula: the sum telescopes). -/
theorem conservation_class_meaning {N : ℕ} [NeZero N] (G : ZMod N → α) (lam : α)
    (u : ZMod N → α) : ∑ i, (u i - lam * (G i - G (i - 1))) = ∑ i, u i := by
  have hG : ∑ i, lam * G (i - 1) = ∑ i, lam * G i := by
    have h := PhysVerify.Harten.sum_shift (fun i => lam * G (i - 1))
    simp only [add_sub_cancel_right] at h
    exact h.symm
  have e : ∀ i, u i - lam * (G i - G (i - 1)) = u i - (lam * G i - lam * G (i - 1)) :=
    fun i => by ring
  simp only [e]
  rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, hG, sub_self, sub_zero]

end PhysVerify.ClassKinds
