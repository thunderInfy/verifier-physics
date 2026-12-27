import LimitFormula

/-!
# The exact limit for the total variation, at every `lam`

`full_tv_iff` in `ClassLimitFull.lean` asks for `lam <= 7/8`. Here that hypothesis is gone: for every `phi` in
`LimiterClass phi P` the total variation does not grow on all data with `nu |u j| <= lam` exactly when
`StepCondition phi lam` holds. So the range and the total variation have the same limit.

The bound 7/8 came from the earlier proof, not from the scheme. That proof bounded the term of the interface ahead
without `StepCondition`. Here the condition is used once more: the first-order part and the term ahead leave
`(lam - y0)/2` of 1, where `y0` is the scaled cell behind the interface, and that is all the interface behind can use.

The comments in `ClassLimitFull.lean` and `LimitFormula.lean` that call the total variation open above 7/8 are older than
this file. The hand proof is in `EXACT_LIMIT.md`.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-! ### One interface and its neighbour, with what is left over -/

/-- `two_speeds` with the room that is left: `(lam - y0)/2`. -/
lemma two_speeds_room {φ : α → α} {P lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) {y0 y1 y2 c0 c1 R : α}
    (h0 : y0 ≤ lam) (h1 : y1 ≤ lam) (h2 : y2 ≤ lam) (e0 : 2 * c0 = y0 + y1) (e1 : 2 * c1 = y1 + y2) (hc : 0 ≤ c1)
    (hR : 0 < R → R * (y2 - y1) = y1 - y0) : c0 + bk c1 * (φ R / R) ≤ 1 - (lam - y0) / 2 := by
  have hl := hs.le_one h
  rcases le_or_gt R 0 with hR0 | hR0
  · rw [h.zero R hR0, zero_div]
    linarith
  · have hR := hR hR0
    obtain ⟨-, -, p0, p1⟩ := slope_bounds h R
    have hP := h.P_le_two
    unfold bk
    rcases hc.eq_or_lt with hc | hc
    · rw [← hc]
      linarith
    · rcases (by linarith : c1 ≤ lam).eq_or_lt with hcl | hcl
      · have : c1 * (1 - c1) / 2 * (φ R / R) ≤ c1 * (1 - c1) / 2 * 2 :=
          mul_le_mul_of_nonneg_left (p1.trans hP) (by nlinarith)
        nlinarith [sq_nonneg (1 - lam)]
      · have k := hs R c1 hR0 hc hcl
        obtain ⟨-, q1, -, q2⟩ := ratio_part hR0
        obtain ⟨q, hq⟩ : ∃ q, q = R / (1 + 2 * R) := ⟨_, rfl⟩
        rw [← hq] at k q1 q2
        have k1 : c0 = (1 - q) * y0 + q * c1 := by
          linear_combination (1 / 2 : α) * e0 - q / 2 * e1 - (1 / 2 - q) * hR - (y2 - y1) / 2 * q2
        have k2 : 0 ≤ (1 / 2 - q) * (lam - y0) := mul_nonneg (by linarith) (by linarith)
        linarith

variable {N : ℕ}

/-- Both speeds to the right. -/
lemma right_pair_room {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N) (s0 : 0 < bSpeed u j) (s1 : 0 < bSpeed u (j + 1)) :
    bCour ν u j + bk (bCour ν u (j + 1)) * bP φ u (j + 1) ≤ 1 - (lam - ν * u j) / 2 := by
  have c0 := (cour_cases hν u j).resolve_right fun k => k.1 s0
  have c1 := (cour_cases hν u (j + 1)).resolve_right fun k => k.1 s1
  refine two_speeds_room h hs (cell_bounds hν hu j).2 (cell_bounds hν hu (j + 1)).2 (cell_bounds hν hu (j + 1 + 1)).2
    c0.2 c1.2 (mul_nonneg hν (abs_nonneg _)) fun hr => ?_
  have := ratio_right ν u (j + 1) s1 hr
  rwa [add_sub_cancel_right] at this

/-- Both speeds to the left, or 0. -/
lemma left_pair_room {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N) (s0 : ¬ 0 < bSpeed u j)
    (s1 : ¬ 0 < bSpeed u (j + 1)) :
    bCour ν u (j + 1) + bk (bCour ν u j) * bP φ u j ≤ 1 - (lam - -(ν * u (j + 1 + 1))) / 2 := by
  have c0 := (cour_cases hν u j).resolve_left fun k => s0 k.1
  have c1 := (cour_cases hν u (j + 1)).resolve_left fun k => s1 k.1
  refine two_speeds_room h hs (y0 := -(ν * u (j + 1 + 1))) (y1 := -(ν * u (j + 1))) (y2 := -(ν * u j))
    (by linarith [(cell_bounds hν hu (j + 1 + 1)).1]) (by linarith [(cell_bounds hν hu (j + 1)).1])
    (by linarith [(cell_bounds hν hu j).1]) (by linarith [c1.2]) (by linarith [c0.2])
    (mul_nonneg hν (abs_nonneg _)) fun hr => ?_
  linarith [ratio_left ν u j s0 hr]

/-! ### The total variation -/

/-- The two coefficients at one interface sum to at most 1, at every `lam` with the condition. This gives (T). `l` is
the term of the interface behind (`j - 1`), `r` the term of the one ahead (`j + 1`), for a speed to the right. -/
lemma coeffs_same_all {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) (j : ZMod N) :
    (burgersC φ ν u j + E j) + (burgersD φ ν u j + E j) ≤ 1 := by
  have hl := hs.le_one h
  have hP := h.P_le_two
  have hP0 := h.P_pos
  have own := (product_bounds h hν hl hu j).2.1
  obtain ⟨b0, -, -, b1, b2, b3⟩ := product_bounds h hν hl hu (j - 1)
  obtain ⟨d0, -, -, d1, d2, d3⟩ := product_bounds h hν hl hu (j + 1)
  have x0 := cell_bounds hν hu (j - 1)
  have x1 := cell_bounds hν hu j
  have x2 := cell_bounds hν hu (j + 1)
  have x3 := cell_bounds hν hu (j + 1 + 1)
  have c0 := cour_cases hν u (j - 1)
  have c1 := cour_cases hν u j
  have c2 := cour_cases hν u (j + 1)
  have right := right_pair_room h hs hν hu j
  have left := left_pair_room h hs hν hu (j - 1)
  rw [sub_add_cancel] at c0 left
  unfold burgersC burgersD
  -- the terms of the two neighbouring interfaces, whatever the signs of their speeds
  obtain ⟨l, hl0, hl1, hl2, hl3⟩ : ∃ l, l = (if 0 < bSpeed u (j - 1) then 0
      else bk (bCour ν u (j - 1)) * bP φ u (j - 1)) ∧ l ≤ P / 8 ∧ 2 * l ≤ lam - ν * u j ∧
      (¬ 0 < bSpeed u j → bCour ν u j + l ≤ 1 - (lam - -(ν * u (j + 1))) / 2) := by
    refine ⟨_, rfl, ?_⟩
    rcases c0 with ⟨s0, c0⟩ | ⟨s0, c0⟩ <;> simp only [s0, if_true, if_false]
    · refine ⟨by linarith, by linarith, fun s1 => ?_⟩
      linarith [(c1.resolve_left fun k => s1 k.1).2]
    · exact ⟨b2, by linarith, left s0⟩
  obtain ⟨r, hr0, hr1, hr2, hr3⟩ : ∃ r, r = (if 0 < bSpeed u (j + 1)
      then bk (bCour ν u (j + 1)) * bP φ u (j + 1) else 0) ∧ r ≤ P / 8 ∧ 2 * r ≤ lam - -(ν * u (j + 1)) ∧
      (0 < bSpeed u j → bCour ν u j + r ≤ 1 - (lam - ν * u j) / 2) := by
    refine ⟨_, rfl, ?_⟩
    rcases c2 with ⟨s2, c2⟩ | ⟨s2, c2⟩ <;> simp only [s2, if_true, if_false]
    · exact ⟨d2, by linarith, fun s1 => right s1 s2⟩
    · refine ⟨by linarith, by linarith, fun s1 => ?_⟩
      linarith [(c1.resolve_right fun k => k.1 s1).2]
  rw [← hl0, ← hr0]
  clear hl0 hr0 c0 c2 b0 b1 b2 b3 d0 d1 d2 d3 x0 x3 right left
  rcases c1 with ⟨s1, c1⟩ | ⟨s1, c1⟩ <;> simp only [s1, if_true, if_false] <;>
    rcases hE j with e | ⟨e1, e2, e3, e4, e5⟩
  · linarith [hr3 s1]
  · linarith
  · linarith [hl3 s1]
  · linarith

lemma extraStep_tv_all [NeZero N] {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam)
    (hν : 0 ≤ ν) {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) :
    TV (extraStep φ ν u E) ≤ TV u := by
  have hl := hs.le_one h
  exact harten_tvd u _ _ (fun j => (coeffs_nonneg h hν hl hu hE j).1) (fun j => (coeffs_nonneg h hν hl hu hE j).2)
    (coeffs_same_all h hs hν hu hE)

/-! ### The two-way statements -/

/-- The total variation, for the whole class: the condition is exact at every `lam`. -/
theorem full_tv_iff_all {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ StepCondition φ lam := by
  constructor
  · intro H
    by_contra hs
    obtain ⟨nu, u, h0, h1, h2⟩ := full_fails h hs
    exact (h2 efix).2 (H 6 nu u h0 h1)
  · intro hs N _ nu u h0 hu
    cases efix
    · change TV (burgersStep φ nu u) ≤ TV u
      rw [burgersStep_extra φ (h.zero 0 le_rfl)]
      exact extraStep_tv_all h hs h0.le hu (zero_small nu u)
    · change TV (burgersStepFix φ nu u) ≤ TV u
      rw [burgersStepFix_extra φ (h.zero 0 le_rfl)]
      exact extraStep_tv_all h hs h0.le hu (fixExtra_small h0.le u)

/-- For each limiter in the class and each `lam`: the range is kept on all data exactly when the total variation is. -/
theorem full_range_iff_tv {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u :=
  (full_range_iff h efix lam).trans (full_tv_iff_all h efix lam).symm

/-- `quad`, which is `min(r^2, 1)` for `r > 0`: the total variation does not grow exactly up to 47/48. -/
theorem quad_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep quad efix nu u) ≤ TV u) ↔ lam ≤ 47 / 48 :=
  (full_tv_iff_all quad_inClass efix lam).trans (quad_condition_iff lam)

end OrderTwoLimit
