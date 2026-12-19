namespace NumSpec.Fan

open Language (Quadratic Resolved)
open Sectors (coefficients generators)

/-- Only the forward orientation is needed to obtain the formulas. -/
theorem resolved_coneQuadratic {f : Flux} (hf : Resolved f) :
    ConeQuadratic (fun p q => eval p q f) := by
  intro i j first
  obtain ⟨u, v, h⟩ := hf false i j first
  unfold coefficients at h
  obtain ⟨c, hc, _⟩ := Option.map_eq_some_iff.mp h
  have hq : Rays.quadratic (generators i j first).1 (generators i j first).2 f = some c := hc
  exact ⟨c, fun _ _ hx hy => Rays.quadratic_sound hx hy hq⟩

def normalize (f : Flux) : Flux := compile (sampleFlux f)

theorem normalize_mem (f : Flux) : Quadratic (normalize f) := compile_mem _

theorem normalize_compile (t : Table) : normalize (compile t) = compile t := by
  rw [normalize, sampleFlux_compile]

theorem normalize_idempotent (f : Flux) : normalize (normalize f) = normalize f :=
  normalize_compile (sampleFlux f)

/-- This also applies when resolution fails but the formulas are established separately. -/
theorem eval_normalize_of_coneQuadratic {f : Flux}
    (hf : ConeQuadratic (fun p q => eval p q f)) :
    ∀ p q : ℝ, eval p q (normalize f) = eval p q f :=
  eval_compile_samples (g := fun p q => eval p q f) hf fun p q => (eval_cast p q f).symm

theorem eval_normalize {f : Flux} (hf : Resolved f) :
    ∀ p q : ℝ, eval p q (normalize f) = eval p q f :=
  eval_normalize_of_coneQuadratic (resolved_coneQuadratic hf)

theorem H_normalize {f : Flux} (hf : Resolved f) (lam : ℝ) (u : Triple ℝ) :
    H (normalize f) lam u = H f lam u := by
  rcases u with ⟨a, b, d⟩
  simp only [H, eval_normalize hf]

theorem monotoneUnderCFL_normalize_iff {f : Flux} (hf : Resolved f) (c : ℝ) :
    MonotoneUnderCFL (normalize f) c ↔ MonotoneUnderCFL f c := by
  simp only [MonotoneUnderCFL, H_normalize hf]

theorem sampleFlux_eq_iff {f k : Flux} (hf : Resolved f) (hk : Resolved k) :
    sampleFlux f = sampleFlux k ↔ ∀ p q : ℝ, eval p q f = eval p q k := by
  refine ⟨fun h p q => ?_, sampleFlux_congr⟩
  rw [← eval_normalize hf, ← eval_normalize hk, normalize, normalize, h]

#print axioms resolved_coneQuadratic
#print axioms normalize_mem
#print axioms normalize_compile
#print axioms normalize_idempotent
#print axioms eval_normalize_of_coneQuadratic
#print axioms eval_normalize
#print axioms H_normalize
#print axioms monotoneUnderCFL_normalize_iff
#print axioms sampleFlux_eq_iff

end NumSpec.Fan
