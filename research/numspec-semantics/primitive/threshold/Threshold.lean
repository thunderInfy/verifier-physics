/-! Sharp comparison boxes for the clipped Locality perturbation. -/

namespace NumSpec.Primitive.Threshold

open Locality Set

noncomputable section

def shift (R K : ℝ) : ℝ := (K / (2 * R)) ^ 2 / (4 * R)

def gap (F : ℝ → ℝ → ℝ) (R δ s : ℝ) : ℝ :=
  s ^ 2 / 2 + R * (s - δ) - F s (-s)

/-- Under the hypotheses of root_spec this set is a singleton. -/
def root (F : ℝ → ℝ → ℝ) (R K : ℝ) : ℝ :=
  sSup {s | s ∈ Icc (shift R K) (K / (2 * R)) ∧ gap F R (shift R K) s = 0}

variable {F : ℝ → ℝ → ℝ} {R K t δ s lam μ c : ℝ}

private theorem parameters (hr : 0 < R) (hk : 0 < K) (hcap : K < R ^ 2) :
    let t := K / (2 * R)
    let δ := shift R K
    0 < δ ∧ 2 * δ < t ∧ t < R / 2 ∧ 2 * R * t = K := by
  intro t δ
  have ht : 0 < t := div_pos hk (mul_pos two_pos hr)
  have hb : t < R / 2 := (div_lt_iff₀ (mul_pos two_pos hr)).mpr (by linarith only [hcap])
  have he : R * δ = t ^ 2 / 4 := by
    change R * (t ^ 2 / (4 * R)) = _
    field_simp
  refine ⟨div_pos (pow_pos ht 2) (mul_pos (by norm_num) hr), ?_, hb,
    mul_div_cancel₀ _ (mul_pos two_pos hr).ne'⟩
  apply lt_of_mul_lt_mul_left _ hr.le
  linarith only [he, mul_lt_mul_of_pos_right hb ht, sq_nonneg t]

private theorem growth (hc : Rigidity.UnderCFL F 1) (hd : 0 < δ) (hb : t < R / 2) :
    StrictMonoOn (gap F R δ) (Icc δ t) ∧ ContinuousOn (gap F R δ) (Icc δ t) := by
  have inc {a b : ℝ} (ha : δ ≤ a) (hab : a ≤ b) (ht : b ≤ t) :
      gap F R δ b - gap F R δ a ∈ Icc ((R - 2 * t) * (b - a)) ((R + t) * (b - a)) := by
    have hn := hd.le.trans ha
    have left := (Shock.slots hc hn hab hn).1
    have right := (Shock.slots hc hn hab (hn.trans hab)).2
    rw [max_eq_left hab] at left
    rw [max_self] at right
    unfold Shock.quadrant at left right
    have dh := sub_nonneg.mpr hab
    unfold gap
    constructor
    · linarith only [left.2, right.2, pow_le_pow_left₀ hn hab 2,
        mul_le_mul_of_nonneg_right ht dh]
    · linarith only [left.1, right.1, mul_le_mul_of_nonneg_right ht dh, sq_nonneg (b - a)]
  have hrt : 0 < R - 2 * t := by linarith only [hb]
  have mono : StrictMonoOn (gap F R δ) (Icc δ t) := by
    intro a ha b hbt hab
    exact sub_pos.mp ((mul_pos hrt (sub_pos.mpr hab)).trans_le (inc ha.1 hab.le hbt.2).1)
  refine ⟨mono, Metric.continuousOn_iff.mpr ?_⟩
  intro a ha ε he
  have hp : 0 < R + t := by linarith only [hrt, hd, ha.1, ha.2]
  refine ⟨ε / (R + t), div_pos he hp, ?_⟩
  intro b hbt hab
  rw [Real.dist_eq, lt_div_iff₀' hp] at hab
  rw [Real.dist_eq]
  apply lt_of_le_of_lt _ hab
  rcases le_total a b with h | h
  · rw [abs_of_nonneg (sub_nonneg.mpr (mono.monotoneOn ha hbt h)),
      abs_of_nonneg (sub_nonneg.mpr h)]
    exact (inc ha.1 h hbt.2).2
  · rw [abs_sub_comm, abs_sub_comm b, abs_of_nonneg (sub_nonneg.mpr (mono.monotoneOn hbt ha h)),
      abs_of_nonneg (sub_nonneg.mpr h)]
    exact (inc hbt.1 h ha.2).2

/-- The unique zero on the full segment lies strictly before twice the shift. -/
theorem root_spec (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 < R) (hk : 0 < K) (hcap : K < R ^ 2) :
    let δ := shift R K
    let t := K / (2 * R)
    let s := root F R K
    s ∈ Ico δ (2 * δ) ∧ s ∈ Icc δ t ∧ gap F R δ s = 0 ∧
      ∀ x ∈ Icc δ t, gap F R δ x = 0 → x = s := by
  intro δ t s
  obtain ⟨hd, hdt, hb, _⟩ := parameters hr hk hcap
  have hd2 : δ ≤ 2 * δ := by linarith only [hd]
  obtain ⟨mono, cont⟩ := growth hc hd hb
  have lo : gap F R δ δ ≤ 0 := by
    have h := (Shock.quadrant_bounds (Shock.axes hf hc) (Shock.slots hc) hd.le hd.le).1
    rw [max_self] at h
    simpa [gap, sub_nonpos, Shock.quadrant] using h
  have hi : 0 < gap F R δ (2 * δ) := by
    have h : F (2 * δ) (-(2 * δ)) ≤ (2 * δ) ^ 2 :=
      Shock.diagonal_upper (Shock.axes hf hc) (Shock.slots hc) (hd.le.trans hd2)
    have hδ : 2 * δ < R := hdt.trans (hb.trans (half_lt_self hr))
    unfold gap
    linarith only [h, mul_lt_mul_of_pos_right hδ hd]
  obtain ⟨z, hz, hz0⟩ := intermediate_value_Icc hd2
    (cont.mono (Icc_subset_Icc le_rfl hdt.le)) (show (0 : ℝ) ∈ Icc _ _ from ⟨lo, hi.le⟩)
  have hzt : z ∈ Icc δ t := ⟨hz.1, hz.2.trans hdt.le⟩
  have unique (x : ℝ) (hx : x ∈ Icc δ t) (hx0 : gap F R δ x = 0) : x = z :=
    mono.injOn hx hzt (hx0.trans hz0.symm)
  have eq : {x | x ∈ Icc δ t ∧ gap F R δ x = 0} = {z} := by
    ext x
    exact ⟨fun h => unique x h.1 h.2, fun (h : x = z) => h.symm ▸ ⟨hzt, hz0⟩⟩
  have hs : s = z := by
    change sSup {x | x ∈ Icc δ t ∧ gap F R δ x = 0} = z
    rw [eq, csSup_singleton]
  rw [hs]
  exact ⟨⟨hz.1, hz.2.lt_of_ne (fun e => hi.ne (e ▸ hz0).symm)⟩, hzt, hz0, unique⟩

/-- Move only the smaller slot up to the diagonal. -/
private theorem below (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 < R) (hd : 0 < δ) (hb : t < R / 2)
    (hs : s ∈ Icc δ t) (hz : gap F R δ s = 0)
    {p q : ℝ} (hp : |p| ≤ s) (hq : |q| ≤ s) : perturb F R δ K p q = F p q := by
  let x := max p 0
  let y := max (-q) 0
  have hx : 0 ≤ x := le_max_right _ _
  have hy : 0 ≤ y := le_max_right _ _
  have hm : max x y ≤ s :=
    max_le (max_le ((le_abs_self _).trans hp) ((abs_nonneg _).trans hp))
      (max_le ((neg_le_abs _).trans hq) ((abs_nonneg _).trans hq))
  rcases le_total (max x y) δ with h | h
  · exact unchanged hf hc hr.le (.inl ((min_le_left x y).trans ((le_max_left _ _).trans h)))
  have diag := (growth hc hd hb).1.monotoneOn ⟨h, hm.trans hs.2⟩ hs hm
  rw [hz] at diag
  have cost : Shock.quadrant F (max x y) (max x y) - Shock.quadrant F x y ≤
      max x y * (max x y - min x y) := by
    rcases le_total x y with hxy | hxy
    · simpa only [max_eq_right hxy, min_eq_left hxy, max_self] using
        (Shock.slots hc hx hxy hy).1.2
    · simpa only [max_eq_left hxy, min_eq_right hxy, max_self] using
        (Shock.slots hc hy hxy hx).2.2
  have hR := (hm.trans hs.2).trans (hb.trans (half_lt_self hr)).le
  have bound := cost.trans (mul_le_mul_of_nonneg_right hR (sub_nonneg.mpr min_le_max))
  apply max_eq_left
  apply min_le_of_left_le
  rw [Shock.exterior hf hc p q]
  change max x y ^ 2 / 2 + R * min x y - R * δ ≤ Shock.quadrant F x y
  unfold gap at diag
  unfold Shock.quadrant at bound ⊢
  linarith only [diag, bound]

/-- A segment in the first slot where the perturbation has slope exactly R. -/
private theorem active (hc : Rigidity.UnderCFL F 1)
    (hr : 0 < R) (hd : 0 < δ) (hb : t < R / 2) (he : 2 * R * t = K)
    {u : ℝ} (hu : δ < u) (ht : u ≤ t) (hg : 0 < gap F R δ u) :
    ∃ a, 0 ≤ a ∧ a < u ∧
      perturb F R δ K u (-u) - perturb F R δ K a (-u) = R * (u - a) := by
  let h := min (u - δ) (gap F R δ u / R)
  have hh : 0 < h := lt_min (sub_pos.mpr hu) (div_pos hg hr)
  have ha : 0 ≤ u - h := by linarith only [hd, show h ≤ u - δ from min_le_left _ _]
  have hcost : h * R ≤ gap F R δ u := (le_div_iff₀ hr).mp (min_le_right _ _)
  have hcap : u ^ 2 / 2 + R * u - R * δ ≤ K := by
    have hp := hd.trans hu
    linarith only [mul_lt_mul_of_pos_right (ht.trans_lt hb) hp,
      mul_le_mul_of_nonneg_left ht hr.le, he, mul_pos hr hd, sq_nonneg u]
  have eq (x : ℝ) (hx : u - h ≤ x) (hxu : x ≤ u) :
      perturb F R δ K x (-u) = u ^ 2 / 2 + R * x - R * δ := by
    have hfx : F x (-u) ≤ F u (-u) := hc.left_mono zero_lt_one _ hxu
    simp only [perturb, Peak.G, neg_neg, max_eq_left (ha.trans hx), max_eq_left (hd.trans hu).le,
      max_eq_right hxu, min_eq_left hxu]
    rw [min_eq_left (by linarith only [hcap, mul_le_mul_of_nonneg_left hxu hr.le])]
    apply max_eq_right
    unfold gap at hcost
    linarith only [hfx, hcost, mul_le_mul_of_nonneg_left hx hr.le]
  have hlt := sub_lt_self u hh
  refine ⟨u - h, ha, hlt, ?_⟩
  rw [eq u hlt.le le_rfl, eq _ le_rfl hlt.le]
  ring

variable (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hl : 0 < lam) (hk : 0 < K) (hcap : K < (1 / lam) ^ 2)
include hf hc hl hk hcap

/-- Exact monotonicity region at a fixed positive step ratio. -/
theorem box_iff (hμ : 0 < μ) (h0 : 0 ≤ c) :
    let R := 1 / lam
    let H := perturb F R (shift R K) K
    (∀ u v : Triple ℝ, inBox μ c u → inBox μ c v → ordered u v →
      update H μ u ≤ update H μ v) ↔
    c ≤ 1 ∧ (μ ≤ lam ∨ c ≤ μ * root F R K) := by
  intro R H
  let t := K / (2 * R)
  let δ := shift R K
  let s := root F R K
  have hr : 0 < R := one_div_pos.mpr hl
  obtain ⟨hd, hdt, hb, he⟩ := parameters hr hk hcap
  obtain ⟨loc, hs, hz, _⟩ := root_spec hf hc hr hk hcap
  constructor
  · intro mono
    -- With zero left state, only the outgoing interface changes.
    have step {a b d : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) (hbc : b ≤ c / μ)
        (hdc : |d| ≤ c / μ) : μ * (H b d - H a d) ≤ b - a := by
      have box (x : ℝ) (hx : 0 ≤ x) (hxb : x ≤ b) : inBox μ c (0, x, d) := by
        simp only [inBox, abs_zero, mul_zero, abs_of_nonneg hx]
        exact ⟨h0, (le_div_iff₀' hμ).mp (hxb.trans hbc), (le_div_iff₀' hμ).mp hdc⟩
      have cmp := mono _ _ (box a ha hab) (box b (ha.trans hab) le_rfl)
        ⟨le_rfl, hab, le_rfl⟩
      have zero (x : ℝ) (hx : 0 ≤ x) : H 0 x = 0 :=
        vanishes hf hc hr.le hd.le le_rfl hx
      simp only [update, zero a ha, zero b (ha.trans hab)] at cmp
      linarith only [cmp]
    constructor
    · by_contra! h
      let x := 1 / μ
      let y := c / μ
      have hx : 0 < x := one_div_pos.mpr hμ
      have hxy : x < y := (div_lt_div_iff_of_pos_right hμ).mpr h
      have axis (z : ℝ) (hz : 0 ≤ z) : H z 0 = z ^ 2 / 2 := by
        unfold H
        rw [unchanged hf hc hr.le (.inl (min_le_of_right_le (by simpa using hd.le)))]
        exact (hc.rigidity hf).1 z 0 hz le_rfl
      have cmp := step hx.le hxy.le le_rfl (d := 0) (by
        rw [abs_zero]
        exact (hx.trans hxy).le)
      rw [axis y (hx.trans hxy).le, axis x hx.le] at cmp
      have hmx : μ * x = 1 := mul_one_div_cancel hμ.ne'
      linarith only [cmp, congrArg (fun z => z * (y - x)) hmx,
        mul_pos hμ (pow_pos (sub_pos.mpr hxy) 2)]
    · rw [or_iff_not_imp_left, not_le]
      intro h
      by_contra! hsμ
      let u := min (c / μ) t
      have hu : s < u :=
        lt_min ((lt_div_iff₀' hμ).mpr hsμ) (loc.2.trans hdt)
      have hp := hs.1.trans_lt hu
      have ht : u ≤ t := min_le_right _ _
      have hg := (growth hc hd hb).1 hs ⟨hp.le, ht⟩ hu
      rw [hz] at hg
      obtain ⟨a, ha, hau, eq⟩ := active hc hr hd hb he hp ht hg
      have huc : u ≤ c / μ := min_le_left _ _
      have cmp := step ha hau.le huc (d := -u) (by
        rw [abs_neg, abs_of_nonneg (hd.trans hp).le]
        exact huc)
      change H u (-u) - H a (-u) = R * (u - a) at eq
      rw [eq, ← mul_assoc] at cmp
      have hμR : 1 < μ * R := by
        rw [show μ * R = μ / lam from mul_one_div _ _]
        exact (one_lt_div hl).mpr h
      exact (mul_lt_mul_of_pos_right hμR (sub_pos.mpr hau)).not_ge (by simpa using cmp)
  · rintro ⟨h1, h⟩ u v hu hv ho
    have enlarge (w : Triple ℝ) (hw : inBox μ c w) : inBox μ 1 w :=
      ⟨hw.1.trans h1, hw.2.1.trans h1, hw.2.2.trans h1⟩
    rcases h with h | h
    · exact mono_small hf hc hr.le hμ (one_div_le_one_div_of_le hμ h) u v
        (enlarge u hu) (enlarge v hv) ho
    have bound {x : ℝ} (hx : μ * |x| ≤ c) : |x| ≤ s :=
      le_of_mul_le_mul_left (hx.trans h) hμ
    have eq (w : Triple ℝ) (hw : inBox μ c w) : update H μ w = Rigidity.update F μ w := by
      rcases w with ⟨a, b, d⟩
      simp only [update, H, Rigidity.update,
        below hf hc hr hd hb hs hz (bound hw.2.1) (bound hw.2.2),
        below hf hc hr hd hb hs hz (bound hw.1) (bound hw.2.1)]
    rw [eq u hu, eq v hv]
    exact hc μ hμ u v (enlarge u hu) (enlarge v hv) ho

/-- At unit CFL the excluded ratios form one open interval. -/
theorem monoAt_iff (hμ : 0 < μ) :
    let R := 1 / lam
    MonoAt (perturb F R (shift R K) K) μ ↔ μ ≤ lam ∨ 1 / root F R K ≤ μ := by
  have hr := one_div_pos.mpr hl
  have hs := (parameters hr hk hcap).1.trans_le (root_spec hf hc hr hk hcap).1.1
  simpa only [MonoAt, div_le_iff₀ hs, le_refl, true_and] using
    box_iff hf hc hl hk hcap hμ zero_le_one

/-- Largest CFL bound valid simultaneously at all positive ratios. -/
theorem underCFL_iff (h0 : 0 ≤ c) :
    let R := 1 / lam
    Rigidity.UnderCFL (perturb F R (shift R K) K) c ↔ c ≤ root F R K / R := by
  intro R
  let s := root F R K
  have hr : 0 < R := one_div_pos.mpr hl
  obtain ⟨hd, _, hb, _⟩ := parameters hr hk hcap
  have loc := (root_spec hf hc hr hk hcap).2.1
  have hs : 0 < s := hd.trans_le loc.1
  have eq : s / R = lam * s := by
    unfold R
    field_simp
  constructor
  · intro hall
    rw [eq]
    by_contra! h
    obtain ⟨μ, hlo, hhi⟩ := exists_between ((lt_div_iff₀ hs).mpr h)
    have hμ := hl.trans hlo
    have box := (box_iff hf hc hl hk hcap hμ h0).mp (hall μ hμ)
    exact ((lt_div_iff₀ hs).mp hhi).not_ge (box.2.resolve_left hlo.not_ge)
  · intro bound μ hμ
    apply (box_iff hf hc hl hk hcap hμ h0).mpr
    refine ⟨bound.trans ((div_le_one hr).mpr (loc.2.trans (hb.trans (half_lt_self hr)).le)), ?_⟩
    rcases le_total μ lam with h | h
    · exact .inl h
    · exact .inr (bound.trans (eq.le.trans (mul_le_mul_of_nonneg_right h hs.le)))

end

end NumSpec.Primitive.Threshold
