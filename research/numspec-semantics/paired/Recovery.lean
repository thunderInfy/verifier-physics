namespace NumSpec.Paired

open RealProbes (Sector probe eval_probe split_answer consistency_iff_diagonal)
open Identify (Promise)
open Fan (sampleFlux)

abbrev Replies := Sector → ℚ × ℚ

/-- The two supplied rationals are coordinates in the basis 1, √2. -/
def Realizes (f : Flux) (r : Replies) : Prop :=
  ∀ s, eval (probe s).1 (probe s).2 f = ((r s).1 : ℝ) + (r s).2 * Real.sqrt 2

def encode (t : Fan.Table) : Replies := fun (i, j, first) =>
  (t.A first (if first then i else j) + 2 * t.D i j, t.B i j first)

private def axis (r : Replies) (first i : Bool) : ℚ := (r (i, i, first)).1 - 1

/-- Use the first-axis sector for each diagonal. The other sector is checked below. -/
def table (r : Replies) : Fan.Table where
  A := axis r
  D i j := ((r (i, j, true)).1 - axis r true i) / 2
  B i j first := (r (i, j, first)).2

def compatible (r : Replies) : Bool :=
  let t := table r
  decide ((∀ i, t.D i i = 1/2) ∧
    ∀ i j first, encode t (i, j, first) = r (i, j, first))

def flux (r : Replies) : Flux := Fan.compile (table r)

/-- Incompatible data are invalid even when the candidate table compiles. -/
def discover (r : Replies) : Discover.BurgersResult :=
  if compatible r then Discover.burgers (flux r) else .invalid

variable {f : Flux} {r : Replies}

theorem realizes_iff (hf : Promise f) :
    Realizes f r ↔ r = encode (sampleFlux f) := by
  constructor
  · intro h
    funext ⟨i, j, first⟩
    have parts := split_answer ((h (i, j, first)).symm.trans
      (eval_probe hf.1.resolved i j first))
    exact Prod.ext parts.1 parts.2
  · rintro rfl ⟨i, j, first⟩
    exact eval_probe hf.1.resolved i j first

theorem unique_replies (hf : Promise f) : ∃! r, Realizes f r :=
  ⟨_, (realizes_iff hf).mpr rfl, fun _ h => (realizes_iff hf).mp h⟩

theorem recover (hf : Promise f) (hr : Realizes f r) : table r = sampleFlux f := by
  rw [(realizes_iff hf).mp hr]
  have axes (first i : Bool) : axis (encode (sampleFlux f)) first i =
      (sampleFlux f).A first i := by
    simp only [axis, encode, ite_self, (consistency_iff_diagonal hf.1.resolved).mp hf.2 i]
    ring
  refine Fan.Table.ext axes ?_ (fun _ _ _ => rfl)
  intro i j
  simp only [table, axes, encode, ↓reduceIte]
  ring

theorem reconstruct (hf : Promise f) (hr : Realizes f r) :
    ∀ p q : ℝ, eval p q (flux r) = eval p q f := by
  rw [flux, recover hf hr]
  exact Fan.eval_normalize hf.1.resolved

theorem witness (h : compatible r = true) : Promise (flux r) ∧ Realizes (flux r) r := by
  obtain ⟨diag, pairs⟩ := of_decide_eq_true h
  have ht : sampleFlux (flux r) = table r := Fan.sampleFlux_compile _
  have hp : Promise (flux r) := by
    refine ⟨Fan.compile_mem _, (consistency_iff_diagonal (Fan.compile_resolved _)).mpr ?_⟩
    rw [Fan.sampleFlux_compile]
    exact diag
  refine ⟨hp, (realizes_iff hp).mpr ?_⟩
  rw [ht]
  funext ⟨i, j, first⟩
  exact (pairs i j first).symm

theorem compatible_iff : compatible r = true ↔ ∃ f, Promise f ∧ Realizes f r := by
  refine ⟨fun h => ⟨_, witness h⟩, ?_⟩
  rintro ⟨f, hf, hr⟩
  simp only [compatible, decide_eq_true_eq, recover hf hr]
  exact ⟨(consistency_iff_diagonal hf.1.resolved).mp hf.2,
    fun i j first => congrFun ((realizes_iff hf).mp hr).symm (i, j, first)⟩

theorem accepts_iff : (∃ d, discover r = .accepted d) ↔ compatible r = true := by
  by_cases h : compatible r = true
  · have hp := (witness h).1
    rw [discover, if_pos h, Discover.accepts_iff]
    exact iff_of_true ⟨hp.1.resolved, hp.2⟩ h
  · simp [discover, h]

theorem certificate {d : Rays.Certificate} (hd : discover r = .accepted d) :
    0 ≤ d.radius ∧ d.radius ≤ 1 ∧ Join.TernaryCert d ∧ Center.certify (flux r) d = true := by
  rw [discover, if_pos (accepts_iff.mp ⟨d, hd⟩)] at hd
  obtain ⟨_, le, spec⟩ := Discover.burgers_spec hd
  exact ⟨spec.nonneg, le, spec.ternary, spec.certified⟩

/-- Three weights determine each quadratic, including on the reversed interface. -/
theorem coefficients_eq (hf : Promise f) (hr : Realizes f r) :
    Sectors.coefficients (flux r) = Sectors.coefficients f := by
  have eq {p q : Rays.Line} (hp : Language.AtomLine p) (hq : Language.AtomLine q) :
      Rays.quadratic p q (flux r) = Rays.quadratic p q f := by
    have mem : Language.Quadratic (flux r) := Fan.compile_mem _
    obtain ⟨a, ha⟩ := mem.forms hp hq
    obtain ⟨b, hb⟩ := hf.1.forms hp hq
    have same (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) : Rays.form x y a = Rays.form x y b := by
      rw [← Rays.quadratic_sound hx hy ha, ← Rays.quadratic_sound hx hy hb, reconstruct hf hr]
    have left := same 1 0 zero_le_one le_rfl
    have right := same 0 1 le_rfl zero_le_one
    have both := same 1 1 zero_le_one zero_le_one
    simp [Rays.form] at left right both
    rw [ha, hb]
    apply congrArg some
    refine Prod.ext left (Prod.ext ?_ right)
    rw [left, right] at both
    exact_mod_cast add_left_cancel (add_right_cancel both)
  funext rev i j first
  obtain ⟨hp, hq⟩ := Language.generator_lines i j first
  cases rev <;> simp [Sectors.coefficients, Sectors.polynomial, eq hp hq, eq hq hp]

/-- Both the negative search and the positive selection use only sector coefficients. -/
theorem solve_eq (hf : Promise f) (hr : Realizes f r) :
    Discover.solve (flux r) = Discover.solve f := by
  have he := coefficients_eq hf hr
  have test : Classify.test (flux r) = Classify.test f := by
    funext ⟨rev, i, j, first, diag⟩
    simp only [Classify.test, he]
  have selected : Pick.select (flux r) = Pick.select f := by
    simp only [Pick.select, Pick.atCenter, Pick.best, Pick.atSign, Pick.pair, he]
  have resolved : Classify.resolved (flux r) = Classify.resolved f := by
    simp only [Classify.resolved, he]
  simp only [Discover.solve, Classify.classify, resolved, test, selected]

/-- The same certificate also checks against any promised source of the replies. -/
theorem spec (hf : Promise f) (hr : Realizes f r) :
    (∀ p q : ℝ, eval p q (flux r) = eval p q f) ∧
    ∃ d, discover r = .accepted d ∧ 0 ≤ d.radius ∧ d.radius ≤ 1 ∧
      Join.TernaryCert d ∧ Center.certify (flux r) d = true ∧
      Center.certify f d = true ∧ Join.Sharp f d.radius := by
  obtain ⟨d, hd⟩ := accepts_iff.mpr (compatible_iff.mpr ⟨f, hf, hr⟩)
  obtain ⟨lo, hi, ternary, checked⟩ := certificate hd
  have finite : Discover.solve f = .finite d := by
    rw [← solve_eq hf hr]
    rw [discover, if_pos (compatible_iff.mpr ⟨f, hf, hr⟩)] at hd
    exact (Discover.accepted_iff.mp hd).1
  have source := Discover.finite_of_eq finite
  exact ⟨reconstruct hf hr, d, hd, lo, hi, ternary, checked, source.certified, source.sharp⟩

#print axioms realizes_iff
#print axioms unique_replies
#print axioms recover
#print axioms reconstruct
#print axioms witness
#print axioms compatible_iff
#print axioms accepts_iff
#print axioms certificate
#print axioms coefficients_eq
#print axioms solve_eq
#print axioms spec

end NumSpec.Paired
