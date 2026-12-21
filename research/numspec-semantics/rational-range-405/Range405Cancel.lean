namespace NumSpec.Edge

-- With n = 0 the gap is a multiple of P, so its size alone forces cancellation.
private theorem r405CancelStationary {k M P h X A G W : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (mu : M ≤ 2^24)
    (pl : 2^82 ≤ P) (mesh : 2^82 ∣ P) (hp : 0 < h) (hu : h < 2010*M)
    (tiny : |G| < 2^30) (gap : 5*G = P*(A*P+10*k*h*X))
    (hw : W = h*(A*P+10*k*h*X)) :
    G = 0 ∧ W = 0 ∧ 2^18 ∣ X := by
  have dvd : P ∣ 5*G := ⟨_, gap⟩
  rw [abs_lt] at tiny
  have zero : 5*G = 0 := Int.eq_zero_of_dvd_of_natAbs_lt_natAbs dvd (by omega)
  have inner : A*P+10*k*h*X = 0 :=
    (mul_eq_zero.mp (gap.symm.trans zero)).resolve_left (by omega)
  refine ⟨by omega, by rw [hw, inner, mul_zero], ?_⟩
  have kp : 0 < k := by omega
  have bound : h ≤ 2010*2^24 := by omega
  have small : 2^37*(10*k*h) < 2^101 := by
    linarith only [mul_le_mul ku bound hp.le (by decide)]
  apply r423CancelMesh (A := A) (by positivity) small mesh (by decide)
  linarith only [inner]

theorem compactDyadic_405_cancel {k M P h n e X A β G j i m W : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (ml : 1 ≤ M) (mu : M ≤ 2^24)
    (scale : M*P = 2^106) (mesh : 2^82 ∣ P)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (hu : h < 2010*M)
    (np : 0 ≤ n) (nu : n < 2^46)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| < 2^30)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) :
    0 < h*P-e*n ∧
    (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)) ∧
    (5 ∣ W-e*32*((M*n)*(M*n))) ∧
    (|W| < 2 → W = 0 ∧ 5 ∣ n ∧ n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) ∧
    (n = 0 → G = 0 ∧ W = 0 ∧ 2^18 ∣ X) := by
  have pl : 2^82 ≤ P := by
    apply le_of_mul_le_mul_left _ (show 0 < M from ml)
    linarith only [scale, mu]
  have eq := r424SizeCancel side gap hw
  have res : W = 5*((-2*h*β+2*k*h*(i+3*h)+k*m*(2*h+2*i+m))*(h*P+e*n)
      + 2*n*h*k*j + 2*k*h^2*X) + e*32*((M*n)*(M*n)) := by
    rw [hw, ha, hb]
    ring
  refine ⟨?_, eq, ⟨_, sub_eq_iff_eq_add.mpr res⟩, ?_, ?_⟩
  · have lower := le_mul_of_one_le_left (show 0 ≤ P by omega) (show 1 ≤ h from hp)
    rcases side with rfl | rfl <;> linarith only [pl, lower, np, nu]
  · intro sw
    have zero := (r424RedSmall side sw res).1
    refine ⟨zero, r423CancelFive scale side hb ha (hw.symm.trans zero), ?_⟩
    rw [zero, mul_zero] at eq
    linarith only [eq]
  · rintro rfl
    apply r405CancelStationary (A := A) kl ku mu pl mesh hp hu tiny
    · rw [gap]
      ring
    · rw [hw]
      ring

end NumSpec.Edge
