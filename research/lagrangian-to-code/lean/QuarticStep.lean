/-
The energy-keeping step for the quartic oscillator, in exact arithmetic.

  H(q,p) = p^2/2 + V(q),   V(q) = w^2 q^2/2 + lam q^4/4
  D(q,y) = (V(y) - V(q))/(y - q) = (q + y) (w^2/2 + lam (q^2 + y^2)/4)
  g(m)   = p - (h/2) D(q, q + h m),   rho(m) = m - g(m)

The program starts from m = p, applies g a fixed number J of times, and ends with q' = q + h m, p' = 2 m - p.
Here: its exact value for every J, the energy change 2 m rho for any m, the contraction 1/8, and the bound on rho.

This file has no `import` lines: a checker puts `import PhysVerify.Kernel` and Mathlib in front of it.
Variables of the program: q 0, p 1, h 2, lam 3, w 4, m 5, y 6.
-/
namespace PhysVerify.LagrangianToCode.Quartic

open PhysVerify PhysVerify.Expr

/-! ### The program -/

/-- `m := p` -/
def initStep : Prog := [(5, .var 1)]

/-- `y := q + h*m ;  m := p - (0.5*h)*((q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y)))` -/
def iterStep : Prog :=
  [(6, .add (.var 0) (.mul (.var 2) (.var 5))),
   (5, .sub (.var 1) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var 2))
      (.mul (.add (.var 0) (.var 6))
        (.add (.mul (.lit ((1 : ℚ) / 2)) (.mul (.var 4) (.var 4)))
          (.mul (.mul (.lit ((1 : ℚ) / 4)) (.var 3))
            (.add (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6))))))))]

/-- `q := q + h*m ;  p := 2*m - p` -/
def finalStep : Prog :=
  [(0, .add (.var 0) (.mul (.var 2) (.var 5))),
   (1, .sub (.mul (.lit (2 : ℚ)) (.var 5)) (.var 1))]

/-- The program with `J` iterations. The one we run has `J = 18`. -/
def quarticProg (J : ℕ) : Prog := initStep ++ (List.replicate J iterStep).flatten ++ finalStep

/-! ### The same step in real numbers -/

/-- The energy. -/
noncomputable def quarticH (lam w q p : ℝ) : ℝ := p ^ 2 / 2 + w ^ 2 * q ^ 2 / 2 + lam * q ^ 4 / 4

/-- The difference quotient of the potential. -/
noncomputable def quarticD (lam w q y : ℝ) : ℝ := (q + y) * (w ^ 2 / 2 + lam * (q ^ 2 + y ^ 2) / 4)

/-- One iteration. -/
noncomputable def quarticG (h lam w q p m : ℝ) : ℝ := p - h / 2 * quarticD lam w q (q + h * m)

/-- The residual of the equation `m = g(m)`. -/
noncomputable def quarticRho (h lam w q p m : ℝ) : ℝ := m - quarticG h lam w q p m

/-- The value of `m` after `J` iterations from `m = p`. -/
noncomputable def quarticM (J : ℕ) (h lam w q p : ℝ) : ℝ := (quarticG h lam w q p)^[J] p

/-- `D` is the difference quotient of `V`, also at `y = q`. -/
theorem quarticD_mul (lam w q y : ℝ) :
    quarticD lam w q y * (y - q)
      = (w ^ 2 * y ^ 2 / 2 + lam * y ^ 4 / 4) - (w ^ 2 * q ^ 2 / 2 + lam * q ^ 4 / 4) := by
  unfold quarticD; ring

/-! ### The value of the program, for every `J` -/

theorem exec_append (a b : Prog) (env : ℕ → ℝ) : exec (a ++ b) env = exec b (exec a env) := by
  induction a generalizing env with
  | nil => rfl
  | cons s a ih => obtain ⟨x, e⟩ := s; simp only [List.cons_append, exec_cons, ih]

/-- One iteration replaces `m` by `g(m)` and leaves `q, p, h, lam, w` alone. -/
theorem exec_iterStep (env : ℕ → ℝ) :
    exec iterStep env 5 = quarticG (env 2) (env 3) (env 4) (env 0) (env 1) (env 5)
      ∧ ∀ i < 5, exec iterStep env i = env i := by
  constructor
  · simp [iterStep, exec_cons, Expr.eval, quarticG, quarticD]
    ring
  · intro i hi
    apply exec_of_not_mem
    simp only [iterStep, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]
    omega

theorem exec_iterSteps (J : ℕ) (env : ℕ → ℝ) :
    exec (List.replicate J iterStep).flatten env 5
        = (quarticG (env 2) (env 3) (env 4) (env 0) (env 1))^[J] (env 5)
      ∧ ∀ i < 5, exec (List.replicate J iterStep).flatten env i = env i := by
  induction J generalizing env with
  | zero => exact ⟨rfl, fun _ _ => rfl⟩
  | succ J ih =>
    obtain ⟨h5, hr⟩ := exec_iterStep env
    obtain ⟨i5, ir⟩ := ih (exec iterStep env)
    rw [List.replicate_succ, List.flatten_cons, exec_append]
    refine ⟨?_, fun i hi => (ir i hi).trans (hr i hi)⟩
    rw [i5, h5, hr 0 (by norm_num), hr 1 (by norm_num), hr 2 (by norm_num), hr 3 (by norm_num),
      hr 4 (by norm_num), Function.iterate_succ_apply]

/-- **The exact value of the program**, for every number of iterations. -/
theorem exec_quarticProg (J : ℕ) (env : ℕ → ℝ) :
    exec (quarticProg J) env 0
        = env 0 + env 2 * quarticM J (env 2) (env 3) (env 4) (env 0) (env 1)
      ∧ exec (quarticProg J) env 1
        = 2 * quarticM J (env 2) (env 3) (env 4) (env 0) (env 1) - env 1
      ∧ exec (quarticProg J) env 2 = env 2
      ∧ exec (quarticProg J) env 3 = env 3
      ∧ exec (quarticProg J) env 4 = env 4 := by
  have hi : ∀ i < 5, exec initStep env i = env i := by
    intro i hi
    apply exec_of_not_mem
    simp only [initStep, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]
    omega
  have h5 : exec initStep env 5 = env 1 := by simp [initStep, exec_cons, Expr.eval]
  obtain ⟨m5, mr⟩ := exec_iterSteps J (exec initStep env)
  rw [h5, hi 0 (by norm_num), hi 1 (by norm_num), hi 2 (by norm_num), hi 3 (by norm_num),
    hi 4 (by norm_num)] at m5
  have r : ∀ i < 5, exec (List.replicate J iterStep).flatten (exec initStep env) i = env i :=
    fun i h => (mr i h).trans (hi i h)
  unfold quarticProg
  rw [exec_append, exec_append]
  generalize exec (List.replicate J iterStep).flatten (exec initStep env) = e at m5 r
  have r0 := r 0 (by norm_num)
  have r1 := r 1 (by norm_num)
  have r2 := r 2 (by norm_num)
  have r3 := r 3 (by norm_num)
  have r4 := r 4 (by norm_num)
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [finalStep, exec_cons, Expr.eval, m5, r0, r1, r2, r3, r4, quarticM]

theorem execOK_of_forall {P : Prog} (hP : ∀ s ∈ P, ∀ env, s.2.physOK env) (env : ℕ → ℝ) :
    ExecOK P env := by
  induction P generalizing env with
  | nil => trivial
  | cons s P ih =>
    obtain ⟨x, e⟩ := s
    exact ⟨hP _ (List.mem_cons_self ..) env, ih (fun s hs => hP s (List.mem_cons_of_mem _ hs)) _⟩

/-- The program divides by nothing and takes no root, so no step takes a junk value. -/
theorem execOK_quarticProg (J : ℕ) (env : ℕ → ℝ) : ExecOK (quarticProg J) env := by
  refine execOK_of_forall (fun s hs env => ?_) env
  have hs' : s ∈ initStep ∨ s ∈ iterStep ∨ s ∈ finalStep := by
    simp only [quarticProg, List.mem_append, List.mem_flatten, List.mem_replicate] at hs
    rcases hs with (hs | ⟨l, ⟨-, rfl⟩, hs⟩) | hs
    · exact Or.inl hs
    · exact Or.inr (Or.inl hs)
    · exact Or.inr (Or.inr hs)
  simp only [initStep, iterStep, finalStep, List.mem_cons, List.not_mem_nil, or_false] at hs'
  rcases hs' with rfl | (rfl | rfl) | (rfl | rfl) <;> simp [Expr.physOK]

/-! ### The energy change, for any `m` -/

/-- **The energy identity.** For any real `m`, solved or not, the step changes `H` by `2 m rho(m)`. -/
theorem quarticH_step (h lam w q p m : ℝ) :
    quarticH lam w (q + h * m) (2 * m - p) - quarticH lam w q p
      = 2 * m * quarticRho h lam w q p m := by
  unfold quarticH quarticRho quarticG quarticD; ring

/-! ### Sizes, with `P = sqrt (2 H)` -/

/-- What `P^2 = 2 H` says about `p` and `q`. -/
theorem quartic_sizes {lam w q p P : ℝ} (hlam : 0 ≤ lam) (hP : 0 ≤ P)
    (hH : P ^ 2 = 2 * quarticH lam w q p) :
    |p| ≤ P ∧ w * |q| ≤ P ∧ lam * |q| ^ 4 ≤ 2 * P ^ 2 := by
  unfold quarticH at hH
  have h4 : 0 ≤ lam * q ^ 4 := by positivity
  have h2 : 0 ≤ w ^ 2 * q ^ 2 := by positivity
  have hp : 0 ≤ p ^ 2 := by positivity
  refine ⟨abs_le_of_sq_le_sq (by nlinarith) hP, ?_, ?_⟩
  · apply le_of_sq_le_sq _ hP
    rw [mul_pow, sq_abs]; nlinarith
  · have : |q| ^ 4 = q ^ 4 := by rw [show (4 : ℕ) = 2 * 2 from rfl, pow_mul, sq_abs, ← pow_mul]
    rw [this]; nlinarith

/-- The sizes in fourth-root units: `lam = t^4`, `P = s^2`, `t |q| <= 1.19 s`, `t s <= 2.006`. -/
theorem quartic_roots {lam q P : ℝ} (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hP : 0 ≤ P)
    (hP' : P ^ 2 ≤ 2 * 2.02) (hq : lam * |q| ^ 4 ≤ 2 * P ^ 2) :
    ∃ t s : ℝ, 0 ≤ t ∧ 0 ≤ s ∧ lam = t ^ 4 ∧ P = s ^ 2 ∧ t * |q| ≤ 1.19 * s ∧ t * s ≤ 2.006 := by
  have ht : lam = √(√lam) ^ 4 := by
    rw [show (4 : ℕ) = 2 * 2 from rfl, pow_mul, Real.sq_sqrt (Real.sqrt_nonneg _), Real.sq_sqrt hlam]
  have hs : P = √P ^ 2 := (Real.sq_sqrt hP).symm
  refine ⟨√(√lam), √P, Real.sqrt_nonneg _, Real.sqrt_nonneg _, ht, hs, ?_, ?_⟩
  · apply le_of_pow_le_pow_left₀ (n := 4) (by norm_num) (by positivity)
    have e : √P ^ 4 = P ^ 2 := by
      rw [show (4 : ℕ) = 2 * 2 from rfl, pow_mul, Real.sq_sqrt hP]
    rw [mul_pow, mul_pow, ← ht, e]
    nlinarith [sq_nonneg P]
  · apply le_of_pow_le_pow_left₀ (n := 4) (by norm_num) (by norm_num)
    have e : √P ^ 4 = P ^ 2 := by
      rw [show (4 : ℕ) = 2 * 2 from rfl, pow_mul, Real.sq_sqrt hP]
    rw [mul_pow, ← ht, e]
    calc lam * P ^ 2 ≤ 4 * (2 * 2.02) := by gcongr
      _ ≤ (2.006 : ℝ) ^ 4 := by norm_num

/-- On the ball `|m| <= 1.5 P`, the new position is at most `Y = |q| + (3/16) P`. -/
theorem quartic_position {h q P m : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8) (hm : |m| ≤ 1.5 * P) :
    |q + h * m| ≤ |q| + 3 / 16 * P := by
  have h1 : |h * m| ≤ 1 / 8 * (1.5 * P) := by
    rw [abs_mul, abs_of_nonneg hh]
    exact mul_le_mul hh' hm (abs_nonneg _) (by norm_num)
  calc |q + h * m| ≤ |q| + |h * m| := abs_add_le _ _
    _ ≤ |q| + 3 / 16 * P := by linarith

/-- **The force term is at most `0.49 P`** on the ball. -/
theorem quartic_force_le {h lam w q p P m : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2) (hP : 0 ≤ P)
    (hH : P ^ 2 = 2 * quarticH lam w q p) (hH' : quarticH lam w q p ≤ 2.02) (hm : |m| ≤ 1.5 * P) :
    |h / 2 * quarticD lam w q (q + h * m)| ≤ 0.49 * P := by
  obtain ⟨-, hwq, hq4⟩ := quartic_sizes hlam hP hH
  obtain ⟨t, s, ht, hs, rfl, rfl, hts, hs'⟩ := quartic_roots hlam hlam' hP (by linarith) hq4
  have hy := quartic_position (q := q) hh hh' hm
  generalize q + h * m = y at hy
  have hQ := abs_nonneg q
  generalize hQe : |q| = Q at *
  set Y := Q + 3 / 16 * s ^ 2 with hY
  have hY0 : 0 ≤ Y := by positivity
  have hb : t * Y ≤ 1.57 * s := by
    have : t * Y = t * Q + 3 / 16 * s * (t * s) := by rw [hY]; ring
    have : 3 / 16 * s * (t * s) ≤ 3 / 16 * s * 2.006 := by gcongr
    linarith
  have hD : |quarticD (t ^ 4) w q y| ≤ (Q + Y) * (w ^ 2 / 2 + t ^ 4 * (Q ^ 2 + Y ^ 2) / 4) := by
    unfold quarticD
    rw [abs_mul, abs_of_nonneg (show 0 ≤ w ^ 2 / 2 + t ^ 4 * (q ^ 2 + y ^ 2) / 4 by positivity)]
    have h1 : |q + y| ≤ Q + Y := (abs_add_le _ _).trans (by linarith)
    have h2 : q ^ 2 = Q ^ 2 := by rw [← hQe, sq_abs]
    have h3 : y ^ 2 ≤ Y ^ 2 := by rw [← sq_abs]; gcongr
    rw [h2]
    gcongr
  have hw2 : w ^ 2 / 2 * (Q + Y) ≤ 2.375 * s ^ 2 := by
    have e : w ^ 2 / 2 * (Q + Y) = w * (w * Q) + 3 / 32 * (w * w) * s ^ 2 := by rw [hY]; ring
    have h1 : w * (w * Q) ≤ 2 * s ^ 2 := by gcongr
    have h2 : 3 / 32 * (w * w) * s ^ 2 ≤ 3 / 32 * (2 * 2) * s ^ 2 := by gcongr
    linarith
  have hl : t ^ 4 * (Q ^ 2 + Y ^ 2) / 4 * (Q + Y) ≤ 5.4 * s ^ 2 := by
    have e : t ^ 4 * (Q ^ 2 + Y ^ 2) / 4 * (Q + Y)
        = t * (((t * Q) ^ 2 + (t * Y) ^ 2) / 4 * (t * Q + t * Y)) := by ring
    have h1 : t * (((t * Q) ^ 2 + (t * Y) ^ 2) / 4 * (t * Q + t * Y))
        ≤ t * (((1.19 * s) ^ 2 + (1.57 * s) ^ 2) / 4 * (1.19 * s + 1.57 * s)) := by gcongr
    have e2 : t * (((1.19 * s) ^ 2 + (1.57 * s) ^ 2) / 4 * (1.19 * s + 1.57 * s))
        = 2.67789 * s ^ 2 * (t * s) := by ring
    have h2 : 2.67789 * s ^ 2 * (t * s) ≤ 2.67789 * s ^ 2 * 2.006 := by gcongr
    have h3 : 0 ≤ s ^ 2 := by positivity
    rw [e]; linarith
  rw [abs_mul, abs_of_nonneg (show 0 ≤ h / 2 by linarith)]
  calc h / 2 * |quarticD (t ^ 4) w q y|
      ≤ 1 / 8 / 2 * ((Q + Y) * (w ^ 2 / 2 + t ^ 4 * (Q ^ 2 + Y ^ 2) / 4)) := by gcongr
    _ = 1 / 16 * (w ^ 2 / 2 * (Q + Y) + t ^ 4 * (Q ^ 2 + Y ^ 2) / 4 * (Q + Y)) := by ring
    _ ≤ 1 / 16 * (2.375 * s ^ 2 + 5.4 * s ^ 2) := by gcongr
    _ ≤ 0.49 * s ^ 2 := by nlinarith [sq_nonneg s]

/-- **`g` maps the ball `|m| <= 1.5 P` into itself.** -/
theorem quarticG_ball {h lam w q p P m : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2) (hP : 0 ≤ P)
    (hH : P ^ 2 = 2 * quarticH lam w q p) (hH' : quarticH lam w q p ≤ 2.02) (hm : |m| ≤ 1.5 * P) :
    |quarticG h lam w q p m| ≤ 1.5 * P := by
  have h1 := quartic_force_le hh hh' hlam hlam' hw hw' hP hH hH' hm
  have h2 := (quartic_sizes hlam hP hH).1
  unfold quarticG
  calc _ ≤ |p| + |h / 2 * quarticD lam w q (q + h * m)| := abs_sub _ _
    _ ≤ 1.5 * P := by linarith

/-- **`g` is a contraction with constant 1/8** on the ball. -/
theorem quarticG_lipschitz {h lam w q p P m m' : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2) (hP : 0 ≤ P)
    (hH : P ^ 2 = 2 * quarticH lam w q p) (hH' : quarticH lam w q p ≤ 2.02)
    (hm : |m| ≤ 1.5 * P) (hm' : |m'| ≤ 1.5 * P) :
    |quarticG h lam w q p m - quarticG h lam w q p m'| ≤ |m - m'| / 8 := by
  obtain ⟨-, -, hq4⟩ := quartic_sizes hlam hP hH
  obtain ⟨t, s, ht, hs, rfl, rfl, hts, hs'⟩ := quartic_roots hlam hlam' hP (by linarith) hq4
  have hy := quartic_position (q := q) hh hh' hm
  have hy' := quartic_position (q := q) hh hh' hm'
  have e : quarticG h (t ^ 4) w q p m - quarticG h (t ^ 4) w q p m'
      = -(h * h / 2 * (w ^ 2 / 2 + t ^ 4 * (q ^ 2 + q * (q + h * m) + q * (q + h * m')
          + (q + h * m) ^ 2 + (q + h * m) * (q + h * m') + (q + h * m') ^ 2) / 4)) * (m - m') := by
    unfold quarticG quarticD; ring
  rw [e, abs_mul, abs_neg]
  generalize q + h * m = y at hy
  generalize q + h * m' = y' at hy'
  have hQ := abs_nonneg q
  generalize hQe : |q| = Q at *
  set Y := Q + 3 / 16 * s ^ 2 with hY
  have hY0 : 0 ≤ Y := by positivity
  have hb : t * Y ≤ 1.57 * s := by
    have : t * Y = t * Q + 3 / 16 * s * (t * s) := by rw [hY]; ring
    have : 3 / 16 * s * (t * s) ≤ 3 / 16 * s * 2.006 := by gcongr
    linarith
  have hS : |q ^ 2 + q * y + q * y' + y ^ 2 + y * y' + y' ^ 2|
      ≤ Q ^ 2 + Q * Y + Q * Y + Y ^ 2 + Y * Y + Y ^ 2 := by
    calc _ ≤ |q ^ 2| + |q * y| + |q * y'| + |y ^ 2| + |y * y'| + |y' ^ 2| := by
          refine (abs_add_le _ _).trans (add_le_add ?_ le_rfl)
          refine (abs_add_le _ _).trans (add_le_add ?_ le_rfl)
          refine (abs_add_le _ _).trans (add_le_add ?_ le_rfl)
          refine (abs_add_le _ _).trans (add_le_add ?_ le_rfl)
          exact abs_add_le _ _
      _ ≤ _ := by simp only [abs_mul, abs_pow, hQe]; gcongr
  have hT : t ^ 4 * (Q ^ 2 + Q * Y + Q * Y + Y ^ 2 + Y * Y + Y ^ 2) ≤ 50.6 := by
    have e1 : t ^ 4 * (Q ^ 2 + Q * Y + Q * Y + Y ^ 2 + Y * Y + Y ^ 2)
        = t ^ 2 * ((t * Q) ^ 2 + 2 * ((t * Q) * (t * Y)) + 3 * (t * Y) ^ 2) := by ring
    have h1 : t ^ 2 * ((t * Q) ^ 2 + 2 * ((t * Q) * (t * Y)) + 3 * (t * Y) ^ 2)
        ≤ t ^ 2 * ((1.19 * s) ^ 2 + 2 * ((1.19 * s) * (1.57 * s)) + 3 * (1.57 * s) ^ 2) := by gcongr
    have e2 : t ^ 2 * ((1.19 * s) ^ 2 + 2 * ((1.19 * s) * (1.57 * s)) + 3 * (1.57 * s) ^ 2)
        = 12.5474 * (t * s) ^ 2 := by ring
    have h2 : 12.5474 * (t * s) ^ 2 ≤ 12.5474 * 2.006 ^ 2 := by gcongr
    rw [e1]
    calc _ ≤ _ := h1
      _ = _ := e2
      _ ≤ _ := h2
      _ ≤ 50.6 := by norm_num
  have hK : |h * h / 2 * (w ^ 2 / 2 + t ^ 4 * (q ^ 2 + q * y + q * y' + y ^ 2 + y * y' + y' ^ 2) / 4)|
      ≤ 1 / 8 := by
    rw [abs_mul, abs_of_nonneg (show 0 ≤ h * h / 2 by positivity)]
    have h1 : |w ^ 2 / 2 + t ^ 4 * (q ^ 2 + q * y + q * y' + y ^ 2 + y * y' + y' ^ 2) / 4|
        ≤ 2 ^ 2 / 2 + 50.6 / 4 := by
      refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
      · rw [abs_of_nonneg (by positivity)]; gcongr
      · rw [abs_div, abs_mul, abs_of_nonneg (show 0 ≤ t ^ 4 by positivity),
          abs_of_nonneg (show (0 : ℝ) ≤ 4 by norm_num)]
        have := mul_le_mul_of_nonneg_left hS (show 0 ≤ t ^ 4 by positivity)
        linarith
    have h2 : h * h / 2 ≤ 1 / 8 * (1 / 8) / 2 := by gcongr
    exact (mul_le_mul h2 h1 (abs_nonneg _) (by norm_num)).trans (by norm_num)
  calc _ ≤ 1 / 8 * |m - m'| := by gcongr
    _ = |m - m'| / 8 := by ring

/-! ### After `J` iterations -/

/-- Every iterate stays in the ball, and the residual shrinks by 8 each time. -/
theorem quarticM_bounds {h lam w q p P : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2) (hP : 0 ≤ P)
    (hH : P ^ 2 = 2 * quarticH lam w q p) (hH' : quarticH lam w q p ≤ 2.02) (J : ℕ) :
    |quarticM J h lam w q p| ≤ 1.5 * P
      ∧ |quarticRho h lam w q p (quarticM J h lam w q p)| ≤ (1 / 8) ^ J * (P / 2) := by
  induction J with
  | zero =>
    have hp := (quartic_sizes hlam hP hH).1
    have hp' : |p| ≤ 1.5 * P := by linarith
    refine ⟨hp', ?_⟩
    have h1 := quartic_force_le hh hh' hlam hlam' hw hw' hP hH hH' hp'
    have e : quarticRho h lam w q p (quarticM 0 h lam w q p)
        = h / 2 * quarticD lam w q (q + h * p) := by
      simp only [quarticM, Function.iterate_zero, id, quarticRho, quarticG]; ring
    rw [e]; linarith
  | succ J ih =>
    obtain ⟨hb, hr⟩ := ih
    have e : quarticM (J + 1) h lam w q p = quarticG h lam w q p (quarticM J h lam w q p) :=
      Function.iterate_succ_apply' _ _ _
    have hb' := quarticG_ball hh hh' hlam hlam' hw hw' hP hH hH' hb
    rw [e]
    refine ⟨hb', ?_⟩
    have h1 := quarticG_lipschitz hh hh' hlam hlam' hw hw' hP hH hH' hb hb'
    have h2 : (1 / 8 : ℝ) ^ (J + 1) * (P / 2) = (1 / 8) ^ J * (P / 2) / 8 := by ring
    rw [h2]
    exact h1.trans (by unfold quarticRho at hr; linarith)

/-- **The residual of the 18-step program**: at most `2^-55 sqrt (2 H)`. -/
theorem quarticRho_18_le {h lam w q p : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2)
    (hH' : quarticH lam w q p ≤ 2.02) :
    |quarticM 18 h lam w q p| ≤ 1.5 * √(2 * quarticH lam w q p)
      ∧ |quarticRho h lam w q p (quarticM 18 h lam w q p)|
          ≤ (1 / 2) ^ 55 * √(2 * quarticH lam w q p) := by
  have h0 : 0 ≤ quarticH lam w q p := by unfold quarticH; positivity
  obtain ⟨h1, h2⟩ := quarticM_bounds hh hh' hlam hlam' hw hw' (Real.sqrt_nonneg _)
    (Real.sq_sqrt (show 0 ≤ 2 * quarticH lam w q p by linarith)) hH' 18
  refine ⟨h1, h2.trans (le_of_eq ?_)⟩
  ring

/-- **One 18-step program changes the energy by at most `2^-52 H`** (the proof gives `0.75 * 2^-52 H`). -/
theorem quarticH_18_drift {h lam w q p : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2)
    (hH' : quarticH lam w q p ≤ 2.02) :
    |quarticH lam w (q + h * quarticM 18 h lam w q p) (2 * quarticM 18 h lam w q p - p)
        - quarticH lam w q p| ≤ 3 / 4 * (1 / 2) ^ 52 * quarticH lam w q p := by
  have h0 : 0 ≤ quarticH lam w q p := by unfold quarticH; positivity
  obtain ⟨h1, h2⟩ := quarticRho_18_le hh hh' hlam hlam' hw hw' hH'
  have hs := Real.sq_sqrt (show 0 ≤ 2 * quarticH lam w q p by linarith)
  have hs0 := Real.sqrt_nonneg (2 * quarticH lam w q p)
  rw [quarticH_step, abs_mul, abs_mul, abs_two]
  calc _ ≤ 2 * (1.5 * √(2 * quarticH lam w q p)) * ((1 / 2) ^ 55 * √(2 * quarticH lam w q p)) := by
        gcongr
    _ = 3 * (1 / 2) ^ 55 * √(2 * quarticH lam w q p) ^ 2 := by ring
    _ = 3 / 4 * (1 / 2) ^ 52 * quarticH lam w q p := by rw [hs]; ring

end PhysVerify.LagrangianToCode.Quartic
