/-! Rigidity for arbitrary real Burgers fluxes. See replay.py for the module header. -/

namespace NumSpec.Rigidity

noncomputable section

def update (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : Triple ℝ) : ℝ :=
  let (a, b, d) := u
  b - lam * (F b d - F a b)

def UnderCFL (F : ℝ → ℝ → ℝ) (c : ℝ) : Prop :=
  ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
    inBox lam c u → inBox lam c v → ordered u v → update F lam u ≤ update F lam v

def Consistent (F : ℝ → ℝ → ℝ) : Prop := ∀ x, F x x = x ^ 2 / 2

theorem underCFL_eval_iff (f : Flux) (c : ℝ) :
    UnderCFL (fun p q => eval p q f) c ↔ MonotoneUnderCFL f c := Iff.rfl

variable {F : ℝ → ℝ → ℝ} {c : ℝ}

/-- Scale the update comparison at step ratio c/R by the radius R. -/
private theorem compare_box (h : UnderCFL F c) (hc : 0 < c)
    {R a b d a' b' d' : ℝ} (hR : 0 < R)
    (ha : |a| ≤ R) (hb : |b| ≤ R) (hd : |d| ≤ R)
    (ha' : |a'| ≤ R) (hb' : |b'| ≤ R) (hd' : |d'| ≤ R)
    (oa : a ≤ a') (ob : b ≤ b') (od : d ≤ d') :
    c * ((F b' d' - F a' b') - (F b d - F a b)) ≤ (b' - b) * R := by
  have box {z : ℝ} (hz : |z| ≤ R) : c / R * |z| ≤ c :=
    (mul_le_mul_of_nonneg_left hz (div_pos hc hR).le).trans_eq (div_mul_cancel₀ c hR.ne')
  have step := h _ (div_pos hc hR) (a, b, d) (a', b', d')
    ⟨box ha, box hb, box hd⟩ ⟨box ha', box hb', box hd'⟩ ⟨oa, ob, od⟩
  simp only [update] at step
  apply (div_le_iff₀ hR).mp
  rw [← div_mul_eq_mul_div]
  linarith only [step]

private theorem radius (x y z : ℝ) :
    ∃ R : ℝ, 0 < R ∧ |x| ≤ R ∧ |y| ≤ R ∧ |z| ≤ R := by
  refine ⟨|x| + |y| + |z| + 1, ?_⟩
  repeat' constructor
  all_goals linarith [abs_nonneg x, abs_nonneg y, abs_nonneg z]

theorem UnderCFL.left_mono (h : UnderCFL F c) (hc : 0 < c) (q : ℝ) :
    Monotone (fun p => F p q) := by
  intro x y hxy
  obtain ⟨_, hR, hx, hy, hq⟩ := radius x y q
  have cmp := compare_box h hc hR hx hq hq hy hq hq hxy le_rfl le_rfl
  exact le_of_mul_le_mul_left (by linarith only [cmp] : c * F x q ≤ c * F y q) hc

theorem UnderCFL.right_anti (h : UnderCFL F c) (hc : 0 < c) (p : ℝ) :
    Antitone (F p) := by
  intro x y hxy
  obtain ⟨_, hR, hx, hy, hp⟩ := radius x y p
  have cmp := compare_box h hc hR hp hp hx hp hp hy le_rfl le_rfl hxy
  exact le_of_mul_le_mul_left (by linarith only [cmp] : c * F p y ≤ c * F p x) hc

theorem UnderCFL.center (h : UnderCFL F c) (hc : 0 < c)
    {R a d x y : ℝ} (hR : 0 < R)
    (ha : |a| ≤ R) (hd : |d| ≤ R) (hx : |x| ≤ R) (hy : |y| ≤ R) (hxy : x ≤ y) :
    c * (F y d - F x d + F a x - F a y) ≤ R * (y - x) := by
  linarith only [compare_box h hc hR ha hx hd ha hy hd le_rfl hxy le_rfl]

/-- A one-sided quadratic bound on every increment rules out a net increase.
Each round of bisection halves the bound, with no regularity needed for g. -/
theorem quadratic_increment {g : ℝ → ℝ} {A B K : ℝ} (hab : A ≤ B)
    (step : ∀ x y, A ≤ x → x ≤ y → y ≤ B → g y - g x ≤ K * (y - x) ^ 2) :
    g B ≤ g A := by
  have iter (n : ℕ) : ∀ x y, A ≤ x → x ≤ y → y ≤ B →
      2 ^ n * (g y - g x) ≤ K * (y - x) ^ 2 := by
    induction n with
    | zero => simpa only [pow_zero, one_mul] using step
    | succ n ih =>
      intro x y hx hxy hy
      have hl : x ≤ (x + y) / 2 := by linarith
      have hr : (x + y) / 2 ≤ y := by linarith
      rw [pow_succ]
      linarith only [ih _ _ hx hl (hr.trans hy), ih _ _ (hx.trans hl) hr hy]
  by_contra! h
  obtain ⟨n, hn⟩ := pow_unbounded_of_one_lt (K * (B - A) ^ 2 / (g B - g A))
    (show (1 : ℝ) < 2 by norm_num)
  exact (not_lt_of_ge (iter n A B le_rfl hab le_rfl)) ((div_lt_iff₀ (sub_pos.mpr h)).mp hn)

theorem Consistent.zero (hf : Consistent F) : F 0 0 = 0 := by
  simpa using hf 0

/-- The sum whose increment can be controlled by two linked center moves. -/
def J (F : ℝ → ℝ → ℝ) (t : ℝ) : ℝ := F t 0 + F 0 (-t) - F (-t) t

theorem UnderCFL.J_step (h : UnderCFL F c) (hc : 0 < c)
    {x y : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    c * (J F y - J F x) ≤ 2 * y * (y - x) := by
  rcases (hx.trans hxy).eq_or_lt with hy | hy
  · have : x = y := le_antisymm hxy (hy.symm.le.trans hx)
    simp [this]
  have bx : |x| ≤ y := (abs_of_nonneg hx).le.trans hxy
  have by' : |y| ≤ y := (abs_of_pos hy).le
  have bn : |-y| ≤ y := by rwa [abs_neg]
  have b0 : |(0 : ℝ)| ≤ y := by simpa using hy.le
  -- The intermediate F (-y) x occurs with opposite signs.
  have pos := h.center hc hy bn b0 bx by' hxy
  have neg := h.center hc hy b0 bx bn (show |-x| ≤ y by rwa [abs_neg]) (neg_le_neg hxy)
  unfold J
  linarith only [pos, neg]

theorem UnderCFL.J_upper (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F)
    {t : ℝ} (ht : 0 ≤ t) : c * J F t ≤ t ^ 2 := by
  have bound := quadratic_increment (g := fun x => c * J F x - x ^ 2) (K := 1) ht
    (fun x y hx hxy _ => by linarith only [h.J_step hc hx hxy])
  have h0 : J F 0 = 0 := by simp [J, hf.zero]
  simp only [h0] at bound
  linarith only [bound]

theorem UnderCFL.mixed_nonpos (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F)
    {p q : ℝ} (hp : p ≤ 0) (hq : 0 ≤ q) : F p q ≤ 0 :=
  (h.left_mono hc q hp).trans ((h.right_anti hc 0 hq).trans_eq hf.zero)

theorem UnderCFL.defects_nonneg (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F)
    {t : ℝ} (ht : 0 ≤ t) :
    0 ≤ F t 0 - t ^ 2 / 2 ∧ 0 ≤ F 0 (-t) - t ^ 2 / 2 ∧ 0 ≤ -F (-t) t := by
  have hn := neg_nonpos.mpr ht
  refine ⟨?_, ?_, neg_nonneg.mpr (h.mixed_nonpos hc hf hn ht)⟩
  · linarith only [hf t, h.right_anti hc t ht]
  · have cmp : F (-t) (-t) ≤ F 0 (-t) := h.left_mono hc (-t) hn
    linarith only [hf (-t), cmp]

theorem UnderCFL.J_lower (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F)
    {t : ℝ} (ht : 0 ≤ t) : t ^ 2 ≤ J F t := by
  obtain ⟨hl, hr, hm⟩ := h.defects_nonneg hc hf ht
  unfold J
  linarith only [hl, hr, hm]

theorem UnderCFL.cfl_le_one (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F) :
    c ≤ 1 := by
  have lower := h.J_lower hc hf zero_le_one
  linarith only [mul_le_mul_of_nonneg_left lower hc.le, h.J_upper hc hf zero_le_one]

theorem UnderCFL.defect_sum_le (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F)
    {t : ℝ} (ht : 0 ≤ t) :
    (F t 0 - t ^ 2 / 2) + (F 0 (-t) - t ^ 2 / 2) + (-F (-t) t) ≤
      (1 / c - 1) * t ^ 2 := by
  have upper : J F t ≤ t ^ 2 / c := (le_div_iff₀' hc).mpr (h.J_upper hc hf ht)
  unfold J at upper
  rw [sub_mul, div_mul_eq_mul_div, one_mul]
  linarith only [upper]

/-- Control throughout the closed quadrant p ≤ 0 ≤ q. -/
theorem UnderCFL.mixed_bound (h : UnderCFL F c) (hc : 0 < c) (hf : Consistent F)
    {p q : ℝ} (hp : p ≤ 0) (hq : 0 ≤ q) :
    |F p q| ≤ (1 / c - 1) * max |p| |q| ^ 2 := by
  let t := max |p| |q|
  have ht : 0 ≤ t := (abs_nonneg p).trans (le_max_left _ _)
  have hp' : -t ≤ p := neg_le.mp ((neg_le_abs p).trans (le_max_left _ _))
  have hq' : q ≤ t := (le_abs_self q).trans (le_max_right _ _)
  have cmp : F (-t) t ≤ F p q := (h.left_mono hc t hp').trans (h.right_anti hc p hq')
  obtain ⟨hl, hr, _⟩ := h.defects_nonneg hc hf ht
  rw [abs_of_nonpos (h.mixed_nonpos hc hf hp hq)]
  linarith only [cmp, hl, hr, h.defect_sum_le hc hf ht]

end

end NumSpec.Rigidity
