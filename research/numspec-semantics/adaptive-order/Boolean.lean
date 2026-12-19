/-! Adaptive comparisons in the half-CFL box on checked Burgers files. -/

namespace NumSpec.Adaptive.Order

open Rigidity
open Text.Optimal (meaning Feasible cost)

/-- Every question is valid independently of the unknown flux. -/
structure Query where
  lam : ℝ
  u : Triple ℝ
  v : Triple ℝ
  positive : 0 < lam
  left : inBox lam (1/2) u
  right : inBox lam (1/2) v
  le : ordered u v

/-- Equality and strict increase give the same bit. -/
noncomputable def answer (F : ℝ → ℝ → ℝ) (q : Query) : Bool :=
  decide (update F q.lam q.u ≤ update F q.lam q.v)

variable {F : ℝ → ℝ → ℝ}

theorem answer_true_iff (q : Query) :
    answer F q = true ↔ update F q.lam q.u ≤ update F q.lam q.v :=
  by simp only [answer, decide_eq_true_eq]

theorem false_refutes {q : Query} (failed : answer F q = false) :
    ¬ UnderCFL F (1/2) := by
  intro half
  have yes := (answer_true_iff q).mpr (half q.lam q.positive q.u q.v q.left q.right q.le)
  exact Bool.false_ne_true (failed.symm.trans yes)

/-- Only the queries along this terminating run constrain the single false file. -/
theorem matching_run {Z : Type*} {π : Policy Query Bool Z} {xs : List Query} {z : Z}
    (half : UnderCFL F (1/2)) (run : Run π (answer F) xs z) :
    ∃ (W : ℝ) (t : Text.Tree .expr) (d : Rays.Certificate), Pipeline.OrderFile W t d ∧
      (∀ q ∈ xs, answer F q = answer (meaning t) q) ∧
      Run π (answer (meaning t)) xs z := by
  classical
  let tests := (xs.map fun q => (q.lam, q.u, q.v)).toFinset
  have valid : ∀ lam u v, (lam, u, v) ∈ tests → 0 < lam ∧ inBox lam (1/2) u ∧
      inBox lam (1/2) v ∧ ordered u v := by
    intro lam u v h
    simp only [tests, List.mem_toFinset, List.mem_map, Prod.mk.injEq] at h
    obtain ⟨q, _, rfl, rfl, rfl⟩ := h
    exact ⟨q.positive, q.left, q.right, q.le⟩
  obtain ⟨W, t, d, file, pass⟩ := Pipeline.finite_suite tests valid
  have agree : ∀ q ∈ xs, answer F q = answer (meaning t) q := by
    intro q hq
    have mem : (q.lam, q.u, q.v) ∈ tests :=
      List.mem_toFinset.mpr (List.mem_map.mpr ⟨q, hq, rfl⟩)
    exact ((answer_true_iff q).mpr (half _ q.positive _ _ q.left q.right q.le)).trans
      ((answer_true_iff q).mpr (pass _ _ _ mem)).symm
  exact ⟨W, t, d, file, agree, run.replay agree⟩

/-- Soundness concerns only positive outputs on certified proposal files. -/
def SoundYes (π : Policy Query Bool Bool) : Prop :=
  ∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate) (b : Bool),
    Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some b) →
    ∀ xs, Run π (answer (meaning t)) xs true → b = true

theorem no_sound_yes {π : Policy Query Bool Bool} (sound : SoundYes π)
    (half : UnderCFL F (1/2)) (xs : List Query) : ¬ Run π (answer F) xs true := by
  intro run
  obtain ⟨_, t, d, file, _, same⟩ := matching_run half run
  obtain ⟨bytes, _, decoded, certified⟩ := file.files true
  exact Bool.false_ne_true (sound bytes t d false decoded certified xs same)

/-- The proposal is attained at the sharp radius on a checked input. -/
theorem half_file :
    ∃ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      bytes = Decode.layout true (t.spell.map Char.toNat) ∧
      Decode.decode bytes = some (true, t) ∧ Pipeline.run bytes = .certified d (some true) ∧
      (d.radius : ℝ) = 1/2 ∧ (∀ c : ℝ, 0 ≤ c → (UnderCFL (meaning t) c ↔ c ≤ 1/2)) := by
  have half : Text.Values.Allowed (1/2) := ⟨105, 1, by norm_num⟩
  have feasible : Feasible (1/2) (1/2) 0 2 :=
    ⟨half, half, ⟨0, 0, by norm_num⟩, ⟨2, 0, by norm_num⟩, le_rfl, le_rfl, le_rfl,
      by norm_num⟩
  have value : cost (1/2) (1/2) 0 2 = 2 := by
    norm_num [cost, Four.M, Four.D, Four.m, max_def]
  obtain ⟨t, d, files, _, hr, _, ⟨b, hb, hv⟩, _⟩ := Pipeline.four_attained feasible
  obtain ⟨bytes, layout, decoded, certified⟩ := files true
  rw [hb, hv.mpr value.le] at certified
  rw [value] at hr
  refine ⟨bytes, t, d, layout, decoded, certified, hr, ?_⟩
  obtain ⟨flag, t', spec⟩ := Pipeline.sound certified
  cases Option.some.inj (spec.decoded.symm.trans decoded)
  intro c hc
  rw [← hr]
  exact ⟨fun h => (spec.sharp c 1 hc zero_lt_one).mp (h 1 zero_lt_one),
    fun h lam hl => (spec.sharp c lam hc hl).mpr h⟩

/-- Even existence of a run giving the correct bit on each checked proposal
would force every positive run there to be sound, by determinism. -/
theorem no_decider (π : Policy Query Bool Bool) :
    ¬ (∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate) (b : Bool),
      Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some b) →
      ∃ xs, Run π (answer (meaning t)) xs b) := by
  intro correct
  have sound : SoundYes π := by
    intro bytes t d b decoded certified xs yes
    obtain ⟨_, run⟩ := correct bytes t d b decoded certified
    exact (run.unique yes).2
  obtain ⟨bytes, t, d, _, decoded, certified, _, sharp⟩ := half_file
  obtain ⟨xs, yes⟩ := correct bytes t d true decoded certified
  exact no_sound_yes sound ((sharp (1/2) (by norm_num)).mpr le_rfl) xs yes

end NumSpec.Adaptive.Order
