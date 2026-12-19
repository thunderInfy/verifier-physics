/-! Digit-division spellings that preserve the sector analysis of a flux. -/

namespace NumSpec.Spelling

open Text
open Text.Values (Allowed)
open Rays (Line linear quadratic both)

/-- Literal-free syntax with all scale factors in ℤ[1/210]. -/
def Spellable : Flux → Prop
  | .lit _ => False
  | .L | .R => True
  | .add f g | .sub f g | .mul f g | .max f g => Spellable f ∧ Spellable g
  | .square f | .abs f => Spellable f
  | .scale k f => Allowed k ∧ Spellable f

/-- Both partial analyses must also agree when a line pair fails to resolve. -/
structure Preserves (g f : Flux) : Prop where
  values : ∀ p q : ℝ, eval p q g = eval p q f
  lines : ∀ p q : Line, linear p q g = linear p q f
  forms : ∀ p q : Line, quadratic p q g = quadratic p q f

private def Rep (f : Flux) := ∃ t : Tree .expr, Preserves t.compile f

-- Subtract the operand from itself. A fixed linear zero would lose quadratic
-- resolution, and an independently resolved zero could hide failure.
private theorem natural {f : Flux} (hf : Rep f) (m : ℕ) : Rep (.scale m f) := by
  obtain ⟨t, h⟩ := hf
  induction m with
  | zero =>
    refine ⟨Values.minus t t, ?_, ?_, ?_⟩
    · intro p q
      simp [Values.minus, Values.asTerm, Tree.compile, eval]
    · intro p q
      cases he : linear p q f <;>
        simp [Values.minus, Values.asTerm, Tree.compile, linear, h.lines, he, both]
    · intro p q
      cases he : quadratic p q f <;>
        simp [Values.minus, Values.asTerm, Tree.compile, quadratic, h.forms, he, both, Rays.minus]
  | succ m ih =>
    obtain ⟨u, hu⟩ := ih
    refine ⟨Values.plus u t, ?_, ?_, ?_⟩
    · intro p q
      simp [Values.plus, Values.asTerm, Tree.compile, eval, hu.values, h.values, add_mul]
    · intro p q
      cases he : linear p q f <;>
        simp [Values.plus, Values.asTerm, Tree.compile, linear, hu.lines, h.lines, he, both, add_mul]
    · intro p q
      cases he : quadratic p q f <;>
        simp [Values.plus, Values.asTerm, Tree.compile, quadratic, hu.forms, h.forms, he, both,
          add_mul]

private theorem integer {f : Flux} (hf : Rep f) (z : ℤ) : Rep (.scale z f) := by
  cases z with
  | ofNat m => simpa using natural hf m
  | negSucc m =>
    obtain ⟨u, hu⟩ := natural hf 0
    obtain ⟨v, hv⟩ := natural hf (m + 1)
    refine ⟨Values.minus u v, ?_, ?_, ?_⟩
    · intro p q
      simp [Values.minus, Values.asTerm, Tree.compile, eval, hu.values, hv.values]
      ring
    · intro p q
      cases he : linear p q f <;>
        simp [Values.minus, Values.asTerm, Tree.compile, linear, hu.lines, hv.lines, he, both]
      exact ⟨by ring, by ring⟩
    · intro p q
      cases he : quadratic p q f <;>
        simp [Values.minus, Values.asTerm, Tree.compile, quadratic, hu.forms, hv.forms, he, both,
          Rays.minus]
      exact ⟨by ring, by ring, by ring⟩

private theorem divide {f : Flux} {k : ℚ} (h : Rep (.scale k f)) :
    Rep (.scale (k / 210) f) := by
  obtain ⟨t, ht⟩ := h
  refine ⟨.ofTerm (Values.shrink (Values.asTerm t) 1), ?_, ?_, ?_⟩
  · intro p q
    simp [Values.shrink, Values.asTerm, Tree.compile, eval, ht.values]
    ring
  · intro p q
    cases he : linear p q f <;>
      simp [Values.shrink, Values.asTerm, Tree.compile, linear, ht.lines, he]
    exact ⟨by ring, by ring⟩
  · intro p q
    cases he : quadratic p q f <;>
      simp [Values.shrink, Values.asTerm, Tree.compile, quadratic, ht.forms, he]
    exact ⟨by ring, by ring, by ring⟩

private theorem scale {f : Flux} {k : ℚ} (hk : Allowed k) (hf : Rep f) :
    Rep (.scale k f) := by
  obtain ⟨z, n, hz⟩ := hk
  have eq : k = z / (210 : ℚ) ^ n := by
    apply (eq_div_iff (pow_ne_zero n (by norm_num : (210 : ℚ) ≠ 0))).mpr
    exact_mod_cast hz
  rw [eq]
  clear eq hz
  induction n with
  | zero => simpa using integer hf z
  | succ n ih =>
    rw [pow_succ, ← div_div]
    exact divide ih

/-- Every spellable flux has a tree with identical real and symbolic evaluations. -/
theorem represent {f : Flux} (hf : Spellable f) :
    ∃ t : Tree .expr, Preserves t.compile f := by
  induction f <;> simp only [Spellable] at hf
  case L => exact ⟨Values.atom .left, fun _ _ => rfl, fun _ _ => rfl, fun _ _ => rfl⟩
  case R => exact ⟨Values.atom .right, fun _ _ => rfl, fun _ _ => rfl, fun _ _ => rfl⟩
  case scale ih => exact scale hf.1 (ih hf.2)
  case square ih =>
    obtain ⟨t, ht⟩ := ih hf
    refine ⟨.ofTerm (.ofPower (.square (.paren t))), ?_⟩
    constructor <;> intro p q <;> simp [Tree.compile, eval, linear, quadratic, ht.values, ht.lines]
  case abs ih =>
    obtain ⟨t, ht⟩ := ih hf
    refine ⟨Values.atom (.abs t), ?_⟩
    constructor <;> intro p q <;>
      simp [Values.atom, Tree.compile, eval, linear, quadratic, ht.values, ht.lines]
  all_goals
    rename_i f g ih ig
    obtain ⟨t, ht⟩ := ih hf.1
    obtain ⟨u, hu⟩ := ig hf.2
  case' add => refine ⟨Values.plus t u, ?_⟩
  case' sub => refine ⟨Values.minus t u, ?_⟩
  case' mul => refine ⟨Values.times t u, ?_⟩
  case' max => refine ⟨Values.atom (.max t u), ?_⟩
  all_goals
    constructor <;> intro p q <;>
      simp [Values.plus, Values.minus, Values.times, Values.atom, Values.asTerm, Tree.compile,
        eval, linear, quadratic, ht.values, hu.values, ht.lines, hu.lines, ht.forms, hu.forms]

end NumSpec.Spelling

namespace NumSpec.Spelling.Preserves

open Rigidity (underCFL_eval_iff)

variable {g f : Flux}

theorem polynomial (h : Preserves g f) (rev i j first : Bool) :
    Sectors.polynomial g rev i j first = Sectors.polynomial f rev i j first := by
  simp only [Sectors.polynomial, h.forms]

theorem coefficients (h : Preserves g f) (rev i j first : Bool) :
    Sectors.coefficients g rev i j first = Sectors.coefficients f rev i j first := by
  rw [Sectors.coefficients, Sectors.coefficients, h.polynomial]

theorem resolved_iff (h : Preserves g f) : Classify.Resolved g ↔ Classify.Resolved f := by
  simp only [Classify.Resolved, h.coefficients]

/-- Transfer acceptance via the sector table, then compare sharp real thresholds. -/
theorem accepted (h : Preserves g f) {d : Rays.Certificate}
    (hd : Discover.burgers f = .accepted d) :
    ∃ e, Discover.burgers g = .accepted e ∧ e.radius = d.radius ∧
      Center.certify g e = true := by
  obtain ⟨hr, hc⟩ := Discover.accepts_iff.mp ⟨d, hd⟩
  obtain ⟨e, he⟩ := Discover.accepts_iff.mpr
    ⟨h.resolved_iff.mpr hr, fun x => (h.values x x).trans (hc x)⟩
  have sf := (Discover.burgers_spec hd).2.2
  have sg := (Discover.burgers_spec he).2.2
  refine ⟨e, he, ?_, sg.certified⟩
  have eq : (fun p q : ℝ => eval p q g) = (fun p q => eval p q f) :=
    funext fun p => funext (h.values p)
  have same (c : ℝ) (hc : 0 ≤ c) : c ≤ (e.radius : ℝ) ↔ c ≤ (d.radius : ℝ) := by
    rw [← sg.sharp.1 c hc, ← sf.sharp.1 c hc, ← underCFL_eval_iff, ← underCFL_eval_iff, eq]
  exact Rat.cast_injective (le_antisymm
    ((same _ (by exact_mod_cast sg.nonneg)).mp le_rfl)
    ((same _ (by exact_mod_cast sf.nonneg)).mpr le_rfl))

end NumSpec.Spelling.Preserves

namespace NumSpec.Rigidity.Synthesis

open Spelling (Spellable)
open Inverse (axis mixed budget)
open Text.Values (Allowed)
open Text.Optimal (one two)

private theorem core_spellable {a b z j : ℚ} (ha : Allowed a) (hb : Allowed b)
    (hz : Allowed z) (hj : Allowed j) : Spellable (core a b z j) := by
  have hd : Allowed (budget a b z) := by
    simpa [budget] using (ha.max hb).max ((ha.add hb).add hz).half
  have half : Allowed (2 : ℝ)⁻¹ := by simpa only [one_div] using one.half
  have total := ((one.add ha).half).add (one.add hb).half
  have left := hz.min (hd.sub ha)
  have right := hz.min (hd.sub hb)
  dsimp only [core]
  split
  all_goals try split
  all_goals
    simp [Inverse.compile, reflectedBase, Inverse.correction, Inverse.gap, Inverse.pos,
      smaller, liftTerm, X, Y, Spellable, ha, hb, left, right, hz.sub left, hz.sub right,
      one.neg, half, total.sub hj, two.mul (hj.sub total)]

/-- No admissibility assumption is needed for the coefficient calculation. -/
theorem candidate_spellable {A B C W : ℚ} (ha : Allowed A) (hb : Allowed B)
    (hc : Allowed C) (hw : Allowed W) : Spellable (candidate A B C W) := by
  have aux {a b z k : ℚ} (ha : Allowed a) (hb : Allowed b) (hz : Allowed z)
      (hk : Allowed k) : Spellable (compile a b z k) := by
    have hd : Allowed (budget a b z) := by
      simpa [budget] using (ha.max hb).max ((ha.add hb).add hz).half
    have hp : Allowed (penalty a b z) := by
      simpa [penalty] using (hz.max ((ha.sub hb).abs.sub one)).half
    let j := min k (1 + budget a b z - penalty a b z)
    have hj : Allowed j := by simpa [j] using hk.min ((one.add hd).sub hp)
    have hdiff : Allowed ((k - j : ℚ) : ℝ) := by simpa using hk.sub hj
    refine ⟨core_spellable ha hb hz hj, hdiff, ?_⟩
    simp [Spellable, X, Y, one.neg]
  exact aux (by simpa [axis] using (two.mul ha).sub one)
    (by simpa [axis] using (two.mul hb).sub one)
    (by simpa [mixed] using two.neg.mul hc) hw

/-- The spellings of successful candidates can retain discovery and certification
at the original radius exactly for the allowed four observations. -/
theorem checked_spelling_iff {A B C W : ℚ} {f : Flux} {d : Rays.Certificate}
    (he : synthesize A B C W = some (f, d)) :
    Allowed A ∧ Allowed B ∧ Allowed C ∧ Allowed W ↔
      ∃ t : Text.Tree .expr, Text.translate t.spell = some t.compile ∧
        (∀ p q : ℝ, eval p q t.compile = eval p q f) ∧
        ∃ d', Discover.burgers t.compile = .accepted d' ∧ d'.radius = d.radius ∧
          Center.certify t.compile d' = true := by
  constructor
  · rintro ⟨ha, hb, hc, hw⟩
    have had : Admissible A B C W := by
      by_contra hn
      simp [synthesize, hn] at he
    obtain ⟨e, he', hs⟩ := synthesize_complete had
    rw [he'] at he
    cases he
    obtain ⟨t, ht⟩ := Spelling.represent (candidate_spellable ha hb hc hw)
    exact ⟨t, Text.translate_spell t, ht.values, ht.accepted hs.accepted⟩
  · rintro ⟨t, _, ht, _⟩
    exact (tree_iff he).mp ⟨t, fun p q => (t.correct p q).symm.trans (ht p q)⟩

end NumSpec.Rigidity.Synthesis
