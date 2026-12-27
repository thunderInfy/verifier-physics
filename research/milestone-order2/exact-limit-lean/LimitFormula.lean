import ClassLimitFull

/-!
# The exact limit as a formula in the limiter alone

`StepCondition phi lam` runs over two variables, the jump ratio `r` and the Courant number `c`. Here `c` is eliminated.
With `p = phi(r)/r` and `q = r/(1 + 2r)`, the ratio `r` asks for `lam <= 1 - (p - 2q)^2/(8p(1 - q))` if `2q < p`, and for
nothing beyond `lam <= 1` otherwise.

At `r = 1` this gives the bound 47/48 for every limiter in the class with `phi(1) = 1`. Above it both the range and the
total variation fail on some data (`one_fails`), in one step on Burgers. `quad`, which is `min(r^2, 1)` for `r > 0`, reaches
47/48 for the range (`quad_range_iff`). For the total variation we know this only up to 7/8 (`quad_tv`); from there to 47/48
it is open. The hand proof is in `EXACT_LIMIT.md`.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]

/-- `min(r^2, 1)`, set to 0 for `r <= 0`. -/
def quad (r : α) : α := if r ≤ 0 then 0 else min (r ^ 2) 1

variable [IsStrictOrderedRing α]

/-! ### One jump ratio: `c` is eliminated -/

/-- The condition at the worst `c`, or at `lam` if that comes first, gives the formula. -/
lemma formula_of_condition {p q lam : α} (hq : 0 < q) (hq2 : q ≤ 1 / 2) (hp2 : p ≤ 2) (hpq : 2 * q < p)
    (H : ∀ c, 0 < c → c < lam → p * (c * (1 - c) / 2) ≤ 1 - lam + q * (lam - c)) :
    lam ≤ 1 - (p - 2 * q) ^ 2 / (8 * p * (1 - q)) := by
  have hp : 0 < p := by linarith
  have hD : 0 < 8 * p * (1 - q) := mul_pos (by linarith) (by linarith)
  suffices (p - 2 * q) ^ 2 / (8 * p * (1 - q)) ≤ 1 - lam by linarith
  rw [div_le_iff₀ hD]
  obtain ⟨e, he⟩ : ∃ e, e = q / p := ⟨_, rfl⟩
  have hep : e * p = q := by rw [he, div_mul_cancel₀ _ hp.ne']
  have he0 : 0 < e := by rw [he]; exact div_pos hq hp
  rcases lt_or_ge (1 / 2 + e) lam with hc | hc
  · have k := mul_le_mul_of_nonneg_left (H (1 / 2 + e) (by linarith) hc) (by linarith : 0 ≤ 8 * p)
    have k1 : 8 * p * (p * ((1 / 2 + e) * (1 - (1 / 2 + e)) / 2)) = p ^ 2 - 4 * q ^ 2 := by rw [← hep]; ring
    have k2 : 8 * p * (1 - lam + q * (lam - (1 / 2 + e)))
        = 8 * p * (1 - lam) + 8 * p * q * lam - 4 * p * q - 8 * q ^ 2 := by
      linear_combination -(8 * q) * hep
    rw [k1, k2] at k
    linarith
  · have k1 : 0 ≤ 8 * (1 - q) * (p * (1 / 2 + e - lam)) :=
      mul_nonneg (by linarith) (mul_nonneg hp.le (by linarith))
    have k2 : 0 ≤ (p - 2 * q) * (4 * (1 - q) - (p - 2 * q)) := mul_nonneg (by linarith) (by linarith)
    have k3 : 8 * (1 - q) * (p * (1 / 2 + e - lam)) = (1 - lam) * (8 * p * (1 - q)) - 4 * (1 - q) * (p - 2 * q) := by
      linear_combination 8 * (1 - q) * hep
    linarith

/-- The formula gives the condition at every `c` below `lam`. -/
lemma condition_of_formula {p q lam c : α} (hq : 0 < q) (hq2 : q ≤ 1 / 2) (hl : lam ≤ 1)
    (H : 2 * q < p → lam ≤ 1 - (p - 2 * q) ^ 2 / (8 * p * (1 - q))) (hc : 0 < c) (hcl : c < lam) :
    p * (c * (1 - c) / 2) ≤ 1 - lam + q * (lam - c) := by
  rcases le_or_gt p (2 * q) with hpq | hpq
  · have k1 := mul_le_mul_of_nonneg_right hpq (div_nonneg (mul_nonneg hc.le (by linarith)) zero_le_two : 0 ≤ c * (1 - c) / 2)
    have k2 : 0 ≤ (1 - lam) * (1 - q) := mul_nonneg (by linarith) (by linarith)
    have k3 := mul_nonneg hq.le (sq_nonneg (1 - c))
    linarith
  · have hp : 0 < p := by linarith
    have hD : 0 < 8 * p * (1 - q) := mul_pos (by linarith) (by linarith)
    have k : (p - 2 * q) ^ 2 / (8 * p * (1 - q)) ≤ 1 - lam := by linarith [H hpq]
    rw [div_le_iff₀ hD] at k
    have := quadratic_nonneg (k := 1 - lam + q * lam) (q := q) (c := c) hp (by linarith)
    linarith

/-- The exact condition without `c`. The limit is a formula in `phi(r)/r` and `r`. -/
theorem stepCondition_iff_formula {φ : α → α} {P : α} (h : LimiterClass φ P) (lam : α) :
    StepCondition φ lam ↔ lam ≤ 1 ∧ ∀ r, 0 < r → 2 * (r / (1 + 2 * r)) < φ r / r →
      lam ≤ 1 - (φ r / r - 2 * (r / (1 + 2 * r))) ^ 2 / (8 * (φ r / r) * (1 - r / (1 + 2 * r))) := by
  constructor
  · intro hs
    refine ⟨hs.le_one h, fun r hr hpq => ?_⟩
    obtain ⟨q0, q1, -, -⟩ := ratio_part hr
    exact formula_of_condition q0 q1 ((slope_bounds h r).2.2.2.trans h.P_le_two) hpq fun c => hs r c hr
  · rintro ⟨hl, H⟩ r c hr hc hcl
    obtain ⟨q0, q1, -, -⟩ := ratio_part hr
    exact condition_of_formula q0 q1 hl (H r hr) hc hcl

/-! ### The bound 47/48 -/

/-- At `r = 1` the formula is 47/48 if `phi(1) = 1`. -/
theorem StepCondition.le_of_one {φ : α → α} {P lam : α} (h : LimiterClass φ P) (h1 : φ 1 = 1)
    (hs : StepCondition φ lam) : lam ≤ 47 / 48 := by
  have k := ((stepCondition_iff_formula h lam).mp hs).2 1 one_pos
  rw [h1] at k
  norm_num at k
  exact k

/-- For every limiter in the class with `phi(1) = 1` and every `lam` above 47/48 there are six cells with
`nu |u j| <= lam` on which both properties fail, with the entropy fix off and on. -/
theorem one_fails {φ : α → α} {P lam : α} (h : LimiterClass φ P) (h1 : φ 1 = 1) (hl : 47 / 48 < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ∀ efix,
      ¬ InRange u (classStep φ efix nu u) ∧ ¬ TV (classStep φ efix nu u) ≤ TV u :=
  full_fails h fun hs => (hs.le_of_one h h1).not_gt hl

/-! ### `min(r^2, 1)` reaches it -/

lemma quad_one : quad (1 : α) = 1 := by
  unfold quad
  norm_num

theorem quad_inClass : LimiterClass (quad : α → α) 1 := by
  refine ⟨one_pos, one_le_two, fun r hr => if_pos hr, fun r hr => ?_, fun r hr => ?_, fun r hr => ?_⟩ <;>
    unfold quad <;> rw [if_neg (not_le.mpr hr)]
  · exact le_min (by positivity) zero_le_one
  · exact (min_le_right _ _).trans one_le_two
  · rcases le_total r 1 with k | k
    · exact (min_le_left _ _).trans (by nlinarith)
    · exact (min_le_right _ _).trans (by linarith)

/-- The loss of `quad` is at most 1/48, its value at `r = 1`. -/
lemma quad_loss {r : α} (hr : 0 < r) (hpq : 2 * (r / (1 + 2 * r)) < quad r / r) :
    (quad r / r - 2 * (r / (1 + 2 * r))) ^ 2 / (8 * (quad r / r) * (1 - r / (1 + 2 * r))) ≤ 1 / 48 := by
  have d : 0 < 1 + 2 * r := by linarith
  have q1 : 1 - r / (1 + 2 * r) = (1 + r) / (1 + 2 * r) := by field_simp; ring
  rcases le_or_gt r 1 with h | h
  · have e : quad r / r = r := by
      unfold quad
      rw [if_neg (not_le.mpr hr), min_eq_left (by nlinarith)]
      field_simp
    rw [e, q1]
    have e1 : (r - 2 * (r / (1 + 2 * r))) ^ 2 / (8 * r * ((1 + r) / (1 + 2 * r)))
        = r * (2 * r - 1) ^ 2 / (8 * ((1 + r) * (1 + 2 * r))) := by field_simp; ring
    rw [e1, div_le_iff₀ (by positivity)]
    have k : 0 ≤ (1 - r) * (23 * r ^ 2 + (r - 1) ^ 2) := mul_nonneg (by linarith) (by positivity)
    linarith
  · have e : quad r / r = 1 / r := by
      unfold quad
      rw [if_neg (not_le.mpr hr), min_eq_right (by nlinarith)]
    rw [e] at hpq ⊢
    have t0 : 0 < 1 + 2 * r - 2 * r ^ 2 := by
      rw [← mul_div_assoc, div_lt_div_iff₀ d hr] at hpq
      linarith
    have t1 : 1 + 2 * r - 2 * r ^ 2 ≤ 1 := by nlinarith
    have e1 : (1 / r - 2 * (r / (1 + 2 * r))) ^ 2 / (8 * (1 / r) * (1 - r / (1 + 2 * r)))
        = (1 + 2 * r - 2 * r ^ 2) ^ 2 / (8 * (r * ((1 + r) * (1 + 2 * r)))) := by rw [q1]; field_simp
    rw [e1, div_le_iff₀ (by positivity)]
    have k1 : (1 + 2 * r - 2 * r ^ 2) ^ 2 ≤ 1 := pow_le_one₀ t0.le t1
    have k2 : 2 * 3 ≤ (1 + r) * (1 + 2 * r) := mul_le_mul (by linarith) (by linarith) (by norm_num) (by linarith)
    have k3 := mul_le_mul h.le k2 (by norm_num) hr.le
    linarith

theorem quad_condition_iff (lam : α) : StepCondition quad lam ↔ lam ≤ 47 / 48 := by
  refine ⟨fun hs => hs.le_of_one quad_inClass quad_one, fun hl => ?_⟩
  refine (stepCondition_iff_formula quad_inClass lam).mpr ⟨by linarith, fun r hr hpq => ?_⟩
  linarith [quad_loss hr hpq]

/-- `quad`: the range is kept exactly up to 47/48. -/
theorem quad_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep quad efix nu u)) ↔ lam ≤ 47 / 48 :=
  (full_range_iff quad_inClass efix lam).trans (quad_condition_iff lam)

/-- `quad`: the total variation does not grow up to 7/8. Between 7/8 and 47/48 this is open. -/
theorem quad_tv (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep quad efix nu u) ≤ TV u :=
  (full_tv_iff quad_inClass efix hl).mpr ((quad_condition_iff lam).mpr (by linarith))

/-! ### Two comparisons -/

/-- If `r <= phi(r)` for all small enough `r > 0`, no limit is above 7/8. Here `r` is the ratio of jumps of this step. -/
theorem StepCondition.le_of_ge_near_zero {φ : α → α} {P lam δ : α} (h : LimiterClass φ P) (hδ : 0 < δ)
    (hS : ∀ r, 0 < r → r ≤ δ → r ≤ φ r) (hs : StepCondition φ lam) : lam ≤ 7 / 8 := by
  have hQ : SlopeNearZero φ 1 := by
    intro eta h1 delta h2
    obtain ⟨r, hr0, hr⟩ := exists_between (lt_min h2 hδ)
    obtain ⟨hr1, hr2⟩ := lt_min_iff.mp hr
    refine ⟨r, hr0, hr1, ?_⟩
    linarith [hS r hr0 hr2.le, mul_pos h1 hr0]
  linarith [hs.le_of_slope h hQ]

/-- A smaller limiter has a limit at least as large. Only the larger one has to be in the class. -/
theorem StepCondition.anti {φ ψ : α → α} {P lam : α} (h : LimiterClass ψ P) (hle : ∀ r, 0 < r → φ r ≤ ψ r)
    (hs : StepCondition ψ lam) : StepCondition φ lam := by
  intro r c hr hc hcl
  have hl := hs.le_one h
  refine le_trans ?_ (hs r c hr hc hcl)
  exact mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right (hle r hr) hr.le)
    (div_nonneg (mul_nonneg hc.le (by linarith)) zero_le_two)

/-! ### The known limits again, from the formula -/

/-- What the ratio `r` costs is at most `(p - 2q)/8`. -/
lemma loss_le {p q : α} (hq : 0 < q) (hq2 : q ≤ 1 / 2) (hp2 : p ≤ 2) (hpq : 2 * q < p) :
    (p - 2 * q) ^ 2 / (8 * p * (1 - q)) ≤ (p - 2 * q) / 8 := by
  have hp : 0 < p := by linarith
  rw [div_le_iff₀ (mul_pos (by linarith) (by linarith))]
  have k : 0 ≤ (p - 2 * q) * (q * (2 - p)) := mul_nonneg (by linarith) (mul_nonneg hq.le (by linarith))
  linarith

/-- What the ratio `r` costs is at least `(p - 4q)/8`. -/
lemma le_loss {p q : α} (hq : 0 < q) (hq2 : q ≤ 1 / 2) (hpq : 2 * q < p) :
    (p - 4 * q) / 8 ≤ (p - 2 * q) ^ 2 / (8 * p * (1 - q)) := by
  have hp : 0 < p := by linarith
  rw [le_div_iff₀ (mul_pos (by linarith) (by linarith))]
  have k : 0 ≤ q * ((p - 2 * q) ^ 2 + 4 * (q * (1 - q))) :=
    mul_nonneg hq.le (add_nonneg (sq_nonneg _) (mul_nonneg (by norm_num) (mul_nonneg hq.le (by linarith))))
  linarith

/-- If `p - 2q <= 8(1 - L)` at every `r`, the formula allows every `lam` up to `L`. -/
lemma formula_enough {φ : α → α} {P L : α} (h : LimiterClass φ P) (hL : L ≤ 1)
    (H : ∀ r, 0 < r → φ r / r - 2 * (r / (1 + 2 * r)) ≤ 8 * (1 - L)) {lam : α} (hl : lam ≤ L) :
    StepCondition φ lam := by
  refine (stepCondition_iff_formula h lam).mpr ⟨hl.trans hL, fun r hr hpq => ?_⟩
  obtain ⟨q0, q1, -, -⟩ := ratio_part hr
  linarith [loss_le q0 q1 ((slope_bounds h r).2.2.2.trans h.P_le_two) hpq, H r hr]

/-- If `phi(r)/r >= Q - 2r` for small `r`, the formula allows no `lam` above `1 - Q/8`. -/
lemma formula_not_above {φ : α → α} {P Q lam : α} (h : LimiterClass φ P)
    (H : ∀ r, 0 < r → r ≤ 1 → Q - 2 * r ≤ φ r / r) (hs : StepCondition φ lam) : lam ≤ 1 - Q / 8 := by
  obtain ⟨hl, F⟩ := (stepCondition_iff_formula h lam).mp hs
  by_contra hg
  have hg := not_le.mp hg
  obtain ⟨r, hr0, hr⟩ := exists_between (lt_min (sub_pos.mpr hg) one_pos)
  obtain ⟨hr1, hr2⟩ := lt_min_iff.mp hr
  obtain ⟨q0, q1, q2, -⟩ := ratio_part hr0
  have k := H r hr0 hr2.le
  rcases le_or_gt (φ r / r) (2 * (r / (1 + 2 * r))) with hpq | hpq
  · linarith
  · linarith [F r hr0 hpq, le_loss q0 q1 hpq]

/-- 7/8 for minmod, from the formula. -/
theorem minmod_formula (lam : α) : StepCondition PhysVerify.BurgersOrder2.minmod lam ↔ lam ≤ 7 / 8 := by
  have h : LimiterClass (PhysVerify.BurgersOrder2.minmod : α → α) 1 := NamedLimiter.inClass .minmod
  constructor
  · intro hs
    have := formula_not_above (Q := 1) h (fun r hr hr1 => ?_) hs
    · linarith
    · have e : PhysVerify.BurgersOrder2.minmod r = r := by
        unfold PhysVerify.BurgersOrder2.minmod
        rw [min_eq_right hr1, max_eq_right hr.le]
      rw [e, div_self hr.ne']
      linarith
  · refine formula_enough h (by norm_num) fun r hr => ?_
    linarith [(slope_bounds h r).2.2.2, (ratio_part hr).1]

/-- 3/4 for van Leer, from the formula. -/
theorem vanLeer_formula (lam : α) : StepCondition vanLeer lam ↔ lam ≤ 3 / 4 := by
  have h : LimiterClass (vanLeer : α → α) 2 := NamedLimiter.inClass .vanLeer
  constructor
  · intro hs
    have := formula_not_above (Q := 2) h (fun r hr _ => ?_) hs
    · linarith
    · have e : vanLeer r / r = 2 / (1 + r) := by
        unfold vanLeer
        rw [if_pos hr]
        field_simp
      rw [e, le_div_iff₀ (by linarith)]
      nlinarith [sq_nonneg r]
  · refine formula_enough h (by norm_num) fun r hr => ?_
    linarith [(slope_bounds h r).2.2.2, (ratio_part hr).1]

/-- 7/8 for van Albada's formula, set to 0 for `r <= 0`, from the formula. -/
theorem vanAlbada_formula (lam : α) : StepCondition vanAlbada lam ↔ lam ≤ 7 / 8 := by
  have e : ∀ r : α, 0 < r → vanAlbada r / r = (1 + r) / (1 + r ^ 2) := fun r hr => by
    unfold vanAlbada
    rw [if_neg (not_le.mpr hr)]
    field_simp
    ring
  constructor
  · intro hs
    have := formula_not_above (Q := 1) vanAlbada_inClass (fun r hr hr1 => ?_) hs
    · linarith
    · rw [e r hr, le_div_iff₀ (by positivity)]
      nlinarith [mul_nonneg hr.le (sub_nonneg.mpr hr1), pow_pos hr 3]
  · refine formula_enough vanAlbada_inClass (by norm_num) fun r hr => ?_
    have d : 0 < (1 + r ^ 2) * (1 + 2 * r) := by positivity
    have k : (1 + r) / (1 + r ^ 2) - 2 * (r / (1 + 2 * r))
        = 1 - r * (3 * r ^ 2 + (r - 1 / 2) ^ 2 + 3 / 4) / ((1 + r ^ 2) * (1 + 2 * r)) := by
      field_simp
      ring
    have k1 : 0 ≤ r * (3 * r ^ 2 + (r - 1 / 2) ^ 2 + 3 / 4) / ((1 + r ^ 2) * (1 + 2 * r)) := by positivity
    rw [e r hr, k]
    linarith

/-- 31/40 for `steep`, from the formula. The worst ratio is `r = 1/8`. -/
theorem steep_formula (lam : α) : StepCondition steep lam ↔ lam ≤ 31 / 40 := by
  constructor
  · intro hs
    have k := ((stepCondition_iff_formula steep_inClass lam).mp hs).2 (1 / 8) (by norm_num)
    rw [steep_small (by norm_num) le_rfl] at k
    norm_num at k
    exact k
  · refine formula_enough steep_inClass (by norm_num) fun r hr => ?_
    have d : 0 < 1 + 2 * r := by linarith
    rcases le_or_gt (1 / 8) r with h8 | h8
    · have q1 : 1 / 10 ≤ r / (1 + 2 * r) := by rw [le_div_iff₀ d]; linarith
      linarith [(slope_bounds steep_inClass r).2.2.2]
    · have hp : steep r / r = 1 + 8 * r := by
        rw [steep_small hr h8.le]
        field_simp
      have q1 : 4 / 5 * r ≤ r / (1 + 2 * r) := by
        rw [le_div_iff₀ d]
        nlinarith [mul_pos hr (sub_pos.mpr h8)]
      rw [hp]
      linarith

end OrderTwoLimit
