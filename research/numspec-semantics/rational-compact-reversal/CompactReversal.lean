namespace NumSpec.Edge

section CompactReversal

local notation "edgeScale" => ((2 : ℚ)^106)

/-- Both neighbors and the step stay fixed as the centers approach zero. -/
def compactPair (p : ℕ) : Witness :=
  let t := edgeScale / 2^p
  ⟨1/(4*edgeScale), (edgeScale, -(5*t/4), edgeScale), (edgeScale, -t, edgeScale)⟩

private theorem compact_center {j n : ℕ} (lo : 3 ≤ j) (hi : j ≤ 212) (hn : n ≤ 5) :
    let a := -((n : ℚ) * edgeScale / 2^j)
    a.num.natAbs < 10^32 ∧ a.den < 10^32 ∧ DyadicField a := by
  intro a
  have repr : |a| = ((n * 2^(106-j) : ℕ) : ℚ) / ((2^(j-106) : ℕ) : ℚ) := by
    dsimp only [a]
    rw [abs_neg, abs_of_nonneg (by positivity)]
    push_cast
    rcases le_total j 106 with le | le
    · rw [Nat.sub_eq_zero_of_le le, pow_zero, div_one, div_eq_iff (by positivity),
        mul_assoc, ← pow_add, Nat.sub_add_cancel le]
    · rw [Nat.sub_eq_zero_of_le le, pow_zero, mul_one,
        div_eq_div_iff (by positivity) (by positivity), mul_assoc, ← pow_add,
        Nat.add_sub_of_le le]
  obtain ⟨num, den⟩ := reduced_bounds (by positivity) repr
  have dvd : a.den ∣ 2^(j-106) := by
    rw [abs_fraction, div_eq_div_iff (by exact_mod_cast a.den_ne_zero) (by positivity)] at repr
    have cross : a.num.natAbs * 2^(j-106) = n * 2^(106-j) * a.den := by exact_mod_cast repr
    apply a.reduced.symm.dvd_of_dvd_mul_left
    rw [cross]
    exact dvd_mul_left _ _
  obtain ⟨k, _, hk⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp dvd
  refine ⟨num.trans_lt ?_, den.trans_lt ?_, k, hk⟩
  · exact lt_of_le_of_lt (Nat.mul_le_mul hn
      (Nat.pow_le_pow_right (by decide) (show 106-j ≤ 103 by omega))) (by decide)
  · exact lt_of_le_of_lt (Nat.pow_le_pow_right (by decide) (show j-106 ≤ 106 by omega))
      (by decide)

theorem compactPair_fields {p : ℕ} (hp : 3 ≤ p) (cap : p ≤ 210) :
    CompactDyadicWitness (compactPair p) := by
  have states {a : ℚ} (ha : a.num.natAbs < 10^32 ∧ a.den < 10^32 ∧ DyadicField a) :
      CompactDyadicStates (edgeScale, a, edgeScale) := by
    have outer : (edgeScale).num.natAbs < 10^32 ∧ (edgeScale).den < 10^32 ∧ DyadicField edgeScale :=
      ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩
    constructor <;> intro q h <;> simp only [List.mem_cons, List.not_mem_nil, or_false] at h
    · rcases h with rfl | rfl | rfl
      · exact ⟨outer.1, outer.2.1⟩
      · exact ⟨ha.1, ha.2.1⟩
      · exact ⟨outer.1, outer.2.1⟩
    · rcases h with rfl | rfl | rfl
      · exact outer.2.2
      · exact ha.2.2
      · exact outer.2.2
  have u := states (compact_center (j := p+2) (by omega) (by omega) (le_refl 5))
  have v := states (compact_center hp (by omega) (by decide : 1 ≤ 5))
  dsimp only [compactPair, CompactDyadicWitness]
  refine ⟨⟨by decide +kernel, by decide +kernel, 108, by decide +kernel⟩, ?_, ?_⟩
  · rw [show 5*(edgeScale/2^p)/4 = (↑(5 : ℕ) : ℚ)*edgeScale/2^(p+2) by
      push_cast
      rw [pow_add]
      ring]
    exact u
  · simpa only [Nat.cast_one, one_mul] using v

theorem compactPair_exact {p : ℕ} (hp : 3 ≤ p) :
    let t := edgeScale / 2^p
    let w := compactPair p
    let h := H Paper.localFlux w.lam
    0 < w.lam ∧ inBox w.lam (1/4) w.u ∧ inBox w.lam (1/4) w.v ∧ ordered w.u w.v ∧
      h w.v - h w.u = 3*t/16 ∧ 0 < 3*t/16 := by
  dsimp only [compactPair]
  generalize hs : edgeScale = S
  have pos : 0 < S := hs ▸ (by positivity : 0 < edgeScale)
  let t := S / 2^p
  have ht : 0 < t := by unfold t; positivity
  have small : t ≤ S/8 := by
    rw [show t = 1/2^p*S by unfold t; ring, show S/8 = 1/8*S by ring]
    exact mul_le_mul_of_nonneg_right (operation_size hp).2 pos.le
  have edge : 1/(4*S)*S = 1/4 := by field_simp
  have box (m : ℚ) (hm : 0 < m) (le : m ≤ S) : inBox (1/(4*S)) (1/4) (S, -m, S) := by
    simp only [inBox, abs_neg, abs_of_pos hm, abs_of_pos pos]
    exact ⟨edge.le, (mul_le_mul_of_nonneg_left le (by positivity)).trans edge.le, edge.le⟩
  have update (m : ℚ) (hm : 0 < m) (le : m ≤ S) :
      H Paper.localFlux (1/(4*S)) (S, -m, S) = S/4 - 3*m/4 := by
    simp only [H, Paper.localFlux, Paper.rusanov, eval, abs_neg, abs_of_pos hm,
      abs_of_pos pos, max_eq_left le, max_eq_right le]
    field_simp
    ring
  have le : t ≤ S := by linarith
  have big : 5*t/4 ≤ S := by linarith
  refine ⟨by positivity, box _ (by positivity) big, box t ht le,
    ⟨le_rfl, neg_le_neg (show t ≤ 5*t/4 by linarith), le_rfl⟩, ?_, by positivity⟩
  rw [update t ht le, update _ (by positivity) big]
  unfold t
  ring

/-- A coarse bound suffices even when the center square itself rounds. -/
private theorem compact_square_bound (p : ℕ) {z : ℚ} (hz : 0 < z) :
    0 ≤ RN p z ∧ RN p z ≤ 2*z := by
  let h := (2 : ℚ) ^ (binaryExponent z + 1 - (p : ℤ))
  have pos : 0 < h := zpow_pos (by decide) _
  have le : h ≤ 2*z := by
    have low := (binaryExponent_bounds z hz.ne').1
    rw [abs_of_pos hz] at low
    apply le_trans (zpow_le_zpow_right₀ (by decide : (1 : ℚ) ≤ 2)
      (show binaryExponent z + 1 - (p : ℤ) ≤ binaryExponent z + 1 by omega))
    rw [zpow_add_one₀ (by decide), mul_comm]
    exact mul_le_mul_of_nonneg_left low (by decide)
  have near := abs_le.mp ((nearestEvenInt_spec (z/h)).elim le_of_lt (fun e => e.1.le))
  have upper := mul_le_mul_of_nonneg_right near.2 pos.le
  have lower := mul_le_mul_of_nonneg_right near.1 pos.le
  rw [sub_mul, div_mul_cancel₀ _ pos.ne'] at upper lower
  rw [RN, if_neg hz.ne']
  change 0 ≤ (nearestEvenInt (z/h) : ℚ)*h ∧ (nearestEvenInt (z/h) : ℚ)*h ≤ 2*z
  constructor <;> linarith only [le, upper, lower]

/-- Both interfaces use the same square sum and opposite jumps. -/
private theorem compact_trace {p : ℕ} (law : OperationRoundLaw p (RN p))
    (S m s : ℚ) (pos : 0 < S) (hm : 0 < m) (le : m ≤ S)
    (half : RN p (1/2) = 1/2) (quarter : RN p (1/4) = 1/4)
    (square : RN p (S*S) = S*S) (sum : RN p (S*S + RN p (m*m)) = S*S)
    (avg : RN p (S*S/4) = S*S/4) (jump : RN p (S+m) = S+2*s)
    (diff : RN p (S*(S+2*s)) = S*(S+2*s))
    (scaled : RN p (S*(S+2*s)/2) = S*(S+2*s)/2)
    (right : RN p (S*S/4+S*s) = S*S/4+S*s)
    (left : RN p (3*S*S/4+S*s) = 3*S*S/4+S*s)
    (product : RN p ((S+2*s)/4) = (S+2*s)/4)
    (finish : RN p ((S+2*s)/4-m) = (S+2*s)/4-m) :
    HRounded p Paper.localFlux (1/(4*S)) (S, -m, S) = (S+2*s)/4-m := by
  have fr : operationFlux (RN p) (-m) S = -(S*S/4+S*s) := by
    rw [operationFlux, abs_neg, abs_of_pos hm, abs_of_pos pos, max_eq_right le,
      neg_mul_neg, square, add_comm (RN p (m*m)), sum, quarter,
      show 1/4*(S*S) = S*S/4 by ring, avg, sub_neg_eq_add, jump, diff, half,
      show 1/2*(S*(S+2*s)) = S*(S+2*s)/2 by ring, scaled,
      show S*S/4-S*(S+2*s)/2 = -(S*S/4+S*s) by ring, law.1, right]
  have fl : operationFlux (RN p) S (-m) = 3*S*S/4+S*s := by
    rw [operationFlux, abs_neg, abs_of_pos hm, abs_of_pos pos, max_eq_left le,
      neg_mul_neg, square, sum, quarter, show 1/4*(S*S) = S*S/4 by ring, avg,
      show -m-S = -(S+m) by ring, law.1, jump, mul_neg, law.1, diff, half, mul_neg,
      show 1/2*(S*(S+2*s)) = S*(S+2*s)/2 by ring, law.1, scaled,
      show S*S/4 - -(S*(S+2*s)/2) = 3*S*S/4+S*s by ring, left]
  rw [← operationUpdate_eq_HRounded]
  dsimp only [operationUpdate]
  rw [fr, fl, show -(S*S/4+S*s)-(3*S*S/4+S*s) = -(S*(S+2*s)) by ring,
    law.1, diff, mul_neg, show 1/(4*S)*(S*(S+2*s)) = (S+2*s)/4 by field_simp,
    law.1, product, show -m - -((S+2*s)/4) = (S+2*s)/4-m by ring, finish]

private theorem compact_index {p : ℕ} (hp : 3 ≤ p) :
    ∃ k : ℕ, 2 ≤ k ∧ Even k ∧ (k : ℚ) * (2*(1/2^p)) = 1/2 := by
  let j := 2^(p-3)
  have hj : 0 < j := by unfold j; positivity
  refine ⟨2*j, by omega, ⟨j, two_mul j⟩, ?_⟩
  have power : (2 : ℚ)^p = 2^(p-3)*2^3 := by rw [← pow_add, Nat.sub_add_cancel hp]
  unfold j
  push_cast
  rw [power]
  field_simp

theorem compactPair_inputs {p : ℕ} (hp : 3 ≤ p) :
    let w := compactPair p
    RN p w.lam = w.lam ∧ Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
    Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v := by
  let d := 1 / (2 : ℚ)^p
  obtain ⟨pos, small⟩ : 0 < d ∧ d ≤ 1/8 := operation_size hp
  obtain ⟨k, _, ⟨j, hj⟩, hk⟩ := compact_index hp
  have law := RN_operationRoundLaw hp
  have grid := operation_grid law (t := d) rfl pos small k hk
  let t := edgeScale / 2^p
  have ht : ∃ e : ℤ, t = (2 : ℚ)^e :=
    ⟨106 - ↑p, by rw [zpow_sub₀ (by decide), zpow_natCast]; rfl⟩
  have outer := (grid edgeScale ⟨106, by decide +kernel⟩).1
  have step := (grid (1/(4*edgeScale)) ⟨-108, by decide +kernel⟩).1
  have x : RN p (5/4*t) = 5/4*t := by
    apply operation_cell law (t := d) rfl ht (5*j) _ _ _ (by norm_num) (by norm_num)
    · exact .inl (by simpa using pos)
    · rw [hj] at hk
      push_cast at hk ⊢
      linarith only [hk]
  rw [show 5/4*t = 5*t/4 by ring] at x
  have neg (m : ℚ) (h : RN p m = m) : RN p (-m) = -m := by rw [law.1, h]
  exact ⟨step, Prod.ext outer (Prod.ext (neg _ x) outer),
    Prod.ext outer (Prod.ext (neg _ (grid t ht).1) outer)⟩

/-- The rounded square contribution stays strictly inside the cell at S². -/
private theorem compact_sum {p : ℕ} (law : OperationRoundLaw p (RN p))
    {d S : ℚ} (hd : d = 1/2^p) (pos : 0 < d) (small : d ≤ 1/8)
    (k : ℕ) (hk : (k : ℚ)*(2*d) = 1/2) (hs : 0 < S) (hsq : ∃ e : ℤ, S*S = (2 : ℚ)^e)
    (m : ℚ) (hm : 0 < m) (le : m ≤ 5/4*d*S) :
    RN p (S*S + RN p (m*m)) = S*S := by
  let a := RN p (m*m)/(S*S)
  have sq : 0 < S*S := by positivity
  obtain ⟨lo, hi⟩ := compact_square_bound p (mul_pos hm hm)
  have ha : 0 ≤ a := div_nonneg lo sq.le
  have near : a < d := by
    apply (div_lt_iff₀ sq).mpr
    have strict : 2*(5/4*d)^2 < d := by
      nlinarith only [pos, mul_le_mul_of_nonneg_left small pos.le]
    apply hi.trans_lt
    have bound := mul_self_le_mul_self hm.le le
    nlinarith only [bound, mul_lt_mul_of_pos_right strict sq]
  have h := operation_cell law hd hsq (2*k) (1+a) 1
    (by push_cast; linarith only [hk]) (by linarith only [ha]) (by linarith only [small, near])
    (.inl (by rwa [add_sub_cancel_left, abs_of_nonneg ha]))
  rw [add_mul, one_mul, show a*(S*S) = RN p (m*m) from div_mul_cancel₀ _ sq.ne'] at h
  exact h

/-- The two final results lie in the binade starting at S/8. -/
private theorem compact_finish {p : ℕ} (law : OperationRoundLaw p (RN p))
    {d S : ℚ} (hd : d = 1/2^p) (pos : 0 < d) (small : d ≤ 1/8)
    (k : ℕ) (lo : 2 ≤ k) (hk : (k : ℚ)*(2*d) = 1/2)
    (hL : ∃ e : ℤ, S/8 = (2 : ℚ)^e) :
    RN p (S/4-3*(d*S)/4) = S/4-3*(d*S)/4 ∧ RN p (S/4-d*S) = S/4-d*S := by
  have fix (n : ℕ) (m : ℚ) (grid : m = n*(2*d)) (lower : 1 ≤ m) (upper : m < 2) :=
    operation_cell law hd hL n m m grid lower upper (.inl (by simpa using pos))
  rw [show S/4-3*(d*S)/4 = (2-6*d)*(S/8) by ring, show S/4-d*S = (2-8*d)*(S/8) by ring]
  constructor
  · apply fix (4*k-3) _ _ (by linarith only [small]) (by linarith only [pos])
    rw [Nat.cast_sub (by omega)]
    push_cast
    linarith only [hk]
  · apply fix (4*k-4) _ _ (by linarith only [small]) (by linarith only [pos])
    rw [Nat.cast_sub (by omega)]
    push_cast
    linarith only [hk]

theorem compactPair_rounded {p : ℕ} (hp : 3 ≤ p) :
    let S := edgeScale
    let t := S / 2^p
    let w := compactPair p
    let h := HRounded p Paper.localFlux w.lam
    h w.u = S/4-3*t/4 ∧ h w.v = S/4-t ∧ h w.u - h w.v = t/4 ∧ 0 < t/4 := by
  dsimp only [compactPair]
  generalize hs : edgeScale = S
  have sp : 0 < S := hs ▸ (by positivity : 0 < edgeScale)
  let d := 1 / (2 : ℚ)^p
  rw [show S/2^p = d*S by unfold d; ring]
  obtain ⟨pos, small⟩ : 0 < d ∧ d ≤ 1/8 := operation_size hp
  obtain ⟨k, lo, _, hk⟩ := compact_index hp
  have law := RN_operationRoundLaw hp
  have grid := operation_grid law (t := d) rfl pos small k hk
  have power : ∃ e : ℤ, S = (2 : ℚ)^e := ⟨106, by rw [← hs]; decide +kernel⟩
  have sq : ∃ e : ℤ, S*S = (2 : ℚ)^e := ⟨212, by rw [← hs]; decide +kernel⟩
  have sum := compact_sum law (d := d) rfl pos small k hk sp sq
  have base : (1 : ℚ) = ↑(2*k) * (2*d) := by push_cast; linarith only [hk]
  have up := operation_cell law (t := d) rfl power (2*k+1) (1+5*d/4) (1+2*d)
    (by push_cast; linarith only [hk]) (by linarith only [pos]) (by linarith only [small])
    (.inl (abs_lt.mpr ⟨by linarith only [pos], by linarith only [pos]⟩))
  have tie := operation_cell law (t := d) rfl power (2*k) (1+d) 1 base
    (by linarith only [pos]) (by linarith only [small])
    (.inr ⟨by rw [add_sub_cancel_left, abs_of_pos pos], ⟨k, two_mul k⟩⟩)
  rw [show (1+5*d/4)*S = S+5*(d*S)/4 by ring, show (1+2*d)*S = S+2*(d*S) by ring] at up
  rw [add_mul, one_mul] at tie
  obtain ⟨square, diff, _, _, _⟩ := grid _ sq
  obtain ⟨scaledY, scaledX, _, leftY, leftX⟩ :=
    grid (S*S/2) ⟨211, by rw [← hs]; decide +kernel⟩
  obtain ⟨avg, _, rightX, _, _⟩ := grid (S*S/4) ⟨210, by rw [← hs]; decide +kernel⟩
  obtain ⟨productY, productX, _, _, _⟩ := grid (S/4) ⟨104, by rw [← hs]; decide +kernel⟩
  obtain ⟨finishX, finishY⟩ := compact_finish law (S := S) (d := d) rfl pos small k lo hk
    ⟨103, by rw [← hs]; decide +kernel⟩
  rw [show (1+2*d)*(S*S) = S*(S+2*(d*S)) by ring] at diff
  rw [show (1+2*d)*(S*S/2) = S*(S+2*(d*S))/2 by ring] at scaledX
  rw [show (1+4*d)*(S*S/4) = S*S/4+S*(d*S) by ring] at rightX
  rw [show 3/2*(S*S/2) = 3*S*S/4 by ring] at leftY
  rw [show (3/2+2*d)*(S*S/2) = 3*S*S/4+S*(d*S) by ring] at leftX
  rw [show (1+2*d)*(S/4) = (S+2*(d*S))/4 by ring] at productX
  have half := (grid (1/2) ⟨-1, by norm_num⟩).1
  have quarter := (grid (1/4) ⟨-2, by norm_num⟩).1
  have bound := mul_le_mul_of_nonneg_right small sp.le
  have u := compact_trace law S (5*(d*S)/4) (d*S) sp (by positivity)
    (by linarith only [bound, sp]) half quarter square
    (sum _ (by positivity) (by exact le_of_eq (by ring))) avg up diff scaledX rightX leftX
    productX (by rw [show (S+2*(d*S))/4-5*(d*S)/4 = S/4-3*(d*S)/4 by ring, finishX])
  have v := compact_trace law S (d*S) 0 sp (by positivity)
    (by linarith only [bound, sp]) half quarter square
    (sum _ (by positivity) (by linarith only [mul_pos pos sp])) avg
  simp only [mul_zero, add_zero] at v
  specialize v tie square scaledY avg leftY productY finishY
  rw [show (S+2*(d*S))/4-5*(d*S)/4 = S/4-3*(d*S)/4 by ring] at u
  rw [u, v]
  exact ⟨rfl, rfl, by ring, by positivity⟩

theorem compactPair_check {p : ℕ} (hp : 3 ≤ p) (c : ℚ) :
    check ⟨Paper.localFlux, c⟩ (compactPair p) = false := by
  obtain ⟨_, _, _, _, gap, pos⟩ := compactPair_exact hp
  rw [check, decide_eq_false_iff_not]
  exact fun h => (sub_pos.mp (gap.symm ▸ pos)).not_ge h.2.2.2.2.le

theorem compactPair_checkRounded_iff {p : ℕ} (hp : 3 ≤ p) (c : ℚ) :
    checkRounded p ⟨Paper.localFlux, c⟩ (compactPair p) = true ↔ 1/4 ≤ c := by
  obtain ⟨pos, hu, hv, ord, _, _⟩ := compactPair_exact hp
  obtain ⟨_, _, drop, strict⟩ := compactPair_rounded hp
  rw [checkRounded, decide_eq_true_eq]
  constructor
  · intro h
    have outer := h.2.1.1
    change 1/(4*edgeScale) * |edgeScale| ≤ c at outer
    rwa [show 1/(4*edgeScale) * |edgeScale| = 1/4 by decide +kernel] at outer
  · intro le
    have widen {u : Triple ℚ} (h : inBox (compactPair p).lam (1/4) u) :
        inBox (compactPair p).lam c u :=
      ⟨h.1.trans le, h.2.1.trans le, h.2.2.trans le⟩
    exact ⟨pos, widen hu, widen hv, ord, sub_pos.mp (drop.symm ▸ strict)⟩

/-- A single true CFL proposal has a compact false refutation at each precision in range. -/
theorem compactPair_false_refutation {p : ℕ} (hp : 3 ≤ p) (cap : p ≤ 210) :
    let w := compactPair p
    CompactDyadicWitness w ∧ operationClaim.holds ∧ check operationClaim w = false ∧
      checkRounded p operationClaim w = true :=
  ⟨compactPair_fields hp cap, (local_holds_iff (1/4)).mpr (by decide +kernel),
    compactPair_check hp (1/4), (compactPair_checkRounded_iff hp (1/4)).mpr le_rfl⟩

/-- The first center leaves the state budget at the next precision. -/
theorem compactPair_boundary :
    (compactPair 211).u.2.1.den = 2^107 ∧ 10^32 < (compactPair 211).u.2.1.den := by
  decide +kernel

def compactOne : Witness :=
  ⟨1/4, (-1, 1/4, -1/2), (-1, 1/2, -1/2)⟩

def compactTwo : Witness :=
  ⟨1/4, (-1, -3/16, -1), (-1, -1/8, -1)⟩

/-- Opposite outer states give a common reversal at 211 and 212 bits. -/
def compactHigh : Witness :=
  let q := 1 / edgeScale
  let S := 19 * edgeScale / 16
  ⟨q/4, (S, 90*q, -S), (S, 91*q, -S)⟩

theorem compactHigh_trace {p : ℕ} (hp : p = 211 ∨ p = 212) :
    let w := compactHigh
    let q := 1 / edgeScale
    let h := H Paper.localFlux w.lam
    let g := HRounded p Paper.localFlux w.lam
    w.lam * w.u.1 = 19/64 ∧ h w.v - h w.u = 45*q/64 ∧
      g w.u = 64*q ∧ g w.v = 63*q := by
  rcases hp with rfl | rfl <;> decide +kernel

private theorem compact_reversal_data (p : ℕ) (hp : 1 ≤ p) (cap : p ≤ 212) :
    ∃ w : Witness, CompactDyadicWitness w ∧
      (RN p w.lam = w.lam ∧ Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
        Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v) ∧
      H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
      checkRounded p ⟨Paper.localFlux, 19/64⟩ w = true := by
  have states (u : Triple ℚ) (i j k : ℕ)
      (fields : CompactStates u ∧ u.1.den = 2^i ∧ u.2.1.den = 2^j ∧ u.2.2.den = 2^k) :
      CompactDyadicStates u := by
    refine ⟨fields.1, ?_⟩
    intro a ha
    simp only [List.mem_cons, List.not_mem_nil, or_false] at ha
    rcases ha with rfl | rfl | rfl
    · exact ⟨i, fields.2.1⟩
    · exact ⟨j, fields.2.2.1⟩
    · exact ⟨k, fields.2.2.2⟩

  have cases : p = 1 ∨ p = 2 ∨ (3 ≤ p ∧ p ≤ 210) ∨ p = 211 ∨ p = 212 := by omega
  rcases cases with rfl | rfl | ⟨lo, hi⟩ | high
  · refine ⟨compactOne, ⟨⟨?_, ?_, 2, ?_⟩, states _ 0 2 1 ?_,
      states _ 0 1 1 ?_⟩, ?_⟩ <;> decide +kernel
  · refine ⟨compactTwo, ⟨⟨?_, ?_, 2, ?_⟩, states _ 0 4 0 ?_,
      states _ 0 3 0 ?_⟩, ?_⟩ <;> decide +kernel
  · obtain ⟨_, _, _, _, gap, pos⟩ := compactPair_exact lo
    exact ⟨compactPair p, compactPair_fields lo hi, compactPair_inputs lo,
      sub_pos.mp (gap.symm ▸ pos), (compactPair_checkRounded_iff lo _).mpr (by decide +kernel)⟩
  · refine ⟨compactHigh, ⟨⟨by decide +kernel, by decide +kernel, 108, by decide +kernel⟩,
      states _ 0 105 0 (by decide +kernel), states _ 0 106 0 (by decide +kernel)⟩,
      ?_, by decide +kernel, ?_⟩
    · rcases high with rfl | rfl <;> decide +kernel
    · obtain ⟨_, _, u, v⟩ := compactHigh_trace high
      rw [checkRounded, decide_eq_true_eq]
      refine ⟨by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, ?_⟩
      rw [v, u]
      decide +kernel

/-- One compact witness at each precision works for every bound in the interval. -/
theorem compactDyadic_false_refutation (p : ℕ) (hp : 1 ≤ p) (cap : p ≤ 212) :
    ∃ w : Witness, CompactDyadicWitness w ∧ RN p w.lam = w.lam ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v ∧
      H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
      ∀ c : ℚ, 19/64 ≤ c → c ≤ 1/3 →
        let s : Claim := ⟨Paper.localFlux, c⟩
        check s w = false ∧ checkRounded p s w = true ∧ s.holds := by
  obtain ⟨w, fields, ⟨step, u, v⟩, inc, hit⟩ := compact_reversal_data p hp cap
  refine ⟨w, fields, step, u, v, inc, ?_⟩
  intro c lo hi s
  rw [checkRounded, decide_eq_true_eq] at hit
  obtain ⟨pos, hu, hv, ord, drop⟩ := hit
  have widen {t : Triple ℚ} (box : inBox w.lam (19/64) t) : inBox w.lam c t :=
    ⟨box.1.trans lo, box.2.1.trans lo, box.2.2.trans lo⟩
  refine ⟨?_, ?_, (local_holds_iff c).mpr hi⟩
  · rw [check, decide_eq_false_iff_not]
    exact fun h => inc.not_ge h.2.2.2.2.le
  · rw [checkRounded, decide_eq_true_eq]
    exact ⟨pos, widen hu, widen hv, ord, drop⟩

/-- Necessary precision for uniform agreement at the true local threshold. -/
theorem compactDyadic_verdict_lower {p : ℕ} (hp : 1 ≤ p)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux, 1/3⟩ w = check ⟨Paper.localFlux, 1/3⟩ w) :
    213 ≤ p := by
  by_contra! low
  obtain ⟨w, fields, _, _, _, _, all⟩ := compactDyadic_false_refutation p hp (by omega)
  obtain ⟨miss, hit, _⟩ := all (1/3) (by decide +kernel) le_rfl
  exact Bool.noConfusion (hit.symm.trans ((agree w fields).trans miss))

end CompactReversal

end NumSpec.Edge
