namespace NumSpec.ExtraCut

def f : Flux :=
  let X := Flux.max .L (.lit 0)
  let Y := Flux.max (.sub (.lit 0) .R) (.lit 0)
  let M := Flux.max X Y
  let m := Flux.sub (.add X Y) M
  .add (.scale (1/2) (.square M))
    (.scale (1/4) (.square (.max (.sub (.scale 2 m) M) (.lit 0))))

noncomputable def G (x y : ℝ) : ℝ :=
  max x y ^ 2 / 2 + max (2 * min x y - max x y) 0 ^ 2 / 4

theorem eval_f (p q : ℝ) : eval p q f = G (max p 0) (max (-q) 0) := by
  have h (x y : ℝ) : x + y - max x y = min x y := by
    rw [sub_eq_iff_eq_add, min_add_max]
  norm_num [f, eval, G, h]
  ring

private theorem symm_G (x y : ℝ) : G x y = G y x := by
  rw [G, G, max_comm x y, min_comm x y]

private theorem axis {x : ℝ} (hx : 0 ≤ x) : G x 0 = x ^ 2 / 2 := by
  simp [G, max_eq_left hx, min_eq_right hx, max_eq_right (neg_nonpos.mpr hx)]

theorem consistent (p : ℝ) : eval p p f = p ^ 2 / 2 := by
  rw [eval_f]
  rcases le_total 0 p with hp | hp
  · rw [max_eq_left hp, max_eq_right (neg_nonpos.mpr hp), axis hp]
  · have h := neg_nonneg.mpr hp
    rw [max_eq_right hp, max_eq_left h, symm_G, axis h, neg_sq]

-- The positive part grows by at most the change of its argument.
private theorem clip {u v : ℝ} (h : u ≤ v) :
    max u 0 ≤ max v 0 ∧ max v 0 - max u 0 ≤ v - u := by
  refine ⟨max_le_max h le_rfl, ?_⟩
  rw [sub_le_iff_le_add]
  exact max_le (by linarith [le_max_left u 0]) (by linarith [le_max_right u 0])

-- Bound the change of the extra square by factoring v² - u².
private theorem square_step {a b u v : ℝ} (hab : a ≤ b) (hu : 0 ≤ u)
    (huv : u ≤ v) (hs : v + u ≤ b + a) (hd : v - u ≤ 2 * (b - a)) :
    0 ≤ v ^ 2 - u ^ 2 ∧ v ^ 2 - u ^ 2 ≤ 2 * (b ^ 2 - a ^ 2) := by
  have hsum : 0 ≤ v + u := by linarith
  constructor
  · nlinarith only [mul_nonneg (sub_nonneg.mpr huv) hsum]
  · nlinarith only [mul_le_mul hd hs hsum (by linarith : 0 ≤ 2 * (b - a))]

/-- A coordinate increment costs at most the increment of the Burgers flux. -/
theorem secant {a b y : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) (hy : 0 ≤ y) :
    0 ≤ G b y - G a y ∧ G b y - G a y ≤ (b ^ 2 - a ^ 2) / 2 := by
  have low {b : ℝ} (hab : a ≤ b) (h : b ≤ y) :
      0 ≤ G b y - G a y ∧ G b y - G a y ≤ (b ^ 2 - a ^ 2) / 2 := by
    have ⟨hm, hd⟩ := clip (show 2 * a - y ≤ 2 * b - y by linarith)
    have h₁ : max (2 * a - y) 0 ≤ a := max_le (by linarith) ha
    have h₂ : max (2 * b - y) 0 ≤ b := max_le (by linarith) (ha.trans hab)
    have ⟨hl, hr⟩ := square_step hab (le_max_right _ _) hm (by linarith) (by linarith)
    rw [G, G, max_eq_right h, min_eq_left h, max_eq_right (hab.trans h),
      min_eq_left (hab.trans h)]
    constructor <;> linarith only [hl, hr]
  have high {a : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) (h : y ≤ a) :
      0 ≤ G b y - G a y ∧ G b y - G a y ≤ (b ^ 2 - a ^ 2) / 2 := by
    have ⟨hm, hd⟩ := clip (show 2 * y - b ≤ 2 * y - a by linarith)
    have h₁ : max (2 * y - a) 0 ≤ a := max_le (by linarith) ha
    have h₂ : max (2 * y - b) 0 ≤ b := max_le (by linarith) (ha.trans hab)
    have ⟨hl, hr⟩ := square_step hab (le_max_right _ _) hm (by linarith) (by linarith)
    rw [G, G, max_eq_left h, min_eq_right h, max_eq_left (h.trans hab),
      min_eq_right (h.trans hab)]
    constructor <;> linarith only [hl, hr]
  rcases le_total b y with h | h
  · exact low hab h
  rcases le_total y a with k | k
  · exact high ha hab k
  obtain ⟨l₁, l₂⟩ := low (b := y) k le_rfl
  obtain ⟨r₁, r₂⟩ := high (a := y) hy h le_rfl
  constructor <;> linarith

private theorem cost {x y z s : ℝ} (h : x ≤ y) (hs : |y| ≤ s) (hz : 0 ≤ z) :
    G (max y 0) z - G (max x 0) z ≤ s * (max y 0 - max x 0) := by
  have hm := (clip h).1
  have hy : max y 0 ≤ s := max_le ((le_abs_self y).trans hs) ((abs_nonneg y).trans hs)
  have hsum : 0 ≤ 2 * s - (max y 0 + max x 0) := by linarith
  nlinarith only [(secant (le_max_right _ _) hm hz).2, mul_nonneg (sub_nonneg.mpr hm) hsum]

private theorem parts (x : ℝ) : max x 0 - max (-x) 0 = x := by
  rcases le_total 0 x with h | h
  · rw [max_eq_left h, max_eq_right (neg_nonpos.mpr h), sub_zero]
  · rw [max_eq_right h, max_eq_left (neg_nonneg.mpr h), zero_sub, neg_neg]

theorem monotone {c : ℝ} (hc : c ≤ 1) : MonotoneUnderCFL f c := by
  rintro lam hl ⟨a, b, d⟩ ⟨a', b', d'⟩ hu hv ho
  simp only [inBox, ← le_div_iff₀' hl, ordered] at hu hv ho
  obtain ⟨ha, hb, hd⟩ := ho
  -- First bound the outer changes at the new center, then the center change.
  have left := (secant (le_max_right _ _) (clip ha).1 (le_max_right (-b') 0)).1
  have right := (secant (le_max_right _ _) (clip (neg_le_neg hd)).1 (le_max_right b' 0)).1
  have out := cost hb hv.2.1 (le_max_right (-d) 0)
  have inc := cost (neg_le_neg hb) (by rw [abs_neg]; exact hu.2.1 : |-b| ≤ c / lam)
    (le_max_right a 0)
  -- The two center costs add to at most (c / lam) * (b' - b), even across zero.
  have loss : (eval b' d' f - eval a' b' f) - (eval b d f - eval a b f) ≤
      c / lam * (b' - b) := by
    simp only [eval_f]
    rw [symm_G (max (-d) 0), symm_G (max (-d') 0)] at right
    rw [symm_G (max (-b) 0), symm_G (max (-b') 0)] at inc
    linarith only [left, right, out, inc, congrArg (fun t => c / lam * t) (parts b),
      congrArg (fun t => c / lam * t) (parts b')]
  have step := mul_le_mul_of_nonneg_left loss hl.le
  rw [← mul_assoc, mul_div_cancel₀ _ hl.ne'] at step
  simp only [H]
  linarith only [step, mul_le_mul_of_nonneg_right hc (sub_nonneg.mpr hb)]

private theorem update {t lam : ℝ} (ht : 0 ≤ t) :
    H f lam (0, t, 0) = t - lam * (t ^ 2 / 2) := by
  simp [H, eval_f, max_eq_left ht, max_eq_right (neg_nonpos.mpr ht), axis ht, axis le_rfl]

/-- Two ordered centers give a strict reversal for each positive step ratio. -/
theorem failure {c : ℝ} (hc : 1 < c) (lam : ℝ) (hl : 0 < lam) :
    ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
      H f lam v < H f lam u := by
  have hc0 : 0 ≤ c := by linarith
  have h₁ := div_nonneg zero_le_one hl.le
  have h₂ := div_nonneg hc0 hl.le
  refine ⟨(0, 1 / lam, 0), (0, c / lam, 0), ?_, ?_, ?_, ?_⟩
  · exact ⟨le_rfl, div_le_div_of_nonneg_right hc.le hl.le, le_rfl⟩
  · simp [inBox, -one_div, abs_of_nonneg h₁, mul_div_cancel₀ _ hl.ne', hc0, hc.le]
  · simp [inBox, abs_of_nonneg h₂, mul_div_cancel₀ _ hl.ne', hc0]
  · rw [update h₂, update h₁]
    field_simp
    nlinarith [sq_pos_of_pos (sub_pos.mpr hc)]

theorem sharp {c : ℝ} : MonotoneUnderCFL f c ↔ c ≤ 1 := by
  refine ⟨fun h => le_of_not_gt fun hc => ?_, monotone⟩
  obtain ⟨u, v, ho, hu, hv, hd⟩ := failure hc 1 zero_lt_one
  exact (h 1 zero_lt_one u v hu hv ho).not_gt hd

theorem no_theta : ¬ ∃ θ : ℝ, ∀ p q : ℝ, eval p q f =
    (max (max p 0) (max (-q) 0) ^ 2 + θ * min (max p 0) (max (-q) 0) ^ 2) / 2 := by
  rintro ⟨θ, h⟩
  have h₁ := h 1 (-1)
  have h₂ := h 2 (-1)
  norm_num [eval_f, G, max_def, min_def] at h₁ h₂
  linarith

/-- Even on the single closed cone p ≥ -q ≥ 0, a quadratic cannot fit all four values. -/
theorem no_quadratic : ¬ ∃ A B C : ℝ, ∀ p q : ℝ, 0 ≤ -q → -q ≤ p →
    eval p q f = A * p ^ 2 + B * p * q + C * q ^ 2 := by
  rintro ⟨A, B, C, h⟩
  have h₀ := h 1 0 (by norm_num) (by norm_num)
  have h₂ := h 2 (-1) (by norm_num) (by norm_num)
  have h₃ := h 3 (-1) (by norm_num) (by norm_num)
  have h₁ := h 1 (-1) (by norm_num) (by norm_num)
  norm_num [eval_f, G, max_def, min_def] at h₀ h₂ h₃ h₁
  linarith

#print axioms eval_f
#print axioms consistent
#print axioms secant
#print axioms monotone
#print axioms failure
#print axioms sharp
#print axioms no_theta
#print axioms no_quadratic

end NumSpec.ExtraCut
