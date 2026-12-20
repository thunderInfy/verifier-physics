namespace NumSpec.Edge

def macroMissThree : Witness :=
  ⟨3 / 2^109,
    (-27043212804868893898596335048023 / 2^106,
      93187212867506401471946581571083, -85829058080376738538676689173176),
    (-6760803201217223474649083762005 / 2^104,
      96481284753959537611512911539315, -85241343037519155903530272057233)⟩

def macroMissOne : Witness :=
  ⟨3 / 2^109,
    (9014404268289631299532111682673 / 2^105,
      91727480895040276315528489483147, -69877988860569053123975268667603),
    (18028808536579262599064223365349 / 2^106,
      94679542947864866473235408207840, -69698485706752376362165112199481)⟩

def macroMissB : ℚ := 289443854261878612834538734617945 / 2^109

def macroMissOneB : ℚ := macroMissOne.lam * |macroMissOne.v.2.1|

theorem macroMissB_lt_half : macroMissB < 1/2 := by decide +kernel

theorem macroMissOneB_lt : macroMissOneB < macroMissB := by decide +kernel

theorem macroMiss_states {z : Triple ℚ} (k : ℕ)
    (ha : z.1.num.natAbs < 10^32 ∧ z.1.den < 10^32 ∧ z.1.den = 2^k)
    (hb : z.2.1.num.natAbs < 10^32 ∧ z.2.1.den = 1)
    (hd : z.2.2.num.natAbs < 10^32 ∧ z.2.2.den = 1) :
    CompactDyadicStates z := by
  have fields : ∀ q ∈ [z.1, z.2.1, z.2.2], MarginState q := by
    simp
    exact ⟨⟨ha.1, ha.2.1, k, ha.2.2⟩,
      ⟨hb.1, by rw [hb.2]; decide, 0, hb.2⟩, ⟨hd.1, by rw [hd.2]; decide, 0, hd.2⟩⟩
  exact ⟨fun q h => ⟨(fields q h).1, (fields q h).2.1⟩, fun q h => (fields q h).2.2⟩

theorem macroMissThree_compact : CompactDyadicWitness macroMissThree := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 106 ?_ ?_ ?_, macroMiss_states 104 ?_ ?_ ?_⟩
  all_goals decide +kernel

theorem macroMissOne_compact : CompactDyadicWitness macroMissOne := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 105 ?_ ?_ ?_, macroMiss_states 106 ?_ ?_ ?_⟩
  all_goals decide +kernel

/-- The upper center attains the bound. Both triples fit and all coordinates increase. -/
theorem macroMissThree_exact :
    let w := macroMissThree
    w.lam * |w.v.2.1| = macroMissB ∧
    w.u.1 < w.v.1 ∧ w.u.2.1 < w.v.2.1 ∧ w.u.2.2 < w.v.2.2 ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 3 / 2^323 ∧
    check ⟨Paper.localFlux,macroMissB⟩ w = true := by decide +kernel

theorem macroMissOne_exact :
    let w := macroMissOne
    w.u.1 < w.v.1 ∧ w.u.2.1 < w.v.2.1 ∧ w.u.2.2 < w.v.2.2 ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 1 / 2^323 ∧
    check ⟨Paper.localFlux,macroMissOneB⟩ w = true := by decide +kernel

/-- The two fluxes for u are exact. Rounding their difference raises the correction. -/
theorem macroMissThree_loss :
    let w := macroMissThree
    let (a,b,d) := w.u
    let f := Paper.localFlux
    let right := evalRounded 427 b d f
    let left := evalRounded 427 a b f
    let D := eval b d f - eval a b f
    let diff := RN 427 (right - left)
    right = eval b d f ∧ left = eval a b f ∧
    diff - D = 1 / 2^214 ∧ RN 427 (w.lam * diff) - w.lam * D = 3 / 2^323 ∧
    HRounded 427 f w.lam w.u = H f w.lam w.u - 3 / 2^323 ∧
    HRounded 427 f w.lam w.v = H f w.lam w.v := by decide +kernel

/-- Both differences are exact. Rounding the correction for v raises its update. -/
theorem macroMissOne_loss :
    let w := macroMissOne
    let f := Paper.localFlux
    let D := fun z : Triple ℚ => eval z.2.1 z.2.2 f - eval z.1 z.2.1 f
    let diff := fun z : Triple ℚ =>
      RN 428 (evalRounded 428 z.2.1 z.2.2 f - evalRounded 428 z.1 z.2.1 f)
    diff w.u = D w.u ∧ diff w.v = D w.v ∧
    RN 428 (w.lam * diff w.u) = w.lam * D w.u ∧
    w.lam * D w.v - RN 428 (w.lam * diff w.v) = 1 / 2^323 ∧
    HRounded 428 f w.lam w.u = H f w.lam w.u ∧
    HRounded 428 f w.lam w.v = H f w.lam w.v + 1 / 2^323 := by decide +kernel

set_option maxHeartbeats 4000000 in
theorem macroMissThree_equal {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 427) :
    let w := macroMissThree
    HRounded p Paper.localFlux w.lam w.u = HRounded p Paper.localFlux w.lam w.v := by
  let w := macroMissThree
  let tie := fun n => HRounded n Paper.localFlux w.lam w.u = HRounded n Paper.localFlux w.lam w.v
  have block (n k : ℕ) (low : n ≤ p) (high : p < n+k)
      (ties : ∀ i : Fin k, tie (n+i.val)) : tie p := by
    simpa only [Nat.add_sub_of_le low] using ties ⟨p-n, by omega⟩
  rcases lt_or_ge p 230 with h | lo
  · exact block 214 16 lo h (by decide +kernel)
  rcases lt_or_ge p 246 with h | lo
  · exact block 230 16 lo h (by decide +kernel)
  rcases lt_or_ge p 262 with h | lo
  · exact block 246 16 lo h (by decide +kernel)
  rcases lt_or_ge p 278 with h | lo
  · exact block 262 16 lo h (by decide +kernel)
  rcases lt_or_ge p 294 with h | lo
  · exact block 278 16 lo h (by decide +kernel)
  rcases lt_or_ge p 310 with h | lo
  · exact block 294 16 lo h (by decide +kernel)
  rcases lt_or_ge p 326 with h | lo
  · exact block 310 16 lo h (by decide +kernel)
  rcases lt_or_ge p 342 with h | lo
  · exact block 326 16 lo h (by decide +kernel)
  rcases lt_or_ge p 358 with h | lo
  · exact block 342 16 lo h (by decide +kernel)
  rcases lt_or_ge p 374 with h | lo
  · exact block 358 16 lo h (by decide +kernel)
  rcases lt_or_ge p 390 with h | lo
  · exact block 374 16 lo h (by decide +kernel)
  rcases lt_or_ge p 406 with h | lo
  · exact block 390 16 lo h (by decide +kernel)
  rcases lt_or_ge p 422 with h | lo
  · exact block 406 16 lo h (by decide +kernel)
  exact block 422 6 lo (by omega) (by decide +kernel)

theorem macroMissOne_equal :
    let w := macroMissOne
    HRounded 428 Paper.localFlux w.lam w.u = HRounded 428 Paper.localFlux w.lam w.v := by
  decide +kernel

theorem macroMiss_recovery :
    let exact := fun (w : Witness) (z : Triple ℚ) =>
      HRounded 429 Paper.localFlux w.lam z = H Paper.localFlux w.lam z
    exact macroMissThree macroMissThree.u ∧ exact macroMissThree macroMissThree.v ∧
    exact macroMissOne macroMissOne.u ∧ exact macroMissOne macroMissOne.v := by decide +kernel

theorem macroMiss_verdicts {w : Witness} {p : ℕ} {b c : ℚ}
    (hit : check ⟨Paper.localFlux,b⟩ w = true) (hc : b ≤ c)
    (tie : HRounded p Paper.localFlux w.lam w.u = HRounded p Paper.localFlux w.lam w.v) :
    check ⟨Paper.localFlux,c⟩ w = true ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  rw [check, decide_eq_true_eq] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  rw [check, decide_eq_true_eq, checkRounded, decide_eq_false_iff_not]
  exact ⟨⟨pos, guard_widen bu hc, guard_widen bv hc, ord, drop⟩,
    fun h => h.2.2.2.2.ne tie.symm⟩

theorem compactDyadic_macro_range {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 428) (c : ℚ) (hc : macroMissB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  rcases hi.eq_or_lt with rfl | before
  · exact ⟨macroMissOne, macroMissOne_compact, macroMiss_verdicts
      macroMissOne_exact.2.2.2.2 (macroMissOneB_lt.le.trans hc) macroMissOne_equal⟩
  exact ⟨macroMissThree, macroMissThree_compact, macroMiss_verdicts
    macroMissThree_exact.2.2.2.2.2 hc (macroMissThree_equal lo (by omega))⟩

theorem compactDyadic_macro_miss {p : ℕ} (lo : 427 ≤ p) (hi : p ≤ 428) (c : ℚ) (hc : 1/2 ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false :=
  compactDyadic_macro_range (by omega) hi c (macroMissB_lt_half.le.trans hc)

end NumSpec.Edge
