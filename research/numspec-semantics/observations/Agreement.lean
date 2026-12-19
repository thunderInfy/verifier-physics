namespace NumSpec.Observations

open Membership (InClass replies)
open QueryUpper (discover flux)
open Rays (Certificate)

variable {f g : Flux}

/-- Resolution supplies the two forms even when neither term has a grammar proof. -/
theorem coefficients_eq (hf : Classify.Resolved f) (hg : Classify.Resolved g)
    (eq : ∀ p q : ℝ, eval p q f = eval p q g) :
    Sectors.coefficients f = Sectors.coefficients g := by
  have forms {p q : Rays.Line} {a b : Rays.Quad}
      (ha : Rays.quadratic p q f = some a) (hb : Rays.quadratic p q g = some b) : a = b := by
    have same (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) : Rays.form x y a = Rays.form x y b := by
      rw [← Rays.quadratic_sound hx hy ha, ← Rays.quadratic_sound hx hy hb, eq]
    have left := same 1 0 zero_le_one le_rfl
    have right := same 0 1 le_rfl zero_le_one
    have both := same 1 1 zero_le_one zero_le_one
    simp [Rays.form] at left right both
    refine Prod.ext left (Prod.ext ?_ right)
    rw [left, right] at both
    exact_mod_cast add_left_cancel (add_right_cancel both)
  funext rev i j first
  obtain ⟨_, _, ha⟩ := hf rev i j first
  obtain ⟨_, _, hb⟩ := hg rev i j first
  unfold Sectors.coefficients at ha hb ⊢
  obtain ⟨a, ha, _⟩ := Option.map_eq_some_iff.mp ha
  obtain ⟨b, hb, _⟩ := Option.map_eq_some_iff.mp hb
  rw [ha, hb]
  suffices a = b by rw [this]
  cases rev
  · exact forms (p := (Sectors.generators i j first).1)
      (q := (Sectors.generators i j first).2) ha hb
  · simp only [Sectors.polynomial, Sectors.generators, if_true, Option.map_eq_some_iff] at ha hb
    obtain ⟨a', ha', rfl⟩ := ha
    obtain ⟨b', hb', rfl⟩ := hb
    rw [forms ha' hb']

/-- Equal coefficients preserve the negative search and the selection among ties. -/
theorem solve_eq (hf : Classify.Resolved f) (hg : Classify.Resolved g)
    (eq : ∀ p q : ℝ, eval p q f = eval p q g) :
    Discover.solve f = Discover.solve g := by
  have he := coefficients_eq hf hg eq
  have test : Classify.test f = Classify.test g := by
    funext ⟨rev, i, j, first, diag⟩
    simp only [Classify.test, he]
  have selected : Pick.select f = Pick.select g := by
    simp only [Pick.select, Pick.atCenter, Pick.best, Pick.atSign, Pick.pair, he]
  have resolved : Classify.resolved f = Classify.resolved g := by
    simp only [Classify.resolved, he]
  simp only [Discover.solve, Classify.classify, resolved, test, selected]

variable {bytes : List ℕ} {d d' : Certificate} {v : Option Bool}
  {flag : Bool} {t : Text.Tree .expr}

theorem Transfer.certificate_eq (tr : Transfer bytes d v flag t d') : d' = d := by
  have solved : Discover.solve (flux (replies t.compile)) = .finite d' :=
    (Discover.accepted_iff.mp tr.accepted).1
  have same := solve_eq (Fan.compile_resolved (QueryUpper.table (replies t.compile)))
    tr.file.resolved (fun p q => (tr.meaning p q).trans (t.correct p q).symm)
  exact Discover.Result.finite.inj (solved.symm.trans (same.trans tr.file.solved))

/-- Uniqueness is among all realizations, before any compatibility or solver checks. -/
structure Agreement (t : Text.Tree .expr) (d : Certificate) (r : Paired.Replies) : Prop where
  realizes : Paired.Realizes t.compile r
  unique : ∀ s, Paired.Realizes t.compile s → s = r
  compatible : Paired.compatible r = true
  accepted : Paired.discover r = .accepted d
  compiled : Paired.flux r = flux (replies t.compile)
  meaning : ∀ p q : ℝ, eval p q (Paired.flux r) = t.meaning p q
  checked : Center.certify (Paired.flux r) d = true

theorem Transfer.paired (tr : Transfer bytes d v flag t d) : ∃ r, Agreement t d r := by
  let c := flux (replies t.compile)
  have promise : Identify.Promise c :=
    ⟨Fan.compile_mem _, fun x => (tr.meaning x x).trans (tr.file.consistent x)⟩
  have realizes (r : Paired.Replies) : Paired.Realizes t.compile r ↔ Paired.Realizes c r := by
    unfold Paired.Realizes
    simp only [c, tr.meaning, Text.Tree.correct]
  obtain ⟨r, hr, unique⟩ := Paired.unique_replies promise
  have compatible := Paired.compatible_iff.mpr ⟨c, promise, hr⟩
  have compiled : Paired.flux r = flux (replies t.compile) := by
    rw [Paired.flux, Paired.recover promise hr]
    exact congrArg Fan.compile (Fan.sampleFlux_compile _)
  refine ⟨r, (realizes r).mpr hr, fun s hs => unique s ((realizes s).mp hs),
    compatible, ?_, compiled, ?_, ?_⟩
  · rw [Paired.discover, if_pos compatible, compiled]
    exact tr.accepted
  · rw [compiled]
    exact tr.meaning
  · rw [compiled]
    exact tr.checked

/-- The decoded file and both observation methods select the same complete certificate. -/
theorem agreement (h : Pipeline.run bytes = .certified d v) :
    ∃ flag t r, Transfer bytes d v flag t d ∧ Agreement t d r ∧
      v = Pipeline.compareProposal flag d := by
  obtain ⟨flag, t, d', tr⟩ := transfer h
  obtain rfl := tr.certificate_eq
  obtain ⟨r, hr⟩ := tr.paired
  exact ⟨flag, t, r, tr, hr, tr.verdict⟩

/-- The same pairs and rational samples can come from a single unsupported nonmember. -/
theorem paired_obstruction (h : Pipeline.run bytes = .certified d v) :
    ∃ flag t r, Transfer bytes d v flag t d ∧ Agreement t d r ∧
      ∀ (S : List (ℝ × ℝ)) (ε : ℝ), 0 < ε →
      ∃ g : Flux, Adaptive.Admissible g ∧ ¬ InClass g ∧ Adaptive.CloseOnUnitBox g t.compile ε ∧
        (∀ x ∈ S, Adaptive.oracle t.compile x = Adaptive.oracle g x) ∧
        replies t.compile = replies g ∧ Paired.Realizes g r ∧
        discover (replies g) = .accepted d ∧ Discover.burgers g = .unsupported ∧
        Join.Sharp g 0 ∧ (Join.Sharp g d.radius ↔ d.radius = 0) := by
  obtain ⟨flag, t, d', tr, bad⟩ := obstruction h
  have same := tr.certificate_eq
  subst d'
  obtain ⟨r, hr⟩ := tr.paired
  refine ⟨flag, t, r, tr, hr, ?_⟩
  intro S ε hε
  obtain ⟨g, adm, outside, close, agree, rational, probes, zero, unsupported,
    accepted, _, _, _, sharp⟩ := bad S ε hε
  exact ⟨g, adm, outside, close, agree, rational,
    fun s => (probes s).symm.trans (hr.realizes s), accepted, unsupported, zero, sharp⟩

#print axioms coefficients_eq
#print axioms solve_eq
#print axioms Transfer.certificate_eq
#print axioms Transfer.paired
#print axioms agreement
#print axioms paired_obstruction

end NumSpec.Observations
