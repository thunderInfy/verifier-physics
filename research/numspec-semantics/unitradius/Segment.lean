namespace NumSpec.UnitRadius

open Fan (Table compile)
open Sectors (sign slope)
open Center (Bounds)

/-- Canonical table of the segment, extended to all rational parameters. -/
def segment (θ : ℚ) : Table where
  A a s := if a = s then 1/2 else 0
  D i j := if i = j then 1/2 else if i then (1+θ)/2 else 0
  B i j k := if k = (if k then i else j) then 1 else 0

theorem mixed (θ : ℚ) (i j k : Bool) :
    (segment θ).B i j k = 2 * (segment θ).A k (if k then i else j) := by
  simp only [segment]
  split <;> norm_num

theorem segment_consistent (θ : ℚ) : Consistent (segment θ) := ⟨rfl, rfl⟩

variable {t : Table}

/-- Only the unit-center budgets are needed for necessity. The lower bounds
    on the axis slopes also apply when the center magnitude is zero. -/
theorem forced (hc : Consistent t) (hm : MonotoneUnderCFL (compile t) 1) :
    ∃ θ : ℚ, 0 ≤ θ ∧ θ ≤ 1 ∧ t = segment θ := by
  obtain ⟨M, N, hf, hr, budget⟩ := checked hc hm
  obtain ⟨mf, f⟩ := (forward_iff t M).mp hf
  obtain ⟨nr, r⟩ := (reverse_iff t N).mp hr
  obtain ⟨hp, hn⟩ := hc
  -- A same-sign diagonal forces the opposite orientation's envelope to vanish.
  have pp := f true true true
  have pp' := r true true true
  have nn := f false false false
  have nn' := r false false false
  norm_num [Fits, slope, quad, negQuad, sign, hp, hn] at pp pp' nn nn'
  have np : N true true = 0 := by linarith only [pp, pp', nr true true, budget true]
  have mn : M false true = 0 := by linarith only [nn, nn', mf false true, budget false]
  have ap : t.A true true = 1/2 := by linarith only [pp, pp', np, budget true]
  have an : t.A false false = 1/2 := by linarith only [nn, nn', mn, budget false]
  have rp := r true true false
  have fn := f false false true
  norm_num [Fits, slope, quad, negQuad, sign, np, mn] at rp fn
  have a0 : t.A false true = 0 := by linarith only [rp]
  have a1 : t.A true false = 0 := by linarith only [fn]
  -- The opposite-sign cones now constrain both remaining diagonal values.
  have pm := f true false true
  have pm' := r true false true
  have mp := f false true true
  have mp' := r false true true
  norm_num [Fits, slope, quad, negQuad, sign, ap, mn, np] at pm pm' mp mp'
  have lo : 1/2 ≤ t.D true false := by linarith only [pm']
  have hi : t.D true false ≤ 1 := by
    linarith only [pm, pm', budget true, budget false, np, mn]
  have dz : t.D false true = 0 := by linarith only [mp, mp']
  refine ⟨2 * t.D true false - 1, by linarith only [lo], by linarith only [hi],
    Fan.Table.ext ?_ ?_ ?_⟩
  · intro a s
    cases a <;> cases s <;> simp [segment, ap, an, a0, a1]
  · intro i j
    cases i <;> cases j <;> simp [segment, hp, hn, dz]
  · intro i j k
    have h := f i j k
    have h' := r i j k
    cases i <;> cases j <;> cases k <;>
      norm_num [Fits, slope, quad, negQuad, sign, segment, ap, an, a0, a1, hp, hn] at h h' ⊢ <;>
      linarith only [h, h', np, mn, budget true, budget false]

#print axioms mixed
#print axioms segment_consistent
#print axioms forced

/-- At zero both envelopes vanish. At one only the positive forward
    or negative reverse envelope contributes. -/
private def cap (s : Bool) : Bounds := fun i e => if i = s ∧ e then 1 else 0

private theorem cap_nonneg (s i e : Bool) : 0 ≤ cap s i e := by
  unfold cap
  split <;> norm_num

theorem segment_mono {θ : ℚ} (lo : 0 ≤ θ) (hi : θ ≤ 1) :
    MonotoneUnderCFL (compile (segment θ)) 1 := by
  have hf : Center.check (compile (segment θ)) false (cap true) = true := by
    refine (forward_iff _ _).mpr ⟨cap_nonneg _, ?_⟩
    intro i j k
    cases i <;> cases j <;> cases k <;>
      norm_num [Fits, cap, slope, sign, quad, segment]
    constructor <;> linarith only [lo, hi]
  have hr : Center.check (compile (segment θ)) true (cap false) = true := by
    refine (reverse_iff _ _).mpr ⟨cap_nonneg _, ?_⟩
    intro i j k
    cases i <;> cases j <;> cases k <;>
      norm_num [Fits, cap, slope, sign, negQuad, quad, segment]
    constructor <;> linarith only [lo, hi]
  apply Center.glue (R := 1) (Center.sound hf) (Center.sound hr) _ 1 zero_lt_one
    (by rw [Rat.cast_one])
  intro i e
  cases i <;> cases e <;> norm_num [cap]

theorem parameter {θ : ℚ} (he : t = segment θ) :
    θ = 2 * eval (1 : ℚ) (-1) (compile t) - 1 := by
  change θ = 2 * eval (sign true) (sign false) (compile t) - 1
  rw [diagonal, he]
  simp [segment]
  ring

/-- Equality of the entire rational table, including all eight mixed terms. -/
theorem mono_iff (hc : Consistent t) :
    MonotoneUnderCFL (compile t) 1 ↔ ∃! θ : ℚ, 0 ≤ θ ∧ θ ≤ 1 ∧ t = segment θ := by
  constructor
  · intro hm
    obtain ⟨θ, lo, hi, he⟩ := forced hc hm
    exact ⟨θ, ⟨lo, hi, he⟩, fun _ h => (parameter h.2.2).trans (parameter he).symm⟩
  · rintro ⟨θ, ⟨lo, hi, rfl⟩, _⟩
    exact segment_mono lo hi

theorem radius_iff {d : Rays.Certificate} (h : Discover.burgers (compile t) = .accepted d) :
    d.radius = 1 ↔ ∃! θ : ℚ, 0 ≤ θ ∧ θ ≤ 1 ∧ t = segment θ :=
  (radius_iff_mono h).trans (mono_iff (consistent_iff.mpr (Discover.accepted_iff.mp h).2))

#print axioms segment_mono
#print axioms parameter
#print axioms mono_iff
#print axioms radius_iff

end NumSpec.UnitRadius
