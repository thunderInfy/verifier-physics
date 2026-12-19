namespace NumSpec.Observations

open Adaptive (Admissible CloseOnUnitBox Run)
open Membership (InClass replies)
open QueryUpper (discover flux)
open Rays (Certificate)

variable {bytes : List ℕ} {d d' : Certificate} {v : Option Bool}

/-- A reply vector is the result of the actual ordered calls, even outside the promise. -/
theorem policy_accepts {f : Flux} (ha : discover (replies f) = .accepted d') :
    Run (Optimal.policy discover) (Optimal.oracle f) Optimal.queries (.accepted d') := by
  rw [← ha]
  exact Optimal.policy_run discover (Optimal.oracle f)

/-- The file and the reconstructed table are checked separately. Only their sharp
    radii need to agree. -/
structure Transfer (bytes : List ℕ) (d : Certificate) (v : Option Bool)
    (flag : Bool) (t : Text.Tree .expr) (d' : Certificate) : Prop where
  file : Pipeline.Spec bytes d v flag t
  member : InClass t.compile
  admissible : Admissible t.compile
  calls : Optimal.queries.length = 14
  run : Run (Optimal.policy discover) (Optimal.oracle t.compile) Optimal.queries (.accepted d')
  accepted : discover (replies t.compile) = .accepted d'
  meaning : ∀ p q : ℝ, eval p q (flux (replies t.compile)) = t.meaning p q
  checked : Center.certify (flux (replies t.compile)) d' = true
  sharp : ∀ c lam : ℝ, 0 ≤ c → 0 < lam → (File.step t c lam ↔ c ≤ (d'.radius : ℝ))
  radius : d'.radius = d.radius
  verdict : v = Pipeline.compareProposal flag d'

theorem transfer (h : Pipeline.run bytes = .certified d v) :
    ∃ flag t d', Transfer bytes d v flag t d' := by
  obtain ⟨flag, t, spec⟩ := Pipeline.sound h
  have member : InClass t.compile := Fan.resolved_coneQuadratic spec.resolved
  have adm : Admissible t.compile :=
    ⟨fun x => (t.correct x x).trans (spec.consistent x),
      fun _ p q hs => QueryLower.homogeneous spec.resolved hs p q⟩
  have agree := Membership.replies_agree t.compile
  obtain ⟨eq, d', ha, hn, _, _, check⟩ := QueryUpper.spec member adm.1 agree
  have sharp (c lam : ℝ) (hc : 0 ≤ c) (hl : 0 < lam) :
      File.step t c lam ↔ c ≤ (d'.radius : ℝ) := by
    simp only [File.step, File.update_eq]
    exact QueryUpper.step_iff member adm.1 agree ha hc hl
  -- Test each closed threshold at the other one, with the same positive step ratio.
  have radius : d'.radius = d.radius := by
    have iffAt (c : ℝ) (hc : 0 ≤ c) : c ≤ (d'.radius : ℝ) ↔ c ≤ (d.radius : ℝ) :=
      (sharp c 1 hc zero_lt_one).symm.trans (spec.sharp c 1 hc zero_lt_one)
    exact Rat.cast_injective (α := ℝ) (le_antisymm
      ((iffAt _ (by exact_mod_cast hn)).mp le_rfl)
      ((iffAt _ (by exact_mod_cast spec.bounds.1)).mpr le_rfl))
  refine ⟨flag, t, d', spec, member, adm, Optimal.queries_length, policy_accepts ha, ha,
    fun p q => (eq p q).trans (t.correct p q), check, sharp, radius, ?_⟩
  have accepted := Discover.accepted_iff.mpr ⟨spec.solved, adm.1⟩
  simpa only [Pipeline.run, spec.decoded, accepted, Pipeline.Result.certified.injEq,
    true_and, Pipeline.compareProposal, radius] using h.symm

/-- With the semantic promise on both sides, the eight real answers suffice
    to identify the file's function, regardless of the two input syntaxes. -/
theorem Transfer.identify {flag : Bool} {t : Text.Tree .expr}
    (tr : Transfer bytes d v flag t d') {g : Flux} (member : InClass g)
    (consistent : ∀ x : ℝ, eval x x g = x ^ 2 / 2)
    (agree : ∀ s, Adaptive.oracle t.compile (RealProbes.probe s) =
      Adaptive.oracle g (RealProbes.probe s)) :
    ∀ p q : ℝ, eval p q g = t.meaning p q := by
  obtain ⟨a, ha, ea⟩ := Identify.promise_of_coneQuadratic tr.member tr.admissible.1
  obtain ⟨b, hb, eb⟩ := Identify.promise_of_coneQuadratic member consistent
  have same : Identify.Agree (Set.range RealProbes.probe) a b := by
    rintro p q ⟨s, hs⟩
    rw [ea, eb]
    have h := agree s
    rw [hs] at h
    exact h
  intro p q
  rw [← eb, ← RealProbes.probe_distinguishes a b ha hb same, ea, t.correct]

/-- Fix the file's reconstruction before choosing any extra observations or tolerance.
    One term outside the class fools all three sets of observations simultaneously. -/
theorem obstruction (h : Pipeline.run bytes = .certified d v) :
    ∃ flag t d', Transfer bytes d v flag t d' ∧
      ∀ (S : List (ℝ × ℝ)) (ε : ℝ), 0 < ε →
      ∃ g : Flux, Admissible g ∧ ¬ InClass g ∧ CloseOnUnitBox g t.compile ε ∧
        (∀ x ∈ S, Adaptive.oracle t.compile x = Adaptive.oracle g x) ∧
        replies t.compile = replies g ∧
        (∀ s, Adaptive.oracle t.compile (RealProbes.probe s) =
          Adaptive.oracle g (RealProbes.probe s)) ∧
        Join.Sharp g 0 ∧ Discover.burgers g = .unsupported ∧
        discover (replies g) = .accepted d' ∧ Center.certify (flux (replies g)) d' = true ∧
        Run (Optimal.policy discover) (Optimal.oracle g) Optimal.queries (.accepted d') ∧
        (¬ ∀ p q : ℝ, eval p q g = t.meaning p q) ∧
        (Join.Sharp g d'.radius ↔ d.radius = 0) := by
  obtain ⟨flag, t, d', tr⟩ := transfer h
  refine ⟨flag, t, d', tr, ?_⟩
  intro S ε hε
  let probes := Finset.univ.toList.map RealProbes.probe
  obtain ⟨g, hg, outside, zero, close, agree, same⟩ :=
    Membership.close_sample tr.admissible tr.member (S ++ probes) hε
  obtain ⟨e, he, accepted, checked⟩ := Membership.same_discovery same
  have eq : e = d' := Discover.BurgersResult.accepted.inj (he.symm.trans tr.accepted)
  subst e
  refine ⟨g, hg, outside, close, fun x hx => agree x (List.mem_append_left _ hx), same,
    fun s => agree _ (List.mem_append_right _ (List.mem_map.mpr ⟨s, by simp, rfl⟩)),
    zero, Membership.unsupported outside, accepted, checked, policy_accepts accepted, ?_, ?_⟩
  · intro all
    apply outside
    have equal : (fun p q : ℝ => eval p q g) = (fun p q => eval p q t.compile) :=
      funext fun p => funext fun q => (all p q).trans (t.correct p q).symm
    unfold InClass
    rw [equal]
    exact tr.member
  · rw [tr.radius]
    refine ⟨fun sharp => ?_, fun hz => hz.symm ▸ zero⟩
    have hn : 0 ≤ (d.radius : ℝ) := by exact_mod_cast tr.file.bounds.1
    have le := (zero.1 _ hn).mp ((sharp.1 _ hn).mpr le_rfl)
    exact le_antisymm (by exact_mod_cast le) tr.file.bounds.1

#print axioms policy_accepts
#print axioms transfer
#print axioms Transfer.identify
#print axioms obstruction

end NumSpec.Observations
