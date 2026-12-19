namespace NumSpec.Edge

-- Both reduced denominators divide the same grid, even if only one is maximal.
private theorem centerFar_grid {s t : ℚ} (hs : MarginState s) (ht : MarginState t)
    (lt : s < t) : 1 / (2 : ℚ)^106 ≤ t-s := by
  have divides {x : ℚ} (hx : MarginState x) : x.den ∣ 2^106 := by
    obtain ⟨k, hk⟩ := hx.2.2
    rw [hk]
    apply pow_dvd_pow
    by_contra! h
    have high : (2 : ℕ)^107 ≤ x.den := by
      rw [hk]
      exact Nat.pow_le_pow_right (by decide) h
    exact (not_lt_of_ge ((show (10 : ℕ)^32 ≤ 2^107 by decide) |>.trans high)) hx.2.1
  obtain ⟨m, hm⟩ := margin_grid (divides hs)
  obtain ⟨n, hn⟩ := margin_grid (divides ht)
  rw [Nat.cast_pow, Nat.cast_ofNat] at hm hn
  have pos : (0 : ℚ) < 2^106 := by positivity
  have ord := mul_lt_mul_of_pos_right lt pos
  rw [hm, hn] at ord
  have ints : m < n := by exact_mod_cast ord
  rw [div_le_iff₀ pos, sub_mul, hm, hn]
  exact_mod_cast (show (1 : ℤ) ≤ n - m by omega)

private theorem centerFar_scale {s t M : ℚ} (hs : MarginState s) (ht : MarginState t)
    (lt : s < t) (pos : 0 < M) (top : M < 10^32)
    (gap : 7/4*M*(t-s) < 40*(1/(2 : ℚ)^214)*M^2) :
    17/100 * (2 : ℚ)^106 ≤ M ∧ M ≤ 1234/1000 * (2 : ℚ)^106 ∧
    max |s| |t| ≤ 10 ∧ |t*t-s*s|/4 ≤ 1/1000 := by
  have rel : 7/4*(t-s) < 40*(1/(2 : ℚ)^214)*M := by
    apply lt_of_mul_lt_mul_left _ pos.le
    linarith only [gap]
  have step : t-s < 8/(2 : ℚ)^106 := by linarith only [rel, top]
  have small : max |s| |t| ≤ 10 := by linarith only [step, (margin_spacing hs ht lt).2]
  refine ⟨by linarith only [centerFar_grid hs ht lt, rel], by linarith only [top], small, ?_⟩
  have sum := (abs_add_le t s).trans (add_le_add (max_le_iff.mp small).2 (max_le_iff.mp small).1)
  rw [show t*t-s*s = (t-s)*(t+s) by ring, abs_mul, abs_of_pos (sub_pos.mpr lt)]
  linarith only [step, mul_le_mul_of_nonneg_left sum (sub_nonneg.mpr lt.le)]

-- The mixed term costs at most 20 M in either orientation of the face.
private theorem centerFar_face {p : ℕ} (hp : 214 ≤ p) {x y M U : ℚ}
    (hx : MarginState x) (hy : MarginState y) (xm : |x| ≤ M) (ym : |y| ≤ M)
    (small : |x| ≤ 10 ∨ |y| ≤ 10) (big : 100000 ≤ M)
    (width : ∀ z : ℚ, |z| ≤ 1001/1000 * M^2 → |RN p z - z| ≤ U/2) :
    let S := x*x+y*y
    let W := verdictFluxPre p x y
    (-(251/1000)*M^2 ≤ W) ∧ W ≤ 751/1000*M^2 ∧
    |RN p S - S| ≤ U/2 ∧ |W - eval x y Paper.localFlux - (RN p S - S)/4| ≤ U/4 := by
  intro S W
  let P := max |x| |y| * (y-x)
  have slack : 20*M+100 ≤ M^2/2000 := by
    linarith only [big, mul_le_mul_of_nonneg_right big (show 0 ≤ M by linarith only [big])]
  have squares {z b : ℚ} (h : |z| ≤ b) : z*z ≤ b^2 := by
    simpa only [sq_abs, ← sq] using pow_le_pow_left₀ (abs_nonneg _) h 2
  have top : S ≤ M^2 + 100 := by
    unfold S
    rcases small with h | h
    · linarith only [squares h, squares ym]
    · linarith only [squares xm, squares h]
  have cross : |x| * |y| ≤ 10*M := by
    rcases small with h | h
    · exact mul_le_mul h ym (abs_nonneg _) (by norm_num)
    · rw [mul_comm]
      exact mul_le_mul h xm (abs_nonneg _) (by norm_num)
  have prod : |P| ≤ S + 20*M := by
    unfold P S
    rw [abs_mul, abs_of_nonneg ((abs_nonneg x).trans (le_max_left _ _))]
    have speed : max |x| |y| ≤ |x|+|y| :=
      max_le (le_add_of_nonneg_right (abs_nonneg _)) (le_add_of_nonneg_left (abs_nonneg _))
    apply (mul_le_mul speed (abs_sub y x) (abs_nonneg _)
      (add_nonneg (abs_nonneg _) (abs_nonneg _))).trans
    rw [add_comm |y|, ← sq, add_sq, sq_abs, sq_abs]
    linarith only [cross]
  have exactFlux : eval x y Paper.localFlux = S/4-P/2 := by
    rw [local_eval]
    unfold threeG S P
    ring
  have face := center214_face hp hx hy xm ym
  rw [exactFlux] at face
  obtain ⟨lower, upper⟩ := abs_le.mp face
  have rounded := width P (by linarith only [prod, top, slack, sq_nonneg M])
  refine ⟨?_, ?_, width S ?_, ?_⟩
  · unfold W
    linarith only [lower, (abs_le.mp prod).2, top, slack, big, sq_nonneg M]
  · unfold W
    linarith only [upper, (abs_le.mp prod).1, top, slack, big, sq_nonneg M]
  · rw [abs_of_nonneg (show 0 ≤ S by exact add_nonneg (mul_self_nonneg x) (mul_self_nonneg y))]
    linarith only [top, slack, big, sq_nonneg M]
  · unfold W
    rw [center214_pre hp hx hy, exactFlux]
    change |RN p S/4 - RN p P/2 - (S/4-P/2) - (RN p S-S)/4| ≤ _
    apply abs_le.mpr
    constructor <;> linarith only [(abs_le.mp rounded).1, (abs_le.mp rounded).2]

-- A common exact increment gives a common direction of rounded motion.
private theorem centerFar_sums {p : ℕ} (hp : 214 ≤ p) {x y u v d U : ℚ}
    (xy : y-x = d) (uv : v-u = d)
    (ex : |RN p x - x| ≤ U/2) (ey : |RN p y - y| ≤ U/2)
    (eu : |RN p u - u| ≤ U/2) (ev : |RN p v - v| ≤ U/2) :
    (RN p y - RN p x) - (RN p v - RN p u) ≤ |d| + U := by
  have mono := RN_monotone p (by omega)
  rcases le_total 0 d with h | h
  · have left := mono (show u ≤ v by linarith only [uv, h])
    linarith only [left, (abs_le.mp ex).1, (abs_le.mp ey).2, xy, le_abs_self d]
  · have right := mono (show y ≤ x by linarith only [xy, h])
    linarith only [right, (abs_le.mp eu).2, (abs_le.mp ev).1, uv, neg_le_abs d]

private theorem centerFar_product {p : ℕ} (hp : 214 ≤ p) {r M D : ℚ}
    (hr : 0 < r) (box : r*M ≤ 1/3) (big : 100000 ≤ M)
    (hi : M ≤ 1234/1000 * (2 : ℚ)^106) (size : |D| ≤ 1003/1000*M^2) :
    |RN p (r*D) - r*D| ≤ 1/(16*(2 : ℚ)^106) := by
  have cap : |r*D| ≤ (2 : ℚ)^(105 : ℤ) := by
    rw [abs_mul, abs_of_pos hr]
    apply (mul_le_mul_of_nonneg_left size hr.le).trans
    have pow : (2 : ℚ)^(105 : ℤ) = (2 : ℚ)^106/2 := by decide +kernel
    rw [pow]
    linarith only [mul_le_mul_of_nonneg_right box (show 0 ≤ M by linarith only [big]), hi]
  exact (RN_abs_pow (by omega : 3 ≤ p) cap).trans
    ((zpow_le_zpow_right₀ (by decide : (1 : ℚ) ≤ 2)
      (show (105 : ℤ) - (p : ℤ) - 1 ≤ -110 by omega)).trans_eq (by decide +kernel))

-- Keep the two rounded sums explicit until the endpoints can be compared.
private theorem centerFar_endpoint {p : ℕ} (hp : 214 ≤ p) {a b c r M U A : ℚ}
    (ha : MarginState a) (hb : MarginState b) (hc : MarginState c)
    (am : |a| ≤ M) (bm : |b| ≤ M) (cm : |c| ≤ M) (small : |b| ≤ 10)
    (hr : 0 < r) (box : r*M ≤ 1/3) (big : 100000 ≤ M)
    (hi : M ≤ 1234/1000 * (2 : ℚ)^106) (cost : A ≤ 3)
    (width : ∀ z : ℚ, |z| ≤ 1001/1000 * M^2 → |RN p z - z| ≤ U/2)
    (diff : ∀ x y : ℚ,
      -(251/1000)*M^2 ≤ x → x ≤ 751/1000*M^2 →
      -(251/1000)*M^2 ≤ y → y ≤ 751/1000*M^2 →
      |RN p (RN p x - RN p y) - (x-y)| ≤ A/2) :
    let R := b*b+c*c
    let L := a*a+b*b
    |RN p R - R| ≤ U/2 ∧ |RN p L - L| ≤ U/2 ∧
    |center214D p a b c - center214Delta a b c -
      ((RN p R - R) - (RN p L - L))/4| ≤ (U+A)/2 ∧
    |center214J p r a b c - r*center214D p a b c| ≤ 1/(16*(2 : ℚ)^106) := by
  intro R L
  obtain ⟨rl, rh, rs, re⟩ := centerFar_face hp hb hc bm cm (Or.inl small) big width
  obtain ⟨ll, lh, ls, le⟩ := centerFar_face hp ha hb am bm (Or.inr small) big width
  have de : |center214D p a b c - (verdictFluxPre p b c - verdictFluxPre p a b)| ≤ A/2 :=
    diff _ _ rl rh ll lh
  obtain ⟨dl, dh⟩ := abs_le.mp de
  refine ⟨rs, ls, ?_, centerFar_product hp hr box big hi ?_⟩
  · unfold center214Delta R L
    apply abs_le.mpr
    constructor
    · linarith only [dl, (abs_le.mp re).1, (abs_le.mp le).2]
    · linarith only [dh, (abs_le.mp re).2, (abs_le.mp le).1]
  · have large := pow_le_pow_left₀ (by norm_num) big 2
    exact abs_le.mpr ⟨by linarith only [dl, rl, lh, cost, large],
      by linarith only [dh, rh, ll, cost, large]⟩

/-- Order before rounding the final subtraction, for centers in the inner half. -/
theorem center214_far {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) :
    let B := max |s| |t|
    let M := max B (max |a| |c|)
    r*M ≤ 1/3 → B ≤ M/2 →
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  intro B M box far
  by_cases gap : 40*(1/(2 : ℚ)^214)*M^2 ≤
      3*M*(t-s) - (center214Delta a t c - center214Delta a s c)
  · exact center214_large_gap hp ha hs ht hc lt hr box gap
  obtain ⟨coarse, fine⟩ := center214_far_change (a := a) (c := c) lt far
  obtain ⟨st, ac⟩ := max_le_iff.mp (le_refl M)
  obtain ⟨sm, tm⟩ := max_le_iff.mp st
  obtain ⟨am, cm⟩ := max_le_iff.mp ac
  have pos : 0 < M := by linarith only [lt, (abs_le.mp sm).1, (abs_le.mp tm).2]
  have top : M < 10^32 :=
    max_lt (max_lt (margin_size hs) (margin_size ht)) (max_lt (margin_size ha) (margin_size hc))
  obtain ⟨lo, hi, small, square⟩ := centerFar_scale hs ht lt pos top
    (by linarith only [coarse, lt_of_not_ge gap])
  have big : 100000 ≤ M := by linarith only [lo]
  have change := fine (by linarith only [small, big])
  obtain ⟨U, A, u, _, budget, width, diff⟩ :=
    center214_widths hp (fun h => RN_abs_pow (by omega) h) lo hi
  have cost : A ≤ 3 := by linarith only [hi, budget, u]
  obtain ⟨bs, bt⟩ := max_le_iff.mp small
  obtain ⟨rs, ls, ds, js⟩ := centerFar_endpoint hp ha hs hc am sm cm bs hr box big hi cost width diff
  obtain ⟨rt, lt', dt, jt⟩ := centerFar_endpoint hp ha ht hc am tm cm bt hr box big hi cost width diff
  have sums := centerFar_sums hp (d := t*t-s*s) (by ring) (by ring) rs rt ls lt'
  have increase : center214D p a t c - center214D p a s c ≤
      M*(t-s) + 13/8 * (M / (2 : ℚ)^106) := by
    linarith only [(abs_le.mp dt).2, (abs_le.mp ds).1, sums, square, budget, change]
  linarith only [(abs_le.mp jt).2, (abs_le.mp js).1, mul_le_mul_of_nonneg_left increase hr.le,
    mul_le_mul_of_nonneg_right box (sub_nonneg.mpr lt.le), box, centerFar_grid hs ht lt]

end NumSpec.Edge
