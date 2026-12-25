/-
The energy-keeping step for particles joined by nonlinear springs, in EXACT arithmetic. Nothing here is about rounding.

    H(q,p) = sum_i p_i^2/2 + sum_b V(r_b),   r = B q,   V = a1 r^2 + a2 r^4 + a3 r^6

`ι` is the finite set of the particles and `κ` the finite set of the bonds. `B : Matrix κ ι ℝ` is any real matrix. The step
solves m = G(m) with G(m) = p - (h/2) Bᵀ D(B q, B (q + h m)) and gives q' = q + h m, p' = 2 m - p.

* `chainH_step`: H(q',p') - H(q,p) = sum_i 2 m_i (m_i - G_i(m)), for any m, solved or not, any B and any h.
* `chainH_conserved`: so H(q',p') = H(q,p) if m = G(m).
* `chainG_sub`: G contracts in the maximum norm with the factor (h^2/2) K γ β, where β bounds the row sums and γ the
  column sums of |B|. The maximum norm, because the rounding proof keeps one window per variable, which is a ball of
  that norm, and because β and γ are then sums that one reads off: 2 and 2 for a chain, for every n.
* `chainG_solution`: so the equation has exactly one solution in the window, if G maps the window into itself.
* `springs3_...`: the hypotheses hold for three particles between two walls with V = r^2/2 + r^4/4 and h = 1/8.
* `wrong_transpose`: with a matrix that is not Bᵀ in G, the energy of a solved step can change.

The scalar functions and lemmas are those of StepBoundIterate.lean. This file has no `import` lines: check_coupled.py puts
them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open Matrix

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- The energy of the particles `ι` with the bonds `κ`. The bond lengths are `B *ᵥ q`. -/
noncomputable def chainH (a₁ a₂ a₃ : ℝ) (B : Matrix κ ι ℝ) (q p : ι → ℝ) : ℝ :=
  ∑ i, p i ^ 2 / 2 + ∑ b, famV a₁ a₂ a₃ ((B *ᵥ q) b)

/-- The fixed-point map. `C` takes the bond forces to the particles: it should be `Bᵀ`. -/
noncomputable def chainG (a₁ a₂ a₃ : ℝ) (B : Matrix κ ι ℝ) (C : Matrix ι κ ℝ) (h : ℝ) (q p m : ι → ℝ) : ι → ℝ :=
  fun i => p i - h / 2 * (C *ᵥ fun b => famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m)) b)) i

/-- **The energy identity with the residual in it**, for every number of particles and bonds. -/
theorem chainH_step (a₁ a₂ a₃ : ℝ) (B : Matrix κ ι ℝ) (h : ℝ) (q p m : ι → ℝ) :
    chainH a₁ a₂ a₃ B (q + h • m) (2 • m - p) - chainH a₁ a₂ a₃ B q p
      = ∑ i, 2 * m i * (m i - chainG a₁ a₂ a₃ B Bᵀ h q p m i) := by
  set D : κ → ℝ := fun b => famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m)) b) with hD
  have pot : ∑ b, famV a₁ a₂ a₃ ((B *ᵥ (q + h • m)) b) - ∑ b, famV a₁ a₂ a₃ ((B *ᵥ q) b)
      = h * ∑ i, m i * (Bᵀ *ᵥ D) i := by
    have swap : ∑ i, m i * (Bᵀ *ᵥ D) i = ∑ b, D b * (B *ᵥ m) b := by
      change m ⬝ᵥ Bᵀ *ᵥ D = D ⬝ᵥ B *ᵥ m
      rw [mulVec_transpose, dotProduct_comm, dotProduct_mulVec]
    rw [swap, Finset.mul_sum, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [← famD_mul, hD]
    simp only [mulVec_add, mulVec_smul, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    ring
  have kin : ∑ i, (2 • m - p) i ^ 2 / 2 - ∑ i, p i ^ 2 / 2 = ∑ i, 2 * m i * (m i - p i) := by
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    change (2 • m i - p i) ^ 2 / 2 - p i ^ 2 / 2 = _
    rw [nsmul_eq_mul]
    push_cast; ring
  have split : ∑ i, 2 * m i * (m i - chainG a₁ a₂ a₃ B Bᵀ h q p m i)
      = ∑ i, 2 * m i * (m i - p i) + h * ∑ i, m i * (Bᵀ *ᵥ D) i := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [chainG, ← hD]
    ring
  rw [split, ← kin, ← pot]
  unfold chainH
  ring

/-- **Exact conservation** if the equation is solved. -/
theorem chainH_conserved {a₁ a₂ a₃ : ℝ} {B : Matrix κ ι ℝ} {h : ℝ} {q p m : ι → ℝ}
    (hm : chainG a₁ a₂ a₃ B Bᵀ h q p m = m) :
    chainH a₁ a₂ a₃ B (q + h • m) (2 • m - p) = chainH a₁ a₂ a₃ B q p := by
  rw [← sub_eq_zero, chainH_step, hm]
  simp

/-- The change of the energy costs one product of 2-norms: no factor n. -/
theorem chainH_step_le (a₁ a₂ a₃ : ℝ) (B : Matrix κ ι ℝ) (h : ℝ) (q p m : ι → ℝ) :
    |chainH a₁ a₂ a₃ B (q + h • m) (2 • m - p) - chainH a₁ a₂ a₃ B q p|
      ≤ 2 * (√(∑ i, m i ^ 2) * √(∑ i, (m i - chainG a₁ a₂ a₃ B Bᵀ h q p m i) ^ 2)) := by
  rw [chainH_step]
  simp only [mul_assoc, ← Finset.mul_sum]
  rw [abs_mul, abs_two, ← Real.sqrt_mul (Finset.sum_nonneg fun i _ => sq_nonneg _)]
  gcongr
  exact Real.abs_le_sqrt (Finset.sum_mul_sq_le_sq_mul_sq _ _ _)

/-- A bound of the row sums of `|A|` bounds the maximum norm of `A x`. -/
lemma mulVec_le {α β' : Type*} [Fintype β'] {A : Matrix α β' ℝ} {x : β' → ℝ} {s t : ℝ} {a : α}
    (hA : ∑ j, |A a j| ≤ s) (hx : ∀ j, |x j| ≤ t) (ht : 0 ≤ t) : |(A *ᵥ x) a| ≤ s * t := by
  calc |∑ j, A a j * x j| ≤ ∑ j, |A a j * x j| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ j, |A a j| * t := Finset.sum_le_sum fun j _ => by
        rw [abs_mul]; exact mul_le_mul_of_nonneg_left (hx j) (abs_nonneg _)
    _ ≤ s * t := by rw [← Finset.sum_mul]; exact mul_le_mul_of_nonneg_right hA ht

/-- **Contraction in the maximum norm.** `β` bounds the row sums of `|B|` and `γ` the column sums. -/
theorem chainG_sub {a₁ a₂ a₃ h H Q R β γ δ : ℝ} {B : Matrix κ ι ℝ} {q p m m' : ι → ℝ}
    (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hh : |h| ≤ H) (hQ : 0 ≤ Q) (hR : 0 ≤ R) (hδ : 0 ≤ δ)
    (hβ : 0 ≤ β) (row : ∀ b, ∑ i, |B b i| ≤ β) (col : ∀ i, ∑ b, |B b i| ≤ γ)
    (hq : ∀ b, |(B *ᵥ q) b| ≤ Q) (hm : ∀ i, |m i| ≤ R) (hm' : ∀ i, |m' i| ≤ R) (hd : ∀ i, |m i - m' i| ≤ δ)
    (i : ι) :
    |chainG a₁ a₂ a₃ B Bᵀ h q p m i - chainG a₁ a₂ a₃ B Bᵀ h q p m' i|
      ≤ H ^ 2 / 2 * famK a₁ a₂ a₃ Q (Q + H * (β * R)) (Q + H * (β * R)) * (γ * β) * δ := by
  have hH := (abs_nonneg h).trans hh
  have len : ∀ x : ι → ℝ, ∀ b, (B *ᵥ (q + h • x)) b = (B *ᵥ q) b + h * (B *ᵥ x) b := fun x b => by
    simp only [mulVec_add, mulVec_smul, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  have size : ∀ x : ι → ℝ, (∀ i, |x i| ≤ R) → ∀ b, |(B *ᵥ (q + h • x)) b| ≤ Q + H * (β * R) := fun x hx b => by
    rw [len]; exact abs_add_le' (hq b) (abs_mul_le hh (mulVec_le (row b) hx hR))
  set k := famK a₁ a₂ a₃ Q (Q + H * (β * R)) (Q + H * (β * R)) with hk
  have bond : ∀ b, |famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m)) b)
      - famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m')) b)| ≤ k * (H * (β * δ)) := fun b => by
    rw [famD_sub]
    refine abs_mul_le (famK_le h₁ h₂ h₃ le_rfl le_rfl le_rfl (hq b) (size m hm b) (size m' hm' b)) ?_
    rw [len, len, add_sub_add_left_eq_sub, ← mul_sub, ← Pi.sub_apply (B *ᵥ m), ← mulVec_sub]
    exact abs_mul_le hh (mulVec_le (row b) hd hδ)
  have hY : (0 : ℝ) ≤ Q + H * (β * R) := by positivity
  have hk0 : 0 ≤ k := (abs_nonneg _).trans
    (famK_le (q := 0) (y := 0) (z := 0) h₁ h₂ h₃ le_rfl le_rfl le_rfl (by simpa) (by simpa) (by simpa))
  have hs : 0 ≤ k * (H * (β * δ)) := by positivity
  have := abs_mul_le (x := h / 2) (X := H / 2) (by rw [abs_div, abs_two]; gcongr)
    (mulVec_le (A := Bᵀ) (a := i) (col i) bond hs)
  calc _ = |h / 2 * (Bᵀ *ᵥ fun b => famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m)) b)
        - famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m')) b)) i| := by
        rw [abs_sub_comm]
        congr 1
        simp only [chainG]
        change _ = h / 2 * (Bᵀ *ᵥ ((fun b => famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m)) b))
          - fun b => famD a₁ a₂ a₃ ((B *ᵥ q) b) ((B *ᵥ (q + h • m')) b))) i
        rw [mulVec_sub, Pi.sub_apply]
        ring
    _ ≤ _ := this
    _ = _ := by ring

/-- **Exactly one solution in the window**, if G maps the window |m_i| <= R into itself and the factor is below 1. -/
theorem chainG_solution {a₁ a₂ a₃ h H Q R β γ : ℝ} {B : Matrix κ ι ℝ} {q p : ι → ℝ}
    (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hh : |h| ≤ H) (hQ : 0 ≤ Q) (hR : 0 ≤ R)
    (hβ : 0 ≤ β) (row : ∀ b, ∑ i, |B b i| ≤ β) (col : ∀ i, ∑ b, |B b i| ≤ γ) (hq : ∀ b, |(B *ᵥ q) b| ≤ Q)
    (hL : H ^ 2 / 2 * famK a₁ a₂ a₃ Q (Q + H * (β * R)) (Q + H * (β * R)) * (γ * β) < 1)
    (into : ∀ m : ι → ℝ, (∀ i, |m i| ≤ R) → ∀ i, |chainG a₁ a₂ a₃ B Bᵀ h q p m i| ≤ R) :
    ∃! m : ι → ℝ, (∀ i, |m i| ≤ R) ∧ chainG a₁ a₂ a₃ B Bᵀ h q p m = m := by
  set L := H ^ 2 / 2 * famK a₁ a₂ a₃ Q (Q + H * (β * R)) (Q + H * (β * R)) * (γ * β) with hLdef
  set S : Set (ι → ℝ) := Metric.closedBall 0 R with hS
  have mem : ∀ m : ι → ℝ, m ∈ S ↔ ∀ i, |m i| ≤ R := fun m => by
    simp [hS, pi_norm_le_iff_of_nonneg hR]
  have maps : Set.MapsTo (chainG a₁ a₂ a₃ B Bᵀ h q p) S S := fun m hm => (mem _).2 (into m ((mem m).1 hm))
  have contr : ContractingWith L.toNNReal (maps.restrict (chainG a₁ a₂ a₃ B Bᵀ h q p) S S) := by
    refine ⟨by rw [← NNReal.coe_lt_coe]; simpa using hL, LipschitzWith.of_dist_le_mul fun x y => ?_⟩
    rw [Subtype.dist_eq, Subtype.dist_eq, dist_eq_norm, dist_eq_norm]
    have step := chainG_sub (q := q) (p := p) h₁ h₂ h₃ hh hQ hR (norm_nonneg ((x : ι → ℝ) - (y : ι → ℝ))) hβ row col hq
      ((mem _).1 x.2) ((mem _).1 y.2) (fun i => norm_le_pi_norm ((x : ι → ℝ) - (y : ι → ℝ)) i)
    refine (pi_norm_le_iff_of_nonneg (by positivity)).2 fun i => (step i).trans ?_
    exact mul_le_mul_of_nonneg_right (Real.le_coe_toNNReal L) (norm_nonneg _)
  have zero : (0 : ι → ℝ) ∈ S := (mem 0).2 fun i => by simpa using hR
  obtain ⟨m, hmS, hm, -⟩ := contr.exists_fixedPoint' (Metric.isClosed_closedBall.isComplete) maps zero
    (edist_ne_top _ _)
  refine ⟨m, ⟨(mem m).1 hmS, hm⟩, fun m' hm' => ?_⟩
  have := contr.fixedPoint_unique' (x := ⟨m', (mem m').2 hm'.1⟩) (y := ⟨m, hmS⟩) (Subtype.ext hm'.2) (Subtype.ext hm)
  exact congrArg Subtype.val this

/-! ### Three particles between two walls, V = r^2/2 + r^4/4 -/

/-- The bond lengths q0, q1 - q0, q2 - q1, -q2. -/
def springs3 : Matrix (Fin 4) (Fin 3) ℝ := !![1, 0, 0; -1, 1, 0; 0, -1, 1; 0, 0, -1]

lemma springs3_row (b : Fin 4) : ∑ i, |springs3 b i| ≤ 2 := by
  fin_cases b <;> simp [springs3, Fin.sum_univ_three] <;> norm_num

lemma springs3_col (i : Fin 3) : ∑ b, |springs3 b i| ≤ 2 := by
  fin_cases i <;> simp [springs3, Fin.sum_univ_four] <;> norm_num

/-- The hypotheses of `chainG_sub` hold: with h = 1/8, bonds of length at most 1 and |m_i| <= 2 the factor is below 1/8. -/
theorem springs3_contracts {q p m m' : Fin 3 → ℝ} {δ : ℝ} (hδ : 0 ≤ δ) (hq : ∀ b, |(springs3 *ᵥ q) b| ≤ 1)
    (hm : ∀ i, |m i| ≤ 2) (hm' : ∀ i, |m' i| ≤ 2) (hd : ∀ i, |m i - m' i| ≤ δ) (i : Fin 3) :
    |chainG (1 / 2) (1 / 4) 0 springs3 springs3ᵀ (1 / 8) q p m i
      - chainG (1 / 2) (1 / 4) 0 springs3 springs3ᵀ (1 / 8) q p m' i| ≤ 1 / 8 * δ := by
  refine (chainG_sub (H := 1 / 8) (by norm_num) (by norm_num) le_rfl (by norm_num) zero_le_one zero_le_two hδ
    zero_le_two springs3_row springs3_col hq hm hm' hd i).trans (mul_le_mul_of_nonneg_right ?_ hδ)
  norm_num [famK]

/-- From every start with bonds of length at most 1 and |p_i| <= 1 the step has a solution, and it keeps the energy. -/
theorem springs3_step {q p : Fin 3 → ℝ} (hq : ∀ b, |(springs3 *ᵥ q) b| ≤ 1) (hp : ∀ i, |p i| ≤ 1) :
    ∃ m : Fin 3 → ℝ, (∀ i, |m i| ≤ 2) ∧ chainG (1 / 2) (1 / 4) 0 springs3 springs3ᵀ (1 / 8) q p m = m ∧
      chainH (1 / 2) (1 / 4) 0 springs3 (q + (1 / 8 : ℝ) • m) (2 • m - p)
        = chainH (1 / 2) (1 / 4) 0 springs3 q p := by
  obtain ⟨m, ⟨hm, fix⟩, -⟩ := chainG_solution (a₁ := 1 / 2) (a₂ := 1 / 4) (a₃ := 0) (h := 1 / 8) (H := 1 / 8) (p := p)
    (by norm_num) (by norm_num) le_rfl (by norm_num) zero_le_one zero_le_two zero_le_two springs3_row springs3_col hq
    (by norm_num [famK]) (fun m hm i => by
      have size : ∀ b, |famD (1 / 2) (1 / 4) 0 ((springs3 *ᵥ q) b) ((springs3 *ᵥ (q + (1 / 8 : ℝ) • m)) b)|
          ≤ famD (1 / 2) (1 / 4) 0 1 (3 / 2) := fun b => by
        refine famD_le (by norm_num) (by norm_num) le_rfl le_rfl le_rfl le_rfl (hq b) ?_
        rw [mulVec_add, mulVec_smul]
        refine (abs_add_le' (hq b) (abs_mul_le (X := 1 / 8) (by norm_num)
          (mulVec_le (springs3_row b) hm zero_le_two))).trans (by norm_num)
      refine (abs_sub _ _).trans ((add_le_add (hp i) (abs_mul_le (X := 1 / 16) (by norm_num)
        (mulVec_le (A := springs3ᵀ) (springs3_col i) size (by norm_num [famD])))).trans (by norm_num [famD])))
  exact ⟨m, hm, fix, chainH_conserved fix⟩

/-! ### It has to be the transpose -/

/-- `springs3ᵀ` with one wrong sign: bond 1 pulls particle 0 the wrong way. -/
def wrong3 : Matrix (Fin 3) (Fin 4) ℝ := !![1, 1, 0, 0; 0, 1, -1, 0; 0, 0, 1, -1]

/-- **With `wrong3` in place of `springs3ᵀ` the identity is false**, even for a step that solves its equation: the
residual is 0 and the energy goes up by 3/2. -/
theorem wrong_transpose : ∃ q p m : Fin 3 → ℝ, chainG (1 / 2) (1 / 4) 0 springs3 wrong3 1 q p m = m ∧
    chainH (1 / 2) (1 / 4) 0 springs3 (q + (1 : ℝ) • m) (2 • m - p) - chainH (1 / 2) (1 / 4) 0 springs3 q p = 3 / 2 := by
  refine ⟨0, ![1, -3 / 8, 0], ![1, 0, 0], ?_, ?_⟩
  · ext i
    fin_cases i <;> simp [chainG, springs3, wrong3, famD, mulVec, dotProduct, Fin.sum_univ_succ]
    norm_num
  · simp [chainH, springs3, famV, mulVec, dotProduct, Fin.sum_univ_succ]
    norm_num

/-- The same as a negation: `chainH_step` with a free matrix `C` in place of `Bᵀ` is false. -/
theorem wrong_transpose_identity : ¬ ∀ (C : Matrix (Fin 3) (Fin 4) ℝ) (q p m : Fin 3 → ℝ),
    chainH (1 / 2) (1 / 4) 0 springs3 (q + (1 : ℝ) • m) (2 • m - p) - chainH (1 / 2) (1 / 4) 0 springs3 q p
      = ∑ i, 2 * m i * (m i - chainG (1 / 2) (1 / 4) 0 springs3 C 1 q p m i) := by
  intro all
  obtain ⟨q, p, m, fix, jump⟩ := wrong_transpose
  have := all wrong3 q p m
  rw [jump, fix] at this
  norm_num at this

end PhysVerify.LagrangianToCode.StepBound
