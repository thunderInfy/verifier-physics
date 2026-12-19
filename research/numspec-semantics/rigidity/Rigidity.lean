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

end

end NumSpec.Rigidity
