import LimitCert

/-! Written by limit_tool.py: the limiter `rational peak`, its exact step limit and the proof. Do not edit.

The limit is 44/45.
-/

set_option linter.all false

namespace LimitTool.RationalPeak

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else ((5 / 2) * r ^ 2) / (1 + 2 * r ^ 2)

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-! ### Piece 1: (0, inf) -/

def n1 : List ℤ := [0, 0, 5]
def d1 : List ℤ := [2, 0, 4]

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : α} (h1 : 0 < r) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith))]
  exact (quot_eq (k := (2 : α)) (top := [0, 0, 5]) (bottom := [2, 0, 4])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : α) ≤ ((1 : ℤ) : α) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 1 2 0 0 true
    ⟨[1], 0, 0, 1, 2, 0, 0, true, [], [2, 0, 4]⟩
    ⟨[1], 2, 0, 4, 2, 0, 0, true, [], [5]⟩
    ⟨[1], 0, 0, 1, 2, 0, 0, true, [], [4, 0, 3]⟩
    ⟨[1], 1, 0, 2, 2, 0, 0, true, [1, 2], [2, -5, 4]⟩ = true := by decide +kernel

theorem loss_1 : lossCheck n1 d1 1 45 3 0 0 true
    [(true, ⟨[-1, 2], 3, 0, 27, 3, 0, 5, false, [5], [80, 515, 1160, -720]⟩),
     (false, ⟨[1], 0, 0, 1, 3, 5, 0, true, [], [0, 0, -1, -10, 8]⟩)] = true := by decide +kernel

theorem good_1 {r : α} (h1 : 0 < r) :
    Good phi 1 (((1 : ℤ) : α) / ((45 : ℤ) : α)) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_1 h1, hc, ?_⟩
  exact loss_of_check loss_1 (by push_cast <;> linarith) (fun h => absurd h (by decide))

theorem sup : attainedCheck n1 d1 1 45 2 1 = true := by decide +kernel

theorem near : Near (phi : α → α) (((1 : ℤ) : α) / ((45 : ℤ) : α)) :=
  near_of_attained sup (r := 1 / 2) (by norm_num) (phi_1 (by norm_num))

/-! ### The theorems -/

theorem good {r : α} (hr : 0 < r) : Good phi 1 (((1 : ℤ) : α) / ((45 : ℤ) : α)) r := by
  exact good_1 hr

theorem phi_inClass : LimiterClass (phi : α → α) 1 := by
  exact_mod_cast inClass_of_good (P := 1) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good hr)

theorem phi_condition_iff (lam : α) : StepCondition (phi : α → α) lam ↔ lam ≤ 44 / 45 := by
  have h := condition_iff (P := 1) (L := ((1 : ℤ) : α) / ((45 : ℤ) : α)) (by exact_mod_cast phi_inClass)
    (by norm_num) (fun r hr => good hr) (.inr near) lam
  rwa [show (1 - ((1 : ℤ) : α) / ((45 : ℤ) : α) : α) = 44 / 45 by norm_num] at h

theorem phi_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ 44 / 45 :=
  range_iff phi_inClass phi_condition_iff efix lam

theorem phi_tv_kept (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u := by
  exact tv_kept phi_inClass phi_condition_iff (by norm_num) efix hl

theorem phi_tv_fails (efix : Bool) {lam : α} (hl : 44 / 45 < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ¬ TV (classStep phi efix nu u) ≤ TV u :=
  tv_fails phi_inClass phi_condition_iff efix hl

end LimitTool.RationalPeak

#print axioms LimitTool.RationalPeak.phi_inClass
#print axioms LimitTool.RationalPeak.phi_condition_iff
#print axioms LimitTool.RationalPeak.phi_range_iff
#print axioms LimitTool.RationalPeak.phi_tv_kept
#print axioms LimitTool.RationalPeak.phi_tv_fails
