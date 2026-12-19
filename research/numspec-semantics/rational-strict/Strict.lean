namespace NumSpec.Edge

private def speed (p q : ℚ) : ℚ := max |p| |q|

private theorem local_formula (p q : ℚ) :
    eval p q Paper.localFlux = (p ^ 2 + q ^ 2) / 4 + speed p q * (p - q) / 2 := by
  norm_num [Paper.localFlux, Paper.rusanov, eval, speed]
  ring

-- Compare on each side of a join, using the join itself when the interval crosses it.
private theorem split_at {f : ℚ → ℚ} {x y : ℚ} (h : x ≤ y) (c : ℚ)
    (left : ∀ t, x ≤ t → t ≤ c → f x ≤ f t)
    (right : ∀ t, c ≤ t → t ≤ y → f t ≤ f y) : f x ≤ f y := by
  rcases le_total y c with hy | hy
  · exact left y h hy
  rcases le_total c x with hx | hx
  · exact right x hx h
  exact (left c hx le_rfl).trans (right c le_rfl hy)

private theorem local_mono (q : ℚ) {x y : ℚ} (h : x ≤ y) :
    eval x q Paper.localFlux ≤ eval y q Paper.localFlux := by
  have lo (t : ℚ) (ht : t ≤ -|q|) : speed t q = -t := by
    rw [speed, abs_of_nonpos (ht.trans (neg_nonpos.mpr (abs_nonneg q))),
      max_eq_left (le_neg.mpr ht)]
  have hi (t : ℚ) (ht : |q| ≤ t) : speed t q = t := by
    rw [speed, abs_of_nonneg ((abs_nonneg q).trans ht), max_eq_left ht]
  refine split_at (f := fun p => eval p q Paper.localFlux) h (-|q|) ?_ ?_
  · intro t hxt ht
    simp only [local_formula, lo x (hxt.trans ht), lo t ht]
    have hf : 0 ≤ 2 * q - x - t := by linarith [neg_abs_le q]
    linarith only [mul_nonneg (sub_nonneg.mpr hxt) hf]
  intro t ht hty
  refine split_at (f := fun p => eval p q Paper.localFlux) hty |q| ?_ ?_
  · intro s hts hs
    have mid (p : ℚ) (hp : -|q| ≤ p) (hp' : p ≤ |q|) : speed p q = |q| :=
      max_eq_right (abs_le.mpr ⟨hp, hp'⟩)
    simp only [local_formula, mid t ht (hts.trans hs), mid s (ht.trans hts) hs]
    have hf : 0 ≤ t + s + 2 * |q| := by linarith
    linarith only [mul_nonneg (sub_nonneg.mpr hts) hf]
  · intro s hs hsy
    simp only [local_formula, hi s hs, hi y (hs.trans hsy)]
    have hf : 0 ≤ 3 * (s + y) - 2 * q := by linarith [le_abs_self q, abs_nonneg q]
    linarith only [mul_nonneg (sub_nonneg.mpr hsy) hf]

private theorem local_anti (p : ℚ) {x y : ℚ} (h : x ≤ y) :
    eval p y Paper.localFlux ≤ eval p x Paper.localFlux := by
  have reflect (q : ℚ) : eval p q Paper.localFlux = eval (-q) (-p) Paper.localFlux := by
    rw [local_formula, local_formula, speed, speed, abs_neg, abs_neg, max_comm]
    ring
  rw [reflect y, reflect x]
  exact local_mono _ (neg_le_neg h)

-- The smaller speed bounds both |x| and |z| strictly below M.
private theorem speed_error {x y z M : ℚ} (h : speed x z < speed y z) (hb : speed y z ≤ M) :
    |(speed y z - speed x z) * (x - z)| < |y - x| * (2 * M) := by
  have hdiff : speed y z - speed x z ≤ |y - x| :=
    (max_sub_max_le_max |y| |z| |x| |z|).trans
      (max_le (abs_sub_abs_le_abs_sub y x) ((sub_self _).le.trans (abs_nonneg _)))
  obtain ⟨hx, hz⟩ := max_lt_iff.mp (h.trans_le hb)
  have hdist : |x - z| < 2 * M := by
    rw [two_mul]
    exact (abs_sub x z).trans_lt (add_lt_add hx hz)
  rw [abs_mul, abs_of_pos (sub_pos.mpr h)]
  exact (mul_lt_mul_of_pos_left hdist (sub_pos.mpr h)).trans_le
    (mul_le_mul_of_nonneg_right hdiff ((abs_nonneg _).trans hdist.le))

private def g (z t : ℚ) : ℚ := speed t z * (t - z)

private theorem g_increment {x y z M : ℚ} (h : x < y)
    (hx : |x| ≤ M) (hy : |y| ≤ M) (hz : |z| ≤ M) :
    g z y - g z x < 3 * M * (y - x) := by
  have hx' : speed x z ≤ M := max_le hx hz
  have hy' : speed y z ≤ M := max_le hy hz
  have hd := sub_pos.mpr h
  unfold g
  rcases lt_trichotomy (speed x z) (speed y z) with hs | hs | hs
  · have he := speed_error hs hy'
    rw [abs_of_pos hd] at he
    linarith only [(abs_lt.mp he).2, mul_le_mul_of_nonneg_right hy' hd.le]
  · have hm : 0 < M := by linarith [(abs_le.mp hx).1, (abs_le.mp hy).2]
    rw [hs]
    linarith only [mul_le_mul_of_nonneg_right hy' hd.le, mul_pos hm hd]
  · have he := speed_error hs hx'
    rw [abs_sub_comm x y, abs_of_pos hd] at he
    linarith only [(abs_lt.mp he).1, mul_le_mul_of_nonneg_right hx' hd.le]

private theorem center_increment (a b x y : ℚ) :
    2 * (imbalance Paper.localFlux (a, y, b) - imbalance Paper.localFlux (a, x, b)) =
      (g a y - g a x) + (g b y - g b x) := by
  have symm (t : ℚ) : speed a t = speed t a := max_comm _ _
  simp only [imbalance, local_formula, g, symm]
  ring

/-- Every ordered rational pair with positive local imbalance increase has cutoff above 1/3. -/
theorem local_cutoff_strict {u v : Triple ℚ} (huv : ordered u v) :
    let k := (eval v.2.1 v.2.2 Paper.localFlux - eval v.1 v.2.1 Paper.localFlux) -
      (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
    0 < k → (1/3 : ℚ) < (v.2.1 - u.2.1) * m u v / k := by
  intro k hk
  have outer : imbalance Paper.localFlux v ≤ imbalance Paper.localFlux (u.1, v.2.1, u.2.2) :=
    sub_le_sub (local_anti _ huv.2.2) (local_mono _ huv.1)
  have bound : k ≤ imbalance Paper.localFlux (u.1, v.2.1, u.2.2) -
      imbalance Paper.localFlux u := sub_le_sub outer le_rfl
  have hxy : u.2.1 < v.2.1 := by
    refine huv.2.1.lt_of_ne fun he => ?_
    rw [← he] at bound
    exact hk.not_ge (bound.trans (sub_self (imbalance Paper.localFlux u)).le)
  have hm : m u v ≤ m u v := le_rfl
  simp only [m, max_le_iff] at hm
  obtain ⟨⟨ha, hx, hb⟩, _, hy, _⟩ := hm
  have hg := add_lt_add (g_increment hxy hx hy ha) (g_increment hxy hx hy hb)
  rw [← center_increment, ← two_mul] at hg
  have hlt : k < 3 * m u v * (v.2.1 - u.2.1) :=
    bound.trans_lt (lt_of_mul_lt_mul_left hg (by norm_num : (0 : ℚ) ≤ 2))
  rw [div_lt_div_iff₀ (by norm_num : (0 : ℚ) < 3) hk]
  linarith only [hlt]

example :
    let u := Paper.witness.u
    let v := Paper.witness.v
    let k := imbalance Paper.localFlux v - imbalance Paper.localFlux u
    (1/3 : ℚ) < (v.2.1 - u.2.1) * m u v / k ∧ (v.2.1 - u.2.1) * m u v / k = 5/13 := by
  exact ⟨local_cutoff_strict (u := Paper.witness.u) (v := Paper.witness.v)
    (by decide +kernel) (by decide +kernel), by decide +kernel⟩

end NumSpec.Edge
