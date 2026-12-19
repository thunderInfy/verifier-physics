noncomputable section
namespace PeriodicAdjusted
open PeriodicLinear PeriodicError

/-- Real arithmetic for the combined study at nominal ratio 1/2. -/
def steps (n : ℕ) : ℕ :=
  max 1 ⌈(1/4 : ℝ) / ((1/2) * (1/n)) - 1/10^9⌉₊

def dt (n : ℕ) : ℝ := (1/4) / steps n
def ratio (n : ℕ) : ℝ := dt n / (1/n)

variable {n : ℕ}

theorem steps_pos (n : ℕ) : 0 < steps n := Nat.succ_le_iff.mp (le_max_left 1 _)

theorem steps_eq (hn : 2 ≤ n) : steps n = (n+1)/2 := by
  have lo : (n : ℝ) ≤ 2 * (↑((n+1)/2) : ℝ) := by
    exact_mod_cast (show n ≤ 2 * ((n+1)/2) by omega)
  have hi : 2 * (↑((n+1)/2) : ℝ) ≤ n + 1 := by
    exact_mod_cast (show 2 * ((n+1)/2) ≤ n + 1 by omega)
  have nz : (n : ℝ) ≠ 0 := by positivity
  unfold steps
  rw [show (1/4 : ℝ) / ((1/2) * (1/n)) = n/2 by field_simp; norm_num]
  apply le_antisymm
  · exact max_le (by omega) (Nat.ceil_le.mpr (by linarith))
  · by_contra! h
    have lt := (max_lt_iff.mp h).2
    have gap : (↑⌈(n : ℝ)/2 - 1/10^9⌉₊ : ℝ) + 1 ≤ ↑((n+1)/2) := by
      exact_mod_cast Nat.succ_le_of_lt lt
    linarith [Nat.le_ceil ((n : ℝ)/2 - 1/10^9)]

theorem dt_pos (n : ℕ) : 0 < dt n :=
  div_pos (by norm_num) (by exact_mod_cast steps_pos n)

theorem final_time (n : ℕ) : (steps n : ℝ) * dt n = 1/4 := by
  have hk : 0 < (steps n : ℝ) := by exact_mod_cast steps_pos n
  unfold dt
  field_simp

theorem ratio_eq (hn : 2 ≤ n) : ratio n = (n : ℝ) / (4 * steps n) := by
  have hk : 0 < (steps n : ℝ) := by exact_mod_cast steps_pos n
  have nz : (n : ℝ) ≠ 0 := by positivity
  unfold ratio dt
  field_simp

theorem displacement (hn : 2 ≤ n) : ratio n * (1/n) = dt n := by
  have nz : (n : ℝ) ≠ 0 := by positivity
  exact div_mul_cancel₀ _ (by positivity)

theorem grid25 : steps 25 = 13 ∧ ratio 25 = 25/52 := by
  norm_num [ratio_eq (n := 25) (by decide), steps_eq (n := 25) (by decide)]

theorem even_grid (hn : 2 ≤ n) (he : Even n) : steps n = n/2 ∧ ratio n = 1/2 := by
  have eq := Nat.two_mul_div_two_of_even he
  have count : steps n = n/2 := by rw [steps_eq hn]; omega
  refine ⟨count, ?_⟩
  have hk : 0 < (steps n : ℝ) := by exact_mod_cast steps_pos n
  rw [ratio_eq hn, div_eq_iff (by positivity)]
  rw [count]
  linarith [show 2 * (↑(n/2) : ℝ) = n by exact_mod_cast eq]

theorem grid_bounds (hn : 2 ≤ n) :
    3 * (steps n : ℝ) ≤ 2 * n ∧ 1/3 ≤ ratio n ∧ ratio n ≤ 1/2 := by
  have hk : 0 < (steps n : ℝ) := by exact_mod_cast steps_pos n
  have lo : (n : ℝ) ≤ 2 * steps n := by
    exact_mod_cast (show n ≤ 2 * steps n by rw [steps_eq hn]; omega)
  have hi : 3 * (steps n : ℝ) ≤ 2 * n := by
    exact_mod_cast (show 3 * steps n ≤ 2 * n by rw [steps_eq hn]; omega)
  rw [ratio_eq hn, le_div_iff₀ (by positivity), div_le_iff₀ (by positivity)]
  exact ⟨hi, by linarith, by linarith⟩

theorem ratio_pos (hn : 2 ≤ n) : 0 < ratio n :=
  lt_of_lt_of_le (by norm_num) (grid_bounds hn).2.1

variable {f : ℝ → ℝ} {p : ℕ} {M ν d : ℝ}

/-- Cancellation at the actual displacement. Its remainder costs at most half a cell's. -/
theorem local_defect (hM : 0 ≤ M) (hr : Remainder f p M)
    (hν : 0 ≤ ν) (half : ν ≤ 1/2) (hd : Bounds ν d) (match₂ : p = 2 → d = ν^2)
    (x h : ℝ) (hh : 0 ≤ h) :
    |T ν d (f (x + -h)) (f x) (f (x + h)) - f (x + -(ν*h))| ≤
      3/2 * M * h^(p+1) := by
  obtain ⟨a, b, hb, rem⟩ := hr x
  let e (t : ℝ) := f (x + t) - (f x + a*t + b*t^2)
  let L := (d + ν)/2
  let R := (d - ν)/2
  have weights : |L| + |R| ≤ 1 := by
    have pos := (sq_nonneg ν).trans hd.1
    unfold L R
    rw [abs_of_nonneg (show 0 ≤ (d + ν)/2 by positivity), add_comm, ← le_sub_iff_add_le, abs_le]
    -- Bound the two signs of the right weight.
    constructor <;> linarith [hd.2]
  have identity : T ν d (f (x + -h)) (f x) (f (x + h)) - f (x + -(ν*h)) =
      L * e (-h) + R * e h - e (-(ν*h)) := by
    unfold T L R e
    rcases hb with hb | hp
    · rw [hb]; ring
    · rw [match₂ hp]; ring
  let D := M * h^(p+1)
  have left : |e (-h)| ≤ D := by simpa only [abs_neg, abs_of_nonneg hh] using rem (-h)
  have right : |e h| ≤ D := by simpa only [abs_of_nonneg hh] using rem h
  have mid : |e (-(ν*h))| ≤ D/2 := by
    apply (rem _).trans
    rw [abs_neg, abs_of_nonneg (mul_nonneg hν hh), mul_pow]
    have power : ν^(p+1) ≤ 1/2 := by
      rw [pow_succ]
      exact (mul_le_of_le_one_left hν (pow_le_one₀ hν (by linarith))).trans half
    unfold D
    linarith only [mul_le_mul_of_nonneg_right power (show 0 ≤ M * h^(p+1) by positivity)]
  rw [identity]
  calc
    _ ≤ |L * e (-h) + R * e h| + |e (-(ν*h))| := abs_sub _ _
    _ ≤ |L * e (-h)| + |R * e h| + D/2 := add_le_add (abs_add_le _ _) mid
    _ ≤ |L| * D + |R| * D + D/2 := by
      rw [abs_mul, abs_mul]
      gcongr
    _ ≤ 1 * D + D/2 := by
      rw [← add_mul]
      exact add_le_add_left (mul_le_mul_of_nonneg_right weights (by unfold D; positivity)) _
    _ = _ := by unfold D; ring

variable [NeZero n]

theorem sample_defect (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f p M)
    (hν : 0 ≤ ν) (half : ν ≤ 1/2) (hd : Bounds ν d) (match₂ : p = 2 → d = ν^2)
    (hn : 2 ≤ n) (t : ℝ) (i : Fin n) :
    |step ν d (sample f t) i - sample f (t + ν * (1/n)) i| ≤
      3/2 * M * (1 / (n : ℝ))^(p+1) := by
  have left := wrap hf hn t (i-1)
  rw [sub_add_cancel] at left
  have right := wrap hf hn (t - 1/n) i
  rw [sub_add_cancel] at right
  rw [step, ← left, right]
  simpa only [sample, sub_eq_add_neg, neg_add, neg_neg, ← add_assoc] using
    local_defect hM hr hν half hd match₂ (i.val / (n : ℝ) - t) (1/n) (by positivity)

def advance (ν : ℝ) (F : ℝ → ℝ → ℝ) (u : Fin n → ℝ) (i : Fin n) : ℝ :=
  update ν F (u (i-1)) (u i) (u (i+1))

def Accuracy (e : Fin n → ℝ) (p : ℕ) (C : ℝ) : Prop :=
  energy e / n ≤ C^2 / (n : ℝ)^(2*p) ∧ (∑ i, |e i|) / n ≤ C / (n : ℝ)^p

/-- Arbitrary ratio and step count within the indicated bounds, at their own final time. -/
theorem grid_rate {F : ℝ → ℝ → ℝ} {k : ℕ} (hn : 2 ≤ n) (hk : 3 * (k : ℝ) ≤ 2 * n)
    (hν : 0 ≤ ν) (half : ν ≤ 1/2) (update_eq : update ν F = T ν d)
    (hd : Bounds ν d) (match₂ : p = 2 → d = ν^2)
    (hf : Function.Periodic f 1) (hM : 0 ≤ M) (hr : Remainder f p M) :
    Accuracy ((advance ν F)^[k] (sample f 0) - sample f (k * (ν * (1/n))) : Fin n → ℝ) p M := by
  have nz : 0 < (n : ℝ) := by positivity
  let ref (j : ℕ) : Fin n → ℝ := sample f (j * (ν * (1/n)))
  let δ := 3/2 * M * (1 / (n : ℝ))^(p+1)
  have hδ : 0 ≤ δ := by unfold δ; positivity
  have estimate := transfer (contractive_of_bounds hd) hδ ref k (by
    intro j _ i
    simp only [ref, Nat.cast_succ, add_mul, one_mul]
    exact sample_defect hf hM hr hν half hd match₂ hn _ i)
  have scheme : (step ν d : (Fin n → ℝ) → Fin n → ℝ) = advance ν F := by
    funext u i
    rw [step, advance, update_eq]
  have size : (k : ℝ) * δ ≤ M / (n : ℝ)^p := by
    calc
      _ ≤ (2 * n / 3 : ℝ) * δ := mul_le_mul_of_nonneg_right (by linarith) hδ
      _ = _ := by unfold δ; rw [div_pow, one_pow, pow_succ]; field_simp
  rw [show ref 0 = sample f 0 by simp [ref], scheme] at estimate
  have bound := estimate.trans (mul_le_mul_of_nonneg_left
    (pow_le_pow_left₀ (by positivity) size 2) nz.le)
  constructor
  · rw [div_le_iff₀ nz, mul_comm _ (n : ℝ), mul_comm 2 p, pow_mul, ← div_pow]
    exact bound
  · rw [div_le_iff₀ nz, mul_comm _ (n : ℝ)]
    exact l1_of_energy (by positivity) bound

abbrev Flux := (ν : ℝ) → ν ≠ 0 → ℝ → ℝ → ℝ

def Scheme (F : Flux) (p : ℕ) : Prop :=
  ∀ ν : ℝ, 1/3 ≤ ν → ν ≤ 1/2 → ∀ h : ν ≠ 0, ∃ d,
    update ν (F ν h) = T ν d ∧ Bounds ν d ∧ (p = 2 → d = ν^2)

def Rate (F : Flux) (f : ℝ → ℝ) (p : ℕ) (C : ℝ) : Prop :=
  ∀ (n : ℕ) [NeZero n] (hn : 2 ≤ n),
    Accuracy ((advance (ratio n) (F (ratio n) (ratio_pos hn).ne'))^[steps n] (sample f 0)
      - sample f (1/4) : Fin n → ℝ) p C

variable {F : Flux}

theorem profile_rate (scheme : Scheme F p) (hf : Function.Periodic f 1)
    (hM : 0 ≤ M) (hr : Remainder f p M) : Rate F f p M := by
  intro n _ hn
  obtain ⟨hk, lo, hi⟩ := grid_bounds hn
  obtain ⟨d, eq, hd, match₂⟩ := scheme _ lo hi (ratio_pos hn).ne'
  have bound := grid_rate hn hk (ratio_pos hn).le hi eq hd match₂ hf hM hr
  rw [displacement hn, final_time] at bound
  exact bound

theorem smooth_rate (scheme : Scheme F p) (hp : p = 1 ∨ p = 2)
    (hf : Function.Periodic f 1) (hs : ContDiff ℝ (p+1) f) :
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
  exact ⟨_, pos, profile_rate scheme hf pos (smooth_remainder hp hs bound)⟩

theorem lf_scheme : Scheme lfFlux 1 := by
  intro ν lo hi h
  exact ⟨1, lf_update ν h,
    (fourier_iff _ _).mp ((lf_iff ν).1.mpr ⟨by linarith, by linarith⟩), by simp⟩

theorem lw_scheme : Scheme (fun ν _ => lwFlux ν) 2 := by
  intro ν lo hi _
  exact ⟨ν^2, lw_update ν,
    (fourier_iff _ _).mp ((lw_iff ν).1.mpr ⟨by linarith, by linarith⟩), fun _ => rfl⟩

theorem up_scheme : Scheme (fun _ _ => upFlux) 1 := by
  intro ν lo hi _
  exact ⟨ν, up_update ν,
    (fourier_iff _ _).mp ((up_iff ν).1.mpr ⟨by linarith, by linarith⟩), by simp⟩

theorem sine_rate (scheme : Scheme F p) (hp : p = 1 ∨ p = 2) :
    Rate F sine p (sineConstant p) :=
  profile_rate scheme sine_periodic (by unfold sineConstant; positivity) (sine_remainder hp)

theorem lf_sine : Rate lfFlux sine 1 (sineConstant 1) := sine_rate lf_scheme (Or.inl rfl)

theorem lw_sine : Rate (fun ν _ => lwFlux ν) sine 2 (sineConstant 2) :=
  sine_rate lw_scheme (Or.inr rfl)

theorem up_sine : Rate (fun _ _ => upFlux) sine 1 (sineConstant 1) :=
  sine_rate up_scheme (Or.inl rfl)

end PeriodicAdjusted

#print axioms PeriodicAdjusted.steps_pos
#print axioms PeriodicAdjusted.steps_eq
#print axioms PeriodicAdjusted.dt_pos
#print axioms PeriodicAdjusted.final_time
#print axioms PeriodicAdjusted.ratio_eq
#print axioms PeriodicAdjusted.displacement
#print axioms PeriodicAdjusted.grid25
#print axioms PeriodicAdjusted.even_grid
#print axioms PeriodicAdjusted.grid_bounds
#print axioms PeriodicAdjusted.ratio_pos
#print axioms PeriodicAdjusted.local_defect
#print axioms PeriodicAdjusted.sample_defect
#print axioms PeriodicAdjusted.grid_rate
#print axioms PeriodicAdjusted.profile_rate
#print axioms PeriodicAdjusted.smooth_rate
#print axioms PeriodicAdjusted.lf_scheme
#print axioms PeriodicAdjusted.lw_scheme
#print axioms PeriodicAdjusted.up_scheme
#print axioms PeriodicAdjusted.sine_rate
#print axioms PeriodicAdjusted.lf_sine
#print axioms PeriodicAdjusted.lw_sine
#print axioms PeriodicAdjusted.up_sine
