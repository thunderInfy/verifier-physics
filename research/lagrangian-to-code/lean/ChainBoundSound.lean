/-
One rounded round of the chain's iteration against the exact discrete-gradient map, for any number of particles.

The evaluator's result for one bond holds for every bond, and its result for one particle for every particle. The inner
subtractions of r and s are outside the evaluator; they are bounded here from `IsNearest`.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

/-- Bond `b` of the chain at the places `x`, exactly: `x_b - x_(b-1)`, with walls at zero. -/
noncomputable def str (n : ℕ) (x : ℕ → ℝ) (b : ℕ) : ℝ := (if b < n then x b else 0) - if 0 < b then x (b - 1) else 0

lemma chainB_str (n : ℕ) (x : ℕ → ℝ) (b : Fin (n + 1)) : (chainB n *ᵥ fun i : Fin n => x i) b = str n x b :=
  chainB_mulVec x b

lemma nearest_err {x y : ℝ} (h : IsNearest x y) : |y - x| ≤ 1 / 2 ^ 53 * |x| + 1 / 2 ^ 200 := by
  refine h.abs_sub_le.trans (add_le_add (le_of_eq ?_) ?_)
  · rw [show (2 : ℝ) ^ (-53 : ℤ) = 1 / 2 ^ 53 by norm_num [zpow_neg]]
  · rw [show (1 : ℝ) / 2 ^ 200 = 2 ^ (-200 : ℤ) by rw [zpow_neg, one_div]; norm_cast]
    exact zpow_le_zpow_right₀ (by norm_num) (by norm_num)

/-- **`Stretch` against the matrix.** Rounded bond lengths of places known within `e`. -/
lemma stretch_sound {n : ℕ} (hn : 1 ≤ n) {x x' r : ℕ → ℝ} {t : ℕ → List Check} {e s : ℝ} (hr : Stretch n x r t)
    (he : ∀ i < n, |x i - x' i| ≤ e) (hs : ∀ b ≤ n, |str n x' b| ≤ s) (big : s + 2 * e ≤ 10 ^ 9) :
    ∀ b ≤ n, |r b - str n x' b| ≤ 2 * (1 + 1 / 2 ^ 53) * e + 1 / 2 ^ 53 * s + 1 / 2 ^ 200 ∧ AllOk (t b) := by
  intro b hb
  have he0 : 0 ≤ e := (abs_nonneg _).trans (he 0 (by omega))
  have hs0 : 0 ≤ s := (abs_nonneg _).trans (hs 0 (by omega))
  have slack : e ≤ 2 * (1 + 1 / 2 ^ 53) * e + 1 / 2 ^ 53 * s + 1 / 2 ^ 200 := by
    have : (0 : ℝ) ≤ 1 / 2 ^ 200 := by positivity
    linarith
  rcases Nat.eq_zero_or_pos b with rfl | h0
  · rw [hr.left.1, hr.left.2]
    refine ⟨?_, allOk_nil⟩
    simpa [str, show 0 < n by omega] using (he 0 (by omega)).trans slack
  rcases hb.lt_or_eq with h | rfl
  · obtain ⟨near, ht⟩ := hr.inner b h0 h
    have k := hs b hb
    have e1 := he b h
    have e2 := he (b - 1) (by omega)
    simp only [str, h, h0, if_true] at k ⊢
    have w : |x b - x (b - 1)| ≤ s + 2 * e := by
      rw [abs_le] at *; constructor <;> linarith [k.1, k.2, e1.1, e1.2, e2.1, e2.2]
    have k' := nearest_err near
    refine ⟨?_, by rw [ht]; exact allOk_fits (noOverflow_of_le (w.trans big))⟩
    have k2 : |r b - (x b - x (b - 1))| ≤ 1 / 2 ^ 53 * (s + 2 * e) + 1 / 2 ^ 200 := by linarith
    rw [abs_le] at k2 e1 e2 ⊢
    constructor <;> linarith [k2.1, k2.2, e1.1, e1.2, e2.1, e2.2]
  · rw [hr.right.1, hr.right.2]
    refine ⟨?_, allOk_nil⟩
    have := (he (b - 1) (by omega)).trans slack
    simp only [str, lt_irrefl, if_false, h0, if_true]
    rwa [show -x (b - 1) - (0 - x' (b - 1)) = -(x (b - 1) - x' (b - 1)) by ring, abs_neg]

/-- A rounded place `q + h m`. -/
lemma place_sound {q h m y Y X : ℝ} {t : List Check} (hy : REval (placeEnv q h m) yE y t) (hq : |q| ≤ Y)
    (hx : |h * m| ≤ X) (big : Y + X + 1 ≤ 10 ^ 9) :
    |y - (q + h * m)| ≤ 1 / 2 ^ 53 * |q| + (1 / 2 ^ 53 * (2 * X + 1 / 2 ^ 53 * X) + 3 * (1 / 2 ^ 200)) ∧ AllOk t := by
  obtain ⟨x₁, t₁, z, t₂, ⟨e₁, rfl⟩, ⟨x₂, t₃, x₃, t₄, ⟨e₂, rfl⟩, ⟨e₃, rfl⟩, hz, rfl⟩, hn, rfl⟩ := hy
  rw [e₂, e₃] at hz ⊢
  rw [e₁] at hn ⊢
  have hY : 0 ≤ Y := (abs_nonneg _).trans hq
  change IsNearest (h * m) z at hz
  change IsNearest (q + z) y at hn
  have hX : 0 ≤ X := (abs_nonneg _).trans hx
  have k1 := nearest_err hz
  have k2 := nearest_err hn
  have z1 : |z - h * m| ≤ 1 / 2 ^ 53 * X + 1 / 2 ^ 200 := by linarith
  have w : |q + z| ≤ |q| + (X + 1 / 2 ^ 53 * X + 1 / 2 ^ 200) := by
    have := abs_add_le q z
    have : |z| ≤ |z - h * m| + |h * m| := by simpa using abs_add_le (z - h * m) (h * m)
    linarith
  have o1 : NoOverflow (h * m) := noOverflow_of_le (by linarith)
  have o2 : NoOverflow (q + z) := noOverflow_of_le (by
    refine w.trans ?_
    have : (1 : ℝ) / 2 ^ 200 ≤ 1 / 2 := by norm_num
    have : 1 / 2 ^ 53 * X ≤ 1 / 2 := by linarith
    linarith)
  refine ⟨?_, allOk_op allOk_nil (allOk_op allOk_nil allOk_nil o1) o2⟩
  have : |y - (q + h * m)| ≤ |y - (q + z)| + |z - h * m| := by
    have := abs_add_le (y - (q + z)) (z - h * m)
    rwa [show y - (q + z) + (z - h * m) = y - (q + h * m) by ring] at this
  have t0 : (0 : ℝ) ≤ 1 / 2 ^ 200 := by positivity
  linarith

/-- The exact map of the iteration for particle `i`, written with bond numbers. -/
noncomputable def Gs (S : Springs) (n : ℕ) (h : ℝ) (q p m : ℕ → ℝ) (i : ℕ) : ℝ :=
  p i - h / 2 * (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i) (str n (fun i => q i + h * m i) i)
    - famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) (str n (fun i => q i + h * m i) (i + 1)))

lemma chainG_Gs (S : Springs) (n : ℕ) (h : ℝ) (q p m : ℕ → ℝ) (i : Fin n) :
    chainG (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (chainB n)ᵀ h (fun i : Fin n => q i) (fun i : Fin n => p i)
      (fun i : Fin n => m i) i = Gs S n h q p m i := by
  have e : ∀ b : Fin (n + 1), (chainB n *ᵥ ((fun i : Fin n => q i) + h • fun i : Fin n => m i)) b
      = str n (fun i => q i + h * m i) b := fun b => chainB_str n (fun i => q i + h * m i) b
  unfold chainG Gs
  simp only [e, chainB_str n q]
  rw [chainB_transpose (fun b => famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m i) b)) i]

/-- What holds at the start of a step: the windows, the energy of a particle with its two bonds, and the sizes of the
positions, which grow with n. `M` is sqrt(n + 1). -/
structure Start (S : Springs) (c : ChainNums ℚ) (n : ℕ) (M h : ℝ) (q p : ℕ → ℝ) : Prop where
  n1 : 1 ≤ n
  M0 : 0 ≤ M
  MN : M ≤ c.rootN
  h : |h| ≤ c.h
  e : ∀ i < n, p i ^ 2 / 2 + famV (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i) + famV (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) ≤ c.Hb
  p : ∀ i < n, |p i| ≤ c.Pb
  r : ∀ b ≤ n, |str n q b| ≤ c.Qb
  q : ∀ i < n, 1 / 2 ^ 53 * |q i| ≤ c.ys * M ∧ |q i| ≤ c.rho * c.rootN

lemma str_abs {n : ℕ} {x : ℕ → ℝ} {e : ℝ} (e0 : 0 ≤ e) (he : ∀ i < n, |x i| ≤ e) {b : ℕ} (hb : b ≤ n) :
    |str n x b| ≤ 2 * e := by
  unfold str
  have h1 : |if b < n then x b else 0| ≤ e := by
    split_ifs with h
    · exact he b h
    · simpa using e0
  have h2 : |if 0 < b then x (b - 1) else 0| ≤ e := by
    split_ifs with h
    · exact he _ (by omega)
    · simpa using e0
  rw [abs_le] at *
  constructor <;> linarith [h1.1, h1.2, h2.1, h2.2]

lemma str_add (n : ℕ) (x y : ℕ → ℝ) (b : ℕ) : str n (fun i => x i + y i) b = str n x b + str n y b := by
  unfold str; split_ifs <;> ring

/-- The bond lengths after a step with an iterate in the window. -/
lemma Start.moved_from {S : Springs} {c : ChainNums ℚ} {n : ℕ} {M h : ℝ} {q p m : ℕ → ℝ} (st : Start S c n M h q p)
    (hm : ∀ i < n, |m i| ≤ c.R) {b : ℕ} (hb : b ≤ n) :
    |str n (fun i => q i + h * m i) b| ≤ |str n q b| + 2 * (c.h * c.R) := by
  have k : ∀ i < n, |h * m i| ≤ c.h * c.R := fun i hi => abs_mul_le st.h (hm i hi)
  rw [str_add n q (fun i => h * m i)]
  exact abs_add_le' le_rfl (str_abs ((abs_nonneg _).trans (k 0 st.n1)) k hb)

lemma Start.moved {S : Springs} {c : ChainNums ℚ} {n : ℕ} {M h : ℝ} {q p m : ℕ → ℝ} (st : Start S c n M h q p)
    (hm : ∀ i < n, |m i| ≤ c.R) {b : ℕ} (hb : b ≤ n) :
    |str n (fun i => q i + h * m i) b| ≤ c.Qb + 2 * (c.h * c.R) :=
  (st.moved_from hm hb).trans (by linarith [st.r b hb])

/-- The error of a rounded place, `yc + ys sqrt(n + 1)`. -/
lemma Start.place {S : Springs} {c : ChainNums ℚ} {n : ℕ} {M h : ℝ} {q p : ℕ → ℝ} (st : Start S c n M h q p)
    (hS : c.real.Stretches) {i : ℕ} (hi : i < n) {m y : ℝ} {t : List Check} (hm : |m| ≤ c.R)
    (hy : REval (placeEnv (q i) h m) yE y t) : |y - (q i + h * m)| ≤ c.yc + c.ys * M ∧ AllOk t := by
  obtain ⟨-, k1, -, -, -, big, -⟩ := hS
  obtain ⟨a, o⟩ := place_sound hy (st.q i hi).2 (abs_mul_le st.h hm) big
  refine ⟨a.trans ?_, o⟩
  have := (st.q i hi).1
  simp only [ChainNums.real] at k1
  linarith

/-- The slope bound of one bond, from its energy. -/
noncomputable def slopeAt (S : Springs) (c : ChainNums ℚ) (n : ℕ) (q : ℕ → ℝ) (b : ℕ) : ℝ :=
  c.slope * famV (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) + c.W2

/-- D(r, .) at one bond, and the two bonds of a particle together. -/
lemma Start.slopes {S : Springs} {c : ChainNums ℚ} {n : ℕ} {M h : ℝ} {q p : ℕ → ℝ} (st : Start S c n M h q p)
    (hs : c.real.Signs S.a₁ S.a₂ S.a₃) (hK : c.real.Slopes S.a₁ S.a₂ S.a₃) :
    (∀ b ≤ n, ∀ s s' : ℝ, |s| ≤ |str n q b| + (c.Sb - c.Qb) → |s'| ≤ |str n q b| + (c.Sb - c.Qb) →
      |famK (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) s s'| ≤ slopeAt S c n q b) ∧
      ∀ i < n, slopeAt S c n q (i + 1) + slopeAt S c n q i ≤ 2 * c.K := by
  obtain ⟨⟨a1, a2, a3⟩, -⟩ := hs
  obtain ⟨n0, c1, cell, fit⟩ := hK
  simp only [ChainNums.real] at n0 c1 cell fit
  refine ⟨fun b hb s s' h1 h2 => slope_shared a1.le a2 a3 n0 c1 cell (st.r b hb) h1 h2, fun i hi => ?_⟩
  have e := st.e i hi
  have k := mul_le_mul_of_nonneg_left (show famV (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i)
    + famV (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) ≤ c.Hb by linarith [sq_nonneg (p i)]) n0
  unfold slopeAt
  linarith

/-- **One round.** From one evaluation for a bond and one for a particle: for every n, each rounded iterate is within
`em + h K (s0 + s1 sqrt(n + 1))` of the exact map, it stays in the window, and nothing overflows. -/
theorem round_sound {S : Springs} {c : ChainNums ℚ} {d b : Bd} (hd : evalB c.bond S.D = some d)
    (hb : evalB (c.particle d) midE = some b) (hs : c.real.Signs S.a₁ S.a₂ S.a₃) (hS : c.real.Stretches)
    (hW : c.real.Shared S.a₁ S.a₂ S.a₃ (val b.err)) (hK : c.real.Slopes S.a₁ S.a₂ S.a₃)
    {n : ℕ} {M h : ℝ} {q p r m m' : ℕ → ℝ} {v : RoundData} {tr : ℕ → List Check} (st : Start S c n M h q p)
    (hr : Stretch n q r tr) (hm : ∀ i < n, |m i| ≤ c.R) (rd : Round n S.D h q p r m m' v) :
    (∀ i < n, |m' i - Gs S n h q p m i| ≤ val b.err + c.h * c.K * (c.s0 + c.s1 * M)) ∧ (∀ i < n, |m' i| ≤ c.R) ∧
      v.Ok n ∧ ∀ b ≤ n, AllOk (tr b) := by
  obtain ⟨slope, two⟩ := st.slopes hs hK
  obtain ⟨⟨a1, a2, a3⟩, ⟨ch0, -, Qb0, -⟩, ⟨ys0, yc0, s00, s10⟩, ⟨K0, -⟩, -⟩ := hs
  have place := fun i hi => st.place hS hi (hm i hi) (rd.y i hi)
  obtain ⟨-, -, k3, k4, k5, -, k7, -⟩ := hS
  simp only [ChainNums.real] at a1 a2 a3 ch0 Qb0 ys0 yc0 s00 s10 K0 k3 k4 k5 k7
  have M0 := st.M0
  have R0 : (0 : ℝ) ≤ c.R := (abs_nonneg _).trans (hm 0 st.n1)
  have hR0 : (0 : ℝ) ≤ c.h * c.R := mul_nonneg ch0 R0
  have t0 : (0 : ℝ) ≤ 1 / 2 ^ 200 := by positivity
  have k4M := mul_le_mul_of_nonneg_right k4 M0
  have s1M := mul_le_mul_of_nonneg_left st.MN s10
  have ysM := mul_nonneg ys0 M0
  have s1M0 := mul_nonneg s10 M0
  -- the bond lengths
  have rs := stretch_sound st.n1 hr (x' := q) (e := 0) (fun i _ => by simp) st.r (by linarith)
  have ss := stretch_sound st.n1 rd.s (fun i hi => (place i hi).1) (fun b hb => st.moved hm hb) (by linarith)
  have serr : ∀ b ≤ n, |v.s b - str n (fun i => q i + h * m i) b| ≤ c.s0 + c.s1 * M := fun b hb => by
    refine (ss b hb).1.trans ?_; linarith
  have shat : ∀ b ≤ n, |str n (fun i => q i + h * m i) b| ≤ |str n q b| + (c.Sb - c.Qb) := fun b hb =>
    (st.moved_from hm hb).trans (by linarith)
  have srel : ∀ b ≤ n, |v.s b| ≤ |str n q b| + (c.Sb - c.Qb) := fun b hb => by
    have := abs_add_le' (st.moved_from hm hb) (serr b hb)
    rw [add_sub_cancel] at this
    linarith
  have sb : ∀ b ≤ n, |v.s b| ≤ c.Sb := fun b hb => by
    have := abs_add_le' (st.moved hm hb) (serr b hb)
    rw [add_sub_cancel] at this
    linarith
  -- one bond
  have bond : ∀ b ≤ n, d.Holds (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (v.s b)) (v.d b) ∧ AllOk (v.td b) := fun b hb => by
    rw [← S.hD]
    refine evalB_sound (B := c.bond) (env' := springEnv (r b) (v.s b)) ?_ S.D hd (rd.d b hb)
    intro i z hz
    match i, hz with
    | 0, hz =>
      cases Option.some.inj hz
      have k := (st.r b hb).trans (le_val_up c.Qb)
      refine ⟨by rw [val_neg]; exact (abs_le.mp k).1, (abs_le.mp k).2, (rs b hb).1.trans (le_trans ?_ (le_val_up _))⟩
      push_cast; linarith
    | 6, hz => cases Option.some.inj hz; exact sym_holds (sb b hb)
  -- one particle
  have part : ∀ i < n, b.Holds (p i - h / 2 * (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i) (v.s i)
      - famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) (v.s (i + 1)))) (m' i) ∧ AllOk (v.tm i) := fun i hi => by
    have w : Within (c.particle d) (midEnv (p i) h (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i) (v.s i))
        (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) (v.s (i + 1)))) (midEnv (p i) h (v.d i) (v.d (i + 1))) := by
      intro j z hz
      match j, hz with
      | 1, hz => cases Option.some.inj hz; exact sym_holds (st.p i hi)
      | 2, hz => cases Option.some.inj hz; exact sym_holds st.h
      | 7, hz => cases Option.some.inj hz; exact (bond i hi.le).1
      | 8, hz => cases Option.some.inj hz; exact (bond (i + 1) hi).1
    have := evalB_sound w midE hb (rd.m i hi)
    refine ⟨?_, this.2⟩
    convert this.1 using 1
    simp only [midE, mE, Expr.eval, midEnv]
    push_cast; ring
  refine ⟨fun i hi => ?_, fun i hi => ?_, ⟨fun i hi => (place i hi).2, fun b hb => (ss b hb).2, fun b hb => (bond b hb).2,
    fun i hi => (part i hi).2⟩, fun b hb => (rs b hb).2⟩
  · have dd : ∀ b ≤ n, |famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (v.s b)
        - famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (str n (fun i => q i + h * m i) b)|
        ≤ slopeAt S c n q b * (c.s0 + c.s1 * M) :=
      fun b hb => by
        rw [famD_sub]
        exact abs_mul_le (slope b hb _ _ (srel b hb) (shat b hb)) (serr b hb)
    have e1 := (part i hi).1.2.2
    have h2 : |h / 2| ≤ c.h / 2 := by rw [abs_div, abs_two]; linarith [st.h]
    have dl := dd i hi.le
    rw [← abs_neg] at dl
    have e2 := abs_mul_le h2 (abs_add_le' (dd (i + 1) hi) dl)
    have sum := mul_le_mul_of_nonneg_left (two i hi)
      (show 0 ≤ (c.h : ℝ) / 2 * (c.s0 + c.s1 * M) from mul_nonneg (by linarith) (by linarith))
    refine le_trans (le_of_eq (congrArg abs ?_)) ((abs_add_le' e1 e2).trans ?_)
    · unfold Gs; ring
    · linarith
  · obtain ⟨l0, c1, cell, fit⟩ := hW
    simp only [ChainNums.real] at l0 c1 cell fit
    have one : ∀ b ≤ n, (c.h : ℝ) / 2 * |famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) (v.s b)|
        ≤ famV (S.a₁ : ℝ) S.a₂ S.a₃ (str n q b) / c.lam + c.W := fun b hb => by
      exact bond_shared a1.le a2 a3 ch0 l0 c1 cell (st.r b hb) (srel b hb)
    have share := particle_shared l0 (st.e i hi) (one i hi.le) (one (i + 1) hi)
    have h2 : |h / 2| ≤ c.h / 2 := by rw [abs_div, abs_two]; linarith [st.h]
    have force := abs_mul_le h2 (abs_sub (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q i) (v.s i))
      (famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n q (i + 1)) (v.s (i + 1))))
    have := abs_add_le' ((abs_sub (p i) _).trans (add_le_add_right force _)) (part i hi).1.2.2
    rw [add_sub_cancel] at this
    linarith

end PhysVerify.LagrangianToCode.StepBound
