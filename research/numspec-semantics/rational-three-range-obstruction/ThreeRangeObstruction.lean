namespace NumSpec.Edge

private theorem threeRangeObsZero {a b n X e h B Q A R : ℤ}
    (hh : h = b-a) (side : e = -1 ∨ e = 1) (hq : Q = h*B-e*n)
    (hr : R = 5*h^2+n^2*(A+e*h*(22+15*(a+b)))) (small : |R| < Q)
    (gap : A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X = -5) : R = 0 := by
  have id : h^2*(A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X+5)-R =
      Q*(A*(h*B+e*n)+2*n*h*(11+15*b)+30*h^2*X) := by
    rw [hr, hq, hh]
    rcases side with rfl | rfl <;> ring
  have dvd : Q ∣ R := by
    refine ⟨-(A*(h*B+e*n)+2*n*h*(11+15*b)+30*h^2*X), ?_⟩
    rw [gap] at id
    rw [mul_neg, ← id]
    ring
  rw [abs_lt] at small
  exact Int.eq_zero_of_dvd_of_natAbs_lt_natAbs dvd (by omega)

private theorem threeRangeObsScale {h n t : ℤ} (np : 0 < n)
    (eq : 5*h^2 = n^2*t) : n ∣ h := by
  have squares : n^2 ∣ (5*h)^2 := ⟨5*t, by
    calc
      (5*h)^2 = 5*(5*h^2) := by ring
      _ = n^2*(5*t) := by rw [eq]; ring⟩
  obtain ⟨z, hz⟩ := (Int.pow_dvd_pow_iff (by decide : 2 ≠ 0)).mp squares
  have hz2 : z^2 = 5*t := by
    apply mul_left_cancel₀ (pow_ne_zero 2 np.ne')
    rw [← mul_pow, ← hz]
    calc
      (5*h)^2 = 5*(5*h^2) := by ring
      _ = n^2*(5*t) := by rw [eq]; ring
  have mod : z^2 % 5 = 0 := by rw [hz2]; omega
  rw [sq, Int.mul_emod] at mod
  have dz : 5 ∣ z := by
    have : z%5 = 0 ∨ z%5 = 1 ∨ z%5 = 2 ∨ z%5 = 3 ∨ z%5 = 4 := by omega
    rcases this with r | r | r | r | r <;> rw [r] at mod <;> omega
  obtain ⟨w, hw⟩ := dz
  refine ⟨w, mul_left_cancel₀ (by decide : (5 : ℤ) ≠ 0) ?_⟩
  rw [hz, hw]
  ring

private theorem threeRangeObsFactor {a b n X e h w B Q A : ℤ}
    (hh : h = b-a) (hw : h = n*w) (wp : 0 < w) (side : e = -1 ∨ e = 1)
    (hq : Q = h*B-e*n) (qp : 0 < Q)
    (form : A = -e*h*(22+15*(a+b))-5*w^2)
    (gap : A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X = -5) :
    30*h*X = -A*B+5*w*(e-3*n^2) ∧
    30*n*X = B*(e*n*(22+15*(a+b))+5*w)+5*(e-3*n^2) := by
  have id : Q*(30*h*X-(-A*B+5*w*(e-3*n^2))) =
      h*(A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X+5) := by
    rw [form, hq, show a = b-h by omega, hw]
    rcases side with rfl | rfl <;> ring
  rw [gap, show (-5:ℤ)+5 = 0 by decide, mul_zero] at id
  have first := sub_eq_zero.mp ((mul_eq_zero.mp id).resolve_left qp.ne')
  refine ⟨first, mul_left_cancel₀ wp.ne' ?_⟩
  rw [show w*(30*n*X) = 30*h*X by rw [hw]; ring, first, form, hw]
  ring

private theorem threeRangeObsRight {a b n w X B : ℤ} (hb : B = 2^106)
    (prod : (n*w)%3 = 1)
    (eq : 30*n*X = B*(1*n*(22+15*(a+b))+5*w)+5*(1-3*n^2)) : False := by
  rw [Int.mul_emod] at prod
  have same : n%3 = w%3 := by
    have rn : n%3 = 0 ∨ n%3 = 1 ∨ n%3 = 2 := by omega
    have rw' : w%3 = 0 ∨ w%3 = 1 ∨ w%3 = 2 := by omega
    rcases rn with r | r | r <;> rcases rw' with s | s | s <;>
      rw [r, s] at prod <;> omega
  obtain ⟨k, hk⟩ : ∃ k : ℤ, B = 15*k+4 := ⟨B/15, by rw [hb]; decide⟩
  rw [hk] at eq
  ring_nf at eq
  omega

private theorem threeRangeObsDivisor {w : ℤ} (wp : 0 < w) (dvd : w ∣ 160)
    (r3 : (5*w)%3 = 1) (r5 : w%5 = 1) : False := by
  obtain ⟨y, hy⟩ := dvd
  have lo : 11 ≤ w := by omega
  have yp : 0 < y := pos_of_mul_pos_right (by omega : 0 < w*y) wp.le
  have bound := mul_le_mul_of_nonneg_right lo yp.le
  have rem : (w*y)%15 = 10 := by omega
  rw [Int.mul_emod, show w%15 = 11 by omega] at rem
  have five : y = 5 := by omega
  rw [five] at hy
  omega

private theorem threeRangeObsLeft {a b c n w X B A : ℤ} (hb : B = 2^106)
    (np : 0 < n) (wp : 0 < w) (prod : (n*w)%3 = 1) (dn : 5 ∣ n)
    (ha : A = 30*(n*w)*(c-2*(a+b))-110*(n*w)+15*0*(2*b+c+c)+32*n)
    (form : A = -(-1)*(n*w)*(22+15*(a+b))-5*w^2)
    (eq : 30*n*X = B*(-1*n*(22+15*(a+b))+5*w)+5*(-1-3*n^2)) : False := by
  let D := 22+15*(a+b)
  let t := 30*(c-2*(a+b))-110
  have rel : n*w*t+32*n = n*w*D-5*w^2 := by
    calc
      _ = A := by rw [ha]; dsimp [t]; ring
      _ = _ := by rw [form]; dsimp [D]; ring
  have ds : n ∣ 5*w^2 := ⟨w*D-w*t-32, by
    calc
      _ = n*w*D-(n*w*D-5*w^2) := by ring
      _ = _ := by rw [← rel]; ring⟩
  have dl : n ∣ 5*(w*B-1) := ⟨30*X+B*D+15*n, by
    symm
    calc
      _ = 30*n*X+n*B*D+15*n^2 := by ring
      _ = _ := by rw [eq]; dsimp [D]; ring⟩
  have five : n ∣ 5 := by
    rw [show (5 : ℤ) = 5*w^2*B^2-5*(w*B-1)*(w*B+1) by ring]
    exact dvd_sub (dvd_mul_of_dvd_left ds _) (dvd_mul_of_dvd_left dl _)
  have hn := le_antisymm (Int.le_of_dvd (by decide) five) (Int.le_of_dvd np dn)
  subst n
  have dw : w ∣ 160 := ⟨5*D-5*t-5*w, by
    calc
      (160 : ℤ) = (5*w*t+32*5)-5*w*t := by ring
      _ = _ := by rw [rel]; ring⟩
  apply threeRangeObsDivisor wp dw prod
  obtain ⟨k, hk⟩ : ∃ k : ℤ, B = 15*k+4 := ⟨B/15, by rw [hb]; decide⟩
  rw [hk] at eq
  ring_nf at eq
  omega

theorem compactDyadic_three_range_obstruction {a b c d n X e h m B Q A R : ℤ}
    (hb : B = 2^106) (hh : h = b-a) (hm : m = d-c)
    (hp : 0 < h) (np : 0 < n) (side : e = -1 ∨ e = 1)
    (fixed : e = -1 → m = 0)
    (hq : Q = h*B-e*n)
    (ha : A = 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n)
    (hr : R = 5*h^2+n^2*(A+e*h*(22+15*(a+b))))
    (small : |R| < Q) :
    A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X ≠ -5 := by
  intro gap
  have qp := lt_of_le_of_lt (abs_nonneg R) small
  have zero := threeRangeObsZero hh side hq hr small gap
  have eq : 5*h^2 = n^2*(-(A+e*h*(22+15*(a+b)))) := by
    rw [mul_neg]
    omega
  obtain ⟨w, hw⟩ := threeRangeObsScale np eq
  have wp := pos_of_mul_pos_right (hw ▸ hp : 0 < n*w) np.le
  have form : A = -e*h*(22+15*(a+b))-5*w^2 := by
    have cancel : 5*w^2 = -(A+e*h*(22+15*(a+b))) := by
      apply mul_left_cancel₀ (pow_ne_zero 2 np.ne')
      rw [← eq, hw]
      ring
    rw [neg_mul, neg_mul]
    omega
  obtain ⟨first, second⟩ := threeRangeObsFactor hh hw wp side hq qp form gap
  obtain ⟨k, hk⟩ : ∃ k : ℤ, B = 15*k+4 := ⟨B/15, by rw [hb]; decide⟩
  have prod : (n*w)%3 = 1 := by
    rw [← hw]
    rw [ha, hk] at gap
    clear * - gap h
    ring_nf at gap
    omega
  rcases side with rfl | rfl
  · have dn : 5 ∣ n := by
      rw [ha, hk] at first
      clear * - first n
      ring_nf at first
      omega
    have mz := fixed rfl
    rw [mz, show d = c by omega, hw] at ha
    rw [hw] at form
    exact threeRangeObsLeft hb np wp prod dn ha form second
  · exact threeRangeObsRight hb prod second

end NumSpec.Edge
