namespace NumSpec.Edge

-- Keep the motion term in the cost. Its coefficient leaves just M²n
-- when bounding 10A from above.
private theorem r423CancelBounds {k M h n A β i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (ml : 1 ≤ M) (mu : M ≤ 128)
    (hp : 0 < h) (np : 0 ≤ n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (top : β < 41*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+1200*M*k-300*k*h)) :
    h ≤ 9*M ∧ n < 16384 ∧ |A| < 2^33 ∧ |2*β-5*k*h| < 2^22 := by
  have kp : 0 < k := by omega
  have pos : 0 < M := ml
  have motion : 0 ≤ M^2*n := by positivity
  have budget : 319*M^2*n < h*(100*β+1200*M*k-300*k*h) := by
    linarith only [cost, show 0 ≤ k*h*i by positivity,
      show 0 ≤ k*m*(2*h+2*i+m) by positivity]
  have room : 0 < 100*β+1200*M*k-300*k*h := by
    apply lt_of_mul_lt_mul_left _ hp.le
    linarith only [budget, motion]
  have height : h < 9*M := by
    apply lt_of_mul_lt_mul_left _ kp.le
    linarith only [room, top, mul_le_mul_of_nonneg_right kl pos.le, pos]
  have hu : h ≤ 1152 := by omega
  have mk := mul_le_mul_of_nonneg_left ku pos.le
  have nu : n < 16384 := by
    apply lt_of_mul_lt_mul_left _ (sq_nonneg M)
    have cap : 100*β+1200*M*k-300*k*h < 494900*M := by
      linarith only [top, mk, mul_pos kp hp]
    have product := mul_lt_mul_of_pos_left cap hp
    linarith only [budget, product, mul_lt_mul_of_pos_right height pos, sq_nonneg M]
  have mkCap := mul_le_mul mu ku kp.le (by decide)
  have khCap := mul_le_mul ku hu hp.le (by decide)
  refine ⟨height.le, nu, ?_, ?_⟩
  · apply abs_lt.mpr
    constructor
    · have lower : 0 ≤ 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n := by
        positivity
      linarith only [ha, lower, mul_lt_mul_of_pos_left top hp,
        mul_le_mul hu mu pos.le (by decide)]
    · have mass := mul_le_mul (pow_le_pow_left₀ pos.le mu 2) nu.le np (sq_nonneg _)
      linarith only [ha, cost, mass, mul_le_mul mkCap hu hp.le (by decide)]
  · apply abs_lt.mpr
    constructor <;> linarith only [room, mkCap, khCap, top, mu, mul_pos kp hp]

-- The residual is smaller than the positive integer multiplying W.
private theorem r423CancelZero {M P h n e A D W G : ℤ}
    (ml : 1 ≤ M) (mu : M ≤ 128) (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (hu : h ≤ 1152) (nu : n < 16384) (sa : |A| < 2^33) (sd : |D| < 2^22)
    (tiny : |G| ≤ 2^24)
    (eq : (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*D)) : W = 0 := by
  have pl : 2^99 ≤ P := by
    apply le_of_mul_le_mul_left _ (show 0 < M from ml)
    linarith only [scale, mu]
  have large : 2^98 < h*P-e*n := by
    have lower := le_mul_of_one_le_left (show 0 ≤ P by omega) (show 1 ≤ h from hp)
    rcases side with rfl | rfl <;> linarith only [pl, lower, np, nu]
  have inner : |A+e*h*D| ≤ 2^33+1152*2^22 := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul e, show |e| = 1 by rcases side with rfl | rfl <;> decide,
      one_mul, abs_of_pos hp]
    exact add_le_add sa.le (mul_le_mul hu sd.le (abs_nonneg _) (by decide))
  have small : |(h*P-e*n)*W| < 2^62 := by
    rw [eq]
    apply lt_of_le_of_lt (abs_sub _ _)
    rw [abs_mul, abs_mul (n^2), abs_of_nonneg (sq_nonneg h), abs_of_nonneg (sq_nonneg n),
      abs_mul, abs_of_pos (by decide : (0 : ℤ) < 5)]
    have first := mul_le_mul (pow_le_pow_left₀ hp.le hu 2)
      (mul_le_mul_of_nonneg_left tiny (show (0 : ℤ) ≤ 5 by decide)) (by positivity) (sq_nonneg _)
    have second := mul_le_mul (pow_le_pow_left₀ np nu.le 2) inner (abs_nonneg _) (sq_nonneg _)
    exact lt_of_le_of_lt (add_le_add first second) (by decide)
  by_contra ne
  have unit : 1 ≤ |W| := abs_pos.mpr ne
  rw [abs_mul] at small
  have lower := le_mul_of_one_le_right (abs_nonneg (h*P-e*n)) unit
  linarith only [large, small, lower, le_abs_self (h*P-e*n)]

private theorem r423CancelFive {k M P h n e X A β j i m : ℤ}
    (scale : M*P = 2^106) (side : e = -1 ∨ e = 1)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (zero : A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0) : 5 ∣ n := by
  have res : 0 = 5*((-2*h*β+2*k*h*(i+3*h)+k*m*(2*h+2*i+m))*(h*P+e*n)
      + 2*n*h*k*j + 2*k*h^2*X) + e*32*((M*n)*(M*n)) := by
    rw [← zero, ha, hb]
    ring
  have dvd := (r424RedSmall side (by decide) res).2
  have scaled : 5 ∣ n * 2^106 := by
    rw [← scale, ← mul_assoc, mul_comm n M]
    exact dvd_mul_of_dvd_left dvd P
  rw [Int.dvd_iff_emod_eq_zero, Int.mul_emod] at scaled
  norm_num at scaled
  omega

-- Shift the coefficient and the mesh together to use the 101-bit cancellation bound.
private theorem r423CancelMesh {a X P A : ℤ} {t b d : ℕ}
    (ap : 0 < a) (small : 2^t*a < 2^101) (mesh : 2^b ∣ P)
    (bits : 101+d = t+b) (eq : a*X = -A*P) : 2^d ∣ X := by
  have dvd : 2^b ∣ a*X := eq.symm ▸ dvd_mul_of_dvd_right mesh (-A)
  apply r424ParityDvd (by positivity) small d
  rw [mul_assoc, bits, pow_add]
  exact mul_dvd_mul_left _ dvd

private theorem r423CancelCore {k M P h n e X A β G j i m : ℤ}
    (t b d : ℕ) (bits : 101+d = t+b) (fit : 2^t*(10*k*(9*M)) < 2^101)
    (kl : 3 ≤ k) (ku : k ≤ 409) (ml : 1 ≤ M) (mu : M ≤ 128)
    (scale : M*P = 2^106) (mesh : 2^b ∣ P)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 41*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+1200*M*k-300*k*h))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 2^24) :
    A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0 ∧
    n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G ∧ 5 ∣ n ∧
    (n = 0 → G = 0 ∧ 2^d ∣ X) := by
  obtain ⟨hu, nu, sa, sd⟩ := r423CancelBounds kl ku ml mu hp np ip mp top ha cost
  have eq := r424SizeCancel side gap rfl
  have zero := r423CancelZero ml mu scale side hp np (by omega) nu sa sd tiny eq
  have square : n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G := by
    rw [zero, mul_zero] at eq
    linarith only [eq]
  refine ⟨zero, square, r423CancelFive scale side hb ha zero, ?_⟩
  rintro rfl
  have kp : 0 < k := by omega
  constructor
  · apply mul_left_cancel₀ (show 5*h^2 ≠ 0 by positivity)
    linarith only [square]
  · have small : 2^t*(10*k*h) < 2^101 := by
      exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left
        (mul_le_mul_of_nonneg_left hu (by positivity)) (by positivity)) fit
    apply r423CancelMesh (A := A) (by positivity) small mesh bits
    apply mul_left_cancel₀ hp.ne'
    linarith only [zero]

theorem compactDyadic_423_cancel {k M P h n e X A β G j i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (ml : 1 ≤ M) (mu : M ≤ 64)
    (scale : M*P = 2^106) (mesh : 2^100 ∣ P)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 41*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+1200*M*k-300*k*h))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 2^24) :
    A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0 ∧
    n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G ∧ 5 ∣ n ∧
    (n = 0 → G = 0 ∧ 2^79 ∣ X) := by
  refine r423CancelCore 80 100 79 (by decide) ?_ kl (by omega) ml (by omega) scale mesh
    side hp np ip mp hb top ha cost gap tiny
  linarith only [mul_le_mul ku mu (show 0 ≤ M by omega) (by decide)]

theorem compactDyadic_422_cancel {k M P h n e X A β G j i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (ml : 1 ≤ M) (mu : M ≤ 128)
    (scale : M*P = 2^106) (mesh : 2^99 ∣ P)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 41*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+1200*M*k-300*k*h))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 2^24) :
    A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0 ∧
    n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G ∧ 5 ∣ n ∧
    (n = 0 → G = 0 ∧ 2^76 ∣ X) := by
  refine r423CancelCore 78 99 76 (by decide) ?_ kl ku ml mu scale mesh
    side hp np ip mp hb top ha cost gap tiny
  linarith only [mul_le_mul ku mu (show 0 ≤ M by omega) (by decide)]

end NumSpec.Edge
