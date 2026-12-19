/-! Synthesize a certified rational flux from four values at unit scale. -/

namespace NumSpec.Rigidity.Synthesis

open Inverse (axis mixed budget)
open Language (Atom Quadratic)
open Rays (Certificate)

private def X : Flux := .max .L (.sub .L .L)
private def Y : Flux := .max (.scale (-1) .R) (.sub .L .L)

private theorem atomX : Atom X := .max .L .zero
private theorem atomY : Atom Y := .max (.neg .R) .zero

private def smaller : Flux := .scale (-1) (.max (.scale (-1) X) (.scale (-1) Y))

private theorem atomSmaller : Atom smaller := .neg (.max (.neg atomX) (.neg atomY))

private def liftTerm (x y : Flux) : Flux :=
  .scale (1/2) (.sub (.square y) (.square (.max (.sub y x) (.sub .L .L))))

private theorem lift_quadratic {x y : Flux} (hx : Atom x) (hy : Atom y) :
    Quadratic (liftTerm x y) :=
  .scale _ (.sub (.square (.atom hy)) (.square (.posSub hy hx)))

-- Compile the swapped joint corrections at (-q,-p). The symmetric term stays fixed.
private def reflectedBase (d a b z : ℚ) : Flux :=
  let u := min z (d - b)
  let base := Flux.scale (1/2) (.add (.square X) (.square Y))
  .add (.add base (Inverse.correction b u (.scale (-1) .R) (.scale (-1) .L)))
    (Inverse.correction a (z - u) .L .R)

private theorem reflected_quadratic (d a b z : ℚ) : Quadratic (reflectedBase d a b z) :=
  .add (.add (.scale _ (.add (.square (.atom atomX)) (.square (.atom atomY))))
    (Inverse.correction_quadratic _ _ (.neg .R) (.neg .L)))
    (Inverse.correction_quadratic _ _ .L .R)

private theorem eval_reflected (d a b z : ℚ) (p q : ℝ) :
    eval p q (reflectedBase d a b z) = Joint.flux d b a z (-q) (-p) := by
  simp [reflectedBase, X, Y, Inverse.correction, Inverse.gap, Inverse.pos, eval,
    Joint.flux, Joint.H, Joint.G, Sharp.E, Sharp.P]
  ring

private def core (a b z j : ℚ) : Flux :=
  let d := budget a b z
  let total := (1 + a) / 2 + (1 + b) / 2
  if j ≤ total then
    .sub (Inverse.compile d a b z) (.scale (total - j) (.square smaller))
  else if b ≤ a then
    .add (Inverse.compile d a b z) (.scale (2 * (j - total)) (liftTerm X Y))
  else
    .add (reflectedBase d a b z) (.scale (2 * (j - total)) (liftTerm Y X))

private theorem core_quadratic (a b z j : ℚ) : Quadratic (core a b z j) := by
  dsimp only [core]
  split
  · exact .sub (Inverse.compile_quadratic ..) (.scale _ (.square (.atom atomSmaller)))
  split
  · exact .add (Inverse.compile_quadratic ..) (.scale _ (lift_quadratic atomX atomY))
  · exact .add (reflected_quadratic ..) (.scale _ (lift_quadratic atomY atomX))

private theorem eval_smaller (p q : ℝ) :
    eval p q smaller = min (Sharp.P p) (Sharp.P (-q)) := by
  simp [smaller, X, Y, eval, Sharp.P]
  rcases le_total (max p 0) (max (-q) 0) with h | h
  · rw [min_eq_left h, max_eq_left (neg_le_neg h), neg_neg]
  · rw [min_eq_right h, max_eq_right (neg_le_neg h), neg_neg]

private theorem eval_lift (p q : ℝ) (x y : Flux) :
    eval p q (liftTerm x y) = (eval p q y ^ 2 - Sharp.P (eval p q y - eval p q x) ^ 2) / 2 := by
  simp [liftTerm, eval, Sharp.P]
  ring

private theorem cast_budget (a b z : ℚ) : (budget a b z : ℝ) = Four.D a b z := by
  simp [budget, Four.D]

private theorem eval_core (a b z j : ℚ) (p q : ℝ) :
    eval p q (core a b z j) = Explicit.core a b z j p q := by
  have ht : j ≤ (1 + a) / 2 + (1 + b) / 2 ↔
      (j : ℝ) ≤ (1 + (a : ℝ)) / 2 + (1 + (b : ℝ)) / 2 := by norm_cast
  have hab : b ≤ a ↔ (b : ℝ) ≤ (a : ℝ) := by norm_cast
  dsimp only [core, Explicit.core]
  by_cases h : j ≤ (1 + a) / 2 + (1 + b) / 2
  · rw [if_pos h, if_pos (ht.mp h)]
    simp [eval, Inverse.eval_compile, cast_budget, eval_smaller, Explicit.lowered]
  rw [if_neg h, if_neg (mt ht.mpr h)]
  by_cases g : b ≤ a
  · rw [if_pos g, if_pos (hab.mp g)]
    simp [eval, Inverse.eval_compile, cast_budget, eval_lift, X, Y, Sharp.P,
      Explicit.raised, Explicit.K]
  · rw [if_neg g, if_neg (mt hab.mpr g)]
    simp [eval, eval_reflected, cast_budget, eval_lift, X, Y, Sharp.P,
      reflect, Explicit.raised, Explicit.K]

private def penalty (a b z : ℚ) := max z (|a - b| - 1) / 2

/-- Compile normalized parameters. Only the excess beyond the cap uses a product. -/
def compile (a b z k : ℚ) : Flux :=
  let j := min k (1 + budget a b z - penalty a b z)
  .add (core a b z j) (.scale (k - j) (.mul X Y))

theorem compile_quadratic (a b z k : ℚ) : Quadratic (compile a b z k) :=
  .add (core_quadratic ..) (.scale _ (.mul (.atom atomX) (.atom atomY)))

theorem eval_compile (a b z k : ℚ) (p q : ℝ) :
    eval p q (compile a b z k) = Explicit.flux a b z k p q := by
  simp [compile, eval, eval_core, cast_budget, penalty, X, Y,
    Explicit.flux, Explicit.cap, Four.m, Sharp.P]

def candidate (A B C W : ℚ) := compile (axis A) (axis B) (mixed C) W

def optimum (A B C W : ℚ) :=
  let a := axis A
  let b := axis B
  let z := mixed C
  1 / max (1 + budget a b z) (W + penalty a b z)

abbrev Admissible (A B C W : ℚ) : Prop :=
  1/2 ≤ A ∧ 1/2 ≤ B ∧ C ≤ 0 ∧ max A B ≤ W

/-- Discovery supplies the entire certificate, including its radius. -/
def synthesize (A B C W : ℚ) : Option (Flux × Certificate) :=
  if Admissible A B C W then
    let f := candidate A B C W
    match Discover.burgers f with
    | .accepted d => some (f, d)
    | _ => none
  else none

def observe (f : Flux) : ℚ × ℚ × ℚ × ℚ :=
  (eval 1 0 f, eval 0 (-1) f, eval (-1) 1 f, eval 1 (-1) f)

def Matches (F : ℝ → ℝ → ℝ) (A B C W : ℚ) : Prop :=
  Inverse.Matches F A B C ∧ F 1 (-1) = W

variable {A B C W : ℚ} {F : ℝ → ℝ → ℝ}

theorem matches_iff_values :
    Matches F A B C W ↔ Joint.Values F 1 (axis A) (axis B) (mixed C) ∧
      F 1 (-1) = (W : ℝ) * 1 ^ 2 := by
  simp [Matches, Inverse.matches_iff_values]

theorem observe_iff {f : Flux} :
    observe f = (A, B, C, W) ↔ Matches (fun p q => eval p q f) A B C W := by
  have cast (p q v : ℚ) : eval p q f = v ↔ eval (p : ℝ) (q : ℝ) f = v := by
    rw [eval_cast, Rat.cast_inj]
  simp only [observe, Prod.mk.injEq, Matches, Inverse.Matches, cast, Rat.cast_one,
    Rat.cast_neg, Rat.cast_zero, and_assoc]

theorem admissible_iff :
    Admissible A B C W ↔ 0 ≤ (axis A : ℝ) ∧ 0 ≤ (axis B : ℝ) ∧
      0 ≤ (mixed C : ℝ) ∧ Four.L (axis A) (axis B) ≤ W := by
  unfold Admissible Four.L
  norm_cast
  simp only [axis, mixed, max_le_iff]
  constructor <;> rintro ⟨ha, hb, hc, hw, hw'⟩ <;> refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> linarith

theorem cast_optimum :
    (optimum A B C W : ℝ) = 1 / Four.M (axis A) (axis B) (mixed C) W := by
  simp [optimum, cast_budget, penalty, Four.M, Four.m]

theorem upper_bound (h : Admissible A B C W) {c : ℝ}
    (hf : Consistent F) (hm : Matches F A B C W) (hc : UnderCFL F c) :
    c ≤ (optimum A B C W : ℝ) := by
  obtain ⟨ha, hb, hz, hl⟩ := admissible_iff.mp h
  rw [cast_optimum]
  exact (Four.radius_isGreatest zero_lt_one ha hb hz hl).2
    ⟨F, hf, hc, matches_iff_values.mp hm⟩

theorem candidate_spec (h : Admissible A B C W) :
    let f := candidate A B C W
    let G : ℝ → ℝ → ℝ := fun p q => eval p q f
    Consistent G ∧ observe f = (A, B, C, W) ∧ 0 < (optimum A B C W : ℝ) ∧
      UnderCFL G (optimum A B C W) := by
  obtain ⟨ha, hb, hz, hl⟩ := admissible_iff.mp h
  obtain ⟨hf, hc, hv⟩ := Explicit.flux_spec ha hb hz hl
  have eq : (fun p q : ℝ => eval p q (candidate A B C W)) =
      Explicit.flux (axis A) (axis B) (mixed C) W :=
    funext fun p => funext fun q => eval_compile _ _ _ _ p q
  dsimp only
  rw [observe_iff, eq, cast_optimum]
  exact ⟨hf, matches_iff_values.mpr (hv 1 zero_lt_one), Four.radius_pos ha, hc⟩

/-- The returned certificate checks the compiled tree at the greatest possible radius. -/
structure Solution (A B C W : ℚ) (f : Flux) (d : Certificate) : Prop where
  quadratic : Quadratic f
  accepted : Discover.burgers f = .accepted d
  checked : Discover.FiniteSpec f d
  certified : Center.certify f d = true
  agreement : ∀ p q : ℝ, eval p q f = Explicit.flux (axis A) (axis B) (mixed C) W p q
  consistent : Consistent (fun p q => eval p q f)
  observations : observe f = (A, B, C, W)
  radius : d.radius = optimum A B C W
  positive : 0 < (d.radius : ℝ)
  monotone : UnderCFL (fun p q => eval p q f) d.radius
  optimal : ∀ {G : ℝ → ℝ → ℝ} {c : ℝ},
    Consistent G → Matches G A B C W → UnderCFL G c → c ≤ (d.radius : ℝ)

theorem synthesize_complete (h : Admissible A B C W) :
    ∃ d, synthesize A B C W = some (candidate A B C W, d) ∧
      Solution A B C W (candidate A B C W) d := by
  let f := candidate A B C W
  have hq : Quadratic f := compile_quadratic ..
  obtain ⟨hf, ho, hp, hc⟩ := candidate_spec h
  obtain ⟨d, he, _, hs⟩ := Discover.of_quadratic hq hf
  have accept := Discover.accepted_iff.mpr ⟨he, hf⟩
  have result : synthesize A B C W = some (f, d) := by
    change Discover.burgers (candidate A B C W) = .accepted d at accept
    simp only [synthesize, if_pos h, accept, f]
  -- Discovery is sharp for this tree. Four bounds every matching real flux.
  have mono := (underCFL_eval_iff f d.radius).mpr
    ((hs.sharp.1 _ (by exact_mod_cast hs.nonneg)).mpr le_rfl)
  have lo := (hs.sharp.1 _ hp.le).mp ((underCFL_eval_iff f _).mp hc)
  have hi := upper_bound h hf (observe_iff.mp ho) mono
  have eq : d.radius = optimum A B C W := Rat.cast_injective (le_antisymm hi lo)
  refine ⟨d, result, hq, accept, hs, hs.certified, eval_compile _ _ _ _, hf, ho,
    eq, hp.trans_le lo, mono, ?_⟩
  intro G c hg hm hmono
  exact (upper_bound h hg hm hmono).trans lo

theorem synthesize_sound {f : Flux} {d : Certificate}
    (he : synthesize A B C W = some (f, d)) : Solution A B C W f d := by
  by_cases h : Admissible A B C W
  · obtain ⟨k, hk, hs⟩ := synthesize_complete h
    rw [hk] at he
    cases he
    exact hs
  · simp [synthesize, h] at he

theorem rejected_iff :
    synthesize A B C W = none ↔
      ¬ ∃ (F : ℝ → ℝ → ℝ) (c : ℝ), 0 < c ∧ Consistent F ∧ Matches F A B C W ∧
        UnderCFL F c := by
  constructor
  · rintro hn ⟨F, c, hp, hf, hm, hc⟩
    have h : Admissible A B C W := admissible_iff.mpr
      ((Four.positive_iff zero_lt_one).mp ⟨c, hp, F, hf, hc, matches_iff_values.mp hm⟩)
    obtain ⟨d, hd, _⟩ := synthesize_complete h
    rw [hn] at hd
    contradiction
  · intro hn
    cases he : synthesize A B C W with
    | none => rfl
    | some pair =>
      obtain ⟨f, d⟩ := pair
      have hs := synthesize_sound he
      exact (hn ⟨_, _, hs.positive, hs.consistent, observe_iff.mp hs.observations, hs.monotone⟩).elim

end NumSpec.Rigidity.Synthesis
