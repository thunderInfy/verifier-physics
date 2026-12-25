/-
Links 3 to 6 for `chainProg n D J`, for all 1 <= n <= N with N, h, E and J from a certificate that the checker of
ChainBoundRound.lean accepts. The definitions are in LinksChain.lean.

* `link3_chain`: the discrete Lagrangian is h L(midpoint, difference quotient).
* `link4_chain`: the discrete Euler-Lagrange equations with a stated defect and one residual rho_i per particle.
* `link5_chain`: the energy in exact arithmetic. `link6_chain`: the energy of the rounded runs.
* `hamiltonian_chain`: the energy in links 5 and 6 is that of the Lagrangian.
* `link4_momentum`: link 4 fixes p' exactly, so two different residuals in the two halves do not satisfy it.

This file has no `import` lines: check_links_chain.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound.Links

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Finset

/-! ### The Lagrangian and its derivatives -/

/-- V'(s) for V = a1 s^2 + a2 s^4 + a3 s^6. -/
def slope (a1 a2 a3 s : ℝ) : ℝ := 2 * a1 * s + 4 * a2 * s ^ 3 + 6 * a3 * s ^ 5

/-- The Lagrangian of the chain. -/
noncomputable def lag (n : ℕ) (a1 a2 a3 : ℝ) (q v : ℕ → ℝ) : ℝ := ∑ i ∈ range n, v i ^ 2 / 2
  - ∑ b ∈ range (n + 1), (a1 * str n q b ^ 2 + a2 * str n q b ^ 4 + a3 * str n q b ^ 6)

/-- The discrete Lagrangian: the midpoint rule. -/
noncomputable def dlag (n : ℕ) (a1 a2 a3 h : ℝ) (q0 q1 : ℕ → ℝ) : ℝ :=
  h * lag n a1 a2 a3 (fun i => (q0 i + q1 i) / 2) (fun i => (q1 i - q0 i) / h)

/-- What the program's slope D(r, s) has more than V' at the middle, for the two springs of particle i. -/
noncomputable def defect (n : ℕ) (a1 a2 a3 h : ℝ) (q q' : ℕ → ℝ) (i : ℕ) : ℝ :=
  h / 2 * ((famD a1 a2 a3 (str n q i) (str n q' i) - slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) i))
    - (famD a1 a2 a3 (str n q (i + 1)) (str n q' (i + 1)) - slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) (i + 1))))

/-- The energy of the chain, as a function of positions and momenta. -/
noncomputable def energy (n : ℕ) (a1 a2 a3 : ℝ) (q p : ℕ → ℝ) : ℝ :=
  chainH a1 a2 a3 (chainB n) (fun i => q i) (fun i => p i)

theorem lag_chain (n : ℕ) (a1 a2 a3 : ℝ) : IsLagrangian n (lag n a1 a2 a3) a1 a2 a3 := fun _ _ => rfl

theorem link3_chain (n : ℕ) (a1 a2 a3 h : ℝ) : Link3 (lag n a1 a2 a3) (dlag n a1 a2 a3 h) h := fun _ _ => rfl

/-- The unit vector of coordinate i. -/
def unit (i j : ℕ) : ℝ := if j = i then 1 else 0

lemma str_unit {n i : ℕ} (hi : i < n) (b : ℕ) :
    str n (unit i) b = (if b = i then 1 else 0) - if b = i + 1 then 1 else 0 := by
  unfold str unit
  congr 1
  · by_cases h : b = i
    · simp [h, hi]
    · simp [h]
  · by_cases h : b = i + 1
    · simp [h]
    · by_cases h0 : 0 < b
      · simp [h, h0, show b - 1 ≠ i by omega]
      · simp [h, h0]

/-- The transpose: a force on each spring gives particle i the difference of its two springs. -/
lemma sum_str_unit {n i : ℕ} (hi : i < n) (g : ℕ → ℝ) :
    ∑ b ∈ range (n + 1), g b * str n (unit i) b = g i - g (i + 1) := by
  simp only [str_unit hi, mul_sub, mul_ite, mul_one, mul_zero, sum_sub_distrib, sum_ite_eq', mem_range]
  rw [if_pos (by omega), if_pos (by omega)]

lemma sum_unit {n i : ℕ} (hi : i < n) (g : ℕ → ℝ) : ∑ j ∈ range n, g j * unit i j = g i := by
  simp only [unit, mul_ite, mul_one, mul_zero, sum_ite_eq', mem_range]
  rw [if_pos hi]

lemma str_smul (n : ℕ) (c : ℝ) (x : ℕ → ℝ) (b : ℕ) : str n (fun i => c * x i) b = c * str n x b := by
  unfold str; split_ifs <;> ring

lemma hasDerivAt_update (q : ℕ → ℝ) (i j : ℕ) (x : ℝ) : HasDerivAt (fun x => Function.update q i x j) (unit i j) x := by
  unfold unit
  by_cases h : j = i
  · subst h
    simpa using hasDerivAt_id' x
  · simpa [h] using hasDerivAt_const x (q j)

/-- The derivative of L along a path of positions and velocities. -/
lemma hasDerivAt_lag {n : ℕ} {a1 a2 a3 x : ℝ} {q v : ℝ → ℕ → ℝ} {dq dv : ℕ → ℝ}
    (hq : ∀ j, HasDerivAt (fun x => q x j) (dq j) x) (hv : ∀ j, HasDerivAt (fun x => v x j) (dv j) x) :
    HasDerivAt (fun x => lag n a1 a2 a3 (q x) (v x))
      (∑ j ∈ range n, v x j * dv j - ∑ b ∈ range (n + 1), slope a1 a2 a3 (str n (q x) b) * str n dq b) x := by
  have hs : ∀ b, HasDerivAt (fun x => str n (q x) b) (str n dq b) x := fun b => by
    unfold str
    refine HasDerivAt.fun_sub ?_ ?_
    · split_ifs
      · exact hq b
      · exact hasDerivAt_const x 0
    · split_ifs
      · exact hq (b - 1)
      · exact hasDerivAt_const x 0
  unfold lag
  refine HasDerivAt.fun_sub (HasDerivAt.fun_sum fun j _ => ?_) (HasDerivAt.fun_sum fun b _ => ?_)
  · refine (((hv j).fun_pow 2).div_const 2).congr_deriv ?_
    simp; ring
  · refine (((((hs b).fun_pow 2).const_mul a1).fun_add (((hs b).fun_pow 4).const_mul a2)).fun_add
      (((hs b).fun_pow 6).const_mul a3)).congr_deriv ?_
    unfold slope
    norm_num; ring

/-- D1 of the discrete Lagrangian. -/
lemma hasDerivAt_D1 {n : ℕ} (a1 a2 a3 : ℝ) {h : ℝ} (hh : h ≠ 0) (q q' : ℕ → ℝ) {i : ℕ} (hi : i < n) :
    HasDerivAt (fun x => dlag n a1 a2 a3 h (Function.update q i x) q')
      (-((q' i - q i) / h) - h / 2 * (slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) i)
        - slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) (i + 1)))) (q i) := by
  have H := (hasDerivAt_lag (n := n) (a1 := a1) (a2 := a2) (a3 := a3) (x := q i)
    (q := fun x j => (Function.update q i x j + q' j) / 2) (v := fun x j => (q' j - Function.update q i x j) / h)
    (dq := fun j => 1 / 2 * unit i j) (dv := fun j => -(1 / h) * unit i j)
    (fun j => (((hasDerivAt_update q i j (q i)).add_const (q' j)).div_const 2).congr_deriv (by ring))
    (fun j => (((hasDerivAt_update q i j (q i)).const_sub (q' j)).div_const h).congr_deriv (by ring))).const_mul h
  refine H.congr_deriv ?_
  simp only [Function.update_eq_self, str_smul]
  rw [show ∑ j ∈ range n, (q' j - q j) / h * (-(1 / h) * unit i j)
      = ∑ j ∈ range n, ((q' j - q j) / h * -(1 / h)) * unit i j from sum_congr rfl fun _ _ => by ring, sum_unit hi,
    show ∑ b ∈ range (n + 1), slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) b) * (1 / 2 * str n (unit i) b)
      = ∑ b ∈ range (n + 1), (slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) b) * (1 / 2)) * str n (unit i) b
      from sum_congr rfl fun _ _ => by ring, sum_str_unit hi]
  field_simp

/-- D2 of the discrete Lagrangian. -/
lemma hasDerivAt_D2 {n : ℕ} (a1 a2 a3 : ℝ) {h : ℝ} (hh : h ≠ 0) (q q' : ℕ → ℝ) {i : ℕ} (hi : i < n) :
    HasDerivAt (fun x => dlag n a1 a2 a3 h q (Function.update q' i x))
      ((q' i - q i) / h - h / 2 * (slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) i)
        - slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) (i + 1)))) (q' i) := by
  have H := (hasDerivAt_lag (n := n) (a1 := a1) (a2 := a2) (a3 := a3) (x := q' i)
    (q := fun x j => (q j + Function.update q' i x j) / 2) (v := fun x j => (Function.update q' i x j - q j) / h)
    (dq := fun j => 1 / 2 * unit i j) (dv := fun j => 1 / h * unit i j)
    (fun j => (((hasDerivAt_update q' i j (q' i)).const_add (q j)).div_const 2).congr_deriv (by ring))
    (fun j => (((hasDerivAt_update q' i j (q' i)).sub_const (q j)).div_const h).congr_deriv (by ring))).const_mul h
  refine H.congr_deriv ?_
  simp only [Function.update_eq_self, str_smul]
  rw [show ∑ j ∈ range n, (q' j - q j) / h * (1 / h * unit i j)
      = ∑ j ∈ range n, ((q' j - q j) / h * (1 / h)) * unit i j from sum_congr rfl fun _ _ => by ring, sum_unit hi,
    show ∑ b ∈ range (n + 1), slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) b) * (1 / 2 * str n (unit i) b)
      = ∑ b ∈ range (n + 1), (slope a1 a2 a3 (str n (fun j => (q j + q' j) / 2) b) * (1 / 2)) * str n (unit i) b
      from sum_congr rfl fun _ _ => by ring, sum_str_unit hi]
  field_simp

/-- The energy, as sums over the particles and the springs. -/
lemma energy_eq (n : ℕ) (a1 a2 a3 : ℝ) (q p : ℕ → ℝ) : energy n a1 a2 a3 q p = ∑ i ∈ range n, p i ^ 2 / 2
    + ∑ b ∈ range (n + 1), (a1 * str n q b ^ 2 + a2 * str n q b ^ 4 + a3 * str n q b ^ 6) := by
  unfold energy chainH
  rw [← Fin.sum_univ_eq_sum_range (fun i => p i ^ 2 / 2),
    ← Fin.sum_univ_eq_sum_range (fun b => a1 * str n q b ^ 2 + a2 * str n q b ^ 4 + a3 * str n q b ^ 6)]
  congr 1
  refine sum_congr rfl fun b _ => ?_
  rw [chainB_str]
  unfold famV; ring

/-- dL/dv_i = v_i: the momentum is the velocity. -/
lemma hasDerivAt_v {n : ℕ} (a1 a2 a3 : ℝ) (q v : ℕ → ℝ) {i : ℕ} (hi : i < n) :
    HasDerivAt (fun x => lag n a1 a2 a3 q (Function.update v i x)) (v i) (v i) := by
  refine (hasDerivAt_lag (q := fun _ => q) (dq := fun _ => 0) (fun j => hasDerivAt_const _ _)
    (fun j => hasDerivAt_update v i j (v i))).congr_deriv ?_
  have z : ∀ b, str n (fun _ => (0 : ℝ)) b = 0 := fun b => by unfold str; simp
  simp only [Function.update_eq_self, z, mul_zero, sum_const_zero, sub_zero]
  exact sum_unit hi v

/-- **The energy of links 5 and 6 is the energy of the Lagrangian.** -/
theorem hamiltonian_chain (n : ℕ) (a1 a2 a3 : ℝ) : IsHamiltonian n (lag n a1 a2 a3) (energy n a1 a2 a3) := by
  intro q v p
  refine ⟨fun i hi => (hasDerivAt_v a1 a2 a3 q v hi).differentiableAt, fun hp => ?_⟩
  have e : ∀ i ∈ range n, p i = v i := fun i hi => by
    rw [hp i (mem_range.mp hi), (hasDerivAt_v a1 a2 a3 q v (mem_range.mp hi)).deriv]
  have e1 : ∑ i ∈ range n, p i ^ 2 / 2 = ∑ i ∈ range n, v i ^ 2 / 2 := sum_congr rfl fun i hi => by rw [e i hi]
  have e2 : ∑ i ∈ range n, v i * p i = ∑ i ∈ range n, v i ^ 2 / 2 + ∑ i ∈ range n, v i ^ 2 / 2 := by
    rw [← sum_add_distrib]; exact sum_congr rfl fun i hi => by rw [e i hi]; ring
  rw [energy_eq, e1, e2]
  unfold lag
  ring

/-! The definitions of LinksChain.lean leave one Lagrangian, one discrete Lagrangian and one energy, so that a theorem
about `lag`, `dlag` and `energy` is one about whatever text satisfies the definitions. -/

lemma lag_unique {n : ℕ} {L : (ℕ → ℝ) → (ℕ → ℝ) → ℝ} {a1 a2 a3 : ℝ} (hL : IsLagrangian n L a1 a2 a3) :
    L = lag n a1 a2 a3 := funext fun q => funext fun v => hL q v

lemma dlag_unique {n : ℕ} {L Ld : (ℕ → ℝ) → (ℕ → ℝ) → ℝ} {a1 a2 a3 h : ℝ} (hL : IsLagrangian n L a1 a2 a3)
    (h3 : Link3 L Ld h) : Ld = dlag n a1 a2 a3 h := by
  funext q0 q1
  rw [h3, lag_unique hL]; rfl

lemma energy_unique {n : ℕ} {L J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ} {a1 a2 a3 : ℝ} (hL : IsLagrangian n L a1 a2 a3)
    (hJ : IsHamiltonian n L J) : J = energy n a1 a2 a3 := by
  funext q p
  rw [lag_unique hL] at hJ
  have hp : ∀ i < n, p i = deriv (fun x => lag n a1 a2 a3 q (Function.update p i x)) (p i) := fun i hi =>
    (hasDerivAt_v a1 a2 a3 q p hi).deriv.symm
  rw [(hJ q p p).2 hp, (hamiltonian_chain n a1 a2 a3 q p p).2 hp]

/-! ### The residual of the last iterate -/

/-- The bound of the residual after J rounds: `L^J h D(Qb, Sb)`. -/
noncomputable def resid (S : Springs) (c : ChainNums ℚ) (J : ℕ) : ℝ :=
  (c.L : ℝ) ^ J * (c.h * famD (S.a₁ : ℝ) S.a₂ S.a₃ c.Qb c.Sb)

/-- The exact map keeps the window, from the same two interval evaluations as the rounded one. -/
lemma Gs_window {S : Springs} {c : ChainNums ℚ} {d b : Bd} (hd : evalB c.bond S.D = some d)
    (hb : evalB (c.particle d) midE = some b) (e0 : 0 ≤ val b.err) (hsize : val (b.size + b.err) ≤ c.R)
    (hSb : (c.Qb : ℝ) + 2 * (c.h * c.R) ≤ c.Sb) {n : ℕ} {M h : ℝ} {q p m : ℕ → ℝ} (st : Start c n M h q p)
    (hm : ∀ i < n, |m i| ≤ c.R) {i : ℕ} (hi : i < n) : |Gs S n h q p m i| ≤ c.R := by
  have bond : ∀ b ≤ n, val d.lo ≤ famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m i) b) ∧
      famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m i) b) ≤ val d.hi := fun b hb => by
    rw [← S.hD]
    refine evalB_range (B := c.bond) (fun i z hz => ?_) S.D hd
    match i, hz with
    | 0, hz =>
      cases Option.some.inj hz
      have k := (st.r b hb).trans (le_val_up c.Qb)
      exact ⟨by rw [val_neg]; exact (abs_le.mp k).1, (abs_le.mp k).2⟩
    | 6, hz =>
      cases Option.some.inj hz
      have k := sym_holds ((st.moved hm hb).trans hSb)
      exact ⟨k.1, k.2.1⟩
  have part := evalB_range (B := c.particle d) (env := midEnv (p i) h
      (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i) (str n (fun i => q i + h * m i) i))
      (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) (str n (fun i => q i + h * m i) (i + 1)))) (fun j z hz => by
    match j, hz with
    | 1, hz => cases Option.some.inj hz; exact ⟨(sym_holds (st.p i hi)).1, (sym_holds (st.p i hi)).2.1⟩
    | 2, hz => cases Option.some.inj hz; exact ⟨(sym_holds st.h).1, (sym_holds st.h).2.1⟩
    | 7, hz => cases Option.some.inj hz; exact bond i hi.le
    | 8, hz => cases Option.some.inj hz; exact bond (i + 1) hi) midE hb
  have k := Bd.abs_le part.1 part.2
  rw [val_add] at hsize
  refine le_trans (le_of_eq (congrArg abs ?_)) (k.trans (by linarith))
  simp only [midE, mE, Expr.eval, midEnv, Gs]
  push_cast; ring

/-- What a certificate that is accepted says, in the form used below. -/
structure Facts (S : Springs) (c : ChainNums ℚ) (J : ℕ) : Prop where
  E0 : (0 : ℝ) ≤ c.E
  R0 : (0 : ℝ) ≤ c.R
  Pb0 : (0 : ℝ) ≤ c.Pb
  r0 : 0 ≤ resid S c J
  momentum : 2 * (2 * (c.E : ℝ) * (1 + 1 / 2 ^ 10)) ≤ (c.Pb : ℝ) ^ 2
  pos : (0 : ℝ) ≤ S.a₁ ∧ (0 : ℝ) ≤ S.a₂ ∧ (0 : ℝ) ≤ S.a₃
  start : ∀ {n : ℕ}, 1 ≤ n → n ≤ c.N → ∀ {h : ℝ} {q p : ℕ → ℝ}, |h| ≤ c.h →
    energy n S.a₁ S.a₂ S.a₃ q p ≤ 2 * c.E * (1 + 1 / 2 ^ 10) → Start c n √((n : ℝ) + 1) h q p
  residual : ∀ {n : ℕ} {M h : ℝ} {q p : ℕ → ℝ}, Start c n M h q p → ∀ i < n,
    |iterate S n h q p J i| ≤ c.R ∧ |iterate S n h q p J i - Gs S n h q p (iterate S n h q p J) i| ≤ resid S c J

/-- **The residual in exact arithmetic**: after J rounds at most `L^J h D(Qb, Sb)`, in the maximum norm, for every n. -/
theorem facts {S : Springs} {c : ChainNums ℚ} {J : ℕ} (hc : c.check S J = true) : Facts S c J := by
  obtain ⟨d, b, hd, hb, C⟩ := check_unfold hc
  have hst : ∀ {n : ℕ}, 1 ≤ n → n ≤ c.N → ∀ {h : ℝ} {q p : ℕ → ℝ}, |h| ≤ c.h →
      energy n S.a₁ S.a₂ S.a₃ q p ≤ 2 * c.E * (1 + 1 / 2 ^ 10) → Start c n √((n : ℝ) + 1) h q p :=
    fun {n} hn hN {h q p} hh hH => start_of_energy C hn hN hh hH
  obtain ⟨hs, hW, hS, hI, -⟩ := C
  obtain ⟨-, em0, hsize, hK, hL, -, -, hmu⟩ := hI
  obtain ⟨w1, -, w3, -, -, hPR⟩ := hW
  have hSb : (c.Qb : ℝ) + 2 * (c.h * c.R) ≤ c.Sb := by
    obtain ⟨-, -, -, -, k5, -⟩ := hS
    obtain ⟨-, ⟨-, -, -, -, -, N0⟩, ⟨-, -, s00, s10⟩, -⟩ := hs
    simp only [ChainNums.real] at k5 s00 s10 N0
    linarith [mul_nonneg s10 N0]
  have G := @Gs_sub S c hs hK hL hSb
  obtain ⟨⟨a1, a2, a3⟩, ⟨ch0, cE0, Qb0, Pb0, -, N0⟩, -, ⟨-, L0, -⟩, r00, r10⟩ := hs
  have mu0 := (mul_nonneg N0 (add_nonneg r00 (mul_nonneg r10 N0))).trans hmu
  simp only [ChainNums.real] at a1 a2 a3 ch0 cE0 Qb0 Pb0 L0 mu0 w1 w3 hPR em0
  have R0 := Pb0.trans hPR
  have Sb0 : (0 : ℝ) ≤ c.Sb := by linarith [mul_nonneg ch0 R0]
  have A0 : 0 ≤ (c.h : ℝ) * famD (S.a₁ : ℝ) S.a₂ S.a₃ c.Qb c.Sb := by
    have := a1.le
    unfold famD; positivity
  refine ⟨cE0, R0, Pb0, mul_nonneg (pow_nonneg L0 J) A0, by linarith [mul_nonneg (add_nonneg Pb0 mu0) mu0],
    ⟨a1.le, a2, a3⟩, hst, fun {n M h q p} st => ?_⟩
  have W := fun m hm i hi => @Gs_window S c d b hd hb em0 hsize hSb n M h q p m st hm i hi
  have main : ∀ j, (∀ i < n, |iterate S n h q p j i| ≤ c.R) ∧
      ∀ i < n, |iterate S n h q p j i - Gs S n h q p (iterate S n h q p j) i| ≤ resid S c j := by
    intro j
    induction j with
    | zero =>
      have w : ∀ i < n, |p i| ≤ c.R := fun i hi => (st.p i hi).trans hPR
      refine ⟨w, fun i hi => ?_⟩
      have D : ∀ b ≤ n, |famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * p i) b)|
          ≤ famD (S.a₁ : ℝ) S.a₂ S.a₃ c.Qb c.Sb := fun b hb =>
        famD_le a1.le a2 a3 le_rfl le_rfl le_rfl (st.r b hb) ((st.moved w hb).trans hSb)
      have h2 : |h / 2| ≤ c.h / 2 := by rw [abs_div, abs_two]; linarith [st.h]
      have dl := D (i + 1) hi
      rw [← abs_neg] at dl
      have e2 := abs_mul_le h2 (abs_add_le' (D i hi.le) dl)
      unfold resid
      rw [pow_zero, one_mul]
      refine le_trans (le_of_eq (congrArg abs ?_)) (e2.trans (by linarith))
      simp only [iterate, Function.iterate_zero, id, Gs]; ring
    | succ j ih =>
      obtain ⟨w, res⟩ := ih
      have e : iterate S n h q p (j + 1) = Gs S n h q p (iterate S n h q p j) := by
        simp only [iterate, Function.iterate_succ_apply']
      have w' : ∀ i < n, |iterate S n h q p (j + 1) i| ≤ c.R := fun i hi => by rw [e]; exact W _ w i hi
      refine ⟨w', fun i hi => ?_⟩
      have g := G st w w' (fun i hi => by rw [e]; exact res i hi) hi
      rw [← e] at g
      refine g.trans (le_of_eq ?_)
      unfold resid
      rw [pow_succ']; ring
  exact fun i hi => ⟨(main J).1 i hi, (main J).2 i hi⟩

/-! ### Link 4 -/

/-- **Link 4 for the chain**, for all 1 <= n <= N, every step size 0 < |h| <= h_c, up to the energy 2 E (1 + 2^-10). -/
theorem link4_chain {S : Springs} (hP : ∀ env, S.D.physOK env) {c : ChainNums ℚ} {J : ℕ} (hc : c.check S J = true)
    {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N) {h : ℝ} (h0 : h ≠ 0) (hh : |h| ≤ c.h) :
    Link4 n (chainProg n S.D J) (dlag n S.a₁ S.a₂ S.a₃ h) (energy n S.a₁ S.a₂ S.a₃) (defect n S.a₁ S.a₂ S.a₃ h) h
      (2 * c.E * (1 + 1 / 2 ^ 10)) (resid S c J) := by
  intro env he hH
  refine ⟨execOK_chainProg n J hP env, fun i hi => ?_⟩
  have F := facts hc
  have R := F.residual (F.start hn hN hh hH)
  obtain ⟨xq, xp, -⟩ := exec_chainProg hn S J env
  rw [he] at xq xp
  set q' := exec (chainProg n S.D J) env
  have D1 := hasDerivAt_D1 (n := n) S.a₁ S.a₂ S.a₃ h0 env q' hi
  have D2 := hasDerivAt_D2 (n := n) S.a₁ S.a₂ S.a₃ h0 env q' hi
  refine ⟨D1.differentiableAt, D2.differentiableAt,
    iterate S n h env (mom n env) J i - Gs S n h env (mom n env) (iterate S n h env (mom n env) J) i, ?_, ?_, (R i hi).2⟩
  all_goals
    first | rw [D1.deriv] | rw [D2.deriv, xp i hi]
    have v : (q' i - env i) / h = iterate S n h env (mom n env) J i := by rw [xq i hi]; field_simp; ring
    have s : ∀ b ≤ n, str n q' b = str n (fun i => env i + h * iterate S n h env (mom n env) J i) b :=
      fun b hb => str_congr xq hb
    rw [v]
    unfold defect Gs
    rw [s i hi.le, s (i + 1) hi]
    unfold mom
    ring

/-- Link 4 leaves no freedom in p': it is `D2 - D1 - p` exactly, whatever the defect and the bound on rho. -/
theorem link4_momentum {n : ℕ} {P : Prog} {Ld J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ} {df : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ} {h B r : ℝ}
    (l : Link4 n P Ld J df h B r) {env : ℕ → ℝ} (he : env (2 * n) = h) (hH : J env (mom n env) ≤ B) {i : ℕ} (hi : i < n) :
    exec P env (n + i) = deriv (fun x => Ld env (Function.update (exec P env) i x)) (exec P env i)
      - deriv (fun x => Ld (Function.update env i x) (exec P env)) (env i) - env (n + i) := by
  obtain ⟨-, k⟩ := l env he hH
  obtain ⟨-, -, rho, e1, e2, -⟩ := k i hi
  linarith

/-- So a program with the same positions and another momentum fails link 4 for every defect and every bound on rho: the
residual in the two halves has to be the same number. -/
theorem link4_one_rho {n : ℕ} {P P' : Prog} {Ld J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ} {df df' : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ}
    {h B r r' : ℝ} (l : Link4 n P Ld J df h B r) {env : ℕ → ℝ} (he : env (2 * n) = h) (hH : J env (mom n env) ≤ B)
    (hq : ∀ q, (∀ x, Ld env (Function.update (exec P' env) q x) = Ld env (Function.update (exec P env) q x)) ∧
      (∀ x, Ld (Function.update env q x) (exec P' env) = Ld (Function.update env q x) (exec P env)) ∧
      (q < n → exec P' env q = exec P env q))
    {i : ℕ} (hi : i < n) (hp : exec P' env (n + i) ≠ exec P env (n + i)) : ¬Link4 n P' Ld J df' h B r' := by
  intro l'
  apply hp
  rw [link4_momentum l' he hH hi, link4_momentum l he hH hi, (hq i).2.2 hi]
  simp only [(hq i).1, (hq i).2.1]

/-! ### Link 5 -/

/-- The energy change of one step in exact arithmetic: at most `2 (Pb + sqrt(n) r) sqrt(n) r`, r the residual. -/
noncomputable def drift (S : Springs) (c : ChainNums ℚ) (J n : ℕ) : ℝ :=
  2 * ((c.Pb + √n * resid S c J) * (√n * resid S c J))

theorem energy_exact {S : Springs} {c : ChainNums ℚ} {J : ℕ} (hc : c.check S J = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    {env : ℕ → ℝ} (hh : |env (2 * n)| ≤ c.h) (hH : S.H n env ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    |S.H n (exec (chainProg n S.D J) env) - S.H n env| ≤ drift S c J n := by
  have F := facts hc
  have R := F.residual (F.start hn hN (q := env) (p := mom n env) hh hH)
  obtain ⟨xq, xp, -⟩ := exec_chainProg hn S J env
  set h := env (2 * n)
  set r := resid S c J
  set m : Fin n → ℝ := fun i => iterate S n h env (mom n env) J i with hm
  set q : Fin n → ℝ := fun i => env i
  set p : Fin n → ℝ := fun i => env (n + i)
  have t0 : 0 ≤ √n * r := mul_nonneg (Real.sqrt_nonneg _) F.r0
  have e : S.H n (exec (chainProg n S.D J) env) = chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (q + h • m) (2 • m - p) := by
    unfold Springs.H
    congr 1
    · funext i; exact xq i i.2
    · funext i
      rw [xp i i.2]
      change _ = (2 : ℕ) • m i - p i
      rw [nsmul_eq_mul]; rfl
  have k := chainH_step_le (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) h q p m
  have hr : nn (fun i => m i - chainG (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (chainB n).transpose h q p m i) ≤ √n * r := by
    have := nn_le_max (x := fun i => m i
        - chainG (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (chainB n).transpose h q p m i) F.r0 fun i : Fin n => by
      beta_reduce
      rw [show m i - chainG (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (chainB n).transpose h q p m i
        = iterate S n h env (mom n env) J i - Gs S n h env (mom n env) (iterate S n h env (mom n env) J) i from
          congrArg _ (chainG_Gs S n h env (mom n env) (iterate S n h env (mom n env) J) i)]
      exact (R i i.2).2
    simpa only [Fintype.card_fin] using this
  have k' : |chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (q + h • m) (2 • m - p)
      - chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) q p| ≤ 2 * (nn m * (√n * r)) :=
    k.trans (mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hr (nn_nonneg m)) (by norm_num))
  obtain ⟨a1, a2, a3⟩ := F.pos
  have hp := (chainH_parts a1 a2 a3 (le_refl (chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) q p))).1
  have hp' := (chainH_parts a1 a2 a3
    (le_refl (chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (q + h • m) (2 • m - p)))).1
  have hm' : nn m ≤ c.Pb + √n * r := by
    refine momentum_mean F.Pb0 t0 (le_trans ?_ F.momentum) hp (hp'.trans ?_)
    · exact mul_le_mul_of_nonneg_left hH (by norm_num)
    · linarith [(abs_le.mp k').2]
  rw [e]
  refine k'.trans ?_
  unfold drift
  exact mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right hm' t0) (by norm_num)

/-- **Link 5 for the chain**, for all 1 <= n <= N: M steps with M d(n) <= 2 E / 2^10. -/
theorem link5_chain {S : Springs} (hP : ∀ env, S.D.physOK env) {c : ChainNums ℚ} {J : ℕ} (hc : c.check S J = true)
    {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N) {h : ℝ} (hh : |h| ≤ c.h) {M : ℕ} (hM : M * drift S c J n ≤ 2 * c.E / 2 ^ 10) :
    Link5 n (chainProg n S.D J) (energy n S.a₁ S.a₂ S.a₃) h c.E (2 * c.E * (1 + 1 / 2 ^ 10)) (drift S c J n) M := by
  refine ⟨fun env _ _ => execOK_chainProg n J hP env, fun z hz h0 hH => ?_⟩
  have F := facts hc
  have t0 : 0 ≤ √(n : ℝ) * resid S c J := mul_nonneg (Real.sqrt_nonneg _) F.r0
  have d0 : 0 ≤ drift S c J n := mul_nonneg (by norm_num) (mul_nonneg (add_nonneg F.Pb0 t0) t0)
  change S.H n (z 0) ≤ _ at hH
  suffices key : ∀ k ≤ M, z k (2 * n) = h ∧ |S.H n (z k) - S.H n (z 0)| ≤ k * drift S c J n from fun k hk => (key k hk).2
  intro k
  induction k with
  | zero => exact fun _ => ⟨h0, by simp⟩
  | succ k ih =>
    intro hk
    obtain ⟨e, a⟩ := ih (by omega)
    have le1 : (k : ℝ) * drift S c J n ≤ M * drift S c J n :=
      mul_le_mul_of_nonneg_right (by exact_mod_cast (by omega : k ≤ M)) d0
    have s := energy_exact hc hn hN (env := z k) (by rwa [e]) (by linarith [(abs_le.mp a).2])
    rw [← hz k] at s
    refine ⟨by rw [hz k, (exec_chainProg hn S J (z k)).2.2, e], ?_⟩
    refine (abs_sub_le _ (S.H n (z k)) _).trans ((add_le_add s a).trans (le_of_eq ?_))
    push_cast; ring

/-! ### Link 6 -/

/-- **Link 6 for the chain**, for all 1 <= n <= N: M steps with M c(n) u <= 2^-10. From `chain_steps`. -/
theorem link6_chain {S : Springs} (hR : S.D.Roundable) {c : ChainNums ℚ} {J : ℕ} (hc : c.check S J = true)
    (E0 : (0 : ℝ) < c.E) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N) {h : ℝ} (hh : |h| ≤ c.h) {M : ℕ}
    (hM : M * (c.cn n * u) ≤ 1 / 2 ^ 10) :
    Link6 n (chainProg n S.D J) (energy n S.a₁ S.a₂ S.a₃) h c.E (c.cn n * u * c.E) M := by
  refine ⟨fun z tr k hk h0 hH run => ?_, fun env => chain_run_exists hR n J env⟩
  by_cases hk0 : k = 0
  · subst hk0
    exact ⟨fun j hj => by obtain rfl := Nat.le_zero.mp hj; simp, fun j hj => absurd hj (Nat.not_lt_zero j)⟩
  have pos : 0 ≤ c.cn n * u := by
    obtain ⟨-, s, -⟩ := chain_step S hc hn hN (run 0 (by omega)) (by rwa [h0])
      (hH.trans (by linarith))
    exact nonneg_of_mul_nonneg_left ((abs_nonneg _).trans s) E0
  have hk' : (k : ℝ) * (c.cn n * u) ≤ 1 / 2 ^ 10 :=
    (mul_le_mul_of_nonneg_right (by exact_mod_cast hk) pos).trans hM
  exact chain_steps S hc hn hN hk' run (by rwa [h0]) hH

/-! ### The three together, for any texts that satisfy the definitions -/

/-- **Links 4, 5 and 6 from one accepted certificate**, for one n with 1 <= n <= N. L is any function that is the
Lagrangian of the chain, Ld any function that link 3 accepts, H any function that is the energy of L. `r`, `d` and `e`
are numbers that the bounds do not exceed. -/
theorem links_of_check {S : Springs} (hP : ∀ env, S.D.physOK env) (hR : S.D.Roundable) {c : ChainNums ℚ} {J : ℕ}
    (hc : c.check S J = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N) {a1 a2 a3 h E r d e : ℝ}
    (e1 : (S.a₁ : ℝ) = a1) (e2 : (S.a₂ : ℝ) = a2) (e3 : (S.a₃ : ℝ) = a3) (h0 : h ≠ 0) (hh : |h| ≤ c.h)
    (eE : (c.E : ℝ) = E) (E0 : 0 < E) (hr : resid S c J ≤ r) (hd : drift S c J n ≤ d) (he : c.cn n * u * E = e)
    {L Ld H : (ℕ → ℝ) → (ℕ → ℝ) → ℝ} (hL : IsLagrangian n L a1 a2 a3) (h3 : Link3 L Ld h) (hH : IsHamiltonian n L H) :
    Link4 n (chainProg n S.D J) Ld H (defect n a1 a2 a3 h) h (2 * E * (1 + 1 / 2 ^ 10)) r ∧
    (∀ M : ℕ, M * d ≤ 2 * E / 2 ^ 10 → Link5 n (chainProg n S.D J) H h E (2 * E * (1 + 1 / 2 ^ 10)) d M) ∧
    ∀ M : ℕ, M * e ≤ E / 2 ^ 10 → Link6 n (chainProg n S.D J) H h E e M := by
  rw [energy_unique hL hH, dlag_unique hL h3]
  subst e1 e2 e3 eE he
  refine ⟨fun env he hB => ?_, fun M hM => ?_, fun M hM => link6_chain hR hc E0 hn hN hh ?_⟩
  · obtain ⟨ok, k⟩ := link4_chain hP hc hn hN h0 hh env he hB
    refine ⟨ok, fun i hi => ?_⟩
    obtain ⟨d1, d2, rho, k1, k2, k3⟩ := k i hi
    exact ⟨d1, d2, rho, k1, k2, k3.trans hr⟩
  · obtain ⟨ok, k⟩ := link5_chain hP hc hn hN hh ((mul_le_mul_of_nonneg_left hd (Nat.cast_nonneg M)).trans hM)
    exact ⟨ok, fun z hz z0 hz0 j hj =>
      (k z hz z0 hz0 j hj).trans (mul_le_mul_of_nonneg_left hd (Nat.cast_nonneg j))⟩
  · refine le_of_mul_le_mul_right (?_ : _ * (c.E : ℝ) ≤ _ * (c.E : ℝ)) E0
    calc _ = (M : ℝ) * (c.cn n * u * c.E) := by ring
      _ ≤ _ := hM
      _ = _ := by ring

end PhysVerify.LagrangianToCode.StepBound.Links
