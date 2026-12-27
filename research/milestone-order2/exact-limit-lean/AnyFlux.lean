import ClassLimit

/-!
# The exact step limits when the flux is any function

The same order-2 step as in `BurgersOrder2`, with the entropy fix off, for `u_t + f(u)_x = 0` and any function `f`.
The only thing asked of `f` is `nu |f x - f y| <= C |x - y|`. The limits below are for all such `f` at once. One fixed
flux can have a larger limit.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]
variable {N : ℕ}

/-- The speed at interface `j`: the slope of `f` between the two cells. It is `0` when the cells are equal. -/
def fluxSpeed (f : α → α) (u : ZMod N → α) (j : ZMod N) : α := (f (u (j + 1)) - f (u j)) / (u (j + 1) - u j)

/-- The jump on the upwind side divided by the jump at interface `j`. -/
def fluxRatio (f : α → α) (u : ZMod N → α) (j : ZMod N) : α :=
  if 0 < fluxSpeed f u j then (u j - u (j - 1)) / (u (j + 1) - u j)
  else (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j)

/-- `k(c) = c (1 - c) / 2` at interface `j`, where `c = nu |speed|`. -/
def fluxK (f : α → α) (nu : α) (u : ZMod N → α) (j : ZMod N) : α := bk (nu * |fluxSpeed f u j|)

/-- The limited correction at interface `j`. -/
def fluxCorr (φ f : α → α) (nu : α) (u : ZMod N → α) (j : ZMod N) : α :=
  fluxK f nu u j * (φ (fluxRatio f u j) * (u (j + 1) - u j))

/-- One step of the order-2 scheme for `u_t + f(u)_x = 0`, entropy fix off. -/
def fluxStep (φ f : α → α) (nu : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - nu * (max (fluxSpeed f u (i - 1)) 0 * (u i - u (i - 1)) + min (fluxSpeed f u i) 0 * (u (i + 1) - u i))
    - (fluxCorr φ f nu u i - fluxCorr φ f nu u (i - 1))

/-- `C` bounds the step ratio times the slope of `f` between any two values. -/
def FluxBound (f : α → α) (nu C : α) : Prop := ∀ x y, nu * |f x - f y| ≤ C * |x - y|

/-- The condition for the range. -/
def RangeCond (φ : α → α) (C : α) : Prop := ∀ ρ, 0 < ρ → C + φ ρ / ρ / 8 ≤ 1

/-- The condition for the total variation. -/
def TVCond (φ : α → α) (C : α) : Prop :=
  RangeCond φ C ∧ ∀ r, 0 < r → ∀ ρ, 0 < ρ → C + φ (1 / r) / (1 / r) / 8 + φ ρ / ρ / 8 - 2 * bk C * φ r ≤ 1

variable [IsStrictOrderedRing α]

/-- With `f x = x^2/2` the step is the Burgers step of the other modules. -/
theorem fluxStep_burgers (φ : α → α) (nu : α) (u : ZMod N → α) :
    fluxStep φ (fun x => x ^ 2 / 2) nu u = burgersStep φ nu u := by
  have hs : ∀ j, u (j + 1) - u j ≠ 0 → fluxSpeed (fun x => x ^ 2 / 2) u j = bSpeed u j := by
    intro j hj
    unfold fluxSpeed bSpeed
    rw [div_eq_iff hj]
    ring
  have hc : ∀ j, fluxCorr φ (fun x => x ^ 2 / 2) nu u j = bCorr φ nu u j := by
    intro j
    unfold fluxCorr bCorr
    by_cases hj : u (j + 1) - u j = 0
    · rw [hj]; ring
    · unfold fluxK fluxRatio bRatio bk
      rw [hs j hj]
  have h1 : ∀ j, max (fluxSpeed (fun x => x ^ 2 / 2) u j) 0 * (u (j + 1) - u j)
      = max (bSpeed u j) 0 * (u (j + 1) - u j) := by
    intro j
    by_cases hj : u (j + 1) - u j = 0
    · rw [hj]; ring
    · rw [hs j hj]
  have h2 : ∀ j, min (fluxSpeed (fun x => x ^ 2 / 2) u j) 0 * (u (j + 1) - u j)
      = min (bSpeed u j) 0 * (u (j + 1) - u j) := by
    intro j
    by_cases hj : u (j + 1) - u j = 0
    · rw [hj]; ring
    · rw [hs j hj]
  funext i
  have h1' := h1 (i - 1)
  rw [sub_add_cancel] at h1'
  unfold fluxStep burgersStep
  rw [hc, hc, h1', h2]

/-! ## Bounds on the parts -/

omit [IsStrictOrderedRing α] in
lemma fluxSpeed_mul (f : α → α) (u : ZMod N → α) (j : ZMod N) :
    fluxSpeed f u j * (u (j + 1) - u j) = f (u (j + 1)) - f (u j) :=
  div_mul_of_zero fun h => by rw [sub_eq_zero.mp h, sub_self]

lemma cour_bounds {f : α → α} {nu C : α} (hnu : 0 < nu) (hC : 0 ≤ C) (hf : FluxBound f nu C) (u : ZMod N → α)
    (j : ZMod N) : 0 ≤ nu * |fluxSpeed f u j| ∧ nu * |fluxSpeed f u j| ≤ C := by
  refine ⟨mul_nonneg hnu.le (abs_nonneg _), ?_⟩
  unfold fluxSpeed
  by_cases hj : u (j + 1) - u j = 0
  · rw [hj, div_zero, abs_zero, mul_zero]; exact hC
  · rw [abs_div, ← mul_div_assoc, div_le_iff₀ (abs_pos.mpr hj)]
    exact hf _ _

lemma RangeCond.le_one {φ : α → α} {P C : α} (h : LimiterClass φ P) (hR : RangeCond φ C) : C ≤ 1 := by
  have h1 := hR 1 one_pos
  have h2 := (slope_bounds h 1).2.2.1
  linarith

lemma RangeCond.all {φ : α → α} {P C : α} (h : LimiterClass φ P) (hR : RangeCond φ C) (ρ : α) :
    C + φ ρ / ρ / 8 ≤ 1 := by
  rcases lt_or_ge 0 ρ with h0 | h0
  · exact hR ρ h0
  · rw [h.zero ρ h0, zero_div, zero_div, add_zero]; exact hR.le_one h

lemma slope_le_two {φ : α → α} {P : α} (h : LimiterClass φ P) (r : α) : φ r / r ≤ 2 :=
  (slope_bounds h r).2.2.2.trans h.P_le_two

/-- The upwind part is never less than the correction of its own interface. -/
lemma upwind_ge {c q : α} (h0 : 0 ≤ c) (h1 : c ≤ 1) (hq : q ≤ 2) : 0 ≤ c - bk c * q := by
  have h2 := mul_le_mul_of_nonneg_left hq (bk_bounds h0 h1).1
  have h3 : bk c * 2 = c - c * c := by unfold bk; ring
  nlinarith [mul_nonneg h0 h0]

/-! ## The incremental form, with the split chosen per cell

At a cell with speed `<= 0` on its left and `> 0` on its right only the corrections act. The usual form gives both
interfaces a share. Here one of them gets the whole of it and the other gets nothing. -/

/-- The left-going coefficient at interface `j`. -/
def splitC (φ f : α → α) (nu : α) (u : ZMod N → α) (j : ZMod N) : α :=
  if 0 < fluxSpeed f u j then
    max ((if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1))
      * (φ (fluxRatio f u (j - 1)) / fluxRatio f u (j - 1)) - fluxK f nu u j * φ (fluxRatio f u j)) 0
  else nu * |fluxSpeed f u j| - fluxK f nu u j * φ (fluxRatio f u j)
    + (if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1))
      * (φ (fluxRatio f u (j - 1)) / fluxRatio f u (j - 1))

/-- The right-going coefficient at interface `j`. -/
def splitD (φ f : α → α) (nu : α) (u : ZMod N → α) (j : ZMod N) : α :=
  if 0 < fluxSpeed f u j then nu * |fluxSpeed f u j| - fluxK f nu u j * φ (fluxRatio f u j)
    + (if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0)
      * (φ (fluxRatio f u (j + 1)) / fluxRatio f u (j + 1))
  else
    max ((if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0)
      * (φ (fluxRatio f u (j + 1)) / fluxRatio f u (j + 1)) - fluxK f nu u j * φ (fluxRatio f u j)) 0

lemma div_nonpos_of_mul {A B : α} (h : A * B ≤ 0) : A / B ≤ 0 := by
  by_cases hB : B = 0
  · rw [hB, div_zero]
  · rw [← mul_div_mul_right A B hB]
    exact div_nonpos_of_nonpos_of_nonneg h (mul_self_nonneg B)

lemma cell_split {A B e g : α} (h : e * B = -(g * A)) (hs : 0 < A * B ∨ (e = 0 ∧ g = 0)) :
    max e 0 * B - max g 0 * A = e * B := by
  rcases hs with hs | ⟨rfl, rfl⟩
  · have h2 : e * (B * B) = -(g * (A * B)) := by linear_combination B * h
    have hB : 0 < B * B := mul_self_pos.mpr (right_ne_zero_of_mul hs.ne')
    rcases le_total 0 e with he | he
    · have hg : g ≤ 0 := by
        by_contra hg
        have h3 := mul_pos (not_le.mp hg) hs
        have h4 := mul_nonneg he hB.le
        linarith
      rw [max_eq_left he, max_eq_right hg]; ring
    · have hg : 0 ≤ g := by
        by_contra hg
        have h3 := mul_neg_of_neg_of_pos (not_le.mp hg) hs
        have h4 := mul_nonpos_of_nonpos_of_nonneg he hB.le
        linarith
      rw [max_eq_right he, max_eq_left hg]; linear_combination -h
  · simp

/-- The step is in incremental form with these two coefficients. -/
lemma fluxStep_split {φ : α → α} {P : α} (h : LimiterClass φ P) (f : α → α) (nu : α) (u : ZMod N → α)
    (hK : ∀ j, 0 ≤ fluxK f nu u j) :
    fluxStep φ f nu u = hartenStep u (splitC φ f nu u) (splitD φ f nu u) := by
  have hφ0 : φ 0 = 0 := h.zero 0 le_rfl
  funext i
  have e1 : i - 1 + 1 = i := sub_add_cancel i 1
  have hr1 : 0 < fluxSpeed f u i → fluxRatio f u i = (u i - u (i - 1)) / (u (i + 1) - u i) := fun hh => if_pos hh
  have hr0 : ¬ 0 < fluxSpeed f u (i - 1) → fluxRatio f u (i - 1) = (u (i + 1) - u i) / (u i - u (i - 1)) := by
    intro hh
    unfold fluxRatio
    rw [if_neg hh, e1]
  have hk1 := mul_nonneg (hK i) (slope_bounds h (fluxRatio f u i)).1
  have hk0 := mul_nonneg (hK (i - 1)) (slope_bounds h (fluxRatio f u (i - 1))).1
  clear hK
  simp only [fluxStep, hartenStep, splitC, splitD, fluxCorr, e1]
  generalize fluxK f nu u i = K1 at *
  generalize fluxK f nu u (i - 1) = K0 at *
  generalize fluxRatio f u i = R1 at *
  generalize fluxRatio f u (i - 1) = R0 at *
  generalize fluxSpeed f u i = s1 at *
  generalize fluxSpeed f u (i - 1) = s0 at *
  generalize u i - u (i - 1) = A at *
  generalize u (i + 1) - u i = B at *
  by_cases h1 : 0 < s1 <;> by_cases h0 : 0 < s0
  · have hp := pdiv hφ0 A B
    rw [← hr1 h1] at hp
    simp only [h1, h0, ↓reduceIte]
    rw [max_eq_left h0.le, min_eq_right h1.le, abs_of_pos h0, max_eq_right (by linarith)]
    linear_combination K1 * hp
  · have hp1 := pdiv hφ0 A B
    have hp0 := pdiv hφ0 B A
    rw [← hr1 h1] at hp1
    rw [← hr0 h0] at hp0
    simp only [h1, h0, ↓reduceIte]
    rw [max_eq_right (not_lt.mp h0), min_eq_right h1.le]
    have hc := cell_split (A := A) (B := B) (e := K0 * (φ R0 / R0) - K1 * φ R1) (g := K1 * (φ R1 / R1) - K0 * φ R0)
      (by linear_combination K0 * hp0 + K1 * hp1) (by
        rcases lt_or_ge 0 (A * B) with hs | hs
        · exact Or.inl hs
        · right
          have z1 : φ R1 = 0 := h.zero _ (by rw [hr1 h1]; exact div_nonpos_of_mul hs)
          have z0 : φ R0 = 0 := h.zero _ (by rw [hr0 h0]; exact div_nonpos_of_mul (by rwa [mul_comm]))
          rw [z1, z0]; constructor <;> ring)
    linear_combination -hc - K0 * hp0
  · simp only [h1, h0, ↓reduceIte]
    rw [max_eq_left h0.le, min_eq_left (not_lt.mp h1), abs_of_pos h0, abs_of_nonpos (not_lt.mp h1)]
    ring
  · have hp0 := pdiv hφ0 B A
    rw [← hr0 h0] at hp0
    simp only [h1, h0, ↓reduceIte]
    rw [max_eq_right (not_lt.mp h0), min_eq_left (not_lt.mp h1), abs_of_nonpos (not_lt.mp h1), max_eq_right (by linarith)]
    linear_combination -(K0 * hp0)

/-! ## The range -/

lemma fluxK_bounds {f : α → α} {nu C : α} (hnu : 0 < nu) (hC : 0 ≤ C) (hC1 : C ≤ 1) (hf : FluxBound f nu C)
    (u : ZMod N → α) (j : ZMod N) : 0 ≤ fluxK f nu u j ∧ fluxK f nu u j ≤ 1 / 8 := by
  have h := cour_bounds hnu hC hf u j
  exact bk_bounds h.1 (h.2.trans hC1)

lemma part_le {k p : α} (h0 : 0 ≤ k) (h1 : k ≤ 1 / 8) (hp : p ≤ 2) : k * p ≤ 1 / 4 := by
  nlinarith

/-- The two weights at a cell keep the new value between its neighbours. `Q` is the weight of the left cell and `R` the
weight of the right cell. -/
lemma cell_range {A B Q R : α} (hQ0 : 0 ≤ Q) (hR0 : 0 ≤ R) (hQ1 : Q ≤ 1) (hR1 : R ≤ 1)
    (hs : 0 ≤ A * B ∨ Q * |A| + R * |B| ≤ max |A| |B|) :
    min (-A) (min 0 B) ≤ R * B - Q * A ∧ R * B - Q * A ≤ max (-A) (max 0 B) := by
  have key : ∀ A B : α, (0 ≤ A * B ∨ Q * |A| + R * |B| ≤ max |A| |B|) → R * B - Q * A ≤ max (-A) (max 0 B) := by
    intro A B hs
    rcases le_total 0 A with hA | hA <;> rcases le_total 0 B with hB | hB
    · refine le_trans ?_ ((le_max_right 0 B).trans (le_max_right _ _))
      nlinarith [mul_nonneg hQ0 hA, mul_nonneg (sub_nonneg.mpr hR1) hB]
    · refine le_trans ?_ ((le_max_left 0 B).trans (le_max_right _ _))
      nlinarith [mul_nonneg hQ0 hA, mul_nonneg hR0 (neg_nonneg.mpr hB)]
    · rcases hs with hs | hs
      · have h0 : A * B = 0 := le_antisymm (mul_nonpos_of_nonpos_of_nonneg hA hB) hs
        rcases mul_eq_zero.mp h0 with h | h
        · rw [h]
          refine le_trans ?_ ((le_max_right 0 B).trans (le_max_right _ _))
          nlinarith [mul_nonneg (sub_nonneg.mpr hR1) hB]
        · rw [h]
          refine le_trans ?_ (le_max_left _ _)
          nlinarith [mul_nonneg (sub_nonneg.mpr hQ1) (neg_nonneg.mpr hA)]
      · rw [abs_of_nonpos hA, abs_of_nonneg hB] at hs
        have h1 : max (-A) B ≤ max (-A) (max 0 B) := max_le_max le_rfl (le_max_right _ _)
        linarith
    · refine le_trans ?_ (le_max_left _ _)
      nlinarith [mul_nonneg (sub_nonneg.mpr hQ1) (neg_nonneg.mpr hA), mul_nonneg hR0 (neg_nonneg.mpr hB)]
  refine ⟨?_, key A B hs⟩
  have h1 := key (-A) (-B) (by rw [neg_mul_neg, abs_neg, abs_neg]; exact hs)
  have h2 : max (-(-A)) (max 0 (-B)) = -min (-A) (min 0 B) := by
    rw [← max_neg_neg, ← max_neg_neg, neg_zero]
  rw [h2] at h1
  linarith

/-- Enough for the range. -/
lemma anyflux_range {φ : α → α} {P C nu : α} {f : α → α} (h : LimiterClass φ P) (hC : 0 ≤ C) (hR : RangeCond φ C)
    (hnu : 0 < nu) (hf : FluxBound f nu C) (u : ZMod N → α) : InRange u (fluxStep φ f nu u) := by
  have hC1 := hR.le_one h
  have hK := fluxK_bounds hnu hC hC1 hf u
  intro i
  have e1 : i - 1 + 1 = i := sub_add_cancel i 1
  have hφ := fun r => slope_bounds h r
  have hp := slope_le_two h
  have hK1 := hK i
  have hK0 := hK (i - 1)
  have hc1 := cour_bounds hnu hC hf u i
  have hc0 := cour_bounds hnu hC hf u (i - 1)
  have hu1 : 0 ≤ nu * |fluxSpeed f u i| - fluxK f nu u i * φ (fluxRatio f u i) :=
    upwind_ge hc1.1 (hc1.2.trans hC1) ((hφ _).2.1)
  have hu0 : 0 ≤ nu * |fluxSpeed f u (i - 1)| - fluxK f nu u (i - 1) * φ (fluxRatio f u (i - 1)) :=
    upwind_ge hc0.1 (hc0.2.trans hC1) ((hφ _).2.1)
  have hs1 := fluxSpeed_mul f u i
  have hs0 := fluxSpeed_mul f u (i - 1)
  have hff := hf (u (i + 1)) (u (i - 1))
  have hr1 : 0 < fluxSpeed f u i → fluxRatio f u i = (u i - u (i - 1)) / (u (i + 1) - u i) := fun hh => if_pos hh
  have hr0 : ¬ 0 < fluxSpeed f u (i - 1) → fluxRatio f u (i - 1) = (u (i + 1) - u i) / (u i - u (i - 1)) := by
    intro hh
    unfold fluxRatio
    rw [if_neg hh, e1]
  have hm1 := hR.all h (fluxRatio f u i)
  have hm0 := hR.all h (fluxRatio f u (i - 1))
  have hq1 := part_le hK1.1 hK1.2 (hp (fluxRatio f u i))
  have hq0 := part_le hK0.1 hK0.2 (hp (fluxRatio f u (i - 1)))
  have hq1' := mul_nonneg hK1.1 (hφ (fluxRatio f u i)).2.2.1
  have hq0' := mul_nonneg hK0.1 (hφ (fluxRatio f u (i - 1))).2.2.1
  have hq1'' := mul_le_mul_of_nonneg_right hK1.2 (hφ (fluxRatio f u i)).2.2.1
  have hq0'' := mul_le_mul_of_nonneg_right hK0.2 (hφ (fluxRatio f u (i - 1))).2.2.1
  have hk1 := mul_nonneg hK1.1 (hφ (fluxRatio f u i)).1
  have hk0 := mul_nonneg hK0.1 (hφ (fluxRatio f u (i - 1))).1
  -- it is enough to bound the two weights
  suffices hw : (0 ≤ splitD φ f nu u (i - 1) ∧ 0 ≤ splitC φ f nu u i ∧ splitD φ f nu u (i - 1) ≤ 1
      ∧ splitC φ f nu u i ≤ 1) ∧ (0 ≤ (u i - u (i - 1)) * (u (i + 1) - u i) ∨
        splitD φ f nu u (i - 1) * |u i - u (i - 1)| + splitC φ f nu u i * |u (i + 1) - u i|
          ≤ max |u i - u (i - 1)| |u (i + 1) - u i|) by
    obtain ⟨⟨a1, a2, a3, a4⟩, a5⟩ := hw
    have hb := cell_range a1 a2 a3 a4 a5
    have hv : fluxStep φ f nu u i = u i + (splitC φ f nu u i * (u (i + 1) - u i)
        - splitD φ f nu u (i - 1) * (u i - u (i - 1))) := by
      rw [fluxStep_split h f nu u fun j => (hK j).1]; unfold hartenStep; ring
    have l1 : min (u (i - 1)) (min (u i) (u (i + 1)))
        = u i + min (-(u i - u (i - 1))) (min 0 (u (i + 1) - u i)) := by
      rw [← min_add_add_left, ← min_add_add_left, add_zero, add_sub_cancel, ← sub_eq_add_neg, sub_sub_cancel]
    have l2 : max (u (i - 1)) (max (u i) (u (i + 1)))
        = u i + max (-(u i - u (i - 1))) (max 0 (u (i + 1) - u i)) := by
      rw [← max_add_add_left, ← max_add_add_left, add_zero, add_sub_cancel, ← sub_eq_add_neg, sub_sub_cancel]
    rw [hv, l1, l2]
    constructor <;> linarith [hb.1, hb.2]
  rw [e1] at hs0
  simp only [splitC, splitD, e1]
  have hsum : u (i + 1) - u (i - 1) = (u i - u (i - 1)) + (u (i + 1) - u i) := by ring
  have hfsum : nu * (f (u (i + 1)) - f (u (i - 1)))
      = nu * fluxSpeed f u (i - 1) * (u i - u (i - 1)) + nu * fluxSpeed f u i * (u (i + 1) - u i) := by
    linear_combination -(nu * hs0) - nu * hs1
  have hff' : |nu * (f (u (i + 1)) - f (u (i - 1)))| ≤ C * |u (i + 1) - u (i - 1)| := by
    rw [abs_mul, abs_of_pos hnu]; exact hff
  rw [hfsum, hsum] at hff'
  clear hs0 hs1 hfsum hsum hf hK hff
  generalize fluxK f nu u i = K1 at *
  generalize fluxK f nu u (i - 1) = K0 at *
  generalize fluxRatio f u i = R1 at *
  generalize fluxRatio f u (i - 1) = R0 at *
  generalize fluxSpeed f u i = s1 at *
  generalize fluxSpeed f u (i - 1) = s0 at *
  generalize u i - u (i - 1) = A at *
  generalize u (i + 1) - u i = B at *
  by_cases h1 : 0 < s1 <;> by_cases h0 : 0 < s0 <;> simp only [h1, h0, ↓reduceIte]
  · have z : max (0 * (φ R0 / R0) - K1 * φ R1) 0 = 0 := max_eq_right (by linarith)
    rw [z]
    have w1 : nu * |s0| - K0 * φ R0 + K1 * (φ R1 / R1) ≤ 1 := by linarith
    refine ⟨⟨by linarith, le_rfl, w1, zero_le_one⟩, ?_⟩
    right
    refine le_trans ?_ (le_max_left _ _)
    have := mul_le_mul_of_nonneg_right w1 (abs_nonneg A)
    linarith
  · refine ⟨⟨le_max_right _ _, le_max_right _ _, max_le (by linarith) zero_le_one,
      max_le (by linarith) zero_le_one⟩, ?_⟩
    by_cases hs : 0 ≤ A * B
    · exact Or.inl hs
    · right
      have z1 : φ R1 = 0 := h.zero _ (by rw [hr1 h1]; exact div_nonpos_of_mul (not_le.mp hs).le)
      have z0 : φ R0 = 0 := h.zero _ (by
        rw [hr0 h0]; exact div_nonpos_of_mul (by rw [mul_comm]; exact (not_le.mp hs).le))
      rw [z1, z0]
      simp
  · refine ⟨⟨by linarith, by linarith, by linarith, by linarith⟩, ?_⟩
    by_cases hs : 0 ≤ A * B
    · exact Or.inl hs
    · -- a local extremum: the flux bound between the two outer cells
      right
      have hs' := not_le.mp hs
      have hs1' := not_lt.mp h1
      have e2 : nu * |s0| * |A| + nu * |s1| * |B| = |nu * s0 * A + nu * s1 * B| ∧ |A + B| ≤ max |A| |B| := by
        rw [abs_of_pos h0, abs_of_nonpos hs1']
        have n0 : 0 ≤ nu * s0 := (mul_pos hnu h0).le
        have n1 : nu * s1 ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hnu.le hs1'
        rcases mul_neg_iff.mp hs' with ⟨hA, hB⟩ | ⟨hA, hB⟩
        · have t1 : 0 ≤ nu * s0 * A := mul_nonneg n0 hA.le
          have t2 : 0 ≤ nu * s1 * B := mul_nonneg_of_nonpos_of_nonpos n1 hB.le
          rw [abs_of_pos hA, abs_of_neg hB, abs_of_nonneg (add_nonneg t1 t2)]
          refine ⟨by ring, abs_le.mpr ⟨?_, ?_⟩⟩
          · have := le_max_right A (-B); linarith
          · have := le_max_left A (-B); linarith
        · have t1 : nu * s0 * A ≤ 0 := mul_nonpos_of_nonneg_of_nonpos n0 hA.le
          have t2 : nu * s1 * B ≤ 0 := mul_nonpos_of_nonpos_of_nonneg n1 hB.le
          rw [abs_of_neg hA, abs_of_pos hB, abs_of_nonpos (add_nonpos t1 t2)]
          refine ⟨by ring, abs_le.mpr ⟨?_, ?_⟩⟩
          · have := le_max_left (-A) B; linarith
          · have := le_max_right (-A) B; linarith
      have t3 := mul_nonneg hk0 (abs_nonneg A)
      have t4 := mul_nonneg hk1 (abs_nonneg B)
      have t5 := mul_le_mul_of_nonneg_right hC1 (abs_nonneg (A + B))
      obtain ⟨e3, e4⟩ := e2
      linarith
  · have z : max (0 * (φ R1 / R1) - K0 * φ R0) 0 = 0 := max_eq_right (by linarith)
    rw [z]
    have w1 : nu * |s1| - K1 * φ R1 + K0 * (φ R0 / R0) ≤ 1 := by linarith
    refine ⟨⟨le_rfl, by linarith, zero_le_one, w1⟩, ?_⟩
    right
    refine le_trans ?_ (le_max_right _ _)
    have := mul_le_mul_of_nonneg_right w1 (abs_nonneg B)
    linarith

end OrderTwoLimit
