namespace NumSpec.Center

/-- At zero the box is a singleton, even for fluxes with negative slopes. -/
def lower (f : Flux) (R : ℚ) : Bool :=
  if R = 0 then true else
    let M := candidate f false
    let N := candidate f true
    decide (0 < R) && check f false M && check f true N &&
      decide (∀ i e, (M i e + N i e) * R ≤ 1)

def certify (f : Flux) (d : Rays.Certificate) : Bool :=
  Rays.check f d && lower f d.radius

variable {f : Flux} {d : Rays.Certificate}

theorem lower_sound {R : ℚ} (h : lower f R = true) :
    ∀ c : ℝ, 0 ≤ c → c ≤ (R : ℝ) → MonotoneUnderCFL f c := by
  intro c hc le
  rcases hc.eq_or_lt with rfl | pos
  · exact Sectors.monotone_zero f
  have hR : 0 < R := by exact_mod_cast pos.trans_le le
  simp only [lower, if_neg hR.ne', Bool.and_eq_true, decide_eq_true_eq] at h
  exact glue (sound h.1.1.2) (sound h.1.2) h.2 c pos le

theorem step_iff (h : certify f d = true) {c lam : ℝ} (hc : 0 ≤ c) (hlam : 0 < lam) :
    (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      H f lam u ≤ H f lam v) ↔ c ≤ (d.radius : ℝ) := by
  obtain ⟨upper, lo⟩ := Bool.and_eq_true_iff.mp h
  constructor
  · intro mono
    apply le_of_not_gt
    intro gt
    obtain ⟨u, v, ho, hu, hv, hd⟩ := Rays.sound upper c gt lam hlam
    exact (mono u v hu hv ho).not_gt hd
  · exact fun le => lower_sound lo c hc le lam hlam

theorem sharp (h : certify f d = true) :
    (∀ c : ℝ, 0 ≤ c → (MonotoneUnderCFL f c ↔ c ≤ (d.radius : ℝ))) ∧
    (∀ c : ℝ, (d.radius : ℝ) < c → ∀ lam : ℝ, 0 < lam →
      ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
        H f lam v < H f lam u) := by
  obtain ⟨upper, lo⟩ := Bool.and_eq_true_iff.mp h
  refine ⟨?_, Rays.sound upper⟩
  intro c hc
  exact ⟨fun mono => (step_iff h hc zero_lt_one).mp (mono 1 zero_lt_one), lower_sound lo c hc⟩

#print axioms lower_sound
#print axioms step_iff
#print axioms sharp

end NumSpec.Center
