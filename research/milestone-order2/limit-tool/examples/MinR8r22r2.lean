import LimitCert

/-! Written by limit_tool.py: the limiter `min(r + 8r^2, 2r, 2)`, its exact step limit and the proof. Do not edit.

The limit is 31/40.
-/

set_option linter.all false

namespace LimitTool.MinR8r22r2

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else if r ≤ 1 / 8 then r + 8 * r ^ 2
  else if r ≤ 1 then 2 * r
  else 2

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-! ### Piece 1: (0, 1/8] -/

def n1 : List ℤ := [0, 1, 8]
def d1 : List ℤ := [1]

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 8, 0, 1, false, [1], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : α} (h1 : 0 < r) (h2 : r ≤ 1 / 8) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_pos h2]
  exact (div_one _).symm.trans (quot_eq (k := (1 : α)) (top := [0, 1, 8]) (bottom := [1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : α) ≤ ((8 : ℤ) : α) * r by push_cast <;> linarith, fun _ => show ((8 : ℤ) : α) * r ≤ ((1 : ℤ) : α) by push_cast <;> linarith⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 2 8 0 1 false
    ⟨[1], 0, 0, 1, 8, 0, 1, false, [1], [1]⟩
    ⟨[1], 1, 0, 8, 8, 0, 1, false, [1], [1, 8]⟩
    ⟨[1], 0, 0, 1, 8, 0, 1, false, [1], [2, -1, -8]⟩
    ⟨[1], 1, 1, 8, 8, 0, 1, false, [1], [1]⟩ = true := by decide +kernel

theorem loss_1 : lossCheck n1 d1 9 40 8 0 1 false
    [(true, ⟨[1], 2, 1, 8, 8, 0, 1, false, [1], [4, 51, 162, 160]⟩)] = true := by decide +kernel

theorem good_1 {r : α} (h1 : 0 < r) (h2 : r ≤ 1 / 8) :
    Good phi 2 (((9 : ℤ) : α) / ((40 : ℤ) : α)) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)
  refine ⟨_, _, phi_1 h1 h2, hc, ?_⟩
  exact loss_of_check loss_1 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)

/-! ### Piece 2: (1/8, 1] -/

def n2 : List ℤ := [0, 2]
def d2 : List ℤ := [1]

theorem common_2 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 8, 1, 8, false, [8], [1]⟩ = true := by decide +kernel

theorem phi_2 {r : α} (h1 : 1 / 8 < r) (h2 : r ≤ 1) : phi r = pe n2 r / pe d2 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_neg (show ¬ r ≤ 1 / 8 from not_le.mpr (by linarith)),
    if_pos h2]
  exact (div_one _).symm.trans (quot_eq (k := (1 : α)) (top := [0, 2]) (bottom := [1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_2 (r := r)
      ⟨show ((1 : ℤ) : α) ≤ ((8 : ℤ) : α) * r by push_cast <;> linarith, fun _ => show ((8 : ℤ) : α) * r ≤ ((8 : ℤ) : α) by push_cast <;> linarith⟩
      (.inl rfl) (.inl rfl)))

theorem class_2 : classCheck n2 d2 2 8 1 8 false
    ⟨[1], 0, 0, 1, 8, 1, 8, false, [8], [1]⟩
    ⟨[1], 0, 0, 1, 8, 1, 8, false, [8], [0, 2]⟩
    ⟨[1], 0, 1, 4, 8, 1, 8, false, [8], [1]⟩
    ⟨[], 0, 0, 1, 8, 1, 8, false, [8], [1]⟩ = true := by decide +kernel

theorem loss_2 : lossCheck n2 d2 9 40 8 1 8 false
    [(true, ⟨[1], 1, 0, 1, 8, 1, 8, false, [8], [0, 0, 16, 16]⟩)] = true := by decide +kernel

theorem good_2 {r : α} (h1 : 1 / 8 < r) (h2 : r ≤ 1) :
    Good phi 2 (((9 : ℤ) : α) / ((40 : ℤ) : α)) r := by
  have hc := classAt_of_check class_2 (r := r) (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)
  refine ⟨_, _, phi_2 h1 h2, hc, ?_⟩
  exact loss_of_check loss_2 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)

/-! ### Piece 3: (1, inf) -/

def n3 : List ℤ := [2]
def d3 : List ℤ := [1]

theorem common_3 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 1, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_3 {r : α} (h1 : 1 < r) : phi r = pe n3 r / pe d3 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_neg (show ¬ r ≤ 1 / 8 from not_le.mpr (by linarith)),
    if_neg (show ¬ r ≤ 1 from not_le.mpr (by linarith))]
  exact (div_one _).symm.trans (quot_eq (k := (1 : α)) (top := [2]) (bottom := [1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_3 (r := r)
      ⟨show ((1 : ℤ) : α) ≤ ((1 : ℤ) : α) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_3 : classCheck n3 d3 2 1 1 0 true
    ⟨[1], 0, 0, 1, 1, 1, 0, true, [], [1]⟩
    ⟨[1], 0, 0, 1, 1, 1, 0, true, [], [2]⟩
    ⟨[], 0, 0, 1, 1, 1, 0, true, [], [1]⟩
    ⟨[1], 1, 0, 1, 1, 1, 0, true, [], [2]⟩ = true := by decide +kernel

theorem loss_3 : lossCheck n3 d3 9 40 1 1 0 true
    [(true, ⟨[1], 0, 0, 1, 1, 1, 4, false, [4], [-160, -496, 112, 928, -160]⟩),
     (false, ⟨[1], 0, 0, 1, 1, 4, 0, true, [], [-2, -4, 2]⟩)] = true := by decide +kernel

theorem good_3 {r : α} (h1 : 1 < r) :
    Good phi 2 (((9 : ℤ) : α) / ((40 : ℤ) : α)) r := by
  have hc := classAt_of_check class_3 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_3 h1, hc, ?_⟩
  exact loss_of_check loss_3 (by push_cast <;> linarith) (fun h => absurd h (by decide))

theorem sup : attainedCheck n1 d1 9 40 8 1 = true := by decide +kernel

theorem near : Near (phi : α → α) (((9 : ℤ) : α) / ((40 : ℤ) : α)) :=
  near_of_attained sup (r := 1 / 8) (by norm_num) (phi_1 (by norm_num) (by norm_num))

/-! ### The theorems -/

theorem good {r : α} (hr : 0 < r) : Good phi 2 (((9 : ℤ) : α) / ((40 : ℤ) : α)) r := by
  rcases le_or_gt r (1 / 8) with g | g
  · exact good_1 hr g
  have h := g
  rcases le_or_gt r (1) with g | g
  · exact good_2 h g
  replace h := g
  exact good_3 h

theorem phi_inClass : LimiterClass (phi : α → α) 2 := by
  exact_mod_cast inClass_of_good (P := 2) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good hr)

theorem phi_condition_iff (lam : α) : StepCondition (phi : α → α) lam ↔ lam ≤ 31 / 40 := by
  have h := condition_iff (P := 2) (L := ((9 : ℤ) : α) / ((40 : ℤ) : α)) (by exact_mod_cast phi_inClass)
    (by norm_num) (fun r hr => good hr) (.inr near) lam
  rwa [show (1 - ((9 : ℤ) : α) / ((40 : ℤ) : α) : α) = 31 / 40 by norm_num] at h

theorem phi_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ 31 / 40 :=
  range_iff phi_inClass phi_condition_iff efix lam

theorem phi_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u) ↔ lam ≤ 31 / 40 :=
  tv_iff phi_inClass phi_condition_iff (by norm_num) efix lam

end LimitTool.MinR8r22r2

#print axioms LimitTool.MinR8r22r2.phi_inClass
#print axioms LimitTool.MinR8r22r2.phi_condition_iff
#print axioms LimitTool.MinR8r22r2.phi_range_iff
#print axioms LimitTool.MinR8r22r2.phi_tv_iff
