namespace NumSpec.Edge

private theorem r57RoundFaces {k e : ℤ} {a b d x y B r : ℚ}
    (pos : 0 < B) (hr : r = (k : ℚ)/(8*B)) (small : |x| ≤ b) (speed : |y| ≤ b)
    (side : (e = -1 ∧ a = x ∧ d = y) ∨ (e = 1 ∧ a = y ∧ d = x)) :
    r * (eval b d Paper.localFlux - eval a b Paper.localFlux) * (32*B) =
      (k : ℚ)*((e : ℚ)*(x^2-y^2) + 2*b*(2*b-x-y)) := by
  have hb := (abs_nonneg x).trans small
  rw [hr, local_eval, local_eval, g_flip a]
  rcases side with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ <;>
    rw [threeG, threeG, abs_of_nonneg hb, max_eq_left small, max_eq_left speed] <;>
    push_cast <;> field_simp <;> ring

private theorem r57RoundTerms {b x y L U t : ℚ}
    (ht : 0 ≤ t) (hl : t ≤ L) (center : L ≤ b ∧ b ≤ U)
    (far : L ≤ -y ∧ -y ≤ U) (small : |x| ≤ t) :
    L*(3*L-t) ≤ b*(2*b-x-y) ∧ b*(2*b-x-y) ≤ U*(3*U+t) ∧
    -(U^2) ≤ x^2-y^2 ∧ x^2-y^2 ≤ t^2-L^2 := by
  have lp := ht.trans hl
  have bp := lp.trans center.1
  have lo : 3*L-t ≤ 2*b-x-y := by linarith only [center.1, far.1, (abs_le.mp small).2]
  have hi : 2*b-x-y ≤ 3*U+t := by linarith only [center.2, far.2, (abs_le.mp small).1]
  have hp : 0 ≤ 3*L-t := by linarith only [lp, hl]
  refine ⟨mul_le_mul center.1 lo hp bp,
    mul_le_mul center.2 hi (hp.trans lo) (bp.trans center.2), ?_, ?_⟩
  · have yu := pow_le_pow_left₀ (lp.trans far.1) far.2 2
    linarith only [yu, sq_nonneg x]
  · have xt := pow_le_pow_left₀ (abs_nonneg x) small 2
    rw [sq_abs] at xt
    linarith only [xt, pow_le_pow_left₀ lp far.1 2]

-- Scale all four strict bounds by the same positive denominator.
set_option maxHeartbeats 800000 in
private theorem r57RoundBounds {k e : ℤ} {b x y B C : ℚ}
    (step : k = 5 ∨ k = 7) (he : e = -1 ∨ e = 1) (pos : 0 < B)
    (center : (if k = 5 then 639 else 456)*B/1000 ≤ b ∧
      b ≤ (if k = 5 then 641 else 458)*B/1000)
    (far : (if k = 5 then 639 else 456)*B/1000 ≤ -y ∧
      -y ≤ (if k = 5 then 641 else 458)*B/1000)
    (small : |x| ≤ B/1000)
    (form : C * (32*B) = (k : ℚ)*((e : ℚ)*(x^2-y^2) + 2*b*(2*b-x-y))) :
    (if k = 7 ∧ e = 1 then B/8 < C ∧ C < B/4 else B/4 < C ∧ C < B/2) ∧
    B/10 < b-C ∧ b-C < 2*B/5 := by
  have hl : B/1000 ≤ (if k = 5 then 639 else 456)*B/1000 := by
    split <;> linarith only [pos]
  obtain ⟨pl, pu, dl, du⟩ := r57RoundTerms (by positivity) hl center far small
  have bl := mul_le_mul_of_nonneg_right center.1 pos.le
  have bu := mul_le_mul_of_nonneg_right center.2 pos.le
  have factor : 0 < 32*B := by positivity
  rcases step with rfl | rfl <;> rcases he with rfl | rfl <;>
    norm_num at pl pu dl du bl bu form ⊢ <;>
    refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;>
    apply lt_of_mul_lt_mul_right _ factor.le <;>
    linarith only [pl, pu, dl, du, bl, bu, form, sq_pos_of_pos pos]

private theorem r57RoundGrid {k e : ℤ} {B C : ℚ} (hB : B = 2^106)
    (bounds : if k = 7 ∧ e = 1 then B/8 < C ∧ C < B/4 else B/4 < C ∧ C < B/2) :
    RN 427 C = crossRoundGrid (if k = 7 ∧ e = 1 then 1/2^323 else 1/2^322) C := by
  rw [hB] at bounds
  split at bounds
  · next h =>
    rw [if_pos h]
    have lo : 2^103 < C := lt_of_le_of_lt (by decide +kernel) bounds.1
    have hi : C < 2^104 := bounds.2.trans_le (by decide +kernel)
    have pos := lt_trans (by decide +kernel : (0 : ℚ) < 2^103) lo
    have exp := binaryExponent_eq C pos.ne' 103
      (by rw [abs_of_pos pos]; exact_mod_cast lo.le) (by rw [abs_of_pos pos]; norm_cast)
    have w : (2 : ℚ)^((103 : ℤ) + 1 - (427 : ℕ)) = 1/2^323 := by decide +kernel
    simp only [RN, if_neg pos.ne', exp, w, crossRoundGrid]
  · next h =>
    rw [if_neg h]
    have lo : 2^104 < C := lt_of_le_of_lt (by decide +kernel) bounds.1
    have hi : C < 2^105 := bounds.2.trans_le (by decide +kernel)
    have pos := lt_trans (by decide +kernel : (0 : ℚ) < 2^104) lo
    have exp := binaryExponent_eq C pos.ne' 104
      (by rw [abs_of_pos pos]; exact_mod_cast lo.le) (by rw [abs_of_pos pos]; norm_cast)
    have w : (2 : ℚ)^((104 : ℤ) + 1 - (427 : ℕ)) = 1/2^322 := by decide +kernel
    simp only [RN, if_neg pos.ne', exp, w, crossRoundGrid]

private theorem r57RoundEven {b w : ℚ} (mesh : ∃ i : ℤ, 2*b = (i : ℚ))
    (width : w = 1/2^323 ∨ w = 1/2^322) : ∃ n : ℤ, b / w = 2 * (n : ℚ) := by
  obtain ⟨i, hi⟩ := mesh
  have shift (j : ℕ) : ∃ n : ℤ, b / (1/2^(j+2)) = 2 * (n : ℚ) := by
    refine ⟨i*2^j, ?_⟩
    rw [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, ← hi, div_div_eq_mul_div, div_one,
      pow_add]
    ring
  rcases width with rfl | rfl
  · exact shift 321
  · exact shift 320

private theorem r57RoundError {B h w : ℚ} (hB : B = 2^106)
    (bounds : B/10 < h ∧ h < 2*B/5) (hw : 0 < w) (half : w/2 ≤ 1/2^323) :
    |RN 427 (crossRoundGrid w h) - h| ≤ 2/2^323 := by
  have near := (crossRoundError hw h).trans half
  rw [abs_sub_comm] at near
  have size : |crossRoundGrid w h| ≤ (2 : ℚ)^(105 : ℤ) := by
    rw [hB] at bounds
    obtain ⟨lo, hi⟩ := abs_le.mp (near.trans (by decide +kernel : (1 : ℚ)/2^323 ≤ 1))
    rw [show (2 : ℚ)^(105 : ℤ) = 2^105 by decide +kernel]
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi, bounds.1, bounds.2]
  have last := RN_abs_pow (p := 427) (by decide) size
  exact (abs_sub_le _ (crossRoundGrid w h) _).trans
    ((add_le_add last near).trans (by decide +kernel))

/-- With fixed step and side, equal exact updates have equal operational updates. -/
theorem compactDyadic_57_round {k e : ℤ} {a b d x y B R r : ℚ}
    (step : k = 5 ∨ k = 7) (hB : B = 2^106)
    (hr : r = (k : ℚ)/(8*B)) (hR : R = 16*B/(5*(k : ℚ)))
    (center : |b-R| ≤ 20000000) (far : |(-y)-R| ≤ 20000000)
    (small : |x| ≤ 2) (speed : |y| ≤ b)
    (mesh : ∃ i : ℤ, 2*b = (i : ℚ))
    (side : (e = -1 ∧ a = x ∧ d = y) ∨ (e = 1 ∧ a = y ∧ d = x))
    (diff : RN 427 (evalRounded 427 b d Paper.localFlux - evalRounded 427 a b Paper.localFlux) =
      eval b d Paper.localFlux - eval a b Paper.localFlux) :
    let h := H Paper.localFlux r (a,b,d)
    let z := HRounded 427 Paper.localFlux r (a,b,d)
    let w : ℚ := if k = 7 ∧ e = 1 then 1/2^323 else 1/2^322
    |z-h| ≤ 2/2^323 ∧ z = RN 427 (crossRoundGrid w h) := by
  have pos : 0 < B := by rw [hB]; decide +kernel
  have box (v : ℚ) (hv : |v-R| ≤ 20000000) :
      (if k = 5 then 639 else 456)*B/1000 ≤ v ∧ v ≤ (if k = 5 then 641 else 458)*B/1000 := by
    rw [hR, hB] at hv
    rw [hB]
    obtain ⟨lo, hi⟩ := abs_le.mp hv
    rcases step with rfl | rfl <;> norm_num at lo hi ⊢ <;> constructor <;> linarith
  have cb := box b center
  have sx : |x| ≤ B/1000 := small.trans (by rw [hB]; decide +kernel)
  have xb : |x| ≤ b := sx.trans (le_trans (by split <;> linarith only [pos]) cb.1)
  have form := r57RoundFaces pos hr xb speed side
  have he := side.imp And.left And.left
  obtain ⟨bounds, size⟩ := r57RoundBounds step he pos cb (box (-y) far) sx form
  let w : ℚ := if k = 7 ∧ e = 1 then 1/2^323 else 1/2^322
  have width : w = 1/2^323 ∨ w = 1/2^322 := by unfold w; split <;> simp
  have hw : 0 < w := by unfold w; split <;> decide +kernel
  have half : w/2 ≤ 1/2^323 := by unfold w; split <;> decide +kernel
  have eq : HRounded 427 Paper.localFlux r (a,b,d) =
      RN 427 (crossRoundGrid w (H Paper.localFlux r (a,b,d))) := by
    simp only [HRounded, H, diff]
    rw [r57RoundGrid hB bounds, crossRoundShift hw (r57RoundEven mesh width)]
  refine ⟨?_, eq⟩
  rw [eq]
  exact r57RoundError hB size hw half

end NumSpec.Edge
