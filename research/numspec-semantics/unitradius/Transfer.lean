namespace NumSpec.UnitRadius

/-- Transfer through the exact table of a resolved expression. -/
theorem accepted_iff_formula {f : Flux} {d : Rays.Certificate}
    (h : Discover.burgers f = .accepted d) :
    d.radius = 1 ↔
      ∃! θ : ℚ, 0 ≤ θ ∧ θ ≤ 1 ∧ ∀ p q : ℝ, eval p q f = flux θ p q := by
  obtain ⟨hr, hc⟩ := Discover.accepts_iff.mp ⟨d, h⟩
  have ht : Consistent (Fan.sampleFlux f) :=
    consistent_iff.mpr fun x => (Fan.eval_normalize hr x x).trans (hc x)
  rw [radius_iff_mono h, ← Fan.monotoneUnderCFL_normalize_iff hr]
  simp only [← Fan.eval_normalize hr]
  exact formula_iff ht

/-- The exact decoder output witnesses the characterization in tree semantics. -/
theorem certified_file {bytes : List ℕ} {d : Rays.Certificate} {v : Option Bool}
    (h : Pipeline.run bytes = .certified d v) :
    ∃ flag t, Decode.decode bytes = some (flag, t) ∧
      (d.radius = 1 ↔
        ∃! θ : ℚ, 0 ≤ θ ∧ θ ≤ 1 ∧ ∀ p q : ℝ, t.meaning p q = flux θ p q) := by
  obtain ⟨flag, t, he, ha, _⟩ := Pipeline.certified_iff.mp h
  exact ⟨flag, t, he, by simpa only [Text.Tree.correct] using accepted_iff_formula ha⟩

#print axioms accepted_iff_formula
#print axioms certified_file

end NumSpec.UnitRadius
