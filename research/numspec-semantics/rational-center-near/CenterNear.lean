namespace NumSpec.Edge

-- Only the original states need compactness for the two pre-flux identities.
private theorem centerNear_exact {p : ℕ} (hp : 214 ≤ p) {a b c M : ℚ}
    (ha : MarginState a) (hb : MarginState b) (hc : MarginState c)
    (am : |a| ≤ M) (bm : |b| ≤ M) (cm : |c| ≤ M)
    (la : 9*M/10 ≤ |a|) (lb : 9*M/10 ≤ |b|) (lc : 9*M/10 ≤ |c|) (r : ℚ) :
    center214J p r a b c = center214GridStep p r a b c := by
  change RN p (r * RN p (RN p (verdictFluxPre p b c) - RN p (verdictFluxPre p a b))) = _
  unfold center214GridStep
  rw [flux214_exact hp hb hc bm cm lb lc, flux214_exact hp ha hb am bm la lb]

-- The largest denominator clears every state and still has a compact numerator witness.
private theorem centerNear_grid {a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (la : 99/100*t ≤ |a|) (ls : 99/100*t ≤ |s|) (lt : 99/100*t ≤ |t|)
    (lc : 99/100*t ≤ |c|) :
    ∃ k : ℕ,
      let d := (2 : ℚ)^k
      (∃ n : ℤ, d*a = (n : ℚ)) ∧ (∃ n : ℤ, d*s = (n : ℚ)) ∧
      (∃ n : ℤ, d*t = (n : ℚ)) ∧ (∃ n : ℤ, d*c = (n : ℚ)) ∧
      d*t ≤ 102/100 * 10^32 := by
  obtain ⟨i, hi⟩ := ha.2.2
  obtain ⟨j, hj⟩ := hs.2.2
  obtain ⟨u, hu⟩ := ht.2.2
  obtain ⟨v, hv⟩ := hc.2.2
  let k := max (max i j) (max u v)
  have grid {x : ℚ} {e : ℕ} (he : x.den = 2^e) (le : e ≤ k) :
      ∃ n : ℤ, (2 : ℚ)^k*x = (n : ℚ) := by
    obtain ⟨n, hn⟩ := margin_grid (x := x) (d := 2^k) (by rw [he]; exact pow_dvd_pow _ le)
    rw [Nat.cast_pow, Nat.cast_ofNat, mul_comm] at hn
    exact ⟨n, hn⟩
  let bound (e : ℕ) := (2 : ℚ)^e*t ≤ 102/100 * 10^32
  have cap {x : ℚ} {e : ℕ} (hx : MarginState x) (lo : 99/100*t ≤ |x|)
      (he : x.den = 2^e) : bound e := by
    rw [abs_fraction, he, Nat.cast_pow, Nat.cast_ofNat, le_div_iff₀ (by positivity)] at lo
    have small : (x.num.natAbs : ℚ) < 10^32 := by exact_mod_cast hx.1
    unfold bound
    linarith only [lo, small]
  have join {m n : ℕ} (hm : bound m) (hn : bound n) : bound (max m n) := by
    rcases max_choice m n with h | h
    · rwa [h]
    · rwa [h]
  obtain ⟨ij, uv⟩ := max_le_iff.mp (le_refl k)
  obtain ⟨ik, jk⟩ := max_le_iff.mp ij
  obtain ⟨uk, vk⟩ := max_le_iff.mp uv
  exact ⟨k, grid hi ik, grid hj jk, grid hu uk, grid hv vk,
    join (join (cap ha la hi) (cap hs ls hj)) (join (cap ht lt hu) (cap hc lc hv))⟩

private theorem centerNear_lower {s t d : ℚ} (hd : 0 < d) (lt : s < t)
    (tiny : t-s < t/10^28) (is' : ∃ n : ℤ, d*s = (n : ℚ)) (it : ∃ n : ℤ, d*t = (n : ℚ)) :
    10^28 < d*t := by
  obtain ⟨m, hm⟩ := is'
  obtain ⟨n, hn⟩ := it
  have ord := mul_lt_mul_of_pos_left lt hd
  rw [hm, hn] at ord
  have ints : m < n := by exact_mod_cast ord
  have gap : 1 ≤ d*(t-s) := by
    rw [mul_sub, hm, hn]
    exact_mod_cast (show (1 : ℤ) ≤ n - m by omega)
  linarith only [gap, mul_lt_mul_of_pos_left tiny hd]

private theorem centerNear_scale {p k : ℕ} (hp : 214 ≤ p) {d : ℚ}
    (hd : 0 < d) (hk : d = 2^k) (r a b c : ℚ) :
    center214GridStep p (r/d) (d*a) (d*b) (d*c) = d * center214GridStep p r a b c := by
  have shift (x : ℚ) : RN p (d*x) = d * RN p x := by
    simpa only [hk, zpow_natCast] using RN_mul_zpow p (by omega) x (k : ℤ)
  have twice (x : ℚ) : RN p (d^2*x) = d^2 * RN p x := by
    rw [sq, mul_assoc, shift, shift, mul_assoc]
  have product (x : ℚ) : r/d * (d^2*x) = d * (r*x) := by
    rw [sq, mul_assoc d d, ← mul_assoc (r/d), div_mul_cancel₀ _ hd.ne']
    ring
  unfold center214GridStep
  rw [localFlux_rescale hd, localFlux_rescale hd, twice, twice, ← mul_sub, twice, product, shift]

/-- The near-center correction comparison in the nonnegative orientation. -/
theorem center214_near {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) :
    let B := max |s| |t|
    let M := max B (max |a| |c|)
    r*M ≤ 1/3 → M/2 < B → 0 ≤ s+t →
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  intro B M box near orient
  rcases le_or_gt (40*(1/(2 : ℚ)^214)*M^2)
      (3*M*(t-s) - (center214Delta a t c - center214Delta a s c)) with large | small
  · exact center214_large_gap hp ha hs ht hc lt hr box large
  obtain ⟨top, high, left, right, sa, sc, slack, tiny⟩ :=
    center214_localize ha hs ht hc lt orient near small
  unfold M B at box
  rw [top] at box high left right slack tiny
  have pos : 0 < t := by linarith only [lt, orient]
  have la : 99/100*t ≤ |a| := by linarith only [left, neg_le_abs a]
  have lc : 99/100*t ≤ |c| := by linarith only [right, neg_le_abs c]
  have ls := high.le.trans (le_abs_self s)
  have tl : 99/100*t ≤ |t| := by linarith only [pos, le_abs_self t]
  obtain ⟨k, ia, is', it, ic, hi⟩ := centerNear_grid ha hs ht hc la ls tl lc
  let d := (2 : ℚ)^k
  have hd : 0 < d := by unfold d; positivity
  have low {x : ℚ} (h : 99/100*t ≤ |x|) : 9*t/10 ≤ |x| := by linarith only [h, pos]
  have tm : |t| ≤ t := (abs_of_pos pos).le
  have sm : |s| ≤ t := abs_le.mpr ⟨by linarith only [orient], lt.le⟩
  rw [centerNear_exact hp ha ht hc (sa.trans lt.le) tm (sc.trans lt.le) (low la) (low tl) (low lc),
    centerNear_exact hp ha hs hc (sa.trans lt.le) sm (sc.trans lt.le) (low la) (low ls) (low lc)]
  have scaled : 2*(d*t-d*s)^2 ≤ 3*(d*t)*(d*t-d*s) -
      (center214Delta (d*a) (d*t) (d*c) - center214Delta (d*a) (d*s) (d*c)) := by
    unfold center214Delta at slack ⊢
    simp only [localFlux_rescale hd]
    linarith only [mul_le_mul_of_nonneg_left slack (sq_nonneg d)]
  have box' : r/d * (d*t) ≤ 1/3 := by rwa [← mul_assoc, div_mul_cancel₀ _ hd.ne']
  have magn {x : ℚ} (h : |x| ≤ s) : |d*x| ≤ d*s := by
    rw [abs_mul, abs_of_pos hd]
    exact mul_le_mul_of_nonneg_left h hd.le
  have order := center214_integer hp (RN_abs_pow (by omega : 3 ≤ p)) (RN_binade_gap_105 hp)
    ia is' it ic (mul_lt_mul_of_pos_left lt hd) (centerNear_lower hd lt tiny is' it) hi
    (by linarith only [mul_lt_mul_of_pos_left high hd])
    (by linarith only [mul_lt_mul_of_pos_left left hd])
    (by linarith only [mul_lt_mul_of_pos_left right hd])
    (magn sa) (magn sc) (div_pos hr hd) box' scaled
  rw [centerNear_scale hp hd (k := k) rfl, centerNear_scale hp hd (k := k) rfl,
    ← mul_sub, ← mul_sub] at order
  exact (mul_le_mul_iff_right₀ hd).mp order

end NumSpec.Edge
