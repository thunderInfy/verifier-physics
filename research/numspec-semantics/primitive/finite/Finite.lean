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

theorem h0_zero : h0 0 = 0 := by simp [h0]

theorem h0_controlled : Controlled h0 := by
  intro a b ha hab hb
  unfold h0
  have h := sub_nonneg.mpr hab
  constructor
  · linarith only [mul_nonneg h (show 0 ≤ 2 - (b + a) by linarith)]
  · linarith only [mul_nonneg h (add_nonneg (ha.trans hab) ha)]

theorem z_bounds (p q : ℝ) : 0 ≤ z p q ∧ z p q ≤ 1 :=
  ⟨le_min (le_min (le_max_right _ _) (le_max_right _ _)) zero_le_one, min_le_right _ _⟩

theorem h0_nonneg (p q : ℝ) : 0 ≤ h0 (z p q) := by
  obtain ⟨hz, h1⟩ := z_bounds p q
  exact h0_zero.symm.le.trans (h0_controlled le_rfl hz h1).1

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

theorem F0_consistent : Consistent F0 := consistent h0_zero

theorem F0_monoAt : MonoAt F0 1 := monoAt h0_controlled

theorem F0_vanishes {p q : ℝ} (hp : p ≤ 0) (hq : 0 ≤ q) : F0 p q = 0 :=
  vanishes h0_zero hp hq

theorem F0_cost : Cost F0 1 := by
  intro p q hp hq
  rw [one_mul] at hp hq ⊢
  let M := max (max p 0) (max (-q) 0)
  have hM : M ≤ 1 := max_le (max_le ((le_abs_self p).trans hp) zero_le_one)
    (max_le ((neg_le_abs q).trans hq) zero_le_one)
  have hzM : z p q ≤ M := (min_le_left _ _).trans
    ((min_le_left _ _).trans (le_max_left _ _))
  have he : M = max (max p (-q)) 0 := by
    unfold M
    rw [max_assoc p, max_comm 0, max_assoc (-q), max_self, max_assoc]
  change 0 ≤ M ^ 2 / 2 + h0 (z p q) ∧ M ^ 2 / 2 + h0 (z p q) ≤ _
  rw [← he]
  constructor
  · exact add_nonneg (div_nonneg (sq_nonneg M) (by norm_num)) (h0_nonneg p q)
  · have hu := (h0_controlled (z_bounds p q).1 hzM hM).1
    unfold h0 at hu ⊢
    linarith only [hu]

theorem F0_lower_iterate {P : ℤ → ℝ} (hp : Admissible 1 P) (n : ℕ) (r : ℝ) :
    (∀ j, r ≤ (T F0 1)^[n] P j) ↔ ∀ j, r ≤ P j :=
  lower_iterate zero_lt_one F0_consistent F0_monoAt F0_cost hp n r

/-! Localize the change in the clipped minimum, even for queries outside the box. -/

theorem cutoff (samples : List (ℝ × ℝ)) {ε : ℝ} (hε : 0 < ε) :
    ∃ δ : ℝ, 0 < δ ∧ δ < 1 ∧ δ < ε ∧
      ∀ s ∈ samples, 0 < z s.1 s.2 → δ < z s.1 s.2 := by
  induction samples generalizing ε with
  | nil =>
    have hp := lt_min zero_lt_one hε
    obtain ⟨h1, h2⟩ := lt_min_iff.mp (half_lt_self hp)
    exact ⟨_, half_pos hp, h1, h2, by simp⟩
  | cons s ss ih =>
    by_cases hs : 0 < z s.1 s.2
    · obtain ⟨δ, hδ, h1, hmin, hall⟩ := ih (lt_min hε hs)
      obtain ⟨he, hz⟩ := lt_min_iff.mp hmin
      refine ⟨δ, hδ, h1, he, List.forall_mem_cons.mpr ⟨?_, hall⟩⟩
      exact fun _ => hz
    · obtain ⟨δ, hδ, h1, he, hall⟩ := ih hε
      refine ⟨δ, hδ, h1, he, List.forall_mem_cons.mpr ⟨?_, hall⟩⟩
      exact fun hr => (hs hr).elim

theorem bump_zero (δ : ℝ) : bump δ 0 = 0 := by
  rw [bump, h0_zero, max_eq_left (min_le_left _ _)]

variable {δ : ℝ}

theorem agrees (hd : 0 < δ) (p q : ℝ) (hs : 0 < z p q → δ < z p q) :
    flux (bump δ) p q = F0 p q := by
  unfold F0 flux G
  congr 1
  change bump δ (z p q) = h0 (z p q)
  rcases (z_bounds p q).1.eq_or_lt with hz | hz
  · rw [← hz, bump_zero, h0_zero]
  · have hh := (h0_controlled hd.le (hs hz).le (z_bounds p q).2).1
    exact max_eq_left ((min_le_right _ _).trans hh)

theorem uniform_bound (hd : 0 < δ) (p q : ℝ) :
    |flux (bump δ) p q - F0 p q| ≤ δ := by
  unfold F0 flux G
  rw [add_sub_add_left_eq_sub]
  change |bump δ (z p q) - h0 (z p q)| ≤ δ
  unfold bump
  rw [abs_of_nonneg (sub_nonneg.mpr (le_max_left _ _)), sub_le_iff_le_add]
  refine max_le (le_add_of_nonneg_left hd.le) ((min_le_right _ _).trans ?_)
  exact (sub_le_self δ (div_nonneg (sq_nonneg δ) (by norm_num))).trans
    (le_add_of_nonneg_right (h0_nonneg p q))

/-- The changed flux loses zero at the center of a strictly interior peak. -/
def LosesPeak (F : ℝ → ℝ → ℝ) : Prop :=
  ∃ t : ℝ, 0 < t ∧ t < 1 ∧ Admissible 1 (Peak.peak t) ∧
    (∀ j, 1 * |D (Peak.peak t) j| < 1) ∧ (∀ j, 0 ≤ Peak.peak t j) ∧
    T F 1 (Peak.peak t) 0 = -(t ^ 2) / 2 ∧ T F 1 (Peak.peak t) 0 < 0 ∧
    ¬ ∀ j, 0 ≤ T F 1 (Peak.peak t) j

theorem shock (hd : 0 < δ) (h1 : δ < 1) :
    let t := δ / 2
    flux (bump δ) t (-t) = t + t ^ 2 / 2 := by
  have ht := half_pos hd
  have hb := (half_lt_self hd).trans h1
  have hh : δ / 2 ≤ h0 δ := by
    unfold h0
    linarith only [mul_nonneg hd.le (sub_nonneg.mpr h1.le)]
  have hs : h0 (δ / 2) ≤ δ / 2 :=
    sub_le_self _ (div_nonneg (sq_nonneg _) (by norm_num))
  simp only [flux, G, neg_neg, max_eq_left ht.le, max_self, min_self, min_eq_left hb.le,
    bump, min_eq_left hh, max_eq_right hs, add_comm]

theorem loses_peak (hd : 0 < δ) (h1 : δ < 1) : LosesPeak (flux (bump δ)) := by
  let t := δ / 2
  have ht : 0 < t := half_pos hd
  have hb : t < 1 := (half_lt_self hd).trans h1
  have hi (j : ℤ) : 1 * |D (Peak.peak t) j| < 1 := by
    rw [one_mul]
    exact (Peak.peak_slopes ht j).trans_lt hb
  have he : T (flux (bump δ)) 1 (Peak.peak t) 0 = -(t ^ 2) / 2 := by
    have hs : flux (bump δ) t (-t) = t + t ^ 2 / 2 := shock hd h1
    simp [T, D, Peak.peak, hs]
    ring
  have hn := he.trans_lt (div_neg_of_neg_of_pos (neg_neg_of_pos (pow_pos ht 2)) (by norm_num))
  exact ⟨t, ht, hb, fun j => (hi j).le, hi, Peak.peak_lower ht, he, hn, fun h => hn.not_ge (h 0)⟩

theorem LosesPeak.not_cost {F : ℝ → ℝ → ℝ} (hl : LosesPeak F) : ¬ Cost F 1 := by
  obtain ⟨_, _, _, hp, _, h0p, _, _, hlost⟩ := hl
  exact fun hk => hlost ((lower_step hk hp 0).mpr h0p)

/-- The reference flux is fixed before the real queries and the tolerance are chosen. -/
theorem finite_samples (samples : List (ℝ × ℝ)) {ε : ℝ} (hε : 0 < ε) :
    ∃ F : ℝ → ℝ → ℝ, (∀ s ∈ samples, F s.1 s.2 = F0 s.1 s.2) ∧
      (∃ η < ε, ∀ p q, |F p q - F0 p q| ≤ η) ∧ Consistent F ∧ MonoAt F 1 ∧
      (∀ p q, p ≤ 0 → 0 ≤ q → F p q = 0) ∧ ¬ Cost F 1 ∧ LosesPeak F := by
  obtain ⟨δ, hd, h1, he, hall⟩ := cutoff samples hε
  have hl := loses_peak hd h1
  exact ⟨flux (bump δ), fun s hs => agrees hd _ _ (hall s hs),
    ⟨δ, he, uniform_bound hd⟩, consistent (bump_zero δ),
    monoAt (bump_controlled δ), fun _ _ => vanishes (bump_zero δ), hl.not_cost, hl⟩

/-- Sampling four pairs per height fixes the entire updated primitive on each test. -/
theorem finite_peaks (heights : List ℝ) {ε : ℝ} (hε : 0 < ε) :
    ∃ F : ℝ → ℝ → ℝ, (∀ t ∈ heights, T F 1 (Peak.peak t) = T F0 1 (Peak.peak t)) ∧
      (∃ η < ε, ∀ p q, |F p q - F0 p q| ≤ η) ∧ Consistent F ∧ MonoAt F 1 ∧
      (∀ p q, p ≤ 0 → 0 ≤ q → F p q = 0) ∧ ¬ Cost F 1 ∧ LosesPeak F := by
  let pairs (t : ℝ) : List (ℝ × ℝ) := [(0, 0), (0, t), (t, -t), (-t, 0)]
  obtain ⟨F, hf, rest⟩ := finite_samples (heights.flatMap pairs) hε
  refine ⟨F, ?_, rest⟩
  intro t ht
  funext j
  have hm : (D (Peak.peak t) j, D (Peak.peak t) (j + 1)) ∈ pairs t := by
    by_cases h : j = 0
    · subst j
      norm_num [pairs, D, Peak.peak]
    by_cases hl : j = -1
    · subst j
      norm_num [pairs, D, Peak.peak]
    by_cases hr : j = 1
    · subst j
      norm_num [pairs, D, Peak.peak]
    have hl' : j + 1 ≠ 0 := by omega
    have hr' : j - 1 ≠ 0 := by omega
    simp [pairs, D, Peak.peak, h, hl', hr']
  have he := hf _ (List.mem_flatMap.mpr ⟨t, ht, hm⟩)
  simp only [T, he]

end

end NumSpec.Primitive.Finite
