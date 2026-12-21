namespace NumSpec.Edge

private theorem r424Flux_bounds {p : ℕ} (hp : 424 ≤ p) {s z t : ℤ}
    (hs : |s| = 1) (cap : z < 2*2^212) (dom : |t| ≤ z) :
    |z*(s*(t-z))| < 64 * 2^p ∧ |z^2+t^2| < 64 * 2^p ∧
    |z^2+t^2 - 2*z*(s*(t-z))| < 64 * 2^p := by
  have hz := (abs_nonneg t).trans dom
  have bound : 6*z^2 < 64 * 2^p := calc
    _ ≤ 6*(2*2^212 : ℤ)^2 :=
      mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hz cap.le _) (by decide)
    _ < 64 * (2 : ℤ)^424 := by decide +kernel
    _ ≤ _ := mul_le_mul_of_nonneg_left (pow_le_pow_right₀ (by decide) hp) (by decide)
  have sum : |z^2+t^2| ≤ 2*z^2 := by
    rw [abs_of_nonneg (by positivity), two_mul]
    exact add_le_add_right (sq_le_sq.mpr (by rwa [abs_of_nonneg hz])) _
  have prod : |z*(s*(t-z))| ≤ 2*z^2 := by
    rw [abs_mul, abs_mul, hs, one_mul, abs_of_nonneg hz]
    calc
      _ ≤ z * (z + z) := mul_le_mul_of_nonneg_left
        ((abs_sub t z).trans (add_le_add dom (abs_of_nonneg hz).le)) hz
      _ = _ := by ring
  have small : 2*z^2 < 64 * 2^p :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_right (by decide) (sq_nonneg z)) bound
  refine ⟨prod.trans_lt small, sum.trans_lt small, ?_⟩
  rw [mul_assoc 2 z]
  apply (abs_sub _ _).trans_lt
  rw [abs_mul 2, abs_of_pos (by decide : (0 : ℤ) < 2)]
  omega

/-- Both orientations of a local interface, with the final subtraction rounded separately. -/
theorem compactDyadic_424_flux {p : ℕ} (hp : 424 ≤ p) {x y : ℚ}
    {s z t S F : ℤ}
    (hx : MarginState x) (hy : MarginState y)
    (side : (s = -1 ∧ x = (t : ℚ)/2^106 ∧ y = (z : ℚ)/2^106) ∨
      (s = 1 ∧ x = (z : ℚ)/2^106 ∧ y = (t : ℚ)/2^106))
    (grid : 64 ∣ z) (cap : z < 2*2^212) (dom : |t| ≤ z)
    (path : (64 ∣ t ∧ S = z^2+t^2 ∧ F = S - 2*z*(s*(t-z))) ∨
      ∃ a f : ℤ, range424Band p a (z^2+t^2) ∧ S = range424Round a (z^2+t^2) ∧
        range424Band p f (S - 2*z*(s*(t-z))) ∧ F = range424Round f (S - 2*z*(s*(t-z)))) :
    evalRounded p x y Paper.localFlux = (F : ℚ)/2^214 ∧
    eval x y Paper.localFlux = (↑(z^2+t^2 - 2*z*(s*(t-z)) : ℤ) : ℚ)/2^214 := by
  have h : 3 ≤ p := by omega
  have hs : |s| = 1 := by rcases side with ⟨rfl, _⟩ | ⟨rfl, _⟩ <;> norm_num
  obtain ⟨prodBound, sumBound, fluxBound⟩ := r424Flux_bounds hp hs cap dom
  have prodGrid : 64 ∣ z*(s*(t-z)) := dvd_mul_of_dvd_left grid _
  have prodRN := compactDyadic_424_exact h prodGrid prodBound 212
  have rounds :
      RN p (↑(z^2+t^2 : ℤ)/2^212) = (S : ℚ)/2^212 ∧
      RN p (↑(S - 2*z*(s*(t-z)) : ℤ)/2^214) = (F : ℚ)/2^214 := by
    rcases path with ⟨ht, rfl, rfl⟩ | ⟨a, f, ha, rfl, hf, rfl⟩
    · have sumGrid : 64 ∣ z^2+t^2 :=
        dvd_add (dvd_pow grid (by decide)) (dvd_pow ht (by decide))
      have fluxGrid : 64 ∣ z^2+t^2 - 2*z*(s*(t-z)) :=
        dvd_sub sumGrid (dvd_mul_of_dvd_left (dvd_mul_of_dvd_right grid 2) _)
      exact ⟨compactDyadic_424_exact h sumGrid sumBound 212,
        compactDyadic_424_exact h fluxGrid fluxBound 214⟩
    · exact ⟨compactDyadic_424_band h ha 212, compactDyadic_424_band h hf 214⟩
  have hz : (0 : ℚ) ≤ z := by exact_mod_cast (abs_nonneg t).trans dom
  have ht : |(t : ℚ)/2^106| ≤ (z : ℚ)/2^106 := by
    rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106)]
    exact div_le_div_of_nonneg_right (by exact_mod_cast dom) (by positivity)
  have speedEq : max |x| |y| = (z : ℚ)/2^106 := by
    have pos : (0 : ℚ) ≤ z/2^106 := by positivity
    rcases side with ⟨_, rfl, rfl⟩ | ⟨_, rfl, rfl⟩
    · rw [abs_of_nonneg pos, max_eq_right ht]
    · rw [abs_of_nonneg pos, max_eq_left ht]
  have sumEq : x^2+y^2 = (↑(z^2+t^2 : ℤ) : ℚ)/2^212 := by
    rcases side with ⟨_, rfl, rfl⟩ | ⟨_, rfl, rfl⟩ <;> push_cast <;> ring
  have prodEq : max |x| |y| * (y-x) = (↑(z*(s*(t-z)) : ℤ) : ℚ)/2^212 := by
    rw [speedEq]
    rcases side with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ <;> push_cast <;> ring
  have combine (n : ℤ) :
      (n : ℚ)/2^212 / 4 - (↑(z*(s*(t-z)) : ℤ) : ℚ)/2^212 / 2 =
      (↑(n - 2*z*(s*(t-z)) : ℤ) : ℚ)/2^214 := by
    push_cast
    ring
  constructor
  · change RN p (verdictFluxPre p x y) = _
    rw [fluxGrid_pre (by omega) hx hy, sumEq, prodEq, rounds.1, prodRN, combine, rounds.2]
  · rw [local_formula, speed, ← neg_sub y x, mul_neg, neg_div, ← sub_eq_add_neg,
      sumEq, prodEq, combine]

end NumSpec.Edge
