namespace NumSpec.Join

open Rays (Certificate)
open Sectors (sign coefficients)
open Transfer (anchorP pL pR qLine endpoint_transfer sideQuad)

/-- Vary only the outer argument of the selected interface. -/
def zero (rev i j first diag : Bool) : Certificate :=
  let q := qLine j first diag
  let triple (p b : ℚ) := if rev then (0, b, p) else (p, b, 0)
  ⟨0, triple (anchorP i first diag) q.1, triple (pL i) q.2, triple (pR i) q.2⟩

variable {f : Flux} {rev i j first diag : Bool} {u v : ℚ}

theorem zero_ternary : TernaryCert (zero rev i j first diag) := by
  obtain ⟨hz, hl, hr, hq, hw⟩ := digits i j first diag
  have h0 : Digit 0 := Or.inr (Or.inl rfl)
  cases rev
  · exact ⟨⟨hz, hq, h0⟩, ⟨hl, hw, h0⟩, ⟨hr, hw, h0⟩⟩
  · exact ⟨⟨h0, hq, hz⟩, ⟨h0, hw, hl⟩, ⟨h0, hw, hr⟩⟩

/-- Success of the sector evaluator, with no sign condition on the slopes. -/
def Resolved (f : Flux) : Prop :=
  ∀ rev i j first, ∃ u v, coefficients f rev i j first = some (u, v)

/-- Restrict a first-dominant sector to its axis. The fixed interface
    uses q as its first signed argument and zero as the other. -/
theorem stationary (all : Resolved f) (rev j first diag : Bool) :
    ∃ a, sideQuad f rev (qLine j first diag) (0, 0) = some a := by
  obtain ⟨_, _, h⟩ := all rev j false true
  obtain ⟨c, hc, _⟩ := Option.map_eq_some_iff.mp h
  let U : Rays.Line := (if !first || diag then 1 else 0, if first then 0 else 1)
  have hu : Transfer.Nonneg U := by cases first <;> cases diag <;> simp [Transfer.Nonneg, U]
  have hv : Transfer.Nonneg (0, 0) := ⟨le_rfl, le_rfl⟩
  have haxis : sideQuad f rev (sign j, sign j) (0, sign false) = some c := hc
  refine ⟨Transfer.subQuad U (0, 0) c, ?_⟩
  simpa [Transfer.subLine, qLine, U] using Transfer.sideQuad_subst hu hv haxis

variable (all : Resolved f) (h : coefficients f rev i j first = some (u, v))
include all h

/-- The unchanged interface cancels after both balances resolve. -/
theorem zero_delta (diag : Bool) :
    ∃ a, Rays.delta f (zero rev i j first diag) = some (0, if diag then v else u, a) := by
  obtain ⟨l, r, hl, hr, h0, hk⟩ := endpoint_transfer h diag
  obtain ⟨s, hs⟩ := stationary all rev j first diag
  refine ⟨r.2.2 - l.2.2, ?_⟩
  rw [← hk]
  cases rev
  · simp only [sideQuad, Bool.false_eq_true, if_false] at hl hr hs
    simp [Rays.delta, Rays.balance, zero, hl, hr, hs, Rays.both, Rays.minus, h0]
  · simp [Rays.delta, Rays.balance, zero, raw_reverse hl, raw_reverse hr, raw_reverse hs,
      Rays.both, Rays.minus, h0]

variable (hk : (if diag then v else u) < 0)
include hk

theorem zero_check : Rays.check f (zero rev i j first diag) = true := by
  have le : pL i ≤ pR i := le_trans (min_le_left _ _) (le_max_left _ _)
  refine checked zero_ternary ?_ le_rfl (zero_delta all h diag) hk ?_
  · cases rev
    · exact ⟨le, le_rfl, le_rfl⟩
    · exact ⟨le_rfl, le_rfl, le⟩
  · cases rev <;> simp [zero]

theorem zero_certify : Center.certify f (zero rev i j first diag) = true :=
  Bool.and_eq_true_iff.mpr ⟨zero_check all h hk, by simp [zero, Center.lower]⟩

theorem zero_sharp : Sharp f 0 :=
  Center.sharp (zero_certify all h hk)

#print axioms zero_ternary
#print axioms stationary
#print axioms zero_delta
#print axioms zero_check
#print axioms zero_certify
#print axioms zero_sharp

end NumSpec.Join
