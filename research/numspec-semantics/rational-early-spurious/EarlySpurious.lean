namespace NumSpec.Edge

def earlySpuriousGuard : ℚ := first428E - 25/2^111

theorem earlySpurious_guard : earlySpuriousGuard < 2/5 ∧ earlySpuriousGuard ≤ asymmetricGuard := by
  decide +kernel

-- Each witness is named for the first precision assigned to it.
private def earlyAt320 : Witness :=
  ⟨3 / 2^109,
    (-87890441615823905170438088906047 / 633825300114114700748351602688,
      86538280975580460475508272153632,
      -86538280975580460475508272153632),
    (-43945220807911952585219044453021 / 316912650057057350374175801344,
      86538280975580460475508272153664,
      -86538280975580460475508272153632)⟩

private def earlyAt322 : Witness :=
  ⟨3 / 2^109,
    (-82846248602415742343649124067917 / 79228162514264337593543950336,
      86538280975580460475508272153451,
      -86538280975580460475508272153449),
    (-10355781075301967792956140508489 / 9903520314283042199192993792,
      86538280975580460475508272153515,
      -86538280975580460475508272153449)⟩

private def earlyAt323 : Witness :=
  ⟨3 / 2^109,
    (-12465230902244255781384248186183 / 2475880078570760549798248448,
      86538280975580460475508272152576,
      -86538280975580460475508272152576),
    (-99721847217954046251073985489459 / 19807040628566084398385987584,
      86538280975580460475508272152832,
      -86538280975580460475508272152576)⟩

private def earlyAt325 : Witness :=
  ⟨3 / 2^109,
    (-89158092216052134571934792111343 / 9903520314283042199192993792,
      86538280975580460475508272151680,
      -86538280975580460475508272151680),
    (-44579046108026067285967396055669 / 4951760157141521099596496896,
      86538280975580460475508272152192,
      -86538280975580460475508272151680)⟩

private def earlyAt391 : Witness :=
  ⟨9 / 2^109,
    (-24802816431548863463312231119069 / 79228162514264337593543950336,
      57692187317053640317005514768939 / 2,
      -57692187317053640317005514768937 / 2),
    (-99211265726195453853248924476271 / 316912650057057350374175801344,
      57692187317053640317005514769067 / 2,
      -57692187317053640317005514768937 / 2)⟩

private def earlyAt400 : Witness :=
  ⟨59 / 2^109,
    (-70404025200472239030921984124985 / 16,
      4400251575029514939432624007812,
      -83553214477415906721023380085899 / 10141204801825835211973625643008),
    (-70404025200472239030921984124981 / 16,
      17601006300118059757730496031253 / 4,
      -41776607238707953360511690042947 / 5070602400912917605986812821504)⟩

private def earlyAt402 : Witness :=
  ⟨3 / 2^109,
    (-91693393416508593374928198522103 / 633825300114114700748351602688,
      86538280975580460475508272153654,
      -86538280975580460475508272153650),
    (-45846696708254296687464099261049 / 316912650057057350374175801344,
      86538280975580460475508272153662,
      -86538280975580460475508272153650)⟩

private def earlyAt404 : Witness :=
  ⟨11 / 2^109,
    (-94405397427905956882372660531227 / 4,
      47202698713952978441186330265619 / 2,
      -46689876425678831092399027605291 / 1267650600228229401496703205376),
    (-94405397427905956882372660531225 / 4,
      94405397427905956882372660531273 / 4,
      -93379752851357662184798055210577 / 2535301200456458802993406410752)⟩

private def earlySpuriousSelect (p : ℕ) : Witness :=
  if p ∈ [320, 321, 326, 327, 332, 333, 338, 339, 344, 345, 350, 351, 356, 357, 362, 363,
      368, 369, 374, 375, 380, 381, 386, 387, 392, 393, 398, 399, 403] then earlyAt320 else
  if p ∈ [322, 328, 334, 340, 346, 352, 358, 364, 370, 376, 382, 388, 396] then earlyAt322 else
  if p ∈ [323, 324, 329, 330, 335, 336, 341, 342, 347, 348, 353, 354, 359, 360, 365, 366,
      371, 372, 377, 378, 383, 384, 389, 390] then earlyAt323 else
  if p ∈ [325, 331, 337, 343, 349, 355, 361, 367, 373, 379, 385] then earlyAt325 else
  if p ∈ [391, 394, 395, 397] then earlyAt391 else
  if p ∈ [400, 401] then earlyAt400 else
  if p ∈ [402] then earlyAt402 else
  earlyAt404

private def earlySpuriousStates (t : Triple ℚ) : Bool :=
  decide (CompactStates t ∧ ∀ q ∈ [t.1, t.2.1, t.2.2], q.den = 2^q.den.log2)

/-- The upper center attains the largest product. Test both checkers at that product. -/
private def earlySpuriousTest (p : ℕ) : Bool :=
  let w := earlySpuriousSelect p
  let b := w.lam * |w.v.2.1|
  let s : Claim := ⟨Paper.localFlux,b⟩
  decide ((w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 ∧ w.lam.den = 2^w.lam.den.log2) ∧
    earlySpuriousStates w.u = true ∧ earlySpuriousStates w.v = true ∧
    b ≤ earlySpuriousGuard ∧ H s.flux w.lam w.u < H s.flux w.lam w.v ∧
    checkRounded p s w = true ∧ check s w = false)

set_option maxHeartbeats 1600000 in
private theorem earlySpuriousRange {p : ℕ} (lo : 320 ≤ p) (hi : p ≤ 404) :
    earlySpuriousTest p = true := by
  have block (i : ℕ) (hi : i ≤ 8) :
      (List.range' (320+10*i) (min 10 (85-10*i))).all earlySpuriousTest = true := by
    have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 ∨ i = 8 := by
      omega
    rcases cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  apply List.all_eq_true.mp (block ((p-320)/10) (by omega))
  exact List.mem_range'.mpr ⟨(p-320)%10, by omega, by omega⟩

theorem compactDyadic_early_spurious {p : ℕ} (lo : 320 ≤ p) (hi : p ≤ 404)
    {c : ℚ} (hc : earlySpuriousGuard ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = true ∧
      check ⟨Paper.localFlux,c⟩ w = false := by
  have states {t : Triple ℚ} (h : earlySpuriousStates t = true) : CompactDyadicStates t := by
    unfold earlySpuriousStates at h
    obtain ⟨size, den⟩ := of_decide_eq_true h
    exact ⟨size, fun q hq => ⟨q.den.log2, den q hq⟩⟩
  have test := earlySpuriousRange lo hi
  unfold earlySpuriousTest at test
  obtain ⟨⟨num, den, pow⟩, u, v, bound, rise, hit, _⟩ := of_decide_eq_true test
  refine ⟨earlySpuriousSelect p, ⟨⟨num, den, _, pow⟩, states u, states v⟩, ?_, ?_⟩
  · rw [checkRounded, decide_eq_true_eq] at hit ⊢
    obtain ⟨pos, bu, bv, ord, drop⟩ := hit
    have widen := bound.trans hc
    exact ⟨pos, guard_widen bu widen, guard_widen bv widen, ord, drop⟩
  · rw [check, decide_eq_false_iff_not]
    exact fun h => rise.not_ge h.2.2.2.2.le

theorem compactDyadic_early_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : asymmetricGuard ≤ c)
    (agree : compactDyadicAgrees p c) : 405 ≤ p := by
  have lo := compactDyadic_asymmetric_lower hp hc agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_early_spurious lo (by omega)
    (earlySpurious_guard.2.trans hc)
  exact Bool.noConfusion (hit.symm.trans ((agree w hw).trans miss))

end NumSpec.Edge
