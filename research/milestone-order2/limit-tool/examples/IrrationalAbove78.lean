import LimitCert

/-! Written by limit_tool.py: the limiter `irrational above 7/8`, its exact step limit and the proof. Do not edit.

The limit is the root of 256 C^3 - 352 C^2 - 1381 C + 1445 in (40/41, 41/42).
-/

set_option linter.all false

namespace LimitTool.IrrationalAbove78

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else if r ≤ 2 then (2 * r ^ 2) / (1 + r ^ 2)
  else 8 / 5

def n1 : List ℤ := [0, 0, 2]
def d1 : List ℤ := [1, 0, 1]

def n2 : List ℤ := [8]
def d2 : List ℤ := [5]

/-! ### The number

The limit `C` is the only root of `256 C^3 - 352 C^2 - 1381 C + 1445` in `(40/41, 41/42)`. -/

def m : List ℤ := [1445, -1381, -352, 256]

def Pinned (C : ℝ) : Prop := pe m C = 0 ∧ ((1680 : ℤ) : ℝ) / ((1722 : ℤ) : ℝ) < C ∧ C < ((1681 : ℤ) : ℝ) / ((1722 : ℤ) : ℝ)

theorem unique : uniqueCheck m (-1) 1722 1680 1681
    ⟨[1], 0, 0, 1, 1722, 1680, 1681, false, [1681], [1381, 704, -768]⟩ = true := by decide +kernel

theorem pinned_iff {C : ℝ} : Pinned C ↔ (1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42) := by
  simp only [Pinned, m, pe]
  push_cast
  constructor <;> rintro ⟨h1, h2, h3⟩ <;>
    exact ⟨by linear_combination h1, by linarith, by linarith⟩

/-! A maximum of the loss, at the root of `r^3 + 4 r^2 - r - 2` in `(1/2, 1)`. -/

def K1 : List ℤ := [-2, -1, 4, 1]

theorem peak_1_shape : peakCheck n1 d1 K1
    [0, 0, 0, 0, 0, 96, 64, 64]
    20 10 20
    ⟨[1], 0, 0, 1, 20, 10, 20, false, [20], [0, 0, 0, 4, -2]⟩
    ⟨[1], 0, 0, 1, 20, 10, 20, false, [20], [0, 0, 0, 16, 48, 48, 48, 32]⟩
    ⟨[1], 0, 0, 1, 20, 10, 20, false, [20], [-1, 8, 3]⟩
    ⟨[1], 0, 0, 1, 20, 10, 20, false, [20], [0, 0, 0, 0, 0, 96, 64, 64]⟩ = true := by decide +kernel

theorem peak_1_root : (rootCheck K1 20 15 16 && decide ((10 : ℤ) ≤ 15) && decide ((16 : ℤ) ≤ 20)) = true := by decide +kernel

theorem peak_1_value : limitRootCheck n1 d1 K1 m
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1048576, 12058624, 65273856, 187924480, 300302336, 290308096, 108969984, -339361792, -787005440, -964214784, -976535552, -607731712, -258572288, -82903040, 57540608, 14417920, -524288]
    20 15 16 1722 1680 1681 3 143
    ⟨[1], 0, 0, 1, 20, 15, 16, false, [16], [0, 0, 0, 672, 2016, 2016, -25536, 28896, -6888]⟩
    ⟨[1], 0, 0, 1, 20, 15, 16, false, [16], [0, 0, 0, -656, -1968, -1968, 25584, -28864, 6888]⟩
    ⟨[1], 0, 0, 1, 20, 15, 16, false, [16], [0, 0, 0, -48, -144, -144, 2144, -2384, 572]⟩ = true := by decide +kernel

theorem peak_1 : ∃ θ : ℝ, ((10 : ℤ) : ℝ) ≤ ((20 : ℤ) : ℝ) * θ ∧ ((20 : ℤ) : ℝ) * θ ≤ ((20 : ℤ) : ℝ) ∧
    0 < pe (polyA n1 d1) θ ∧ 0 < pe (polyD n1 d1) θ ∧ (∃ C, Pinned C) ∧ ∀ C, Pinned C →
      (1 - C) * pe (polyD n1 d1) θ = pe (polyA n1 d1) θ ^ 2 ∧ ((3 : ℤ) : ℝ) / ((143 : ℤ) : ℝ) ≤ 1 - C ∧
      ∀ r : ℝ, ((10 : ℤ) : ℝ) ≤ ((20 : ℤ) : ℝ) * r → ((20 : ℤ) : ℝ) * r ≤ ((20 : ℤ) : ℝ) → Loss n1 d1 r (1 - C) :=
  peak_limit peak_1_shape peak_1_root peak_1_value unique

theorem low_le {C : ℝ} (hC : Pinned C) : ((3 : ℤ) : ℝ) / ((143 : ℤ) : ℝ) ≤ 1 - C := by
  obtain ⟨θ, -, -, -, -, -, h⟩ := peak_1
  exact (h C hC).2.1

/-! ### Piece 1: (0, 2] -/

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 0, 2, false, [2], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : ℝ} (h1 : 0 < r) (h2 : r ≤ 2) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_pos h2]
  exact (quot_eq (k := (1 : ℝ)) (top := [0, 0, 2]) (bottom := [1, 0, 1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : ℝ) ≤ ((1 : ℤ) : ℝ) * r by push_cast <;> linarith, fun _ => show ((1 : ℤ) : ℝ) * r ≤ ((2 : ℤ) : ℝ) by push_cast <;> linarith⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 1 1 0 2 false
    ⟨[1], 0, 0, 1, 1, 0, 2, false, [2], [1, 0, 1]⟩
    ⟨[1], 2, 0, 1, 1, 0, 2, false, [2], [2]⟩
    ⟨[1], 0, 0, 1, 1, 0, 2, false, [2], [2]⟩
    ⟨[-1, 1], 1, 0, 1, 1, 0, 2, false, [2], [1]⟩ = true := by decide +kernel

theorem loss_1_0 : lossCheck n1 d1 3 143 2 0 1 false
    [(true, ⟨[1], 3, 0, 2, 2, 0, 1, false, [1], [12, 36, 36, -536, 596, -143]⟩)] = true := by decide +kernel

theorem loss_1_1 : lossCheck n1 d1 3 143 1 1 2 false
    [(true, ⟨[1], 0, 0, 1, 1, 1, 2, false, [2], [0, 0, 0, 48, 144, 144, -2144, 2384, -572]⟩)] = true := by decide +kernel

theorem good_1 {C : ℝ} (hC : Pinned C) {r : ℝ} (h1 : 0 < r) (h2 : r ≤ 2) :
    Good phi 1 (1 - C) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)
  refine ⟨_, _, phi_1 h1 h2, hc, ?_⟩
  have hD := hc.D_nonneg (by linarith)
  rcases le_total r (1 / 2) with x | x
  · exact (loss_of_check loss_1_0 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)).mono (low_le hC) hD
  rcases le_total r (1) with y | y
  · obtain ⟨θ, -, -, -, -, -, h⟩ := peak_1
    exact (h C hC).2.2 r (by push_cast <;> linarith) (by push_cast <;> linarith)
  exact (loss_of_check loss_1_1 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)).mono (low_le hC) hD

/-! ### Piece 2: (2, inf) -/

theorem common_2 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_2 {r : ℝ} (h1 : 2 < r) : phi r = pe n2 r / pe d2 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_neg (show ¬ r ≤ 2 from not_le.mpr (by linarith))]
  exact (div_one _).symm.trans (quot_eq (k := (5 : ℝ)) (top := [8]) (bottom := [5])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_2 (r := r)
      ⟨show ((2 : ℤ) : ℝ) ≤ ((1 : ℤ) : ℝ) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_2 : classCheck n2 d2 1 1 2 0 true
    ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [5]⟩
    ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [8]⟩
    ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [2]⟩
    ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [-8, 5]⟩ = true := by decide +kernel

theorem loss_2_0 : lossCheck n2 d2 3 143 1 2 0 true
    [(false, ⟨[1], 1, 0, 1, 1, 2, 0, true, [], [4, 10]⟩)] = true := by decide +kernel

theorem good_2 {C : ℝ} (hC : Pinned C) {r : ℝ} (h1 : 2 < r) :
    Good phi 1 (1 - C) r := by
  have hc := classAt_of_check class_2 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_2 h1, hc, ?_⟩
  have hD := hc.D_nonneg (by linarith)
  exact (loss_of_check loss_2_0 (by push_cast <;> linarith) (fun h => absurd h (by decide))).mono (low_le hC) hD

theorem near {C : ℝ} (hC : Pinned C) : Near phi (1 - C) := by
  obtain ⟨θ, h3, h4, hA, hD, -, h⟩ := peak_1
  push_cast at h3 h4
  have h1 : 0 < θ := by linarith
  have h2 : θ ≤ 2 := by linarith
  exact near_of_eq (by linarith) (phi_1 h1 h2)
    (classAt_of_check class_1 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)).1 hA hD (h C hC).1

/-! ### The theorems -/

theorem good {C : ℝ} (hC : Pinned C) {r : ℝ} (hr : 0 < r) : Good phi 1 (1 - C) r := by
  rcases le_or_gt r (2) with g | g
  · exact good_1 hC hr g
  have h := g
  exact good_2 hC h

theorem limit_exists_unique : ∃! C : ℝ, 1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42 := by
  obtain ⟨θ, -, -, -, -, ⟨C, hC⟩, -⟩ := peak_1
  exact ⟨C, pinned_iff.mp hC, fun D hD => root_unique unique (pinned_iff.mpr hD) hC⟩

theorem phi_inClass : LimiterClass (phi : ℝ → ℝ) 1 := by
  obtain ⟨C, hC, -⟩ := limit_exists_unique
  exact_mod_cast inClass_of_good (P := 1) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good (pinned_iff.mpr hC) hr)

theorem phi_condition_iff {C : ℝ} (hC : (1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42))
    (lam : ℝ) : StepCondition (phi : ℝ → ℝ) lam ↔ lam ≤ C := by
  have hC' := pinned_iff.mpr hC
  have h := condition_iff (P := 1) (L := 1 - C) (by exact_mod_cast phi_inClass)
    (le_trans (by norm_num) (low_le hC')) (fun r hr => good hC' hr) (.inr (near hC')) lam
  rwa [sub_sub_cancel] at h

theorem phi_range_iff {C : ℝ} (hC : (1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42))
    (efix : Bool) (lam : ℝ) :
    (∀ (N : ℕ) [NeZero N] (nu : ℝ) (u : ZMod N → ℝ), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ C :=
  range_iff phi_inClass (phi_condition_iff hC) efix lam

theorem phi_tv_kept (efix : Bool) {lam : ℝ} (hl : lam ≤ 7 / 8) :
    ∀ (N : ℕ) [NeZero N] (nu : ℝ) (u : ZMod N → ℝ), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u := by
  obtain ⟨C, hC, -⟩ := limit_exists_unique
  exact tv_kept phi_inClass (phi_condition_iff hC) (by linarith [hC.2.1, hC.2.2]) efix hl

theorem phi_tv_fails {C : ℝ} (hC : (1445 - 1381 * C - 352 * C ^ 2 + 256 * C ^ 3 = 0 ∧ 40 / 41 < C ∧ C < 41 / 42))
    (efix : Bool) {lam : ℝ} (hl : C < lam) :
    ∃ (nu : ℝ) (u : ZMod 6 → ℝ), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ¬ TV (classStep phi efix nu u) ≤ TV u :=
  tv_fails phi_inClass (phi_condition_iff hC) efix hl

end LimitTool.IrrationalAbove78

#print axioms LimitTool.IrrationalAbove78.limit_exists_unique
#print axioms LimitTool.IrrationalAbove78.phi_inClass
#print axioms LimitTool.IrrationalAbove78.phi_condition_iff
#print axioms LimitTool.IrrationalAbove78.phi_range_iff
#print axioms LimitTool.IrrationalAbove78.phi_tv_kept
#print axioms LimitTool.IrrationalAbove78.phi_tv_fails
