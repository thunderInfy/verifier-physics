namespace NumSpec.Edge

theorem compactDyadic_405_faces {p : ℕ} (hp : 405 ≤ p)
    {u : Triple ℚ} {s x y r : ℚ} {e : ℤ}
    (cu : CompactDyadicStates u)
    (fields : (e = -1 ∧ u = (x,s,y)) ∨ (e = 1 ∧ u = (y,s,x)))
    (small : |x| ≤ s) (far : |y| ≤ s)
    (gs : ∃ Z : ℤ, s = (Z : ℚ)/2^106 ∧ 2^82 ∣ Z)
    (gy : ∃ Z : ℤ, y = (Z : ℚ)/2^106 ∧ 2^82 ∣ Z) :
    let S := s^2+x^2
    let A := (RN p S+2*(e : ℚ)*s*(s-x))/4
    let D := (e : ℚ)*RN p A-((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4
    let C := r*RN p D
    let O := s-RN p C
    HRounded p Paper.localFlux r u = RN p O := by
  have bounds : DyadicBound 106 107 x ∧ DyadicBound 106 107 s ∧
      DyadicBound 106 107 y ∧ MarginState x ∧ MarginState s := by
    obtain ⟨hl, hm, hr⟩ := dyadic_state_bounds cu
    rcases fields with ⟨_, rfl⟩ | ⟨_, rfl⟩
    · exact ⟨hl, hm, hr, r57A cu (by simp), r57A cu (by simp)⟩
    · exact ⟨hr, hm, hl, r57A cu (by simp), r57A cu (by simp)⟩
  obtain ⟨dx, ds, dy, mx, ms⟩ := bounds
  have mid := r405CornerGrid (j := 24) (d := 82) rfl ds.1 gs
  have side := r405CornerGrid (j := 24) (d := 82) rfl dy.1 gy
  have hs := (abs_nonneg x).trans small
  have center := abs_of_nonneg hs
  have limit : 2*s^2 < 2^(107+107+1) := by
    rw [pow_succ (2 : ℚ) (107+107), pow_add, sq, mul_comm (2 : ℚ)]
    exact mul_lt_mul_of_pos_right (mul_self_lt_mul_self hs (center ▸ mid.1)) (by decide)
  have bits : 2*(24+107)+3 ≤ p := by omega
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  -- Only the subtraction needs the finer grid. Its multiplier still has depth 24.
  have wide : DyadicBound 106 107 s := mid.widen (by decide) le_rfl
  dsimp only
  rcases fields with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · have right := (r405LocFace hp bits mid side center.le far limit).1
    have jump := (mid.mul (wide.sub dx)).round fixed (by omega)
    have left : evalRounded p x s Paper.localFlux =
        RN p ((RN p (s^2+x^2)+2*(-1)*s*(s-x))/4) := by
      change RN p (verdictFluxPre p x s) = _
      rw [fluxGrid_pre (by omega) mx ms, center, max_eq_right small, jump, add_comm (x^2)]
      apply congrArg (RN p)
      ring
    simp only [HRounded, right, left, local_formula, speed, center, max_eq_left far,
      Int.cast_neg, Int.cast_one]
    apply congrArg (fun t => RN p (s-RN p (r*RN p t)))
    ring
  · have left := (r405LocFace hp bits side mid far center.le limit).1
    have jump := (mid.mul (dx.sub wide)).round fixed (by omega)
    have right : evalRounded p s x Paper.localFlux =
        RN p ((RN p (s^2+x^2)+2*1*s*(s-x))/4) := by
      change RN p (verdictFluxPre p s x) = _
      rw [fluxGrid_pre (by omega) ms mx, center, max_eq_left small, jump]
      apply congrArg (RN p)
      ring
    simp only [HRounded, right, left, local_formula, speed, center, max_eq_right far,
      Int.cast_one]
    apply congrArg (fun t => RN p (s-RN p (r*RN p t)))
    ring

end NumSpec.Edge
