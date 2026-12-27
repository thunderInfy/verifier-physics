import ClassLimit

/-!
# The exact limit for the whole limiter class

`class_range_iff` and `class_tv_iff` need `phi(r)/r` to come arbitrarily close to its bound `P` near `0+`. Here that
hypothesis is gone. For every `phi` in `LimiterClass phi P` the range is kept on all data with `nu |u j| <= lam` exactly
when `StepCondition phi lam` holds, an inequality in the jump ratio `r` and the Courant number `c` of one interface.
The same condition is exact for the total variation when `lam <= 7/8`, and at every `lam` if `phi(r)/r` comes
arbitrarily close to some `Q >= 1` near `0+`.

Van Albada's formula, set to 0 for `r <= 0`, has the limit 7/8. The hand proof is in `EXACT_LIMIT.md`.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]

/-- The condition at jump ratio `r` and Courant number `c`. The left side is the second-order part of the coefficient,
the right side is what the first-order part leaves of 1. -/
def StepCondition (φ : α → α) (lam : α) : Prop :=
  ∀ r c, 0 < r → 0 < c → c < lam → φ r / r * (c * (1 - c) / 2) ≤ 1 - lam + r / (1 + 2 * r) * (lam - c)

/-- Van Albada's formula, set to 0 for `r <= 0`. -/
def vanAlbada (r : α) : α := if r ≤ 0 then 0 else (r ^ 2 + r) / (1 + r ^ 2)

/-- A limiter whose slope `phi(r)/r` is 1 near `0+` and 2 from `r = 1/8` to `r = 1`. -/
def steep (r : α) : α := if r ≤ 0 then 0 else min (min (r + 8 * r ^ 2) (2 * r)) 2

/-- Six cells on which both properties fail with `nu = 1` if the condition fails at `(r, c)`. The Courant number at the
interface between the cells 2 and 3 is `c`, the jump ratio there is `r`, and the largest cell is `lam`. -/
def failData (lam r c : α) : ZMod 6 → α :=
  ![lam, lam, lam - 2 * r * ((lam - c) / (1 + 2 * r)), lam - 2 * (1 + r) * ((lam - c) / (1 + 2 * r)),
    lam - 2 * (1 + r) * ((lam - c) / (1 + 2 * r)), lam - 2 * (1 + r) * ((lam - c) / (1 + 2 * r))]

variable [IsStrictOrderedRing α]

/-! ### The condition -/

lemma ratio_part {r : α} (hr : 0 < r) :
    0 < r / (1 + 2 * r) ∧ r / (1 + 2 * r) ≤ 1 / 2 ∧ r / (1 + 2 * r) ≤ r ∧ r / (1 + 2 * r) * (1 + 2 * r) = r := by
  have h : 0 < 1 + 2 * r := by linarith
  refine ⟨div_pos hr h, ?_, div_le_self hr.le (by linarith), div_mul_cancel₀ _ h.ne'⟩
  rw [div_le_iff₀ h]
  linarith

/-- If the condition holds at `lam`, it holds at every smaller number. -/
theorem StepCondition.mono {φ : α → α} {lam lam' : α} (hs : StepCondition φ lam) (hl : lam' ≤ lam) :
    StepCondition φ lam' := by
  intro r c hr hc hcl
  have h1 := hs r c hr hc (hcl.trans_le hl)
  obtain ⟨-, h2, -, -⟩ := ratio_part hr
  have h3 : 0 ≤ (1 - r / (1 + 2 * r)) * (lam - lam') := mul_nonneg (by linarith) (by linarith)
  linarith

lemma StepCondition.le_one {φ : α → α} {P lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) : lam ≤ 1 := by
  by_contra hl
  have hl := not_le.mp hl
  have h0 : 0 < lam := by linarith
  have hr : 0 < (lam - 1) / lam := div_pos (by linarith) h0
  have h1 := hs _ (1 / 2) hr (by norm_num) (by linarith)
  obtain ⟨-, -, h2, -⟩ := ratio_part hr
  have h3 := (slope_bounds h ((lam - 1) / lam)).2.2.1
  have h4 := mul_le_mul_of_nonneg_right h2 (by linarith : 0 ≤ lam - 1 / 2)
  have h5 : (lam - 1) / lam * lam = lam - 1 := div_mul_cancel₀ _ h0.ne'
  linarith

/-- The old bound: the condition holds at `1 - P/8`. -/
theorem LimiterClass.stepCondition {φ : α → α} {P : α} (h : LimiterClass φ P) : StepCondition φ (1 - P / 8) := by
  intro r c hr hc hcl
  have hP := h.P_pos
  obtain ⟨h1, -, -, -⟩ := ratio_part hr
  obtain ⟨-, -, h2, h3⟩ := slope_bounds h r
  obtain ⟨h4, h5⟩ := bk_bounds hc.le (by linarith : c ≤ 1)
  unfold bk at h4 h5
  have h6 := mul_le_mul h3 h5 h4 hP.le
  have h7 := mul_pos h1 (sub_pos.mpr hcl)
  linarith

/-- If `phi(r)/r` comes arbitrarily close to `Q` near `0+`, the condition fails above `1 - Q/8`. -/
theorem StepCondition.le_of_slope {φ : α → α} {P Q lam : α} (h : LimiterClass φ P) (hQ : SlopeNearZero φ Q)
    (hs : StepCondition φ lam) : lam ≤ 1 - Q / 8 := by
  by_contra hl
  obtain ⟨g, hg⟩ : ∃ g, g = lam - (1 - Q / 8) := ⟨_, rfl⟩
  have hg0 : 0 < g := by linarith
  have hP := h.P_le_two
  have h1 := hs.le_one h
  obtain ⟨r, hr0, hrg, hr⟩ := hQ g hg0 g hg0
  obtain ⟨-, -, -, h2⟩ := slope_bounds h r
  rw [← le_div_iff₀ hr0] at hr
  have h3 := hs r (1 / 2) hr0 (by norm_num) (by linarith)
  obtain ⟨-, -, h4, -⟩ := ratio_part hr0
  have h5 := mul_le_mul (h4.trans hrg.le) (by linarith : lam - 1 / 2 ≤ 1 / 2) (by linarith) hg0.le
  linarith

/-! ### One interface and its neighbour, two speeds of one sign -/

/-- The first-order part at one interface and the second-order part at the next. Here `c0 = (1 - q) y0 + q c1` with
`q = R/(1 + 2R)`, whichever way the data go. -/
lemma two_speeds {φ : α → α} {P lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) {y0 y1 y2 c0 c1 R : α}
    (h0 : y0 ≤ lam) (h1 : y1 ≤ lam) (h2 : y2 ≤ lam) (e0 : 2 * c0 = y0 + y1) (e1 : 2 * c1 = y1 + y2) (hc : 0 ≤ c1)
    (hR : 0 < R → R * (y2 - y1) = y1 - y0) : c0 + bk c1 * (φ R / R) ≤ 1 := by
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
        nlinarith
      · have k := hs R c1 hR0 hc hcl
        obtain ⟨-, q1, -, q2⟩ := ratio_part hR0
        obtain ⟨q, hq⟩ : ∃ q, q = R / (1 + 2 * R) := ⟨_, rfl⟩
        rw [← hq] at k q1 q2
        have k1 : c0 = (1 - q) * y0 + q * c1 := by
          linear_combination (1 / 2 : α) * e0 - q / 2 * e1 - (1 / 2 - q) * hR - (y2 - y1) / 2 * q2
        have k2 := mul_le_mul_of_nonneg_left h0 (by linarith : 0 ≤ 1 - q)
        linarith

variable {N : ℕ}

omit [IsStrictOrderedRing α] in
lemma ratio_right (ν : α) (u : ZMod N → α) (j : ZMod N) (hs : 0 < bSpeed u j) (hr : 0 < bRatio u j) :
    bRatio u j * (ν * u (j + 1) - ν * u j) = ν * u j - ν * u (j - 1) := by
  unfold bRatio at hr ⊢
  rw [if_pos hs] at hr ⊢
  have hd : u (j + 1) - u j ≠ 0 := fun h => by rw [h, div_zero] at hr; exact hr.false
  field_simp

omit [IsStrictOrderedRing α] in
lemma ratio_left (ν : α) (u : ZMod N → α) (j : ZMod N) (hs : ¬ 0 < bSpeed u j) (hr : 0 < bRatio u j) :
    bRatio u j * (ν * u (j + 1) - ν * u j) = ν * u (j + 1 + 1) - ν * u (j + 1) := by
  unfold bRatio at hr ⊢
  rw [if_neg hs] at hr ⊢
  have hd : u (j + 1) - u j ≠ 0 := fun h => by rw [h, div_zero] at hr; exact hr.false
  field_simp

/-- Both speeds to the right. -/
lemma right_pair {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N) (s0 : 0 < bSpeed u j) (s1 : 0 < bSpeed u (j + 1)) :
    bCour ν u j + bk (bCour ν u (j + 1)) * bP φ u (j + 1) ≤ 1 := by
  have c0 := (cour_cases hν u j).resolve_right fun k => k.1 s0
  have c1 := (cour_cases hν u (j + 1)).resolve_right fun k => k.1 s1
  refine two_speeds h hs (cell_bounds hν hu j).2 (cell_bounds hν hu (j + 1)).2 (cell_bounds hν hu (j + 1 + 1)).2
    c0.2 c1.2 (mul_nonneg hν (abs_nonneg _)) fun hr => ?_
  have := ratio_right ν u (j + 1) s1 hr
  rwa [add_sub_cancel_right] at this

/-- Both speeds to the left, or 0. -/
lemma left_pair {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N) (s0 : ¬ 0 < bSpeed u j)
    (s1 : ¬ 0 < bSpeed u (j + 1)) :
    bCour ν u (j + 1) + bk (bCour ν u j) * bP φ u j ≤ 1 := by
  have c0 := (cour_cases hν u j).resolve_left fun k => s0 k.1
  have c1 := (cour_cases hν u (j + 1)).resolve_left fun k => s1 k.1
  refine two_speeds h hs (y0 := -(ν * u (j + 1 + 1))) (y1 := -(ν * u (j + 1))) (y2 := -(ν * u j))
    (by linarith [(cell_bounds hν hu (j + 1 + 1)).1]) (by linarith [(cell_bounds hν hu (j + 1)).1])
    (by linarith [(cell_bounds hν hu j).1]) (by linarith [c1.2]) (by linarith [c0.2])
    (mul_nonneg hν (abs_nonneg _)) fun hr => ?_
  linarith [ratio_left ν u j s0 hr]

/-! ### The range -/

/-- The two coefficients at one cell sum to at most 1. This gives (R). -/
lemma coeffs_cell_full {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) (i : ZMod N) :
    (burgersC φ ν u i + E i) + (burgersD φ ν u (i - 1) + E (i - 1)) ≤ 1 := by
  have hl := hs.le_one h
  have hP := h.P_le_two
  have hP0 := h.P_pos
  obtain ⟨a0, a1, a2, a3, a4, a5⟩ := product_bounds h hν hl hu i
  obtain ⟨b0, b1, b2, b3, b4, b5⟩ := product_bounds h hν hl hu (i - 1)
  have x0 := cell_bounds hν hu (i - 1)
  have x1 := cell_bounds hν hu i
  have x2 := cell_bounds hν hu (i + 1)
  have c0 := cour_cases hν u (i - 1)
  have c1 := cour_cases hν u i
  have e0 := hE (i - 1)
  have e1 := hE i
  have r := right_pair h hs hν hu (i - 1)
  have l := left_pair h hs hν hu (i - 1)
  rw [sub_add_cancel] at c0 e0 r l
  unfold burgersC burgersD
  rw [sub_add_cancel]
  rcases c0 with ⟨s0, c0⟩ | ⟨s0, c0⟩ <;> rcases c1 with ⟨s1, c1⟩ | ⟨s1, c1⟩ <;>
    simp only [s0, s1, if_true, if_false]
  · have r := r s0 s1
    rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩ <;> linarith
  · rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩ <;> linarith
  · rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩ <;> linarith
  · have l := l s0 s1
    rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩ <;> linarith

lemma extraStep_inRange_full {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam) (hν : 0 ≤ ν)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) : InRange u (extraStep φ ν u E) := by
  intro i
  have hl := hs.le_one h
  exact harten_max_principle u _ _ i (coeffs_nonneg h hν hl hu hE i).1 (coeffs_nonneg h hν hl hu hE (i - 1)).2
    (coeffs_cell_full h hs hν hu hE i)

/-! ### The total variation -/

/-- Both neighbours contribute to the coefficients at one interface: this is where 7/8 is used. -/
lemma both_neighbours {lam x c : α} (hl : lam ≤ 7 / 8) (hx : x ≤ c) : (x + lam) / 2 + c * (1 - c) ≤ 1 := by
  rcases le_or_gt (1 / 2) x with h | h
  · have h1 : 0 ≤ (c - x) * (c + x - 1) := mul_nonneg (by linarith) (by linarith)
    nlinarith [sq_nonneg (x - 3 / 4)]
  · nlinarith [sq_nonneg (c - 1 / 2)]

/-- The sum of the coefficients at one interface with speed `s > 0`, without the fix. The scaled cells at the interface
are `a` and `x`; `l` comes from the interface behind, `r` from the one ahead. -/
lemma same_scalar {lam P a x cm l r : α} (hl : lam ≤ 7 / 8) (hP : P ≤ 2) (hx : x ≤ lam) (e : 2 * cm = a + x)
    (r1 : cm + r ≤ 1) (r2 : r ≤ P / 8) (l1 : l ≤ P / 8) (l2 : 2 * l ≤ lam - a) (l3 : 0 ≤ a → l = 0 ∨ a ≤ x)
    (r3 : a ≤ x → r = 0 ∨ ∃ c, x ≤ c ∧ r ≤ c * (1 - c)) : cm + l + r ≤ 1 := by
  rcases lt_or_ge a 0 with ha | ha
  · linarith
  · rcases l3 ha with h | h
    · linarith
    · rcases r3 h with h | ⟨c, h1, h2⟩
      · linarith
      · linarith [both_neighbours hl h1]

lemma product_le {φ : α → α} {P : α} (h : LimiterClass φ P) {c : α} (h0 : 0 ≤ c) (h1 : c ≤ 1) (r : α) :
    bk c * (φ r / r) ≤ c * (1 - c) := by
  have := mul_le_mul_of_nonneg_left ((slope_bounds h r).2.2.2.trans h.P_le_two) (bk_bounds h0 h1).1
  unfold bk at this ⊢
  linarith

omit [IsStrictOrderedRing α] in
lemma product_zero {φ : α → α} {P : α} (h : LimiterClass φ P) (k : α) {r : α} (hr : r ≤ 0) : k * (φ r / r) = 0 := by
  rw [h.zero r hr, zero_div, mul_zero]

/-- A positive ratio makes two neighbouring jumps go the same way. -/
lemma jump_nonneg {R d e : α} (hR : 0 < R) (h : R * d = e) (he : 0 ≤ e) : 0 ≤ d := by
  by_contra hd
  linarith [mul_neg_of_pos_of_neg hR (not_le.mp hd)]

/-- The two coefficients at one interface sum to at most 1 if `lam <= 7/8`. This gives (T). -/
lemma coeffs_same_full {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam)
    (hl7 : lam ≤ 7 / 8) (hν : 0 ≤ ν) {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E)
    (j : ZMod N) : (burgersC φ ν u j + E j) + (burgersD φ ν u j + E j) ≤ 1 := by
  have hl := hs.le_one h
  have hP := h.P_le_two
  have hP0 := h.P_pos
  obtain ⟨a0, a1, a2, -, -, -⟩ := product_bounds h hν hl hu j
  obtain ⟨b0, -, -, b1, b2, b3⟩ := product_bounds h hν hl hu (j - 1)
  obtain ⟨d0, -, -, d1, d2, d3⟩ := product_bounds h hν hl hu (j + 1)
  have x0 := cell_bounds hν hu (j - 1)
  have x1 := cell_bounds hν hu j
  have x2 := cell_bounds hν hu (j + 1)
  have x3 := cell_bounds hν hu (j + 1 + 1)
  have c0 := cour_cases hν u (j - 1)
  have c2 := cour_cases hν u (j + 1)
  have right := right_pair h hs hν hu j
  have left := left_pair h hs hν hu (j - 1)
  have rl := ratio_left ν u (j - 1)
  have rr := ratio_right ν u (j + 1)
  rw [sub_add_cancel] at c0 left rl
  rw [add_sub_cancel_right] at rr
  have cj : bCour ν u j ≤ 1 := by rcases cour_cases hν u j with ⟨-, k⟩ | ⟨-, k⟩ <;> linarith
  unfold burgersC burgersD
  -- the terms of the two neighbouring interfaces, whatever the signs of their speeds
  obtain ⟨l, hl0, hl1, hl2, hl3, hl4⟩ : ∃ l, l = (if 0 < bSpeed u (j - 1) then 0
      else bk (bCour ν u (j - 1)) * bP φ u (j - 1)) ∧ l ≤ P / 8 ∧ 2 * l ≤ lam - ν * u j ∧
      (0 ≤ ν * u j → l = 0 ∨ ν * u j ≤ ν * u (j + 1)) ∧
      (¬ 0 < bSpeed u j → bCour ν u j + l ≤ 1 ∧
        (-(ν * u (j + 1)) ≤ -(ν * u j) → l = 0 ∨ ∃ c, -(ν * u j) ≤ c ∧ l ≤ c * (1 - c))) := by
    refine ⟨_, rfl, ?_⟩
    rcases c0 with ⟨s0, c0⟩ | ⟨s0, c0⟩ <;> simp only [s0, if_true, if_false]
    · exact ⟨by linarith, by linarith, fun _ => .inl trivial, fun _ => ⟨by linarith, fun _ => .inl trivial⟩⟩
    · refine ⟨b2, by linarith, fun y => ?_, fun s1 => ⟨left s0 s1, fun y => ?_⟩⟩
      · rcases le_or_gt (bRatio u (j - 1)) 0 with hr | hr
        · exact .inl (product_zero h _ hr)
        · right
          have k := mul_nonneg hr.le (by linarith : 0 ≤ ν * u j - ν * u (j - 1))
          linarith [rl s0 hr]
      · rcases le_or_gt (bRatio u (j - 1)) 0 with hr | hr
        · exact .inl (product_zero h _ hr)
        · right
          have k := jump_nonneg hr (rl s0 hr) (by linarith)
          exact ⟨bCour ν u (j - 1), by linarith, product_le h b0 (by linarith) _⟩
  obtain ⟨r, hr0, hr1, hr2, hr3, hr4⟩ : ∃ r, r = (if 0 < bSpeed u (j + 1)
      then bk (bCour ν u (j + 1)) * bP φ u (j + 1) else 0) ∧ r ≤ P / 8 ∧ 2 * r ≤ lam - -(ν * u (j + 1)) ∧
      (0 ≤ -(ν * u (j + 1)) → r = 0 ∨ -(ν * u (j + 1)) ≤ -(ν * u j)) ∧
      (0 < bSpeed u j → bCour ν u j + r ≤ 1 ∧
        (ν * u j ≤ ν * u (j + 1) → r = 0 ∨ ∃ c, ν * u (j + 1) ≤ c ∧ r ≤ c * (1 - c))) := by
    refine ⟨_, rfl, ?_⟩
    rcases c2 with ⟨s2, c2⟩ | ⟨s2, c2⟩ <;> simp only [s2, if_true, if_false]
    · refine ⟨d2, by linarith, fun y => ?_, fun s1 => ⟨right s1 s2, fun y => ?_⟩⟩
      · rcases le_or_gt (bRatio u (j + 1)) 0 with hr | hr
        · exact .inl (product_zero h _ hr)
        · right
          have k := mul_nonneg hr.le (by linarith : 0 ≤ ν * u (j + 1 + 1) - ν * u (j + 1))
          linarith [rr s2 hr]
      · rcases le_or_gt (bRatio u (j + 1)) 0 with hr | hr
        · exact .inl (product_zero h _ hr)
        · right
          have k := jump_nonneg hr (rr s2 hr) (by linarith)
          exact ⟨bCour ν u (j + 1), by linarith, product_le h d0 (by linarith) _⟩
    · exact ⟨by linarith, by linarith, fun _ => .inl trivial, fun _ => ⟨by linarith, fun _ => .inl trivial⟩⟩
  rw [← hl0, ← hr0]
  clear hl0 hr0 c0 c2 b1 b2 b3 d1 d2 d3 b0 d0 x0 x3 right left rl rr
  have e := hE j
  rcases cour_cases hν u j with ⟨s1, c1⟩ | ⟨s1, c1⟩ <;> simp only [s1, if_true, if_false]
  · rcases e with e | ⟨e1, e2, e3, e4, e5⟩
    · obtain ⟨k1, k2⟩ := hr4 s1
      linarith [same_scalar hl7 hP x2.2 c1 k1 hr1 hl1 hl2 hl3 k2]
    · linarith
  · rcases e with e | ⟨e1, e2, e3, e4, e5⟩
    · obtain ⟨k1, k2⟩ := hl4 s1
      linarith [same_scalar hl7 hP (by linarith : -(ν * u j) ≤ lam) (by linarith) k1 hl1 hr1 hr2 hr3 k2]
    · linarith

lemma extraStep_tv_full [NeZero N] {φ : α → α} {P ν lam : α} (h : LimiterClass φ P) (hs : StepCondition φ lam)
    (hl7 : lam ≤ 7 / 8) (hν : 0 ≤ ν) {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) :
    TV (extraStep φ ν u E) ≤ TV u := by
  have hl := hs.le_one h
  exact harten_tvd u _ _ (fun j => (coeffs_nonneg h hν hl hu hE j).1) (fun j => (coeffs_nonneg h hν hl hu hE j).2)
    (coeffs_same_full h hs hl7 hν hu hE)

/-! ### Not enough if the condition fails -/

omit [IsStrictOrderedRing α] in
/-- Where the data are not transonic at the two interfaces of a cell, the entropy fix does not touch the cell. -/
lemma fix_eq_at (φ : α → α) (ν : α) (u : ZMod N → α) (i : ZMod N) (h0 : ¬ (u (i - 1) < 0 ∧ 0 < u i))
    (h1 : ¬ (u i < 0 ∧ 0 < u (i + 1))) : burgersStepFix φ ν u i = burgersStep φ ν u i := by
  unfold burgersStepFix burgersStep fixPlus fixMinus
  rw [sub_add_cancel, if_neg h0, if_neg h1]

/-- Cell 2 of `[L, L, x, B, B, B]` after one step with `nu = 1`. -/
lemma fail_two (φ : α → α) (h0 : φ 0 = 0) {L x B r : α} (s1 : 0 < (L + x) / 2) (s2 : 0 < (x + B) / 2)
    (hr : (x - L) / (B - x) = r) (u : ZMod 6 → α) (hu : u = ![L, L, x, B, B, B]) :
    burgersStep φ 1 u 2
      = x - (L + x) / 2 * (x - L) - (x + B) / 2 * (1 - (x + B) / 2) / 2 * (φ r * (B - x)) := by
  have i1 : (2 - 1 : ZMod 6) = 1 := rfl
  have i2 : (1 - 1 : ZMod 6) = 0 := rfl
  have i3 : (2 + 1 : ZMod 6) = 3 := rfl
  have i4 : (1 + 1 : ZMod 6) = 2 := rfl
  have u0 : u 0 = L := by rw [hu]; rfl
  have u1 : u 1 = L := by rw [hu]; rfl
  have u2 : u 2 = x := by rw [hu]; rfl
  have u3 : u 3 = B := by rw [hu]; rfl
  simp only [burgersStep, bCorr, bRatio, bSpeed, i1, i2, i3, i4, u0, u1, u2, u3, if_pos s1, if_pos s2,
    max_eq_left s1.le, min_eq_right s2.le, abs_of_pos s2, sub_self, zero_div, h0, hr]
  ring

/-- The six cells `failData`: both properties fail there, with the entropy fix off and on. -/
lemma failData_fails {φ : α → α} (h0 : φ 0 = 0) {lam r c : α} (hr : 0 < r) (hc : 0 < c) (hcl : c < lam)
    (hbad : 1 - lam + r / (1 + 2 * r) * (lam - c) < φ r / r * (c * (1 - c) / 2)) :
    (∀ j, 1 * |failData lam r c j| ≤ lam) ∧ ∀ efix, ¬ InRange (failData lam r c) (classStep φ efix 1 (failData lam r c)) ∧
      ¬ TV (classStep φ efix 1 (failData lam r c)) ≤ TV (failData lam r c) := by
  have hd : 0 < 1 + 2 * r := by linarith
  obtain ⟨t, ht⟩ : ∃ t, t = (lam - c) / (1 + 2 * r) := ⟨_, rfl⟩
  have ht1 : t * (1 + 2 * r) = lam - c := by rw [ht, div_mul_cancel₀ _ hd.ne']
  have ht0 : 0 < t := by rw [ht]; exact div_pos (by linarith) hd
  have hrt : 0 < r * t := mul_pos hr ht0
  obtain ⟨p, hp⟩ : ∃ p, p = φ r / r := ⟨_, rfl⟩
  have hpr : φ r = p * r := by rw [hp, div_mul_cancel₀ _ hr.ne']
  have hq : r / (1 + 2 * r) * (lam - c) = r * t := by rw [ht]; ring
  rw [← hp, hq] at hbad
  obtain ⟨x, hx⟩ : ∃ x, x = lam - 2 * r * t := ⟨_, rfl⟩
  obtain ⟨B, hB⟩ : ∃ B, B = lam - 2 * (1 + r) * t := ⟨_, rfl⟩
  have hxB : x - B = 2 * t := by rw [hx, hB]; ring
  have hxc : (x + B) / 2 = c := by rw [hx, hB]; linear_combination -ht1
  obtain ⟨u, hu'⟩ : ∃ u, u = failData lam r c := ⟨_, rfl⟩
  have hu : u = ![lam, lam, x, B, B, B] := by rw [hu', failData, ← ht, hx, hB]
  rw [← hu']
  have u0 : u 0 = lam := by rw [hu]; rfl
  have u1 : u 1 = lam := by rw [hu]; rfl
  have u2 : u 2 = x := by rw [hu]; rfl
  have u3 : u 3 = B := by rw [hu]; rfl
  have u4 : u 4 = B := by rw [hu]; rfl
  have u5 : u 5 = B := by rw [hu]; rfl
  have hl0 : 0 < lam := hc.trans hcl
  have x0 : 0 < x := by linarith
  have x1 : x < lam := by linarith
  have B0 : -lam ≤ B := by linarith
  have h2 : lam < burgersStep φ 1 u 2 := by
    have hr' : (x - lam) / (B - x) = r := by
      rw [div_eq_iff (by linarith)]
      linear_combination hx + r * hxB
    rw [fail_two φ h0 (by linarith) (by linarith) hr' u hu, hxc, hpr]
    have k := mul_pos hrt (sub_pos.mpr hbad)
    have e : x - (lam + x) / 2 * (x - lam) - c * (1 - c) / 2 * (p * r * (B - x))
        = lam + 2 * (r * t * (p * (c * (1 - c) / 2) - (1 - lam + r * t))) := by
      have hB' : B - x = -(2 * t) := by linarith
      rw [hB', hx]
      ring
    rw [e]
    linarith
  have h4 : burgersStep φ 1 u 4 = B := sharp_four φ u hu
  have f2 : burgersStepFix φ 1 u 2 = burgersStep φ 1 u 2 := by
    refine fix_eq_at φ 1 u 2 (fun k => ?_) (fun k => ?_)
    · have k := k.1
      rw [show (2 - 1 : ZMod 6) = 1 from rfl, u1] at k
      linarith
    · have k := k.1
      rw [u2] at k
      linarith
  have f4 : burgersStepFix φ 1 u 4 = burgersStep φ 1 u 4 := by
    refine fix_eq_at φ 1 u 4 (fun k => ?_) (fun k => ?_)
    · rw [show (4 - 1 : ZMod 6) = 3 from rfl, u3, u4] at k
      linarith [k.1, k.2]
    · rw [show (4 + 1 : ZMod 6) = 5 from rfl, u4, u5] at k
      linarith [k.1, k.2]
  have tvu : TV u = 2 * (lam - B) := by
    have k : TV u = |u 1 - u 0| + |u 2 - u 1| + |u 3 - u 2| + |u 4 - u 3| + |u 5 - u 4| + |u 0 - u 5| :=
      Fin.sum_univ_six (M := α) (fun i : ZMod 6 => |u (i + 1) - u i|)
    rw [k, u0, u1, u2, u3, u4, u5, abs_of_nonpos (show x - lam ≤ 0 by linarith),
      abs_of_nonpos (show B - x ≤ 0 by linarith), abs_of_nonneg (show 0 ≤ lam - B by linarith)]
    simp only [sub_self, abs_zero]
    ring
  have main : ∀ v : ZMod 6 → α, lam < v 2 → v 4 = B → ¬ InRange u v ∧ ¬ TV v ≤ TV u := by
    intro v v2 v4
    constructor
    · intro k
      have k := (k 2).2
      rw [show (2 - 1 : ZMod 6) = 1 from rfl, show (2 + 1 : ZMod 6) = 3 from rfl, u1, u2, u3,
        max_eq_left (max_le (by linarith) (by linarith))] at k
      linarith
    · intro k
      have k2 := tv_six v
      rw [v4] at k2
      linarith
  refine ⟨fun j => ?_, fun efix => ?_⟩
  · rw [one_mul, abs_le, hu]
    fin_cases j
    exacts [⟨by change -lam ≤ lam; linarith, le_rfl⟩, ⟨by change -lam ≤ lam; linarith, le_rfl⟩,
      ⟨by change -lam ≤ x; linarith, x1.le⟩, ⟨B0, by change B ≤ lam; linarith⟩, ⟨B0, by change B ≤ lam; linarith⟩,
      ⟨B0, by change B ≤ lam; linarith⟩]
  · cases efix
    · exact main _ h2 h4
    · exact main _ (h2.trans_eq f2.symm) (f4.trans h4)

/-- If the condition fails at `lam`, there are six cells with `nu |u j| <= lam` on which both properties fail, with the
entropy fix off and on. -/
theorem full_fails {φ : α → α} {P : α} (h : LimiterClass φ P) {lam : α} (hs : ¬ StepCondition φ lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ∀ efix,
      ¬ InRange u (classStep φ efix nu u) ∧ ¬ TV (classStep φ efix nu u) ≤ TV u := by
  unfold StepCondition at hs
  push Not at hs
  obtain ⟨r, c, hr, hc, hcl, hbad⟩ := hs
  obtain ⟨h1, h2⟩ := failData_fails (h.zero 0 le_rfl) hr hc hcl hbad
  exact ⟨1, failData lam r c, one_pos, h1, h2⟩

/-! ### The two-way statements -/

/-- The range, for the whole class: the condition is exact at every `lam`. -/
theorem full_range_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔ StepCondition φ lam := by
  constructor
  · intro H
    by_contra hs
    obtain ⟨nu, u, h0, h1, h2⟩ := full_fails h hs
    exact (h2 efix).1 (H 6 nu u h0 h1)
  · intro hs N _ nu u h0 hu
    cases efix
    · change InRange u (burgersStep φ nu u)
      rw [burgersStep_extra φ (h.zero 0 le_rfl)]
      exact extraStep_inRange_full h hs h0.le hu (zero_small nu u)
    · change InRange u (burgersStepFix φ nu u)
      rw [burgersStepFix_extra φ (h.zero 0 le_rfl)]
      exact extraStep_inRange_full h hs h0.le hu (fixExtra_small h0.le u)

/-- The total variation, for the whole class: the condition is exact at every `lam` up to 7/8. -/
theorem full_tv_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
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
      exact extraStep_tv_full h hs hl h0.le hu (zero_small nu u)
    · change TV (burgersStepFix φ nu u) ≤ TV u
      rw [burgersStepFix_extra φ (h.zero 0 le_rfl)]
      exact extraStep_tv_full h hs hl h0.le hu (fixExtra_small h0.le u)

/-- The total variation at every `lam`, if `phi(r)/r` comes arbitrarily close to some `Q >= 1` near `0+`. -/
theorem full_tv_iff_of_slope {φ : α → α} {P Q : α} (h : LimiterClass φ P) (hQ : SlopeNearZero φ Q) (hQ1 : 1 ≤ Q)
    (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ StepCondition φ lam := by
  rcases le_or_gt lam (7 / 8) with hl | hl
  · exact full_tv_iff h efix (by linarith)
  · have hs : ¬ StepCondition φ lam := fun hs => by linarith [hs.le_of_slope h hQ]
    refine iff_of_false (fun H => ?_) hs
    obtain ⟨nu, u, h0, h1, h2⟩ := full_fails h hs
    exact (h2 efix).2 (H 6 nu u h0 h1)

/-! ### Van Albada -/

theorem vanAlbada_inClass : LimiterClass (vanAlbada : α → α) 2 := by
  refine ⟨two_pos, le_rfl, fun r hr => if_pos hr, fun r hr => ?_, fun r hr => ?_, fun r hr => ?_⟩ <;>
    unfold vanAlbada <;> rw [if_neg (not_le.mpr hr)]
  · positivity
  · rw [div_le_iff₀ (by positivity)]
    nlinarith [sq_nonneg (r - 1)]
  · rw [div_le_iff₀ (by positivity)]
    nlinarith [mul_pos hr (by nlinarith [sq_nonneg (4 * r - 1)] : 0 < 1 - r + 2 * r ^ 2)]

theorem vanAlbada_slopeNearZero : SlopeNearZero (vanAlbada : α → α) 1 := by
  intro eta h1 delta h2
  obtain ⟨r, hr0, hr⟩ := exists_between (lt_min h2 one_pos)
  obtain ⟨hr1, hr2⟩ := lt_min_iff.mp hr
  refine ⟨r, hr0, hr1, ?_⟩
  unfold vanAlbada
  rw [if_neg (not_le.mpr hr0), le_div_iff₀ (by positivity)]
  have h3 : 0 < eta * r * (1 + r ^ 2) := by positivity
  have h4 : 0 < r * r * (1 - r) := mul_pos (mul_pos hr0 hr0) (by linarith)
  nlinarith

/-- `x^2 p/2 - x (p/2 + q) + k >= 0` if its discriminant is not positive. -/
lemma quadratic_nonneg {p q k c : α} (hp : 0 < p) (h : (p / 2 + q) ^ 2 ≤ 2 * p * k) :
    p * (c * (1 - c) / 2) ≤ k - q * c := by
  have h1 : 0 ≤ 2 * p * (k - q * c - p * (c * (1 - c) / 2)) := by
    linarith [sq_nonneg (p * c - (p / 2 + q))]
  have h2 := nonneg_of_mul_nonneg_right h1 (by linarith : 0 < 2 * p)
  linarith

lemma vanAlbada_stepCondition : StepCondition (vanAlbada : α → α) (7 / 8) := by
  intro r c hr hc hcl
  have hp : vanAlbada r / r = (1 + r) / (1 + r ^ 2) := by
    unfold vanAlbada
    rw [if_neg (not_le.mpr hr)]
    field_simp
    ring
  rw [hp]
  have d1 : 0 < 1 + r ^ 2 := by positivity
  have d2 : 0 < 1 + 2 * r := by positivity
  have p0 : 0 < (1 + r) / (1 + r ^ 2) := by positivity
  rcases le_or_gt r 2 with h2 | h2
  · -- the discriminant is not positive
    have key : (1 + r) / (1 + r ^ 2) / 8 + 7 / 4 * ((1 + r) / (1 + r ^ 2)) * (r / (1 + 2 * r)) + (1 + r) / (1 + r ^ 2) / 8
        - ((1 + r) / (1 + r ^ 2) / 2 + r / (1 + 2 * r)) ^ 2
        = r * (2 + r + 6 * r ^ 2 + 5 * r ^ 3 + r ^ 4 * (10 - 4 * r)) / (4 * ((1 + r ^ 2) ^ 2 * (1 + 2 * r) ^ 2)) := by
      field_simp
      ring
    have pos : 0 ≤ r * (2 + r + 6 * r ^ 2 + 5 * r ^ 3 + r ^ 4 * (10 - 4 * r))
        / (4 * ((1 + r ^ 2) ^ 2 * (1 + 2 * r) ^ 2)) := by
      have : 0 ≤ 10 - 4 * r := by linarith
      positivity
    have := quadratic_nonneg (k := 1 / 8 + 7 / 8 * (r / (1 + 2 * r))) (q := r / (1 + 2 * r)) (c := c) p0 (by linarith)
    linarith
  · -- here `phi(r)/r <= 3/5` and `r/(1 + 2r) >= 2/5`
    have p1 : (1 + r) / (1 + r ^ 2) ≤ 3 / 5 := by rw [div_le_iff₀ d1]; nlinarith
    have q1 : 2 / 5 ≤ r / (1 + 2 * r) := by rw [le_div_iff₀ d2]; linarith
    have k1 := mul_le_mul_of_nonneg_right p1 (by nlinarith : 0 ≤ c * (1 - c) / 2)
    have k2 := mul_le_mul_of_nonneg_right q1 (by linarith : 0 ≤ 7 / 8 - c)
    nlinarith [mul_pos (sub_pos.mpr hcl) (sub_pos.mpr hcl)]

lemma vanAlbada_condition_iff (lam : α) : StepCondition vanAlbada lam ↔ lam ≤ 7 / 8 :=
  ⟨fun hs => by linarith [hs.le_of_slope vanAlbada_inClass vanAlbada_slopeNearZero],
    fun hl => vanAlbada_stepCondition.mono hl⟩

/-- Van Albada's formula, set to 0 for `r <= 0`: the range is kept exactly up to 7/8. -/
theorem vanAlbada_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep vanAlbada efix nu u)) ↔ lam ≤ 7 / 8 :=
  (full_range_iff vanAlbada_inClass efix lam).trans (vanAlbada_condition_iff lam)

/-- Van Albada's formula, set to 0 for `r <= 0`: the total variation does not grow exactly up to 7/8. -/
theorem vanAlbada_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep vanAlbada efix nu u) ≤ TV u) ↔ lam ≤ 7 / 8 :=
  (full_tv_iff_of_slope vanAlbada_inClass vanAlbada_slopeNearZero le_rfl efix lam).trans (vanAlbada_condition_iff lam)

/-- Just above the limit, at `lam = 0.876`: explicit cells on which both properties fail, with the entropy fix off and
on. They are `failData` at `r = 1/1000`, `c = 1/2`. -/
theorem vanAlbada_876 (u : ZMod 6 → α)
    (hu : u = ![219 / 250, 219 / 250, 877 / 1002, 125 / 1002, 125 / 1002, 125 / 1002]) :
    (∀ j, 1 * |u j| ≤ 219 / 250) ∧ ∀ efix,
      ¬ InRange u (classStep vanAlbada efix 1 u) ∧ ¬ TV (classStep vanAlbada efix 1 u) ≤ TV u := by
  have e : u = failData (219 / 250) (1 / 1000) (1 / 2) := by
    rw [hu, failData]
    norm_num
  rw [e]
  refine failData_fails (φ := vanAlbada) (lam := (219 / 250 : α)) (r := 1 / 1000) (c := 1 / 2)
    (vanAlbada_inClass.zero 0 le_rfl) (by norm_num) (by norm_num) (by norm_num) ?_
  rw [vanAlbada, if_neg (by norm_num)]
  norm_num

/-! ### A limiter that neither older bound decides -/

theorem steep_inClass : LimiterClass (steep : α → α) 2 := by
  refine ⟨two_pos, le_rfl, fun r hr => if_pos hr, fun r hr => ?_, fun r hr => ?_, fun r hr => ?_⟩ <;>
    unfold steep <;> rw [if_neg (not_le.mpr hr)]
  · exact le_min (le_min (by positivity) (by positivity)) zero_le_two
  · exact min_le_right _ _
  · exact (min_le_left _ _).trans (min_le_right _ _)

lemma steep_small {r : α} (h0 : 0 < r) (h1 : r ≤ 1 / 8) : steep r = r + 8 * r ^ 2 := by
  have h2 : 0 ≤ r * (1 / 8 - r) := mul_nonneg h0.le (by linarith)
  unfold steep
  rw [if_neg (not_le.mpr h0), min_eq_left (show r + 8 * r ^ 2 ≤ 2 * r by nlinarith), min_eq_left (by nlinarith)]

theorem steep_slopeNearZero : SlopeNearZero (steep : α → α) 1 := by
  intro eta h1 delta h2
  obtain ⟨r, hr0, hr⟩ := exists_between (lt_min h2 (by norm_num : (0 : α) < 1 / 8))
  obtain ⟨hr1, hr2⟩ := lt_min_iff.mp hr
  refine ⟨r, hr0, hr1, ?_⟩
  rw [steep_small hr0 hr2.le]
  nlinarith [mul_pos h1 hr0]

lemma steep_stepCondition : StepCondition (steep : α → α) (31 / 40) := by
  intro r c hr hc hcl
  have d2 : 0 < 1 + 2 * r := by positivity
  rcases le_or_gt (1 / 8) r with h8 | h8
  · -- the slope is at most 2, and `q = r/(1 + 2r)` lies between 1/10 and 1/2
    have p1 := (slope_bounds steep_inClass r).2.2.2
    obtain ⟨-, q2, -, -⟩ := ratio_part hr
    have q1 : 1 / 10 ≤ r / (1 + 2 * r) := by rw [le_div_iff₀ d2]; linarith
    have k1 := mul_le_mul_of_nonneg_right p1 (by nlinarith : 0 ≤ c * (1 - c) / 2)
    have k2 := mul_nonneg (sub_nonneg.mpr q1) (by linarith : 0 ≤ 1 - r / (1 + 2 * r))
    have k3 := quadratic_nonneg (k := 9 / 40 + 31 / 40 * (r / (1 + 2 * r))) (q := r / (1 + 2 * r)) (c := c)
      (two_pos : (0 : α) < 2) (by linarith)
    linarith
  · have hp : steep r / r = 1 + 8 * r := by
      rw [steep_small hr h8.le]
      field_simp
    rw [hp]
    have key : 2 * (1 + 8 * r) * (9 / 40 + 31 / 40 * (r / (1 + 2 * r))) - ((1 + 8 * r) / 2 + r / (1 + 2 * r)) ^ 2
        = (1 - 8 * r) * (4 + 51 * r + 162 * r ^ 2 + 160 * r ^ 3) / (20 * (1 + 2 * r) ^ 2) := by
      field_simp
      ring
    have pos : 0 ≤ (1 - 8 * r) * (4 + 51 * r + 162 * r ^ 2 + 160 * r ^ 3) / (20 * (1 + 2 * r) ^ 2) := by
      have : 0 ≤ 1 - 8 * r := by linarith
      positivity
    have := quadratic_nonneg (k := 9 / 40 + 31 / 40 * (r / (1 + 2 * r))) (q := r / (1 + 2 * r)) (c := c)
      (by linarith : 0 < 1 + 8 * r) (by linarith)
    linarith

lemma steep_condition_iff (lam : α) : StepCondition steep lam ↔ lam ≤ 31 / 40 := by
  refine ⟨fun hs => ?_, fun hl => steep_stepCondition.mono hl⟩
  by_contra hl
  have h := hs (1 / 8) (11 / 20) (by norm_num) (by norm_num) (by linarith)
  rw [steep_small (by norm_num) le_rfl] at h
  norm_num at h
  linarith

/-- `steep`: the range is kept exactly up to 31/40, between `1 - 2/8` and `1 - 1/8`. -/
theorem steep_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep steep efix nu u)) ↔ lam ≤ 31 / 40 :=
  (full_range_iff steep_inClass efix lam).trans (steep_condition_iff lam)

/-- `steep`: the total variation does not grow exactly up to 31/40. -/
theorem steep_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep steep efix nu u) ≤ TV u) ↔ lam ≤ 31 / 40 :=
  (full_tv_iff_of_slope steep_inClass steep_slopeNearZero le_rfl efix lam).trans (steep_condition_iff lam)

/-! ### Minmod and van Leer again, from the condition -/

/-- With the slope near `0+` equal to the bound `P`, the condition is the old limit. -/
theorem stepCondition_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (lam : α) :
    StepCondition φ lam ↔ lam ≤ 1 - P / 8 :=
  ⟨fun hs => hs.le_of_slope h hP, fun hl => h.stepCondition.mono hl⟩

lemma minmod_condition_iff (lam : α) : StepCondition PhysVerify.BurgersOrder2.minmod lam ↔ lam ≤ 7 / 8 := by
  have h := stepCondition_iff (NamedLimiter.inClass .minmod) (NamedLimiter.slopeNearZero .minmod) lam
  rwa [show (1 - NamedLimiter.minmod.P / 8 : α) = 7 / 8 by simp only [NamedLimiter.P]; norm_num] at h

lemma vanLeer_condition_iff (lam : α) : StepCondition vanLeer lam ↔ lam ≤ 3 / 4 := by
  have h := stepCondition_iff (NamedLimiter.inClass .vanLeer) (NamedLimiter.slopeNearZero .vanLeer) lam
  rwa [show (1 - NamedLimiter.vanLeer.P / 8 : α) = 3 / 4 by simp only [NamedLimiter.P]; norm_num] at h

theorem minmod_full_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep PhysVerify.BurgersOrder2.minmod efix nu u)) ↔ lam ≤ 7 / 8 :=
  (full_range_iff (NamedLimiter.inClass .minmod) efix lam).trans (minmod_condition_iff lam)

theorem minmod_full_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep PhysVerify.BurgersOrder2.minmod efix nu u) ≤ TV u) ↔ lam ≤ 7 / 8 :=
  (full_tv_iff_of_slope (NamedLimiter.inClass .minmod) (NamedLimiter.slopeNearZero .minmod) le_rfl efix lam).trans
    (minmod_condition_iff lam)

theorem vanLeer_full_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep vanLeer efix nu u)) ↔ lam ≤ 3 / 4 :=
  (full_range_iff (NamedLimiter.inClass .vanLeer) efix lam).trans (vanLeer_condition_iff lam)

theorem vanLeer_full_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep vanLeer efix nu u) ≤ TV u) ↔ lam ≤ 3 / 4 :=
  (full_tv_iff_of_slope (NamedLimiter.inClass .vanLeer) (NamedLimiter.slopeNearZero .vanLeer) one_le_two efix lam).trans
    (vanLeer_condition_iff lam)

end OrderTwoLimit
