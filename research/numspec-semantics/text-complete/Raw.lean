/-! Exact feasibility and optimality for translated character lists. -/
namespace NumSpec.Text.Raw

open Rigidity Optimal

variable {x y w k c : ℝ}

private theorem evaluated (t : Tree .expr) :
    (fun p q : ℝ => eval p q t.compile) = meaning t :=
  funext fun p => funext (t.correct p)

/-- A translation realizes the four unit observations at the prescribed positive CFL
number exactly under the arithmetic, order and cost conditions for trees. -/
theorem exists_iff (hc : 0 < c) :
    (∃ (raw : List Char) (f : Flux), translate raw = some f ∧
      Consistent (fun p q => eval p q f) ∧ MonotoneUnderCFL f c ∧
      Observes (fun p q => eval p q f) 1 x y w k) ↔
    Feasible x y w k ∧ cost x y w k ≤ 1 / c := by
  constructor
  · rintro ⟨raw, f, ht, hf, hm, hv⟩
    exact Optimal.translated_necessary ht hc hf hm hv
  · intro h
    obtain ⟨t, hf, hm, hv⟩ := (Optimal.exists_iff hc).mpr h
    refine ⟨t.spell, t.compile, translate_spell t, ?_⟩
    rw [← underCFL_eval_iff, evaluated]
    exact ⟨hf, hm, hv⟩

/-- One successful translation attains the greatest radius among real fluxes
at every positive observation scale. -/
theorem radius_isGreatest (h : Feasible x y w k) :
    0 < 1 / cost x y w k ∧
    ∃ (raw : List Char) (f : Flux), translate raw = some f ∧
      Consistent (fun p q => eval p q f) ∧ MonotoneUnderCFL f (1 / cost x y w k) ∧
      ∀ t : ℝ, 0 < t → Observes (fun p q => eval p q f) t x y w k ∧
        IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Observes F t x y w k}
          (1 / cost x y w k) := by
  obtain ⟨hr, T, hf, hm, hv⟩ := Optimal.radius_isGreatest h
  refine ⟨hr, T.spell, T.compile, translate_spell T, ?_⟩
  rw [← underCFL_eval_iff, evaluated]
  exact ⟨hf, hm, hv⟩

end NumSpec.Text.Raw
