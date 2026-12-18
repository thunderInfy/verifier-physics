import PhysVerify.Scheme
import Mathlib.Topology.Algebra.Ring.Real
import Mathlib.Tactic.FunProp

/-! Manual translations of the archived scalar updates. Stencil indices 0 through 4
are j-2 through j+2. Only the step, never a singular flux, is extended at zero. -/
noncomputable section
namespace ClosedCFL

open PhysVerify.Scheme

abbrev Update := (Fin 5 → ℝ) → ℝ

structure Source where
  domain : ℝ → Prop
  step : ∀ lam, domain lam → Update

def regular (f : ℝ → Update) : Source := ⟨fun _ => True, fun lam _ => f lam⟩
def singular (f : ∀ lam : ℝ, lam ≠ 0 → Update) : Source := ⟨fun lam => lam ≠ 0, f⟩

def Positive (H : Update) : Prop :=
  NonnegComb H ∧ ∀ w, (∀ k, 0 ≤ w k) → 0 ≤ H w

theorem positive_of_comb {H : Update} (h : NonnegComb H) : Positive H :=
  ⟨h, fun _ hw => h.nonneg hw⟩

/-- Agreement on the entire source domain. The interval is quantified in ν directly,
independently of whether λ = ν/a would be a positive time-step ratio. -/
structure Closed (P : Update → Prop) (a lo hi : ℝ) (src : Source)
    (ext : ℝ → Update) (atZero : Update) : Prop where
  speed : a ≠ 0
  agrees : ∀ lam h, src.step lam h = ext (a * lam)
  continuous : ∀ w, Continuous fun ν => ext ν w
  zero : ext 0 = atZero
  interval : ∀ ν, lo ≤ ν → ν ≤ hi → P (ext ν)

/-- In particular the old positive-step conclusion holds on the literal source. -/
theorem Closed.onSource {P a lo hi src ext z} (h : Closed P a lo hi src ext z)
    (lam : ℝ) (hd : src.domain lam) (hl : lo ≤ a * lam) (hu : a * lam ≤ hi) :
    P (src.step lam hd) := by
  rw [h.agrees]
  exact h.interval _ hl hu

def center : Update := fun w => w 2
def average : Update := fun w => (w 3 + w 1) / 2

/-! LF and quadratic viscosity share a three-point polynomial and the same
coefficient test. The TVD proof uses both sides of the interface bound. -/

def three (ν q : ℝ) : Update :=
  fun w => (q + ν) / 2 * w 1 + (1 - q) * w 2 + (q - ν) / 2 * w 3

theorem three_bounds (ν q : ℝ) (hl : -q ≤ ν) (hr : ν ≤ q) (hq : q ≤ 1) :
    Positive (three ν q) ∧ TVD (three ν q) := by
  have l : 0 ≤ (q + ν) / 2 := by linarith
  have r : 0 ≤ (q - ν) / 2 := by linarith
  constructor
  · apply positive_of_comb
    refine nonnegComb_of 0 _ _ _ 0 le_rfl l (sub_nonneg.mpr hq) r le_rfl ?_
    intro w
    simp [three]
  · refine tvd_of_incremental _ (fun _ _ _ _ _ => (q - ν) / 2)
      (fun _ _ _ _ _ => (q + ν) / 2) ?_ (fun _ _ _ _ _ => r) (fun _ _ _ _ _ => l) ?_
    · intro w
      unfold three
      ring
    · intros
      linarith

def lf (ν : ℝ) := three ν 1

def lfFlux (lam : ℝ) (_ : lam ≠ 0) : Update :=
  let F := fun L R : ℝ => 1 * (L + R) / 2 - (R - L) / (2 * lam)
  fun w => w 2 - lam * (F (w 2) (w 3) - F (w 1) (w 2))

def lfUpdate (lam : ℝ) : Update :=
  fun w => (w 3 + w 1) / 2 - (-1 / 2) * lam * (w 3 - w 1) / 2

theorem lf_continuous (w) : Continuous fun ν => lf ν w := by
  unfold lf three
  fun_prop

theorem lf_zero : lf 0 = average := by
  funext w
  unfold lf three average
  ring

theorem lf_positive (ν : ℝ) (hl : -1 ≤ ν) (hr : ν ≤ 1) : Positive (lf ν) :=
  (three_bounds ν 1 hl hr le_rfl).1

theorem lfFlux_closed : Closed Positive 1 (-1) 1 (singular lfFlux) lf average := by
  refine ⟨one_ne_zero, ?_, lf_continuous, lf_zero, lf_positive⟩
  intro lam h
  change lam ≠ 0 at h
  funext w
  change lfFlux lam h w = _
  unfold lfFlux lf three
  dsimp
  field_simp
  ring

theorem lfUpdate_closed : Closed Positive (-1 / 2) (-1) 1 (regular lfUpdate) lf average := by
  refine ⟨by norm_num, ?_, lf_continuous, lf_zero, lf_positive⟩
  intro lam _
  funext w
  change lfUpdate lam w = _
  unfold lfUpdate lf three
  ring

def qFlux (lam : ℝ) (_ : lam ≠ 0) : Update :=
  let F := fun L R : ℝ => 1 * (L + R) / 2 - ((1 * lam)^2 + 1/4) / (2 * lam) * (R - L)
  fun w => w 2 - lam * (F (w 2) (w 3) - F (w 1) (w 2))

def quadratic (ν : ℝ) := three ν (ν^2 + 1/4)
def smooth : Update := fun w => w 2 + (w 3 - 2 * w 2 + w 1) / 8

theorem q_bounds (ν : ℝ) (hl : 0 ≤ ν) (hr : ν ≤ 433 / 500) :
    Positive (quadratic ν) ∧ TVD (quadratic ν) := by
  apply three_bounds
  · nlinarith [sq_nonneg ν]
  · nlinarith [sq_nonneg (ν - 1/2)]
  · nlinarith [mul_nonneg (sub_nonneg.mpr hr) (show 0 ≤ 433 / 500 + ν by linarith)]

theorem q_closed {P : Update → Prop} (pick : ∀ H, Positive H ∧ TVD H → P H) :
    Closed P 1 0 (433 / 500) (singular qFlux) quadratic smooth := by
  refine ⟨one_ne_zero, ?_, ?_, ?_, fun ν hl hr => pick _ (q_bounds ν hl hr)⟩
  · intro lam h
    change lam ≠ 0 at h
    funext w
    change qFlux lam h w = _
    unfold qFlux quadratic three
    dsimp
    field_simp
    ring
  · intro w
    unfold quadratic three
    fun_prop
  · funext w
    unfold quadratic three smooth
    ring

theorem q_positive : Closed Positive 1 0 (433 / 500) (singular qFlux) quadratic smooth :=
  q_closed (fun _ h => h.1)

theorem q_tvd : Closed TVD 1 0 (433 / 500) (singular qFlux) quadratic smooth :=
  q_closed (fun _ h => h.2)

/-- A center impulse distinguishes both polynomial limits from an identity patch. -/
theorem zero_control :
    lf 0 (unitVec 2) = 0 ∧ quadratic 0 (unitVec 2) = 3 / 4 ∧ center (unitVec 2) = 1 := by
  norm_num [lf, quadratic, three, center, unitVec, show (1 : Fin 5) ≠ 2 by decide,
    show (3 : Fin 5) ≠ 2 by decide]

/-- Taking |ν| would reverse the selected neighbor on the missing negative half. -/
theorem sign_control :
    lf (-1) (unitVec 3) = 1 ∧ lf |(-1 : ℝ)| (unitVec 3) = 0 := by
  norm_num [lf, three, unitVec, show (1 : Fin 5) ≠ 3 by decide]

/-! The two distinct speed-one files have the same flux. The update-form file has
speed 3/2. SSPRK2 uses two shifted first-stage values, including j-2. -/

def upFlux (lam : ℝ) : Update :=
  fun w => w 2 - lam * (1 * w 2 - 1 * w 1)

def upUpdate (lam : ℝ) : Update :=
  fun w => w 2 - (3 / 2) * lam * (w 2 - w 1)

def upwind (ν : ℝ) := three ν ν

theorem up_closed (a : ℝ) (ha : a ≠ 0) (f : ℝ → Update)
    (hf : ∀ lam, f lam = upwind (a * lam)) :
    Closed Positive a 0 1 (regular f) upwind center := by
  refine ⟨ha, fun lam _ => hf lam, ?_, ?_, ?_⟩
  · intro w
    unfold upwind three
    fun_prop
  · funext w
    simp [upwind, three, center]
  · intro ν hl hr
    exact (three_bounds ν ν (by linarith) le_rfl hr).1

theorem upFlux_closed : Closed Positive 1 0 1 (regular upFlux) upwind center := by
  apply up_closed _ one_ne_zero
  intro lam
  funext w
  unfold upFlux upwind three
  ring

theorem upUpdate_closed : Closed Positive (3 / 2) 0 1 (regular upUpdate) upwind center := by
  apply up_closed _ (by norm_num)
  intro lam
  funext w
  unfold upUpdate upwind three
  ring

def rkUpdate (lam : ℝ) : Update :=
  let stage := fun x y : ℝ => x - 1 * lam * (x - y)
  fun w => (w 2 + (stage (w 2) (w 1) -
    1 * lam * (stage (w 2) (w 1) - stage (w 1) (w 0)))) / 2

def rk (ν : ℝ) : Update :=
  fun w => ν^2 / 2 * w 0 + ν * (1 - ν) * w 1 + (1 + (1 - ν)^2) / 2 * w 2

theorem rk_closed : Closed Positive 1 0 1 (regular rkUpdate) rk center := by
  refine ⟨one_ne_zero, ?_, ?_, ?_, ?_⟩
  · intro lam _
    funext w
    change rkUpdate lam w = _
    unfold rkUpdate rk
    dsimp
    ring
  · intro w
    unfold rk
    fun_prop
  · funext w
    unfold rk center
    ring
  · intro ν hl hr
    apply positive_of_comb
    refine nonnegComb_of (ν^2 / 2) (ν * (1 - ν)) ((1 + (1 - ν)^2) / 2) 0 0
      (by positivity) (mul_nonneg hl (sub_nonneg.mpr hr)) (by positivity) le_rfl le_rfl ?_
    intro w
    simp [rk]

/-! Minmod. Match expr.piecewise, including all square roots. The only divisions
in this source are by 2. We split flat slopes explicitly in the proof. -/

def rootMin (x y : ℝ) := (x + y - Real.sqrt ((x - y)^2)) / 2
def rootMax (x y : ℝ) := (x + y + Real.sqrt ((x - y)^2)) / 2
def rootMM (x y : ℝ) := rootMax 0 (rootMin x y) + rootMin 0 (rootMax x y)

theorem roots (x y : ℝ) : rootMin x y = min x y ∧ rootMax x y = max x y := by
  unfold rootMin rootMax
  rw [Real.sqrt_sq_eq_abs]
  rcases le_total x y with h | h
  · rw [min_eq_left h, max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)]
    constructor <;> ring
  · rw [min_eq_right h, max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)]
    constructor <;> ring

def mm (x y : ℝ) := max 0 (min x y) + min 0 (max x y)

theorem rootMM_eq (x y : ℝ) : rootMM x y = mm x y := by
  simp only [rootMM, (roots _ _).1, (roots _ _).2, mm]

def minmodFlux (lam : ℝ) : Update :=
  let F := fun LL L R : ℝ => 1 * L + 1 / 2 * (1 - 1 * lam) * rootMM (R - L) (L - LL)
  fun w => w 2 - lam * (F (w 1) (w 2) (w 3) - F (w 0) (w 1) (w 2))

def limited (ν : ℝ) : Update :=
  fun w => w 2 - ν * (w 2 - w 1) - ν * (1 - ν) / 2 *
    (mm (w 2 - w 1) (w 3 - w 2) - mm (w 2 - w 1) (w 1 - w 0))

def fraction (x y : ℝ) := if x = 0 then 0 else mm x y / x

theorem factor (x y : ℝ) :
    mm x y = fraction x y * x ∧ 0 ≤ fraction x y ∧ fraction x y ≤ 1 := by
  unfold fraction
  rcases lt_trichotomy x 0 with h | h | h
  · rw [if_neg h.ne, div_mul_cancel₀ _ h.ne]
    have e : mm x y = min 0 (max x y) := by
      rw [mm, max_eq_left ((min_le_left x y).trans h.le), zero_add]
    rw [e]
    refine ⟨rfl, div_nonneg_of_nonpos (min_le_left _ _) h.le, ?_⟩
    rw [div_le_iff_of_neg h, one_mul]
    exact le_min h.le (le_max_left _ _)
  · subst x
    rw [if_pos rfl, mm, max_eq_left (min_le_left _ _), min_eq_left (le_max_left _ _)]
    norm_num
  · rw [if_neg h.ne', div_mul_cancel₀ _ h.ne']
    have e : mm x y = max 0 (min x y) := by
      rw [mm, min_eq_left (h.le.trans (le_max_left x y)), add_zero]
    rw [e]
    refine ⟨rfl, div_nonneg (le_max_left _ _) h.le, ?_⟩
    rw [div_le_iff₀ h, one_mul]
    exact max_le h.le (min_le_left _ _)

def D (ν a b c d : ℝ) :=
  ν + ν * (1 - ν) / 2 * (fraction (c - b) (d - c) - fraction (c - b) (b - a))

theorem D_bounds (ν : ℝ) (hl : 0 ≤ ν) (hr : ν ≤ 1) (a b c d : ℝ) :
    0 ≤ D ν a b c d ∧ D ν a b c d ≤ 1 := by
  obtain ⟨-, p0, p1⟩ := factor (c - b) (d - c)
  obtain ⟨-, q0, q1⟩ := factor (c - b) (b - a)
  have hk : 0 ≤ ν * (1 - ν) / 2 :=
    div_nonneg (mul_nonneg hl (sub_nonneg.mpr hr)) (by norm_num)
  unfold D
  constructor
  · linarith [mul_le_mul_of_nonneg_left (show (-1 : ℝ) ≤
      fraction (c - b) (d - c) - fraction (c - b) (b - a) by linarith) hk, sq_nonneg ν]
  · linarith [mul_le_mul_of_nonneg_left (show
      fraction (c - b) (d - c) - fraction (c - b) (b - a) ≤ 1 by linarith) hk,
      sq_nonneg (1 - ν)]

theorem minmod_closed : Closed TVD 1 0 1 (regular minmodFlux) limited center := by
  refine ⟨one_ne_zero, ?_, ?_, ?_, ?_⟩
  · intro lam _
    funext w
    change minmodFlux lam w = _
    have comm (x y : ℝ) : mm x y = mm y x := by rw [mm, mm, min_comm x y, max_comm x y]
    simp only [minmodFlux, limited, rootMM_eq, one_mul]
    rw [comm (w 3 - w 2) (w 2 - w 1)]
    ring
  · intro w
    unfold limited
    fun_prop
  · funext w
    simp [limited, center]
  · intro ν hl hr
    refine tvd_of_incremental _ (fun _ _ _ _ _ => 0) (fun a b c d _ => D ν a b c d)
      ?_ (fun _ _ _ _ _ => le_rfl) (fun a b c d _ => (D_bounds ν hl hr a b c d).1) ?_
    · intro w
      unfold limited D
      rw [(factor _ _).1, (factor _ _).1]
      ring
    · intro _ a b c d _
      rw [zero_add]
      exact (D_bounds ν hl hr a b c d).2

#print axioms Closed.onSource
#print axioms lfFlux_closed
#print axioms lfUpdate_closed
#print axioms q_positive
#print axioms q_tvd
#print axioms upFlux_closed
#print axioms upUpdate_closed
#print axioms rk_closed
#print axioms minmod_closed
#print axioms zero_control
#print axioms sign_control

end ClosedCFL
