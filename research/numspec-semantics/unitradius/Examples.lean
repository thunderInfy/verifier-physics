namespace NumSpec.UnitRadius

open Fan (Table compile)

/-- Every member, including both endpoints, returns a unit-radius certificate. -/
theorem segment_radius {θ : ℚ} (lo : 0 ≤ θ) (hi : θ ≤ 1) :
    ∃ d, Discover.burgers (compile (segment θ)) = .accepted d ∧ d.radius = 1 := by
  obtain ⟨d, h⟩ := Discover.accepts_iff.mpr
    ⟨Fan.compile_resolved _, consistent_iff.mp (segment_consistent θ)⟩
  exact ⟨d, h, (radius_iff_mono h).mpr (segment_mono lo hi)⟩

theorem interior :
    eval (2 : ℝ) (-1) (compile (segment (1/3))) = 13/6 ∧
    ∃ d, Discover.burgers (compile (segment (1/3))) = .accepted d ∧ d.radius = 1 := by
  refine ⟨?_, segment_radius (by norm_num) (by norm_num)⟩
  rw [eval_segment]
  norm_num [flux, max_def, min_def]

/-- Perturb one mixed coefficient while retaining every ray value. -/
def perturbed : Table :=
  { segment (1/3) with
    B := fun i j k => if i && !j && k then 1/2 else (segment (1/3)).B i j k }

theorem mixed_matters :
    Consistent perturbed ∧ ¬ MonotoneUnderCFL (compile perturbed) 1 := by
  have hc : Consistent perturbed := segment_consistent (1/3)
  refine ⟨hc, fun hm => ?_⟩
  obtain ⟨θ, _, _, he⟩ := forced hc hm
  have hb := congrArg (fun t : Table => t.B true false true) he
  norm_num [perturbed, segment] at hb

#print axioms segment_radius
#print axioms interior
#print axioms mixed_matters

end NumSpec.UnitRadius
