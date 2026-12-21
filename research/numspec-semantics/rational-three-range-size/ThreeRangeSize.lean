namespace NumSpec.Edge

-- Pair the equal weights before bounding the fifth power.
private theorem threeRangeSizeMean {u v z T : ℤ} (hu : 0 ≤ u) (hv : 0 ≤ v)
    (hz : 0 ≤ z) (total : 2*u+2*v+z = T) :
    5^5*u^2*v^2*z ≤ T^5 := by
  let x := 5*(u+v)
  let M := 2*T
  have hx : 0 ≤ x := by unfold x; positivity
  have hT : 0 ≤ T := by rw [← total]; positivity
  have hm : 0 ≤ M := by unfold M; positivity
  have pair : 100*u*v ≤ x^2 := by
    unfold x
    linarith only [sq_nonneg (u-v)]
  have last : 10*z = 5*M-4*x := by
    unfold M x
    linarith only [total]
  apply le_of_mul_le_mul_left _ (by decide : (0 : ℤ) < 2^5)
  calc
    2^5*(5^5*u^2*v^2*z) = (100*u*v)^2*(10*z) := by ring
    _ ≤ (x^2)^2*(10*z) :=
      mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (by positivity) pair 2) (by positivity)
    _ = x^4*(5*M-4*x) := by rw [last]; ring
    _ ≤ x^4*(5*M-4*x)+(M-x)^2*(M^3+2*M^2*x+3*M*x^2+4*x^3) :=
      le_add_of_nonneg_right (by positivity)
    _ = M^5 := by ring
    _ = 2^5*T^5 := mul_pow 2 T 5

private theorem threeRangeSizeScale {n u v t T : ℤ} (np : 0 ≤ n) (tp : 0 ≤ t)
    (cost : 1066*25*6*n ≤ 1000*u*v)
    (mean : 5^5*u^2*v^2*(14*t) ≤ T^5) :
    (5^5*(1066*25*6)^2*14)*(15*n^2*t) ≤ 15*1000^2*T^5 := by
  calc
    _ = (15*5^5)*((1066*25*6*n)^2*(14*t)) := by ring
    _ ≤ (15*5^5)*((1000*u*v)^2*(14*t)) := by
      apply mul_le_mul_of_nonneg_left _ (by decide)
      exact mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (by positivity) cost 2) (by positivity)
    _ = 15*1000^2*(5^5*u^2*v^2*(14*t)) := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left mean (by decide)

private theorem threeRangeSizeCap {K B n h : ℤ} (hb : B = 2^106) (hk : K = 1027000)
    (hp : 0 < h) (ht : h < 2*K) (np : 0 ≤ n)
    (cost : 1066*n ≤ 1000*h*(5*K+5-3*h)) :
    10*K+15*n^2*(2*K+11-h) < B-3*K^2 := by
  have room : 0 ≤ 5*K+5-3*h := by
    apply le_of_mul_le_mul_left _ (show 0 < 1000*h by positivity)
    rw [mul_zero]
    exact le_trans (by positivity) cost
  let u := 25*h
  let v := 6*(5*K+7-3*h)
  have tp : 0 ≤ 2*K+11-h := by omega
  have scaled : 1066*25*6*n ≤ 1000*u*v := by
    unfold u v
    linarith only [cost, hp]
  have mean := threeRangeSizeMean (u := u) (v := v) (z := 14*(2*K+11-h))
    (T := 88*K+238) (by unfold u; positivity) (by unfold v; omega)
    (by positivity) (by unfold u v; ring)
  let D : ℤ := 5^5*(1066*25*6)^2*14
  apply lt_of_mul_lt_mul_left _ (show 0 ≤ D by decide +kernel)
  rw [mul_add]
  exact (add_le_add_right (threeRangeSizeScale np tp scaled mean) (D*(10*K))).trans_lt
    (by unfold D; rw [hk, hb]; decide +kernel)

private theorem threeRangeSizeGap {x y z w : ℤ} (gap : |x+y-z+w| ≤ 10) :
    |x| ≤ 10+|y|+|z|+|w| := by
  obtain ⟨lo, hi⟩ := abs_le.mp gap
  apply abs_le.mpr
  constructor
  · linarith only [lo, le_abs_self y, neg_le_abs z, le_abs_self w]
  · linarith only [hi, neg_le_abs y, le_abs_self z, neg_le_abs w]

private theorem threeRangeSizeA {b n X e h B K Q A N : ℤ}
    (hb : B = 2^106) (hk : K = 1027000) (hn : N = 3*K^2)
    (hp : 0 < h) (np : 0 ≤ n) (nt : n < N) (he : |e| = 1)
    (top : |b| ≤ K) (small : |X| ≤ 3*B) (bound : |Q| ≤ h*(B+N))
    (gap : |A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X| ≤ 10) :
    |A| < 91*h := by
  have bp : 0 < B := by rw [hb]; decide +kernel
  have nn := np.trans nt.le
  have one : 1 ≤ h := hp
  have coeff : |11+15*b| ≤ 11+15*K := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_of_nonneg (by decide : (0 : ℤ) ≤ 11),
      abs_of_nonneg (by decide : (0 : ℤ) ≤ 15)]
    exact add_le_add_right (mul_le_mul_of_nonneg_left top (by decide)) _
  have aux := threeRangeSizeGap gap
  simp only [abs_mul, abs_of_nonneg bp.le, abs_of_nonneg np,
    abs_of_nonneg (sq_nonneg B), abs_of_nonneg (sq_nonneg n),
    he, mul_one, abs_of_nonneg (by decide : (0 : ℤ) ≤ 2),
    abs_of_nonneg (by decide : (0 : ℤ) ≤ 15), abs_of_nonneg (by decide : (0 : ℤ) ≤ 30)] at aux
  have linear : 2*n*|11+15*b| * B ≤ 2*N*(11+15*K)*B := by
    apply mul_le_mul_of_nonneg_right _ bp.le
    exact mul_le_mul (mul_le_mul_of_nonneg_left nt.le (by decide)) coeff
      (abs_nonneg _) (by positivity)
  have quad := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ np nt.le 2)
    (by decide : (0 : ℤ) ≤ 15)
  have motion : 30*|Q| * |X| ≤ 30*(h*(B+N))*(3*B) :=
    mul_le_mul (mul_le_mul_of_nonneg_left bound (by decide)) small (abs_nonneg _) (by positivity)
  have base : 0 ≤ 10 + 2*N*(11+15*K)*B + 15*N^2 := by
    rw [hn, hk, hb]
    decide +kernel
  have near : 10 + 2*N*(11+15*K)*B + 15*N^2 + 90*(B+N)*B < 91*B^2 := by
    rw [hn, hk, hb]
    decide +kernel
  apply lt_of_mul_lt_mul_right _ (sq_nonneg B)
  calc
    _ ≤ _ := aux
    _ ≤ 10 + 2*N*(11+15*K)*B + 15*N^2 + 30*(h*(B+N))*(3*B) :=
      add_le_add (add_le_add (add_le_add_right linear _) quad) motion
    _ ≤ h*(10 + 2*N*(11+15*K)*B + 15*N^2) + 30*(h*(B+N))*(3*B) :=
      add_le_add_left (le_mul_of_one_le_left base one) _
    _ = h*(10 + 2*N*(11+15*K)*B + 15*N^2 + 90*(B+N)*B) := by ring
    _ < h*(91*B^2) := mul_lt_mul_of_pos_left near hp
    _ = 91*h*B^2 := by ring

private theorem threeRangeSizeR {a b n e h K A R : ℤ}
    (hp : 0 < h) (ht : h < 2*K) (he : |e| = 1) (sum : |a+b| ≤ 2*K-h)
    (ha : |A| < 91*h) (hr : R = 5*h^2+n^2*(A+e*h*(22+15*(a+b)))) :
    |R| ≤ h*(10*K+15*n^2*(2*K+11-h)) := by
  have coeff : |22+15*(a+b)| ≤ 22+15*(2*K-h) := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_of_nonneg (by decide : (0 : ℤ) ≤ 22),
      abs_of_nonneg (by decide : (0 : ℤ) ≤ 15)]
    exact add_le_add_right (mul_le_mul_of_nonneg_left sum (by decide)) _
  have inner : |A+e*h*(22+15*(a+b))| ≤ h*(15*(2*K+11-h)) := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul e, he, one_mul, abs_of_pos hp]
    exact (add_le_add ha.le (mul_le_mul_of_nonneg_left coeff hp.le)).trans
      (by linarith only [hp])
  rw [hr]
  apply (abs_add_le _ _).trans
  rw [abs_of_nonneg (show 0 ≤ 5*h^2 by positivity), abs_mul, abs_of_nonneg (sq_nonneg n)]
  have first : 5*h^2 ≤ h*(10*K) := by
    linarith only [mul_le_mul_of_nonneg_left ht.le hp.le]
  exact (add_le_add first (mul_le_mul_of_nonneg_left inner (sq_nonneg n))).trans_eq (by ring)

theorem compactDyadic_three_range_size {a b n X e h B K Q A R : ℤ}
    (hb : B = 2^106) (hk : K = 1027000)
    (hp : 0 < h) (ht : h < 2*K) (np : 0 ≤ n) (nt : n < 3*K^2)
    (cost : 1066*n ≤ 1000*h*(5*K+5-3*h))
    (side : e = -1 ∨ e = 1) (top : |b| ≤ K) (sum : |a+b| ≤ 2*K-h)
    (small : |X| ≤ 3*B) (hq : Q = h*B-e*n)
    (hr : R = 5*h^2+n^2*(A+e*h*(22+15*(a+b))))
    (gap : |A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X| ≤ 10) :
    |R| < Q := by
  have he : |e| = 1 := by rcases side with rfl | rfl <;> decide
  have en : |e*n| ≤ h*(3*K^2) := by
    rw [abs_mul, he, one_mul, abs_of_nonneg np]
    exact nt.le.trans (le_mul_of_one_le_left (np.trans nt.le) hp)
  have lower : h*(B-3*K^2) ≤ Q := by
    rw [hq, mul_sub]
    exact sub_le_sub_left ((le_abs_self _).trans en) _
  have bound : |Q| ≤ h*(B+3*K^2) := by
    have bp : 0 ≤ B := by rw [hb]; decide +kernel
    rw [hq, mul_add]
    apply (abs_sub _ _).trans
    rw [abs_of_nonneg (mul_nonneg hp.le bp)]
    exact add_le_add_right en _
  have ha := threeRangeSizeA hb hk rfl hp np nt he top small bound gap
  exact (threeRangeSizeR hp ht he sum ha hr).trans_lt
    ((mul_lt_mul_of_pos_left (threeRangeSizeCap hb hk hp ht np cost) hp).trans_le lower)

end NumSpec.Edge
