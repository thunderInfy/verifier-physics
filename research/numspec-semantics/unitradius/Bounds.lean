namespace NumSpec.UnitRadius

open Fan (Table compile)
open Sectors (coefficients generators slope sign)
open Center (Bounds)

variable {t : Table}

/-- The two physical diagonal samples, stated in table coordinates. -/
def Consistent (t : Table) : Prop :=
  t.D true true = 1/2 ∧ t.D false false = 1/2

theorem diagonal (t : Table) (i j : Bool) :
    eval (sign i) (sign j) (compile t) = t.D i j :=
  congrArg (fun u : Table => u.D i j) (Fan.sampleFlux_compile t)

theorem consistent_iff :
    Consistent t ↔ ∀ x : ℝ, eval x x (compile t) = x ^ 2 / 2 := by
  rw [← Language.Resolved.consistency_iff (Fan.compile_resolved t)]
  unfold Consistent
  rw [← diagonal, ← diagonal t false false]
  rfl

theorem radius_iff_mono {f : Flux} {d : Rays.Certificate}
    (h : Discover.burgers f = .accepted d) :
    d.radius = 1 ↔ MonotoneUnderCFL f 1 := by
  obtain ⟨_, le, spec⟩ := Discover.burgers_spec h
  rw [spec.sharp.1 1 zero_le_one]
  exact ⟨fun e => by rw [e, Rat.cast_one], fun hle => le_antisymm le (by exact_mod_cast hle)⟩

private theorem checked (hc : Consistent t) (hm : MonotoneUnderCFL (compile t) 1) :
    ∃ M N : Bounds, Center.check (compile t) false M = true ∧ Center.check (compile t) true N = true ∧
      ∀ i, M i true + N i true ≤ 1 := by
  have h := consistent_iff.mp hc
  obtain ⟨d, hd, _, spec⟩ := Discover.of_consistent (Fan.compile_resolved t) h
  have hr := (radius_iff_mono (Discover.accepted_iff.mpr ⟨hd, h⟩)).mpr hm
  have lo := (Bool.and_eq_true_iff.mp spec.certified).2
  rw [hr] at lo
  simp only [Center.lower, if_neg one_ne_zero, Bool.and_eq_true, decide_eq_true_eq,
    mul_one] at lo
  exact ⟨_, _, lo.1.1.2, lo.1.2, fun i => lo.2 i true⟩

/-- The forward and reverse tests below index the same original cone. -/
def quad (t : Table) (i j first : Bool) : Rays.Quad :=
  (t.A first (if first then i else j), t.B i j first, t.D i j)

def negQuad (c : Rays.Quad) : Rays.Quad := (-c.1, -c.2.1, -c.2.2)

private theorem forward (t : Table) (i j first : Bool) :
    coefficients (compile t) false i j first = some (slope i first (quad t i j first)) := by
  simp [coefficients, Sectors.polynomial, Fan.quadratic_compile, quad]

private theorem reverse (t : Table) (i j first : Bool) :
    coefficients (compile t) true j i (!first) =
      some (slope j (!first) (negQuad (quad t i j first))) := by
  have swap : generators j i (!first) = ((generators i j first).2,
      (generators i j first).1) := by cases first <;> rfl
  simp [coefficients, Sectors.polynomial, swap, Fan.quadratic_compile, quad, negQuad]

def Fits (m : Bool → ℚ) (first : Bool) (l : Rays.Line) : Prop :=
  0 ≤ l.1 ∧ l.1 ≤ m first ∧ 0 ≤ l.2 ∧ l.2 ≤ m true

theorem forward_iff (t : Table) (M : Bounds) :
    Center.check (compile t) false M = true ↔
      (∀ i e, 0 ≤ M i e) ∧ ∀ i j k, Fits (M i) k (slope i k (quad t i j k)) := by
  simp only [Center.check, Bool.and_eq_true, decide_eq_true_eq, forward, Center.within, Fits]

theorem reverse_iff (t : Table) (N : Bounds) :
    Center.check (compile t) true N = true ↔
      (∀ i e, 0 ≤ N i e) ∧ ∀ i j k, Fits (N j) (!k) (slope j (!k) (negQuad (quad t i j k))) := by
  simp only [Center.check, Bool.and_eq_true, decide_eq_true_eq]
  apply and_congr_right
  intro _
  constructor
  · intro h i j k
    have hk := h j i (!k)
    simpa only [reverse, Center.within, decide_eq_true_eq, Fits] using hk
  · intro h j i k
    have hk := reverse t i j (!k)
    rw [Bool.not_not] at hk
    rw [hk, Center.within, decide_eq_true_eq]
    simpa only [Bool.not_not, Fits] using h i j (!k)

#print axioms diagonal
#print axioms consistent_iff
#print axioms radius_iff_mono
#print axioms forward_iff
#print axioms reverse_iff

end NumSpec.UnitRadius
