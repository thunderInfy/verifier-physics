namespace NumSpec.Edge

private theorem r423Faces_exact {l r b : ℚ} (hs : max |l| |r| = b) :
    eval l r Paper.localFlux = (l^2+r^2)/4 - b*(r-l)/2 := by
  rw [local_formula, speed, hs]
  ring

-- Both inputs on the coarse grid make even the final subtraction exact.
private theorem r423Faces_far {l r b : ℚ} (hl : MarginState l) (hr : MarginState r)
    (gl : DyadicBound 6 107 l) (gr : DyadicBound 6 107 r)
    (gb : DyadicBound 6 107 b) (hs : max |l| |r| = b) :
    evalRounded 423 l r Paper.localFlux = eval l r Paper.localFlux := by
  have fixed := RN_fixed_scaled_int (by decide : 3 ≤ 423)
  have sum : DyadicBound 12 215 (l^2+r^2) := by
    rw [sq, sq]
    exact (gl.mul gl).add (gr.mul gr)
  have prod := gb.mul (gr.sub gl)
  have avg : DyadicBound 14 213 ((l^2+r^2)/4) := by
    simpa only [show (2 : ℚ)^2 = 4 by norm_num, div_mul_eq_mul_div, one_mul] using
      DyadicBound.shift (b := 213) (d := 2) sum
  have loss : DyadicBound 13 214 (b*(r-l)/2) := by
    simpa only [pow_one, div_mul_eq_mul_div, one_mul] using
      DyadicBound.shift (b := 214) (d := 1) prod
  change RN 423 (verdictFluxPre 423 l r) = _
  rw [fluxGrid_pre (by decide) hl hr, hs, sum.round fixed (by decide),
    prod.round fixed (by decide), r423Faces_exact hs]
  exact ((avg.widen le_rfl (by decide : 213 ≤ 214)).sub
    (loss.widen (by decide : 13 ≤ 14) le_rfl)).round fixed (by decide)

-- The second round sees the rounded sum, scaled by a quarter.
private theorem r423Faces_round {S P B u : ℚ} (hu : u = 1/2^423)
    (hB : 0 ≤ B) (hS : |S| ≤ 11/10*B) (hP : |P| ≤ 33/32*B) :
    |RN 423 (RN 423 S / 4 - P / 2) - (S / 4 - P / 2)| ≤ 11/10*u*B := by
  have up : 0 ≤ u := by rw [hu]; positivity
  have tiny : u ≤ 1/100 := by
    rw [hu]
    apply one_div_le_one_div_of_le (by norm_num)
    exact (by norm_num : (100 : ℚ) ≤ 2^7).trans (pow_le_pow_right₀ (by decide) (by decide))
  have rel (t : ℚ) : |RN 423 t - t| ≤ u*|t| := by
    rw [hu]
    exact RN_relative _ (by decide) _
  have first := (rel S).trans (mul_le_mul_of_nonneg_left hS up)
  let v := RN 423 S / 4 - P / 2
  have raw : |v| ≤ 4/5*B := by
    apply (abs_sub _ _).trans
    rw [abs_div, abs_div, abs_of_pos (by norm_num : (0 : ℚ) < 4),
      abs_of_pos (by norm_num : (0 : ℚ) < 2)]
    have h := abs_add_le (RN 423 S - S) S
    rw [sub_add_cancel] at h
    linarith only [h, hS, hP, first, hB, mul_le_mul_of_nonneg_right tiny hB]
  have last := (rel v).trans (mul_le_mul_of_nonneg_left raw up)
  calc
    _ = |(RN 423 v - v) + (RN 423 S - S) / 4| := by unfold v; congr 1; ring
    _ ≤ |RN 423 v - v| + |(RN 423 S - S) / 4| := abs_add_le _ _
    _ ≤ _ := by
      rw [abs_div, abs_of_pos (by norm_num : (0 : ℚ) < 4)]
      linarith only [first, last, mul_nonneg up hB]

private theorem r423Faces_small {l r b x : ℚ} (hl : MarginState l) (hr : MarginState r)
    (gl : DyadicBound 106 107 l) (gr : DyadicBound 106 107 r)
    (gb : DyadicBound 6 107 b) (pos : 0 < b) (small : |x| ≤ b/32)
    (hs : max |l| |r| = b) (side : (l = x ∧ r = b) ∨ (l = b ∧ r = x)) :
    |evalRounded 423 l r Paper.localFlux - eval l r Paper.localFlux| ≤
      11/10*(1/2^423)*b^2 := by
  have prod := gb.mul (gr.sub gl)
  change |RN 423 (verdictFluxPre 423 l r) - _| ≤ _
  rw [fluxGrid_pre (by decide) hl hr, hs,
    prod.round (RN_fixed_scaled_int (by decide)) (by decide), r423Faces_exact hs]
  apply r423Faces_round rfl (sq_nonneg b)
  · rw [abs_of_nonneg (by positivity : 0 ≤ l^2+r^2)]
    have hx : x^2 ≤ (b/32)^2 := sq_le_sq.mpr (by rwa [abs_of_pos (by positivity : 0 < b/32)])
    rcases side with ⟨hlx, hrx⟩ | ⟨hlx, hrx⟩ <;>
      rw [hlx, hrx] <;> linarith only [hx, sq_nonneg x]
  · rw [abs_mul, abs_of_pos pos]
    have jump : |r-l| ≤ b+b/32 := by
      apply (abs_sub _ _).trans
      rcases side with ⟨hlx, hrx⟩ | ⟨hlx, hrx⟩ <;>
        rw [hlx, hrx, abs_of_pos pos] <;> linarith only [small]
    exact (mul_le_mul_of_nonneg_left jump pos.le).trans_eq (by ring)

private theorem r423Faces_range {a b d D : ℚ} (pos : 0 < b)
    (ha : |a| ≤ b) (hd : |d| ≤ b) (sum : |a|+|d| ≤ b+b/32)
    (eq : D = eval b d Paper.localFlux - eval a b Paper.localFlux) :
    b^2/5 ≤ D ∧ D ≤ 9/5*b^2 := by
  rw [local_formula, local_formula, speed, speed, abs_of_pos pos,
    max_eq_left hd, max_eq_right ha] at eq
  have sa : a^2 ≤ b^2 := sq_le_sq.mpr (by rwa [abs_of_pos pos])
  have sd : d^2 ≤ b^2 := sq_le_sq.mpr (by rwa [abs_of_pos pos])
  have h := abs_le.mp ((abs_add_le a d).trans sum)
  have lo := mul_le_mul_of_nonneg_left h.1 pos.le
  have hi := mul_le_mul_of_nonneg_left h.2 pos.le
  constructor <;> linarith only [eq, sa, sd, lo, hi, sq_nonneg a, sq_nonneg d, sq_nonneg b]

private theorem r423Faces_difference {A B C E D F t : ℚ}
    (hf : F = A - B) (hd : D = C - E)
    (h : (A = C ∧ |B-E| ≤ t) ∨ (B = E ∧ |A-C| ≤ t)) : |F-D| ≤ t := by
  rw [hf, hd, sub_sub_sub_comm]
  rcases h with ⟨rfl, he⟩ | ⟨rfl, he⟩
  · rwa [sub_self, zero_sub, abs_neg]
  · rwa [sub_self, sub_zero]

theorem compactDyadic_423_faces {a b d x y D F : ℚ}
    (hu : CompactDyadicStates (a,b,d)) (pos : 0 < b)
    (small : |x| ≤ b/32) (far : |y| ≤ b)
    (gb : ∃ j : ℤ, b*2^6 = (j : ℚ)) (gy : ∃ j : ℤ, y*2^6 = (j : ℚ))
    (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x))
    (hd : D = eval b d Paper.localFlux - eval a b Paper.localFlux)
    (hf : F = evalRounded 423 b d Paper.localFlux - evalRounded 423 a b Paper.localFlux) :
    b^2/5 ≤ D ∧ D ≤ 9/5*b^2 ∧ |F-D| ≤ 11/10*(1/2^423)*b^2 := by
  have fields {q : ℚ} (hq : q ∈ [a,b,d]) : MarginState q :=
    ⟨(hu.1 q hq).1, (hu.1 q hq).2, hu.2 q hq⟩
  have ma := fields (q := a) (by simp)
  have mb := fields (q := b) (by simp)
  have md := fields (q := d) (by simp)
  have grid := dyadic_state_bounds hu
  have ga : DyadicBound 106 107 a := grid.1
  have g : DyadicBound 106 107 b := grid.2.1
  have gd : DyadicBound 106 107 d := grid.2.2
  have cb : DyadicBound 6 107 b := ⟨g.1, gb⟩
  have hx : |x| ≤ b := small.trans (div_le_self pos.le (by norm_num))
  have dom : |a| ≤ b ∧ |d| ≤ b ∧ |a|+|d| ≤ b+b/32 := by
    rcases side with ⟨ha, h⟩ | ⟨ha, h⟩ <;> rw [ha, h]
    · exact ⟨hx, far, (add_le_add small far).trans_eq (add_comm _ _)⟩
    · exact ⟨far, hx, add_le_add far small⟩
  have bounds := r423Faces_range pos dom.1 dom.2.1 dom.2.2 hd
  have left : max |a| |b| = b := by rw [abs_of_pos pos, max_eq_right dom.1]
  have right : max |b| |d| = b := by rw [abs_of_pos pos, max_eq_left dom.2.1]
  refine ⟨bounds.1, bounds.2, r423Faces_difference hf hd ?_⟩
  rcases side with ⟨ha, h⟩ | ⟨ha, h⟩
  · have cd : DyadicBound 6 107 d := ⟨gd.1, by rwa [h]⟩
    exact .inl ⟨r423Faces_far mb md cb cd cb right,
      r423Faces_small ma mb ga g cb pos small left (.inl ⟨ha, rfl⟩)⟩
  · have ca : DyadicBound 6 107 a := ⟨ga.1, by rwa [ha]⟩
    exact .inr ⟨r423Faces_far ma mb ca cb cb left,
      r423Faces_small mb md g gd cb pos small right (.inr ⟨rfl, h⟩)⟩

end NumSpec.Edge
