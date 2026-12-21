namespace NumSpec.Edge

private theorem r423CostMotion {k M P e X n β : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (scale : M*P = 2^106) (pp : 0 < P)
    (side : e = -1 ∨ e = 1) (bl : -125*k*M ≤ β)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106) :
    0 ≤ 20*β*P - 50*k*e*(X+(X+n)) + (2^106)^2 := by
  have ends : e*(X+(X+n)) ≤ 22*2^106 := by
    obtain ⟨l, u⟩ := abs_le.mp xl
    obtain ⟨l', u'⟩ := abs_le.mp xu
    rcases side with rfl | rfl <;> linarith only [l, u, l', u']
  have lower : -3600*k*2^106 ≤ 20*β*P - 50*k*e*(X+(X+n)) := by
    linarith only [mul_le_mul_of_nonneg_right bl pp.le,
      mul_le_mul_of_nonneg_left ends (show 0 ≤ k by omega), congrArg (k * ·) scale]
  linarith only [lower, ku]

/-- The signed gap bounds the cancellation cost even when the small field is fixed. -/
theorem compactDyadic_422_cost {k M P h n e X A β G i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (ml : 1 ≤ M) (mu : M ≤ 128)
    (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (bl : -125*k*M ≤ β)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 2^24) :
    319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+1200*M*k-300*k*h) := by
  have pl : 2^99 ≤ P := by
    apply le_of_mul_le_mul_left _ (show 0 < M by omega)
    rw [scale]
    linarith only [mu]
  have pp : 0 < P := by omega
  have small : 50*G < P^2 := by
    exact lt_of_lt_of_le (by linarith only [(abs_le.mp tiny).2] : 50*G < (2^99 : ℤ)^2)
      (pow_le_pow_left₀ (by decide) pl 2)
  have shift : P ≤ X+12*2^106 := by
    linarith only [(abs_le.mp xl).1, mul_le_mul_of_nonneg_right ml pp.le, scale]
  have large : P^2 ≤ 100*k*h*P*(X+12*2^106) := by
    have coeff : 1 ≤ 100*k*h := by
      linarith only [mul_le_mul_of_nonneg_right kl hp.le, show 1 ≤ h by omega]
    rw [sq]
    exact mul_le_mul (le_mul_of_one_le_left pp.le coeff) shift pp.le (by positivity)
  let D := 20*β*P - 50*k*e*(X+(X+n))
  have motion : 0 ≤ n*(D+(2^106)^2) :=
    mul_nonneg np (r423CostMotion kl ku scale pp side bl xl xu)
  have cost : 10*A-1200*k*M*h-M^2*n < 0 := by
    apply (mul_lt_mul_iff_left₀ (pow_pos pp 2)).mp
    rw [zero_mul]
    calc
      _ = 50*G - n*(D+(2^106)^2) - 100*k*h*P*(X+12*2^106) := by
        unfold D
        rw [show 50*G = 10*(5*G) by ring, gap, ← scale]
        ring
      _ < 0 := sub_neg.mpr ((sub_le_self _ motion).trans_lt (small.trans_le large))
  linarith only [ha, cost]

theorem compactDyadic_423_cost {k M P h n e X A β G i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (ml : 1 ≤ M) (mu : M ≤ 64)
    (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (bl : -125*k*M ≤ β)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 2^24) :
    319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+1200*M*k-300*k*h) :=
  compactDyadic_422_cost kl (by omega) ml (by omega) scale side hp np bl xl xu ha gap tiny

end NumSpec.Edge
