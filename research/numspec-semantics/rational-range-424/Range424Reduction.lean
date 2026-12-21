namespace NumSpec.Edge

-- A signed square times 32 cannot be ±1 modulo five.
private theorem r424RedSmall {W e x q : ℤ} (side : e = -1 ∨ e = 1)
    (sw : |W| < 2) (res : W = 5*q + e*32*(x*x)) : W = 0 ∧ 5 ∣ x := by
  have sq : x*x % 5 = x%5 * (x%5) % 5 := Int.mul_emod _ _ _
  have cases : x%5 = 0 ∨ x%5 = 1 ∨ x%5 = 2 ∨ x%5 = 3 ∨ x%5 = 4 := by omega
  rw [abs_lt] at sw
  rcases cases with h | h | h | h | h <;> rw [h] at sq <;>
    rcases side with rfl | rfl <;> omega

private theorem r424RedResidues {k M P h n e X A β W g j Z : ℤ}
    (scale : M*P = 2^106) (side : e = -1 ∨ e = 1)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = 160*M^2*h*P+5*k*Z+32*M^2*n)
    (gap : -5*g = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) (sw : |W| < 2) :
    W = 0 ∧ 5 ∣ n ∧ k ∣ 32*(M*P)^2*h*P+g := by
  have res : W = 5*((32*M^2*h*P+k*Z)*(h*P+e*n)+2*n*h*k*j+2*k*h^2*X) +
      e*32*((M*n)*(M*n)) := by
    rw [hw, ha, hb]
    ring
  obtain ⟨zero, dvd⟩ := r424RedSmall side sw res
  refine ⟨zero, ?_, ?_⟩
  · have scaled : 5 ∣ n * 2^106 := by
      rw [← scale, ← mul_assoc, mul_comm n M]
      exact dvd_mul_of_dvd_left dvd P
    rw [Int.dvd_iff_emod_eq_zero, Int.mul_emod] at scaled
    norm_num at scaled
    omega
  · -- Cancel in the integer equality before reducing modulo k.
    refine ⟨-(Z*P^2+2*n*j*P-e*n^2+2*(h*P-e*n)*X), ?_⟩
    apply mul_left_cancel₀ (show (-5 : ℤ) ≠ 0 by decide)
    rw [mul_add, gap, ha, hb]
    ring

private theorem r424RedEliminate {k M P h n e X A β g j t : ℤ}
    (hp : 0 < h) (side : e = -1 ∨ e = 1) (hb : β = 5*k*j-16*M^2*P)
    (gap : -5*g = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (zero : A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0)
    (ht : t = -A-e*h*(2*β-5*k*h)) :
    n^2*t = 5*g*h^2 ∧
    10*k*n^2 ∣ e*(-32*M^2*P-5*k*h)*P*n^2+5*g*(h*P+e*n)-5*k*n^3 := by
  have eq : n^2*t = 5*g*h^2 := by
    calc
      _ = (h*P-e*n)*(A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) - h^2*(-5*g) := by
        rw [gap, ht]
        rcases side with rfl | rfl <;> ring
      _ = _ := by rw [zero]; ring
  -- Translating X removes the 10*k*j term from 2*β.
  have shift : 10*k*h^2*(X-e*j*P) =
      e*(-32*M^2*P-5*k*h)*P*h^2+t*(h*P+e*n)-5*k*h^2*n := by
    rw [← sub_eq_zero, ← zero, ht, hb]
    rcases side with rfl | rfl <;> ring
  refine ⟨eq, X-e*j*P, ?_⟩
  apply mul_left_cancel₀ (pow_ne_zero 2 hp.ne')
  calc
    _ = n^2*(e*(-32*M^2*P-5*k*h)*P*h^2-5*k*h^2*n) + 5*g*h^2*(h*P+e*n) := by ring
    _ = n^2*(10*k*h^2*(X-e*j*P)) := by rw [← eq, shift]; ring
    _ = _ := by ring

/-- Necessary integer tests for either sign of the scaled gap, given the size estimates. -/
theorem compactDyadic_424_reduction {k M P h n e X A β W g j i m : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 < n)
    (ip : 0 ≤ i) (mp : 0 ≤ m) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -5*h*(2*β-5*k*h)+5*k*h^2+10*k*h*i+5*k*m*(2*h+2*i+m)+32*M^2*n)
    (gap : -5*g = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X)
    (sw : |W| < 2) (sa : |A| ≤ (60*k*M+1)*h)
    (oddA : n % 2 = 1 → 2*|A| ≤ (25*k*M+2)*h) :
    W = 0 ∧ 5 ∣ n ∧ (k ∣ 32*(M*P)^2*h*P+g) ∧
    ∃ t : ℤ, n^2*t = 5*g*h^2 ∧
      5*k*h^2+32*M^2*n+5*e*t ≤ (5-e)*(60*k*M+1)*h ∧
      (n % 2 = 1 → 4*(5*k*h^2+32*M^2*n+5*e*t) ≤ (5-e)*(50*k*M+4)*h) ∧
      (10*k*n^2 ∣ e*(-32*M^2*P-5*k*h)*P*n^2+5*g*(h*P+e*n)-5*k*n^3) ∧
      (e = -1 → 10*k*h ∣ 6*h*(-32*M^2*P-5*k*h)-5*k*h^2-32*M^2*n-t) := by
  -- The size estimates already suffice without the lower bounds on M and n.
  have _ := ml
  have _ := np
  have expanded : A = 160*M^2*h*P +
      5*k*(-10*h*j+6*h^2+2*h*i+m*(2*h+2*i+m))+32*M^2*n := by
    rw [ha, hb]
    ring
  obtain ⟨zero, five, residue⟩ := r424RedResidues scale side hb expanded gap hw sw
  let t := -A-e*h*(2*β-5*k*h)
  obtain ⟨eq, integral⟩ := r424RedEliminate hp side hb gap (hw.symm.trans zero) (t := t) rfl
  have motion : 0 ≤ 10*k*h*i+5*k*m*(2*h+2*i+m) := by positivity
  have cost : 5*k*h^2+32*M^2*n+5*e*t + (10*k*h*i+5*k*m*(2*h+2*i+m)) =
      -e*(5-e)*A := by
    unfold t
    rw [ha]
    rcases side with rfl | rfl <;> ring
  refine ⟨zero, five, residue, t, eq, ?_, ?_, integral, ?_⟩
  · rcases side with rfl | rfl <;>
      linarith only [cost, motion, sa, le_abs_self A, neg_le_abs A]
  · intro odd
    rcases side with rfl | rfl <;>
      linarith only [cost, motion, oddA odd, le_abs_self A, neg_le_abs A]
  · intro left
    refine ⟨i-6*j, ?_⟩
    unfold t
    rw [ha, hb, fixed left, left]
    ring

end NumSpec.Edge
