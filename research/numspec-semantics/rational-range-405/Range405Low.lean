namespace NumSpec.Edge

theorem compactDyadic_405_low (p : ℕ) {k M P h v β j i m e A G X : ℤ}
    (kl : 3 ≤ k) (odd : k % 2 = 1 ∨ k = 4)
    (ml : 1 ≤ M) (ratio : 5*M ≤ 2*k) (scale : M*P = 2^106)
    (hp : 0 < h) (vp : 1 ≤ v) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (side : e = -1 ∨ e = 1) (top : 4*β ≤ 89*M)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*(5*v))
    (zero : (5*v)^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G)
    (mesh : 2^82 ∣ P)
    (gap : 5*G = A*P^2+2*(5*v)*β*P-5*k*e*(5*v)^2+10*k*(h*P-e*(5*v))*X)
    (res : k ∣ G - 32*(M*P)^2*h*P)
    (bad : let a := range405Grid p k 1
           let f := range405Grid p k (2+e)
           let d := range405Grid p k (6-e)
           let w := range405Grid p k (k*(6-e))
           ¬ (G < 0 ↔ G + (range424Error k e a f d w (X+5*v) - range424Error k e a f d w X) < 0)) :
    0 < G ∧ k*v ≤ 1024 ∧
    5*(k*v)*((30-5*e)*(k*v)-(if e < 0 then 112 else 50)) < k*G ∧
    G < k*(range405Grid 405 k 1 + range405Grid 405 k (2+e) + range405Grid 405 k (6-e)) ∧
    ¬ k ∣ h*P := by
  have kp : 0 < k := by omega
  obtain ⟨pos, lower⟩ :=
    compactDyadic_405_side kl ml ratio scale hp vp ip mp side top hb ha zero
  simp only [not_lt.mpr pos.le, false_iff, not_not] at bad
  obtain ⟨align, stride⟩ := compactDyadic_405_shift kl odd mesh gap res
  obtain ⟨a, f, d, w, _⟩ := compactDyadic_405_widths p kl side
  obtain ⟨spread, excl⟩ := compactDyadic_405_spread kp side a f d w pos.le bad align
  obtain ⟨shrink, quad⟩ := compactDyadic_405_spread_bound p kl side
  have upper := spread.trans_le (mul_le_mul_of_nonneg_left shrink kp.le)
  refine ⟨pos, ?_, lower, upper, fun hdiv => excl (stride hdiv)⟩
  apply (compactDyadic_405_side_limit kl vp side lower).2
  have scaled := mul_lt_mul_of_pos_left upper (show 0 < 25*k by positivity)
  linarith only [scaled, quad]

end NumSpec.Edge
