import LimitCert

/-! Written by limit_tool.py: the limiter `ospre`, its exact step limit and the proof. Do not edit.

The limit is 13/16.
-/

set_option linter.all false

namespace LimitTool.Ospre

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else ((3 / 2) * r + (3 / 2) * r ^ 2) / (1 + r + r ^ 2)

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-! ### Piece 1: (0, inf) -/

def n1 : List ℤ := [0, 3, 3]
def d1 : List ℤ := [2, 2, 2]

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : α} (h1 : 0 < r) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith))]
  exact (quot_eq (k := (2 : α)) (top := [0, 3, 3]) (bottom := [2, 2, 2])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : α) ≤ ((1 : ℤ) : α) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 2 1 0 0 true
    ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [2, 2, 2]⟩
    ⟨[1], 1, 0, 1, 1, 0, 0, true, [], [3, 3]⟩
    ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [4, 1, 1]⟩
    ⟨[1], 1, 0, 1, 1, 0, 0, true, [], [1, 1, 4]⟩ = true := by decide +kernel

theorem loss_1 : lossCheck n1 d1 3 16 1 0 0 true
    [(true, ⟨[1], 3, 0, 1, 1, 0, 2, false, [2], [240, 848, 1648, 1584, 544, -256]⟩),
     (false, ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [0, -3, -5, -2, 4]⟩)] = true := by decide +kernel

theorem good_1 {r : α} (h1 : 0 < r) :
    Good phi 2 (((3 : ℤ) : α) / ((16 : ℤ) : α)) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_1 h1, hc, ?_⟩
  exact loss_of_check loss_1 (by push_cast <;> linarith) (fun h => absurd h (by decide))

theorem sup : limitCheck n1 d1 3 16 1 0 1 8 true
    ⟨[1], 0, 0, 1, 1, 0, 1, false, [1], [2, 2, 2]⟩
    ⟨[1], 1, 0, 1, 1, 0, 1, false, [1], [3, 5, 2, -4]⟩
    ⟨[1], 2, 0, 1, 1, 0, 1, false, [1], [48, 240, 480, 528, 336, 96]⟩
    ⟨[1], 3, 0, 1, 1, 0, 1, false, [1], [144, 1072, 2192, 2640, 2144, 1024]⟩ = true := by decide +kernel

theorem near : Near (phi : α → α) (((3 : ℤ) : α) / ((16 : ℤ) : α)) :=
  near_of_limit sup fun r x y => by
    push_cast at x y
    exact phi_1 (by linarith)

/-! ### The theorems -/

theorem good {r : α} (hr : 0 < r) : Good phi 2 (((3 : ℤ) : α) / ((16 : ℤ) : α)) r := by
  exact good_1 hr

theorem phi_inClass : LimiterClass (phi : α → α) 2 := by
  exact_mod_cast inClass_of_good (P := 2) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good hr)

theorem phi_condition_iff (lam : α) : StepCondition (phi : α → α) lam ↔ lam ≤ 13 / 16 := by
  have h := condition_iff (P := 2) (L := ((3 : ℤ) : α) / ((16 : ℤ) : α)) (by exact_mod_cast phi_inClass)
    (by norm_num) (fun r hr => good hr) (.inr near) lam
  rwa [show (1 - ((3 : ℤ) : α) / ((16 : ℤ) : α) : α) = 13 / 16 by norm_num] at h

theorem phi_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ 13 / 16 :=
  range_iff phi_inClass phi_condition_iff efix lam

theorem phi_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u) ↔ lam ≤ 13 / 16 :=
  tv_iff phi_inClass phi_condition_iff (by norm_num) efix lam

end LimitTool.Ospre

#print axioms LimitTool.Ospre.phi_inClass
#print axioms LimitTool.Ospre.phi_condition_iff
#print axioms LimitTool.Ospre.phi_range_iff
#print axioms LimitTool.Ospre.phi_tv_iff
