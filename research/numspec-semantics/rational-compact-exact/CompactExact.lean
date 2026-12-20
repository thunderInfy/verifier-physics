namespace NumSpec.Edge

/-- First step numerator giving a strict drop on the adjacent state grid. -/
def compactExactK (m : ℕ) : ℕ := 2^215 / (3*m - 2) + 1

/-- Maximum box product for this pair and its first failing step. -/
def compactExactB (m : ℕ) : ℚ := (m : ℚ) * compactExactK m / 2^215

def compactExactRange : Finset ℕ := Finset.Ioc (10^32 / 2) (10^32)

private theorem compactExact_field {x : ℚ} {n j cap : ℕ}
    (repr : |x| = (n : ℚ) / ((2^j : ℕ) : ℚ)) (hn : n < cap) (hd : 2^j < cap) :
    x.num.natAbs < cap ∧ x.den < cap ∧ DyadicField x := by
  obtain ⟨num, den⟩ := reduced_bounds (by positivity) repr
  have dvd : x.den ∣ 2^j := by
    rw [abs_fraction, div_eq_div_iff (by exact_mod_cast x.den_ne_zero) (by positivity)] at repr
    have cross : x.num.natAbs * 2^j = n * x.den := by exact_mod_cast repr
    apply x.reduced.symm.dvd_of_dvd_mul_left
    rw [cross]
    exact dvd_mul_left _ _
  obtain ⟨k, _, hk⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp dvd
  exact ⟨num.trans_lt hn, den.trans_lt hd, k, hk⟩

private theorem compactExact_triple {s t : ℚ} (hs : MarginState s) (ht : MarginState t) :
    CompactDyadicStates (-s,t,-s) := by
  have neg : MarginState (-s) := by simpa [MarginState, DyadicField] using hs
  have fields : ∀ q ∈ [-s,t,-s], MarginState q := by
    simp
    exact ⟨neg, ht, neg⟩
  exact ⟨fun q h => ⟨(fields q h).1, (fields q h).2.1⟩, fun q h => (fields q h).2.2⟩

private theorem compactExact_drop {s t r c : ℚ} (hs : 0 < s) (hst : s < t)
    (hr : 0 < r) (box : r*t ≤ c) (slope : 1 < r*(t + 2*s)) :
    check ⟨Paper.localFlux,c⟩ ⟨r, (-s,s,-s), (-s,t,-s)⟩ = true := by
  have bs : r * |s| ≤ c := by
    rw [abs_of_pos hs]
    exact (mul_le_mul_of_nonneg_left hst.le hr.le).trans box
  have bn : r * |-s| ≤ c := by rwa [abs_neg]
  have bt : r * |t| ≤ c := by rwa [abs_of_pos (hs.trans hst)]
  rw [check, decide_eq_true_eq]
  refine ⟨hr, ⟨bn, bs, bn⟩, ⟨bn, bt, bn⟩, ⟨le_rfl, hst.le, le_rfl⟩, ?_⟩
  change H Paper.localFlux r (-s,t,-s) < H Paper.localFlux r (-s,s,-s)
  rw [← sub_neg, center_change, upper_secant hs hst]
  linarith only [mul_lt_mul_of_pos_right slope (sub_pos.mpr hst)]

private theorem compactExact_floor {m k : ℕ} (hm : 10^32 / 2 < m) :
    compactExactK m ≤ k ↔ (2 : ℚ)^215 < (k : ℚ) * (3*m - 2) := by
  have pos : 2 < 3*m := by omega
  have eq : (3 : ℚ)*m - 2 = ((3*m - 2 : ℕ) : ℚ) := by
    rw [Nat.cast_sub pos.le]
    push_cast
    rfl
  rw [compactExactK, Nat.succ_le_iff, Nat.div_lt_iff_lt_mul (by omega), eq]
  norm_cast

private theorem compactExact_hit {c : ℚ} {m : ℕ} (lo : 10^32 / 2 < m) (hi : m ≤ 10^32)
    (hc : compactExactB m ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true := by
  let s := ((m : ℚ) - 1) / 2^106
  let t := (m : ℚ) / 2^106
  let r := (compactExactK m : ℚ) / 2^109
  have hm : 1 < (m : ℚ) := by exact_mod_cast (show 1 < m by omega)
  have hs : 0 < s := div_pos (sub_pos.mpr hm) (by positivity)
  have hst : s < t := div_lt_div_of_pos_right (by linarith) (by positivity)
  have hr : 0 < r := by unfold r compactExactK; positivity
  have small : MarginState s := by
    apply compactExact_field (n := m-1) (j := 106) _ (by omega) (by decide)
    rw [abs_of_pos hs, Nat.cast_sub (by omega)]
    norm_num [s]
  have top : MarginState t := by
    rcases hi.eq_or_lt with h | h
    · subst m
      exact ⟨by decide +kernel, by decide +kernel, 74, by decide +kernel⟩
    apply compactExact_field (n := m) (j := 106) _ h (by decide)
    rw [abs_of_pos (hs.trans hst)]
    norm_num [t]
  have step : CompactDyadicStep r := by
    have bound : compactExactK m ≤ compactExactK (10^32/2 + 1) := by
      apply Nat.add_le_add_right
      exact Nat.div_le_div_left (by omega) (by decide)
    apply compactExact_field (n := compactExactK m) (j := 109) _
      (bound.trans_lt (by decide +kernel)) (by decide)
    rw [abs_of_pos hr]
    norm_num [r]
  refine ⟨⟨r, (-s,s,-s), (-s,t,-s)⟩, ⟨step, compactExact_triple small small,
    compactExact_triple small top⟩, compactExact_drop hs hst hr ?_ ?_⟩
  · exact le_trans (le_of_eq (by unfold r t compactExactB; ring)) hc
  · unfold r t s
    linarith only [(compactExact_floor lo).mp (le_refl (compactExactK m))]

-- Equal speeds have no contribution from a change of speed.
private theorem compactExact_increment {u v z : ℚ} (hs : speed u z ≤ speed v z) :
    |g z v - g z u| ≤
      (if speed u z = speed v z then speed v z else speed v z + 2*speed u z) * |v-u| := by
  have hv : 0 ≤ speed v z := (abs_nonneg v).trans (le_max_left _ _)
  by_cases eq : speed u z = speed v z
  · rw [if_pos eq, g, g, eq, ← mul_sub, sub_sub_sub_cancel_right, abs_mul, abs_of_nonneg hv]
  have diff : speed v z - speed u z ≤ |v-u| :=
    (max_sub_max_le_max |v| |z| |u| |z|).trans
      (max_le (abs_sub_abs_le_abs_sub v u) ((sub_self _).le.trans (abs_nonneg _)))
  have dist : |u-z| ≤ 2*speed u z := by
    rw [two_mul]
    exact (abs_sub u z).trans (add_le_add (le_max_left _ _) (le_max_right _ _))
  rw [if_neg eq, show g z v - g z u = speed v z * (v-u) +
    (speed v z - speed u z) * (u-z) by unfold g; ring]
  refine (abs_add_le _ _).trans ?_
  rw [abs_mul, abs_mul, abs_of_nonneg hv, abs_of_nonneg (sub_nonneg.mpr hs)]
  linarith only [mul_le_mul diff dist (abs_nonneg _) (abs_nonneg _)]

private theorem compactExact_speed {u z : ℚ} (hu : MarginState u) (hz : MarginState z) :
    MarginState (speed u z) := by
  unfold speed
  rcases max_choice |u| |z| with eq | eq
  · exact eq.symm ▸ stateLimit_abs hu
  · exact eq.symm ▸ stateLimit_abs hz

-- Keep the original step throughout the comparison of the two neighbor slots.
private theorem compactExact_local {r c : ℚ} {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v) (hc : c ≤ 1)
    (hit : check ⟨Paper.localFlux,c⟩ ⟨r,u,v⟩ = true) :
    0 < r ∧ ∃ x y : ℚ, MarginState x ∧ MarginState y ∧ 0 ≤ x ∧ x < y ∧
      1 < r*(y + 2*x) ∧ r*y ≤ c := by
  have fields {w : Triple ℚ} (h : CompactDyadicStates w) :
      MarginState w.1 ∧ MarginState w.2.1 ∧ MarginState w.2.2 := by
    have all : ∀ a ∈ [w.1, w.2.1, w.2.2], MarginState a :=
      fun a ha => ⟨(h.1 a ha).1, (h.1 a ha).2, h.2 a ha⟩
    simpa using all
  obtain ⟨a,p,b⟩ := u
  obtain ⟨A,q,B⟩ := v
  obtain ⟨ha,hp,hb⟩ := fields hu
  obtain ⟨_,hq,_⟩ := fields hv
  simp only [check, decide_eq_true_eq, inBox, ordered] at hit
  obtain ⟨hr, ⟨ba,bp,bb⟩, ⟨_,bq,_⟩, ⟨oa,op,ob⟩, drop⟩ := hit
  refine ⟨hr, ?_⟩
  by_contra bad
  have move {z : ℚ} (hz : MarginState z) (bz : r * |z| ≤ c) :
      r * (threeG q z - threeG p z) ≤ q - p := by
    have bound {s t : ℚ} (hs : MarginState s) (ht : MarginState t)
        (bt : r * |t| ≤ c) (ord : speed s z ≤ speed t z) :
        r * |g z t - g z s| ≤ |t-s| := by
      have box : r * speed t z ≤ c := by
        rw [speed, mul_max_of_nonneg _ _ hr.le]
        exact max_le bt bz
      apply (mul_le_mul_of_nonneg_left (compactExact_increment ord) hr.le).trans
      rw [← mul_assoc]
      apply (mul_le_mul_of_nonneg_right _ (abs_nonneg _)).trans_eq (one_mul _)
      split
      · exact box.trans hc
      · rename_i ne
        exact le_of_not_gt fun slope => bad ⟨_, _, compactExact_speed hs hz,
          compactExact_speed ht hz, (abs_nonneg s).trans (le_max_left _ _),
          lt_of_le_of_ne ord ne, slope, box⟩
    have step : r * |g z q - g z p| ≤ |q-p| := by
      rcases le_total (speed p z) (speed q z) with ord | ord
      · exact bound hp hq bq ord
      rw [abs_sub_comm, abs_sub_comm q p]
      exact bound hq hp bp ord
    rw [abs_of_nonneg (sub_nonneg.mpr op)] at step
    exact (mul_le_mul_of_nonneg_left (le_abs_self _) hr.le).trans step
  apply drop.not_ge
  calc
    H Paper.localFlux r (a,p,b) ≤ H Paper.localFlux r (a,q,b) := by
      rw [← sub_nonneg, center_change]
      linarith only [move ha ba, move hb bb]
    _ ≤ H Paper.localFlux r (A,q,B) :=
      sub_le_sub_left (mul_le_mul_of_nonneg_left
        (sub_le_sub (local_anti _ ob) (local_mono _ oa)) hr.le) _

private theorem compactExact_grid {x : ℚ} {d : ℕ} (hx : 0 ≤ x) (hd : x.den ∣ d) :
    ∃ n : ℕ, x * d = (n : ℚ) := by
  obtain ⟨b, rfl⟩ := hd
  refine ⟨x.num.natAbs * b, ?_⟩
  have repr := abs_fraction x
  rw [abs_of_nonneg hx, eq_div_iff (by exact_mod_cast x.den_ne_zero)] at repr
  rw [Nat.cast_mul, ← mul_assoc, repr, Nat.cast_mul]

private theorem compactExact_dvd {x : ℚ} {j : ℕ} (dy : DyadicField x)
    (size : x.den < 2^(j+1)) : x.den ∣ 2^j := by
  obtain ⟨i, hi⟩ := dy
  rw [hi] at size ⊢
  exact pow_dvd_pow _ (Nat.le_of_lt_succ ((Nat.pow_lt_pow_iff_right (by decide)).mp size))

-- Choose the finer reduced grid first. Only then pad the step to the product grid.
private theorem compactExact_scale {x y r : ℚ} (hx : MarginState x) (hy : MarginState y)
    (hr : CompactDyadicStep r) (pos : 0 < r) (nonneg : 0 ≤ x) (lt : x < y) :
    ∃ a m k : ℕ, a < m ∧ a < 10^32 ∧
      r*x*2^215 = (k : ℚ)*a ∧ r*y*2^215 = (k : ℚ)*m := by
  obtain ⟨i, hi⟩ := hx.2.2
  obtain ⟨j, hj⟩ := hy.2.2
  obtain ⟨d, dx, dy, endpoint⟩ :
      ∃ d : ℕ, x.den ∣ d ∧ y.den ∣ d ∧ (d = x.den ∨ d = y.den) := by
    rw [hi, hj]
    rcases le_total i j with h | h
    · exact ⟨2^j, pow_dvd_pow _ h, dvd_refl _, Or.inr rfl⟩
    · exact ⟨2^i, dvd_refl _, pow_dvd_pow _ h, Or.inl rfl⟩
  have fine : d ∣ 2^106 := by
    rcases endpoint with rfl | rfl
    · exact compactExact_dvd hx.2.2 (hx.2.1.trans (by decide))
    · exact compactExact_dvd hy.2.2 (hy.2.1.trans (by decide))
  have dp : (0 : ℚ) < d := by
    exact_mod_cast Nat.pos_of_dvd_of_pos fine (by positivity)
  obtain ⟨a, ha⟩ := compactExact_grid nonneg dx
  obtain ⟨m, hm⟩ := compactExact_grid (nonneg.trans lt.le) dy
  have am : a < m := by
    have ord := mul_lt_mul_of_pos_right lt dp
    rw [ha, hm] at ord
    exact_mod_cast ord
  have small : a < 10^32 := by
    have bound {z : ℚ} (hz : MarginState z) (nz : 0 ≤ z) (eq : d = z.den) :
        z * d < (10 : ℚ)^32 := by
      rw [← abs_of_nonneg nz, abs_fraction, eq, div_mul_cancel₀ _ (by exact_mod_cast z.den_ne_zero)]
      exact_mod_cast hz.1
    rcases endpoint with h | h
    · have b := bound hx nonneg h
      rw [ha] at b
      exact_mod_cast b
    · have b := bound hy (nonneg.trans lt.le) h
      rw [hm] at b
      exact am.trans (by exact_mod_cast b)
  obtain ⟨b, hb⟩ := fine
  obtain ⟨n, hn⟩ := compactExact_grid pos.le
    (compactExact_dvd (j := 109) hr.2.2 (hr.2.1.trans (by decide)))
  have pad : (2 : ℚ)^106 = d * (b : ℚ) := by exact_mod_cast hb
  rw [Nat.cast_pow, Nat.cast_ofNat] at hn
  have prod (z : ℚ) : r*z*2^215 = ((n*b : ℕ) : ℚ) * (z*d) := by
    rw [show (215 : ℕ) = 109 + 106 by decide, pow_add, pad, Nat.cast_mul, ← hn]
    ring
  exact ⟨a, m, n*b, am, small, by rw [prod, ha], by rw [prod, hm]⟩

-- The one sample also suffices to discard every nonadjacent grid pair.
theorem compactExact_sample :
    compactExactB (10^32 - 613518) < (10:ℚ)^32/(3*10^32-2) + 2/10^40 := by
  decide +kernel

private theorem compactExact_recover {x y r c : ℚ}
    (hx : MarginState x) (hy : MarginState y) (hr : CompactDyadicStep r)
    (pos : 0 < r) (nonneg : 0 ≤ x) (lt : x < y)
    (slope : 1 < r*(y + 2*x)) (box : r*y ≤ c)
    (small : c < ((10:ℚ)^32+1)/(3*10^32-1)) :
    ∃ m : ℕ, 10^32/2 < m ∧ m ≤ 10^32 ∧ compactExactB m ≤ c := by
  obtain ⟨a,m,k,am,cap,px,py⟩ := compactExact_scale hx hy hr pos nonneg lt
  have strict : (2:ℚ)^215 < k * ((m:ℚ) + 2*a) := by linarith only [px, py, slope]
  have gap : (3*10^32-1) * (m:ℚ) < (10^32+1) * ((m:ℚ) + 2*a) := by
    apply lt_of_mul_lt_mul_left _ (Nat.cast_nonneg k)
    linarith only [strict, py, (lt_div_iff₀ (by norm_num)).mp (box.trans_lt small)]
  have rel : (3*10^32-1) * m < (10^32+1) * (m + 2*a) := by
    have coeff : (3:ℚ)*10^32-1 = ((3*10^32-1 : ℕ) : ℚ) := by norm_num
    rw [coeff] at gap
    exact_mod_cast gap
  have adj : m = a + 1 := by omega
  have lo : 10^32/2 < m := by omega
  have first : compactExactK m ≤ k := by
    apply (compactExact_floor lo).mpr
    rw [adj, Nat.cast_add, Nat.cast_one] at strict ⊢
    linarith only [strict]
  refine ⟨m, lo, by omega, le_trans ?_ box⟩
  rw [compactExactB, div_le_iff₀ (by positivity), py, mul_comm (k : ℚ)]
  exact mul_le_mul_of_nonneg_left (Nat.cast_le.mpr first) (Nat.cast_nonneg _)

theorem compactDyadicWitness_exact_failure_iff (c : ℚ) :
    (∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true) ↔
    (∃ m : ℕ, 10^32/2 < m ∧ m ≤ 10^32 ∧ compactExactB m ≤ c) := by
  constructor
  · rintro ⟨⟨r,u,v⟩, ⟨hr,hu,hv⟩, hit⟩
    rcases le_or_gt (compactExactB (10^32 - 613518)) c with big | small
    · exact ⟨10^32 - 613518, by decide, by decide, big⟩
    have bound := small.trans compactExact_sample
    obtain ⟨pos,x,y,hx,hy,nonneg,lt,slope,box⟩ :=
      compactExact_local hu hv (bound.le.trans (by norm_num)) hit
    exact compactExact_recover hx hy hr pos nonneg lt slope box (bound.trans (by norm_num))
  · rintro ⟨m,lo,hi,box⟩
    exact compactExact_hit lo hi box

private theorem compactExact_lower {m : ℕ} (lo : 10^32/2 < m) (hi : m ≤ 10^32) :
    (10:ℚ)^32/(3*10^32-2) < compactExactB m := by
  have strict := (compactExact_floor lo).mp (le_refl (compactExactK m))
  have bound : (m : ℚ) ≤ 10^32 := by exact_mod_cast hi
  rw [compactExactB, div_lt_div_iff₀ (by norm_num) (by positivity)]
  linarith only [strict, mul_le_mul_of_nonneg_left bound (Nat.cast_nonneg (compactExactK m))]

/-- The least box product is attained. Safety excludes the minimum itself. -/
theorem compactDyadicWitness_exact_minimum :
    ∃ M : ℚ, (∃ m ∈ compactExactRange, compactExactB m = M) ∧
      (∀ m ∈ compactExactRange, M ≤ compactExactB m) ∧
      (10:ℚ)^32/(3*10^32-2) < M ∧ M ≤ compactExactB (10^32 - 613518) ∧
      compactExactB (10^32 - 613518) < (10:ℚ)^32/(3*10^32-2) + 2/10^40 ∧
      ∀ c : ℚ, (∀ w : Witness, CompactDyadicWitness w →
        check ⟨Paper.localFlux,c⟩ w = false) ↔ c < M := by
  have mem (m : ℕ) : m ∈ compactExactRange ↔ 10^32/2 < m ∧ m ≤ 10^32 := Finset.mem_Ioc
  have sample := (mem (10^32 - 613518)).mpr ⟨by decide, by decide⟩
  obtain ⟨m, hm, least⟩ := Finset.exists_min_image compactExactRange compactExactB
    ⟨_, sample⟩
  obtain ⟨lo, hi⟩ := (mem m).mp hm
  refine ⟨_, ⟨m, hm, rfl⟩, least, compactExact_lower lo hi, least _ sample, compactExact_sample, ?_⟩
  intro c
  constructor
  · intro safe
    apply lt_of_not_ge
    intro big
    obtain ⟨w, hw, hit⟩ := compactExact_hit lo hi big
    exact Bool.false_ne_true ((safe w hw).symm.trans hit)
  · intro small w hw
    apply Bool.eq_false_iff.mpr
    intro hit
    obtain ⟨n, low, high, box⟩ := (compactDyadicWitness_exact_failure_iff c).mp ⟨w, hw, hit⟩
    exact small.not_ge ((least n ((mem n).mpr ⟨low, high⟩)).trans box)

end NumSpec.Edge
