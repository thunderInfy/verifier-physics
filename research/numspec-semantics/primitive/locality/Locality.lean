/-! Finite-sample perturbations of consistent all-ratio Burgers fluxes. -/

namespace NumSpec.Primitive.Locality

noncomputable section

def size (p q : ℝ) : ℝ := max (max p 0) (max (-q) 0)

/-- The baseline already dominates the quadratic term of Peak.G. -/
def perturb (F : ℝ → ℝ → ℝ) (R δ K p q : ℝ) : ℝ :=
  max (F p q) (min (Peak.G R (max p 0) (max (-q) 0) - R * δ) K)

variable {F : ℝ → ℝ → ℝ} {R δ K ε lam μ p q : ℝ}

theorem unchanged (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 ≤ R) (off : min (max p 0) (max (-q) 0) ≤ δ ∨ K ≤ size p q ^ 2 / 2) :
    perturb F R δ K p q = F p q := by
  have h : size p q ^ 2 / 2 ≤ F p q := (Shock.bounds hf hc p q).1
  apply max_eq_left
  rcases off with hm | hk
  · apply min_le_of_left_le
    change size p q ^ 2 / 2 + R * min (max p 0) (max (-q) 0) - R * δ ≤ F p q
    linarith only [h, mul_le_mul_of_nonneg_left hm hr]
  · exact min_le_of_right_le (hk.trans h)

theorem close (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (he : 0 < ε) (hk : K < ε) (p q : ℝ) :
    0 ≤ perturb F R δ K p q - F p q ∧ perturb F R δ K p q - F p q < ε := by
  have h : 0 ≤ F p q :=
    (div_nonneg (sq_nonneg _) (by norm_num)).trans (Shock.bounds hf hc p q).1
  refine ⟨sub_nonneg.mpr (le_max_left _ _), sub_lt_iff_lt_add.mpr (max_lt ?_ ?_)⟩
  · exact lt_add_of_pos_left _ he
  · exact (min_le_right _ _).trans_lt (hk.trans_le (le_add_of_nonneg_right h))

/-- Leave room to halve the active magnitude at each positive sample. -/
theorem sample_cap (he : 0 < ε) (samples : List (ℝ × ℝ)) :
    ∃ K : ℝ, 0 < K ∧ K < ε ∧ ∀ z ∈ samples,
      0 < size z.1 z.2 → K < (size z.1 z.2 / 2) ^ 2 / 2 := by
  induction samples with
  | nil => exact ⟨_, half_pos he, half_lt_self he, by simp⟩
  | cons z zs ih =>
    obtain ⟨K, hk, hke, hall⟩ := ih
    by_cases hz : 0 < size z.1 z.2
    · have hp := half_pos (pow_pos (half_pos hz) 2)
      refine ⟨min K ((size z.1 z.2 / 2) ^ 2 / 2 / 2), lt_min hk (half_pos hp),
        (min_le_left _ _).trans_lt hke, ?_⟩
      intro w hw hwpos
      rcases List.mem_cons.mp hw with rfl | hw
      · exact (min_le_right _ _).trans_lt (half_lt_self hp)
      · exact (min_le_left _ _).trans_lt (hall w hw hwpos)
    · refine ⟨K, hk, hke, ?_⟩
      intro w hw hwpos
      rcases List.mem_cons.mp hw with rfl | hw
      · exact (hz hwpos).elim
      · exact hall w hw hwpos

theorem agreement (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 ≤ R) (hd : 0 < δ) (p₀ q₀ : ℝ)
    (hk : 0 < size p₀ q₀ → K < (size p₀ q₀ / 2) ^ 2 / 2) :
    ∃ r : ℝ, 0 < r ∧ ∀ p q, |p - p₀| < r → |q - q₀| < r →
      perturb F R δ K p q = F p q := by
  rcases le_or_gt (size p₀ q₀) 0 with hz | hz
  · refine ⟨δ, hd, fun p q hp _ => unchanged hf hc hr (.inl ?_)⟩
    have hp₀ := (le_max_left p₀ 0).trans ((le_max_left _ _).trans hz)
    exact min_le_of_left_le (max_le (by linarith only [hp₀, (abs_lt.mp hp).2]) hd.le)
  refine ⟨_, half_pos hz, fun p q hp hq => unchanged hf hc hr (.inr ?_)⟩
  have hp' : p ≤ size p q := (le_max_left _ _).trans (le_max_left _ _)
  have hq' : -q ≤ size p q := (le_max_left _ _).trans (le_max_right _ _)
  have hn : 0 ≤ size p q := (le_max_right _ _).trans (le_max_left _ _)
  have h : size p₀ q₀ ≤ size p q + size p₀ q₀ / 2 := by
    have h0 := add_nonneg hn (half_pos hz).le
    exact max_le (max_le (by linarith only [hp', (abs_lt.mp hp).1]) h0)
      (max_le (by linarith only [hq', (abs_lt.mp hq).2]) h0)
  have hm : size p₀ q₀ / 2 ≤ size p q := by linarith only [h]
  exact (hk hz).le.trans (div_le_div_of_nonneg_right
    (pow_le_pow_left₀ (half_pos hz).le hm 2) (by norm_num))

/-- Reduce the coefficient of the minimum in Peak.G while keeping the larger box. -/
private theorem G_increment {S a b y : ℝ} (hr : 0 ≤ R) (hrs : R ≤ S)
    (ha : 0 ≤ a) (hab : a ≤ b) (hb : b ≤ S) (hy : y ≤ S) :
    Peak.G R b y - Peak.G R a y ∈ Set.Icc 0 (S * (b - a)) := by
  have hn := sub_nonneg.mpr (min_le_min hab (le_refl y))
  have hm := pow_le_pow_left₀ (ha.trans (le_max_left a y)) (max_le_max hab le_rfl) 2
  have hu := (Peak.G_increment ha hab hb hy).2
  unfold Peak.G at hu ⊢
  constructor
  · linarith only [hm, mul_nonneg hr hn]
  · linarith only [hu, mul_le_mul_of_nonneg_right hrs hn]

private theorem patch_increment {u v x y L : ℝ} (hu : v - u ∈ Set.Icc 0 L)
    (hx : y - x ∈ Set.Icc 0 L) :
    max v (min (y - R * δ) K) - max u (min (x - R * δ) K) ∈ Set.Icc 0 L := by
  refine ⟨sub_nonneg.mpr (max_le_max (sub_nonneg.mp hu.1)
    (min_le_min (sub_le_sub (sub_nonneg.mp hx.1) le_rfl) le_rfl)), ?_⟩
  have hL := hu.1.trans hu.2
  apply sub_le_iff_le_add.mpr
  refine max_le ((sub_le_iff_le_add.mp hu.2).trans (add_le_add le_rfl (le_max_left _ _))) ?_
  apply le_trans _ (add_le_add le_rfl (le_max_right _ _))
  rcases le_total (x - R * δ) K with h | h
  · rw [min_eq_left h]
    exact min_le_of_left_le (by linarith only [hx.2])
  · rw [min_eq_right h]
    exact min_le_of_right_le (le_add_of_nonneg_left hL)

private def patched (F : ℝ → ℝ → ℝ) (R δ K x y : ℝ) : ℝ :=
  max (Shock.quadrant F x y) (min (Peak.G R x y - R * δ) K)

/-- Slot bounds on a single square. The coefficient is its radius S. -/
private theorem box_slots (hc : Rigidity.UnderCFL F 1) {S : ℝ}
    (hr : 0 ≤ R) (hrs : R ≤ S) ⦃a b y : ℝ⦄ (ha : 0 ≤ a) (hab : a ≤ b) (hb : b ≤ S)
    (hy : 0 ≤ y) (hys : y ≤ S) :
    patched F R δ K b y - patched F R δ K a y ∈ Set.Icc 0 (S * (b - a)) ∧
    patched F R δ K y b - patched F R δ K y a ∈ Set.Icc 0 (S * (b - a)) := by
  obtain ⟨h₁, h₂⟩ := Shock.slots hc ha hab hy
  have hu := mul_le_mul_of_nonneg_right (max_le hb hys) (sub_nonneg.mpr hab)
  have hg := G_increment hr hrs ha hab hb hys
  unfold patched
  refine ⟨patch_increment ⟨h₁.1, h₁.2.trans hu⟩ hg,
    patch_increment ⟨h₂.1, h₂.2.trans hu⟩ ?_⟩
  rwa [Peak.G_symm R y b, Peak.G_symm R y a]

theorem mono_small (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 ≤ R) (hμ : 0 < μ) (hrs : R ≤ 1 / μ) :
    MonoAt (perturb F R δ K) μ := by
  let G := patched F R δ K
  have eq : perturb F R δ K = Shock.liftFlux G := by
    funext p q
    unfold perturb
    rw [Shock.exterior hf hc p q]
    rfl
  rw [eq]
  rintro ⟨a, b, d⟩ ⟨A, B, E⟩ hu hv ho
  simp only [inBox, ← le_div_iff₀' hμ, ordered] at hu hv ho
  obtain ⟨ha, hb, hd⟩ := ho
  let S := 1 / μ
  have clip {x : ℝ} (hx : |x| ≤ S) : max x 0 ≤ S :=
    max_le ((le_abs_self x).trans hx) (hr.trans hrs)
  have negClip {x : ℝ} (hx : |x| ≤ S) : max (-x) 0 ≤ S :=
    max_le ((neg_le_abs x).trans hx) (hr.trans hrs)
  have slots := box_slots (δ := δ) (K := K) hc hr hrs
  -- Compare the two outer states at the new center B.
  have left := (slots (le_max_right _ _) (max_le_max ha le_rfl) (clip hv.1)
    (le_max_right _ _) (negClip hv.2.1)).1.1
  have right := (slots (le_max_right _ _) (max_le_max (neg_le_neg hd) le_rfl)
    (negClip hu.2.2) (le_max_right _ _) (clip hv.2.1)).2.1
  -- Split the center change into the two increments in Peak.parts.
  have out := (slots (le_max_right _ _) (max_le_max hb le_rfl) (clip hv.2.1)
    (le_max_right _ _) (negClip hu.2.2)).1.2
  have inc := (slots (le_max_right _ _) (max_le_max (neg_le_neg hb) le_rfl)
    (negClip hu.2.1) (le_max_right _ _) (clip hu.1)).2.2
  have loss : (Shock.liftFlux G B E - Shock.liftFlux G A B) -
      (Shock.liftFlux G b d - Shock.liftFlux G a b) ≤ S * (B - b) := by
    unfold Shock.liftFlux G
    linarith only [left, right, out, inc, congrArg (fun t => S * t) (Peak.parts b),
      congrArg (fun t => S * t) (Peak.parts B)]
  have step := mul_le_mul_of_nonneg_left loss hμ.le
  rw [← mul_assoc, show μ * S = 1 from mul_div_cancel₀ _ hμ.ne'] at step
  simp only [update]
  linarith only [step]

/-- At sufficiently large ratios the entire comparison box misses the perturbation. -/
theorem mono_large (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 ≤ R) (hd : 0 < δ) (hμ : 1 / δ ≤ μ) :
    MonoAt (perturb F R δ K) μ := by
  have hpos := (one_div_pos.mpr hd).trans_le hμ
  have eq (p q : ℝ) (hp : μ * |p| ≤ 1) : perturb F R δ K p q = F p q := by
    have hp' : |p| ≤ δ :=
      le_of_mul_le_mul_left (hp.trans ((div_le_iff₀ hd).mp hμ)) hpos
    exact unchanged hf hc hr (.inl (min_le_of_left_le
      (max_le ((le_abs_self p).trans hp') hd.le)))
  have step (u : Triple ℝ) (hu : inBox μ 1 u) :
      update (perturb F R δ K) μ u = Rigidity.update F μ u := by
    rcases u with ⟨a, b, d⟩
    simp only [update, Rigidity.update, eq b d hu.2.1, eq a b hu.1]
  intro u v hu hv ho
  rw [step u hu, step v hv]
  exact hc μ hpos u v hu hv ho

theorem consistent (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 ≤ R) (hd : 0 ≤ δ) : Consistent (perturb F R δ K) := by
  intro x
  refine (unchanged hf hc hr (.inl ?_)).trans (hf x)
  rcases le_total x 0 with hx | hx
  · exact min_le_of_left_le (max_le (hx.trans hd) hd)
  · exact min_le_of_right_le (max_le ((neg_nonpos.mpr hx).trans hd) hd)

theorem vanishes (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 ≤ R) (hd : 0 ≤ δ) (hp : p ≤ 0) (hq : 0 ≤ q) :
    perturb F R δ K p q = 0 := by
  rw [unchanged hf hc hr (.inl (min_le_of_left_le (max_le (hp.trans hd) hd)))]
  exact (hc.rigidity hf).2.2 p q hp hq

/-- The cap is inactive at the interior peak. Its exact loss contradicts Cost. -/
theorem peak_failure (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hl : 0 < lam) {t : ℝ} (ht : 0 < t) (hb : t < (1 / lam) / 2)
    (hk : 2 * (1 / lam) * t = K) (hd : (1 / lam) * δ = t ^ 2 / 4) :
    let H := perturb F (1 / lam) δ K
    ¬ Cost H lam ∧ (∀ j, 0 ≤ Peak.peak t j) ∧ (∀ j, lam * |D (Peak.peak t) j| < 1) ∧
      T H lam (Peak.peak t) 0 = -lam * t ^ 2 / 4 ∧ T H lam (Peak.peak t) 0 < 0 := by
  intro H
  have hu : F t (-t) ≤ t ^ 2 :=
    Shock.diagonal_upper (Shock.axes hf hc) (Shock.slots hc) ht.le
  have hs := mul_lt_mul_of_pos_right hb ht
  have value : H t (-t) = t ^ 2 / 4 + 1 / lam * t := by
    simp only [H, perturb, Peak.G, neg_neg, max_eq_left ht.le, min_self, max_self, hd]
    rw [min_eq_left (by linarith only [hs, hk, sq_nonneg t]),
      max_eq_right (by linarith only [hu, hs, sq_nonneg t])]
    ring
  have step : T H lam (Peak.peak t) 0 = -lam * t ^ 2 / 4 := by
    have h : t - lam * H t (-t) = -lam * t ^ 2 / 4 := by
      rw [value, mul_add, ← mul_assoc lam (1 / lam), mul_one_div_cancel hl.ne']
      ring
    simpa [T, D, Peak.peak] using h
  have loss := step.trans_lt (div_neg_of_neg_of_pos
    (mul_neg_of_neg_of_pos (neg_neg_of_pos hl) (pow_pos ht 2)) (by norm_num))
  have interior (j : ℤ) : lam * |D (Peak.peak t) j| < 1 := by
    rw [mul_comm, ← lt_div_iff₀ hl]
    exact (Peak.peak_slopes ht j).trans_lt (hb.trans (half_lt_self (one_div_pos.mpr hl)))
  refine ⟨?_, Peak.peak_lower ht, interior, step, loss⟩
  intro hcost
  have hadm : Admissible lam (Peak.peak t) := fun j => (interior j).le
  exact loss.not_ge ((lower_step hcost hadm 0).mpr (Peak.peak_lower ht) 0)

/-- One flux preserves all the sampled neighborhoods and both ranges of ratios. -/
theorem indistinguishable (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hl : 0 < lam) (he : 0 < ε) (samples : List (ℝ × ℝ)) :
    ∃ H : ℝ → ℝ → ℝ, Consistent H ∧
      (∀ p q, p ≤ 0 → 0 ≤ q → H p q = 0) ∧
      (∀ p q, 0 ≤ H p q - F p q ∧ H p q - F p q < ε) ∧
      (∀ z ∈ samples, ∃ r : ℝ, 0 < r ∧ ∀ p q, |p - z.1| < r → |q - z.2| < r →
        H p q = F p q) ∧
      (∀ μ : ℝ, 0 < μ → μ ≤ lam → MonoAt H μ) ∧
      (∃ μ₀ : ℝ, 0 < μ₀ ∧ ∀ μ : ℝ, μ₀ ≤ μ → MonoAt H μ) ∧
      ¬ Cost H lam ∧
      ∃ t : ℝ, 0 < t ∧ t < (1 / lam) / 2 ∧
        (∀ j, 0 ≤ Peak.peak t j) ∧ (∀ j, lam * |D (Peak.peak t) j| < 1) ∧
        T H lam (Peak.peak t) 0 = -lam * t ^ 2 / 4 ∧ T H lam (Peak.peak t) 0 < 0 := by
  let R := 1 / lam
  have hr : 0 < R := one_div_pos.mpr hl
  obtain ⟨K, hk, hcap, hs⟩ := sample_cap (lt_min he (pow_pos hr 2)) samples
  let t := K / (2 * R)
  have ht : 0 < t := div_pos hk (mul_pos two_pos hr)
  have hb : t < R / 2 := by
    apply (div_lt_iff₀ (mul_pos two_pos hr)).mpr
    linarith only [(lt_min_iff.mp hcap).2]
  let δ := t ^ 2 / (4 * R)
  have hd : 0 < δ := div_pos (pow_pos ht 2) (mul_pos (by norm_num) hr)
  have heq : 2 * R * t = K := mul_div_cancel₀ _ (mul_pos two_pos hr).ne'
  have shift : R * δ = t ^ 2 / 4 := by
    unfold δ
    field_simp
  obtain ⟨bad, peak⟩ := peak_failure hf hc hl ht hb heq shift
  exact ⟨perturb F R δ K, consistent hf hc hr.le hd.le,
    fun _ _ => vanishes hf hc hr.le hd.le, close hf hc he (lt_min_iff.mp hcap).1,
    fun z hz => agreement hf hc hr.le hd z.1 z.2 (hs z hz),
    fun μ hμ hle => mono_small hf hc hr.le hμ (one_div_le_one_div_of_le hμ hle),
    ⟨1 / δ, one_div_pos.mpr hd, fun _ => mono_large hf hc hr.le hd⟩,
    bad, t, ht, hb, peak⟩

end

end NumSpec.Primitive.Locality
