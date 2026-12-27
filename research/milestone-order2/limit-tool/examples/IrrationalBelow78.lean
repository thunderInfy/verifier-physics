import LimitCert

/-! Written by limit_tool.py: the limiter `irrational below 7/8`, its exact step limit and the proof. Do not edit.

The limit is the root of 18579456 C^7 - 60650496 C^6 - 72323680 C^5 + 621041041 C^4 - 1207435696 C^3 + 1152432746 C^2 - 566915736 C + 115581501 in (11/13, 72/85).
-/

set_option linter.all false

namespace LimitTool.IrrationalBelow78

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else (r + 2 * r ^ 2) / (1 + r ^ 3)

def n1 : List ℤ := [0, 1, 2]
def d1 : List ℤ := [1, 0, 0, 1]

/-! ### The number

The limit `C` is the only root of `18579456 C^7 - 60650496 C^6 - 72323680 C^5 + 621041041 C^4 - 1207435696 C^3 + 1152432746 C^2 - 566915736 C + 115581501` in `(11/13, 72/85)`. -/

def m : List ℤ := [115581501, -566915736, 1152432746, -1207435696, 621041041, -72323680, -60650496, 18579456]

def Pinned (C : ℝ) : Prop := pe m C = 0 ∧ ((935 : ℤ) : ℝ) / ((1105 : ℤ) : ℝ) < C ∧ C < ((936 : ℤ) : ℝ) / ((1105 : ℤ) : ℝ)

theorem unique : uniqueCheck m (-1) 1105 935 936
    ⟨[1], 0, 0, 1, 1105, 935, 936, false, [936], [566915736, -2304865492, 3622307088, -2484164164, 361618400, 363902976, -130056192]⟩ = true := by decide +kernel

theorem pinned_iff {C : ℝ} : Pinned C ↔ (115581501 - 566915736 * C + 1152432746 * C ^ 2 - 1207435696 * C ^ 3 + 621041041 * C ^ 4 - 72323680 * C ^ 5 - 60650496 * C ^ 6 + 18579456 * C ^ 7 = 0 ∧ 11 / 13 < C ∧ C < 72 / 85) := by
  simp only [Pinned, m, pe]
  push_cast
  constructor <;> rintro ⟨h1, h2, h3⟩ <;>
    exact ⟨by linear_combination h1, by linarith, by linarith⟩

/-! A maximum of the loss, at the root of `8 r^7 + 12 r^6 + 14 r^5 + 30 r^4 + 32 r^3 - 8 r^2 - 13 r + 1` in `(1/2, 1)`. -/

def K1 : List ℤ := [1, -13, -8, 32, 30, 14, 12, 8]

theorem peak_1_shape : peakCheck n1 d1 K1
    [0, 0, 0, 8, 24, 16]
    306 153 306
    ⟨[1], 0, 0, 1, 306, 153, 306, false, [306], [0, 1, 2, 4, 0, -2]⟩
    ⟨[1], 0, 0, 1, 306, 153, 306, false, [306], [0, 0, 8, 40, 64, 40, 40, 64, 32]⟩
    ⟨[1], 0, 0, 1, 306, 153, 306, false, [306], [-13, -16, 96, 120, 70, 72, 56]⟩
    ⟨[1], 0, 0, 1, 306, 153, 306, false, [306], [0, 0, 0, 8, 24, 16]⟩ = true := by decide +kernel

theorem peak_1_root : (rootCheck K1 306 162 170 && decide ((153 : ℤ) ≤ 162) && decide ((170 : ℤ) ≤ 306)) = true := by decide +kernel

theorem peak_1_value : limitRootCheck n1 d1 K1 m
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -37246676992, -1021809848320, -7760647032832, 59988988866560, 1797228972695552, 19033148114952192, 126882695171538944, 602805309330784256, 2142869800400576512, 5800325391884148736, 11844608551991361536, 17119642409541042176, 12380294505664319488, -17555753394042351616, -90427168943781859328, -222488401005223694336, -422141878945184899072, -675147382209876238336, -929218525988651393024, -1102127826100164157440, -1112970227930671120384, -899400021537135345664, -416581841558885515264, 334706798610963218432, 1264461686943188811776, 2221058289028452483072, 3070765449856552960000, 3708662352524318769152, 4027694734004947255296, 3972360116899452223488, 3604468145585703419904, 3038827562915337928704, 2358977509332229160960, 1651854659804563374080, 1034496545813967536128, 576918909982720000000, 266929253748285374464, 75457727497585819648, -12346904276605075456, -28276908570364870656, -18439899515420409856, -8871296529341087744, -2833450080039075840, 473064493836402688, 930818465012383744, 187836032459210752, -129890284916965376, -36124949089353728, 24502640767401984, 8434675886325760, -2569175952261120, -1113225458352128, 126891319099392, 72004052975616, -608811614208, -1217623228416]
    306 162 170 1105 935 936 17 111
    ⟨[1], 0, 0, 1, 306, 162, 170, false, [170], [0, 0, 255, 2380, -2380, -10880, -6460, 19720, 23120, 0, -4420]⟩
    ⟨[1], 0, 0, 1, 306, 162, 170, false, [170], [0, 0, -247, -2340, 2444, 10920, 6500, -19656, -23088, 0, 4420]⟩
    ⟨[1], 0, 0, 1, 306, 162, 170, false, [170], [0, 0, -25, -236, 244, 1096, 652, -1976, -2320, 0, 444]⟩ = true := by decide +kernel

theorem peak_1 : ∃ θ : ℝ, ((153 : ℤ) : ℝ) ≤ ((306 : ℤ) : ℝ) * θ ∧ ((306 : ℤ) : ℝ) * θ ≤ ((306 : ℤ) : ℝ) ∧
    0 < pe (polyA n1 d1) θ ∧ 0 < pe (polyD n1 d1) θ ∧ (∃ C, Pinned C) ∧ ∀ C, Pinned C →
      (1 - C) * pe (polyD n1 d1) θ = pe (polyA n1 d1) θ ^ 2 ∧ ((17 : ℤ) : ℝ) / ((111 : ℤ) : ℝ) ≤ 1 - C ∧
      ∀ r : ℝ, ((153 : ℤ) : ℝ) ≤ ((306 : ℤ) : ℝ) * r → ((306 : ℤ) : ℝ) * r ≤ ((306 : ℤ) : ℝ) → Loss n1 d1 r (1 - C) :=
  peak_limit peak_1_shape peak_1_root peak_1_value unique

theorem low_le {C : ℝ} (hC : Pinned C) : ((17 : ℤ) : ℝ) / ((111 : ℤ) : ℝ) ≤ 1 - C := by
  obtain ⟨θ, -, -, -, -, -, h⟩ := peak_1
  exact (h C hC).2.1

/-! ### Piece 1: (0, inf) -/

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : ℝ} (h1 : 0 < r) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith))]
  exact (quot_eq (k := (1 : ℝ)) (top := [0, 1, 2]) (bottom := [1, 0, 0, 1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : ℝ) ≤ ((1 : ℤ) : ℝ) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 2 2 0 0 true
    ⟨[1], 0, 0, 1, 2, 0, 0, true, [], [1, 0, 0, 1]⟩
    ⟨[1], 1, 0, 2, 2, 0, 0, true, [], [1, 2]⟩
    ⟨[1], 0, 0, 1, 2, 0, 0, true, [2], [2, -1, -2, 2]⟩
    ⟨[1], 1, 0, 2, 2, 0, 0, true, [1, 2], [1, -2, 0, 2]⟩ = true := by decide +kernel

theorem loss_1_0 : lossCheck n1 d1 17 111 2 0 1 false
    [(true, ⟨[1], 2, 0, 4, 2, 0, 1, false, [1], [25, 236, -244, -1096, -652, 1976, 2320, 0, -444]⟩)] = true := by decide +kernel

theorem loss_1_1 : lossCheck n1 d1 17 111 1 1 0 true
    [(true, ⟨[1], 0, 0, 1, 1, 1, 2, false, [2], [0, 0, 25, 236, -244, -1096, -652, 1976, 2320, 0, -444]⟩),
     (false, ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [0, -1, -2, -4, 0, 2]⟩)] = true := by decide +kernel

theorem good_1 {C : ℝ} (hC : Pinned C) {r : ℝ} (h1 : 0 < r) :
    Good phi 2 (1 - C) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_1 h1, hc, ?_⟩
  have hD := hc.D_nonneg (by linarith)
  rcases le_total r (1 / 2) with x | x
  · exact (loss_of_check loss_1_0 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)).mono (low_le hC) hD
  rcases le_total r (1) with y | y
  · obtain ⟨θ, -, -, -, -, -, h⟩ := peak_1
    exact (h C hC).2.2 r (by push_cast <;> linarith) (by push_cast <;> linarith)
  exact (loss_of_check loss_1_1 (by push_cast <;> linarith) (fun h => absurd h (by decide))).mono (low_le hC) hD

theorem near {C : ℝ} (hC : Pinned C) : Near phi (1 - C) := by
  obtain ⟨θ, h3, h4, hA, hD, -, h⟩ := peak_1
  push_cast at h3 h4
  have h1 : 0 < θ := by linarith
  exact near_of_eq (by linarith) (phi_1 h1)
    (classAt_of_check class_1 (by push_cast <;> linarith) (fun h => absurd h (by decide))).1 hA hD (h C hC).1

/-! ### The theorems -/

theorem good {C : ℝ} (hC : Pinned C) {r : ℝ} (hr : 0 < r) : Good phi 2 (1 - C) r := by
  exact good_1 hC hr

theorem limit_exists_unique : ∃! C : ℝ, 115581501 - 566915736 * C + 1152432746 * C ^ 2 - 1207435696 * C ^ 3 + 621041041 * C ^ 4 - 72323680 * C ^ 5 - 60650496 * C ^ 6 + 18579456 * C ^ 7 = 0 ∧ 11 / 13 < C ∧ C < 72 / 85 := by
  obtain ⟨θ, -, -, -, -, ⟨C, hC⟩, -⟩ := peak_1
  exact ⟨C, pinned_iff.mp hC, fun D hD => root_unique unique (pinned_iff.mpr hD) hC⟩

theorem phi_inClass : LimiterClass (phi : ℝ → ℝ) 2 := by
  obtain ⟨C, hC, -⟩ := limit_exists_unique
  exact_mod_cast inClass_of_good (P := 2) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good (pinned_iff.mpr hC) hr)

theorem phi_condition_iff {C : ℝ} (hC : (115581501 - 566915736 * C + 1152432746 * C ^ 2 - 1207435696 * C ^ 3 + 621041041 * C ^ 4 - 72323680 * C ^ 5 - 60650496 * C ^ 6 + 18579456 * C ^ 7 = 0 ∧ 11 / 13 < C ∧ C < 72 / 85))
    (lam : ℝ) : StepCondition (phi : ℝ → ℝ) lam ↔ lam ≤ C := by
  have hC' := pinned_iff.mpr hC
  have h := condition_iff (P := 2) (L := 1 - C) (by exact_mod_cast phi_inClass)
    (le_trans (by norm_num) (low_le hC')) (fun r hr => good hC' hr) (.inr (near hC')) lam
  rwa [sub_sub_cancel] at h

theorem phi_range_iff {C : ℝ} (hC : (115581501 - 566915736 * C + 1152432746 * C ^ 2 - 1207435696 * C ^ 3 + 621041041 * C ^ 4 - 72323680 * C ^ 5 - 60650496 * C ^ 6 + 18579456 * C ^ 7 = 0 ∧ 11 / 13 < C ∧ C < 72 / 85))
    (efix : Bool) (lam : ℝ) :
    (∀ (N : ℕ) [NeZero N] (nu : ℝ) (u : ZMod N → ℝ), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ C :=
  range_iff phi_inClass (phi_condition_iff hC) efix lam

theorem phi_tv_iff {C : ℝ} (hC : (115581501 - 566915736 * C + 1152432746 * C ^ 2 - 1207435696 * C ^ 3 + 621041041 * C ^ 4 - 72323680 * C ^ 5 - 60650496 * C ^ 6 + 18579456 * C ^ 7 = 0 ∧ 11 / 13 < C ∧ C < 72 / 85))
    (efix : Bool) (lam : ℝ) :
    (∀ (N : ℕ) [NeZero N] (nu : ℝ) (u : ZMod N → ℝ), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u) ↔ lam ≤ C :=
  tv_iff phi_inClass (phi_condition_iff hC) (by linarith [hC.2.1, hC.2.2]) efix lam

end LimitTool.IrrationalBelow78

#print axioms LimitTool.IrrationalBelow78.limit_exists_unique
#print axioms LimitTool.IrrationalBelow78.phi_inClass
#print axioms LimitTool.IrrationalBelow78.phi_condition_iff
#print axioms LimitTool.IrrationalBelow78.phi_range_iff
#print axioms LimitTool.IrrationalBelow78.phi_tv_iff
