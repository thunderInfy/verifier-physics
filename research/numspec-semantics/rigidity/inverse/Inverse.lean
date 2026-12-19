/-! Invert three Burgers observations at unit scale. See replay.py for the module header. -/

namespace NumSpec.Rigidity.Inverse

open Language (Atom Quadratic)
open Rays (Certificate)

private def pos (p : Flux) : Flux := .max p (.sub .L .L)

private def gap (p q : Flux) : Flux :=
  .scale (1/2) (.square (pos (.sub p (pos q))))

private def correction (a u : ℚ) (p q : Flux) : Flux :=
  .sub (.scale a (gap p q)) (.scale u (gap q p))

/-- Compile the joint construction with rational coefficients, before checking feasibility. -/
def compile (m a b z : ℚ) : Flux :=
  let u := min z (m - a)
  let base := Flux.scale (1/2) (.add (.square (pos .L)) (.square (pos (.scale (-1) .R))))
  .add (.add base (correction a u .L .R))
    (correction b (z - u) (.scale (-1) .R) (.scale (-1) .L))

private theorem gap_quadratic {p q : Flux} (hp : Atom p) (hq : Atom q) :
    Quadratic (gap p q) :=
  .scale _ (.square (.posSub hp (.max hq .zero)))

private theorem correction_quadratic (a u : ℚ) {p q : Flux} (hp : Atom p) (hq : Atom q) :
    Quadratic (correction a u p q) :=
  .sub (.scale _ (gap_quadratic hp hq)) (.scale _ (gap_quadratic hq hp))

theorem compile_quadratic (m a b z : ℚ) : Quadratic (compile m a b z) :=
  .add (.add (.scale _ (.add (.square (.atom (.max .L .zero)))
    (.square (.atom (.max (.neg .R) .zero))))) (correction_quadratic _ _ .L .R))
    (correction_quadratic _ _ (.neg .R) (.neg .L))

theorem eval_compile (m a b z : ℚ) (p q : ℝ) :
    eval p q (compile m a b z) = Joint.flux m a b z p q := by
  simp [compile, correction, gap, pos, eval, Joint.flux, Joint.H, Joint.G, Sharp.E, Sharp.P]
  ring

def observe (f : Flux) : Triple ℚ :=
  (eval 1 0 f, eval 0 (-1) f, eval (-1) 1 f)

def Matches (F : ℝ → ℝ → ℝ) (x y w : ℚ) : Prop :=
  F 1 0 = x ∧ F 0 (-1) = y ∧ F (-1) 1 = w

def axis (x : ℚ) := 2 * x - 1
def mixed (w : ℚ) := -2 * w
def budget (a b z : ℚ) := max (max a b) ((a + b + z) / 2)

def optimum (x y w : ℚ) := 1 / (1 + budget (axis x) (axis y) (mixed w))

def candidate (x y w : ℚ) : Flux :=
  let a := axis x
  let b := axis y
  let z := mixed w
  compile (budget a b z) a b z

/-- Return the compiled expression with the certificate selected by Burgers discovery. -/
def synthesize (x y w : ℚ) : Option (Flux × Certificate) :=
  if 0 ≤ axis x ∧ 0 ≤ axis y ∧ 0 ≤ mixed w then
    let f := candidate x y w
    match Discover.burgers f with
    | .accepted d => some (f, d)
    | _ => none
  else none

variable {x y w : ℚ} {F : ℝ → ℝ → ℝ}

theorem matches_iff_values :
    Matches F x y w ↔ Joint.Values F 1 (axis x) (axis y) (mixed w) := by
  simp only [Matches, Joint.Values, axis, mixed]
  push_cast
  constructor <;> rintro ⟨hx, hy, hw⟩ <;> refine ⟨?_, ?_, ?_⟩ <;> linarith

theorem observe_iff {f : Flux} :
    observe f = (x, y, w) ↔ Matches (fun p q => eval p q f) x y w := by
  have cast (p q v : ℚ) : eval p q f = v ↔ eval (p : ℝ) (q : ℝ) f = v := by
    rw [eval_cast, Rat.cast_inj]
  simp only [observe, Prod.mk.injEq, Matches, cast, Rat.cast_one, Rat.cast_neg, Rat.cast_zero]

/-- The universal comparison allows arbitrary real fluxes and all real thresholds. -/
theorem upper_bound (ha : 0 ≤ axis x) (hb : 0 ≤ axis y) (hz : 0 ≤ mixed w)
    {c : ℝ} (hf : Consistent F) (hm : Matches F x y w) (hc : UnderCFL F c) :
    c ≤ (optimum x y w : ℝ) := by
  have bound := Joint.radius_isGreatest (t := 1) (a := axis x) (b := axis y) (z := mixed w)
    zero_lt_one (by exact_mod_cast ha) (by exact_mod_cast hb) (by exact_mod_cast hz)
  simp only [optimum, budget]
  push_cast
  exact bound.2 ⟨F, hf, hc, matches_iff_values.mp hm⟩

private theorem candidate_spec (ha : 0 ≤ axis x) (hb : 0 ≤ axis y) (hz : 0 ≤ mixed w) :
    let f := candidate x y w
    let F : ℝ → ℝ → ℝ := fun p q => eval p q f
    Consistent F ∧ Matches F x y w ∧ 0 < (optimum x y w : ℝ) ∧
      UnderCFL F (optimum x y w) := by
  let a : ℝ := axis x
  let b : ℝ := axis y
  let z : ℝ := mixed w
  let m : ℝ := budget (axis x) (axis y) (mixed w)
  have ma : 0 ≤ (axis x : ℝ) := by exact_mod_cast ha
  have mb : 0 ≤ (axis y : ℝ) := by exact_mod_cast hb
  have mz : 0 ≤ (mixed w : ℝ) := by exact_mod_cast hz
  have eq : m = max (max a b) ((a + b + z) / 2) := by simp [m, budget, a, b, z]
  obtain ⟨hab, total⟩ := max_le_iff.mp eq.ge
  obtain ⟨am, bm⟩ := max_le_iff.mp hab
  have feas : Joint.Feasible m a b z := ⟨ma, mb, mz, am, bm, by linarith only [total]⟩
  let r : ℝ := optimum x y w
  have er : r = 1 / (1 + m) := by simp [r, optimum, m]
  have hr : 0 < r := by
    rw [er]
    exact one_div_pos.mpr (add_pos_of_pos_of_nonneg zero_lt_one (ma.trans am))
  have inv : 1 / r - 1 = m := by
    rw [er, one_div_one_div, add_comm (1 : ℝ), add_sub_cancel_right]
  have hs := Joint.simultaneous hr (show Joint.Feasible (1 / r - 1) a b z by rwa [inv])
  rw [inv] at hs
  have he : (fun p q : ℝ => eval p q (candidate x y w)) = Joint.flux m a b z :=
    funext fun p => funext fun q => eval_compile _ _ _ _ p q
  dsimp only
  rw [he]
  exact ⟨hs.1, matches_iff_values.mpr (hs.2.2 1 zero_le_one), hr, hs.2.1⟩

/-- Facts about the returned pair, including checker acceptance via `checked.certified`. -/
structure Solution (x y w : ℚ) (f : Flux) (d : Certificate) : Prop where
  quadratic : Quadratic f
  accepted : Discover.burgers f = .accepted d
  checked : Discover.FiniteSpec f d
  consistent : Consistent (fun p q => eval p q f)
  observations : observe f = (x, y, w)
  radius : d.radius = optimum x y w
  positive : 0 < (d.radius : ℝ)
  monotone : UnderCFL (fun p q => eval p q f) d.radius
  optimal : ∀ {G : ℝ → ℝ → ℝ} {c : ℝ},
    Consistent G → Matches G x y w → UnderCFL G c → c ≤ (d.radius : ℝ)

theorem synthesize_complete (ha : 0 ≤ axis x) (hb : 0 ≤ axis y) (hz : 0 ≤ mixed w) :
    ∃ d, synthesize x y w = some (candidate x y w, d) ∧ Solution x y w (candidate x y w) d := by
  let f := candidate x y w
  have hq : Quadratic f := compile_quadratic _ _ _ _
  obtain ⟨hf, hm, hp, hc⟩ := candidate_spec ha hb hz
  obtain ⟨d, he, _, hs⟩ := Discover.of_quadratic hq hf
  have accept := Discover.accepted_iff.mpr ⟨he, hf⟩
  have result : synthesize x y w = some (f, d) := by
    change Discover.burgers (candidate x y w) = .accepted d at accept
    simp [synthesize, ha, hb, hz, accept, f]
  -- Sharpness gives both monotonicity at the discovered radius and a lower
  -- bound on it from the monotonicity of the joint construction.
  have mono := (underCFL_eval_iff f d.radius).mpr
    ((hs.sharp.1 _ (by exact_mod_cast hs.nonneg)).mpr le_rfl)
  have lo := (hs.sharp.1 _ hp.le).mp ((underCFL_eval_iff f _).mp hc)
  have hi := upper_bound ha hb hz hf hm mono
  have eq : d.radius = optimum x y w := Rat.cast_injective (le_antisymm hi lo)
  refine ⟨d, result, hq, accept, hs, hf, observe_iff.mpr hm, eq, hp.trans_le lo, mono, ?_⟩
  intro G c hg hmatch h
  exact (upper_bound ha hb hz hg hmatch h).trans lo

theorem synthesize_sound {f : Flux} {d : Certificate}
    (he : synthesize x y w = some (f, d)) : Solution x y w f d := by
  by_cases h : 0 ≤ axis x ∧ 0 ≤ axis y ∧ 0 ≤ mixed w
  · obtain ⟨k, hk, hs⟩ := synthesize_complete h.1 h.2.1 h.2.2
    rw [hk] at he
    cases he
    exact hs
  · simp [synthesize, h] at he

/-- At zero the box only contains the zero triple. Rejection concerns positive CFLs. -/
theorem rejected_iff :
    synthesize x y w = none ↔
      ¬ ∃ (F : ℝ → ℝ → ℝ) (c : ℝ), 0 < c ∧ Consistent F ∧ Matches F x y w ∧ UnderCFL F c := by
  constructor
  · rintro hn ⟨F, c, hp, hf, hm, hc⟩
    obtain ⟨ha, hb, hz, _⟩ := Joint.necessary hp zero_lt_one hf hc (matches_iff_values.mp hm)
    obtain ⟨d, hd, _⟩ := synthesize_complete (x := x) (y := y) (w := w)
      (by exact_mod_cast ha) (by exact_mod_cast hb) (by exact_mod_cast hz)
    rw [hn] at hd
    contradiction
  · intro hn
    cases he : synthesize x y w with
    | none => rfl
    | some pair =>
      obtain ⟨f, d⟩ := pair
      have hs := synthesize_sound he
      exact (hn ⟨_, _, hs.positive, hs.consistent, observe_iff.mp hs.observations, hs.monotone⟩).elim

namespace Examples

theorem local_observations : observe Paper.localFlux = (3/4, 3/4, -1/2) := by decide +kernel

theorem local_defects :
    let (x, y, w) := observe Paper.localFlux
    (axis x, axis y, mixed w) = (1/2, 1/2, 1) := by decide +kernel

private def reported : Discover.BurgersResult → Option ℚ
  | .accepted d => some d.radius
  | _ => none

theorem local_third :
    ∃ d, Discover.burgers Paper.localFlux = .accepted d ∧
      d.radius = 1/3 ∧ Center.certify Paper.localFlux d = true := by
  have h : reported (Discover.burgers Paper.localFlux) = some (1/3) := by decide +kernel
  cases he : Discover.burgers Paper.localFlux with
  | accepted d =>
    rw [he] at h
    exact ⟨d, rfl, Option.some.inj h, (Discover.burgers_spec he).2.2.certified⟩
  | _ => simp [he, reported] at h

/-- Feed the measured values to the solver and compare at a fourth input. -/
theorem synthesized_half :
    let (x, y, w) := observe Paper.localFlux
    ∃ f d, synthesize x y w = some (f, d) ∧ Solution x y w f d ∧
      d.radius = 1/2 ∧ Center.certify f d = true ∧
      eval (1 : ℚ) (-1/2) f = 15/16 ∧ eval (1 : ℚ) (-1/2) Paper.localFlux = 17/16 := by
  rw [local_observations]
  obtain ⟨d, he, hs⟩ := synthesize_complete (x := 3/4) (y := 3/4) (w := -1/2)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
  exact ⟨_, d, he, hs, hs.radius.trans (by decide +kernel), hs.checked.certified,
    by decide +kernel, by decide +kernel⟩

theorem rejected_sample : synthesize (1/2) (1/2) (1/4) = none := by
  rw [synthesize, if_neg (by decide +kernel)]

end Examples

end NumSpec.Rigidity.Inverse
