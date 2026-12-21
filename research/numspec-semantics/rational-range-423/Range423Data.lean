namespace NumSpec.Edge

private theorem r423DataSmall {x : ℤ} (hx : |(x : ℚ)/2^106| ≤ 11) :
    |x| ≤ 11*2^106 := by
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106),
    div_le_iff₀ (by positivity)] at hx
  exact_mod_cast hx

/-- The open upper endpoint is essential. Only the lower bound drops the nonnegative offset. -/
private theorem r423DataGuard {k M P j δ : ℤ} (hd : 0 ≤ δ) {R T t : ℚ}
    (hk : 0 < (k : ℚ)) (hm : 0 < (M : ℚ)) (scale : M*P = 2^106)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+(δ : ℚ)/(5*(k : ℚ)))
    (hj : t*M = (j : ℚ)) (lo : T-25 < t) (hi : t < T) :
    -125*k*M ≤ 5*k*j-16*M^2*P ∧ 5*k*j-16*M^2*P < δ*M := by
  have top : 5*(k : ℚ)*T = 16*2^106+δ := by
    rw [hT, hR, ← add_div, mul_div_cancel₀ _ (by positivity)]
  have bounds : (δ : ℚ)-125*(k : ℚ) < 5*k*t-16*2^106 ∧ 5*k*t-16*2^106 < δ := by
    have pos : 0 < 5*(k : ℚ) := by positivity
    constructor
    · linarith only [top, mul_lt_mul_of_pos_left lo pos]
    · linarith only [top, mul_lt_mul_of_pos_left hi pos]
  have scaled : ((5*k*j-16*M^2*P : ℤ) : ℚ) = (5*k*t-16*2^106)*M := by
    rw [show 16*M^2*P = 16*M*(M*P) by ring, scale]
    push_cast
    rw [← hj]
    ring
  have lower : -125*(k : ℚ)*M ≤ ((5*k*j-16*M^2*P : ℤ) : ℚ) := by
    rw [scaled]
    have nonneg : (0 : ℚ) ≤ δ := by exact_mod_cast hd
    exact mul_le_mul_of_nonneg_right (by linarith only [bounds.1, nonneg]) hm.le
  have upper := mul_lt_mul_of_pos_right bounds.2 hm
  rw [← scaled] at upper
  exact ⟨by exact_mod_cast lower, by exact_mod_cast upper⟩

private theorem r423DataCoords {u v : Triple ℚ} {r c R T y Y : ℚ} {k X n e : ℤ}
    (gridM maxM δ : ℤ) (power : ℕ) {edge : ℚ}
    (hi : c < edge) (kl : 3 ≤ k) (hr : r = (k : ℚ)/2^109) (offset : 0 ≤ δ)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+(δ : ℚ)/(5*(k : ℚ)))
    (limits : 352 < T-50 ∧ T ≤ 11/10*2^106 ∧ r*T = edge ∧ r*T ≤ 41/100)
    (scaling : 1 ≤ gridM ∧ gridM ≤ maxM ∧ gridM ∣ maxM ∧
      ∃ P : ℤ, gridM*P = 2^106 ∧ 2^power ∣ P)
    (mesh : ∀ {x : ℚ}, MarginState x → T-50 ≤ |x| → ∃ z : ℤ, x = (z : ℚ)/gridM)
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v) (bv : inBox r c v)
    (low : T-25 < u.2.1) (lt : u.2.1 < v.2.1)
    (yl : -u.2.1 ≤ y) (ym : y ≤ Y) (yu : Y < -T+50) (same : e = -1 → y = Y)
    (xl : |(X : ℚ)/2^106| ≤ 11) (xu : |((X : ℚ)+n)/2^106| ≤ 11)
    (fields : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) :
    ∃ M P h j i m β : ℤ, M = gridM ∧
      1 ≤ M ∧ M ≤ maxM ∧ M*P = 2^106 ∧ 2^power ∣ P ∧
      (e = -1 ∨ e = 1) ∧ (e = -1 → m = 0) ∧ 0 < h ∧ 0 ≤ i ∧ 0 ≤ m ∧
      β = 5*k*j-16*M^2*P ∧ -125*k*M ≤ β ∧ β < δ*M ∧
      |X| ≤ 11*2^106 ∧ |X+n| ≤ 11*2^106 ∧
      u = range423State e X ((j-h)*P) ((i-j+h)*P) ∧
      v = range423State e (X+n) (j*P) ((i-j+h+m)*P) ∧
      352 < u.2.1 ∧ v.2.1 ≤ 11/10*2^106 ∧ r*v.2.1 ≤ 41/100 := by
  obtain ⟨size, cap, guard, speed⟩ := limits
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have rp : 0 < r := by rw [hr]; positivity
  have big : 352 < u.2.1 := by linarith only [size, low]
  have tv : r*v.2.1 < r*T := by
    rw [guard]
    exact (mul_le_mul_of_nonneg_left (le_abs_self _) rp.le).trans_lt (bv.2.1.trans_lt hi)
  have top : v.2.1 < T := (mul_lt_mul_iff_right₀ rp).mp tv
  have far : MarginState y ∧ MarginState Y := by
    rcases fields with ⟨_, _, hy, _, hY⟩ | ⟨_, hy, _, hY, _⟩ <;>
      rw [← hy, ← hY] <;> exact ⟨r57A cu (by simp), r57A cv (by simp)⟩
  let M := gridM
  obtain ⟨ml, mu, _, P, scale, dvd⟩ := scaling
  have hm : 0 < (M : ℚ) := by exact_mod_cast (show 0 < M by omega)
  have grid {x : ℚ} (hx : MarginState x) (large : T-50 ≤ |x|) :
      ∃ z : ℤ, x*M = (z : ℚ) := by
    obtain ⟨z, hz⟩ := mesh hx large
    exact ⟨z, (eq_div_iff hm.ne').mp hz⟩
  obtain ⟨l, hl⟩ := grid (x := u.2.1) (r57A cu (by simp))
    (by linarith only [low, le_abs_self u.2.1])
  obtain ⟨j, hj⟩ := grid (x := v.2.1) (r57A cv (by simp))
    (by linarith only [low, lt, le_abs_self v.2.1])
  obtain ⟨a, ha⟩ := grid far.1 (by linarith only [ym, yu, neg_le_abs y])
  obtain ⟨d, hd⟩ := grid far.2 (by linarith only [yu, neg_le_abs Y])
  obtain ⟨bl, bu⟩ := r423DataGuard offset hk hm scale hR hT hj (low.trans lt) top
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
    fixed, by omega, by omega, by omega, rfl, bl, bu, r423DataSmall xl,
    r423DataSmall (by rw [Int.cast_add]; exact xu), ?_, ?_, big, top.le.trans cap,
    tv.le.trans speed⟩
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

theorem compactDyadic_423_data {u v : Triple ℚ} {r c R T y Y : ℚ} {k X n e : ℤ}
    (hi : c < first428E + 2*first428Step)
    (kl : 3 ≤ k) (ku : k ≤ 204) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+41/(5*(k : ℚ)))
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v) (bv : inBox r c v)
    (low : T-25 < u.2.1) (lt : u.2.1 < v.2.1)
    (yl : -u.2.1 ≤ y) (ym : y ≤ Y) (yu : Y < -T+50) (same : e = -1 → y = Y)
    (xl : |(X : ℚ)/2^106| ≤ 11) (xu : |((X : ℚ)+n)/2^106| ≤ 11)
    (fields : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) :
    ∃ M P h j i m β : ℤ, M = range423Mesh k ∧
      1 ≤ M ∧ M ≤ 64 ∧ M*P = 2^106 ∧ 2^100 ∣ P ∧
      (e = -1 ∨ e = 1) ∧ (e = -1 → m = 0) ∧ 0 < h ∧ 0 ≤ i ∧ 0 ≤ m ∧
      β = 5*k*j-16*M^2*P ∧ -125*k*M ≤ β ∧ β < 41*M ∧
      |X| ≤ 11*2^106 ∧ |X+n| ≤ 11*2^106 ∧
      u = range423State e X ((j-h)*P) ((i-j+h)*P) ∧
      v = range423State e (X+n) (j*P) ((i-j+h+m)*P) ∧
      352 < u.2.1 ∧ v.2.1 ≤ 11/10*2^106 ∧ r*v.2.1 ≤ 41/100 := by
  exact r423DataCoords (range423Mesh k) 64 41 100 hi kl hr (by decide) hR
    (by simpa only [Int.cast_ofNat] using hT) (compactDyadic_423_limits kl ku hr hR hT)
    (compactDyadic_423_scale kl ku rfl)
    (fun hx large => (compactDyadic_423_mesh kl ku rfl hR hT hx large).1)
    cu cv bv low lt yl ym yu same xl xu fields

theorem compactDyadic_422_data {u v : Triple ℚ} {r c R T y Y : ℚ} {k X n e : ℤ}
    (hi : c < first428E + first428Step)
    (kl : 3 ≤ k) (ku : k ≤ 409) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+26/(5*(k : ℚ)))
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v) (bv : inBox r c v)
    (low : T-25 < u.2.1) (lt : u.2.1 < v.2.1)
    (yl : -u.2.1 ≤ y) (ym : y ≤ Y) (yu : Y < -T+50) (same : e = -1 → y = Y)
    (xl : |(X : ℚ)/2^106| ≤ 11) (xu : |((X : ℚ)+n)/2^106| ≤ 11)
    (fields : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) :
    ∃ M P h j i m β : ℤ, M = range422Mesh k ∧
      1 ≤ M ∧ M ≤ 128 ∧ M*P = 2^106 ∧ 2^99 ∣ P ∧
      (e = -1 ∨ e = 1) ∧ (e = -1 → m = 0) ∧ 0 < h ∧ 0 ≤ i ∧ 0 ≤ m ∧
      β = 5*k*j-16*M^2*P ∧ -125*k*M ≤ β ∧ β < 26*M ∧
      |X| ≤ 11*2^106 ∧ |X+n| ≤ 11*2^106 ∧
      u = range423State e X ((j-h)*P) ((i-j+h)*P) ∧
      v = range423State e (X+n) (j*P) ((i-j+h+m)*P) ∧
      352 < u.2.1 ∧ v.2.1 ≤ 11/10*2^106 ∧ r*v.2.1 ≤ 41/100 ∧ (n = 5 → |X| ≤ 10^32+5) := by
  have five : n = 5 → |X| ≤ 10^32+5 := by
    intro hn
    have small : MarginState ((X : ℚ)/2^106) ∧ MarginState (((X : ℚ)+n)/2^106) := by
      rcases fields with ⟨_, hx, _, hX, _⟩ | ⟨_, _, hx, _, hX⟩ <;>
        rw [← hx, ← hX] <;> exact ⟨r57A cu (by simp), r57A cv (by simp)⟩
    by_cases odd : X % 2 = 1
    · have bound := r424ParityNum small.1 (div_mul_cancel₀ _ (by positivity)) odd
      omega
    · have bound := r424ParityNum (X := X+n) small.2
        (by rw [Int.cast_add, div_mul_cancel₀ _ (by positivity)]) (by omega)
      rw [abs_lt] at bound
      rw [abs_le]
      omega
  obtain ⟨M, P, h, j, i, m, β, hm, ml, mu, scale, dvd, side, fixed, hp, ip, mp,
    eq, bl, bu, xl', xu', hu, hv, big, cap, speed⟩ :=
    r423DataCoords (range422Mesh k) 128 26 99 hi kl hr (by decide) hR
      (by simpa only [Int.cast_ofNat] using hT) (compactDyadic_422_limits kl ku hr hR hT)
      (compactDyadic_422_scale kl ku rfl)
      (fun hx large => (compactDyadic_422_mesh kl ku rfl hR hT hx large).1)
      cu cv bv low lt yl ym yu same xl xu fields
  exact ⟨M, P, h, j, i, m, β, hm, ml, mu, scale, dvd, side, fixed, hp, ip, mp,
    eq, bl, bu, xl', xu', hu, hv, big, cap, speed, five⟩

end NumSpec.Edge
