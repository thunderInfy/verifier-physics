/- Append after Checker.lean, Common.lean (in a noncomputable section) and
   rays/Evaluate.lean, with Mathlib.Tactic.Linarith imported. -/
namespace NumSpec.Sectors

open Rays (Line Quad quadratic quadratic_sound blend blend_le form)

/-- The two columns are the axis and diagonal generators. With `first = true`
    the first magnitude is larger, allowing equality on the diagonal. -/
def generators (i j first : Bool) : Line × Line :=
  ((if first then sign i else 0, sign i), (if first then 0 else sign j, sign j))

def polynomial (f : Flux) (rev i j first : Bool) : Option Quad :=
  let (p, q) := generators i j first
  if rev then (quadratic q p f).map fun c => (-c.1, -c.2.1, -c.2.2)
  else quadratic p q f

/-- Coefficients in the two weights of the signed secant slope at their midpoint. -/
def slope (i first : Bool) (c : Quad) : Line :=
  let (A, B, D) := c
  if first then (sign i * (2*A), sign i * B)
  else (sign i * (B - 2*A), sign i * (2*D - B))

def coefficients (f : Flux) (rev i j first : Bool) : Option Line :=
  (polynomial f rev i j first).map (slope i first)

def within (m : ℚ) : Option Line → Bool
  | none => false
  | some (u, v) => decide (0 ≤ u ∧ u ≤ m ∧ 0 ≤ v ∧ v ≤ m)

/-- Enumerate both signs of each input and both orders of their magnitudes. -/
def check (f : Flux) (rev : Bool) (M : Bool → ℚ) : Bool :=
  decide (∀ i j first : Bool, within (M i) (coefficients f rev i j first) = true)

private noncomputable def weights (first : Bool) (x y : ℝ) : ℝ × ℝ :=
  if first then (x-y, y) else (y-x, x)

private theorem weights_valid {first : Bool} {x y s : ℝ}
    (hx : 0 ≤ x) (hxs : x ≤ s) (hy : 0 ≤ y) (hys : y ≤ s)
    (h : if first then y ≤ x else x ≤ y) :
    let w := weights first x y
    0 ≤ w.1 ∧ 0 ≤ w.2 ∧ w.1 + w.2 ≤ s := by
  cases first
  · exact ⟨sub_nonneg.mpr h, hx, by simpa [weights] using hys⟩
  · exact ⟨sub_nonneg.mpr h, hy, by simpa [weights] using hxs⟩

private theorem polynomial_sound {f : Flux} {rev i j first : Bool} {c : Quad}
    (h : polynomial f rev i j first = some c) {x y : ℝ}
    (hu : 0 ≤ (weights first x y).1) (hv : 0 ≤ (weights first x y).2) :
    side f rev (sign i * x) (sign j * y) =
      form (weights first x y).1 (weights first x y).2 c := by
  have hp : blend (weights first x y).1 (weights first x y).2 (generators i j first).1 =
      sign i * x := by cases first <;> simp [weights, blend, generators] <;> ring
  have hq : blend (weights first x y).1 (weights first x y).2 (generators i j first).2 =
      sign j * y := by cases first <;> simp [weights, blend, generators] <;> ring
  rw [← hp, ← hq]
  cases rev
  · exact quadratic_sound hu hv h
  · simp only [polynomial, generators, if_true, Option.map_eq_some_iff] at h
    obtain ⟨d, hd, rfl⟩ := h
    simp only [side, if_true, generators, quadratic_sound hu hv hd]
    simp [form, add_comm, add_assoc]

/-- The difference factors even for a degenerate interval. -/
private theorem polySecant (i first : Bool) (c : Quad) (a b y : ℝ) :
    let u := weights first a y
    let v := weights first b y
    let w := weights first ((a+b)/2) y
    (sign i : ℝ) * (form v.1 v.2 c - form u.1 u.2 c) =
      blend w.1 w.2 (slope i first c) * (b-a) := by
  cases first <;> simp [weights, form, blend, slope] <;> ring

private theorem blend_bounds {u v s : ℝ} {m : ℚ} {l : Line}
    (h : within m (some l) = true) (hu : 0 ≤ u) (hv : 0 ≤ v) (hs : u + v ≤ s) :
    0 ≤ blend u v l ∧ blend u v l ≤ (m : ℝ) * s := by
  obtain ⟨hu₀, hu₁, hv₀, hv₁⟩ := of_decide_eq_true h
  have hm : 0 ≤ (m : ℝ) := by exact_mod_cast hu₀.trans hu₁
  constructor
  · simpa [blend] using blend_le hu hv (a := (0, 0)) (b := l) ⟨hu₀, hv₀⟩
  · calc
      blend u v l ≤ blend u v (m, m) := blend_le hu hv ⟨hu₁, hv₁⟩
      _ = (m : ℝ) * (u + v) := by unfold blend; ring
      _ ≤ (m : ℝ) * s := mul_le_mul_of_nonneg_left hs hm

theorem sound {f : Flux} {rev : Bool} {M : Bool → ℚ} (h : check f rev M = true) :
    SectorBound (side f rev) M := by
  intro i j s a b y ha hab hb hy hys horder
  obtain ⟨first, ha', hb'⟩ : ∃ first : Bool,
      (if first then y ≤ a else a ≤ y) ∧ (if first then y ≤ b else b ≤ y) := by
    rcases horder with hby | hya
    · exact ⟨false, hab.trans hby, hby⟩
    · exact ⟨true, hya, hya.trans hab⟩
  unfold check at h
  have hc := of_decide_eq_true h i j first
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
    obtain ⟨hlo, hhi⟩ := blend_bounds hc hu hv hs
    dsimp only
    rw [polynomial_sound hp hbu hbv, polynomial_sound hp hau hav, polySecant]
    exact ⟨mul_nonneg hlo (sub_nonneg.mpr hab),
      mul_le_mul_of_nonneg_right hhi (sub_nonneg.mpr hab)⟩

#print axioms sound

namespace Local

def forward (i : Bool) : ℚ := if i then 2 else 1
def reverse (i : Bool) : ℚ := if i then 1 else 2

theorem accepted : check Paper.localFlux false forward = true := by decide +kernel
theorem acceptedRev : check Paper.localFlux true reverse = true := by decide +kernel

theorem bounds :
    SectorBound (side Paper.localFlux false) forward ∧
    SectorBound (side Paper.localFlux true) reverse :=
  ⟨sound accepted, sound acceptedRev⟩

example : check Paper.localFlux false (fun _ => 1) = false := by decide +kernel
example : check Paper.localFlux true (fun _ => 1) = false := by decide +kernel
example : check Paper.localFlux false (fun i => if i then 2 else 1/2) = false := by decide +kernel
example : check Paper.localFlux true (fun i => if i then 1/2 else 2) = false := by decide +kernel

-- A different flux and a negative slope on the negative half-axis.
example : check (.mul .L (.abs .L)) false (fun _ => 2) = true := by decide +kernel
example : check (.square .L) false (fun _ => 2) = false := by decide +kernel
-- The absolute value switches inside a cone. Even a zero multiplier must not mask it.
example : check (.scale 0 (.square (.abs (.sub .L (.scale 2 .R))))) false (fun _ => 0) = false := by
  decide +kernel

#print axioms accepted
#print axioms acceptedRev
#print axioms bounds

end Local
end NumSpec.Sectors
