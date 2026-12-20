namespace NumSpec.Edge

private theorem tinyUp_fixed {p : ℕ} (hp : 107 ≤ p) {x : ℚ} (hx : MarginState x) :
    RN p x = x := by
  obtain ⟨k, hk⟩ := hx.2.2
  have repr := (Rat.num_div_den x).symm
  rw [hk, Nat.cast_pow, Nat.cast_ofNat] at repr
  rw [repr]
  exact RN_fixed_scaled_int (by omega) _ _ (hx.1.trans_le
    (le_trans (by decide : 10^32 ≤ 2^107) (Nat.pow_le_pow_right (by decide) hp)))

private theorem tinyUp_scale {p : ℕ} (hp : 3 ≤ p) (x y : ℚ) :
    verdictFluxPre p x y =
      1/4 * RN p (RN p (x*x) + RN p (y*y)) -
      1/2 * RN p (max |x| |y| * RN p (y-x)) := by
  have scale (j : ℕ) (z : ℚ) :
      RN p (RN p (1/2^j) * RN p z) = 1/2^j * RN p z := by
    have small : (1 : ℤ).natAbs < 2^p :=
      lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^3) (Nat.pow_le_pow_right (by decide) hp)
    have fixed := RN_fixed_scaled_int hp 1 j small
    rw [Int.cast_one] at fixed
    rw [fixed, RN_fixed_shift p hp]
  have half := scale 1
  have quarter := scale 2
  norm_num at half quarter
  rw [verdictFluxPre, quarter, half]

private theorem tinyUp_round {p : ℕ} (hp : 3 ≤ p) {z B : ℚ} (hz : |z| ≤ B) :
    |RN p z| ≤ 2 * B := by
  have unit : 1/(2 : ℚ)^p ≤ 1 :=
    one_div_le_one_div_of_le (by decide : (0 : ℚ) < 1) (one_le_pow₀ (by decide)) |>.trans
      (by norm_num)
  have err := (RN_relative p hp z).trans (mul_le_mul_of_nonneg_right unit (abs_nonneg _))
  linarith only [abs_sub_abs_le_abs_sub (RN p z) z, err, hz]

private theorem tinyUp_flux {p : ℕ} (hp : 3 ≤ p) {x y M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) : |evalRounded p x y Paper.localFlux| ≤ 12 * (M*M) := by
  have nn := (abs_nonneg x).trans hx
  have square {z : ℚ} (hz : |z| ≤ M) : |RN p (z*z)| ≤ 2 * (M*M) := by
    apply tinyUp_round hp
    rw [abs_mul]
    exact mul_le_mul hz hz (abs_nonneg _) nn
  have sum := tinyUp_round hp ((abs_add_le _ _).trans (add_le_add (square hx) (square hy)))
  have jump := tinyUp_round hp ((abs_sub y x).trans (add_le_add hy hx))
  have prod : |RN p (max |x| |y| * RN p (y-x))| ≤ 2 * (M * (2 * (M+M))) := by
    apply tinyUp_round hp
    rw [abs_mul, abs_of_nonneg (le_max_of_le_left (abs_nonneg x))]
    exact mul_le_mul (max_le hx hy) jump (abs_nonneg _) nn
  change |RN p (verdictFluxPre p x y)| ≤ _
  rw [tinyUp_scale hp]
  apply (tinyUp_round hp (abs_sub _ _)).trans
  rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 1/4),
    abs_of_pos (by norm_num : (0 : ℚ) < 1/2)]
  linarith only [sum, prod]

private theorem tinyUp_correction {p : ℕ} (hp : 3 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (hr : 0 < r) (box : inBox r c u) (hc : c ≤ 1/2^450) :
    |center214J p r u.1 u.2.1 u.2.2| ≤ 1/2^333 := by
  let M := max |u.1| (max |u.2.1| |u.2.2|)
  have a : |u.1| ≤ M := le_max_left _ _
  have b : |u.2.1| ≤ M := le_max_of_le_right (le_max_left _ _)
  have d : |u.2.2| ≤ M := le_max_of_le_right (le_max_right _ _)
  have cap : M ≤ 2^107 := by
    apply le_trans _ (by decide +kernel : ((10^32 - 1 : ℕ) : ℚ) ≤ 2^107)
    exact max_le (sharp_state (hu.1 _ (by simp)).1)
      (max_le (sharp_state (hu.1 _ (by simp)).1) (sharp_state (hu.1 _ (by simp)).1))
  have boxM : r*M ≤ 1/2^450 := by
    apply le_trans _ hc
    simp only [M, mul_max_of_nonneg _ _ hr.le, max_le_iff]
    exact box
  have diff := tinyUp_round hp ((abs_sub _ _).trans
    (add_le_add (tinyUp_flux hp b d) (tinyUp_flux hp a b)))
  unfold center214J
  apply (tinyUp_round hp (le_refl _)).trans
  rw [abs_mul, abs_of_pos hr]
  calc
    _ ≤ 96 * (r*M) * M := (mul_le_mul_of_nonneg_left
      (mul_le_mul_of_nonneg_left diff hr.le) (by decide : (0 : ℚ) ≤ 2)).trans_eq (by ring)
    _ ≤ 96 * (1/2^450) * 2^107 := mul_le_mul
      (mul_le_mul_of_nonneg_left boxM (by decide)) cap ((abs_nonneg _).trans a) (by positivity)
    _ ≤ _ := by decide +kernel

-- Use the binade of the perturbed argument, even when rounding carries to its upper end.
private theorem tinyUp_integer {p : ℕ} (hp : 107 ≤ p) (low : p < 214)
    {n : ℤ} (hn : n ≠ 0) (small : n.natAbs < 10^32)
    {z : ℚ} (near : |z - n| ≤ 1/2^227) : RN p z = n := by
  have lower : (1 : ℚ) ≤ |(n : ℚ)| := by
    rw [← Int.cast_abs]
    exact_mod_cast (show 1 ≤ |n| from Int.add_one_le_of_lt (abs_pos.mpr hn))
  have upper : |(n : ℚ)| < 10^32 := by
    rw [← Int.cast_abs, ← Int.natCast_natAbs]
    exact_mod_cast small
  have lo : (1 : ℚ)/2 ≤ |z| := by
    rw [abs_sub_comm] at near
    linarith only [lower, near, abs_sub_abs_le_abs_sub (n : ℚ) z]
  have hi : |z| < 2^107 := by
    linarith only [upper, near, abs_sub_abs_le_abs_sub z (n : ℚ)]
  have nz : z ≠ 0 := abs_pos.mp (lt_of_lt_of_le (by norm_num) lo)
  obtain ⟨left, right⟩ := binaryExponent_bounds z nz
  have two : (1 : ℚ) < 2 := by decide
  have eLo := (zpow_lt_zpow_iff_right₀ two).mp
    ((show (2 : ℚ)^(-1 : ℤ) ≤ 1/2 by decide +kernel).trans_lt (lo.trans_lt right))
  have eHi := (zpow_lt_zpow_iff_right₀ two).mp
    (left.trans_lt (hi.trans_le (show (2 : ℚ)^107 ≤ 2^(107 : ℤ) by decide +kernel)))
  let k := binaryExponent z + 1 - (p : ℤ)
  let h := (2 : ℚ)^k
  have pos : 0 < h := zpow_pos (by decide) _
  have gap : (2 : ℚ)^(-213 : ℤ) ≤ h := zpow_le_zpow_right₀ two.le (by unfold k; omega)
  let i := n * 2^(-k).toNat
  have aligned : (i : ℚ)*h = n := by
    unfold i h
    rw [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, mul_assoc, ← zpow_natCast,
      ← zpow_add₀ (by decide : (2 : ℚ) ≠ 0),
      show ((-k).toNat : ℤ) + k = 0 by unfold k; omega, zpow_zero, mul_one]
  have close : |z/h - i| < 1/2 := by
    rw [div_sub' pos.ne', mul_comm h, aligned, abs_div, abs_of_pos pos, div_lt_iff₀ pos]
    exact near.trans_lt (lt_of_lt_of_le (by decide +kernel)
      (mul_le_mul_of_nonneg_left gap (by norm_num : (0 : ℚ) ≤ 1/2)))
  rw [RN, if_neg nz]
  change (nearestEvenInt (z/h) : ℚ)*h = n
  rw [nearestEvenInt_eq _ _ (.inl close), aligned]

private theorem tinyUp_stable {p : ℕ} (hp : 107 ≤ p) (low : p < 214)
    {b J : ℚ} (hb : MarginState b) (nz : b ≠ 0) (small : |J| ≤ 1/2^333) :
    RN p (b-J) = b := by
  obtain ⟨k, hk⟩ := hb.2.2
  have den : (2 : ℚ)^k ≤ 2^106 := by
    have lt : (2 : ℕ)^k < 2^107 := hk ▸ hb.2.1.trans (by decide : 10^32 < 2^107)
    exact pow_le_pow_right₀ (by decide) (Nat.le_of_lt_succ
      ((Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp lt))
  have repr : (2 : ℚ)^k * b = b.num := by
    have eq := (eq_div_iff (by exact_mod_cast b.den_ne_zero)).mp (Rat.num_div_den b).symm
    rwa [hk, Nat.cast_pow, Nat.cast_ofNat, mul_comm] at eq
  have scale := RN_mul_zpow p (by omega) (b-J) (k : ℤ)
  rw [zpow_natCast] at scale
  apply mul_left_cancel₀ (by positivity : (2 : ℚ)^k ≠ 0)
  rw [← scale, repr]
  apply tinyUp_integer hp low (Rat.num_ne_zero.mpr nz) hb.1
  rw [mul_sub, repr, sub_right_comm, sub_self, zero_sub, abs_neg, abs_mul,
    abs_of_pos (by positivity : (0 : ℚ) < 2^k)]
  exact (mul_le_mul den small (abs_nonneg _) (by positivity)).trans (by decide +kernel)

private theorem tinyUp_zeroFace {p : ℕ} (hp : 107 ≤ p) {x : ℚ} (hx : MarginState x) :
    verdictFluxPre p x 0 = (if 0 ≤ x then 3/4 else -1/4) * RN p (x*x) := by
  have h : 3 ≤ p := by omega
  have odd := (RN_roundLaw p h).1
  have fixed : RN p (RN p (x*x)) = RN p (x*x) := by
    simpa using RN_fixed_shift p h (x*x) 0
  rw [tinyUp_scale h, zero_mul, show RN p 0 = 0 by simp [RN], add_zero, fixed,
    abs_zero, max_eq_left (abs_nonneg x), zero_sub, odd, tinyUp_fixed hp hx]
  split
  · next pos => rw [abs_of_nonneg pos, mul_neg, odd]; ring
  · next neg => rw [abs_of_neg (lt_of_not_ge neg), neg_mul_neg]; ring

private theorem tinyUp_left {p : ℕ} (hp : 107 ≤ p) {x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) (le : x ≤ y) :
    evalRounded p x 0 Paper.localFlux ≤ evalRounded p y 0 Paper.localFlux := by
  have mono := RN_monotone p (by omega)
  change RN p (verdictFluxPre p x 0) ≤ RN p (verdictFluxPre p y 0)
  apply mono
  rw [tinyUp_zeroFace hp hx, tinyUp_zeroFace hp hy]
  by_cases pos : 0 ≤ x
  · rw [if_pos pos, if_pos (pos.trans le)]
    exact mul_le_mul_of_nonneg_left (mono (mul_self_le_mul_self pos le)) (by norm_num)
  rw [if_neg pos]
  split
  · have nn (z : ℚ) : 0 ≤ RN p (z*z) := by
      simpa only [show RN p 0 = 0 by simp [RN]] using mono (mul_self_nonneg z)
    exact le_trans (mul_nonpos_of_nonpos_of_nonneg (by norm_num) (nn x))
      (mul_nonneg (by norm_num) (nn y))
  · next neg =>
    have sq := mul_self_le_mul_self (neg_nonneg.mpr (lt_of_not_ge neg).le) (neg_le_neg le)
    rw [neg_mul_neg, neg_mul_neg] at sq
    exact mul_le_mul_of_nonpos_left (mono sq) (by norm_num)

private theorem tinyUp_zero {p : ℕ} (hp : 107 ≤ p) {r a d x y : ℚ} (hr : 0 < r)
    (ha : MarginState a) (hd : MarginState d) (hx : MarginState x) (hy : MarginState y)
    (ax : a ≤ x) (dy : d ≤ y) :
    HRounded p Paper.localFlux r (a,0,d) ≤ HRounded p Paper.localFlux r (x,0,y) := by
  have flip (z : ℚ) :
      evalRounded p 0 z Paper.localFlux = evalRounded p (-z) 0 Paper.localFlux := by
    change RN p (verdictFluxPre p 0 z) = RN p (verdictFluxPre p (-z) 0)
    rw [verdictFluxPre, verdictFluxPre, neg_mul_neg, abs_neg, sub_zero, zero_sub,
      neg_neg, max_comm, add_comm]
  have neg {z : ℚ} (hz : MarginState z) : MarginState (-z) := by
    simpa [MarginState, DyadicField] using hz
  have right := tinyUp_left hp (neg hy) (neg hd) (neg_le_neg dy)
  rw [← flip, ← flip] at right
  have mono := RN_monotone p (by omega)
  exact mono (sub_le_sub le_rfl (mono (mul_le_mul_of_nonneg_left
    (mono (sub_le_sub right (tinyUp_left hp ha hx ax))) hr.le)))

private theorem tinyUp_mono {p : ℕ} (hp : 107 ≤ p) (low : p < 214) {r c : ℚ}
    (hc : c ≤ 1/2^450) {u v : Triple ℚ} (hu : CompactDyadicStates u)
    (hv : CompactDyadicStates v) (hr : 0 < r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) :
    HRounded p Paper.localFlux r u ≤ HRounded p Paper.localFlux r v := by
  have h : 3 ≤ p := by omega
  have ju := tinyUp_correction h hu hr bu hc
  have jv := tinyUp_correction h hv hr bv hc
  have field {z : Triple ℚ} (hz : CompactDyadicStates z)
      (x : ℚ) (hx : x ∈ [z.1, z.2.1, z.2.2]) : MarginState x :=
    ⟨(hz.1 x hx).1, (hz.1 x hx).2, hz.2 x hx⟩
  have s := field hu u.2.1 (by simp)
  have t := field hv v.2.1 (by simp)
  change RN p (u.2.1 - center214J p r u.1 u.2.1 u.2.2) ≤
    RN p (v.2.1 - center214J p r v.1 v.2.1 v.2.2)
  rcases ord.2.1.eq_or_lt with eq | lt
  · by_cases nz : u.2.1 = 0
    · rw [nz, eq.symm.trans nz]
      exact tinyUp_zero hp hr (field hu _ (by simp)) (field hu _ (by simp))
        (field hv _ (by simp)) (field hv _ (by simp)) ord.1 ord.2.2
    rw [tinyUp_stable hp low s nz ju, tinyUp_stable hp low t (eq ▸ nz) jv, eq]
  apply RN_monotone p h
  have gap : (1 : ℚ)/2^333 - -(1/2^333) < v.2.1 - u.2.1 :=
    lt_trans (by decide +kernel) (margin_spacing s t lt).1
  have diff := (sub_le_sub (abs_le.mp jv).2 (abs_le.mp ju).1).trans gap.le
  linarith only [diff]

theorem compactDyadic_tiny_upper {p : ℕ} (hp : 107 ≤ p) {c : ℚ}
    (hc : c ≤ (1:ℚ)/2^450) {w : Witness} (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  rcases le_or_gt 214 p with high | low
  · exact (compactDyadic_states_verdict_214 high (hc.trans (by decide +kernel)) hu hv).2.1
  rw [checkRounded, decide_eq_false_iff_not]
  rintro ⟨hr, bu, bv, ord, drop⟩
  exact drop.not_ge (tinyUp_mono hp low hc hu hv hr bu bv ord)

end NumSpec.Edge
