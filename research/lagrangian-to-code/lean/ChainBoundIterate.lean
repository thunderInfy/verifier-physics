/-
All rounds of the chain's iteration: every iterate stays in the window, and the residual of the last one, in the maximum
norm, is at most `res0 + res1 sqrt(n + 1)`.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

lemma str_sub (n : ℕ) (x y : ℕ → ℝ) (b : ℕ) : str n x b - str n y b = str n (fun i => x i - y i) b := by
  unfold str; split_ifs <;> ring

/-- **The contraction**, in the maximum norm, with the factor `L >= 2 h^2 K`. -/
lemma Gs_sub {S : Springs} {c : ChainNums ℚ} (hs : c.real.Signs S.a₁ S.a₂ S.a₃)
    (hK : c.real.Slopes S.a₁ S.a₂ S.a₃) (hL : 2 * (c.h : ℝ) ^ 2 * c.K ≤ c.L)
    (hSb : (c.Qb : ℝ) + 2 * (c.h * c.R) ≤ c.Sb) {n : ℕ} {M h δ : ℝ} {q p m m' : ℕ → ℝ} (st : Start S c n M h q p)
    (hm : ∀ i < n, |m i| ≤ c.R) (hm' : ∀ i < n, |m' i| ≤ c.R) (hd : ∀ i < n, |m i - m' i| ≤ δ) {i : ℕ} (hi : i < n) :
    |Gs S n h q p m i - Gs S n h q p m' i| ≤ c.L * δ := by
  obtain ⟨slope, two⟩ := st.slopes hs hK
  obtain ⟨-, ⟨ch0, -⟩, -⟩ := hs
  simp only [ChainNums.real] at ch0
  have d0 : 0 ≤ δ := (abs_nonneg _).trans (hd i hi)
  have dd : ∀ b ≤ n, |famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m i) b)
      - famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m' i) b)|
      ≤ slopeAt S c n q b * (2 * (c.h * δ)) := fun b hb => by
    rw [famD_sub]
    refine abs_mul_le (slope b hb _ _ ((st.moved_from hm hb).trans (by linarith))
      ((st.moved_from hm' hb).trans (by linarith))) ?_
    rw [str_sub]
    refine str_abs (mul_nonneg ch0 d0) (fun j hj => ?_) hb
    rw [show q j + h * m j - (q j + h * m' j) = h * (m j - m' j) by ring]
    exact abs_mul_le st.h (hd j hj)
  have h2 : |h / 2| ≤ c.h / 2 := by rw [abs_div, abs_two]; linarith [st.h]
  have dl := dd i hi.le
  rw [← abs_neg] at dl
  have e2 := abs_mul_le h2 (abs_add_le' (dd (i + 1) hi) dl)
  refine le_trans (le_of_eq (congrArg abs ?_)) (e2.trans ?_)
  · unfold Gs; ring
  · have := mul_le_mul_of_nonneg_right hL d0
    have sum := mul_le_mul_of_nonneg_left (two i hi)
      (show 0 ≤ (c.h : ℝ) / 2 * (2 * (c.h * δ)) from mul_nonneg (by linarith) (by positivity))
    linarith

/-- The value of one round is a double. -/
lemma Round.mem {n : ℕ} {D : Expr} {h : ℝ} {q p r m m' : ℕ → ℝ} {v : RoundData} (rd : Round n D h q p r m m' v) {i : ℕ}
    (hi : i < n) : m' i ∈ F64 := by
  obtain ⟨_, _, _, _, -, -, hn, -⟩ := rd.m i hi
  exact hn.1

/-- **The residual after J rounds**, for every n. -/
theorem iterates_sound {S : Springs} {c : ChainNums ℚ} {d b : Bd} {J : ℕ} (hd : evalB c.bond S.D = some d)
    (hb : evalB (c.particle d) midE = some b) (hs : c.real.Signs S.a₁ S.a₂ S.a₃) (hS : c.real.Stretches)
    (hPR : (c.Pb : ℝ) ≤ c.R) (hI : c.real.Iteration S.a₁ S.a₂ S.a₃ J (val b.err))
    {n : ℕ} {M h : ℝ} {q p r : ℕ → ℝ} {m : ℕ → ℕ → ℝ} {v : ℕ → RoundData} {tr : ℕ → List Check}
    (st : Start S c n M h q p) (hr : Stretch n q r tr) (h0 : ∀ i < n, m 0 i = p i)
    (rd : ∀ j < J, Round n S.D h q p r (m j) (m (j + 1)) (v j)) :
    (∀ i < n, |m J i| ≤ c.R ∧ m J i ∈ F64 ∧ |m J i - Gs S n h q p (m J) i| ≤ c.res0 + c.res1 * M) ∧
      (∀ j < J, (v j).Ok n) ∧ ∀ b ≤ n, AllOk (tr b) := by
  obtain ⟨J1, em0, hW, hK, hL, hr0, hr1, -⟩ := hI
  have hSb : (c.Qb : ℝ) + 2 * (c.h * c.R) ≤ c.Sb := by
    obtain ⟨-, -, -, -, k5, -⟩ := hS
    obtain ⟨-, ⟨-, -, -, -, -, N0⟩, ⟨-, -, s00, s10⟩, -⟩ := hs
    simp only [ChainNums.real] at k5 s00 s10 N0
    linarith [mul_nonneg s10 N0]
  have G := @Gs_sub S c hs hK hL hSb n M h
  have R := @round_sound S c d b hd hb hs hS hW hK n M h q p r
  obtain ⟨⟨a1, a2, a3⟩, ⟨ch0, -, Qb0, -⟩, ⟨-, -, s00, s10⟩, ⟨K0, L0, L1⟩, -⟩ := hs
  simp only [ChainNums.real] at a1 a2 a3 ch0 Qb0 s00 s10 K0 L0 L1 em0 hr0 hr1
  have M0 := st.M0
  set η : ℝ := val b.err + c.h * c.K * (c.s0 + c.s1 * M) with hη
  set A : ℝ := c.h * famD (S.a₁ : ℝ) S.a₂ S.a₃ c.Qb c.Sb with hA
  set T : ℝ := (1 + c.L) * η / (1 - c.L) with hT
  have η0 : 0 ≤ η := add_nonneg em0 (mul_nonneg (mul_nonneg ch0 K0) (add_nonneg s00 (mul_nonneg s10 M0)))
  have hT' : T * (1 - c.L) = (1 + c.L) * η := div_mul_cancel₀ _ (by linarith)
  have T0 : 0 ≤ T := div_nonneg (mul_nonneg (by linarith) η0) (by linarith)
  have main : ∀ j ≤ J, (∀ i < n, |m j i| ≤ c.R) ∧
      ∀ i < n, |m j i - Gs S n h q p (m j) i| ≤ (c.L : ℝ) ^ j * A + T := by
    intro j
    induction j with
    | zero =>
      intro _
      have w : ∀ i < n, |m 0 i| ≤ c.R := fun i hi => by rw [h0 i hi]; exact (st.p i hi).trans hPR
      refine ⟨w, fun i hi => ?_⟩
      have D : ∀ b ≤ n, |famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m 0 i) b)|
          ≤ famD (S.a₁ : ℝ) S.a₂ S.a₃ c.Qb c.Sb := fun b hb =>
        famD_le a1.le a2 a3 le_rfl le_rfl le_rfl (st.r b hb) ((st.moved w hb).trans hSb)
      have h2 : |h / 2| ≤ c.h / 2 := by rw [abs_div, abs_two]; linarith [st.h]
      have dl := D (i + 1) hi
      rw [← abs_neg] at dl
      have e2 := abs_mul_le h2 (abs_add_le' (D i hi.le) dl)
      rw [pow_zero, one_mul]
      refine le_trans (le_of_eq (congrArg abs ?_)) (e2.trans ?_)
      · unfold Gs; rw [h0 i hi]; ring
      · rw [hA]; linarith
    | succ j ih =>
      intro hj
      obtain ⟨w, res⟩ := ih (by omega)
      obtain ⟨near, w', -⟩ := R st hr w (rd j (by omega))
      refine ⟨w', fun i hi => ?_⟩
      have step : ∀ i < n, |m j i - m (j + 1) i| ≤ ((c.L : ℝ) ^ j * A + T) + η := fun i hi => by
        have k := near i hi
        rw [abs_sub_comm] at k
        have := abs_add_le' (res i hi) k
        rwa [sub_add_sub_cancel] at this
      have := abs_add_le' (near i hi) (G st w w' step hi)
      rw [sub_add_sub_cancel] at this
      refine this.trans (le_of_eq ?_)
      rw [pow_succ]
      linear_combination -hT'
  have hall : ∀ j < J, (v j).Ok n ∧ ∀ b ≤ n, AllOk (tr b) := fun j hj => (R st hr (main j hj.le).1 (rd j hj)).2.2
  refine ⟨fun i hi => ⟨(main J le_rfl).1 i hi, ?_, ((main J le_rfl).2 i hi).trans ?_⟩, fun j hj => (hall j hj).1,
    (hall 0 (by omega)).2⟩
  · have := (rd (J - 1) (by omega)).mem hi
    rwa [Nat.sub_add_cancel J1] at this
  · refine le_of_mul_le_mul_right ?_ (show (0 : ℝ) < 1 - c.L by linarith)
    have k := mul_le_mul_of_nonneg_right hr1 M0
    calc ((c.L : ℝ) ^ J * A + T) * (1 - c.L) = (1 - c.L) * (c.L ^ J * A) + (1 + c.L) * η := by rw [add_mul, hT']; ring
      _ ≤ _ := by rw [hη, hA]; linarith

end PhysVerify.LagrangianToCode.StepBound
