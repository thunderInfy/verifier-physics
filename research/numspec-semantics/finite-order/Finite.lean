/-! Finite order comparisons in the proposed half-CFL box. -/

namespace NumSpec.Pipeline

open Rigidity
open Text.Optimal (meaning)

variable {W lam : ℝ} {S : Set ℝ}

private theorem scale_flux (W p q : ℝ) {a : ℝ} (ha : 0 < a) :
    Grid.flux W (a*p) (a*q) = a^2 * Grid.flux W p q := by
  have scale (x : ℝ) : Sharp.P (a*x) = a * Sharp.P x := by
    rcases le_total 0 x with hx | hx
    · simp only [Sharp.P, max_eq_left hx, max_eq_left (mul_nonneg ha.le hx)]
    · simp only [Sharp.P, max_eq_right hx,
        max_eq_right (mul_nonpos_of_nonneg_of_nonpos ha.le hx), mul_zero]
  rw [Grid.flux, Grid.flux, ← mul_neg, scale, scale]
  ring

/-- Normalize the proposed box to the unit box, including the update value. -/
theorem order_scale (W : ℝ) (hl : 0 < lam) (u : Triple ℝ) :
    update (Grid.flux W) (1/2) (2*lam*u.1, 2*lam*u.2.1, 2*lam*u.2.2) =
      2*lam * update (Grid.flux W) lam u := by
  have ha : 0 < 2*lam := by positivity
  simp only [update, scale_flux W _ _ ha]
  ring

private theorem unit_coord (hl : 0 < lam) (x : ℝ) :
    |2*lam*x| ≤ 1 ↔ lam * |x| ≤ 1/2 := by
  rw [abs_mul, abs_of_pos (show 0 < 2*lam by positivity)]
  constructor <;> intro h <;> linarith only [h]

private theorem unit_box (hl : 0 < lam) (u : Triple ℝ) :
    inBox 1 1 (2*lam*u.1, 2*lam*u.2.1, 2*lam*u.2.2) ↔ inBox lam (1/2) u := by
  simp only [inBox, one_mul, unit_coord hl]

/-- Only the normalized centers are restricted to the prescribed levels. -/
theorem order_pass (hp : Grid.Pass (Grid.flux W) (1/2) S)
    (hl : 0 < lam) (u v : Triple ℝ) (hu : inBox lam (1/2) u)
    (hv : inBox lam (1/2) v) (ho : ordered u v)
    (hx : 2*lam*u.2.1 ∈ S) (hy : 2*lam*v.2.1 ∈ S) :
    update (Grid.flux W) lam u ≤ update (Grid.flux W) lam v := by
  have ha : 0 < 2*lam := by positivity
  have cmp := hp _ _ ((unit_box hl u).mpr hu) ((unit_box hl v).mpr hv)
    ⟨mul_le_mul_of_nonneg_left ho.1 ha.le, mul_le_mul_of_nonneg_left ho.2.1 ha.le,
      mul_le_mul_of_nonneg_left ho.2.2 ha.le⟩ hx hy
  rw [order_scale W hl u, order_scale W hl v] at cmp
  exact le_of_mul_le_mul_left cmp ha

/-- Raising just the center gives a strict drop at every positive ratio. -/
theorem order_drop (hw : 2 < W) (hb : W < 5/2) (hl : 0 < lam) :
    ∃ u v : Triple ℝ, inBox lam (1/2) u ∧ inBox lam (1/2) v ∧ ordered u v ∧
      update (Grid.flux W) lam v - update (Grid.flux W) lam u =
        -((W-2)^2 / (4*(2*lam))) ∧
      update (Grid.flux W) lam v < update (Grid.flux W) lam u := by
  let a := 2*lam
  let δ := W-2
  have ha : 0 < a := by unfold a; positivity
  have hd : 0 < δ := sub_pos.mpr hw
  have hd1 : δ ≤ 1 := by unfold δ; linarith only [hb]
  let u : Triple ℝ := (-1/a, (1-δ)/a, -1/a)
  let v : Triple ℝ := (-1/a, 1/a, -1/a)
  have cancel (x : ℝ) : 2*lam*(x/a) = x := mul_div_cancel₀ x ha.ne'
  have diff : update (Grid.flux W) lam v - update (Grid.flux W) lam u =
      -(δ^2 / (4*a)) := by
    apply mul_left_cancel₀ ha.ne'
    rw [mul_sub, ← order_scale W hl v, ← order_scale W hl u]
    simp only [u, v, cancel]
    rw [Grid.endpoint_step W (1/2) hd1, mul_neg, ← div_div, mul_div_cancel₀ _ ha.ne']
    unfold δ
    ring
  refine ⟨u, v, (unit_box hl u).mp ?_, (unit_box hl v).mp ?_,
    ⟨le_rfl, div_le_div_of_nonneg_right (sub_le_self 1 hd.le) ha.le, le_rfl⟩,
    diff, sub_neg.mp (diff.trans_lt (neg_neg_of_pos (by positivity)))⟩
  · simp only [u, cancel]
    norm_num [inBox, abs_of_nonneg (sub_nonneg.mpr hd1)]
    linarith only [hd]
  · simp only [v, cancel]
    norm_num [inBox]

/-- A single positive margin works at all ratios for the normalized levels. -/
theorem order_gap (hs : S.Finite) (hu : ∀ x ∈ S, |x| ≤ 1) :
    ∃ h : ℝ, 0 < h ∧ h ≤ 1 ∧
      ∀ W : ℝ, 2 < W → W < 2 + h/2 →
      ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
        inBox lam (1/2) u → inBox lam (1/2) v → ordered u v →
        2*lam*u.2.1 ∈ S → 2*lam*v.2.1 ∈ S →
        update (Grid.flux W) lam u ≤ update (Grid.flux W) lam v := by
  obtain ⟨h, hh, hh1, gap⟩ := Grid.finite_gap hs hu
  refine ⟨h, hh, hh1, ?_⟩
  intro W hw hlt lam hl
  exact order_pass (Grid.pass (by linarith only [hw]) (by norm_num) hh hh1 gap
    (by linarith only [hlt])) hl

private theorem suite_centers (tests : Finset (ℝ × Triple ℝ × Triple ℝ))
    (valid : ∀ lam u v, (lam, u, v) ∈ tests → 0 < lam ∧ inBox lam (1/2) u ∧
      inBox lam (1/2) v ∧ ordered u v) :
    ∃ S : Set ℝ, S.Finite ∧ (∀ x ∈ S, |x| ≤ 1) ∧
      ∀ lam u v, (lam, u, v) ∈ tests → 2*lam*u.2.1 ∈ S ∧ 2*lam*v.2.1 ∈ S := by
  let left : ℝ × Triple ℝ × Triple ℝ → ℝ := fun ⟨lam, u, _⟩ => 2*lam*u.2.1
  let right : ℝ × Triple ℝ × Triple ℝ → ℝ := fun ⟨lam, _, v⟩ => 2*lam*v.2.1
  refine ⟨_, (tests.finite_toSet.image left).union (tests.finite_toSet.image right), ?_,
    fun lam u v hp => ⟨Or.inl ⟨(lam,u,v), hp, rfl⟩, Or.inr ⟨(lam,u,v), hp, rfl⟩⟩⟩
  rintro x (⟨⟨lam,u,v⟩, hp, rfl⟩ | ⟨⟨lam,u,v⟩, hp, rfl⟩)
  · obtain ⟨hl, hu, _, _⟩ := valid lam u v hp
    exact (unit_coord hl _).mpr hu.2.1
  · obtain ⟨hl, _, hv, _⟩ := valid lam u v hp
    exact (unit_coord hl _).mpr hv.2.1

/-- One interval of weights passes the entire preselected suite across ratios. -/
theorem order_suite_gap (tests : Finset (ℝ × Triple ℝ × Triple ℝ))
    (valid : ∀ lam u v, (lam, u, v) ∈ tests → 0 < lam ∧ inBox lam (1/2) u ∧
      inBox lam (1/2) v ∧ ordered u v) :
    ∃ h : ℝ, 0 < h ∧ h ≤ 1 ∧
      ∀ W : ℝ, 2 < W → W < 2 + h/2 →
      ∀ lam u v, (lam, u, v) ∈ tests →
        update (Grid.flux W) lam u ≤ update (Grid.flux W) lam v := by
  obtain ⟨S, hs, hu, centers⟩ := suite_centers tests valid
  obtain ⟨h, hh, hh1, pass⟩ := order_gap hs hu
  refine ⟨h, hh, hh1, ?_⟩
  intro W hw hlt lam u v hp
  obtain ⟨hl, hbox, hbox', ho⟩ := valid lam u v hp
  obtain ⟨hx, hy⟩ := centers lam u v hp
  exact pass W hw hlt lam hl u v hbox hbox' ho hx hy

/-- Both layouts carry the same expression and certificate. The proposed half
fails on that expression at every positive ratio. -/
structure OrderFile (W : ℝ) (t : Text.Tree .expr) (d : Rays.Certificate) : Prop where
  weight : ∃ n : ℕ, W = 2 + 1 / (210 : ℝ)^n
  lower : 2 < W
  upper : W < 5/2
  flux : meaning t = Grid.flux W
  files : ∀ flag : Bool, ∃ bytes : List ℕ,
    bytes = Decode.layout flag (t.spell.map Char.toNat) ∧
    Decode.decode bytes = some (flag, t) ∧
    run bytes = .certified d (if flag then some false else none)
  center : Center.certify t.compile d = true
  radius : (d.radius : ℝ) = 1 / W
  positive : 0 < (d.radius : ℝ)
  below : (d.radius : ℝ) < 1/2
  consistent : Consistent (meaning t)
  sharp : ∀ c : ℝ, 0 < c → (UnderCFL (meaning t) c ↔ c ≤ 1 / W)
  refuted : ¬ UnderCFL (meaning t) (1/2)
  drop : ∀ lam : ℝ, 0 < lam → ∃ u v : Triple ℝ,
    inBox lam (1/2) u ∧ inBox lam (1/2) v ∧ ordered u v ∧
    update (meaning t) lam v - update (meaning t) lam u = -((W-2)^2 / (4*(2*lam))) ∧
    update (meaning t) lam v < update (meaning t) lam u

/-- Choose the file once from the normalized center levels. The ratio and
both pairs of neighbors can then vary throughout the proposed box. -/
theorem finite_order (hs : S.Finite) (hu : ∀ x ∈ S, |x| ≤ 1) :
    ∃ (W : ℝ) (t : Text.Tree .expr) (d : Rays.Certificate), OrderFile W t d ∧
      ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
        inBox lam (1/2) u → inBox lam (1/2) v → ordered u v →
        2*lam*u.2.1 ∈ S → 2*lam*v.2.1 ∈ S →
        update (meaning t) lam u ≤ update (meaning t) lam v := by
  obtain ⟨h, hh, hh1, pass⟩ := order_gap hs hu
  obtain ⟨n, hlt⟩ := order_weight_close (ε := h/2) (by positivity)
  let W := 2 + 1 / (210 : ℝ)^n
  obtain ⟨ha, hw⟩ := order_weight n
  have hb : W < 5/2 := hlt.trans_le (by linarith only [hh1])
  obtain ⟨t, d, heq, files, center, hr, hpos, hcons, hsharp⟩ := order_file ha hw
  have hf : meaning t = Grid.flux W := heq
  have half : 1 / W < 1/2 := one_div_lt_one_div_of_lt (by norm_num) hw
  refine ⟨W, t, d, ⟨⟨n, rfl⟩, hw, hb, hf, files, center, hr, hpos, ?_, hcons, hsharp,
    ?_, ?_⟩, ?_⟩
  · rw [hr]
    exact half
  · exact fun hp => half.not_ge ((hsharp (1/2) (by norm_num)).mp hp)
  · rw [hf]
    exact fun _ hl => order_drop hw hb hl
  · rw [hf]
    exact pass W hw hlt

/-- The tests may each use a different positive ratio. One checked file
passes all of them while its half proposal is false. -/
theorem finite_suite (tests : Finset (ℝ × Triple ℝ × Triple ℝ))
    (valid : ∀ lam u v, (lam, u, v) ∈ tests → 0 < lam ∧ inBox lam (1/2) u ∧
      inBox lam (1/2) v ∧ ordered u v) :
    ∃ (W : ℝ) (t : Text.Tree .expr) (d : Rays.Certificate), OrderFile W t d ∧
      ∀ lam u v, (lam, u, v) ∈ tests →
        update (meaning t) lam u ≤ update (meaning t) lam v := by
  obtain ⟨S, hs, hu, centers⟩ := suite_centers tests valid
  obtain ⟨W, t, d, file, pass⟩ := finite_order hs hu
  refine ⟨W, t, d, file, ?_⟩
  intro lam u v hp
  obtain ⟨hl, hbox, hbox', ho⟩ := valid lam u v hp
  obtain ⟨hx, hy⟩ := centers lam u v hp
  exact pass lam hl u v hbox hbox' ho hx hy

end NumSpec.Pipeline
