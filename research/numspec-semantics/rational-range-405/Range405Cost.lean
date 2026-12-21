namespace NumSpec.Edge

private theorem r405CostMotion {k M P e X n β : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (scale : M*P = 2^106) (pp : 0 < P)
    (side : e = -1 ∨ e = 1) (bl : -30050*k*M ≤ β)
    (xl : |X| ≤ 6001*2^106) (xu : |X+n| ≤ 6001*2^106) :
    0 ≤ 20*β*P - 50*k*e*(X+(X+n)) + (2^106)^2 := by
  have ends : e*(X+(X+n)) ≤ 12002*2^106 := by
    obtain ⟨l, u⟩ := abs_le.mp xl
    obtain ⟨l', u'⟩ := abs_le.mp xu
    rcases side with rfl | rfl <;> linarith only [l, u, l', u']
  have lower : -1201100*k*2^106 ≤ 20*β*P - 50*k*e*(X+(X+n)) := by
    linarith only [mul_le_mul_of_nonneg_right bl pp.le,
      mul_le_mul_of_nonneg_left ends (show 0 ≤ k by omega), congrArg (k * ·) scale]
  linarith only [lower, ku]

/-- Integrality removes the tiny gap while retaining the signed field value. -/
theorem compactDyadic_405_signed_cost {k M P h n e X A β G : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (ml : 1 ≤ M) (mu : M ≤ 2^24)
    (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (np : 0 ≤ n)
    (bl : -30050*k*M ≤ β)
    (xl : |X| ≤ 6001*2^106) (xu : |X+n| ≤ 6001*2^106)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| < 2^30) :
    P*(10*A-M^2*n)+100*k*h*X ≤ 0 := by
  have pl : 2^82 ≤ P := by
    apply le_of_mul_le_mul_left _ (show 0 < M by omega)
    rw [scale]
    linarith only [mu]
  have pp : 0 < P := by omega
  let D := 20*β*P - 50*k*e*(X+(X+n))
  have motion : 0 ≤ n*(D+(2^106)^2) :=
    mul_nonneg np (r405CostMotion kl ku scale pp side bl xl xu)
  have bound : P*(10*A-M^2*n)+100*k*h*X < 1 := by
    apply (mul_lt_mul_iff_right₀ pp).mp
    rw [mul_one]
    calc
      _ = 50*G - n*(D+(2^106)^2) := by
        unfold D
        rw [show 50*G = 10*(5*G) by ring, gap, ← scale]
        ring
      _ ≤ 50*G := sub_le_self _ motion
      _ < P := by linarith only [pl, (abs_lt.mp tiny).2]
  exact Int.lt_add_one_iff.mp bound

/-- Any strict lower bound on the small field gives a cost including far-field motion. -/
theorem compactDyadic_405_cost {k M P h n X A β i m C : ℤ}
    (kl : 3 ≤ k) (hp : 0 < h) (pp : 0 < P) (scale : M*P = 2^106)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (signed : P*(10*A-M^2*n)+100*k*h*X ≤ 0)
    (shift : 0 < 100*X+C*2^106) :
    319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+C*M*k-300*k*h) := by
  have pos := mul_pos (mul_pos (show 0 < k by omega) hp) shift
  rw [← scale] at pos
  rw [ha] at signed
  apply (mul_lt_mul_iff_right₀ pp).mp
  linarith only [signed, pos]

private theorem r405CostSquare {k M h n : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (ml : 1 ≤ M)
    (bound : 319*M^2*n < k*h*(601000*M-300*h)) :
    n < 2^46 := by
  have square : 1200*h*(601000*M-300*h) ≤ (601000*M)^2 := by
    linarith only [sq_nonneg (601000*M-600*h)]
  have upper : 1200*319*M^2*n < 53687091*(601000*M)^2 := by
    linarith only [bound, mul_le_mul_of_nonneg_left square (show 0 ≤ k by omega),
      mul_le_mul_of_nonneg_right ku (sq_nonneg (601000*M))]
  have ms : 0 < M^2 := pow_pos (by omega) _
  apply (mul_lt_mul_iff_right₀ ms).mp
  linarith only [upper, ms]

theorem compactDyadic_405_motion_bounds {k M h n β i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (ml : 1 ≤ M)
    (hp : 0 < h) (np : 0 ≤ n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (top : 4*β ≤ 89*M)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+600200*M*k-300*k*h)) :
    h < 2010*M ∧ n < 2^46 := by
  have kp : 0 < k := by omega
  have beta : 100*β < 800*M*k := by
    linarith only [top, ml, mul_le_mul_of_nonneg_left kl (show 0 ≤ M by omega)]
  have bound : 319*M^2*n < k*h*(601000*M-300*h) := by
    have near : 0 ≤ 100*k*h*i := by positivity
    have far : 0 ≤ 50*k*m*(2*h+2*i+m) := by positivity
    linarith only [cost, near, far, mul_lt_mul_of_pos_left beta hp]
  have pos : 0 < 601000*M-300*h :=
    pos_of_mul_pos_right (lt_of_le_of_lt (by positivity) bound) (mul_pos kp hp).le
  exact ⟨by linarith only [pos, ml], r405CostSquare kl ku ml bound⟩

end NumSpec.Edge
