namespace NumSpec.Edge

/-- One endpoint in units of 2^(-106), with the small field on the side selected by e. -/
def range424Point (k e z X Y : ℤ) (u : Triple ℚ) : Prop :=
  let R : ℚ := 16*2^106/(5*(k : ℚ))
  CompactDyadicStates u ∧ 64 ∣ z ∧ 64 ∣ Y ∧
  |X| ≤ 6*2^106 ∧ |X| ≤ z ∧ |Y| ≤ z ∧
  |(z : ℚ)/2^106 - R| ≤ 20000000 ∧ |(-(Y : ℚ))/2^106 - R| ≤ 20000000 ∧
  u.2.1 = (z : ℚ)/2^106 ∧
  ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = (Y : ℚ)/2^106) ∨
   (e = 1 ∧ u.1 = (Y : ℚ)/2^106 ∧ u.2.2 = (X : ℚ)/2^106))

private theorem r424PairPoint {k M P l a X e : ℤ} {R y : ℚ} {u : Triple ℚ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (scale : M*P = 2^106) (dvd : 64 ∣ P)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hu : CompactDyadicStates u)
    (hl : u.2.1 = (l : ℚ)/M) (ha : y = (a : ℚ)/M)
    (bs : |(k : ℚ)*(u.2.1-R)| ≤ 3333333) (byFar : |(-y)-R| ≤ 20000000)
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (small : |(X : ℚ)/2^106| ≤ 6)
    (side : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y) ∨
      (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106)) :
    range424Point k e (l*P) X (a*P) u := by
  have hm : 0 < (M : ℚ) := by exact_mod_cast (show 0 < M by omega)
  have grid (b : ℤ) : (b : ℚ)/M = ((b*P : ℤ) : ℚ)/2^106 := by
    rw [div_eq_div_iff hm.ne' (by positivity)]
    exact_mod_cast (show b*2^106 = b*P*M by rw [← scale]; ring)
  rw [grid l] at hl
  rw [grid a] at ha
  have center : |u.2.1-R| ≤ 20000000 := by
    have hk : (3 : ℚ) ≤ k := by exact_mod_cast kl
    rw [abs_mul, abs_of_pos (by linarith only [hk] : 0 < (k : ℚ))] at bs
    linarith only [bs, mul_le_mul_of_nonneg_right hk (abs_nonneg (u.2.1-R))]
  have inside {b : ℤ} (h : |(b : ℚ)/2^106| ≤ u.2.1) : |b| ≤ l*P := by
    rw [hl, abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106),
      div_le_div_iff_of_pos_right (by positivity)] at h
    exact_mod_cast h
  rw [ha] at side
  unfold range424Point
  rw [← hR]
  refine ⟨hu, dvd_mul_of_dvd_right dvd l, dvd_mul_of_dvd_right dvd a, ?_, ?_, ?_,
    ?_, ?_, hl, side⟩
  · rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106),
      div_le_iff₀ (by positivity)] at small
    exact_mod_cast small
  · apply inside
    rcases side with h | h
    · rw [← h.2.1]; exact speed.1
    · rw [← h.2.2]; exact speed.2
  · apply inside
    rcases side with h | h
    · rw [← h.2.2]; exact speed.2
    · rw [← h.2.1]; exact speed.1
  · rwa [← hl]
  · rwa [neg_div, ← ha]

/-- A disagreement gives two points on the same mesh. The integer conclusion
requires positive motion and either a tie or a row indexed by the negated gap. -/
theorem compactDyadic_424_pair_guard {p : ℕ} (hp : 424 ≤ p) {c : ℚ}
    (hi : c ≤ range424Guard)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k M e z t X n Y V G : ℤ) (u v : Triple ℚ),
      3 ≤ k ∧ k ≤ 102 ∧ w.lam = (k : ℚ)/2^109 ∧ M = range424Mesh k ∧
      (e = -1 ∨ e = 1) ∧ 0 ≤ n ∧
      range424Point k e z X Y u ∧ range424Point k e t (X+n) V v ∧
      2^323*(H Paper.localFlux w.lam v - H Paper.localFlux w.lam u) = (G : ℚ) ∧
      ¬ (HRounded p Paper.localFlux w.lam v < HRounded p Paper.localFlux w.lam u ↔
        H Paper.localFlux w.lam v < H Paper.localFlux w.lam u) ∧
      (0 < n → (G = 0 ∨ (k,M,e,-G) ∈ range424Rows) →
        G = 0 ∧ (X+n) % 32 = (-X) % 32) := by
  obtain ⟨k, u, v, kl, ku, hr, hu, hv, bu, bv, ord, pos, lt, small, gap, _, _, diff⟩ :=
    compactDyadic_424_normalize hp hi hw bad
  let R : ℚ := 16*2^106/(5*(k : ℚ))
  let T : ℚ := R+3333210/(k : ℚ)
  have bound {x : ℚ} (b : w.lam*|x| ≤ c) : |x| ≤ T :=
    compactDyadic_424_box (R := R) kl hr rfl rfl hi b
  have ha : MarginState u.1 := r57A hu (by simp)
  have hd : MarginState u.2.2 := r57A hu (by simp)
  have hA : MarginState v.1 := r57A hv (by simp)
  have hD : MarginState v.2.2 := r57A hv (by simp)
  have hs : MarginState u.2.1 := r57A hu (by simp)
  have ht : MarginState v.2.1 := r57A hv (by simp)
  obtain ⟨bs, bt, su, sv, C, y, Y, X, n, e, nn, quad, motion, fy, fY,
      sx, sx', le, fixed, side⟩ :=
    (compactDyadic_424_bridge (k := (k : ℚ)) (R := R) (T := T)
      (by exact_mod_cast kl) (by exact_mod_cast ku) hr rfl rfl ha hd hA hD hs ht
      (bound bu.1) (bound bu.2.2) (bound bv.1) (bound bv.2.2) (bound bu.2.1) (bound bv.2.1)
      lt ord.1 ord.2.2 small (abs_le.mp gap).2).2 pos
  obtain ⟨hx, hx', hy, hY⟩ :
      MarginState ((X : ℚ)/2^106) ∧ MarginState (((X : ℚ)+n)/2^106) ∧
      MarginState y ∧ MarginState Y := by
    rcases side with ⟨_, a, d, b, f⟩ | ⟨_, a, d, b, f⟩
    · rw [← a, ← b, ← d, ← f]
      exact ⟨ha, hA, hd, hD⟩
    · rw [← d, ← f, ← a, ← b]
      exact ⟨hd, hD, ha, hA⟩
  have far {q : ℚ} (h : |(-q)-R| ≤ 20000000) : R-20000000 ≤ |q| := by
    linarith only [(abs_le.mp h).1, neg_le_abs q]
  let M := range424Mesh k
  obtain ⟨ml, mu, ratio, P, scale, dvd⟩ := compactDyadic_424_scale (M := M) kl ku rfl
  obtain ⟨h, j, i, m, A, β, G, ph, ni, nm, fixm, hl, hj, hay, hdY, hb, coeff,
      bot, top, size, cost, scaled, poly⟩ :=
    compactDyadic_424_data (u := u) (v := v) (R := R) (M := M) (e := e)
      kl ku rfl scale hr rfl hs ht hy hY lt le bs bt (far fy) (far fY) su sv sx
      quad motion fixed side
  have sign := side.imp And.left And.left
  refine ⟨k, M, e, (j-h)*P, j*P, X, n, (i-j+h)*P, (i-j+h+m)*P, G, u, v,
    kl, ku, hr, rfl, sign, nn, ?_, ?_, scaled, diff, ?_⟩
  · apply r424PairPoint kl ml scale dvd rfl hu hl hay bs fy su sx
    exact side.imp (fun t => ⟨t.1, t.2.1, t.2.2.1⟩) (fun t => ⟨t.1, t.2.1, t.2.2.1⟩)
  · rw [← Int.cast_add] at sx' side
    apply r424PairPoint kl ml scale dvd rfl hv hj hdY bt fY sv sx'
    exact side.imp (fun t => ⟨t.1, t.2.2.2⟩) (fun t => ⟨t.1, t.2.2.2⟩)
  · intro np candidate
    exact compactDyadic_424_integer kl ku ml mu ratio scale sign ph np ni nm fixm
      hb coeff bot top size cost poly hx hx' candidate

theorem compactDyadic_424_pair {p : ℕ} (hp : 424 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k M e z t X n Y V G : ℤ) (u v : Triple ℚ),
      3 ≤ k ∧ k ≤ 102 ∧ w.lam = (k : ℚ)/2^109 ∧ M = range424Mesh k ∧
      (e = -1 ∨ e = 1) ∧ 0 ≤ n ∧
      range424Point k e z X Y u ∧ range424Point k e t (X+n) V v ∧
      2^323*(H Paper.localFlux w.lam v - H Paper.localFlux w.lam u) = (G : ℚ) ∧
      ¬ (HRounded p Paper.localFlux w.lam v < HRounded p Paper.localFlux w.lam u ↔
        H Paper.localFlux w.lam v < H Paper.localFlux w.lam u) ∧
      (0 < n → (G = 0 ∨ (k,M,e,-G) ∈ range424Rows) →
        G = 0 ∧ (X+n) % 32 = (-X) % 32) :=
  compactDyadic_424_pair_guard hp (hi.le.trans (by decide +kernel)) hw bad

end NumSpec.Edge
