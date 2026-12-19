namespace NumSpec.Paired

open Identify (Promise Positive)
open Adaptive (Policy Run)

/-- Acceptance also covers a sharp radius of zero. -/
def answer (r : Replies) : Bool := Optimal.positiveRadius (discover r)

theorem answer_iff {f : Flux} {r : Replies} (hf : Promise f) (hr : Realizes f r) :
    answer r = true ↔ Positive f := by
  obtain ⟨_, d, hd, _, _, _, _, _, sharp⟩ := spec hf hr
  rw [answer, hd, Optimal.positiveRadius, decide_eq_true_eq]
  constructor
  · intro pos
    have hp : 0 < (d.radius : ℝ) := by exact_mod_cast pos
    exact ⟨_, hp, (sharp.1 _ hp.le).mpr le_rfl⟩
  · rintro ⟨c, hc, hm⟩
    exact_mod_cast hc.trans_le ((sharp.1 _ hc.le).mp hm)

noncomputable def oracle (f : Flux) (z : ℝ × ℝ) : ℝ := eval z.1 z.2 f

/-- Even arbitrary real inputs and exact real observations cannot shorten the
    local run of a deterministic policy correct on the whole promise class. -/
theorem local_run_lower {π : Policy (ℝ × ℝ) ℝ Bool}
    (correct : ∀ f, Promise f → ∃ xs b, Run π (oracle f) xs b ∧ (b = true ↔ Positive f))
    {xs b} (run : Run π (oracle Paper.localFlux) xs b) : 8 ≤ xs.length := by
  have spec {f : Flux} (hf : Promise f) (h : Run π (oracle f) xs b) :
      b = true ↔ Positive f := by
    obtain ⟨_, _, other, result⟩ := correct f hf
    rw [(h.unique other).2]
    exact result
  have yes := (spec Identify.local_promise run).mpr Optimal.local_positive
  by_contra! lt
  obtain ⟨g, hg, agree, zero⟩ := RealProbes.matching_sharp_zero lt xs.get
  have same : Run π (oracle g) xs b := by
    apply run.replay
    intro z hz
    exact (agree z.1 z.2 (List.mem_iff_get.mp hz)).symm
  exact Identify.not_positive_of_sharp_zero zero ((spec hg same).mp yes)

#print axioms answer_iff
#print axioms local_run_lower

end NumSpec.Paired
