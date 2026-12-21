namespace NumSpec.Edge

theorem compactDyadic_424_window {k q z : ℤ} {R : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (center : q = 16*(2^106)^2 / (5*k))
    (hR : R = 16*2^106/(5*(k : ℚ)))
    (close : |(z : ℚ)/2^106 - R| ≤ 20000000) :
    0 ≤ q ∧ q < 2*2^212 ∧ |z-q| ≤ 2^132 ∧ z < 2*2^212 := by
  have den : 15 ≤ 5*k ∧ 5*k ≤ 510 := by omega
  have pos : 0 < 5*k := by omega
  have lo : 0 ≤ q := by
    rw [center]
    exact Int.ediv_nonneg (by decide +kernel) pos.le
  have lower : q*(5*k) ≤ 16*(2^106)^2 := by
    rw [center]
    exact Int.ediv_mul_le _ pos.ne'
  have upper : 16*(2^106)^2 < (q+1)*(5*k) := by
    rw [center]
    exact Int.lt_ediv_add_one_mul_self _ pos
  have slack : q + 2^132 < 2*2^212 := by
    have h := (mul_le_mul_of_nonneg_left den.1 lo).trans lower
    omega
  -- The scaled rational center lies less than one unit above its floor.
  have dp : (0 : ℚ) < 5*k := by exact_mod_cast pos
  have floor : |R*2^106 - (q : ℚ)| ≤ 1 := by
    rw [hR, div_mul_eq_mul_div, mul_assoc, ← sq]
    have l : (q : ℚ) ≤ 16*(2^106)^2 / (5*k) := by
      apply (le_div_iff₀ dp).mpr
      exact_mod_cast lower
    have u : (16 : ℚ)*(2^106)^2 / (5*k) < q+1 := by
      apply (div_lt_iff₀ dp).mpr
      exact_mod_cast upper
    rw [abs_of_nonneg (sub_nonneg.mpr l), sub_le_iff_le_add, add_comm]
    exact u.le
  have scaled : |(z : ℚ) - R*2^106| ≤ 20000000*2^106 := by
    have h := mul_le_mul_of_nonneg_right close (by norm_num : (0 : ℚ) ≤ 2^106)
    rw [← div_mul_cancel₀ (z : ℚ) (by norm_num : (2 : ℚ)^106 ≠ 0), ← sub_mul,
      abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 2^106)]
    exact h
  have near : |z-q| ≤ 2^132 := by
    have h : |(z : ℚ) - q| ≤ 2^132 :=
      (abs_sub_le _ _ _).trans ((add_le_add scaled floor).trans (by norm_num))
    exact_mod_cast h
  have := (abs_le.mp near).2
  exact ⟨lo, by omega, near, by omega⟩

private theorem r424Bounds_mul {x y b c : ℤ} (hx : |x| ≤ b) (hy : |y| ≤ c) :
    |x*y| ≤ b*c := by
  rw [abs_mul]
  exact mul_le_mul hx hy (abs_nonneg _) ((abs_nonneg _).trans hx)

-- Both factors can move by the full window radius, including across zero.
private theorem r424Bounds_product {x y b c : ℤ} (hb : |b| ≤ 2^213) (hc : |c| ≤ 2^213)
    (hx : |x-b| ≤ 2^132) (hy : |y-c| ≤ 2^132) :
    |x*y - b*c| ≤ 2^347 := by
  have size : |x| ≤ 2^214 := by
    have h := (abs_add_le _ _).trans (add_le_add hx hb)
    rw [sub_add_cancel] at h
    exact h.trans (by decide +kernel)
  rw [show x*y - b*c = x*(y-c) + (x-b)*c by ring]
  exact (abs_add_le _ _).trans
    ((add_le_add (r424Bounds_mul size hy) (r424Bounds_mul hx hc)).trans (by decide +kernel))

private theorem r424Bounds_pad {u x y b c : ℤ} (hu : 0 < u ∧ u ∣ 32)
    (rounded : y = range424Round u x) (h : |x-b| ≤ c) :
    |y-b| ≤ c+16 := by
  have err := (compactDyadic_424_pad (x := x) hu.1).trans (Int.le_of_dvd (by decide) hu.2)
  rw [rounded]
  have gap : |range424Round u x - x| ≤ 16 := by omega
  rw [add_comm c]
  exact (abs_sub_le _ x _).trans (add_le_add gap h)

theorem compactDyadic_424_bounds {k e q z X Y a f d w S F D C : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (side : e = -1 ∨ e = 1)
    (lo : 0 ≤ q) (hi : q < 2*2^212)
    (hz : |z-q| ≤ 2^132) (hx : |X| ≤ 6*2^106) (hy : |(-Y)-q| ≤ 2^132)
    (ha : 0 < a ∧ a ∣ 32) (hf : 0 < f ∧ f ∣ 32)
    (hd : 0 < d ∧ d ∣ 32) (hw : 0 < w ∧ w ∣ 32)
    (sum : S = range424Round a (z^2+X^2))
    (face : F = range424Round f (S - 2*z*(e*(X-z))))
    (diff : D = range424Round d (e*(F - (z^2+Y^2 - 2*z*((-e)*(Y-z))))))
    (corr : C = range424Round w (k*D)) :
    |z^2+X^2 - q^2| ≤ 2^368 ∧
    |S - 2*z*(e*(X-z)) - (1+2*e)*q^2| ≤ 2^368 ∧
    |e*(F - (z^2+Y^2 - 2*z*((-e)*(Y-z)))) - (6-e)*q^2| ≤ 2^368 ∧
    |k*D - k*(6-e)*q^2| ≤ 2^368 ∧
    |32*(2^106)^2*z - C - (32*(2^106)^2*q-k*(6-e)*q^2)| ≤ 2^368 := by
  have hq : |q| ≤ 2^213 := by rw [abs_of_nonneg lo]; omega
  have zero : |(0 : ℤ)| ≤ 2^213 := by decide +kernel
  have small : |X-0| ≤ 2^132 := by rw [sub_zero]; exact hx.trans (by decide +kernel)
  have zz : |z^2-q^2| ≤ 2^347 := by
    simpa only [sq] using r424Bounds_product hq hq hz hz
  have yy : |Y^2-q^2| ≤ 2^347 := by
    simpa only [sq, neg_mul_neg] using r424Bounds_product hq hq hy hy
  have xx : |X^2| ≤ 2^347 := by
    simpa only [sq, zero_mul, sub_zero] using r424Bounds_product zero zero small small
  have zx : |z*X| ≤ 2^347 := by
    simpa only [mul_zero, sub_zero] using r424Bounds_product hq zero hz small
  have zy : |z*(-Y)-q^2| ≤ 2^347 := by
    simpa only [sq] using r424Bounds_product hq hq hz hy
  have unit : |e| ≤ 1 := by rcases side with rfl | rfl <;> decide
  have twice : |2*e| ≤ 2 := by rw [abs_mul, abs_of_pos (by decide : (0 : ℤ) < 2)]; omega
  have first : |z^2+X^2 - q^2| ≤ 2^348 := by
    rw [add_sub_right_comm]
    exact (abs_add_le _ _).trans ((add_le_add zz xx).trans (by decide +kernel))
  have hs := r424Bounds_pad ha sum first
  have second : |S - 2*z*(e*(X-z)) - (1+2*e)*q^2| ≤ 2^350 := by
    rw [show S - 2*z*(e*(X-z)) - (1+2*e)*q^2 =
      (S-q^2) + 2*e*((z^2-q^2)-z*X) by ring]
    have offset := (abs_sub _ _).trans (add_le_add zz zx)
    exact (abs_add_le _ _).trans
      ((add_le_add hs (r424Bounds_mul twice offset)).trans (by decide +kernel))
  have hF := r424Bounds_pad hf face second
  -- Reflect the far neighbor so its center is q as well.
  have far : |z^2+Y^2 - 2*z*((-e)*(Y-z)) - (2-4*e)*q^2| ≤ 2^350 := by
    rw [show z^2+Y^2 - 2*z*((-e)*(Y-z)) - (2-4*e)*q^2 =
      ((z^2-q^2)+(Y^2-q^2)) - 2*e*((z*(-Y)-q^2)+(z^2-q^2)) by ring]
    have squares := (abs_add_le _ _).trans (add_le_add zz yy)
    have offset := (abs_add_le _ _).trans (add_le_add zy zz)
    exact (abs_sub _ _).trans
      ((add_le_add squares (r424Bounds_mul twice offset)).trans (by decide +kernel))
  have third : |e*(F - (z^2+Y^2 - 2*z*((-e)*(Y-z)))) - (6-e)*q^2| ≤ 2^352 := by
    have identity (v : ℤ) : e*(F-v) - (6-e)*q^2 =
        e*((F-(1+2*e)*q^2) - (v-(2-4*e)*q^2)) := by
      rcases side with rfl | rfl <;> ring
    rw [identity]
    exact (r424Bounds_mul unit ((abs_sub _ _).trans (add_le_add hF far))).trans
      (by decide +kernel)
  have hD := r424Bounds_pad hd diff third
  have fourth : |k*D - k*(6-e)*q^2| ≤ 2^359 := by
    rw [mul_assoc k, ← mul_sub]
    have hk : |k| ≤ 102 := by rw [abs_of_nonneg (by omega)]; exact ku
    exact (r424Bounds_mul hk hD).trans (by decide +kernel)
  have hC := r424Bounds_pad hw corr fourth
  refine ⟨first.trans (by decide +kernel), second.trans (by decide +kernel),
    third.trans (by decide +kernel), fourth.trans (by decide +kernel), ?_⟩
  rw [sub_sub_sub_comm, ← mul_sub]
  have scale : |(32 : ℤ)*(2^106)^2| ≤ 2^217 := by decide +kernel
  exact (abs_sub _ _).trans
    ((add_le_add (r424Bounds_mul scale hz) hC).trans (by decide +kernel))

end NumSpec.Edge
