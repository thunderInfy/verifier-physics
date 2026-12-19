/-! Consistent CFL-one Burgers fluxes on the shock quadrant. -/

namespace NumSpec.Shock

open Rigidity Envelope

noncomputable section

def quadrant (F : ℝ → ℝ → ℝ) (x y : ℝ) : ℝ := F x (-y)

def liftFlux (G : ℝ → ℝ → ℝ) (p q : ℝ) : ℝ := G (max p 0) (max (-q) 0)

variable {F G : ℝ → ℝ → ℝ} {θ : ℝ}

/-- Both slot estimates already follow from update monotonicity alone. -/
theorem slots (h : UnderCFL F 1) : Slots (quadrant F) := by
  intro a b y ha hab hy
  have hb := ha.trans hab
  rcases (hb.trans (le_max_left b y)).eq_or_lt with hzero | hR
  · have heq := le_antisymm hab (((le_max_left b y).trans hzero.ge).trans ha)
    simp [heq]
  have ba : |a| ≤ max b y := (abs_of_nonneg ha).le.trans (hab.trans (le_max_left _ _))
  have bb : |b| ≤ max b y := (abs_of_nonneg hb).le.trans (le_max_left _ _)
  have by' : |y| ≤ max b y := (abs_of_nonneg hy).le.trans (le_max_right _ _)
  have bn : |-y| ≤ max b y := by rwa [abs_neg]
  have pos := h.center zero_lt_one hR by' bn ba bb hab
  have neg := h.center zero_lt_one hR by' bn (show |-b| ≤ max b y by rwa [abs_neg])
    (show |-a| ≤ max b y by rwa [abs_neg]) (neg_le_neg hab)
  unfold quadrant
  refine ⟨⟨sub_nonneg.mpr (h.left_mono zero_lt_one (-y) hab), ?_⟩,
    ⟨sub_nonneg.mpr (h.right_anti zero_lt_one y (neg_le_neg hab)), ?_⟩⟩
  · linarith only [pos, h.right_anti zero_lt_one y hab]
  · have other : F (-b) (-y) ≤ F (-a) (-y) := h.left_mono zero_lt_one (-y) (neg_le_neg hab)
    linarith only [neg, other]

theorem axes (hf : Consistent F) (h : UnderCFL F 1) : Axes (quadrant F) := by
  obtain ⟨pos, neg, _⟩ := h.rigidity hf
  intro t ht
  simp only [quadrant, neg_zero, pos t 0 ht le_rfl, neg 0 (-t) le_rfl (neg_nonpos.mpr ht),
    neg_sq, and_self]

theorem exterior (hf : Consistent F) (h : UnderCFL F 1) (p q : ℝ) :
    F p q = quadrant F (max p 0) (max (-q) 0) := by
  obtain ⟨pos, neg, mixed⟩ := h.rigidity hf
  unfold quadrant
  rcases le_total 0 p with hp | hp <;> rcases le_total 0 q with hq | hq
  · rw [max_eq_left hp, max_eq_right (neg_nonpos.mpr hq), neg_zero,
      pos p q hp hq, pos p 0 hp le_rfl]
  · rw [max_eq_left hp, max_eq_left (neg_nonneg.mpr hq), neg_neg]
  · rw [max_eq_right hp, max_eq_right (neg_nonpos.mpr hq), neg_zero,
      mixed p q hp hq, hf.zero]
  · rw [max_eq_right hp, max_eq_left (neg_nonneg.mpr hq), neg_neg,
      neg p q hp hq, neg 0 q le_rfl hq]

theorem lift_consistent (ha : Axes G) : Consistent (liftFlux G) := by
  intro p
  unfold liftFlux
  rcases le_total 0 p with hp | hp
  · rw [max_eq_left hp, max_eq_right (neg_nonpos.mpr hp), (ha hp).1]
  · have hn := neg_nonneg.mpr hp
    rw [max_eq_right hp, max_eq_left hn, (ha hn).2, neg_sq]

private theorem parts (x : ℝ) : max x 0 - max (-x) 0 = x := by
  rcases le_total 0 x with h | h
  · rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h), sub_zero]
  · rw [max_eq_right h, max_eq_left (neg_nonneg.mpr h), zero_sub, neg_neg]

/-- Slot bounds suffice even if the axes have not been normalized. -/
theorem lift_underCFL (hs : Slots G) : UnderCFL (liftFlux G) 1 := by
  rintro lam hl ⟨a, b, d⟩ ⟨a', b', d'⟩ hu hv ho
  simp only [inBox, ← le_div_iff₀' hl, ordered] at hu hv ho
  obtain ⟨ha, hb, hd⟩ := ho
  let R := 1 / lam
  have clip {x : ℝ} (hx : |x| ≤ R) : max x 0 ≤ R :=
    max_le ((le_abs_self x).trans hx) ((abs_nonneg x).trans hx)
  -- Move the outer states at the new center.
  have left := (hs (le_max_right _ 0) (max_le_max ha le_rfl) (le_max_right (-b') 0)).1.1
  have right := (hs (le_max_right _ 0) (max_le_max (neg_le_neg hd) le_rfl)
    (le_max_right b' 0)).2.1
  -- Each center change uses its own slot and the same box radius.
  have pos := max_le_max hb (le_refl (0 : ℝ))
  have neg := max_le_max (neg_le_neg hb) (le_refl (0 : ℝ))
  have out := (hs (le_max_right _ 0) pos (le_max_right (-d) 0)).1.2.trans
    (mul_le_mul_of_nonneg_right
      (max_le (clip hv.2.1) (clip (by rw [abs_neg]; exact hu.2.2 : |-d| ≤ R))) (sub_nonneg.mpr pos))
  have inc := (hs (le_max_right _ 0) neg (le_max_right a 0)).2.2.trans
    (mul_le_mul_of_nonneg_right
      (max_le (clip (by rw [abs_neg]; exact hu.2.1 : |-b| ≤ R)) (clip hu.1))
      (sub_nonneg.mpr neg))
  have loss : (liftFlux G b' d' - liftFlux G a' b') - (liftFlux G b d - liftFlux G a b) ≤
      R * (b' - b) := by
    unfold liftFlux
    linarith only [left, right, out, inc, congrArg (fun t => R * t) (parts b),
      congrArg (fun t => R * t) (parts b')]
  have step := mul_le_mul_of_nonneg_left loss hl.le
  rw [← mul_assoc, show lam * R = 1 from mul_div_cancel₀ _ hl.ne'] at step
  simp only [update]
  linarith only [step]

theorem lift (ha : Axes G) (hs : Slots G) :
    Consistent (liftFlux G) ∧ UnderCFL (liftFlux G) 1 :=
  ⟨lift_consistent ha, lift_underCFL hs⟩

/-- Exact characterization for arbitrary real two-state fluxes. -/
theorem characterize :
    Consistent F ∧ UnderCFL F 1 ↔
      (∀ p q, F p q = quadrant F (max p 0) (max (-q) 0)) ∧
      Axes (quadrant F) ∧ Slots (quadrant F) := by
  constructor
  · rintro ⟨hf, h⟩
    exact ⟨exterior hf h, axes hf h, slots h⟩
  · rintro ⟨he, ha, hs⟩
    have eq : F = liftFlux (quadrant F) := funext fun p => funext (he p)
    rw [eq]
    exact lift ha hs

/-- A diagonal estimate derived from the two slots, without prescribing the diagonal. -/
theorem diagonal_upper (ha : Axes G) (hs : Slots G) {t : ℝ} (ht : 0 ≤ t) :
    G t t ≤ t ^ 2 := by
  have step := Rigidity.quadratic_increment (g := fun x => G x x - x ^ 2) (K := 1) ht
    (fun a b h₀ hab _ => by
      have left := (hs h₀ hab h₀).1.2
      have right := (hs h₀ hab (h₀.trans hab)).2.2
      rw [max_eq_left hab] at left
      rw [max_self] at right
      linarith only [left, right])
  simpa [(ha le_rfl).1, sub_nonpos] using step

private theorem ordered_upper (ha : Axes G) (hs : Slots G) {m M : ℝ}
    (hm : 0 ≤ m) (hmM : m ≤ M) : G M m ≤ (M ^ 2 + m ^ 2) / 2 := by
  have step := Rigidity.quadratic_increment (g := fun x => G x m - x ^ 2 / 2)
    (K := 1 / 2) hmM (fun a b hma hab _ => by
      have cost := (hs (hm.trans hma) hab hm).1.2
      rw [max_eq_left (hma.trans hab)] at cost
      linarith only [cost])
  linarith only [step, diagonal_upper ha hs hm]

theorem quadrant_bounds (ha : Axes G) (hs : Slots G) {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) :
    max x y ^ 2 / 2 ≤ G x y ∧ G x y ≤ (x ^ 2 + y ^ 2) / 2 := by
  refine ⟨axis_bound hs ha hx hy, ?_⟩
  rcases le_total y x with h | h
  · exact ordered_upper ha hs hy h
  rw [add_comm]
  exact ordered_upper (G := fun a b => G b a) (fun _ ht => (ha ht).symm)
    (fun _ _ _ hu huv hv => (hs hu huv hv).symm) hx h

/-- Godunov and Engquist–Osher bounds on the full plane. -/
theorem bounds (hf : Consistent F) (h : UnderCFL F 1) (p q : ℝ) :
    max (max p 0) (max (-q) 0) ^ 2 / 2 ≤ F p q ∧
    F p q ≤ (max p 0 ^ 2 + max (-q) 0 ^ 2) / 2 := by
  rw [exterior hf h p q]
  exact quadrant_bounds (axes hf h) (slots h) (le_max_right _ _) (le_max_right _ _)

/-- The prescribed shock diagonal concerns F t (-t), distinct from consistency at F t t. -/
structure WithDiagonal (θ : ℝ) (F : ℝ → ℝ → ℝ) : Prop where
  consistent : Consistent F
  cfl : UnderCFL F 1
  diagonal : Diagonal θ (quadrant F)

theorem lift_diagonal (h : Admissible θ G) : WithDiagonal θ (liftFlux G) := by
  refine ⟨lift_consistent h.axes, lift_underCFL h.slots, ?_⟩
  intro t ht
  rw [quadrant, liftFlux, neg_neg, max_eq_left ht, h.diagonal ht]

theorem WithDiagonal.bounds (h : WithDiagonal θ F) (p q : ℝ) :
    liftFlux (L θ) p q ≤ F p q ∧ F p q ≤ liftFlux (U θ) p q := by
  rw [exterior h.consistent h.cfl p q]
  exact Envelope.bounds (G := quadrant F) (θ := θ)
    ⟨slots h.cfl, axes h.consistent h.cfl, h.diagonal⟩
    (le_max_right _ _) (le_max_right _ _)

/-- These two fluxes realize the bounds everywhere with one fixed diagonal. -/
theorem endpoints (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) :
    WithDiagonal θ (liftFlux (L θ)) ∧ WithDiagonal θ (liftFlux (U θ)) :=
  ⟨lift_diagonal (L_admissible h₀ h₁), lift_diagonal (U_admissible h₀ h₁)⟩

theorem extrema (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) (p q : ℝ) :
    let values := {v | ∃ F, WithDiagonal θ F ∧ F p q = v}
    IsLeast values (liftFlux (L θ) p q) ∧ IsGreatest values (liftFlux (U θ) p q) := by
  obtain ⟨hl, hu⟩ := endpoints h₀ h₁
  refine ⟨⟨⟨_, hl, rfl⟩, ?_⟩, ⟨⟨_, hu, rfl⟩, ?_⟩⟩
  · rintro _ ⟨F, h, rfl⟩
    exact (h.bounds p q).1
  · rintro _ ⟨F, h, rfl⟩
    exact (h.bounds p q).2

/-- Each value in the interval is achieved by a global flux. The mixing weight
may depend on the point and the requested value. -/
theorem attainable_iff (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) (p q v : ℝ) :
    (∃ F, WithDiagonal θ F ∧ F p q = v) ↔
      v ∈ Set.Icc (liftFlux (L θ) p q) (liftFlux (U θ) p q) := by
  constructor
  · rintro ⟨F, h, rfl⟩
    exact h.bounds p q
  rintro ⟨hl, hu⟩
  rcases hl.eq_or_lt with he | hlt
  · exact ⟨_, (endpoints h₀ h₁).1, he⟩
  let l := liftFlux (L θ) p q
  let u := liftFlux (U θ) p q
  let r := (v - l) / (u - l)
  have hd : 0 < u - l := sub_pos.mpr (hlt.trans_le hu)
  have hr : 0 ≤ r := div_nonneg (sub_nonneg.mpr hl) hd.le
  have hr' : r ≤ 1 := (div_le_iff₀ hd).mpr (by rw [one_mul]; exact sub_le_sub hu le_rfl)
  have mix := (L_admissible h₀ h₁).mix (U_admissible h₀ h₁) hr hr'
  refine ⟨_, lift_diagonal mix, ?_⟩
  change (1 - r) * l + r * u = v
  have eq : r * (u - l) = v - l := div_mul_cancel₀ _ hd.ne'
  linarith only [eq]

theorem gap (h₀ : 0 < θ) (h₁ : θ ≤ 1) :
    liftFlux (L θ) 2 (-1) < liftFlux (U θ) 2 (-1) := by
  obtain ⟨hl, hu⟩ := Envelope.gap h₁
  rw [liftFlux, liftFlux, neg_neg, max_eq_left (by norm_num : (0 : ℝ) ≤ 2),
    max_eq_left zero_le_one, hl, hu]
  linarith only [h₀]

end

end NumSpec.Shock
