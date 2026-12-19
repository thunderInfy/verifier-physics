/-! Finite point samples cannot certify primitive lower bounds at ratio one. -/

namespace NumSpec.Primitive.Finite

noncomputable section

def z (p q : ℝ) : ℝ := min (min (max p 0) (max (-q) 0)) 1

def G (h : ℝ → ℝ) (x y : ℝ) : ℝ :=
  max x y ^ 2 / 2 + h (min (min x y) 1)

def flux (h : ℝ → ℝ) (p q : ℝ) : ℝ := G h (max p 0) (max (-q) 0)

def h0 (s : ℝ) : ℝ := s - s ^ 2 / 2

def bump (δ s : ℝ) : ℝ := max (h0 s) (min s (h0 δ))

def F0 := flux h0

/-- A nondecreasing 1-Lipschitz profile on the unit interval. -/
def Controlled (h : ℝ → ℝ) : Prop :=
  ∀ {a b : ℝ}, 0 ≤ a → a ≤ b → b ≤ 1 → h a ≤ h b ∧ h b - h a ≤ b - a

theorem h0_controlled : Controlled h0 := by
  intro a b ha hab hb
  unfold h0
  have h := sub_nonneg.mpr hab
  constructor
  · linarith only [mul_nonneg h (show 0 ≤ 2 - (b + a) by linarith)]
  · linarith only [mul_nonneg h (add_nonneg (ha.trans hab) ha)]

theorem bump_controlled (δ : ℝ) : Controlled (bump δ) := by
  intro a b ha hab hb
  obtain ⟨h, h'⟩ := h0_controlled ha hab hb
  unfold bump
  refine ⟨max_le_max h (min_le_min hab le_rfl), sub_le_iff_le_add.mpr (max_le ?_ ?_)⟩
  · exact (sub_le_iff_le_add.mp h').trans (add_le_add le_rfl (le_max_left _ _))
  · have hm := le_max_right (h0 a) (min a (h0 δ))
    rcases le_total a (h0 δ) with hδ | hδ
    · rw [min_eq_left hδ] at hm ⊢
      linarith only [hm, min_le_left b (h0 δ)]
    · rw [min_eq_right hδ] at hm ⊢
      linarith only [hm, hab, min_le_right b (h0 δ)]

variable {h : ℝ → ℝ}

theorem consistent (hz : h 0 = 0) : Consistent (flux h) := by
  intro x
  rcases le_total 0 x with hx | hx
  · simp [flux, G, max_eq_left hx, max_eq_right (neg_nonpos.mpr hx), min_eq_right hx, hz]
  · have hn := neg_nonneg.mpr hx
    simp [flux, G, max_eq_right hx, max_eq_left hn, max_eq_right hn, min_eq_left hn, hz]

theorem vanishes (hz : h 0 = 0) {p q : ℝ} (hp : p ≤ 0) (hq : 0 ≤ q) :
    flux h p q = 0 := by
  simp [flux, G, max_eq_right hp, max_eq_right (neg_nonpos.mpr hq), hz]

/-- The profile's increment is bounded by the increment of the minimum in Peak.G. -/
theorem G_increment (hc : Controlled h) {a b y : ℝ} (ha : 0 ≤ a) (hab : a ≤ b)
    (hb : b ≤ 1) (hy : 0 ≤ y) (hy' : y ≤ 1) :
    G h a y ≤ G h b y ∧ G h b y - G h a y ≤ b - a := by
  have hm := hc (le_min ha hy) (min_le_min hab le_rfl) ((min_le_left b y).trans hb)
  unfold G
  rw [min_eq_left ((min_le_left a y).trans (hab.trans hb)),
      min_eq_left ((min_le_left b y).trans hb)]
  constructor
  · exact add_le_add (div_le_div_of_nonneg_right
      (pow_le_pow_left₀ (ha.trans (le_max_left a y)) (max_le_max hab le_rfl) 2)
      (by norm_num)) hm.1
  · have hg := (Peak.G_increment ha hab hb hy').2
    unfold Peak.G at hg
    linarith only [hg, hm.2]

theorem G_symm (h : ℝ → ℝ) (x y : ℝ) : G h x y = G h y x := by
  rw [G, G, max_comm x y, min_comm x y]

theorem G_change (hc : Controlled h) {x X y Y : ℝ} (hx : 0 ≤ x) (hxX : x ≤ X)
    (hX : X ≤ 1) (hY : 0 ≤ Y) (hYy : Y ≤ y) (hy : y ≤ 1) :
    G h X Y - G h x y ≤ X - x := by
  have hl := (G_increment hc hY hYy hy (hx.trans hxX) hX).1
  rw [G_symm h Y X, G_symm h y X] at hl
  exact (sub_le_sub_right hl _).trans (G_increment hc hx hxX hX (hY.trans hYy) hy).2

theorem monoAt (hc : Controlled h) : MonoAt (flux h) 1 := by
  rintro ⟨a, b, d⟩ ⟨A, B, E⟩ ⟨_, hb, hd⟩ ⟨hA, hB, _⟩ ⟨haA, hbB, hdE⟩
  have bounds (s : ℝ) (hs : 1 * |s| ≤ 1) : max s 0 ≤ 1 ∧ max (-s) 0 ≤ 1 := by
    rw [one_mul] at hs
    exact ⟨max_le ((le_abs_self s).trans hs) zero_le_one,
      max_le ((neg_le_abs s).trans hs) zero_le_one⟩
  have right : flux h B E - flux h b d ≤ max B 0 - max b 0 :=
    G_change hc (le_max_right _ _) (max_le_max hbB le_rfl) (bounds B hB).1
      (le_max_right _ _) (max_le_max (neg_le_neg hdE) le_rfl) (bounds d hd).2
  have left : flux h a b - flux h A B ≤ max (-b) 0 - max (-B) 0 := by
    unfold flux
    rw [G_symm _ (max a 0), G_symm _ (max A 0)]
    exact G_change hc (le_max_right _ _) (max_le_max (neg_le_neg hbB) le_rfl) (bounds b hb).2
      (le_max_right _ _) (max_le_max haA le_rfl) (bounds A hA).1
  simp only [update, one_mul]
  linarith only [right, left, Peak.parts b, Peak.parts B]

theorem F0_consistent : Consistent F0 := consistent (by simp [h0])

theorem F0_monoAt : MonoAt F0 1 := monoAt h0_controlled

theorem F0_vanishes {p q : ℝ} (hp : p ≤ 0) (hq : 0 ≤ q) : F0 p q = 0 :=
  vanishes (by simp [h0]) hp hq

theorem F0_cost : Cost F0 1 := by
  intro p q hp hq
  rw [one_mul] at hp hq ⊢
  let M := max (max p 0) (max (-q) 0)
  have hM : M ≤ 1 := max_le (max_le ((le_abs_self p).trans hp) zero_le_one)
    (max_le ((neg_le_abs q).trans hq) zero_le_one)
  have hz : 0 ≤ z p q := le_min (le_min (le_max_right _ _) (le_max_right _ _)) zero_le_one
  have hzM : z p q ≤ M := (min_le_left _ _).trans
    ((min_le_left _ _).trans (le_max_left _ _))
  have he : M = max (max p (-q)) 0 := by
    unfold M
    rw [max_assoc p, max_comm 0, max_assoc (-q), max_self, max_assoc]
  change 0 ≤ M ^ 2 / 2 + h0 (z p q) ∧ M ^ 2 / 2 + h0 (z p q) ≤ _
  rw [← he]
  constructor
  · have hn := (h0_controlled le_rfl hz (hzM.trans hM)).1
    rw [show h0 0 = 0 by simp [h0]] at hn
    exact add_nonneg (div_nonneg (sq_nonneg M) (by norm_num)) hn
  · have hu := (h0_controlled hz hzM hM).1
    unfold h0 at hu ⊢
    linarith only [hu]

theorem F0_lower_iterate {P : ℤ → ℝ} (hp : Admissible 1 P) (n : ℕ) (r : ℝ) :
    (∀ j, r ≤ (T F0 1)^[n] P j) ↔ ∀ j, r ≤ P j :=
  lower_iterate zero_lt_one F0_consistent F0_monoAt F0_cost hp n r

end

end NumSpec.Primitive.Finite
