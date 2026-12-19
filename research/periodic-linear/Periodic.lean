import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

noncomputable section
namespace PeriodicLinear

def T (ν d l u r : ℝ) : ℝ := u + ν * ((l - r)/2) + d * ((l + r)/2 - u)

theorem of_coefficients (a b c : ℝ) (h : a + b + c = 1) (l u r : ℝ) :
    a*l + b*u + c*r = T (a-c) (a+c) l u r := by
  rw [show b = 1 - a - c by linarith]
  unfold T
  ring

def Fourier (ν d : ℝ) : Prop :=
  ∀ θ : ℝ, (1 - d + d * Real.cos θ)^2 + (ν * Real.sin θ)^2 ≤ 1

def Bounds (ν d : ℝ) : Prop := ν^2 ≤ d ∧ d ≤ 1

/-- A family of tests shared by the two necessity proofs. -/
private theorem of_tests {ν d : ℝ}
    (h : ∀ m : ℕ, 0 ≤ (d - ν^2) * m + d * (1-d)) : Bounds ν d := by
  have h0 := h 0
  simp only [Nat.cast_zero, mul_zero, zero_add] at h0
  constructor
  · by_contra! hlt
    obtain ⟨m, hm⟩ := exists_nat_gt (d * (1-d) / (ν^2 - d))
    linarith only [h m, (div_lt_iff₀ (sub_pos.mpr hlt)).mp hm]
  · nlinarith [sq_nonneg (d - 1)]

private theorem gap (ν d θ : ℝ) :
    1 - ((1 - d + d * Real.cos θ)^2 + (ν * Real.sin θ)^2) =
      (d - ν^2) * (Real.sin θ)^2 + d * (1-d) * (1 - Real.cos θ)^2 := by
  rw [mul_pow, Real.sin_sq]
  ring

theorem fourier_iff (ν d : ℝ) : Fourier ν d ↔ Bounds ν d := by
  constructor
  · intro h
    apply of_tests
    intro m
    let z := ((m : ℝ) - 1) / (m + 1)
    have hp : 0 < (m : ℝ) + 1 := by positivity
    have hz : -1 ≤ z := (le_div_iff₀ hp).mpr (by linarith [(Nat.cast_nonneg (α := ℝ) m)])
    have hz' : z < 1 := (div_lt_iff₀ hp).mpr (by linarith)
    have hg := sub_nonneg.mpr (h (Real.arccos z))
    rw [gap, Real.sin_sq, Real.cos_arccos hz hz'.le,
      show 1 - z^2 = m * (1 - z)^2 by unfold z; field_simp; ring] at hg
    apply nonneg_of_mul_nonneg_left _ (pow_pos (sub_pos.mpr hz') 2)
    linarith only [hg]
  · rintro ⟨hν, hd⟩ θ
    rw [← sub_nonneg, gap]
    exact add_nonneg (mul_nonneg (sub_nonneg.mpr hν) (sq_nonneg _))
      (mul_nonneg (mul_nonneg ((sq_nonneg ν).trans hν) (sub_nonneg.mpr hd)) (sq_nonneg _))

variable {n : ℕ} [NeZero n]

def step (ν d : ℝ) (u : Fin n → ℝ) (i : Fin n) : ℝ :=
  T ν d (u (i - 1)) (u i) (u (i + 1))

def energy (u : Fin n → ℝ) : ℝ := ∑ i, (u i)^2

def skew (u : Fin n → ℝ) (i : Fin n) : ℝ := (u (i - 1) - u (i + 1))/2

def curve (u : Fin n → ℝ) (i : Fin n) : ℝ := (u (i - 1) + u (i + 1))/2 - u i

def Contractive (ν d : ℝ) : Prop :=
  ∀ (n : ℕ) [NeZero n] (u : Fin n → ℝ), energy (step ν d u) ≤ energy u

theorem conservative (ν d : ℝ) (u : Fin n → ℝ) : ∑ i, step ν d u i = ∑ i, u i := by
  have left : ∑ i, u (i-1) = ∑ i, u i := (Equiv.subRight (1 : Fin n)).sum_comp u
  have right : ∑ i, u (i+1) = ∑ i, u i := Equiv.sum_comp (Equiv.addRight (1 : Fin n)) u
  simp only [step, T, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
    div_eq_mul_inv, ← Finset.sum_mul, left, right]
  ring

theorem dissipation (ν d : ℝ) (u : Fin n → ℝ) :
    energy u - energy (step ν d u) =
      (d - ν^2) * energy (skew u) + d * (1-d) * energy (curve u) := by
  let F (x y : ℝ) := -d*(1+ν)/2*x^2 + d*(1-ν)/2*y^2 - ν*(1-d)*x*y
  let f (i : Fin n) := F (u i) (u (i + 1))
  have shift : (∑ i, f (i - 1)) = ∑ i, f i := (Equiv.subRight (1 : Fin n)).sum_comp f
  have localEq (i : Fin n) :
      (u i)^2 - (step ν d u i)^2 =
        (d - ν^2) * (skew u i)^2 + d * (1-d) * (curve u i)^2 + (f (i-1) - f i) := by
    simp only [step, T, skew, curve, f, F, sub_add_cancel]
    ring
  unfold energy
  rw [← Finset.sum_sub_distrib]
  simp only [localEq, Finset.sum_add_distrib, Finset.sum_sub_distrib,
    ← Finset.mul_sum, shift, sub_self, add_zero]

theorem contractive_of_bounds {ν d : ℝ} (h : Bounds ν d) : Contractive ν d := by
  intro n _ u
  rw [← sub_nonneg, dissipation]
  have pos (v : Fin n → ℝ) : 0 ≤ energy v := Finset.sum_nonneg fun _ _ => sq_nonneg _
  exact add_nonneg (mul_nonneg (sub_nonneg.mpr h.1) (pos _))
    (mul_nonneg (mul_nonneg ((sq_nonneg ν).trans h.1) (sub_nonneg.mpr h.2)) (pos _))

theorem iterate_le {ν d : ℝ} (h : Fourier ν d) (u : Fin n → ℝ) (k : ℕ) :
    energy ((step ν d)^[k] u) ≤ energy u := by
  induction k with
  | zero => exact le_rfl
  | succ k ih =>
    rw [Function.iterate_succ_apply']
    exact (contractive_of_bounds ((fourier_iff ν d).mp h) n _).trans ih

/-- Heights 0, 1, ..., m+1, m, ..., 1. At m = 0 this is the two-cell test. -/
def height (m : ℕ) (i : Fin (2*m+2)) : ℕ := min i.val (2*m+2 - i.val)

def triangle (m : ℕ) (i : Fin (2*m+2)) : ℝ := height m i

private theorem slope (m : ℕ) (i : Fin (2*m+2)) :
    triangle m (i+1) - triangle m i = if i.val < m+1 then 1 else -1 := by
  have hv := Fin.val_add_one i
  simp only [Fin.ext_iff, Fin.val_last] at hv
  unfold triangle
  split
  · have eq : height m (i+1) = height m i + 1 := by
      simp only [height, hv, min_def]
      split_ifs <;> omega
    rw [eq, Nat.cast_add, Nat.cast_one]
    ring
  · have eq : height m i = height m (i+1) + 1 := by
      simp only [height, hv, min_def]
      split_ifs <;> omega
    rw [eq, Nat.cast_add, Nat.cast_one]
    ring

private theorem triangle_energy (m : ℕ) :
    energy (skew (triangle m)) = 2 * m ∧ energy (curve (triangle m)) = 2 := by
  let peak : Fin (2*m+2) := ⟨m+1, by omega⟩
  let corner (i : Fin (2*m+2)) : ℝ := (if i = 0 then 1 else 0) + (if i = peak then 1 else 0)
  have point (i : Fin (2*m+2)) :
      (skew (triangle m) i)^2 = 1 - corner i ∧ (curve (triangle m) i)^2 = corner i := by
    have prev := slope m (i-1)
    have next := slope m i
    rw [sub_add_cancel] at prev
    have hv := Fin.val_add_one (i-1)
    simp only [sub_add_cancel, Fin.ext_iff, Fin.val_last] at hv
    rw [show skew (triangle m) i =
        -((triangle m i - triangle m (i-1)) + (triangle m (i+1) - triangle m i))/2 by
          unfold skew; ring,
      show curve (triangle m) i =
        ((triangle m (i+1) - triangle m i) - (triangle m i - triangle m (i-1)))/2 by
          unfold curve; ring, prev, next]
    simp only [corner, peak, Fin.ext_iff, Fin.val_zero]
    split_ifs <;> first | norm_num; done | split at hv <;> omega
  have total : ∑ i, corner i = 2 := by
    simp [corner, Finset.sum_add_distrib]
    norm_num
  unfold energy
  simp only [fun i => (point i).1, fun i => (point i).2, Finset.sum_sub_distrib, total]
  simp

theorem triangle_loss (ν d : ℝ) (m : ℕ) :
    energy (triangle m) - energy (step ν d (triangle m)) =
      2 * ((d - ν^2) * m + d * (1-d)) := by
  rw [dissipation, (triangle_energy m).1, (triangle_energy m).2]
  ring

theorem contractive_iff (ν d : ℝ) : Contractive ν d ↔ Bounds ν d := by
  refine ⟨fun h => of_tests fun m => ?_, contractive_of_bounds⟩
  have he := sub_nonneg.mpr (h _ (triangle m))
  rw [triangle_loss] at he
  linarith only [he]

theorem fourier_iff_contractive (ν d : ℝ) : Fourier ν d ↔ Contractive ν d :=
  (fourier_iff ν d).trans (contractive_iff ν d).symm

/-- Real and imaginary stencil inputs for the mode exp(i k θ), k = -1,0,1. -/
theorem symbol_sq (ν d θ : ℝ) :
    (T ν d (Real.cos (-θ)) 1 (Real.cos θ))^2 +
    (T ν d (Real.sin (-θ)) 0 (Real.sin θ))^2 =
    (1 - d + d * Real.cos θ)^2 + (ν * Real.sin θ)^2 := by
  rw [Real.cos_neg, Real.sin_neg]
  unfold T
  ring

/-- Conservative recomputation from a two-point flux at fixed λ. -/
def update (lam : ℝ) (F : ℝ → ℝ → ℝ) (l u r : ℝ) : ℝ := u - lam * (F u r - F l u)

def lfFlux (lam : ℝ) (_ : lam ≠ 0) (x y : ℝ) : ℝ := (x+y)/2 - (y-x)/(2*lam)
def lwFlux (lam x y : ℝ) : ℝ := (x+y)/2 - lam*(y-x)/2
def upFlux (x _ : ℝ) : ℝ := x

theorem lf_update (ν : ℝ) (h : ν ≠ 0) : update ν (lfFlux ν h) = T ν 1 := by
  funext l u r
  unfold update lfFlux T
  field_simp
  ring

theorem lf_extension_zero (l u r : ℝ) : T 0 1 l u r = (l+r)/2 := by unfold T; ring

theorem lw_update (ν : ℝ) : update ν (lwFlux ν) = T ν (ν^2) := by
  funext l u r
  unfold update lwFlux T
  ring

theorem up_update (ν : ℝ) : update ν upFlux = T ν ν := by
  funext l u r
  unfold update upFlux T
  ring

def Sharp (ν d : ℝ) (interval : Prop) : Prop :=
  (Fourier ν d ↔ interval) ∧ (Contractive ν d ↔ interval)

private theorem sharp {ν d : ℝ} {p : Prop} (h : Bounds ν d ↔ p) : Sharp ν d p :=
  ⟨(fourier_iff ν d).trans h, (contractive_iff ν d).trans h⟩

theorem lf_iff (ν : ℝ) : Sharp ν 1 (-1 ≤ ν ∧ ν ≤ 1) := by
  apply sharp
  simp [Bounds, abs_le]

theorem lw_iff (ν : ℝ) : Sharp ν (ν^2) (-1 ≤ ν ∧ ν ≤ 1) := by
  apply sharp
  simp [Bounds, abs_le]

theorem up_iff (ν : ℝ) : Sharp ν ν (0 ≤ ν ∧ ν ≤ 1) := by
  apply sharp
  exact ⟨fun h => ⟨(sq_nonneg ν).trans h.1, h.2⟩,
    fun h => ⟨by nlinarith [mul_nonneg h.1 (sub_nonneg.mpr h.2)], h.2⟩⟩

/-- Four cells [0,1,2,1] for LF, two cells [0,1] for LW and upwind. -/
theorem signed_growth (ν : ℝ) (h : ¬ (-1 ≤ ν ∧ ν ≤ 1)) :
    energy (triangle 1) < energy (step ν 1 (triangle 1)) ∧
    energy (triangle 0) < energy (step ν (ν^2) (triangle 0)) := by
  have hν : 1 < ν^2 := lt_of_not_ge fun hs => h (abs_le.mp ((sq_le_one_iff_abs_le_one ν).mp hs))
  constructor
  · rw [← sub_neg, triangle_loss]
    rw [Nat.cast_one, mul_one, sub_self, mul_zero, add_zero]
    exact mul_neg_of_pos_of_neg (by norm_num) (sub_neg.mpr hν)
  · rw [← sub_neg, triangle_loss]
    exact mul_neg_of_pos_of_neg (by norm_num) (by
      rw [sub_self, zero_mul, zero_add]
      exact mul_neg_of_pos_of_neg (by linarith) (sub_neg.mpr hν))

theorem up_growth (ν : ℝ) (h : ¬ (0 ≤ ν ∧ ν ≤ 1)) :
    energy (triangle 0) < energy (step ν ν (triangle 0)) := by
  rw [← sub_neg, triangle_loss, Nat.cast_zero, mul_zero, zero_add]
  rcases lt_or_ge ν 0 with hν | hν
  · exact mul_neg_of_pos_of_neg (by norm_num) (mul_neg_of_neg_of_pos hν (by linarith))
  · have hi := lt_of_not_ge (fun he => h ⟨hν, he⟩)
    exact mul_neg_of_pos_of_neg (by norm_num) (mul_neg_of_pos_of_neg (by linarith) (sub_neg.mpr hi))

def Small (d : ℝ → ℝ) (threshold : ℝ) : Prop :=
  0 < threshold ∧ ∀ ν : ℝ, 0 < ν → ν ≤ threshold → Fourier ν (d ν) ∧ Contractive ν (d ν)

theorem lf_small : Small (fun _ => 1) 1 := by
  refine ⟨one_pos, fun ν h h' => ?_⟩
  have hr : -1 ≤ ν ∧ ν ≤ 1 := ⟨by linarith, h'⟩
  exact ⟨(lf_iff ν).1.mpr hr, (lf_iff ν).2.mpr hr⟩

theorem lw_small : Small (fun ν => ν^2) 1 := by
  refine ⟨one_pos, fun ν h h' => ?_⟩
  have hr : -1 ≤ ν ∧ ν ≤ 1 := ⟨by linarith, h'⟩
  exact ⟨(lw_iff ν).1.mpr hr, (lw_iff ν).2.mpr hr⟩

theorem up_small : Small id 1 :=
  ⟨one_pos, fun ν h h' => ⟨(up_iff ν).1.mpr ⟨h.le, h'⟩, (up_iff ν).2.mpr ⟨h.le, h'⟩⟩⟩

end PeriodicLinear

#print axioms PeriodicLinear.of_coefficients
#print axioms PeriodicLinear.conservative
#print axioms PeriodicLinear.symbol_sq
#print axioms PeriodicLinear.fourier_iff
#print axioms PeriodicLinear.dissipation
#print axioms PeriodicLinear.contractive_of_bounds
#print axioms PeriodicLinear.iterate_le
#print axioms PeriodicLinear.triangle_loss
#print axioms PeriodicLinear.contractive_iff
#print axioms PeriodicLinear.fourier_iff_contractive
#print axioms PeriodicLinear.lf_update
#print axioms PeriodicLinear.lf_extension_zero
#print axioms PeriodicLinear.lw_update
#print axioms PeriodicLinear.up_update
#print axioms PeriodicLinear.lf_iff
#print axioms PeriodicLinear.lw_iff
#print axioms PeriodicLinear.up_iff
#print axioms PeriodicLinear.signed_growth
#print axioms PeriodicLinear.up_growth
#print axioms PeriodicLinear.lf_small
#print axioms PeriodicLinear.lw_small
#print axioms PeriodicLinear.up_small
