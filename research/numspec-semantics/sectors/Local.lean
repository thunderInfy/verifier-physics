namespace NumSpec.Sectors.Local

open Rays.Local (cert)

theorem certified : certify Paper.localFlux cert = true := by decide +kernel

-- Identify the inferred value only when translating to the independent statements.
private theorem radius_eq : (cert.radius : ℝ) = 1 / 3 := by norm_num [cert]

theorem target_i : IndependentTargetFull.target_i := by
  apply Paper.target_i_iff.mpr
  intro c hc le
  apply ((sharp certified).1 c hc.le).mpr
  rwa [radius_eq]

theorem target_ii : IndependentTargetFull.target_ii := by
  intro c _ gt lam hlam
  rw [← radius_eq] at gt
  obtain ⟨u, v, ho, hu, hv, hd⟩ := (sharp certified).2 c gt lam hlam
  rw [Paper.update_eq, Paper.update_eq] at hd
  exact ⟨u, v, ho, hu, hv, hd⟩

#print axioms certified
#print axioms target_i
#print axioms target_ii

end NumSpec.Sectors.Local
