import ClassLimit
import Mathlib.Analysis.Convex.Slope

/-!
# The exact step limits when the flux is any function

The same order-2 step as in `BurgersOrder2`, with the entropy fix off, for `u_t + f(u)_x = 0` and any function `f`.
The only thing asked of `f` is `nu |f x - f y| <= C |x - y|`, and only at the cell values (`DataBound`). The limits below
are for all such `f` at once. One fixed flux can have a larger limit. The second part asks in addition that `f` is convex.
The last part is Burgers' equation.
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

/-- The same bound, asked only between the cell values. -/
def DataBound (f : α → α) (nu C : α) (u : ZMod N → α) : Prop := ∀ i j, nu * |f (u i) - f (u j)| ≤ C * |u i - u j|

theorem FluxBound.dataBound {f : α → α} {nu C : α} (hf : FluxBound f nu C) (u : ZMod N → α) : DataBound f nu C u :=
  fun _ _ => hf _ _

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

lemma cour_bounds {f : α → α} {nu C : α} (hnu : 0 < nu) (hC : 0 ≤ C) {u : ZMod N → α}
    (hf : DataBound f nu C u) (j : ZMod N) : 0 ≤ nu * |fluxSpeed f u j| ∧ nu * |fluxSpeed f u j| ≤ C := by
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

lemma fluxK_bounds {f : α → α} {nu C : α} (hnu : 0 < nu) (hC : 0 ≤ C) (hC1 : C ≤ 1)
    {u : ZMod N → α} (hf : DataBound f nu C u) (j : ZMod N) : 0 ≤ fluxK f nu u j ∧ fluxK f nu u j ≤ 1 / 8 := by
  have h := cour_bounds hnu hC hf j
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
    (hnu : 0 < nu) {u : ZMod N → α} (hf : DataBound f nu C u) : InRange u (fluxStep φ f nu u) := by
  have hC1 := hR.le_one h
  have hK := fluxK_bounds hnu hC hC1 hf
  intro i
  have e1 : i - 1 + 1 = i := sub_add_cancel i 1
  have hφ := fun r => slope_bounds h r
  have hp := slope_le_two h
  have hK1 := hK i
  have hK0 := hK (i - 1)
  have hc1 := cour_bounds hnu hC hf i
  have hc0 := cour_bounds hnu hC hf (i - 1)
  have hu1 : 0 ≤ nu * |fluxSpeed f u i| - fluxK f nu u i * φ (fluxRatio f u i) :=
    upwind_ge hc1.1 (hc1.2.trans hC1) ((hφ _).2.1)
  have hu0 : 0 ≤ nu * |fluxSpeed f u (i - 1)| - fluxK f nu u (i - 1) * φ (fluxRatio f u (i - 1)) :=
    upwind_ge hc0.1 (hc0.2.trans hC1) ((hφ _).2.1)
  have hs1 := fluxSpeed_mul f u i
  have hs0 := fluxSpeed_mul f u (i - 1)
  have hff := hf (i + 1) (i - 1)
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

/-! ## The total variation -/

/-- What the two coefficients of one interface add up to. `K1` and `K2` are `0` where the neighbour does not act. -/
def splitSum (φ : α → α) (c r K1 K2 ρ : α) : α :=
  c - bk c * φ r + max (K1 * (φ (1 / r) / (1 / r)) - bk c * φ r) 0 + K2 * (φ ρ / ρ)

/-- Enough for the total variation: all the sums are at most `1`. -/
lemma tv_of_sums {φ : α → α} {P C nu : α} {f : α → α} [NeZero N] (h : LimiterClass φ P) (hC : 0 ≤ C)
    (hR : RangeCond φ C) (hnu : 0 < nu) {u : ZMod N → α} (hf : DataBound f nu C u)
    (hpos : ∀ j, 0 < fluxSpeed f u j → splitSum φ (nu * |fluxSpeed f u j|) (fluxRatio f u j)
      (if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1))
      (if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0) (fluxRatio f u (j + 1)) ≤ 1)
    (hneg : ∀ j, ¬ 0 < fluxSpeed f u j → splitSum φ (nu * |fluxSpeed f u j|) (fluxRatio f u j)
      (if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0)
      (if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1)) (fluxRatio f u (j - 1)) ≤ 1) :
    TV (fluxStep φ f nu u) ≤ TV u := by
  have hC1 := hR.le_one h
  have hK := fluxK_bounds hnu hC hC1 hf
  have hp : ∀ r, 0 ≤ φ r / r := fun r => (slope_bounds h r).2.2.1
  have hup : ∀ j, 0 ≤ nu * |fluxSpeed f u j| - fluxK f nu u j * φ (fluxRatio f u j) := by
    intro j
    have hc := cour_bounds hnu hC hf j
    exact upwind_ge hc.1 (hc.2.trans hC1) (slope_bounds h _).2.1
  have hL : ∀ j, 0 ≤ (if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1))
      * (φ (fluxRatio f u (j - 1)) / fluxRatio f u (j - 1)) := by
    intro j
    refine mul_nonneg ?_ (hp _)
    split_ifs
    · exact le_rfl
    · exact (hK _).1
  have hM : ∀ j, 0 ≤ (if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0)
      * (φ (fluxRatio f u (j + 1)) / fluxRatio f u (j + 1)) := by
    intro j
    refine mul_nonneg ?_ (hp _)
    split_ifs
    · exact (hK _).1
    · exact le_rfl
  rw [fluxStep_split h f nu u fun j => (hK j).1]
  refine harten_tvd u _ _ (fun j => ?_) (fun j => ?_) (fun j => ?_)
  · unfold splitC
    split_ifs with h1
    · exact le_max_right _ _
    · exact le_max_right _ _
    all_goals
      have h2 := hL j
      have h3 := hup j
      simp only [*, ↓reduceIte] at h2
      linarith
  · unfold splitD
    split_ifs with h1
    · have h2 := hM j
      have h3 := hup j
      simp only [*, ↓reduceIte] at h2
      linarith
    · have h3 := hup j
      linarith
    all_goals exact le_max_right _ _
  · by_cases h1 : 0 < fluxSpeed f u j
    · have h2 := hpos j h1
      -- the ratio of the left interface is the inverse one, if that interface acts
      have h3 : (if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1))
            * (φ (fluxRatio f u (j - 1)) / fluxRatio f u (j - 1))
          = (if 0 < fluxSpeed f u (j - 1) then 0 else fluxK f nu u (j - 1))
            * (φ (1 / fluxRatio f u j) / (1 / fluxRatio f u j)) := by
        by_cases h4 : 0 < fluxSpeed f u (j - 1)
        · rw [if_pos h4, zero_mul, zero_mul]
        · have h5 : fluxRatio f u (j - 1) = 1 / fluxRatio f u j := by
            unfold fluxRatio
            rw [if_neg h4, if_pos h1, sub_add_cancel, one_div_div]
          rw [h5]
      unfold splitC splitD
      rw [if_pos h1, if_pos h1, h3]
      unfold splitSum at h2
      unfold fluxK at h2 ⊢
      linarith
    · have h2 := hneg j h1
      have h3 : (if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0)
            * (φ (fluxRatio f u (j + 1)) / fluxRatio f u (j + 1))
          = (if 0 < fluxSpeed f u (j + 1) then fluxK f nu u (j + 1) else 0)
            * (φ (1 / fluxRatio f u j) / (1 / fluxRatio f u j)) := by
        by_cases h4 : 0 < fluxSpeed f u (j + 1)
        · have h5 : fluxRatio f u (j + 1) = 1 / fluxRatio f u j := by
            unfold fluxRatio
            rw [if_pos h4, if_neg h1, add_sub_cancel_right, one_div_div]
          rw [h5]
        · rw [if_neg h4, zero_mul, zero_mul]
      unfold splitC splitD
      rw [if_neg h1, if_neg h1, h3]
      unfold splitSum at h2
      unfold fluxK at h2 ⊢
      linarith

/-- The sum is at most `1` when the range condition holds and the second condition holds where both neighbours act. -/
lemma splitSum_le {φ : α → α} {P C c r K1 K2 ρ : α} (h : LimiterClass φ P) (hR : RangeCond φ C) (hc0 : 0 ≤ c)
    (hcC : c ≤ C) (h10 : 0 ≤ K1) (h11 : K1 ≤ 1 / 8) (h20 : 0 ≤ K2) (h21 : K2 ≤ 1 / 8)
    (hT : 1 / 2 ≤ c → 0 < r → 0 < ρ → 0 < K1 → 0 < K2 →
      c + φ (1 / r) / (1 / r) / 8 + K2 * (φ ρ / ρ) - 2 * bk c * φ r ≤ 1) :
    splitSum φ c r K1 K2 ρ ≤ 1 := by
  have hC1 := hR.le_one h
  have hk := bk_bounds hc0 (hcC.trans hC1)
  have hφ := slope_bounds h r
  have hρ' := slope_bounds h ρ
  have hq := slope_bounds h (1 / r)
  have hm := hR.all h ρ
  have hm' := hR.all h (1 / r)
  have hq2 := slope_le_two h (1 / r)
  have hρ2 := slope_le_two h ρ
  have w0 := mul_nonneg hk.1 hφ.1
  have w1 := mul_le_mul_of_nonneg_right h11 hq.2.2.1
  have w2 := mul_le_mul_of_nonneg_right h21 hρ'.2.2.1
  unfold splitSum
  rcases le_total (K1 * (φ (1 / r) / (1 / r)) - bk c * φ r) 0 with hx | hx
  · rw [max_eq_right hx]; linarith
  rw [max_eq_left hx]
  rcases lt_or_ge c (1 / 2) with hc | hc
  · linarith
  rcases le_or_gt r 0 with hr | hr
  · rw [h.zero r hr, h.zero (1 / r) (one_div_nonpos.mpr hr)]
    rw [zero_div, mul_zero, mul_zero]; linarith
  rcases le_or_gt ρ 0 with hr2 | hr2
  · rw [h.zero ρ hr2, zero_div, mul_zero]; linarith
  rcases h10.eq_or_lt with h1 | h1
  · rw [← h1, zero_mul]; linarith
  rcases h20.eq_or_lt with h2 | h2
  · rw [← h2, zero_mul]; linarith
  have := hT hc hr hr2 h1 h2
  linarith

/-- `c - 2 k(c) q` grows with `c` from `1/2` on. -/
lemma upwind_mono {c C q : α} (hc : 1 / 2 ≤ c) (hcC : c ≤ C) (hq : 0 ≤ q) :
    c - 2 * bk c * q ≤ C - 2 * bk C * q := by
  have h1 : C - 2 * bk C * q - (c - 2 * bk c * q) = (C - c) * (1 + (C + c - 1) * q) := by unfold bk; ring
  have h2 : 0 ≤ (C - c) * (1 + (C + c - 1) * q) :=
    mul_nonneg (by linarith) (by have := mul_nonneg (by linarith : 0 ≤ C + c - 1) hq; linarith)
  linarith

/-- Enough for the total variation. -/
lemma anyflux_tv {φ : α → α} {P C nu : α} {f : α → α} [NeZero N] (h : LimiterClass φ P) (hC : 0 ≤ C)
    (hT : TVCond φ C) (hnu : 0 < nu) {u : ZMod N → α} (hf : DataBound f nu C u) :
    TV (fluxStep φ f nu u) ≤ TV u := by
  have hK := fluxK_bounds hnu hC (hT.1.le_one h) hf
  have hL : ∀ j, 0 ≤ (if 0 < fluxSpeed f u j then 0 else fluxK f nu u j)
      ∧ (if 0 < fluxSpeed f u j then 0 else fluxK f nu u j) ≤ 1 / 8 := by
    intro j
    split_ifs
    · exact ⟨le_rfl, by norm_num⟩
    · exact hK j
  have hM : ∀ j, 0 ≤ (if 0 < fluxSpeed f u j then fluxK f nu u j else 0)
      ∧ (if 0 < fluxSpeed f u j then fluxK f nu u j else 0) ≤ 1 / 8 := by
    intro j
    split_ifs
    · exact hK j
    · exact ⟨le_rfl, by norm_num⟩
  have key : ∀ c r K2 ρ : α, c ≤ C → K2 ≤ 1 / 8 → 1 / 2 ≤ c → 0 < r → 0 < ρ →
      c + φ (1 / r) / (1 / r) / 8 + K2 * (φ ρ / ρ) - 2 * bk c * φ r ≤ 1 := by
    intro c r K2 ρ hcC hK2 hc hr hρ
    have h1 := hT.2 r hr ρ hρ
    have h2 := upwind_mono hc hcC (slope_bounds h r).1
    have h3 := mul_le_mul_of_nonneg_right hK2 (slope_bounds h ρ).2.2.1
    linarith
  refine tv_of_sums h hC hT.1 hnu hf (fun j _ => ?_) (fun j _ => ?_)
  · have hc := cour_bounds hnu hC hf j
    exact splitSum_le h hT.1 hc.1 hc.2 (hL _).1 (hL _).2 (hM _).1 (hM _).2
      fun h1 h2 h3 _ _ => key _ _ _ _ hc.2 (hM _).2 h1 h2 h3
  · have hc := cour_bounds hnu hC hf j
    exact splitSum_le h hT.1 hc.1 hc.2 (hM _).1 (hM _).2 (hL _).1 (hL _).2
      fun h1 h2 h3 _ _ => key _ _ _ _ hc.2 (hL _).2 h1 h2 h3

/-! ## Necessary: the data -/

/-- Slope `a` up to `0`, slope `b` from `0` to `1`, slope `c` from `1` on. -/
def threeSlopes (a b c x : α) : α := a * x + (b - a) * max x 0 + (c - b) * max (x - 1) 0

lemma threeSlopes_bound {a b c C : α} (ha : |a| ≤ C) (hb : |b| ≤ C) (hc : |c| ≤ C) :
    FluxBound (threeSlopes a b c) 1 C := by
  have key : ∀ x y : α, y ≤ x → |threeSlopes a b c x - threeSlopes a b c y| ≤ C * (x - y) := by
    intro x y hxy
    -- the three pieces of `x - y`
    obtain ⟨p, hp⟩ : ∃ p, p = (x - max x 0) - (y - max y 0) := ⟨_, rfl⟩
    obtain ⟨q, hq⟩ : ∃ q, q = (max x 0 - max (x - 1) 0) - (max y 0 - max (y - 1) 0) := ⟨_, rfl⟩
    obtain ⟨r, hr⟩ : ∃ r, r = max (x - 1) 0 - max (y - 1) 0 := ⟨_, rfl⟩
    have h1 : 0 ≤ p ∧ 0 ≤ q ∧ 0 ≤ r := by
      rcases max_cases x 0 with ⟨e1, l1⟩ | ⟨e1, l1⟩ <;> rcases max_cases y 0 with ⟨e2, l2⟩ | ⟨e2, l2⟩ <;>
        rcases max_cases (x - 1) 0 with ⟨e3, l3⟩ | ⟨e3, l3⟩ <;>
          rcases max_cases (y - 1) 0 with ⟨e4, l4⟩ | ⟨e4, l4⟩ <;>
            rw [hp, hq, hr, e1, e2, e3, e4] <;> refine ⟨?_, ?_, ?_⟩ <;> linarith
    have h2 : threeSlopes a b c x - threeSlopes a b c y = a * p + b * q + c * r := by
      unfold threeSlopes; rw [hp, hq, hr]; ring
    have h3 : x - y = p + q + r := by rw [hp, hq, hr]; ring
    rw [abs_le] at ha hb hc
    rw [h2, h3, abs_le]
    constructor
    · nlinarith [mul_le_mul_of_nonneg_right ha.1 h1.1, mul_le_mul_of_nonneg_right hb.1 h1.2.1,
        mul_le_mul_of_nonneg_right hc.1 h1.2.2]
    · nlinarith [mul_le_mul_of_nonneg_right ha.2 h1.1, mul_le_mul_of_nonneg_right hb.2 h1.2.1,
        mul_le_mul_of_nonneg_right hc.2 h1.2.2]
  intro x y
  rw [one_mul]
  rcases le_total y x with h | h
  · rw [abs_of_nonneg (sub_nonneg.mpr h)]; exact key x y h
  · rw [abs_sub_comm, abs_sub_comm x y, abs_of_nonneg (sub_nonneg.mpr h)]; exact key y x h

omit [IsStrictOrderedRing α] in
/-- A cell with equal neighbours does not change. -/
lemma fluxStep_flat (φ f : α → α) (nu : α) {N : ℕ} (u : ZMod N → α) (i : ZMod N) (h0 : u (i - 1) = u i)
    (h1 : u (i + 1) = u i) : fluxStep φ f nu u i = u i := by
  unfold fluxStep fluxCorr
  rw [sub_add_cancel, h0, h1]
  ring

/-- If the range condition fails there are six cells on which both properties fail. The flux has slope `1/2` for
negative values and slope `C` for positive ones. -/
lemma range_data {φ : α → α} {P C ρ : α} (h : LimiterClass φ P) (hρ : 0 < ρ) (hbad : 1 < C + φ ρ / ρ / 8) :
    1 / 2 ≤ C ∧ ∃ u : ZMod 6 → α, ¬ InRange u (fluxStep φ (threeSlopes (1 / 2) C C) 1 u) ∧
      ¬ TV (fluxStep φ (threeSlopes (1 / 2) C C) 1 u) ≤ TV u := by
  have hp2 := slope_le_two h ρ
  have hC : 1 / 2 ≤ C := by linarith
  refine ⟨hC, ?_⟩
  obtain ⟨f, hf⟩ : ∃ f, f = threeSlopes (1 / 2) C C := ⟨_, rfl⟩
  rw [← hf]
  have f0 : f 0 = 0 := by rw [hf]; unfold threeSlopes; rw [max_self]; ring
  have fρ : f ρ = C * ρ := by rw [hf]; unfold threeSlopes; rw [max_eq_left hρ.le]; ring
  have fm : f (-1) = -(1 / 2) := by
    rw [hf]; unfold threeSlopes; rw [max_eq_right (by linarith : (-1 : α) ≤ 0)]; ring
  obtain ⟨u, hu⟩ : ∃ u : ZMod 6 → α, u = ![ρ, ρ, 0, -1, -1, -1] := ⟨_, rfl⟩
  have u0 : u 0 = ρ := by rw [hu]; rfl
  have u1 : u 1 = ρ := by rw [hu]; rfl
  have u2 : u 2 = 0 := by rw [hu]; rfl
  have u3 : u 3 = -1 := by rw [hu]; rfl
  have u4 : u 4 = -1 := by rw [hu]; rfl
  have u5 : u 5 = -1 := by rw [hu]; rfl
  have i1 : (2 - 1 : ZMod 6) = 1 := rfl
  have i2 : (1 + 1 : ZMod 6) = 2 := rfl
  have i3 : (2 + 1 : ZMod 6) = 3 := rfl
  have i4 : (1 - 1 : ZMod 6) = 0 := rfl
  have s1 : fluxSpeed f u 1 = C := by
    unfold fluxSpeed; rw [i2, u2, u1, f0, fρ, div_eq_iff (by rw [zero_sub]; exact neg_ne_zero.mpr hρ.ne')]; ring
  have s2 : fluxSpeed f u 2 = 1 / 2 := by
    unfold fluxSpeed; rw [i3, u3, u2, f0, fm]; norm_num
  have hC0 : 0 < C := by linarith
  have r1 : fluxRatio f u 1 = 0 := by
    unfold fluxRatio; rw [if_pos (by rw [s1]; exact hC0), i4, u1, u0]; simp
  have r2 : fluxRatio f u 2 = ρ := by
    unfold fluxRatio; rw [if_pos (by rw [s2]; norm_num), i1, i3, u1, u2, u3]; norm_num
  have v2 : fluxStep φ f 1 u 2 = ρ * (C + φ ρ / ρ / 8 - 1) + ρ := by
    unfold fluxStep fluxCorr fluxK
    rw [i1, i2, i3, s1, s2, r1, r2, u1, u2, u3, h.zero 0 le_rfl, max_eq_left hC0.le,
      min_eq_right (by norm_num : (0 : α) ≤ 1 / 2), abs_of_pos (by norm_num : (0 : α) < 1 / 2)]
    unfold bk
    field_simp
    ring
  have v4 : fluxStep φ f 1 u 4 = -1 := by
    rw [fluxStep_flat φ f 1 u 4 (by rw [show (4 - 1 : ZMod 6) = 3 from rfl, u3, u4])
      (by rw [show (4 + 1 : ZMod 6) = 5 from rfl, u5, u4]), u4]
  have hv : ρ < fluxStep φ f 1 u 2 := by
    rw [v2]; have := mul_pos hρ (sub_pos.mpr hbad); linarith
  refine ⟨u, fun hr => ?_, fun ht => ?_⟩
  · have h2 := (hr 2).2
    rw [i1, i3, u1, u2, u3, max_eq_left (by norm_num : (-1 : α) ≤ 0), max_eq_left hρ.le] at h2
    linarith
  · have h2 := tv_six (fluxStep φ f 1 u)
    have h3 : TV u = 2 * (ρ + 1) := by
      unfold TV
      refine (Fin.sum_univ_six (M := α) (fun i : ZMod 6 => |u (i + 1) - u i|)).trans ?_
      have j0 : u ((0 : ZMod 6) + 1) = ρ := u1
      have j1 : u ((1 : ZMod 6) + 1) = 0 := u2
      have j2 : u ((2 : ZMod 6) + 1) = -1 := u3
      have j3 : u ((3 : ZMod 6) + 1) = -1 := u4
      have j4 : u ((4 : ZMod 6) + 1) = -1 := u5
      have j5 : u ((5 : ZMod 6) + 1) = ρ := u0
      change |u ((0 : ZMod 6) + 1) - u 0| + |u ((1 : ZMod 6) + 1) - u 1| + |u ((2 : ZMod 6) + 1) - u 2|
        + |u ((3 : ZMod 6) + 1) - u 3| + |u ((4 : ZMod 6) + 1) - u 4| + |u ((5 : ZMod 6) + 1) - u 5| = _
      rw [j0, j1, j2, j3, j4, j5, u0, u1, u2, u3, u4, u5, sub_self, sub_self, abs_zero,
        abs_of_neg (by linarith : 0 - ρ < 0), abs_of_neg (by norm_num : (-1 : α) - 0 < 0),
        abs_of_pos (by linarith : 0 < ρ - -1)]
      ring
    rw [v4] at h2
    linarith

lemma tv_eight (v : ZMod 8 → α) : 2 * (v 6 - v 1) + 2 * (v 3 - v 4) ≤ TV v := by
  unfold TV
  have h := Fin.sum_univ_eight (M := α) (fun i : ZMod 8 => |v (i + 1) - v i|)
  refine le_trans ?_ h.ge
  change _ ≤ |v 1 - v 0| + |v 2 - v 1| + |v 3 - v 2| + |v 4 - v 3| + |v 5 - v 4| + |v 6 - v 5| + |v 7 - v 6|
    + |v 0 - v 7|
  have a0 := neg_abs_le (v 1 - v 0)
  have a1 := le_abs_self (v 2 - v 1)
  have a2 := le_abs_self (v 3 - v 2)
  have a3 := neg_abs_le (v 4 - v 3)
  have a4 := le_abs_self (v 5 - v 4)
  have a5 := le_abs_self (v 6 - v 5)
  have a6 := neg_abs_le (v 7 - v 6)
  have a7 := neg_abs_le (v 0 - v 7)
  linarith

/-- If the middle jump changes its sign there are eight cells on which the total variation grows. The flux has the slopes
`-1/2`, `C`, `e`. -/
lemma tv_data {φ : α → α} {C e r ρ : α} (hC0 : 0 < C) (he : 0 < e) (hr : 0 < r)
    (hρ : 0 < ρ) (hbad : 1 < C + φ (1 / r) / (1 / r) / 8 + bk e * (φ ρ / ρ) - 2 * bk C * φ r) :
    ∃ u : ZMod 8 → α, ¬ TV (fluxStep φ (threeSlopes (-(1 / 2)) C e) 1 u) ≤ TV u := by
  obtain ⟨f, hf⟩ : ∃ f, f = threeSlopes (-(1 / 2)) C e := ⟨_, rfl⟩
  rw [← hf]
  obtain ⟨m, hm⟩ : ∃ m, m = 1 / ρ := ⟨_, rfl⟩
  have hm0 : 0 < m := by rw [hm]; exact one_div_pos.mpr hρ
  have hmρ : 1 / m = ρ := by rw [hm, one_div_one_div]
  have f0 : f 0 = 0 := by
    rw [hf]; unfold threeSlopes; rw [max_self, max_eq_right (by norm_num : (0 : α) - 1 ≤ 0)]; ring
  have fr : f (-r) = r / 2 := by
    rw [hf]; unfold threeSlopes; rw [max_eq_right (by linarith : -r ≤ 0), max_eq_right (by linarith : -r - 1 ≤ 0)]
    ring
  have f1 : f 1 = C := by
    rw [hf]; unfold threeSlopes; rw [max_eq_left zero_le_one, sub_self, max_self]; ring
  have fm : f (1 + m) = C + e * m := by
    rw [hf]; unfold threeSlopes
    rw [max_eq_left (by linarith : 0 ≤ 1 + m), max_eq_left (by linarith : 0 ≤ 1 + m - 1)]; ring
  obtain ⟨u, hu⟩ : ∃ u : ZMod 8 → α, u = ![-r, -r, -r, 0, 1, 1 + m, 1 + m, 1 + m] := ⟨_, rfl⟩
  have u0 : u 0 = -r := by rw [hu]; rfl
  have u1 : u 1 = -r := by rw [hu]; rfl
  have u2 : u 2 = -r := by rw [hu]; rfl
  have u3 : u 3 = 0 := by rw [hu]; rfl
  have u4 : u 4 = 1 := by rw [hu]; rfl
  have u5 : u 5 = 1 + m := by rw [hu]; rfl
  have u6 : u 6 = 1 + m := by rw [hu]; rfl
  have u7 : u 7 = 1 + m := by rw [hu]; rfl
  have i1 : (3 - 1 : ZMod 8) = 2 := rfl
  have i2 : (4 - 1 : ZMod 8) = 3 := rfl
  have i3 : (2 + 1 : ZMod 8) = 3 := rfl
  have i4 : (3 + 1 : ZMod 8) = 4 := rfl
  have i5 : (4 + 1 : ZMod 8) = 5 := rfl
  have s2 : fluxSpeed f u 2 = -(1 / 2) := by
    unfold fluxSpeed; rw [i3, u3, u2, f0, fr, div_eq_iff (by rw [zero_sub, neg_neg]; exact hr.ne')]; ring
  have s3 : fluxSpeed f u 3 = C := by
    unfold fluxSpeed; rw [i4, u4, u3, f0, f1]; norm_num
  have s4 : fluxSpeed f u 4 = e := by
    unfold fluxSpeed; rw [i5, u5, u4, f1, fm, add_sub_cancel_left, add_sub_cancel_left, mul_div_cancel_right₀ _ hm0.ne']
  have r2 : fluxRatio f u 2 = 1 / r := by
    unfold fluxRatio; rw [if_neg (by rw [s2]; norm_num), i3, i4, u4, u3, u2]; norm_num
  have r3 : fluxRatio f u 3 = r := by
    unfold fluxRatio; rw [if_pos (by rw [s3]; exact hC0), i1, i4, u4, u3, u2]; norm_num
  have r4 : fluxRatio f u 4 = ρ := by
    unfold fluxRatio
    rw [if_pos (by rw [s4]; exact he), i2, i5, u5, u4, u3, add_sub_cancel_left, sub_zero, hmρ]
  have hq : φ (1 / r) / (1 / r) = φ (1 / r) * r := by rw [div_div_eq_mul_div, div_one]
  have v3 : fluxStep φ f 1 u 3 = φ (1 / r) * r / 8 - bk C * φ r := by
    unfold fluxStep fluxCorr fluxK
    rw [i1, i3, i4, s2, s3, r2, r3, u2, u3, u4, min_eq_right hC0.le,
      max_eq_right (by norm_num : -(1 / 2 : α) ≤ 0), abs_neg, abs_of_pos (by norm_num : (0 : α) < 1 / 2),
      abs_of_pos hC0]
    unfold bk
    ring
  have v4 : fluxStep φ f 1 u 4 = 1 - C - bk e * (φ ρ / ρ) + bk C * φ r := by
    unfold fluxStep fluxCorr fluxK
    rw [i2, i4, i5, s3, s4, r3, r4, u3, u4, u5, min_eq_right he.le, max_eq_left hC0.le, abs_of_pos he,
      abs_of_pos hC0, one_mul, one_mul, one_mul, hm]
    ring
  have v1 : fluxStep φ f 1 u 1 = -r := by
    rw [fluxStep_flat φ f 1 u 1 (by rw [show (1 - 1 : ZMod 8) = 0 from rfl, u0, u1])
      (by rw [show (1 + 1 : ZMod 8) = 2 from rfl, u2, u1]), u1]
  have v6 : fluxStep φ f 1 u 6 = 1 + m := by
    rw [fluxStep_flat φ f 1 u 6 (by rw [show (6 - 1 : ZMod 8) = 5 from rfl, u5, u6])
      (by rw [show (6 + 1 : ZMod 8) = 7 from rfl, u7, u6]), u6]
  refine ⟨u, fun ht => ?_⟩
  have h2 := tv_eight (fluxStep φ f 1 u)
  have h3 : TV u = 2 * (1 + m + r) := by
    unfold TV
    refine (Fin.sum_univ_eight (M := α) (fun i : ZMod 8 => |u (i + 1) - u i|)).trans ?_
    change |u 1 - u 0| + |u 2 - u 1| + |u 3 - u 2| + |u 4 - u 3| + |u 5 - u 4| + |u 6 - u 5| + |u 7 - u 6|
      + |u 0 - u 7| = _
    rw [u0, u1, u2, u3, u4, u5, u6, u7, sub_self, sub_self, abs_zero, abs_of_pos (by linarith : 0 < 0 - -r),
      abs_of_pos (by norm_num : (0 : α) < 1 - 0), abs_of_pos (by linarith : 0 < 1 + m - 1),
      abs_of_neg (by linarith : -r - (1 + m) < 0)]
    ring
  rw [v1, v3, v4, v6] at h2
  rw [hq] at hbad
  linarith

/-! ## The exact limits -/

omit [IsStrictOrderedRing α] in
lemma not_rangeCond {φ : α → α} {C : α} (h : ¬ RangeCond φ C) : ∃ ρ, 0 < ρ ∧ 1 < C + φ ρ / ρ / 8 := by
  by_contra hn
  exact h fun ρ hρ => not_lt.mp fun hb => hn ⟨ρ, hρ, hb⟩

lemma slopes_bound_range {C : α} (hC : 1 / 2 ≤ C) : FluxBound (threeSlopes (1 / 2) C C) 1 C := by
  have h1 : |(1 / 2 : α)| ≤ C := by rw [abs_of_pos (by norm_num)]; exact hC
  have h2 : |C| ≤ C := by rw [abs_of_nonneg (by linarith)]
  exact threeSlopes_bound h1 h2 h2

lemma slopes_bound_tv {C e : α} (hC : 1 / 2 ≤ C) (he0 : 0 < e) (he : e ≤ C) :
    FluxBound (threeSlopes (-(1 / 2)) C e) 1 C := by
  have h1 : |(-(1 / 2) : α)| ≤ C := by rw [abs_neg, abs_of_pos (by norm_num)]; exact hC
  have h2 : |C| ≤ C := by rw [abs_of_nonneg (by linarith)]
  exact threeSlopes_bound h1 h2 (by rw [abs_of_pos he0]; exact he)

/-- The exact limit for the range, over all fluxes with the bound `C`. -/
theorem anyflux_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C := by
  refine ⟨fun H => ?_, fun hR N _ nu f u hnu hf => anyflux_range h hC hR hnu (hf.dataBound u)⟩
  by_contra hn
  obtain ⟨ρ, hρ, hbad⟩ := not_rangeCond hn
  obtain ⟨hC2, u, hu, -⟩ := range_data h hρ hbad
  exact hu (H 6 1 _ u one_pos (slopes_bound_range hC2))

/-- The exact limit for the total variation, over all fluxes with the bound `C`. -/
theorem anyflux_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ TVCond φ C := by
  refine ⟨fun H => ?_, fun hT N _ nu f u hnu hf => anyflux_tv h hC hT hnu (hf.dataBound u)⟩
  have hR : RangeCond φ C := by
    by_contra hn
    obtain ⟨ρ, hρ, hbad⟩ := not_rangeCond hn
    obtain ⟨hC2, u, -, hu⟩ := range_data h hρ hbad
    exact hu (H 6 1 _ u one_pos (slopes_bound_range hC2))
  refine ⟨hR, fun r hr ρ hρ => not_lt.mp fun hbad => ?_⟩
  have h1 := slope_le_two h (1 / r)
  have h2 := slope_le_two h ρ
  have h3 := mul_nonneg (bk_bounds hC (hR.le_one h)).1 (slope_bounds h r).1
  have hC2 : 1 / 2 ≤ C := by linarith
  have h4 : bk (1 / 2 : α) = 1 / 8 := by unfold bk; norm_num
  obtain ⟨u, hu⟩ := tv_data (φ := φ) (C := C) (e := 1 / 2) (r := r) (ρ := ρ) (by linarith) (by norm_num) hr hρ
    (by rw [h4]; linarith)
  exact hu (H 8 1 _ u one_pos (slopes_bound_tv hC2 (by norm_num) hC2))

/-! ## Named limiters -/

lemma minmod_tvCond {C : α} (hC : 0 ≤ C) : TVCond (minmod (α := α)) C ↔ C ^ 2 ≤ 3 / 4 := by
  have h := NamedLimiter.inClass (α := α) .minmod
  have hp : ∀ r : α, minmod r / r ≤ 1 := fun r => (slope_bounds h r).2.2.2
  constructor
  · intro hT
    have h1 : minmod (1 : α) = 1 := by unfold minmod; rw [min_self]; exact max_eq_right zero_le_one
    have h2 := hT.2 1 one_pos 1 one_pos
    rw [div_one, h1, div_one] at h2
    unfold bk at h2
    linarith
  · intro hC2
    have hC3 : C ≤ 7 / 8 := by nlinarith
    refine ⟨fun ρ _ => by linarith [hp ρ], fun r hr ρ _ => ?_⟩
    have h1 : minmod (1 / r) / (1 / r) = minmod r := by
      rw [minmod_class.2.2 (1 / r) (one_div_pos.mpr hr), one_div, inv_inv]
    have h2 := (minmod_class (α := α)).2.1 r hr
    have h3 := mul_nonneg (sub_nonneg.mpr h2.2) (sub_nonneg.mpr hC3)
    have h4 := mul_nonneg h2.1 (sub_nonneg.mpr hC2)
    rw [h1]
    unfold bk
    linarith [hp ρ]

/-- Minmod: the limit is `sqrt 3 / 2 = 0.8660...`. -/
theorem anyflux_minmod_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u) ↔ C ^ 2 ≤ 3 / 4 :=
  (anyflux_tv_iff (NamedLimiter.inClass .minmod) hC).trans (minmod_tvCond hC)

/-- Minmod between the two limits: the range is kept on all data and the total variation is not. -/
theorem anyflux_minmod_gap {C : α} (hC : 0 ≤ C) (h0 : 3 / 4 < C ^ 2) (h1 : C ≤ 7 / 8) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      InRange u (fluxStep minmod f nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u := by
  have h := NamedLimiter.inClass (α := α) .minmod
  refine ⟨(anyflux_range_iff h hC).mpr fun ρ _ => ?_, fun H => ?_⟩
  · have h2 : minmod ρ / ρ ≤ 1 := (slope_bounds h ρ).2.2.2
    change C + minmod ρ / ρ / 8 ≤ 1
    linarith
  · exact absurd ((anyflux_minmod_tv_iff hC).mp H) (not_le.mpr h0)

/-- With the slope `2` near zero the range condition alone gives `C <= 3/4`. -/
lemma RangeCond.le_of_slope {φ : α → α} {C : α} (hs : SlopeNearZero φ 2) (hR : RangeCond φ C) : C ≤ 3 / 4 := by
  by_contra hn
  have h0 : 0 < C - 3 / 4 := sub_pos.mpr (not_le.mp hn)
  obtain ⟨r, hr, -, hr2⟩ := hs _ h0 1 one_pos
  have h1 := hR r hr
  rw [← le_div_iff₀ hr] at hr2
  linarith

lemma tvCond_iff_three_quarters {φ : α → α} {C : α} (h : LimiterClass φ 2) (hs : SlopeNearZero φ 2)
    (h32 : ∀ r, 0 < r → φ (1 / r) / (1 / r) ≤ 3 / 2 * φ r) (hC : 0 ≤ C) : TVCond φ C ↔ C ≤ 3 / 4 := by
  refine ⟨fun hT => hT.1.le_of_slope hs, fun hC3 => ⟨fun ρ _ => by linarith [slope_le_two h ρ], ?_⟩⟩
  intro r hr ρ _
  have h1 := h32 r hr
  have h2 := slope_le_two h ρ
  have h3 := slope_le_two h (1 / r)
  have h4 := (slope_bounds h (1 / r)).2.2.1
  generalize φ (1 / r) / (1 / r) = q at *
  have h5 := mul_le_mul_of_nonneg_left h1 (mul_nonneg hC (by linarith : 0 ≤ 1 - C))
  have h6 := mul_nonneg (sub_nonneg.mpr h3) (sub_nonneg.mpr hC3)
  have h7 := mul_nonneg h4 (mul_nonneg (sub_nonneg.mpr hC3) (by linarith : 0 ≤ 4 / 3 * C + 2 / 3))
  unfold bk
  linarith

/-- MC: the limit is `3/4`. -/
theorem anyflux_mc_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep mc f nu u) ≤ TV u) ↔ C ≤ 3 / 4 := by
  refine (anyflux_tv_iff (NamedLimiter.inClass .mc) hC).trans
    (tvCond_iff_three_quarters (NamedLimiter.inClass .mc) (NamedLimiter.slopeNearZero .mc) (fun r hr => ?_) hC)
  have h1 : mc (1 / r) / (1 / r) = mc r := by
    rw [mc_class.2.2 (1 / r) (one_div_pos.mpr hr), one_div, inv_inv]
  have h2 := ((mc_class (α := α)).2.1 r hr).1
  change mc (1 / r) / (1 / r) ≤ 3 / 2 * mc r
  rw [h1]
  linarith

/-- Van Leer: the limit is `3/4`. -/
theorem anyflux_vanLeer_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep vanLeer f nu u) ≤ TV u) ↔ C ≤ 3 / 4 := by
  refine (anyflux_tv_iff (NamedLimiter.inClass .vanLeer) hC).trans
    (tvCond_iff_three_quarters (NamedLimiter.inClass .vanLeer) (NamedLimiter.slopeNearZero .vanLeer)
      (fun r hr => ?_) hC)
  change vanLeer (1 / r) / (1 / r) ≤ 3 / 2 * vanLeer r
  unfold vanLeer
  rw [if_pos hr, if_pos (one_div_pos.mpr hr)]
  have h1 : 2 * (1 / r) / (1 + 1 / r) / (1 / r) = 2 * r / (1 + r) := by
    have : 1 + r ≠ 0 := by linarith
    have : r + 1 ≠ 0 := by linarith
    field_simp
    ring
  have h2 : 0 ≤ 2 * r / (1 + r) := by positivity
  rw [h1]
  linarith

/-- Textbook superbee: the limit is `3/4`. -/
theorem anyflux_superbee_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep superbee f nu u) ≤ TV u) ↔ C ≤ 3 / 4 := by
  refine (anyflux_tv_iff (NamedLimiter.inClass .superbee) hC).trans
    (tvCond_iff_three_quarters (NamedLimiter.inClass .superbee) (NamedLimiter.slopeNearZero .superbee)
      (fun r hr => ?_) hC)
  change superbee (1 / r) / (1 / r) ≤ 3 / 2 * superbee r
  have hx : 0 < 1 / r := one_div_pos.mpr hr
  have hxr : 1 / r * r = 1 := div_mul_cancel₀ _ hr.ne'
  rw [div_le_iff₀ hx]
  generalize 1 / r = x at *
  have a1 : min 1 (2 * r) ≤ superbee r := (le_max_left _ _).trans (le_max_right _ _)
  have a2 : min 2 r ≤ superbee r := (le_max_right _ _).trans (le_max_right _ _)
  have a0 : 0 ≤ superbee r := le_max_left _ _
  have b0 := mul_nonneg a0 hx.le
  have b1 := mul_le_mul_of_nonneg_right a1 hx.le
  have b2 := mul_le_mul_of_nonneg_right a2 hx.le
  refine max_le (by linarith) (max_le ?_ ?_)
  · have : min 1 (2 * x) ≤ min 2 r * x := by
      rcases le_total 2 r with h | h
      · rw [min_eq_left h]; exact min_le_right _ _
      · rw [min_eq_right h, mul_comm r x, hxr]; exact min_le_left _ _
    linarith
  · have : min 2 x ≤ min 1 (2 * r) * x := by
      rcases le_total 1 (2 * r) with h | h
      · rw [min_eq_left h, one_mul]; exact min_le_right _ _
      · rw [min_eq_right h]; refine (min_le_left _ _).trans (by linarith)
    linarith

/-- Koren: the limit is `3/4`. -/
theorem anyflux_koren_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep koren f nu u) ≤ TV u) ↔ C ≤ 3 / 4 := by
  refine (anyflux_tv_iff koren_inClass hC).trans
    (tvCond_iff_three_quarters koren_inClass koren_slopeNearZero (fun r hr => ?_) hC)
  have hx : 0 < 1 / r := one_div_pos.mpr hr
  have hxr : 1 / r * r = 1 := div_mul_cancel₀ _ hr.ne'
  rw [div_le_iff₀ hx]
  generalize 1 / r = x at *
  have hk : ∀ y : α, 0 < y → koren y = min (min (2 * y) ((1 + 2 * y) / 3)) 2 := fun y hy =>
    max_eq_right (le_min (le_min (by linarith) (by linarith)) zero_le_two)
  rw [hk r hr, hk x hx]
  have c1 : min (min (2 * x) ((1 + 2 * x) / 3)) 2 ≤ 2 * x := (min_le_left _ _).trans (min_le_left _ _)
  have c2 : min (min (2 * x) ((1 + 2 * x) / 3)) 2 ≤ (1 + 2 * x) / 3 := (min_le_left _ _).trans (min_le_right _ _)
  have c3 : min (min (2 * x) ((1 + 2 * x) / 3)) 2 ≤ 2 := min_le_right _ _
  rcases min_choice (min (2 * r) ((1 + 2 * r) / 3)) 2 with e | e <;> rw [e]
  · rcases min_choice (2 * r) ((1 + 2 * r) / 3) with e' | e' <;> rw [e']
    · linarith
    · have : 3 / 2 * ((1 + 2 * r) / 3) * x = (x + 2) / 2 := by linear_combination hxr
      rw [this]
      rcases le_total x 4 with h | h <;> linarith
  · linarith

/-- PyClaw's Python superbee, `min(1, 2r)`: the limit is `sqrt (1/2) = 0.7071...`, below `3/4`. -/
theorem anyflux_superbeePy_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu C →
      TV (fluxStep pyclawPySuperbee f nu u) ≤ TV u) ↔ C ^ 2 ≤ 1 / 2 := by
  have h : LimiterClass (pyclawPySuperbee (α := α)) 2 := NamedLimiter.inClass .pyclawPySuperbee
  refine (anyflux_tv_iff h hC).trans ⟨fun hT => ?_, fun hC2 => ?_⟩
  · have h1 : pyclawPySuperbee (2 : α) = 1 := by unfold pyclawPySuperbee; norm_num
    have h2 : pyclawPySuperbee (1 / 2 : α) = 1 := by unfold pyclawPySuperbee; norm_num
    have h3 := hT.2 2 two_pos (1 / 2) (by norm_num)
    rw [h1, h2] at h3
    unfold bk at h3
    linarith
  · have hC3 : C ≤ 3 / 4 := by nlinarith
    refine ⟨fun ρ _ => by linarith [slope_le_two h ρ], fun r hr ρ _ => ?_⟩
    have h1 : pyclawPySuperbee (1 / r) / (1 / r) ≤ 2 * pyclawPySuperbee r := by
      have hx : 0 < 1 / r := one_div_pos.mpr hr
      have hxr : 1 / r * r = 1 := div_mul_cancel₀ _ hr.ne'
      rw [div_le_iff₀ hx]
      generalize 1 / r = x at *
      have hk : ∀ y : α, 0 < y → pyclawPySuperbee y = min 1 (2 * y) := fun y hy =>
        max_eq_right (le_min zero_le_one (by linarith))
      rw [hk r hr, hk x hx]
      have c1 := min_le_left 1 (2 * x)
      have c2 := min_le_right 1 (2 * x)
      rcases min_choice 1 (2 * r) with e | e <;> rw [e] <;> linarith
    have h2 := slope_le_two h ρ
    have h3 := slope_le_two h (1 / r)
    have h4 := (slope_bounds h (1 / r)).2.2.1
    generalize pyclawPySuperbee (1 / r) / (1 / r) = q at *
    have h5 := mul_le_mul_of_nonneg_left h1 (mul_nonneg hC (by linarith : 0 ≤ 1 - C))
    have h6 := mul_nonneg (sub_nonneg.mpr h3) (sub_nonneg.mpr hC3)
    have h7 := mul_nonneg h4 (sub_nonneg.mpr hC2)
    unfold bk
    linarith

/-! ## Convex fluxes -/

/-- The condition for the total variation when the flux is convex. -/
def ConvexTVCond (φ : α → α) (C : α) : Prop :=
  RangeCond φ C ∧ ∀ r, 0 < r → ∀ ρ, 0 < ρ → C + φ (1 / r) / (1 / r) / 8 + bk C * (φ ρ / ρ - 2 * φ r) ≤ 1

/-- Where a convex flux meets two rising jumps, the second one is the faster one. -/
lemma fluxSpeed_up {f : α → α} (hcv : ConvexOn α Set.univ f) (u : ZMod N → α) (j : ZMod N)
    (h1 : 0 < u (j + 1) - u j) (h2 : 0 < u (j + 1 + 1) - u (j + 1)) : fluxSpeed f u j ≤ fluxSpeed f u (j + 1) :=
  hcv.slope_mono_adjacent (Set.mem_univ _) (Set.mem_univ _) (sub_pos.mp h1) (sub_pos.mp h2)

/-- With two falling jumps it is the slower one. -/
lemma fluxSpeed_down {f : α → α} (hcv : ConvexOn α Set.univ f) (u : ZMod N → α) (j : ZMod N)
    (h1 : u (j + 1) - u j < 0) (h2 : u (j + 1 + 1) - u (j + 1) < 0) : fluxSpeed f u (j + 1) ≤ fluxSpeed f u j := by
  have h := hcv.slope_mono_adjacent (Set.mem_univ _) (Set.mem_univ _) (sub_neg.mp h2) (sub_neg.mp h1)
  unfold fluxSpeed
  rw [← neg_div_neg_eq, neg_sub, neg_sub, ← neg_div_neg_eq (f (u (j + 1)) - f (u j)), neg_sub, neg_sub]
  exact h

lemma bk_anti {a b : α} (ha : 1 / 2 ≤ a) (hab : a ≤ b) : bk b ≤ bk a := by
  have h := mul_nonneg (sub_nonneg.mpr hab) (by linarith : 0 ≤ a + b - 1)
  unfold bk
  linarith

/-- `c + k(c) (p - 2 q)` grows with `c` from `1/2` to `1`. -/
lemma convex_mono {c C p q : α} (hc : 1 / 2 ≤ c) (hcC : c ≤ C) (hC1 : C ≤ 1) (hp : p ≤ 2) (hq : 0 ≤ q) :
    c + bk c * (p - 2 * q) ≤ C + bk C * (p - 2 * q) := by
  have h1 : C + bk C * (p - 2 * q) - (c + bk c * (p - 2 * q))
      = (C - c) * (1 - (C + c - 1) / 2 * (p - 2 * q)) := by unfold bk; ring
  have h2 : (C + c - 1) / 2 * (p - 2 * q) ≤ (C + c - 1) / 2 * 2 :=
    mul_le_mul_of_nonneg_left (by linarith) (by linarith)
  have h3 : 0 ≤ (C - c) * (1 - (C + c - 1) / 2 * (p - 2 * q)) := mul_nonneg (by linarith) (by linarith)
  linarith

/-- Enough for the total variation with a convex flux. -/
lemma convex_tv {φ : α → α} {P C nu : α} {f : α → α} [NeZero N] (h : LimiterClass φ P) (hC : 0 ≤ C)
    (hT : ConvexTVCond φ C) (hnu : 0 < nu) (hcv : ConvexOn α Set.univ f) {u : ZMod N → α}
    (hf : DataBound f nu C u) :
    TV (fluxStep φ f nu u) ≤ TV u := by
  have hC1 := hT.1.le_one h
  have hK := fluxK_bounds hnu hC hC1 hf
  have hL : ∀ j, 0 ≤ (if 0 < fluxSpeed f u j then 0 else fluxK f nu u j)
      ∧ (if 0 < fluxSpeed f u j then 0 else fluxK f nu u j) ≤ 1 / 8 := by
    intro j
    split_ifs
    · exact ⟨le_rfl, by norm_num⟩
    · exact hK j
  have hM : ∀ j, 0 ≤ (if 0 < fluxSpeed f u j then fluxK f nu u j else 0)
      ∧ (if 0 < fluxSpeed f u j then fluxK f nu u j else 0) ≤ 1 / 8 := by
    intro j
    split_ifs
    · exact hK j
    · exact ⟨le_rfl, by norm_num⟩
  have key : ∀ c r K2 ρ : α, c ≤ C → K2 ≤ bk c → 1 / 2 ≤ c → 0 < r → 0 < ρ →
      c + φ (1 / r) / (1 / r) / 8 + K2 * (φ ρ / ρ) - 2 * bk c * φ r ≤ 1 := by
    intro c r K2 ρ hcC hK2 hc hr hρ
    have h1 := hT.2 r hr ρ hρ
    have h2 := convex_mono hc hcC hC1 (slope_le_two h ρ) (slope_bounds h r).1
    have h3 := mul_le_mul_of_nonneg_right hK2 (slope_bounds h ρ).2.2.1
    linarith
  refine tv_of_sums h hC hT.1 hnu hf (fun j hj => ?_) (fun j hj => ?_)
  · have hc := cour_bounds hnu hC hf j
    refine splitSum_le h hT.1 hc.1 hc.2 (hL _).1 (hL _).2 (hM _).1 (hM _).2
      fun h1 h2 h3 h4 h5 => key _ _ _ _ hc.2 ?_ h1 h2 h3
    have hl : ¬ 0 < fluxSpeed f u (j - 1) := fun hx => by rw [if_pos hx] at h4; exact lt_irrefl _ h4
    have hr : 0 < fluxSpeed f u (j + 1) := by
      by_contra hx; rw [if_neg hx] at h5; exact lt_irrefl _ h5
    unfold fluxRatio at h2 h3
    rw [if_pos hj] at h2
    rw [if_pos hr, add_sub_cancel_right] at h3
    rw [if_pos hr]
    rcases div_pos_iff.mp h2 with ⟨d1, d2⟩ | ⟨d1, d2⟩
    · have d3 : 0 < u (j + 1 + 1) - u (j + 1) := by
        rcases div_pos_iff.mp h3 with ⟨_, d⟩ | ⟨d, _⟩
        · exact d
        · linarith
      have hm := fluxSpeed_up hcv u j d2 d3
      unfold fluxK
      refine bk_anti h1 (mul_le_mul_of_nonneg_left ?_ hnu.le)
      rw [abs_of_pos hj, abs_of_pos hr]
      exact hm
    · have hm := fluxSpeed_down hcv u (j - 1) (by rw [sub_add_cancel]; exact d1) (by rw [sub_add_cancel]; exact d2)
      rw [sub_add_cancel] at hm
      exact absurd (hj.trans_le hm) hl
  · have hc := cour_bounds hnu hC hf j
    refine splitSum_le h hT.1 hc.1 hc.2 (hM _).1 (hM _).2 (hL _).1 (hL _).2
      fun h1 h2 h3 h4 h5 => key _ _ _ _ hc.2 ?_ h1 h2 h3
    have hr : 0 < fluxSpeed f u (j + 1) := by
      by_contra hx; rw [if_neg hx] at h4; exact lt_irrefl _ h4
    have hl : ¬ 0 < fluxSpeed f u (j - 1) := fun hx => by rw [if_pos hx] at h5; exact lt_irrefl _ h5
    unfold fluxRatio at h2 h3
    rw [if_neg hj] at h2
    rw [if_neg hl, sub_add_cancel] at h3
    rw [if_neg hl]
    rcases div_pos_iff.mp h2 with ⟨d1, d2⟩ | ⟨d1, d2⟩
    · have d3 : 0 < u j - u (j - 1) := by
        rcases div_pos_iff.mp h3 with ⟨_, d⟩ | ⟨d, _⟩
        · exact d
        · linarith
      have hm := fluxSpeed_up hcv u (j - 1) (by rw [sub_add_cancel]; exact d3) (by rw [sub_add_cancel]; exact d2)
      rw [sub_add_cancel] at hm
      unfold fluxK
      refine bk_anti h1 (mul_le_mul_of_nonneg_left ?_ hnu.le)
      rw [abs_of_nonpos (not_lt.mp hj), abs_of_nonpos (not_lt.mp hl)]
      exact neg_le_neg hm
    · exact absurd (hr.trans_le (fluxSpeed_down hcv u j d2 d1)) hj

lemma threeSlopes_convex {a b c : α} (hab : a ≤ b) (hbc : b ≤ c) : ConvexOn α Set.univ (threeSlopes a b c) := by
  refine ⟨convex_univ, fun x _ y _ s t hs ht hst => ?_⟩
  have key : ∀ d : α, max (s * x + t * y - d) 0 ≤ s * max (x - d) 0 + t * max (y - d) 0 := by
    intro d
    have h1 := mul_le_mul_of_nonneg_left (le_max_left (x - d) 0) hs
    have h2 := mul_le_mul_of_nonneg_left (le_max_left (y - d) 0) ht
    have h3 : s * x + t * y - d = s * (x - d) + t * (y - d) := by linear_combination d * hst
    exact max_le (by linarith) (add_nonneg (mul_nonneg hs (le_max_right _ _)) (mul_nonneg ht (le_max_right _ _)))
  have h0 := key 0
  rw [sub_zero, sub_zero, sub_zero] at h0
  have h1 := mul_le_mul_of_nonneg_left h0 (sub_nonneg.mpr hab)
  have h2 := mul_le_mul_of_nonneg_left (key 1) (sub_nonneg.mpr hbc)
  unfold threeSlopes
  simp only [smul_eq_mul]
  linarith

/-- The exact limit for the range, over the convex fluxes with the bound `C`: the same as over all fluxes. -/
theorem convex_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C := by
  refine ⟨fun H => ?_, fun hR N _ nu f u hnu _ hf => anyflux_range h hC hR hnu (hf.dataBound u)⟩
  by_contra hn
  obtain ⟨ρ, hρ, hbad⟩ := not_rangeCond hn
  obtain ⟨hC2, u, hu, -⟩ := range_data h hρ hbad
  exact hu (H 6 1 _ u one_pos (threeSlopes_convex hC2 le_rfl) (slopes_bound_range hC2))

/-- The exact limit for the total variation, over the convex fluxes with the bound `C`. -/
theorem convex_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ ConvexTVCond φ C := by
  refine ⟨fun H => ?_, fun hT N _ nu f u hnu hcv hf => convex_tv h hC hT hnu hcv (hf.dataBound u)⟩
  have hR : RangeCond φ C := by
    by_contra hn
    obtain ⟨ρ, hρ, hbad⟩ := not_rangeCond hn
    obtain ⟨hC2, u, -, hu⟩ := range_data h hρ hbad
    exact hu (H 6 1 _ u one_pos (threeSlopes_convex hC2 le_rfl) (slopes_bound_range hC2))
  refine ⟨hR, fun r hr ρ hρ => not_lt.mp fun hbad => ?_⟩
  have hk := bk_bounds hC (hR.le_one h)
  have h1 := slope_le_two h (1 / r)
  have h2 := mul_le_mul hk.2 (slope_le_two h ρ) (slope_bounds h ρ).2.2.1 (by norm_num)
  have h3 := mul_nonneg hk.1 (slope_bounds h r).1
  have hC2 : 1 / 2 ≤ C := by linarith
  have hC0 : 0 < C := by linarith
  obtain ⟨u, hu⟩ := tv_data (φ := φ) (C := C) (e := C) (r := r) (ρ := ρ) hC0 hC0 hr hρ (by linarith)
  exact hu (H 8 1 _ u one_pos (threeSlopes_convex (by linarith) le_rfl) (slopes_bound_tv hC2 hC0 le_rfl))

/-- For a symmetric limiter the range condition is enough for the total variation too, if the flux is convex. -/
theorem RangeCond.convexTVCond {φ : α → α} {P C : α} (h : LimiterClass φ P) (hsym : ∀ r, 0 < r → φ r / r = φ (1 / r))
    (hC : 0 ≤ C) (hR : RangeCond φ C) : ConvexTVCond φ C := by
  refine ⟨hR, fun r hr ρ hρ => ?_⟩
  have hk := bk_bounds hC (hR.le_one h)
  have h1 := hR (1 / r) (one_div_pos.mpr hr)
  have h2 := hR ρ hρ
  have h3 : φ (1 / r) / (1 / r) = φ r := by rw [hsym _ (one_div_pos.mpr hr), one_div_one_div]
  have h4 := mul_nonneg hk.1 (slope_bounds h r).1
  rw [h3] at h1 ⊢
  rcases le_total (φ ρ / ρ) (φ r) with h5 | h5
  · have h6 := mul_le_mul_of_nonneg_left h5 hk.1
    linarith
  · have h6 := mul_le_mul_of_nonneg_right hk.2 (sub_nonneg.mpr h5)
    linarith

/-- So for a symmetric limiter and convex fluxes there is one limit for both properties. -/
theorem convex_symmetric_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P)
    (hsym : ∀ r, 0 < r → φ r / r = φ (1 / r)) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ RangeCond φ C :=
  (convex_tv_iff h hC).trans ⟨fun hT => hT.1, fun hR => hR.convexTVCond h hsym hC⟩

/-- The four symmetric limiters. -/
theorem symmetric_limiters {r : α} (hr : 0 < r) :
    minmod r / r = minmod (1 / r) ∧ mc r / r = mc (1 / r) ∧ vanLeer r / r = vanLeer (1 / r) ∧
      superbee r / r = superbee (1 / r) := by
  have hx : 0 < 1 / r := one_div_pos.mpr hr
  refine ⟨by rw [one_div]; exact minmod_class.2.2 r hr, by rw [one_div]; exact mc_class.2.2 r hr, ?_, ?_⟩
  · unfold vanLeer
    rw [if_pos hr, if_pos hx]
    have : 1 + r ≠ 0 := by linarith
    have : r + 1 ≠ 0 := by linarith
    field_simp
    ring
  · have hk : ∀ y : α, 0 < y → superbee y = max (min 1 (2 * y)) (min 2 y) := fun y hy =>
      max_eq_right ((le_min zero_le_one (by linarith)).trans (le_max_left _ _))
    have hxr : 1 / r * r = 1 := div_mul_cancel₀ _ hr.ne'
    rw [div_eq_iff hr.ne', hk r hr, hk _ hx, max_mul_of_nonneg _ _ hr.le, min_mul_of_nonneg _ _ hr.le,
      min_mul_of_nonneg _ _ hr.le, mul_assoc, hxr, one_mul, mul_one, max_comm, min_comm 2 r, min_comm 1 (2 * r)]

/-- Minmod with a convex flux: the limit is `7/8` for both properties. -/
theorem convex_minmod_tv_iff {C : α} (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u) ↔ C ≤ 7 / 8 := by
  have h : LimiterClass (minmod (α := α)) 1 := NamedLimiter.inClass .minmod
  refine (convex_symmetric_tv_iff h (fun r hr => (symmetric_limiters hr).1) hC).trans
    ⟨fun hR => ?_, fun hC2 ρ _ => by linarith [(slope_bounds h ρ).2.2.2]⟩
  have h1 : minmod (1 : α) = 1 := by unfold minmod; rw [min_self]; exact max_eq_right zero_le_one
  have h2 := hR 1 one_pos
  rw [div_one, h1] at h2
  linarith

/-- `r` up to `1`, then `0`: in the class, not symmetric. -/
def cutLimiter (r : α) : α := if 0 < r ∧ r ≤ 1 then r else 0

/-- For this limiter the two limits differ even for convex fluxes: at `C = 7/8` the range is kept with every flux, and
the total variation is not kept with every convex flux. -/
theorem convex_limits_differ : LimiterClass (cutLimiter (α := α)) 1 ∧
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → FluxBound f nu (7 / 8) →
      InRange u (fluxStep cutLimiter f nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f →
      FluxBound f nu (7 / 8) → TV (fluxStep cutLimiter f nu u) ≤ TV u := by
  have h : LimiterClass (cutLimiter (α := α)) 1 := by
    refine ⟨one_pos, one_le_two, fun r hr => if_neg fun hx => absurd hx.1 (not_lt.mpr hr), fun r hr => ?_, fun r hr => ?_,
      fun r hr => ?_⟩ <;> unfold cutLimiter <;> split_ifs with hx <;> linarith
  refine ⟨h, (anyflux_range_iff h (by norm_num)).mpr fun ρ _ => by linarith [(slope_bounds h ρ).2.2.2], fun H => ?_⟩
  have h1 := ((convex_tv_iff h (by norm_num)).mp H).2 2 two_pos 1 one_pos
  have e1 : cutLimiter (2 : α) = 0 := if_neg fun hx => absurd hx.2 (by norm_num)
  have e2 : cutLimiter (1 / 2 : α) = 1 / 2 := if_pos ⟨by norm_num, by norm_num⟩
  have e3 : cutLimiter (1 : α) = 1 := if_pos ⟨one_pos, le_rfl⟩
  rw [e1, e2, e3] at h1
  unfold bk at h1
  norm_num at h1

/-! ## The bound only at the cell values

The step reads `f` only at the cell values, so the bound is needed only there. The limits stay the same. -/

theorem data_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → DataBound f nu C u →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C :=
  ⟨fun H => (anyflux_range_iff h hC).mp fun N _ nu f u hnu hf => H N nu f u hnu (hf.dataBound u),
    fun hR _ _ _ _ _ hnu hf => anyflux_range h hC hR hnu hf⟩

theorem data_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → DataBound f nu C u →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ TVCond φ C :=
  ⟨fun H => (anyflux_tv_iff h hC).mp fun N _ nu f u hnu hf => H N nu f u hnu (hf.dataBound u),
    fun hT _ _ _ _ _ hnu hf => anyflux_tv h hC hT hnu hf⟩

theorem data_convex_range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → DataBound f nu C u →
      InRange u (fluxStep φ f nu u)) ↔ RangeCond φ C :=
  ⟨fun H => (convex_range_iff h hC).mp fun N _ nu f u hnu hcv hf => H N nu f u hnu hcv (hf.dataBound u),
    fun hR _ _ _ _ _ hnu _ hf => anyflux_range h hC hR hnu hf⟩

theorem data_convex_tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hC : 0 ≤ C) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (f : α → α) (u : ZMod N → α), 0 < nu → ConvexOn α Set.univ f → DataBound f nu C u →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ ConvexTVCond φ C :=
  ⟨fun H => (convex_tv_iff h hC).mp fun N _ nu f u hnu hcv hf => H N nu f u hnu hcv (hf.dataBound u),
    fun hT _ _ _ _ _ hnu hcv hf => convex_tv h hC hT hnu hcv hf⟩

/-! ## Burgers' equation as a case

`full_range_iff` and `full_tv_iff_all` have the exact limits for Burgers. Here is only what the general theorems give. -/

theorem burgers_dataBound {nu C : α} (hnu : 0 ≤ nu) {u : ZMod N → α} (hu : ∀ j, nu * |u j| ≤ C) :
    DataBound (fun x => x ^ 2 / 2) nu C u := by
  intro i j
  have h1 : u i ^ 2 / 2 - u j ^ 2 / 2 = (u i + u j) / 2 * (u i - u j) := by ring
  have h2 : |(u i + u j) / 2| ≤ (|u i| + |u j|) / 2 := by
    rw [abs_div, abs_two]
    exact div_le_div_of_nonneg_right (abs_add_le _ _) zero_le_two
  have h3 := mul_le_mul_of_nonneg_left h2 hnu
  change nu * |u i ^ 2 / 2 - u j ^ 2 / 2| ≤ _
  rw [h1, abs_mul, ← mul_assoc]
  exact mul_le_mul_of_nonneg_right (by linarith [hu i, hu j]) (abs_nonneg _)

theorem burgers_convex : ConvexOn α Set.univ (fun x : α => x ^ 2 / 2) := by
  refine ⟨convex_univ, fun x _ y _ s t hs ht hst => ?_⟩
  have h := mul_nonneg (mul_nonneg hs ht) (sq_nonneg (x - y))
  obtain rfl : t = 1 - s := by linarith
  simp only [smul_eq_mul]
  linarith

theorem burgers_range {φ : α → α} {P C nu : α} (h : LimiterClass φ P) (hR : RangeCond φ C) (hnu : 0 < nu)
    {u : ZMod N → α} (hu : ∀ j, nu * |u j| ≤ C) : InRange u (burgersStep φ nu u) := by
  rw [← fluxStep_burgers]
  exact anyflux_range h ((mul_nonneg hnu.le (abs_nonneg _)).trans (hu 0)) hR hnu (burgers_dataBound hnu.le hu)

theorem burgers_tv [NeZero N] {φ : α → α} {P C nu : α} (h : LimiterClass φ P) (hT : ConvexTVCond φ C) (hnu : 0 < nu)
    {u : ZMod N → α} (hu : ∀ j, nu * |u j| ≤ C) : TV (burgersStep φ nu u) ≤ TV u := by
  rw [← fluxStep_burgers]
  exact convex_tv h ((mul_nonneg hnu.le (abs_nonneg _)).trans (hu 0)) hT hnu burgers_convex
    (burgers_dataBound hnu.le hu)

theorem burgers_minmod [NeZero N] {C nu : α} (hC : C ≤ 7 / 8) (hnu : 0 < nu) {u : ZMod N → α}
    (hu : ∀ j, nu * |u j| ≤ C) :
    InRange u (burgersStep minmod nu u) ∧ TV (burgersStep minmod nu u) ≤ TV u := by
  have h : LimiterClass (minmod (α := α)) 1 := NamedLimiter.inClass .minmod
  have hR : RangeCond (minmod (α := α)) C := fun ρ _ => by linarith [(slope_bounds h ρ).2.2.2]
  have hC0 : 0 ≤ C := (mul_nonneg hnu.le (abs_nonneg _)).trans (hu 0)
  exact ⟨burgers_range h hR hnu hu,
    burgers_tv h (hR.convexTVCond h (fun r hr => (symmetric_limiters hr).1) hC0) hnu hu⟩

end OrderTwoLimit
