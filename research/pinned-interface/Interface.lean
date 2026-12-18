import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Convex.Function
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Quadratic entropy and two-state fluxes. All jumps are right minus left. -/

noncomputable section
namespace PinnedInterface

/-- The derivative witnesses are η' = v, η'' = k, f' = s and q' = v f'. -/
def Pair (f η q v : ℝ → ℝ) : Prop :=
  ConvexOn ℝ Set.univ η ∧ ∀ u : ℝ,
    HasDerivAt η (v u) u ∧
    (∃ k : ℝ, 0 ≤ k ∧ HasDerivAt v k u) ∧
    ∃ s : ℝ, HasDerivAt f s u ∧ HasDerivAt q (v u * s) u

def Q (f q v : ℝ → ℝ) (x y F : ℝ) : ℝ :=
  (v y * f y - q y) - (v x * f x - q x) - (v y - v x) * F

def Interface (f η q v : ℝ → ℝ) (x y F : ℝ) : Prop :=
  Pair f η q v ∧ 0 ≤ Q f q v x y F

theorem standardPair :
    Pair (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u) := by
  constructor
  · refine ⟨convex_univ, ?_⟩
    intro x _ y _ a b ha hb hab
    simp only [smul_eq_mul]
    nlinarith only [mul_nonneg (mul_nonneg ha hb) (sq_nonneg (x - y)),
      congrArg (fun t => t * (a * x^2 + b * y^2)) hab]
  intro u
  have h : HasDerivAt (fun t : ℝ => t^2/2) u u := by
    convert ((hasDerivAt_id' u).pow 2).div_const 2 using 1
    ring
  refine ⟨h, ⟨1, zero_le_one, hasDerivAt_id' u⟩, u, h, ?_⟩
  convert ((hasDerivAt_id' u).pow 3).div_const 3 using 1
  ring

theorem doubledPair :
    Pair (fun u => u^2) (fun u => u^2) (fun u => 4*u^3/3) (fun u => 2*u) := by
  constructor
  · refine ⟨convex_univ, ?_⟩
    intro x _ y _ a b ha hb hab
    simp only [smul_eq_mul]
    nlinarith only [mul_nonneg (mul_nonneg ha hb) (sq_nonneg (x - y)),
      congrArg (fun t => t * (a * x^2 + b * y^2)) hab]
  intro u
  have h : HasDerivAt (fun t : ℝ => t^2) (2*u) u := by
    convert (hasDerivAt_id' u).pow 2 using 1
    ring
  refine ⟨h, ⟨2, by norm_num, ?_⟩, 2*u, h, ?_⟩
  · convert (hasDerivAt_id' u).const_mul 2 using 1
    ring
  · convert (((hasDerivAt_id' u).pow 3).const_mul 4).div_const 3 using 1
    ring

/-- Scaling both f and η by c multiplies ψ by c². The polynomial S extends
[ψ]/[v] with S(x,x) = f(x). No cancellation of a zero jump. -/
def star (c x y : ℝ) : ℝ := c * (x^2 + x*y + y^2) / 6

theorem star_spec (c x y : ℝ) (hc : 0 < c) :
    let ψ := fun u : ℝ => (c*u) * (c*u^2/2) - c^2*u^3/3
    (c*y - c*x) * star c x y = ψ y - ψ x ∧
    (x ≠ y → c*y - c*x ≠ 0 ∧ star c x y = (ψ y - ψ x)/(c*y - c*x)) ∧
    star c x x = c*x^2/2 := by
  intro ψ
  have hj : (c*y - c*x) * star c x y = ψ y - ψ x := by unfold ψ star; ring
  refine ⟨hj, ?_, by unfold star; ring⟩
  intro h
  have hn : c*y - c*x ≠ 0 := by
    rw [← mul_sub]
    exact mul_ne_zero hc.ne' (sub_ne_zero.mpr h.symm)
  exact ⟨hn, (eq_div_iff hn).mpr ((mul_comm _ _).trans hj)⟩

def residual (x y F : ℝ) : ℝ := (y^3 - x^3)/6 - (y - x)*F

theorem standardQ (x y F : ℝ) :
    Q (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y F = residual x y F ∧
    residual x y F = -(y - x)*(F - star 1 x y) := by
  unfold Q residual star
  constructor <;> ring

theorem doubledQ (x y F : ℝ) :
    Q (fun u => u^2) (fun u => 4*u^3/3) (fun u => 2*u) x y (2*F) = 4 * residual x y F ∧
    4 * residual x y F = -(2*y - 2*x)*(2*F - star 2 x y) := by
  unfold Q residual star
  constructor <;> ring

theorem diagonal (f q v : ℝ → ℝ) (x F : ℝ) : Q f q v x x F = 0 := by
  simp [Q]

/-- A single viscosity bound suffices even when the viscosity varies by interface. -/
theorem viscous (x y a : ℝ) (hx : |x| ≤ a) (hy : |y| ≤ a) :
    0 ≤ residual x y ((x^2 + y^2)/4 - a/2*(y - x)) := by
  have hd : 0 ≤ 6*a - (y - x) := by
    linarith [abs_nonneg x, neg_le_abs x, le_abs_self y]
  calc
    0 ≤ (y - x)^2 * (6*a - (y - x)) / 12 := by positivity
    _ = _ := by unfold residual; ring

/-- The splitting rule is shared by the sum and the squared maximum.
Only the compression sector with x ≥ 0 ≥ y needs a bound on the combination. -/
theorem splitFlux (G : ℝ → ℝ → ℝ)
    (left : ∀ a, 0 ≤ a → G a 0 = a^2/2)
    (right : ∀ b, 0 ≤ b → G 0 b = b^2/2)
    (both : ∀ a b, 0 ≤ a → 0 ≤ b → (a^2 + b^2)/4 ≤ G a b)
    (x y : ℝ) : 0 ≤ residual x y (G (max x 0) (max (-y) 0)) := by
  rcases le_total 0 x with hx | hx <;> rcases le_total 0 y with hy | hy
  · rw [max_eq_left hx, max_eq_right (neg_nonpos.mpr hy), left x hx]
    calc
      0 ≤ (y - x)^2 * (2*x + y)/6 := by positivity
      _ = _ := by unfold residual; ring
  · have h := both x (-y) hx (neg_nonneg.mpr hy)
    rw [max_eq_left hx, max_eq_left (neg_nonneg.mpr hy)]
    have hs : 0 ≤ (x - y) * (G x (-y) - (x^2 + (-y)^2)/4) :=
      mul_nonneg (sub_nonneg.mpr (hy.trans hx)) (sub_nonneg.mpr h)
    have hd := pow_nonneg (sub_nonneg.mpr (hy.trans hx)) 3
    unfold residual
    linarith only [hd, hs]
  · rw [max_eq_right hx, max_eq_right (neg_nonpos.mpr hy), left 0 le_rfl]
    unfold residual
    linarith only [pow_nonneg hy 3, pow_nonneg (neg_nonneg.mpr hx) 3]
  · rw [max_eq_right hx, max_eq_left (neg_nonneg.mpr hy), right _ (neg_nonneg.mpr hy)]
    calc
      0 ≤ (y - x)^2 * (2*(-y) + (-x))/6 := by
        have := neg_nonneg.mpr hx
        have := neg_nonneg.mpr hy
        positivity
      _ = _ := by unfold residual; ring


theorem rootMax (x y : ℝ) : (x + y + Real.sqrt ((x - y)^2))/2 = max x y := by
  rw [Real.sqrt_sq_eq_abs]
  rcases le_total x y with h | h
  · rw [max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)]
    ring
  · rw [max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)]
    ring

theorem positivePart (x : ℝ) : (x + Real.sqrt (x^2))/2 = max x 0 := by
  simpa using rootMax x 0

theorem negativePart (y : ℝ) : (y - Real.sqrt (y^2))/2 = -(max (-y) 0) := by
  rw [← positivePart, neg_sq]
  ring

def eo (x y : ℝ) : ℝ :=
  ((x + Real.sqrt (x^2))/2)^2/2 + ((y - Real.sqrt (y^2))/2)^2/2

def integral (x y : ℝ) : ℝ :=
  (x^2 + y^2)/4 - (y*Real.sqrt (y^2) - x*Real.sqrt (x^2))/4

def godunov (x y : ℝ) : ℝ :=
  (((x + Real.sqrt (x^2))/2 - (y - Real.sqrt (y^2))/2 +
    Real.sqrt (((x + Real.sqrt (x^2))/2 + (y - Real.sqrt (y^2))/2)^2))/2)^2/2

def lf (x y lam : ℝ) : ℝ := (x^2 + y^2)/4 - (y - x)/(2*lam)

def localFlux (x y : ℝ) : ℝ :=
  (x^2 + y^2)/4 - (Real.sqrt (x^2) + Real.sqrt (y^2) +
    Real.sqrt ((Real.sqrt (x^2) - Real.sqrt (y^2))^2))/4*(y - x)

def doubledFlux (x y : ℝ) : ℝ :=
  (x^2 + y^2)/2 - (Real.sqrt (x^2) + Real.sqrt (y^2) +
    Real.sqrt ((Real.sqrt (x^2) - Real.sqrt (y^2))^2))/2*(y - x)

theorem engquistOsher (x y : ℝ) :
    Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y (eo x y) := by
  refine ⟨standardPair, ?_⟩
  rw [(standardQ ..).1, eo, positivePart, negativePart, neg_sq]
  apply splitFlux (fun a b => a^2/2 + b^2/2)
  · intros; ring
  · intros; ring
  · intro a b _ _
    linarith [sq_nonneg a, sq_nonneg b]

theorem integral_eq (x y : ℝ) : integral x y = eo x y := by
  unfold integral eo
  linarith only [Real.sq_sqrt (sq_nonneg x), Real.sq_sqrt (sq_nonneg y)]

theorem integralEO (x y : ℝ) :
    Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y (integral x y) := by
  rw [integral_eq]
  exact engquistOsher x y

theorem squaredGodunov (x y : ℝ) :
    Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y (godunov x y) := by
  refine ⟨standardPair, ?_⟩
  rw [(standardQ ..).1, godunov, positivePart, negativePart, sub_neg_eq_add,
    ← sub_eq_add_neg, rootMax]
  apply splitFlux (fun a b => (max a b)^2/2)
  · intro a ha; rw [max_eq_left ha]
  · intro b hb; rw [max_eq_right hb]
  · intro a b ha hb
    have hl := pow_le_pow_left₀ ha (le_max_left a b) 2
    have hr := pow_le_pow_left₀ hb (le_max_right a b) 2
    linarith

theorem laxFriedrichs (x y lam : ℝ) (hl : 0 < lam) (hx : lam * |x| ≤ 1) (hy : lam * |y| ≤ 1) :
    Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y (lf x y lam) := by
  refine ⟨standardPair, ?_⟩
  have bound (z : ℝ) (h : lam * |z| ≤ 1) : |z| ≤ 1/lam := by
    exact (le_div_iff₀ hl).mpr ((mul_comm _ _).trans_le h)
  have hden : 0 < 2*lam := by positivity
  have eq : (y - x)/(2*lam) = (1/lam)/2*(y - x) := by
    apply (div_eq_iff hden.ne').mpr
    field_simp
  rw [(standardQ ..).1, lf, eq]
  exact viscous x y _ (bound x hx) (bound y hy)

theorem local_nonneg (x y : ℝ) : 0 ≤ residual x y (localFlux x y) := by
  have h := viscous x y (max |x| |y|) (le_max_left ..) (le_max_right ..)
  rw [← rootMax] at h
  unfold localFlux
  rw [Real.sqrt_sq_eq_abs x, Real.sqrt_sq_eq_abs y]
  convert h using 2
  ring

theorem rusanov (x y : ℝ) :
    Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y (localFlux x y) := by
  refine ⟨standardPair, ?_⟩
  rw [(standardQ ..).1]
  exact local_nonneg x y

theorem doubledRusanov (x y : ℝ) :
    Interface (fun u => u^2) (fun u => u^2) (fun u => 4*u^3/3) (fun u => 2*u) x y (doubledFlux x y) := by
  refine ⟨doubledPair, ?_⟩
  have he : doubledFlux x y = 2 * localFlux x y := by unfold doubledFlux localFlux; ring
  rw [he, (doubledQ ..).1]
  exact mul_nonneg (by norm_num) (local_nonneg x y)


/-- Negative control for the no-CFL benchmark reading, λ = 2. -/
theorem droppedBound :
    (0 : ℝ) < 2 ∧ 1 < (2 : ℝ) * |(-2 : ℝ)| ∧
    Q (fun u => u^2/2) (fun u => u^3/3) (fun u => u) (-2) 2 (lf (-2) 2 2) < 0 := by
  norm_num [Q, lf]

/-- Swapping only the flux arguments fails on an increasing interface. -/
theorem wrongDirection :
    Q (fun u => u^2/2) (fun u => u^3/3) (fun u => u) 0 1 (eo 1 0) < 0 := by
  norm_num [Q, eo]

/-- A nonzero value distinguishes the doubled equation from weaker normalizations. -/
theorem scaleCheck :
    Q (fun u => u^2) (fun u => 4*u^3/3) (fun u => 2*u) (-1) 1 (doubledFlux (-1) 1) = 16/3 := by
  norm_num [Q, doubledFlux]

#print axioms engquistOsher
#print axioms laxFriedrichs
#print axioms rusanov
#print axioms integralEO
#print axioms squaredGodunov
#print axioms doubledRusanov
#print axioms star_spec
#print axioms diagonal
#print axioms droppedBound
#print axioms wrongDirection
#print axioms scaleCheck

end PinnedInterface
end
