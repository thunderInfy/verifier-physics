namespace NumSpec.Edge

private theorem r405DataSmall {x : ℤ} (hx : |(x : ℚ)/2^106| ≤ 6001) :
    |x| ≤ 6001*2^106 := by
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106),
    div_le_iff₀ (by positivity)] at hx
  exact_mod_cast hx

private theorem r405DataLimits {r R T : ℚ} {k : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+89/(20*(k : ℚ))) :
    5*(k : ℚ)*T = 16*2^106+89/4 ∧ r*T = spurious406Guard ∧
    2^82 < T-6010 ∧ T ≤ 11/10*2^106 ∧ r*T ≤ 41/100 := by
  have lo : (3 : ℚ) ≤ k := by exact_mod_cast kl
  have hi : (k : ℚ) ≤ 53687091 := by exact_mod_cast ku
  have pos : 0 < 5*(k : ℚ) := by linarith only [lo]
  have top : 5*(k : ℚ)*T = 16*2^106+89/4 := by
    have hk : 0 < (k : ℚ) := by linarith only [lo]
    rw [hT, hR]
    field_simp
    ring
  have guard : r*T = spurious406Guard := by
    rw [hr, spurious406Guard, first428E, first428Step, first428Lower]
    linarith only [top]
  refine ⟨top, guard, ?_, ?_, ?_⟩
  · apply (mul_lt_mul_iff_right₀ pos).mp
    linarith only [top, hi]
  · apply (mul_le_mul_iff_right₀ pos).mp
    linarith only [top, lo]
  · rw [guard]
    norm_num [spurious406Guard, first428E, first428Step, first428Lower]

-- Keep the offset on the closed upper face, dropping it only in the lower bound.
private theorem r405DataGuard {k M P j : ℤ} {T t : ℚ}
    (hk : 0 < (k : ℚ)) (hm : 0 < (M : ℚ)) (scale : M*P = 2^106)
    (top : 5*(k : ℚ)*T = 16*2^106+89/4)
    (hj : t*M = (j : ℚ)) (lo : T-6010 < t) (hi : t ≤ T) :
    -30050*k*M ≤ 5*k*j-16*M^2*P ∧ 4*(5*k*j-16*M^2*P) ≤ 89*M := by
  have pos : 0 < 5*(k : ℚ) := by positivity
  have scaled : ((5*k*j-16*M^2*P : ℤ) : ℚ) = (5*k*t-16*2^106)*M := by
    rw [show 16*M^2*P = 16*M*(M*P) by ring, scale]
    push_cast
    rw [← hj]
    ring
  have lower : -30050*(k : ℚ)*M ≤ ((5*k*j-16*M^2*P : ℤ) : ℚ) := by
    rw [scaled]
    apply mul_le_mul_of_nonneg_right _ hm.le
    linarith only [top, mul_lt_mul_of_pos_left lo pos]
  have upper : 4*((5*k*j-16*M^2*P : ℤ) : ℚ) ≤ 89*M := by
    rw [scaled, ← mul_assoc]
    apply mul_le_mul_of_nonneg_right _ hm.le
    linarith only [top, mul_le_mul_of_nonneg_left hi pos.le]
  exact ⟨by exact_mod_cast lower, by exact_mod_cast upper⟩

theorem compactDyadic_405_data {u v : Triple ℚ} {r c R T y Y : ℚ} {k X n e : ℤ}
    (hi : c ≤ spurious406Guard)
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+89/(20*(k : ℚ)))
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v) (bv : inBox r c v)
    (low : T-6010 < u.2.1) (lt : u.2.1 < v.2.1)
    (yl : -u.2.1 ≤ y) (ym : y ≤ Y) (yu : Y < -T+9010) (same : e = -1 → y = Y)
    (xl : |(X : ℚ)/2^106| ≤ 6001) (xu : |((X : ℚ)+n)/2^106| ≤ 6001)
    (fields : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) :
    ∃ M P h j i m β : ℤ, M = range405Mesh k ∧
      1 ≤ M ∧ M ≤ 2^24 ∧ M*P = 2^106 ∧ 2^82 ∣ P ∧
      (e = -1 ∨ e = 1) ∧ (e = -1 → m = 0) ∧ 0 < h ∧ 0 ≤ i ∧ 0 ≤ m ∧
      β = 5*k*j-16*M^2*P ∧ -30050*k*M ≤ β ∧ 4*β ≤ 89*M ∧
      |X| ≤ 6001*2^106 ∧ |X+n| ≤ 6001*2^106 ∧
      u = range423State e X ((j-h)*P) ((i-j+h)*P) ∧
      v = range423State e (X+n) (j*P) ((i-j+h+m)*P) ∧
      2^82 < u.2.1 ∧ v.2.1 ≤ 11/10*2^106 ∧ r*v.2.1 ≤ 41/100 := by
  obtain ⟨face, guard, size, cap, speed⟩ := r405DataLimits kl ku hr hR hT
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have rp : 0 < r := by rw [hr]; positivity
  have big : 2^82 < u.2.1 := by linarith only [size, low]
  have tv : r*v.2.1 ≤ r*T := by
    rw [guard]
    exact (mul_le_mul_of_nonneg_left (le_abs_self _) rp.le).trans (bv.2.1.trans hi)
  have top : v.2.1 ≤ T := (mul_le_mul_iff_right₀ rp).mp tv
  have far : MarginState y ∧ MarginState Y := by
    rcases fields with ⟨_, _, hy, _, hY⟩ | ⟨_, hy, _, hY, _⟩ <;>
      rw [← hy, ← hY] <;> exact ⟨r57A cu (by simp), r57A cv (by simp)⟩
  let M := range405Mesh k
  obtain ⟨⟨b, mb, ub⟩, _, _, ⟨P, scale, dvd⟩, _⟩ :=
    compactDyadic_405_scale (M := M) kl ku rfl
  have ml : 1 ≤ M := by rw [mb]; exact one_le_pow₀ (by decide)
  have mu : M ≤ 2^24 := by rw [mb]; exact pow_le_pow_right₀ (by decide) ub
  have hm : 0 < (M : ℚ) := by exact_mod_cast (show 0 < M by omega)
  have rt : R ≤ T := by
    rw [hT]
    exact le_add_of_nonneg_right (by positivity)
  have grid {x : ℚ} (hx : MarginState x) (large : T-9010 ≤ |x|) :
      ∃ z : ℤ, x*M = (z : ℚ) := by
    obtain ⟨z, hz⟩ := (compactDyadic_405_mesh kl ku (show M = range405Mesh k from rfl)
      hx (by rw [← hR]; linarith only [rt, large])).1
    exact ⟨z, (eq_div_iff hm.ne').mp hz⟩
  obtain ⟨l, hl⟩ := grid (x := u.2.1) (r57A cu (by simp))
    (by linarith only [low, le_abs_self u.2.1])
  obtain ⟨j, hj⟩ := grid (x := v.2.1) (r57A cv (by simp))
    (by linarith only [low, lt, le_abs_self v.2.1])
  obtain ⟨a, ha⟩ := grid far.1 (by linarith only [ym, yu, neg_le_abs y])
  obtain ⟨d, hd⟩ := grid far.2 (by linarith only [yu, neg_le_abs Y])
  obtain ⟨bl, bu⟩ := r405DataGuard hk hm scale face hj (low.trans lt) top
  have lj : l < j := by
    have h := mul_lt_mul_of_pos_right lt hm
    rw [hl, hj] at h
    exact_mod_cast h
  have la : -l ≤ a := by
    have h := mul_le_mul_of_nonneg_right yl hm.le
    rw [neg_mul, hl, ha] at h
    exact_mod_cast h
  have ad : a ≤ d := by
    have h := mul_le_mul_of_nonneg_right ym hm.le
    rw [ha, hd] at h
    exact_mod_cast h
  have fixed : e = -1 → d-a = 0 := by
    intro he
    rw [same he, hd] at ha
    exact sub_eq_zero.mpr (by exact_mod_cast ha)
  have side : e = -1 ∨ e = 1 := fields.imp And.left And.left
  have expand {x : ℚ} {z : ℤ} (hx : x*M = (z : ℚ)) :
      x = ((z*P : ℤ) : ℚ)/2^106 := by
    apply (eq_div_iff (by positivity)).mpr
    rw [← show (M : ℚ)*P = 2^106 by exact_mod_cast scale, ← mul_assoc, hx, Int.cast_mul]
  refine ⟨M, P, j-l, j, a+l, d-a, 5*k*j-16*M^2*P, rfl, ml, mu, scale, dvd, side,
    fixed, by omega, by omega, by omega, rfl, bl, bu, r405DataSmall xl,
    r405DataSmall (by rw [Int.cast_add]; exact xu), ?_, ?_, big, top.trans cap,
    tv.trans speed⟩
  · rw [show j-(j-l) = l by omega, show a+l-j+(j-l) = a by omega]
    rcases fields with ⟨he, hx, hy, _, _⟩ | ⟨he, hy, hx, _, _⟩
    · rw [range423State, if_pos he]
      exact Prod.ext hx (Prod.ext (expand hl) (hy.trans (expand ha)))
    · rw [he, range423State, if_neg (by decide)]
      exact Prod.ext (hy.trans (expand ha)) (Prod.ext (expand hl) hx)
  · rw [show a+l-j+(j-l)+(d-a) = d by omega]
    rcases fields with ⟨he, _, _, hx, hy⟩ | ⟨he, _, _, hy, hx⟩
    · rw [range423State, if_pos he, Int.cast_add]
      exact Prod.ext hx (Prod.ext (expand hj) (hy.trans (expand hd)))
    · rw [he, range423State, if_neg (by decide), Int.cast_add]
      exact Prod.ext (hy.trans (expand hd)) (Prod.ext (expand hj) hx)

end NumSpec.Edge
