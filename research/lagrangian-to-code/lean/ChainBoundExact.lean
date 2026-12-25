/-
The chain of ChainProgram.lean in EXACT arithmetic: its matrix, its bond lengths, and sizes from the energy.

n particles between two walls have n + 1 bonds. `chainB n` is the matrix of the bond lengths: q_0, q_b - q_(b-1), -q_(n-1).

* `chainB_row`, `chainB_col`: the sums of |B| over a row and over a column are at most 2, for every n.
* `chainB_mulVec`, `chainB_transpose`: B q and Bᵀ d, entry by entry.
* `chainB_position`: q_i^2 <= (n+1)/2 times the sum of the squares of the bond lengths. The constant is not sharp.
* `nn`: the 2-norm, with the few facts that the energy needs. `nn_mulVec`: |A x|_2^2 <= (row sum)(column sum) |x|_2^2.
* `momentum_mean`: |m|_2 <= P + (residual), without a factor sqrt(n), from the energy of the state 2m - p.
* `potential_perturb`: how the potential reacts to a small change of the bond lengths.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open Matrix

/-! ### The matrix of the chain -/

/-- The bond lengths of n particles between two walls: row b is e_b - e_(b-1), without the entries outside 0 .. n-1. -/
def chainB (n : ℕ) : Matrix (Fin (n + 1)) (Fin n) ℝ :=
  fun b i => (if (b : ℕ) = i then 1 else 0) - (if (b : ℕ) = i + 1 then 1 else 0)

lemma sum_pick {n : ℕ} (f : Fin n → ℝ) (k : ℕ) :
    ∑ i : Fin n, (if k = (i : ℕ) then f i else 0) = if h : k < n then f ⟨k, h⟩ else 0 := by
  split
  · next h =>
    rw [Finset.sum_eq_single ⟨k, h⟩]
    · simp
    · intro i _ hi
      exact if_neg fun e => hi (Fin.ext e.symm)
    · simp
  · next h => exact Finset.sum_eq_zero fun i _ => if_neg fun e => h (e.trans_lt i.2)

lemma sum_pick_succ {n : ℕ} (f : Fin n → ℝ) (k : ℕ) :
    ∑ i : Fin n, (if k = (i : ℕ) + 1 then f i else 0) = if h : 0 < k ∧ k - 1 < n then f ⟨k - 1, h.2⟩ else 0 := by
  rcases k with _ | k
  · simp
  · simpa using sum_pick f k

/-- Row b of B q. -/
lemma chainB_mulVec {n : ℕ} (x : ℕ → ℝ) (b : Fin (n + 1)) :
    (chainB n *ᵥ fun i => x i) b = (if (b : ℕ) < n then x b else 0) - (if 0 < (b : ℕ) then x (b - 1) else 0) := by
  have hb := b.2
  simp only [mulVec, dotProduct, chainB, sub_mul, ite_mul, one_mul, zero_mul, Finset.sum_sub_distrib]
  rw [sum_pick (fun i => x i), sum_pick_succ (fun i => x i)]
  refine congrArg₂ _ ?_ ?_
  · split <;> rfl
  · by_cases h : 0 < (b : ℕ)
    · rw [dif_pos ⟨h, by omega⟩, if_pos h]
    · rw [dif_neg (fun k => h k.1), if_neg h]

/-- Row i of Bᵀ d. -/
lemma chainB_transpose {n : ℕ} (d : ℕ → ℝ) (i : Fin n) :
    ((chainB n)ᵀ *ᵥ fun b => d b) i = d i - d (i + 1) := by
  have hi := i.2
  simp only [mulVec, dotProduct, transpose_apply, chainB, sub_mul, ite_mul, one_mul, zero_mul,
    Finset.sum_sub_distrib]
  have e₁ := sum_pick (n := n + 1) (fun b => d b) i
  have e₂ := sum_pick (n := n + 1) (fun b => d b) (i + 1)
  rw [dif_pos (by omega)] at e₁ e₂
  simp only [eq_comm (a := (i : ℕ))] at e₁
  simp only [eq_comm (a := (i : ℕ) + 1)] at e₂
  rw [e₁, e₂]

lemma chainB_abs (n : ℕ) (b : Fin (n + 1)) (i : Fin n) :
    |chainB n b i| ≤ (if (b : ℕ) = i then 1 else 0) + (if (b : ℕ) = i + 1 then 1 else 0) := by
  unfold chainB
  refine (abs_sub _ _).trans (add_le_add ?_ ?_) <;> split <;> simp

theorem chainB_row (n : ℕ) (b : Fin (n + 1)) : ∑ i, |chainB n b i| ≤ 2 := by
  refine (Finset.sum_le_sum fun i _ => chainB_abs n b i).trans ?_
  rw [Finset.sum_add_distrib, sum_pick (fun _ => 1), sum_pick_succ (fun _ => 1)]
  split <;> split <;> norm_num

theorem chainB_col (n : ℕ) (i : Fin n) : ∑ b, |chainB n b i| ≤ 2 := by
  refine (Finset.sum_le_sum fun b _ => chainB_abs n b i).trans ?_
  have e₁ := sum_pick (n := n + 1) (fun _ => 1) i
  have e₂ := sum_pick (n := n + 1) (fun _ => 1) (i + 1)
  simp only [eq_comm (a := (i : ℕ))] at e₁
  simp only [eq_comm (a := (i : ℕ) + 1)] at e₂
  rw [Finset.sum_add_distrib, e₁, e₂]
  split <;> split <;> norm_num

/-! ### The position from the bond lengths -/

/-- The bond lengths on natural numbers: position k is the sum of the lengths 0 .. k, and minus the sum of the rest. -/
lemma sum_left (n : ℕ) (x : ℕ → ℝ) (k : ℕ) (hk : k < n) :
    ∑ b ∈ Finset.range (k + 1), ((if b < n then x b else 0) - (if 0 < b then x (b - 1) else 0)) = x k := by
  induction k with
  | zero => simp [hk]
  | succ k ih =>
    rw [Finset.sum_range_succ, ih (by omega), if_pos hk, if_pos (by omega)]
    simp

lemma sum_all (n : ℕ) (hn : 1 ≤ n) (x : ℕ → ℝ) :
    ∑ b ∈ Finset.range (n + 1), ((if b < n then x b else 0) - (if 0 < b then x (b - 1) else 0)) = 0 := by
  obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
  rw [Finset.sum_range_succ, sum_left (k + 1) x k (by omega)]
  simp

/-- **The position from the bond lengths**: x_i is a sum of i + 1 lengths from the left wall or of n - i from the right
one, and the shorter side has at most (n + 1)/2. The constant is not sharp: with both sides it would be (n + 1)/4. -/
theorem chainB_position {n : ℕ} (x : ℕ → ℝ) (i : Fin n) :
    x i ^ 2 ≤ ((n : ℝ) + 1) / 2 * ∑ b, (chainB n *ᵥ fun i => x i) b ^ 2 := by
  have hi := i.2
  set r : ℕ → ℝ := fun b => (if b < n then x b else 0) - (if 0 < b then x (b - 1) else 0) with hr
  have hsum : ∑ b, (chainB n *ᵥ fun i => x i) b ^ 2 = ∑ b ∈ Finset.range (n + 1), r b ^ 2 := by
    rw [← Fin.sum_univ_eq_sum_range (fun b => r b ^ 2)]
    exact Finset.sum_congr rfl fun b _ => by rw [chainB_mulVec]
  have key : ∀ s ⊆ Finset.range (n + 1), 2 * s.card ≤ n + 1 →
      (∑ b ∈ s, r b) ^ 2 ≤ ((n : ℝ) + 1) / 2 * ∑ b ∈ Finset.range (n + 1), r b ^ 2 := fun s hs hc => by
    have c : (s.card : ℝ) ≤ ((n : ℝ) + 1) / 2 := by
      rw [le_div_iff₀ two_pos]; exact_mod_cast (mul_comm _ _).trans_le hc
    exact sq_sum_le_card_mul_sum_sq.trans (mul_le_mul c
      (Finset.sum_le_sum_of_subset_of_nonneg hs fun b _ _ => sq_nonneg _)
      (Finset.sum_nonneg fun b _ => sq_nonneg _) (by positivity))
  have left := sum_left n x i hi
  rw [hsum]
  rcases le_total (2 * ((i : ℕ) + 1)) (n + 1) with h | h
  · have := key (Finset.range (i + 1)) (Finset.range_mono (by omega)) (by simpa using h)
    rwa [left] at this
  · have all := sum_all n (by omega) x
    rw [← Finset.sum_range_add_sum_Ico _ (show (i : ℕ) + 1 ≤ n + 1 by omega), left] at all
    have := key (Finset.Ico (i + 1) (n + 1)) (fun b hb => by
      rw [Finset.mem_Ico] at hb; exact Finset.mem_range.2 hb.2) (by rw [Nat.card_Ico]; omega)
    rw [show ∑ b ∈ Finset.Ico ((i : ℕ) + 1) (n + 1), r b = -x i from by linarith [all], neg_sq] at this
    exact this

/-! ### The 2-norm -/

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- The 2-norm of a vector. -/
noncomputable def nn (x : ι → ℝ) : ℝ := √(∑ i, x i ^ 2)

lemma nn_nonneg (x : ι → ℝ) : 0 ≤ nn x := Real.sqrt_nonneg _

lemma nn_sq (x : ι → ℝ) : nn x ^ 2 = ∑ i, x i ^ 2 := Real.sq_sqrt (Finset.sum_nonneg fun _ _ => sq_nonneg _)

lemma nn_le {x : ι → ℝ} {t : ℝ} (ht : 0 ≤ t) (h : ∑ i, x i ^ 2 ≤ t ^ 2) : nn x ≤ t :=
  Real.sqrt_le_iff.2 ⟨ht, h⟩

lemma abs_le_nn (x : ι → ℝ) (i : ι) : |x i| ≤ nn x :=
  Real.abs_le_sqrt (Finset.single_le_sum (f := fun i => x i ^ 2) (fun _ _ => sq_nonneg _) (Finset.mem_univ i))

lemma inner_le_nn (x y : ι → ℝ) : |∑ i, x i * y i| ≤ nn x * nn y := by
  unfold nn
  rw [← Real.sqrt_mul (Finset.sum_nonneg fun _ _ => sq_nonneg _)]
  exact Real.abs_le_sqrt (Finset.sum_mul_sq_le_sq_mul_sq _ _ _)

/-- The 2-norm from the maximum norm. -/
lemma nn_le_max {x : ι → ℝ} {t : ℝ} (ht : 0 ≤ t) (h : ∀ i, |x i| ≤ t) : nn x ≤ √(Fintype.card ι) * t := by
  refine nn_le (by positivity) ?_
  rw [mul_pow, Real.sq_sqrt (Nat.cast_nonneg _)]
  calc ∑ i, x i ^ 2 ≤ ∑ _i : ι, t ^ 2 := Finset.sum_le_sum fun i _ => sq_le_sq' (abs_le.1 (h i)).1 (abs_le.1 (h i)).2
    _ = _ := by simp

/-- Row sums at most β and column sums at most β bound the 2-norm of the matrix by β. -/
lemma nn_mulVec {A : Matrix κ ι ℝ} {β : ℝ} (hβ : 0 ≤ β) (row : ∀ b, ∑ i, |A b i| ≤ β) (col : ∀ i, ∑ b, |A b i| ≤ β)
    (x : ι → ℝ) : nn (A *ᵥ x) ≤ β * nn x := by
  refine nn_le (mul_nonneg hβ (nn_nonneg x)) ?_
  have one : ∀ b, (A *ᵥ x) b ^ 2 ≤ β * ∑ i, |A b i| * x i ^ 2 := fun b => by
    have cs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun i => √|A b i|) (fun i => √|A b i| * |x i|)
    have e₁ : ∀ i, √|A b i| * (√|A b i| * |x i|) = |A b i * x i| := fun i => by
      rw [← mul_assoc, Real.mul_self_sqrt (abs_nonneg _), abs_mul]
    have e₂ : ∀ i, (√|A b i| * |x i|) ^ 2 = |A b i| * x i ^ 2 := fun i => by
      rw [mul_pow, Real.sq_sqrt (abs_nonneg _), sq_abs]
    have e₃ : ∀ i, √|A b i| ^ 2 = |A b i| := fun i => Real.sq_sqrt (abs_nonneg _)
    simp only [e₁, e₂, e₃] at cs
    calc (A *ᵥ x) b ^ 2 = |∑ i, A b i * x i| ^ 2 := (sq_abs _).symm
      _ ≤ (∑ i, |A b i * x i|) ^ 2 := by gcongr; exact Finset.abs_sum_le_sum_abs _ _
      _ ≤ _ := cs
      _ ≤ _ := mul_le_mul_of_nonneg_right (row b) (Finset.sum_nonneg fun i _ => by positivity)
  calc ∑ b, (A *ᵥ x) b ^ 2 ≤ ∑ b, β * ∑ i, |A b i| * x i ^ 2 := Finset.sum_le_sum fun b _ => one b
    _ = β * ∑ i, (∑ b, |A b i|) * x i ^ 2 := by
      rw [← Finset.mul_sum, Finset.sum_comm]; simp only [Finset.sum_mul]
    _ ≤ β * ∑ i, β * x i ^ 2 := by
      gcongr with i; exact col i
    _ = (β * nn x) ^ 2 := by rw [← Finset.mul_sum, mul_pow, nn_sq]; ring

/-! ### Sizes from the energy -/

section energy

variable {a₁ a₂ a₃ : ℝ} {B : Matrix κ ι ℝ} {q p : ι → ℝ} {H : ℝ}

lemma famV_ge (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (x : ℝ) : a₁ * x ^ 2 ≤ famV a₁ a₂ a₃ x := by
  have : famV a₁ a₂ a₃ x = a₁ * x ^ 2 + (a₂ * (x * x) ^ 2 + a₃ * (x * x) ^ 2 * (x * x)) := by unfold famV; ring
  rw [this]
  have := mul_self_nonneg x
  linarith [show 0 ≤ a₂ * (x * x) ^ 2 + a₃ * (x * x) ^ 2 * (x * x) by positivity]

/-- What an energy bound says about the momenta, the bond lengths, and each of them. -/
lemma chainH_parts (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hH : chainH a₁ a₂ a₃ B q p ≤ H) :
    nn p ^ 2 ≤ 2 * H ∧ a₁ * nn (B *ᵥ q) ^ 2 ≤ H ∧ (∀ b, famV a₁ a₂ a₃ ((B *ᵥ q) b) ≤ H) ∧ 0 ≤ H := by
  have v0 : ∀ b, 0 ≤ famV a₁ a₂ a₃ ((B *ᵥ q) b) := fun b => (by positivity : (0 : ℝ) ≤ _).trans (famV_ge h₂ h₃ _)
  have kin : ∑ i, p i ^ 2 / 2 = nn p ^ 2 / 2 := by rw [nn_sq, Finset.sum_div]
  have pot := Finset.sum_nonneg fun b (_ : b ∈ Finset.univ) => v0 b
  have p0 := sq_nonneg (nn p)
  unfold chainH at hH
  rw [kin] at hH
  refine ⟨by linarith, ?_, fun b => ?_, by linarith⟩
  · rw [nn_sq, Finset.mul_sum]
    exact (Finset.sum_le_sum fun b _ => famV_ge h₂ h₃ _).trans (by linarith)
  · have := Finset.single_le_sum (fun b _ => v0 b) (Finset.mem_univ b)
    linarith

/-- **The mean momentum without a factor sqrt(n).** If the energy of (q', 2m - p) is at most H + 2 |m| t, where H bounds
the energy before the step and 2 H <= P^2, then |m| <= P + t. -/
lemma momentum_mean {m : ι → ℝ} {P t : ℝ} (hP : 0 ≤ P) (ht : 0 ≤ t) (h : 2 * H ≤ P ^ 2) (hp : nn p ^ 2 ≤ 2 * H)
    (hm : nn (2 • m - p) ^ 2 ≤ 2 * (H + 2 * (nn m * t))) : nn m ≤ P + t := by
  have e : nn (2 • m - p) ^ 2 = 4 * nn m ^ 2 - 4 * ∑ i, m i * p i + nn p ^ 2 := by
    simp only [nn_sq, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [two_nsmul, Pi.sub_apply, Pi.add_apply]
    ring
  have c := (abs_le.1 (inner_le_nn m p)).2
  have hpP : nn p ≤ P := abs_le_of_sq_le_sq' (hp.trans h) hP |>.2
  have m0 := nn_nonneg m
  by_contra! lt
  have far : (2 * nn m - P) ^ 2 ≤ (2 * nn m - nn p) ^ 2 := by
    refine pow_le_pow_left₀ (by linarith) (by linarith) 2
  nlinarith [mul_pos (show 0 < nn m by linarith) (sub_pos.2 lt)]

/-- The potential after a small change of the bond lengths. `c` bounds (V(y) - V(x))/(y^2 - x^2). -/
lemma potential_perturb {x y : κ → ℝ} {c : ℝ} (hc : 0 ≤ c)
    (h : ∀ b, |famV a₁ a₂ a₃ (y b) - famV a₁ a₂ a₃ (x b)| ≤ c * |x b + y b| * |y b - x b|) :
    |∑ b, famV a₁ a₂ a₃ (y b) - ∑ b, famV a₁ a₂ a₃ (x b)|
      ≤ c * (2 * nn x + nn (y - x)) * nn (y - x) := by
  have two : ∀ b, |x b + y b| * |y b - x b| ≤ 2 * (|x b| * |(y - x) b|) + |(y - x) b| * |(y - x) b| := fun b => by
    have : |x b + y b| ≤ 2 * |x b| + |(y - x) b| := by
      rw [show x b + y b = 2 * x b + (y - x) b by simp only [Pi.sub_apply]; ring]
      exact (abs_add_le _ _).trans (by rw [abs_mul, abs_two])
    exact (mul_le_mul_of_nonneg_right this (abs_nonneg (y b - x b))).trans_eq (by simp only [Pi.sub_apply]; ring)
  have e : ∀ z : κ → ℝ, nn (fun b => |z b|) = nn z := fun z => by simp only [nn, sq_abs]
  have i₁ := (abs_le.1 (inner_le_nn (fun b => |x b|) (fun b => |(y - x) b|))).2
  have i₂ := (abs_le.1 (inner_le_nn (fun b => |(y - x) b|) (fun b => |(y - x) b|))).2
  rw [e, e] at i₁
  rw [e] at i₂
  rw [← Finset.sum_sub_distrib]
  calc _ ≤ ∑ b, |famV a₁ a₂ a₃ (y b) - famV a₁ a₂ a₃ (x b)| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ b, c * (2 * (|x b| * |(y - x) b|) + |(y - x) b| * |(y - x) b|) := Finset.sum_le_sum fun b _ =>
        (h b).trans ((mul_assoc _ _ _).trans_le (mul_le_mul_of_nonneg_left (two b) hc))
    _ = c * (2 * ∑ b, |x b| * |(y - x) b| + ∑ b, |(y - x) b| * |(y - x) b|) := by
        rw [← Finset.mul_sum, Finset.sum_add_distrib, ← Finset.mul_sum]
    _ ≤ c * (2 * (nn x * nn (y - x)) + nn (y - x) * nn (y - x)) := by gcongr
    _ = _ := by ring

/-- The kinetic energy after a small change of the momenta. -/
lemma kinetic_perturb (x y : ι → ℝ) :
    |∑ i, y i ^ 2 / 2 - ∑ i, x i ^ 2 / 2| ≤ nn x * nn (y - x) + nn (y - x) ^ 2 / 2 := by
  have e : ∑ i, y i ^ 2 / 2 - ∑ i, x i ^ 2 / 2 = ∑ i, x i * (y - x) i + nn (y - x) ^ 2 / 2 := by
    rw [nn_sq, Finset.sum_div, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by simp only [Pi.sub_apply]; ring
  rw [e]
  refine (abs_add_le _ _).trans (add_le_add (inner_le_nn _ _) (abs_of_nonneg (by positivity)).le)

end energy

end PhysVerify.LagrangianToCode.StepBound
