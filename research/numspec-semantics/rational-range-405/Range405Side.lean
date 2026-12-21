namespace NumSpec.Edge

private theorem r405SideSquare {h x L c : ℤ} (hp : 0 < h) (loss : L^2 < 640*c) :
    -c*h^2 < 160*x^2-L*h*x := by
  have strict := mul_lt_mul_of_pos_right loss (show 0 < h^2 by positivity)
  linarith only [strict, sq_nonneg (320*x-L*h)]

theorem compactDyadic_405_side {k M P h v β j i m e A G : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (ratio : 5*M ≤ 2*k) (scale : M*P = 2^106)
    (hp : 0 < h) (vp : 1 ≤ v) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (side : e = -1 ∨ e = 1) (top : 4*β ≤ 89*M)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*(5*v))
    (zero : (5*v)^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) :
    0 < G ∧ 5*(k*v)*((30-5*e)*(k*v)-(if e < 0 then 112 else 50)) < k*G := by
  have kp : 0 < k := by omega
  have kr : k ≤ k*v := le_mul_of_one_le_right kp.le vp
  have eq : h^2*G = 5*v^2*(A+e*h*(2*β-5*k*h)) := by linarith only [zero]
  have lower (L c : ℤ) (bias : (10-2*e)*β ≤ L*M) (loss : L^2 < 640*c) :
      5*(k*v)*((30-5*e)*(k*v)-c) < k*G := by
    have estimate : ((30-5*e)*(k*v)-c)*h^2 < v*(A+e*h*(2*β-5*k*h)) := by
      rw [ha]
      have linear := mul_le_mul_of_nonneg_right bias (show 0 ≤ h*v by positivity)
      have extra : 0 ≤ v*(10*k*h*i + 5*k*m*(2*h+2*i+m)) := by positivity
      linarith only [r405SideSquare (x := M*v) hp loss, linear, extra]
    apply lt_of_mul_lt_mul_right _ (sq_nonneg h)
    rw [mul_assoc, mul_assoc k G, mul_comm G, eq]
    exact (mul_lt_mul_of_pos_left estimate (show 0 < 5*(k*v) by positivity)).trans_eq
      (by ring)
  rcases side with rfl | rfl
  · have bound := lower 267 112 (by linarith only [top]) (by decide)
    refine ⟨pos_of_mul_pos_right ?_ kp.le, by simpa using bound⟩
    by_cases large : 4 ≤ k*v
    · exact lt_trans (mul_pos (by positivity) (by linarith only [large])) bound
    -- At k*v = 3 the original mesh has M = 1, and the offset is 11 modulo 15.
    have kv : k = 3 := by omega
    subst k
    have one : M = 1 := by omega
    subst M
    rw [one_mul] at scale
    rw [scale] at hb
    norm_num at hb
    have small : β ≤ 11 := by omega
    have sharp := lower 132 105 (by linarith only [small]) (by decide)
    exact lt_of_le_of_lt (mul_nonneg (by positivity) (by linarith only [vp])) sharp
  · have bound := lower 178 50 (by linarith only [top]) (by decide)
    refine ⟨pos_of_mul_pos_right ?_ kp.le, by simpa using bound⟩
    exact lt_trans (mul_pos (by positivity) (by linarith only [kl, kr])) bound

theorem compactDyadic_405_side_limit {k v e G : ℤ}
    (kl : 3 ≤ k) (vp : 1 ≤ v) (side : e = -1 ∨ e = 1)
    (lower : 5*(k*v)*((30-5*e)*(k*v)-(if e < 0 then 112 else 50)) < k*G) :
    (k*|G| < 15000*2^17 → k*v ≤ 4096) ∧
    (25*(k*G) ≤ 75*k^2 + 18*2^27 → k*v ≤ 1024) := by
  have kp : 0 < k := by omega
  have kr : k ≤ k*v := le_mul_of_one_le_right kp.le vp
  have weak : 5*(k*v)*(25*(k*v)-112) < k*G := by
    apply lt_of_le_of_lt _ lower
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    rcases side with rfl | rfl <;> norm_num <;> linarith only [kl, kr]
  constructor
  · intro weighted
    by_contra! big
    have large : 4097 ≤ k*v := by omega
    have upper := mul_le_mul_of_nonneg_left (le_abs_self G) kp.le
    linarith only [weak, upper, weighted, large, sq_nonneg (k*v-4097)]
  · intro spread
    by_contra! big
    have large : 1025 ≤ k*v := by omega
    have sq := pow_le_pow_left₀ kp.le kr 2
    linarith only [weak, spread, sq, large, sq_nonneg (k*v-1025)]

end NumSpec.Edge
