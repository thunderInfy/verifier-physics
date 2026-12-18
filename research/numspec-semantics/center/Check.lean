namespace NumSpec.Center

open Sectors (sign side coefficients polynomial slope weights weights_valid polynomial_sound polySecant)
open Rays (Line blend blend_le)

/-- The columns index center magnitudes zero and one, respectively.
    The axis has magnitude one only in the first-dominant triangle.
    The diagonal always has magnitude one. -/
def endpoints (f : Flux) (rev i : Bool) : Line :=
  let bits := [false, true]
  bits.foldl (fun m j =>
    bits.foldl (fun n first =>
      match coefficients f rev i j first with
      | none => n
      | some (u, v) =>
        if first then (n.1, max n.2 (max u v)) else (max n.1 u, max n.2 v)) m) (0, 0)

abbrev Bounds := Bool → Bool → ℚ

def candidate (f : Flux) (rev : Bool) : Bounds := fun i e =>
  if e then (endpoints f rev i).2 else (endpoints f rev i).1

private def within (M : Bool → ℚ) (first : Bool) : Option Line → Bool
  | none => false
  | some (u, v) => decide (0 ≤ u ∧ u ≤ M first ∧ 0 ≤ v ∧ v ≤ M true)

/-- Recheck both columns independently of how they were computed. -/
def check (f : Flux) (rev : Bool) (M : Bounds) : Bool :=
  decide (∀ i e, 0 ≤ M i e) &&
  decide (∀ i j first, within (M i) first (coefficients f rev i j first) = true)

noncomputable def envelope (M : Bounds) (i : Bool) (s m : ℝ) : ℝ :=
  (M i false : ℝ) * (s - m) + M i true * m

structure Bound (g : ℝ → ℝ → ℝ) (M : Bounds) : Prop where
  nonneg : ∀ i e, 0 ≤ (M i e : ℝ)
  piece : ∀ (i j : Bool) (s a b y : ℝ), 0 ≤ a → a ≤ b → b ≤ s → 0 ≤ y → y ≤ s →
    (b ≤ y ∨ y ≤ a) →
    let d := (sign i : ℝ) * (g (sign i * b) (sign j * y) - g (sign i * a) (sign j * y))
    0 ≤ d ∧ d ≤ envelope M i s ((a+b)/2) * (b-a)

/-- The unused weight s − (u + v) is at the origin, whose slope is zero. -/
private theorem midpoint {first i : Bool} {m y s : ℝ} {M : Bounds} {l : Line}
    (h : within (M i) first (some l) = true) (h0 : 0 ≤ (M i false : ℝ))
    (hu : 0 ≤ (weights first m y).1) (hv : 0 ≤ (weights first m y).2)
    (hs : (weights first m y).1 + (weights first m y).2 ≤ s) :
    let w := weights first m y
    0 ≤ blend w.1 w.2 l ∧ blend w.1 w.2 l ≤ envelope M i s m := by
  obtain ⟨hu₀, hu₁, hv₀, hv₁⟩ := of_decide_eq_true h
  constructor
  · simpa [blend] using blend_le hu hv (a := (0, 0)) (b := l) ⟨hu₀, hv₀⟩
  · apply (blend_le hu hv (a := l) (b := (M i first, M i true)) ⟨hu₁, hv₁⟩).trans
    have slack := mul_nonneg h0 (sub_nonneg.mpr hs)
    cases first <;> simp [weights, blend, envelope] at slack ⊢ <;> linarith only [slack]

theorem sound {f : Flux} {rev : Bool} {M : Bounds} (h : check f rev M = true) :
    Bound (side f rev) M := by
  simp only [check, Bool.and_eq_true, decide_eq_true_eq] at h
  have hn (i e : Bool) : 0 ≤ (M i e : ℝ) := by exact_mod_cast h.1 i e
  refine ⟨hn, ?_⟩
  intro i j s a b y ha hab hb hy hys horder
  obtain ⟨first, ha', hb'⟩ : ∃ first : Bool,
      (if first then y ≤ a else a ≤ y) ∧ (if first then y ≤ b else b ≤ y) := by
    rcases horder with hby | hya
    · exact ⟨false, hab.trans hby, hby⟩
    · exact ⟨true, hya, hya.trans hab⟩
  have hc := h.2 i j first
  unfold coefficients at hc
  cases hp : polynomial f rev i j first with
  | none => simp [hp, within] at hc
  | some c =>
    rw [hp, Option.map_some] at hc
    obtain ⟨hau, hav, _⟩ := weights_valid ha (hab.trans hb) hy hys ha'
    obtain ⟨hbu, hbv, _⟩ := weights_valid (ha.trans hab) hb hy hys hb'
    have hmid : if first then y ≤ (a+b)/2 else (a+b)/2 ≤ y := by
      cases first <;> simp at ha' hb' ⊢ <;> linarith only [ha', hb']
    obtain ⟨hu, hv, hs⟩ := weights_valid (by linarith only [ha, hab])
      (by linarith only [hab, hb]) hy hys hmid
    obtain ⟨hlo, hhi⟩ := midpoint hc (hn i false) hu hv hs
    dsimp only
    rw [polynomial_sound hp hbu hbv, polynomial_sound hp hau hav, polySecant]
    exact ⟨mul_nonneg hlo (sub_nonneg.mpr hab),
      mul_le_mul_of_nonneg_right hhi (sub_nonneg.mpr hab)⟩

#print axioms sound

end NumSpec.Center
