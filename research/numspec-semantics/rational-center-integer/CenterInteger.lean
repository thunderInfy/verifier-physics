namespace NumSpec.Edge

/-- Rounded step change with one rounding of each exact interface flux. -/
def center214GridStep (p : ℕ) (r a b c : ℚ) : ℚ :=
  RN p (r * RN p (RN p (eval b c Paper.localFlux) - RN p (eval a b Paper.localFlux)))

private theorem grid214_left {p : ℕ} (hp : 214 ≤ p) {a b : ℚ}
    (ia : ∃ n : ℤ, a = (n : ℚ)) (ib : ∃ n : ℤ, b = (n : ℚ))
    (form : eval a b Paper.localFlux = ((a+b)^2 - 2*b^2)/4)
    (size : |eval a b Paper.localFlux| ≤ b^2/2) (cap : 2*b^2 < 2^214) :
    RN p (eval a b Paper.localFlux) = eval a b Paper.localFlux := by
  obtain ⟨i, hi⟩ := ia
  obtain ⟨j, hj⟩ := ib
  let n := (i+j)^2 - 2*j^2
  have repr : eval a b Paper.localFlux * 2^2 = (n : ℚ) := by
    rw [form, hi, hj]
    unfold n
    push_cast
    ring
  have small : (n.natAbs : ℚ) < 2^214 := by
    rw [Nat.cast_natAbs, Int.cast_abs, ← repr, abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 2^2)]
    linarith only [size, cap]
  have hn : n.natAbs < 2^214 := by exact_mod_cast small
  rw [(eq_div_iff (by norm_num : (2 : ℚ)^2 ≠ 0)).mpr repr]
  exact RN_fixed_scaled_int (by omega) n 2
    (hn.trans_le (Nat.pow_le_pow_right (by decide) hp))

private theorem grid214_cost {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x : ℚ} {k : ℤ}, |x| ≤ (2 : ℚ)^k →
      |RN p x - x| ≤ (2 : ℚ)^(k - (p : ℤ) - 1))
    {t : ℚ} (ht : 0 < t) (hi : t ≤ 102/100 * (10 : ℚ)^32) :
    2*t^2 < 2^214 ∧ ∃ q : ℚ, q ≤ 1/2 ∧ (t ≤ 70/100 * 10^32 → q ≤ 1/4) ∧
      ∀ x : ℚ, |x| ≤ 2*t^2 + 1 → |RN p x - x| ≤ q := by
  have big : 2*t^2 + 1 ≤ 2^214 := by
    linarith only [pow_le_pow_left₀ ht.le hi 2]
  refine ⟨by linarith only [big], ?_⟩
  by_cases cut : t ≤ 70/100 * 10^32
  · refine ⟨1/4, by norm_num, fun _ => le_rfl, ?_⟩
    intro x hx
    have small : 2*t^2 + 1 ≤ 2^213 := by
      linarith only [pow_le_pow_left₀ ht.le cut 2]
    apply (err (k := 213) (hx.trans small)).trans
    apply (zpow_le_zpow_right₀ (by norm_num : (1 : ℚ) ≤ 2)
      (by omega : 213 - (p : ℤ) - 1 ≤ -2)).trans
    norm_num
  · refine ⟨1/2, le_rfl, fun h => (cut h).elim, ?_⟩
    intro x hx
    apply (err (k := 214) (hx.trans big)).trans
    apply (zpow_le_zpow_right₀ (by norm_num : (1 : ℚ) ≤ 2)
      (by omega : 214 - (p : ℤ) - 1 ≤ -1)).trans
    norm_num

private theorem grid214_endpoint {p : ℕ} (hp : 214 ≤ p) {t a b c q : ℚ}
    (ht : 10^28 < t) (cap : 2*t^2 < 2^214)
    (ia : ∃ n : ℤ, a = (n : ℚ)) (ib : ∃ n : ℤ, b = (n : ℚ))
    (high : 99/100*t < b) (bt : b ≤ t)
    (left : a < -(99/100)*t) (right : c < -(99/100)*t)
    (ba : |a| ≤ b) (bc : |c| ≤ b) (hq : q ≤ 1/2)
    (cost : ∀ x : ℚ, |x| ≤ 2*t^2 + 1 → |RN p x - x| ≤ q) :
    let L := eval a b Paper.localFlux
    let R := eval b c Paper.localFlux
    let D := RN p (RN p R - RN p L)
    |D - (R-L)| ≤ 2*q ∧ 19/10*t^2 ≤ D ∧ D ≤ 201/100*t^2 := by
  intro L R D
  have pos : 0 < t := by linarith only [ht]
  have hb := (abs_nonneg a).trans ba
  have bs := pow_le_pow_left₀ hb bt 2
  have fl : L = ((a+b)^2 - 2*b^2)/4 := by
    unfold L
    rw [local_eval, g_flip, threeG, abs_of_nonneg hb, max_eq_left ba]
    ring
  have fr : R = ((b-c)^2 + 2*b^2)/4 := by
    unfold R
    rw [local_eval, threeG, abs_of_nonneg hb, max_eq_left bc]
    ring
  have al : 0 ≤ a+b := by linarith only [(abs_le.mp ba).1]
  have au : a+b ≤ t/100 := by linarith only [bt, left]
  have cl : 198/100*t ≤ b-c := by linarith only [high, right]
  have cu : b-c ≤ 2*t := by linarith only [bt, (abs_le.mp bc).1]
  have asq := pow_le_pow_left₀ al au 2
  have low := pow_le_pow_left₀ (by positivity) high.le 2
  have ls : |L| ≤ b^2/2 := by
    rw [abs_le]
    constructor
    · linarith only [fl, sq_nonneg (a+b)]
    · linarith only [fl, asq, low, sq_nonneg t]
  have rs : |R| ≤ 3/2*t^2 := by
    rw [abs_le]
    constructor
    · linarith only [fr, sq_nonneg (b-c), sq_nonneg b, sq_nonneg t]
    · linarith only [fr, bs, pow_le_pow_left₀ (by linarith only [cl, pos]) cu 2]
  have fixed : RN p L = L := grid214_left hp ia ib fl ls (by linarith only [bs, cap])
  have er := cost R (by linarith only [rs, sq_nonneg t])
  have ed := cost (RN p R - L) (by
    apply (abs_sub _ _).trans
    have tri := abs_add_le (RN p R - R) R
    rw [sub_add_cancel] at tri
    linarith only [tri, er, hq, rs, ls, bs])
  have dist : |D - (R-L)| ≤ 2*q := by
    unfold D
    rw [fixed, abs_le]
    constructor <;> linarith only [(abs_le.mp er).1, (abs_le.mp er).2,
      (abs_le.mp ed).1, (abs_le.mp ed).2]
  have large := pow_le_pow_left₀ (by positivity) ht.le 2
  refine ⟨dist, ?_, ?_⟩
  · linarith only [(abs_le.mp dist).1, hq, large, fl, fr, asq, low,
      pow_le_pow_left₀ (by positivity) cl 2]
  · linarith only [(abs_le.mp dist).2, hq, large, (abs_le.mp rs).2, (abs_le.mp ls).1, bs]

private theorem grid214_product {p : ℕ} (hp : 214 ≤ p) {r t d : ℚ} (hr : 0 < r)
    (hd : 19/10*t^2 ≤ d ∧ d ≤ 201/100*t^2) :
    |RN p (r*d) - r*d| ≤ r * (t^2 / 10^64) := by
  have pos : 0 ≤ d := le_trans (by positivity) hd.1
  have rel := RN_relative p (by omega) (r*d)
  rw [abs_of_nonneg (mul_nonneg hr.le pos)] at rel
  apply rel.trans
  have unit : 1 / (2 : ℚ)^p ≤ 1 / 2^214 :=
    one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by norm_num) hp)
  rw [← mul_assoc, mul_comm _ r, mul_assoc]
  apply mul_le_mul_of_nonneg_left _ hr.le
  apply (mul_le_mul_of_nonneg_right unit pos).trans
  linarith only [hd.2, sq_nonneg t]

private theorem grid214_binade {r t d : ℚ} (hr : 0 < r)
    (big : 70/100 * 10^32 < t) (hi : t ≤ 102/100 * 10^32)
    (tight : 99/100 < 3*t*r) (box : r*t ≤ 1/3)
    (hd : 19/10*t^2 ≤ d ∧ d ≤ 201/100*t^2) :
    (2 : ℚ)^105 ≤ r*d ∧ r*d < (2 : ℚ)^106 := by
  have ht : 0 < t := by linarith only [big]
  constructor
  · linarith only [big, mul_le_mul_of_nonneg_left hd.1 hr.le,
      mul_le_mul_of_nonneg_right tight.le ht.le]
  · linarith only [hi, mul_le_mul_of_nonneg_left hd.2 hr.le,
      mul_le_mul_of_nonneg_right box ht.le]

private theorem grid214_compare {p : ℕ} (hp : 214 ≤ p)
    (bin : ∀ {x y h : ℚ}, (2 : ℚ)^105 ≤ x → x < (2 : ℚ)^106 →
      (2 : ℚ)^105 ≤ y → y < (2 : ℚ)^106 → y-x ≤ h →
      (∃ n : ℤ, h = (n : ℚ)) → RN p y - RN p x ≤ h)
    {r t h x y q : ℚ} (hr : 0 < r) (box : r*t ≤ 1/3)
    (ht : 0 < t) (hi : t ≤ 102/100 * 10^32)
    (ih : ∃ n : ℤ, h = (n : ℚ)) (hh : 1 ≤ h)
    (hx : 19/10*t^2 ≤ x ∧ x ≤ 201/100*t^2)
    (hy : 19/10*t^2 ≤ y ∧ y ≤ 201/100*t^2)
    (hq : q ≤ 1/2) (cut : t ≤ 70/100 * 10^32 → q ≤ 1/4)
    (gap : y-x ≤ 3*t*h - 2*h^2 + 4*q) :
    RN p (r*y) - RN p (r*x) ≤ h := by
  have one := pow_le_pow_left₀ (by norm_num) hh 2
  have scaled : r * (3*t*h) ≤ h := by
    linarith only [mul_le_mul_of_nonneg_right box (show 0 ≤ h by linarith only [hh])]
  have products : RN p (r*y) - RN p (r*x) ≤ r * (y-x + 2*(t^2/10^64)) := by
    linarith only [(abs_le.mp (grid214_product hp hr hx)).1,
      (abs_le.mp (grid214_product hp hr hy)).2]
  rcases le_or_gt t (70/100 * 10^32) with small | big
  · apply products.trans
    apply le_trans _ scaled
    apply mul_le_mul_of_nonneg_left _ hr.le
    linarith only [gap, one, cut small, pow_le_pow_left₀ ht.le small 2]
  have diff : r * (y-x) ≤ r * (3*t*h) :=
    mul_le_mul_of_nonneg_left (by linarith only [gap, one, hq]) hr.le
  rcases le_or_gt (3*t*r) (99/100) with room | tight
  · apply products.trans
    linarith only [diff, mul_le_mul_of_nonneg_right room (show 0 ≤ h by linarith only [hh]),
      mul_le_mul_of_nonneg_right box ht.le, hi, hh]
  obtain ⟨xl, xu⟩ := grid214_binade hr big hi tight box hx
  obtain ⟨yl, yu⟩ := grid214_binade hr big hi tight box hy
  exact bin xl xu yl yu (by rw [← mul_sub]; exact diff.trans scaled) ih

theorem center214_integer {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x : ℚ} {k : ℤ}, |x| ≤ (2 : ℚ)^k →
      |RN p x - x| ≤ (2 : ℚ)^(k - (p : ℤ) - 1))
    (bin : ∀ {x y h : ℚ}, (2 : ℚ)^105 ≤ x → x < (2 : ℚ)^106 →
      (2 : ℚ)^105 ≤ y → y < (2 : ℚ)^106 → y-x ≤ h →
      (∃ n : ℤ, h = (n : ℚ)) → RN p y - RN p x ≤ h)
    {r a s t c : ℚ}
    (ia : ∃ n : ℤ, a = (n : ℚ)) (is' : ∃ n : ℤ, s = (n : ℚ))
    (it : ∃ n : ℤ, t = (n : ℚ)) (ic : ∃ n : ℤ, c = (n : ℚ))
    (lt : s < t) (lo : (10 : ℚ)^28 < t) (hi : t ≤ 102/100 * (10 : ℚ)^32)
    (high : 99/100*t < s) (left : a < -(99/100)*t) (right : c < -(99/100)*t)
    (sa : |a| ≤ s) (sc : |c| ≤ s) (hr : 0 < r) (box : r*t ≤ 1/3)
    (slack : 2*(t-s)^2 ≤ 3*t*(t-s) -
      ((eval t c Paper.localFlux - eval a t Paper.localFlux) -
       (eval s c Paper.localFlux - eval a s Paper.localFlux))) :
    center214GridStep p r a t c - center214GridStep p r a s c ≤ t-s := by
  obtain ⟨_, rfl⟩ := ic
  have ht : 0 < t := by linarith only [lo]
  have ih : ∃ n : ℤ, t-s = (n : ℚ) := by
    obtain ⟨i, hi'⟩ := it
    obtain ⟨j, hj⟩ := is'
    exact ⟨i-j, by rw [Int.cast_sub, hi', hj]⟩
  have hh : 1 ≤ t-s := by
    obtain ⟨n, hn⟩ := ih
    have hn' : (0 : ℚ) < n := hn ▸ sub_pos.mpr lt
    have pos : 0 < n := by exact_mod_cast hn'
    rw [hn]
    exact_mod_cast Int.add_one_le_of_lt pos
  obtain ⟨cap, q, hq, cut, cost⟩ := grid214_cost hp err ht hi
  obtain ⟨es, ds⟩ := grid214_endpoint hp lo cap ia is' high lt.le left right sa sc hq cost
  obtain ⟨et, dt⟩ := grid214_endpoint hp lo cap ia it (high.trans lt) le_rfl left right
    (sa.trans lt.le) (sc.trans lt.le) hq cost
  apply grid214_compare hp bin hr box ht hi ih hh ds dt hq cut
  linarith only [slack, (abs_le.mp es).1, (abs_le.mp et).2]

end NumSpec.Edge
