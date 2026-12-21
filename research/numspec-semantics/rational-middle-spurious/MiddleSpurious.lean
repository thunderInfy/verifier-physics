namespace NumSpec.Edge

def middleSpuriousGuard : ℚ := first428E - 2745343095267/2^111

theorem middleSpurious_guard :
    1/4 ≤ middleSpuriousGuard ∧ middleSpuriousGuard < first428E - 25/2^111 := by
  decide +kernel

-- Each witness is named for the first precision assigned to it.
private def middleAt214 : Witness :=
  ⟨3 / 2^109,
    (-81693038681637137345502520191565 / 18446744073709551616,
      86538280975580460474512603290752,
      -86538280975580460474512603290752),
    (-10211629835204642168187815023945 / 2305843009213693952,
      86538280975580460474787481197696,
      -86538280975580460474512603290752)⟩

private def middleAt216 : Witness :=
  ⟨3 / 2^109,
    (-81693038681391565065021261785677 / 1152921504606846976,
      86538280975580460459577570346795,
      -86538280975580460459577570346793),
    (-10211629835173945633127657723209 / 144115188075855872,
      86538280975580460463975616857899,
      -86538280975580460459577570346793)⟩

private def middleAt217 : Witness :=
  ⟨11 / 2^109,
    (-49841716782857951778016702448989 / 147573952589676412928,
      94405397427905956882088724147883 / 4,
      -94405397427905956882088724147881 / 4),
    (-99683433565715903556033404897973 / 295147905179352825856,
      94405397427905956882123083886251 / 4,
      -94405397427905956882088724147881 / 4)⟩

private def middleAt222 : Witness :=
  ⟨3 / 2^109,
    (-24314242762842845509234827023587 / 2305843009213693952,
      86538280975580460473344372186283,
      -86538280975580460473344372186281),
    (-97256971051371382036939308094343 / 9223372036854775808,
      86538280975580460473481811139755,
      -86538280975580460473344372186281)⟩

private def middleAt225 : Witness :=
  ⟨9 / 2^109,
    (-84885640193241746114280460240571 / 36893488147419103232,
      57692187317053640315975231651243 / 2,
      -57692187317053640315975231651241 / 2),
    (-42442820096620873057140230120283 / 18446744073709551616,
      57692187317053640316250109558187 / 2,
      -57692187317053640315975231651241 / 2)⟩

private def middleAt230 : Witness :=
  ⟨3 / 2^109,
    (-82256438948151084161152167793911 / 576460752303423488,
      86538280975580460443451399806080,
      -86538280975580460443451399806080),
    (-41128219474075542080576083896953 / 288230376151711744,
      86538280975580460452247492828288,
      -86538280975580460443451399806080)⟩

private def middleSpuriousSelect (p : ℕ) : Witness :=
  if p ∈ [214, 215, 219, 223, 224, 226, 227, 228, 229, 234, 240, 245, 246, 251, 252, 257,
      258, 263, 264, 269, 270, 275, 276, 281, 282, 287, 288, 293, 294, 299, 300, 305, 306,
      311, 312, 317, 318] then middleAt214 else
  if p ∈ [216, 218, 220, 221, 232, 237, 238, 243, 244, 249, 250, 255, 256, 261, 262, 267,
      268, 273, 274, 279, 280, 285, 286, 291, 292, 297, 298, 303, 304,
      309, 310, 315, 316] then middleAt216 else
  if p ∈ [217, 319] then middleAt217 else
  if p ∈ [222, 231, 242, 248, 254, 260, 266, 272, 278, 284, 290, 296,
      302, 308, 314] then middleAt222 else
  if p ∈ [225, 236, 239] then middleAt225 else
  middleAt230

private def middleSpuriousStates (t : Triple ℚ) : Bool :=
  decide (CompactStates t ∧ ∀ q ∈ [t.1, t.2.1, t.2.2], q.den = 2^q.den.log2)

/-- The upper center attains the largest product. Test both checkers at that product. -/
private def middleSpuriousTest (p : ℕ) : Bool :=
  let w := middleSpuriousSelect p
  let b := w.lam * |w.v.2.1|
  let s : Claim := ⟨Paper.localFlux,b⟩
  decide ((w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 ∧ w.lam.den = 2^w.lam.den.log2) ∧
    middleSpuriousStates w.u = true ∧ middleSpuriousStates w.v = true ∧
    b ≤ middleSpuriousGuard ∧ H s.flux w.lam w.u < H s.flux w.lam w.v ∧
    checkRounded p s w = true ∧ check s w = false)

set_option maxHeartbeats 1600000 in
private theorem middleSpuriousRange {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 319) :
    middleSpuriousTest p = true := by
  have block (i : ℕ) (hi : i ≤ 10) :
      (List.range' (214+10*i) (min 10 (106-10*i))).all middleSpuriousTest = true := by
    have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 ∨
        i = 8 ∨ i = 9 ∨ i = 10 := by
      omega
    rcases cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
      decide +kernel
  apply List.all_eq_true.mp (block ((p-214)/10) (by omega))
  exact List.mem_range'.mpr ⟨(p-214)%10, by omega, by omega⟩

theorem compactDyadic_middle_spurious {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 319)
    {c : ℚ} (hc : middleSpuriousGuard ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = true ∧
      check ⟨Paper.localFlux,c⟩ w = false := by
  have states {t : Triple ℚ} (h : middleSpuriousStates t = true) : CompactDyadicStates t := by
    unfold middleSpuriousStates at h
    obtain ⟨size, den⟩ := of_decide_eq_true h
    exact ⟨size, fun q hq => ⟨q.den.log2, den q hq⟩⟩
  have test := middleSpuriousRange lo hi
  unfold middleSpuriousTest at test
  obtain ⟨⟨num, den, pow⟩, u, v, bound, rise, hit, _⟩ := of_decide_eq_true test
  refine ⟨middleSpuriousSelect p, ⟨⟨num, den, _, pow⟩, states u, states v⟩, ?_, ?_⟩
  · rw [checkRounded, decide_eq_true_eq] at hit ⊢
    obtain ⟨pos, bu, bv, ord, drop⟩ := hit
    have widen := bound.trans hc
    exact ⟨pos, guard_widen bu widen, guard_widen bv widen, ord, drop⟩
  · rw [check, decide_eq_false_iff_not]
    exact fun h => rise.not_ge h.2.2.2.2.le

theorem compactDyadic_middle_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : middleSpuriousGuard ≤ c)
    (agree : compactDyadicAgrees p c) : 320 ≤ p := by
  have lo := compactDyadic_quarter_lower hp c (middleSpurious_guard.1.trans hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_middle_spurious lo (by omega) hc
  exact Bool.noConfusion (hit.symm.trans ((agree w hw).trans miss))

end NumSpec.Edge
