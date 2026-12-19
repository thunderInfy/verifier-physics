/- Append to Checker, Grammar and Parser with Mathlib.Data.Int.ModEq imported. -/
namespace NumSpec.Text.Values

/-- Membership in ℤ[1/210] inside the reals. -/
def Allowed (x : ℝ) : Prop := ∃ z : ℤ, ∃ n : ℕ, x * 210 ^ n = (z : ℝ)

variable {x y : ℝ}

private theorem Allowed.add (hx : Allowed x) (hy : Allowed y) : Allowed (x + y) := by
  obtain ⟨a, m, ha⟩ := hx
  obtain ⟨b, n, hb⟩ := hy
  refine ⟨a * 210 ^ n + b * 210 ^ m, m + n, ?_⟩
  push_cast
  rw [← ha, ← hb, pow_add]
  ring

private theorem Allowed.neg (hx : Allowed x) : Allowed (-x) := by
  obtain ⟨a, m, ha⟩ := hx
  exact ⟨-a, m, by rw [neg_mul, ha, Int.cast_neg]⟩

private theorem Allowed.mul (hx : Allowed x) (hy : Allowed y) : Allowed (x * y) := by
  obtain ⟨a, m, ha⟩ := hx
  obtain ⟨b, n, hb⟩ := hy
  refine ⟨a * b, m + n, ?_⟩
  rw [Int.cast_mul, ← ha, ← hb, pow_add]
  ring

private theorem Allowed.div_digit (hx : Allowed x) (d : Digit) :
    Allowed (x / (d.val : ℝ)) := by
  have table : ∀ i : Fin 10, 1 ≤ i.val → i.val ∣ 210 ^ 3 := by decide
  obtain ⟨b, hb⟩ := table ⟨d.val, Nat.lt_succ_of_le d.property.2⟩ d.property.1
  have hd : (d.val : ℝ) ≠ 0 := by exact_mod_cast Nat.ne_of_gt d.property.1
  have he : (210 : ℝ) ^ 3 = d.val * (b : ℝ) := by exact_mod_cast hb
  rw [div_eq_mul_inv]
  apply hx.mul
  refine ⟨b, 3, ?_⟩
  rw [he, inv_mul_cancel_left₀ hd, Int.cast_natCast]

/-- Every nonterminal preserves the same arithmetic restriction. -/
theorem meaning_allowed {p q : ℝ} (hp : Allowed p) (hq : Allowed q)
    {c : Category} (t : Tree c) : Allowed (Tree.meaning p q t) := by
  induction t with
  | add _ _ a b => exact a.add b
  | sub _ _ a b => rw [Tree.meaning, sub_eq_add_neg]; exact a.add b.neg
  | mul _ _ a b => exact a.mul b
  | div _ d a => exact a.div_digit d
  | square _ a => rw [Tree.meaning, pow_two]; exact a.mul a
  | ofTerm _ a | ofPower _ a | ofAtom _ a | paren _ a => exact a
  | left => exact hp
  | right => exact hq
  | abs t a =>
    rw [Tree.meaning]
    rcases le_total 0 (Tree.meaning p q t) with h | h
    · rwa [abs_of_nonneg h]
    · rw [abs_of_nonpos h]; exact a.neg
  | max s t a b =>
    rw [Tree.meaning]
    rcases le_total (Tree.meaning p q s) (Tree.meaning p q t) with h | h
    · rwa [max_eq_right h]
    · rwa [max_eq_left h]

private theorem four_allowed (t : Tree .expr) :
    Allowed (Tree.meaning 1 0 t) ∧ Allowed (Tree.meaning 0 (-1) t) ∧
    Allowed (Tree.meaning (-1) 1 t) ∧ Allowed (Tree.meaning 1 (-1) t) := by
  have h0 : Allowed 0 := ⟨0, 0, by norm_num⟩
  have h1 : Allowed 1 := ⟨1, 0, by norm_num⟩
  exact ⟨meaning_allowed h1 h0 t, meaning_allowed h0 h1.neg t,
    meaning_allowed h1.neg h1 t, meaning_allowed h1 h1.neg t⟩

/-- Successful translation alone suffices, independently of consistency. -/
theorem translated_allowed {raw : List Char} {f : Flux} (h : translate raw = some f) :
    Allowed (eval (1 : ℝ) 0 f) ∧ Allowed (eval (0 : ℝ) (-1) f) ∧
    Allowed (eval (-1 : ℝ) 1 f) ∧ Allowed (eval (1 : ℝ) (-1) f) := by
  obtain ⟨t, _, _, _, he⟩ := Text.sound h
  simp only [he]
  exact four_allowed t

theorem not_allowed_seventeen_elevenths : ¬ Allowed (17 / 11) := by
  rintro ⟨z, n, hz⟩
  have he : (17 : ℝ) * 210 ^ n = 11 * z := by
    rw [← hz]
    ring
  have hi : (17 : ℤ) * 210 ^ n = 11 * z := by exact_mod_cast he
  have hm := ((show (210 : ℤ) ≡ 1 [ZMOD 11] by decide).pow n).mul_left 17
  rw [hi, one_pow, mul_one] at hm
  have h0 := (show (11 : ℤ) ≡ 0 [ZMOD 11] by decide).mul_right z
  rw [zero_mul] at h0
  exact (by decide : ¬ (0 : ℤ) ≡ 17 [ZMOD 11]) (h0.symm.trans hm)

theorem translated_fourth_ne {raw : List Char} {f : Flux} (h : translate raw = some f) :
    eval (1 : ℝ) (-1) f ≠ 17 / 11 := by
  intro he
  exact not_allowed_seventeen_elevenths (he ▸ (translated_allowed h).2.2.2)

/-- A consistent rational-scale Flux attaining the excluded fourth value. -/
theorem flux_example :
    let f : Flux := .add (.scale (1/2) (.mul .L .R)) (.scale (45/44) (.sub .L .R))
    (∀ u : ℝ, eval u u f = u ^ 2 / 2) ∧ eval (1 : ℝ) (-1) f = 17 / 11 := by
  constructor
  · intro u
    norm_num [eval]
    ring
  · norm_num [eval]

-- Parentheses put an arbitrary expression back in an operand position.
private abbrev Expr := Tree .expr
private def atom (a : Tree .atom) : Expr := .ofTerm (.ofPower (.ofAtom a))
private def asTerm (a : Expr) : Tree .term := .ofPower (.ofAtom (.paren a))
private def plus (a b : Expr) : Expr := .add a (asTerm b)
private def minus (a b : Expr) : Expr := .sub a (asTerm b)
private def times (a b : Expr) : Expr := .ofTerm (.mul (asTerm a) (.ofAtom (.paren b)))
private def zero : Expr := minus (atom .left) (atom .left)
private def pos (a : Expr) : Expr := atom (.max a zero)

private def copies (t : Expr) : ℕ → Expr
  | 0 => zero
  | m + 1 => plus (copies t m) t

private theorem meaning_copies (t : Expr) (m : ℕ) (p q : ℝ) :
    Tree.meaning p q (copies t m) = m * Tree.meaning p q t := by
  induction m with
  | zero => simp [copies, zero, minus, atom, asTerm, Tree.meaning]
  | succ m ih => simp [copies, plus, asTerm, Tree.meaning, ih, add_mul]

private def shrink (t : Tree .term) : ℕ → Tree .term
  | 0 => t
  | n + 1 =>
    let a := (shrink t n).div ⟨2, by decide⟩
    let b := a.div ⟨3, by decide⟩
    let c := b.div ⟨5, by decide⟩
    c.div ⟨7, by decide⟩

private theorem meaning_shrink (t : Tree .term) (n : ℕ) (p q : ℝ) :
    Tree.meaning p q (shrink t n) = Tree.meaning p q t / 210 ^ n := by
  induction n with
  | zero => simp [shrink]
  | succ n ih =>
    simp only [shrink, Tree.meaning, ih, pow_succ, ← div_div]
    push_cast
    ring

/-- Scale any expression pointwise, using no literal atoms. -/
theorem scale_exists (hx : Allowed x) (t : Tree .expr) :
    ∃ s : Tree .expr, ∀ p q : ℝ, Tree.meaning p q s = x * Tree.meaning p q t := by
  obtain ⟨z, n, hz⟩ := hx
  obtain ⟨u, hu⟩ : ∃ u : Expr, ∀ p q : ℝ, Tree.meaning p q u = z * Tree.meaning p q t := by
    cases z with
    | ofNat m =>
      exact ⟨copies t m, fun p q => by simpa using meaning_copies t m p q⟩
    | negSucc m =>
      refine ⟨minus zero (copies t (m + 1)), fun p q => ?_⟩
      simp [minus, zero, atom, asTerm, Tree.meaning, meaning_copies]
      ring
  refine ⟨.ofTerm (shrink (asTerm u) n), fun p q => ?_⟩
  rw [Tree.meaning, meaning_shrink, div_eq_iff (pow_ne_zero n (by norm_num : (210 : ℝ) ≠ 0))]
  change Tree.meaning p q u = _
  rw [hu, ← hz]
  ring

private theorem Allowed.half (hx : Allowed x) : Allowed (x / 2) := by
  simpa using hx.div_digit ⟨2, by decide⟩

/-- The four functions inside the parentheses are supported on distinct
observations. The common factor p - q removes every correction at p = q. -/
private theorem interpolate {w k : ℝ} (hx : Allowed x) (hy : Allowed y)
    (hw : Allowed w) (hk : Allowed k) :
    ∃ t : Tree .expr, ∀ p q : ℝ, Tree.meaning p q t =
      p * q / 2 + (p - q) * (x * max (p + q) 0 + y * max (0 - (p + q)) 0 -
        (w + 1/2) / 2 * max q 0 + (k + 1/2) / 2 * (max p 0 - max (p + q) 0)) := by
  have h : Allowed (1/2) := ⟨105, 1, by norm_num⟩
  let l := atom .left
  let r := atom .right
  let s := plus l r
  obtain ⟨a, ha⟩ := scale_exists hx (pos s)
  obtain ⟨b, hb⟩ := scale_exists hy (pos (minus zero s))
  obtain ⟨c, hc⟩ := scale_exists (hw.add h).half (pos r)
  obtain ⟨d, hd⟩ := scale_exists (hk.add h).half (minus (pos l) (pos s))
  let base : Expr := .ofTerm (.div (asTerm (times l r)) ⟨2, by decide⟩)
  refine ⟨plus base (times (minus l r) (plus (minus (plus a b) c) d)), fun p q => ?_⟩
  simp [base, l, r, s, plus, minus, times, pos, zero, atom, asTerm,
    Tree.meaning, ha, hb, hc, hd]

/-- Exact simultaneous range for grammar trees consistent on the full real diagonal. -/
theorem four_iff (x y w k : ℝ) :
    (∃ t : Tree .expr, (∀ u : ℝ, Tree.meaning u u t = u ^ 2 / 2) ∧
      Tree.meaning 1 0 t = x ∧ Tree.meaning 0 (-1) t = y ∧
      Tree.meaning (-1) 1 t = w ∧ Tree.meaning 1 (-1) t = k) ↔
    Allowed x ∧ Allowed y ∧ Allowed w ∧ Allowed k := by
  constructor
  · rintro ⟨t, _, rfl, rfl, rfl, rfl⟩
    exact four_allowed t
  · rintro ⟨hx, hy, hw, hk⟩
    obtain ⟨t, ht⟩ := interpolate hx hy hw hk
    refine ⟨t, fun u => ?_, ?_, ?_, ?_, ?_⟩
    · simp [ht, pow_two]
    all_goals norm_num [ht, max_def] <;> ring

end NumSpec.Text.Values
