namespace NumSpec.Sectors

/-- Fold over the four cones for this sign. An unresolved cone contributes
    nothing to the candidate, but fails the independent check below. -/
def candidate (f : Flux) (rev i : Bool) : ℚ :=
  let bits := [false, true]
  bits.foldl (fun m j =>
    bits.foldl (fun n first =>
      match coefficients f rev i j first with
      | some (a, b) => max n (max a b)
      | none => n) m) 0

def lower (f : Flux) (R : ℚ) : Bool :=
  let M := candidate f false
  let N := candidate f true
  check f false M && check f true N && decide (∀ i, (M i + N i) * R ≤ 1)

def certify (f : Flux) (d : Rays.Certificate) : Bool :=
  Rays.check f d && lower f d.radius

variable {f : Flux} {d : Rays.Certificate}

theorem lower_sound {R : ℚ} (h : lower f R = true) :
    ∀ c : ℝ, 0 < c → c ≤ (R : ℝ) → MonotoneUnderCFL f c := by
  simp only [lower, Bool.and_eq_true, decide_eq_true_eq] at h
  exact glue (sound h.1.1) (sound h.1.2) h.2

theorem monotone_zero (f : Flux) : MonotoneUnderCFL f 0 := by
  intro lam hlam u v hu hv _
  have singleton (w : Triple ℝ) (hw : inBox lam 0 w) : w = (0, 0, 0) := by
    simpa [inBox, ← le_div_iff₀' hlam, Prod.ext_iff] using hw
  rw [singleton u hu, singleton v hv]

/-- A single radius certifies the entire monotonicity range and a strict
    counterexample at every positive step beyond it. -/
theorem sharp (h : certify f d = true) :
    (∀ c : ℝ, 0 ≤ c → (MonotoneUnderCFL f c ↔ c ≤ (d.radius : ℝ))) ∧
    (∀ c : ℝ, (d.radius : ℝ) < c → ∀ lam : ℝ, 0 < lam →
      ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
        H f lam v < H f lam u) := by
  obtain ⟨upper, lo⟩ := Bool.and_eq_true_iff.mp h
  refine ⟨?_, Rays.sound upper⟩
  intro c hc
  constructor
  · intro mono
    apply le_of_not_gt
    intro gt
    obtain ⟨u, v, ho, hu, hv, hd⟩ := Rays.sound upper c gt 1 zero_lt_one
    exact (mono 1 zero_lt_one u v hu hv ho).not_gt hd
  · intro le
    rcases hc.eq_or_lt with rfl | pos
    · exact monotone_zero f
    exact lower_sound lo c pos le

theorem step_iff (h : certify f d = true) {c lam : ℝ} (hc : 0 ≤ c) (hlam : 0 < lam) :
    (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      H f lam u ≤ H f lam v) ↔ c ≤ (d.radius : ℝ) := by
  constructor
  · intro mono
    apply le_of_not_gt
    intro gt
    obtain ⟨u, v, ho, hu, hv, hd⟩ := (sharp h).2 c gt lam hlam
    exact (mono u v hu hv ho).not_gt hd
  · exact fun le => ((sharp h).1 c hc).mpr le lam hlam

#print axioms lower_sound
#print axioms monotone_zero
#print axioms sharp
#print axioms step_iff

end NumSpec.Sectors
