import Mathlib.Analysis.Calculus.Taylor
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv

noncomputable section
namespace PeriodicError
open PeriodicLinear

variable {n : ℕ}

/-- Finite Cauchy-Schwarz, with an unnormalized sum on the left. -/
theorem l1_of_energy {u : Fin n → ℝ} {B : ℝ} (hB : 0 ≤ B)
    (hu : energy u ≤ n * B^2) : ∑ i, |u i| ≤ n * B := by
  apply le_of_sq_le_sq _ (by positivity)
  calc
    _ ≤ (n : ℝ) * energy u := by
      simpa [energy] using
        (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun _ : Fin n => (1 : ℝ)) (fun i => |u i|))
    _ ≤ (n : ℝ) * (n * B^2) := mul_le_mul_of_nonneg_left hu (by positivity)
    _ = _ := by ring

private theorem add_defect {u v : Fin n → ℝ} {B δ : ℝ} (hB : 0 ≤ B) (hδ : 0 ≤ δ)
    (hu : energy u ≤ n * B^2) (hv : ∀ i, |v i| ≤ δ) :
    energy (u + v) ≤ n * (B + δ)^2 := by
  have point (i : Fin n) :
      ((u + v) i)^2 ≤ (u i)^2 + 2 * δ * |u i| + δ^2 := by
    calc
      _ ≤ (|u i| + δ)^2 := by
        rw [← sq_abs]
        exact pow_le_pow_left₀ (abs_nonneg _) ((abs_add_le _ _).trans
          (add_le_add_right (hv i) _)) _
      _ = _ := by rw [add_sq, sq_abs]; ring
  apply (Finset.sum_le_sum (s := Finset.univ) (fun i _ => point i)).trans
  simp only [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul]
  have cross := mul_le_mul_of_nonneg_left (l1_of_energy hB hu) (show 0 ≤ 2 * δ by positivity)
  unfold energy at hu
  linarith only [hu, cross]

variable [NeZero n]

/-- Only reference rows occur in the defect assumption. -/
theorem transfer {ν d δ : ℝ} (stable : Contractive ν d) (hδ : 0 ≤ δ)
    (ref : ℕ → Fin n → ℝ) (k : ℕ)
    (defect : ∀ j < k, ∀ i, |step ν d (ref j) i - ref (j+1) i| ≤ δ) :
    energy ((step ν d)^[k] (ref 0) - ref k) ≤ n * ((k : ℝ) * δ)^2 := by
  induction k with
  | zero => simp [energy]
  | succ k ih =>
    have prev := ih fun j hj => defect j (Nat.lt_succ_of_lt hj)
    let u := (step ν d)^[k] (ref 0)
    have split : step ν d u - ref (k+1) =
        step ν d (u - ref k) + (step ν d (ref k) - ref (k+1)) := by
      funext i
      simp only [Pi.sub_apply, Pi.add_apply, step, T]
      ring
    rw [Function.iterate_succ_apply', split, Nat.cast_succ, add_mul, one_mul]
    exact add_defect (by positivity) hδ ((stable n _).trans prev) (defect k (Nat.lt_succ_self k))

theorem transfer_l1 {ν d δ : ℝ} (stable : Contractive ν d) (hδ : 0 ≤ δ)
    (ref : ℕ → Fin n → ℝ) (k : ℕ)
    (defect : ∀ j < k, ∀ i, |step ν d (ref j) i - ref (j+1) i| ≤ δ) :
    ∑ i, |(step ν d)^[k] (ref 0) i - ref k i| ≤ n * ((k : ℝ) * δ) :=
  l1_of_energy (by positivity) (transfer stable hδ ref k defect)

/-- A uniform affine (p = 1) or quadratic (p = 2) approximation at every base point. -/
def Remainder (f : ℝ → ℝ) (p : ℕ) (M : ℝ) : Prop :=
  ∀ x, ∃ a b : ℝ, (b = 0 ∨ p = 2) ∧ ∀ h : ℝ,
    |f (x + h) - (f x + a*h + b*h^2)| ≤ M * |h|^(p+1)

variable {f : ℝ → ℝ} {p : ℕ} {M d : ℝ}

/-- The moments cancel through degree one, and through degree two for d = 1/4. -/
theorem local_defect (hM : 0 ≤ M) (hr : Remainder f p M)
    (hd : Bounds (1/2) d) (match₂ : p = 2 → d = 1/4) (x h : ℝ) (hh : 0 ≤ h) :
    |T (1/2) d (f (x + -h)) (f x) (f (x + h)) - f (x + -(h/2))| ≤
      2 * M * h^(p+1) := by
  obtain ⟨a, b, hb, rem⟩ := hr x
  let e (t : ℝ) := f (x + t) - (f x + a*t + b*t^2)
  let L := (d + 1/2)/2
  let R := (d - 1/2)/2
  have weights : |L| + |R| ≤ 1 := by
    obtain ⟨lo, hi⟩ := hd
    unfold L R
    rw [abs_of_nonneg (show 0 ≤ (d + 1/2)/2 by linarith)]
    rcases le_total 0 ((d - 1/2)/2) with hR | hR
    · rw [abs_of_nonneg hR]; linarith
    · rw [abs_of_nonpos hR]; linarith
  have identity : T (1/2) d (f (x + -h)) (f x) (f (x + h)) - f (x + -(h/2)) =
      L * e (-h) + R * e h - e (-(h/2)) := by
    unfold T L R e
    rcases hb with hb | hp
    · rw [hb]; ring
    · rw [match₂ hp]; ring
  let D := M * h^(p+1)
  have bound (t : ℝ) (ht : |t| ≤ h) : |e t| ≤ D :=
    (rem t).trans (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (abs_nonneg t) ht _) hM)
  have left := bound (-h) (by rw [abs_neg, abs_of_nonneg hh])
  have right := bound h (le_of_eq (abs_of_nonneg hh))
  have mid := bound (-(h/2)) (by rw [abs_neg, abs_of_nonneg (by positivity)]; linarith)
  rw [identity]
  calc
    _ ≤ |L * e (-h) + R * e h| + |e (-(h/2))| := abs_sub _ _
    _ ≤ |L * e (-h)| + |R * e h| + D := add_le_add (abs_add_le _ _) mid
    _ ≤ |L| * D + |R| * D + D := by
      rw [abs_mul, abs_mul]
      exact add_le_add_left (add_le_add (mul_le_mul_of_nonneg_left left (abs_nonneg _))
        (mul_le_mul_of_nonneg_left right (abs_nonneg _))) _
    _ ≤ 1 * D + D := by
      rw [← add_mul]
      exact add_le_add_left (mul_le_mul_of_nonneg_right weights (by unfold D; positivity)) _
    _ = _ := by unfold D; ring

def sample (f : ℝ → ℝ) (t : ℝ) (i : Fin n) : ℝ := f (i.val / (n : ℝ) - t)

def time (n j : ℕ) : ℝ := j * (1 / (n : ℝ) / 2)

omit [NeZero n] in
theorem aligned (hn : 2 ≤ n) (he : Even n) : time n (n/2) = 1/4 := by
  have eq : (↑(n/2) : ℝ) * 2 = n := by
    exact_mod_cast Nat.div_mul_cancel (even_iff_two_dvd.mp he)
  have nz : (n : ℝ) ≠ 0 := by positivity
  unfold time
  field_simp
  linarith

/-- Advancing a point and time by the same mesh spacing includes the last-to-first edge. -/
theorem wrap (hf : Function.Periodic f 1) (hn : 2 ≤ n) (t : ℝ) (i : Fin n) :
    sample f (t + 1/n) (i+1) = sample f t i := by
  have nz : (n : ℝ) ≠ 0 := by positivity
  unfold sample
  rw [Fin.val_add_eq_ite, Fin.val_one', Nat.mod_eq_of_lt (show 1 < n by omega)]
  split
  · rename_i h
    rw [Nat.cast_sub h, Nat.cast_add, Nat.cast_one,
      show ((i.val : ℝ) + 1 - n) / n - (t + 1/n) = i.val / (n : ℝ) - t - 1 by
        field_simp; ring]
    exact hf.sub_eq _
  · rw [Nat.cast_add, Nat.cast_one]
    congr 1
    ring

theorem sample_defect (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f p M)
    (hd : Bounds (1/2) d) (match₂ : p = 2 → d = 1/4) (hn : 2 ≤ n) (j : ℕ) (i : Fin n) :
    |step (1/2) d (sample f (time n j)) i - sample f (time n (j+1)) i| ≤
      2 * M * (1 / (n : ℝ))^(p+1) := by
  let t := time n j
  let h := 1 / (n : ℝ)
  have left := wrap hf hn t (i-1)
  rw [sub_add_cancel] at left
  have right := wrap hf hn (t - h) i
  rw [show t - h + 1/n = t from sub_add_cancel t h] at right
  have next : time n (j+1) = t + h/2 := by
    simp only [time, t, h, Nat.cast_succ, add_mul, one_mul]
  change |T _ _ (sample f t (i-1)) (sample f t i) (sample f t (i+1)) - _| ≤ _
  rw [← left, right, next]
  simpa only [sample, h, sub_eq_add_neg, neg_add, neg_neg, ← add_assoc] using
    local_defect hM hr hd match₂ (i.val / (n : ℝ) - t) h (by unfold h; positivity)

/-- The archived numerical flux is evaluated at λ = 1/2. -/
def advance (F : ℝ → ℝ → ℝ) (u : Fin n → ℝ) (i : Fin n) : ℝ :=
  update (1/2) F (u (i-1)) (u i) (u (i+1))

def error (F : ℝ → ℝ → ℝ) (f : ℝ → ℝ) (n : ℕ) [NeZero n] : Fin n → ℝ :=
  (advance F)^[n/2] (sample f 0) - sample f (1/4)

def Rate (F : ℝ → ℝ → ℝ) (f : ℝ → ℝ) (p : ℕ) (C : ℝ) : Prop :=
  ∀ (n : ℕ) [NeZero n], 2 ≤ n → Even n →
    energy (error F f n) / n ≤ C^2 / (n : ℝ)^(2*p) ∧
    (∑ i, |error F f n i|) / n ≤ C / (n : ℝ)^p

variable {F : ℝ → ℝ → ℝ}

theorem profile_rate (update_eq : update (1/2) F = T (1/2) d)
    (hd : Bounds (1/2) d) (match₂ : p = 2 → d = 1/4)
    (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f p M) :
    Rate F f p M := by
  intro n _ hn he
  have nz : 0 < (n : ℝ) := by positivity
  let ref (j : ℕ) : Fin n → ℝ := sample f (time n j)
  let δ := 2 * M * (1 / (n : ℝ))^(p+1)
  have estimate := transfer (contractive_of_bounds hd) (show 0 ≤ δ by unfold δ; positivity)
    ref (n/2) (fun j _ => sample_defect hf hM hr hd match₂ hn j)
  have initial : ref 0 = sample f 0 := by simp [ref, time]
  have final : ref (n/2) = sample f (1/4) := by simp only [ref, aligned hn he]
  have scheme : (step (1/2) d : (Fin n → ℝ) → Fin n → ℝ) = advance F := by
    funext u i
    rw [step, advance, update_eq]
  have size : (↑(n/2) : ℝ) * δ = M / (n : ℝ)^p := by
    have eq : 2 * (↑(n/2) : ℝ) = n := by exact_mod_cast Nat.two_mul_div_two_of_even he
    unfold δ
    rw [show (↑(n/2) : ℝ) = n / 2 by linarith, div_pow, one_pow, pow_succ]
    field_simp
  rw [initial, final, scheme, size] at estimate
  change energy (error F f n) ≤ _ at estimate
  constructor
  · rw [div_le_iff₀ nz, mul_comm _ (n : ℝ), mul_comm 2 p, pow_mul, ← div_pow]
    exact estimate
  · rw [div_le_iff₀ nz, mul_comm _ (n : ℝ)]
    exact l1_of_energy (by positivity) estimate

/-- Taylor's theorem on the interval between x and x+h, in either direction. -/
theorem smooth_remainder (hp : p = 1 ∨ p = 2) (hs : ContDiff ℝ (p+1) f)
    (bound : ∀ x, |iteratedDeriv (p+1) f x| ≤ M) :
    Remainder f p (M / (Nat.factorial (p+1) : ℝ)) := by
  intro x
  let b := if p = 2 then iteratedDeriv 2 f x / 2 else 0
  refine ⟨iteratedDeriv 1 f x, b, ?_, ?_⟩
  · by_cases h : p = 2
    · exact Or.inr h
    · exact Or.inl (if_neg h)
  intro h
  by_cases hz : x = x + h
  · have : h = 0 := by linarith
    simp [this]
  obtain ⟨y, _, hy⟩ := taylor_mean_remainder_lagrange_iteratedDeriv (n := p) hz hs.contDiffOn
  have unique : UniqueDiffOn ℝ (Set.uIcc x (x+h)) := uniqueDiffOn_Icc (by grind)
  have coeff (k : ℕ) (hk : k ≤ p) :
      iteratedDerivWithin k f (Set.uIcc x (x+h)) x = iteratedDeriv k f x := by
    apply iteratedDerivWithin_eq_iteratedDeriv unique _ Set.left_mem_uIcc
    exact (hs.of_le (by exact_mod_cast Nat.le_succ_of_le hk : (k : WithTop ℕ∞) ≤ p+1)).contDiffAt
  have poly : taylorWithinEval f p (Set.uIcc x (x+h)) x (x+h) =
      f x + iteratedDeriv 1 f x * h + b*h^2 := by
    have c1 := coeff 1 (by omega)
    rcases hp with rfl | rfl
    · rw [taylorWithinEval_succ, taylor_within_zero_eval, c1]
      norm_num [b]
      ring
    · have c2 := coeff 2 le_rfl
      rw [taylorWithinEval_succ, taylorWithinEval_succ, taylor_within_zero_eval, c1, c2]
      norm_num [b]
      ring
  rw [poly, add_sub_cancel_left] at hy
  rw [hy, abs_div, abs_mul, abs_pow,
    abs_of_nonneg (show 0 ≤ (Nat.factorial (p+1) : ℝ) by positivity), div_mul_eq_mul_div]
  exact div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_right (bound y) (by positivity)) (by positivity)

/-- Periodicity supplies a global derivative bound on a single compact period. -/
theorem smooth_rate (update_eq : update (1/2) F = T (1/2) d)
    (hd : Bounds (1/2) d) (match₂ : p = 2 → d = 1/4)
    (hp : p = 1 ∨ p = 2) (hf : Function.Periodic f 1) (hs : ContDiff ℝ (p+1) f) :
    ∃ C : ℝ, 0 ≤ C ∧ Rate F f p C := by
  have periodic : Function.Periodic (iteratedDeriv (p+1) f) 1 := by
    have eq := iteratedDeriv_comp_add_const (p+1) f 1
    rw [show (fun x => f (x+1)) = f from funext hf] at eq
    exact fun x => congrFun eq.symm x
  have hc := hs.continuous_iteratedDeriv (p+1) (by simp)
  obtain ⟨K, hK⟩ := (isCompact_Icc (a := (0 : ℝ)) (b := 1) |>.image hc.abs).bddAbove
  have bound (x : ℝ) : |iteratedDeriv (p+1) f x| ≤ K := by
    obtain ⟨y, hy, eq⟩ := periodic.exists_mem_Ico₀ one_pos x
    rw [eq]
    exact hK ⟨y, ⟨hy.1, hy.2.le⟩, rfl⟩
  have pos : 0 ≤ K / (Nat.factorial (p+1) : ℝ) :=
    div_nonneg ((abs_nonneg _).trans (bound 0)) (by positivity)
  exact ⟨_, pos, profile_rate update_eq hd match₂ hf pos (smooth_remainder hp hs bound)⟩

theorem lf_rate (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f 1 M) :
    Rate (lfFlux (1/2) (by norm_num)) f 1 M :=
  profile_rate (lf_update _ _) (by norm_num [Bounds]) (by simp) hf hM hr

theorem lw_rate (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f 2 M) :
    Rate (lwFlux (1/2)) f 2 M :=
  profile_rate (lw_update _) (by norm_num [Bounds]) (by norm_num) hf hM hr

theorem up_rate (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f 1 M) :
    Rate upFlux f 1 M :=
  profile_rate (up_update _) (by norm_num [Bounds]) (by simp) hf hM hr

open Real

def sine (x : ℝ) : ℝ := sin (2 * π * x)

theorem sine_periodic : Function.Periodic sine 1 := by
  intro x
  simp [sine, mul_add, sin_add_two_pi]

def sineConstant (p : ℕ) : ℝ := (2 * π)^(p+1) / (Nat.factorial (p+1) : ℝ)

theorem sine_remainder (hp : p = 1 ∨ p = 2) : Remainder sine p (sineConstant p) := by
  apply smooth_remainder hp
  · exact (contDiff_const.mul contDiff_id).sin
  intro x
  unfold sine
  rw [iteratedDeriv_comp_const_mul Real.contDiff_sin, abs_mul, abs_of_nonneg
    (show 0 ≤ (2 * π)^(p+1) by positivity)]
  exact mul_le_of_le_one_right (by positivity) (abs_iteratedDeriv_sin_le_one _ _)

theorem lf_sine : Rate (lfFlux (1/2) (by norm_num)) sine 1 (sineConstant 1) :=
  lf_rate sine_periodic (by unfold sineConstant; positivity) (sine_remainder (Or.inl rfl))

theorem lw_sine : Rate (lwFlux (1/2)) sine 2 (sineConstant 2) :=
  lw_rate sine_periodic (by unfold sineConstant; positivity) (sine_remainder (Or.inr rfl))

theorem up_sine : Rate upFlux sine 1 (sineConstant 1) :=
  up_rate sine_periodic (by unfold sineConstant; positivity) (sine_remainder (Or.inl rfl))

end PeriodicError

#print axioms PeriodicError.l1_of_energy
#print axioms PeriodicError.transfer
#print axioms PeriodicError.transfer_l1
#print axioms PeriodicError.local_defect
#print axioms PeriodicError.aligned
#print axioms PeriodicError.wrap
#print axioms PeriodicError.sample_defect
#print axioms PeriodicError.profile_rate
#print axioms PeriodicError.smooth_remainder
#print axioms PeriodicError.smooth_rate
#print axioms PeriodicError.lf_rate
#print axioms PeriodicError.lw_rate
#print axioms PeriodicError.up_rate
#print axioms PeriodicError.sine_periodic
#print axioms PeriodicError.sine_remainder
#print axioms PeriodicError.lf_sine
#print axioms PeriodicError.lw_sine
#print axioms PeriodicError.up_sine
