namespace NumSpec.Edge

open Paper

private def threeG (b z : ℚ) := max |b| |z| * (b - z)

private theorem g_flip (z b : ℚ) : threeG z b = -threeG b z := by
  unfold threeG
  rw [max_comm]
  ring

private theorem local_eval (p q : ℚ) :
    eval p q localFlux = (p^2 + q^2) / 4 + threeG p q / 2 := by
  norm_num [localFlux, rusanov, eval, threeG]
  ring

-- The two center squares cancel, leaving one increment per neighbor.
private theorem center_change (r a d p q : ℚ) :
    H localFlux r (a, q, d) - H localFlux r (a, p, d) =
      q - p - (r * (threeG q a - threeG p a) + r * (threeG q d - threeG p d)) / 2 := by
  simp only [H, local_eval, g_flip a]
  ring

private def Step (r p q z : ℚ) : Prop :=
  eval p z localFlux ≤ eval q z localFlux ∧
  eval z q localFlux ≤ eval z p localFlux ∧
  r * (threeG q z - threeG p z) ≤ q - p

private theorem Step.trans {r p q t z : ℚ} (h : Step r p q z) (k : Step r q t z) :
    Step r p t z :=
  ⟨h.1.trans k.1, k.2.1.trans h.2.1, by linarith only [h.2.2, k.2.2]⟩

-- A secant s controls both outer flux differences and the center contribution.
private theorem step_of_secant {r p q z s : ℚ} (hpq : p < q)
    (hs : threeG q z - threeG p z = s * (q - p))
    (lo : -(2 * s) ≤ p + q) (hi : p + q ≤ 2 * s) (hr : r * s ≤ 1) :
    Step r p q z := by
  have h := (sub_pos.mpr hpq).le
  simp only [Step, local_eval, g_flip z]
  refine ⟨?_, ?_, ?_⟩
  · linarith only [hs, mul_nonneg (sub_nonneg.mpr lo) h]
  · linarith only [hs, mul_nonneg (sub_nonneg.mpr hi) h]
  · rw [hs, ← mul_assoc]
    exact (mul_le_mul_of_nonneg_right hr h).trans_eq (one_mul _)

private theorem symmetric_step {x r c z : ℚ} (hx : 0 < x) (hr : 0 < r)
    (hc : c ≤ 1) (bx : r * x ≤ c) (bz : r * |z| ≤ c) : Step r (-x) x z := by
  have hm := hx.trans_le (le_max_left x |z|)
  apply step_of_secant (s := max x |z|) (neg_lt_self hx)
  · simp only [threeG, abs_neg, abs_of_pos hx]
    ring
  · linarith
  · linarith
  · rw [mul_max_of_nonneg _ _ hr.le]
    exact (max_le bx bz).trans hc

private theorem upper_secant {x y : ℚ} (hx : 0 < x) (hxy : x < y) :
    threeG y (-x) - threeG x (-x) = (y + 2 * x) * (y - x) := by
  simp only [threeG, abs_neg, abs_of_pos hx, abs_of_pos (hx.trans hxy), max_eq_left hxy.le, max_self]
  ring

private theorem upper_step {x y r z : ℚ} (hx : 0 < x) (hxy : x < y)
    (hr : 0 < r) (hy : r * (y + 2 * x) ≤ 1) (hz : z ∈ [-x, x, y]) :
    Step r x y z := by
  have sec : ∃ s, y ≤ s ∧ s ≤ y + 2 * x ∧ threeG y z - threeG x z = s * (y - x) := by
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hz
    rcases hz with hz | hz | hz <;> subst z
    · exact ⟨y + 2 * x, by linarith, le_rfl, upper_secant hx hxy⟩
    · refine ⟨y, le_rfl, by linarith, ?_⟩
      simp [threeG, abs_of_pos hx, abs_of_pos (hx.trans hxy), max_eq_left hxy.le]
    · refine ⟨y, le_rfl, by linarith, ?_⟩
      simp only [threeG, abs_of_pos hx, abs_of_pos (hx.trans hxy), max_eq_right hxy.le]
      ring
  obtain ⟨s, lo, hi, hs⟩ := sec
  exact step_of_secant hxy hs (by linarith) (by linarith)
    ((mul_le_mul_of_nonneg_left hi hr.le).trans hy)

private theorem holds_of_step {xs : List ℚ} {c : ℚ}
    (step : ∀ {r p q z : ℚ}, 0 < r → p ∈ xs → q ∈ xs → z ∈ xs →
      p < q → r * |q| ≤ c → r * |z| ≤ c → Step r p q z) :
    HoldsOn ⟨localFlux, c⟩ xs := by
  by_contra h
  obtain ⟨⟨r, ⟨a, b, d⟩, ⟨A, B, D⟩⟩, ⟨ha, hb, hd⟩, ⟨hA, hB, hD⟩, hw⟩ :=
    (not_holdsOn_iff _ _).mp h
  simp only [check, decide_eq_true_eq, inBox, ordered] at hw
  obtain ⟨hr, ⟨_, bb, _⟩, ⟨bA, bB, bD⟩, ⟨oa, ob, od⟩, drop⟩ := hw
  have move {p q z : ℚ} (hp : p ∈ xs) (hq : q ∈ xs) (hz : z ∈ xs)
      (o : p ≤ q) (bq : r * |q| ≤ c) (bz : r * |z| ≤ c) : Step r p q z := by
    rcases o.eq_or_lt with rfl | hlt
    · simp [Step]
    exact step hr hp hq hz hlt bq bz
  apply drop.not_ge
  calc
    H localFlux r (a, b, d) ≤ H localFlux r (A, b, D) := by
      exact sub_le_sub_left (mul_le_mul_of_nonneg_left (sub_le_sub
        (move hd hD hb od bD bb).2.1 (move ha hA hb oa bA bb).1) hr.le) _
    _ ≤ H localFlux r (A, B, D) := by
      rw [← sub_nonneg, center_change]
      linarith only [(move hb hB hA ob bB bA).2.2, (move hb hB hD ob bB bD).2.2]

-- At ratio c/q the upper center touches the box. Equal neighbors realize the full slope.
private theorem secant_bound {xs : List ℚ} {p q z c s : ℚ}
    (h : HoldsOn ⟨localFlux, c⟩ xs) (hp : p ∈ xs) (hq : q ∈ xs) (hz : z ∈ xs)
    (hpq : p < q) (hq₀ : 0 < q) (bp : |p| ≤ q) (bz : |z| ≤ q)
    (hs : 0 < s) (sec : threeG q z - threeG p z = s * (q - p)) : c ≤ q / s := by
  by_contra! hc
  have hr := div_pos ((div_pos hq₀ hs).trans hc) hq₀
  have box {t : ℚ} (ht : |t| ≤ q) : c / q * |t| ≤ c :=
    (mul_le_mul_of_nonneg_left ht hr.le).trans_eq (div_mul_cancel₀ _ hq₀.ne')
  refine (not_holdsOn_iff _ _).mpr ?_ h
  refine ⟨⟨c / q, (z, p, z), (z, q, z)⟩, ⟨hz, hp, hz⟩, ⟨hz, hq, hz⟩, ?_⟩
  rw [check, decide_eq_true_eq]
  refine ⟨hr, ⟨box bz, box bp, box bz⟩,
    ⟨box bz, box (abs_of_pos hq₀).le, box bz⟩, ⟨le_rfl, hpq.le, le_rfl⟩, ?_⟩
  change H localFlux (c / q) (z, q, z) < H localFlux (c / q) (z, p, z)
  rw [← sub_neg, center_change, sec]
  have hlt : 1 < c / q * s := by
    rw [div_mul_eq_mul_div, lt_div_iff₀ hq₀, one_mul]
    exact (div_lt_iff₀ hs).mp hc
  linarith only [mul_lt_mul_of_pos_right hlt (sub_pos.mpr hpq)]

theorem local_two_iff {x : ℚ} (hx : 0 < x) (c : ℚ) :
    HoldsOn ⟨localFlux, c⟩ [-x, x] ↔ c ≤ 1 := by
  constructor
  · intro h
    rw [← div_self hx.ne']
    apply secant_bound (p := -x) (z := -x) h (by simp) (by simp) (by simp)
      (neg_lt_self hx) hx (by simp [abs_of_pos hx]) (by simp [abs_of_pos hx]) hx
    simp [threeG, abs_of_pos hx]
  · intro hc
    apply holds_of_step
    intro r p q z hr hp hq _ hpq bq bz
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hp hq
    rcases hp with hp | hp <;> rcases hq with hq | hq <;>
      subst p q <;> try linarith only [hx, hpq]
    rw [abs_of_pos hx] at bq
    exact symmetric_step hx hr hc bq bz

theorem local_three_iff {x y : ℚ} (hx : 0 < x) (hxy : x < y) (c : ℚ) :
    HoldsOn ⟨localFlux, c⟩ [-x, x, y] ↔ c ≤ y / (y + 2 * x) := by
  have hy := hx.trans hxy
  have hs : 0 < y + 2 * x := by linarith
  constructor
  · intro h
    apply secant_bound (p := x) (z := -x) h (by simp) (by simp) (by simp) hxy hy
      (by simpa [abs_of_pos hx] using hxy.le) (by simpa [abs_of_pos hx] using hxy.le) hs
    exact upper_secant hx hxy
  · intro hc
    have hc₁ : c ≤ 1 := hc.trans ((div_le_iff₀ hs).mpr (by linarith))
    apply holds_of_step
    intro r p q z hr hp hq hz hpq bq bz
    have first (bx : r * x ≤ c) := symmetric_step hx hr hc₁ bx bz
    have last (byBox : r * y ≤ c) : Step r x y z := by
      apply upper_step hx hxy hr _ hz
      have h := (le_div_iff₀ hs).mp (byBox.trans hc)
      exact le_of_mul_le_mul_right (by linarith only [h]) hy
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hp hq
    rcases hp with hp | hp | hp <;> rcases hq with hq | hq | hq <;>
      subst p q <;> try linarith only [hx, hxy, hpq]
    · rw [abs_of_pos hx] at bq
      exact first bq
    · rw [abs_of_pos hy] at bq
      exact (first ((mul_le_mul_of_nonneg_left hxy.le hr.le).trans bq)).trans (last bq)
    · rw [abs_of_pos hy] at bq
      exact last bq

theorem searchQuadratic_local_three_iff {x y : ℚ} (hx : 0 < x) (hxy : x < y) (c : ℚ) :
    searchQuadratic ⟨localFlux, c⟩ [-x, x, y] = none ↔ c ≤ y / (y + 2 * x) :=
  (searchQuadratic_none_iff _ _).trans (local_three_iff hx hxy c)

theorem searchQuadratic_local_example_iff (c : ℚ) :
    searchQuadratic ⟨localFlux, c⟩ [-2/5, 2/5, 1/2] = none ↔ c ≤ 5/13 := by
  convert searchQuadratic_local_three_iff (x := 2/5) (y := 1/2)
    (by norm_num) (by norm_num) c using 1 <;> norm_num

end NumSpec.Edge
