import Rpp0_1
import Rpp0_2
import Rpp0_3
import Rpp0_4
import Rpp0_5
import Rpp0_6
import Rpp0_7
import Rpp0_8
import Rpp1_1
import Rpp1_2
import Rpp1_3
import Rpp1_4
import Rpp1_5
import Rpp1_6
import Rpp1_7
import Rpp1_8
import Right1
import Right2
import Right3
import Right4
import Right5
import Right6
import Right7
import Right8
import Rpm1_1
import Rpm1_2
import Rpm1_3
import Rpm1_4
import Rpm1_5
import Rpm1_6
import Rpm1_7
import Rpm1_8
import Rpm2_1
import Rpm2_2
import Rpm2_3
import Rpm2_4
import Rpm2_5
import Rpm2_6
import Rpm2_7
import Rpm2_8
import Lpp0_1
import Lpp0_2
import Lpp0_3
import Lpp0_4
import Lpp0_5
import Lpp0_6
import Lpp0_7
import Lpp0_8
import Lpp1_1
import Lpp1_2
import Lpp1_3
import Lpp1_4
import Lpp1_5
import Lpp1_6
import Lpp1_7
import Lpp1_8
import Lpm0_1
import Lpm0_2
import Lpm0_3
import Lpm0_4
import Lpm0_5
import Lpm0_6
import Lpm0_7
import Lpm0_8
import Lpm1_1
import Lpm1_2
import Lpm1_3
import Lpm1_4
import Lpm1_5
import Lpm1_6
import Lpm1_7
import Lpm1_8
import Left1
import Left2
import Left3
import Left4
import Left5
import Left6
import Left7
import Left8
import Rmm0_1
import Rmm0_2
import Rmm0_3
import Rmm0_4
import Rmm1_1
import Rmm1_2
import Rmm1_3
import Rmm1_4
import Rmp0_1
import Rmp0_2
import Rmp0_3
import Rmp0_4
import Rmp1_1
import Rmp1_2
import Rmp1_3
import Rmp1_4
import Rmp2_1
import Rmp2_2
import Rmp2_3
import Rmp2_4
import Lmm0_1
import Lmm0_2
import Lmm0_3
import Lmm0_4
import Lmm1_1
import Lmm1_2
import Lmm1_3
import Lmm1_4
import Lmp0_1
import Lmp0_2
import Lmp0_3
import Lmp0_4
import Lmp1_1
import Lmp1_2
import Lmp1_3
import Lmp1_4
import Lmp2_1
import Lmp2_2
import Lmp2_3
import Lmp2_4
import LowerBound
import Failing

/-!
# The lower bound 333/400, and the whole result about the bytes of the problem file

Written by check.py. All 120 shared cells of the 20 sign cases that are possible go into `lower_of_used_leaves`.
-/

namespace OneStep
open Cone

theorem Rpp0 : ∀ C ∈ cells, Passes (Case.mk true true true .mixed).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rpp0_1.ok, Rpp0_2.ok, Rpp0_3.ok, Rpp0_4.ok, Rpp0_5.ok, Rpp0_6.ok, Rpp0_7.ok, Rpp0_8.ok⟩

theorem Rpp1 : ∀ C ∈ cells, Passes (Case.mk true true true .pos).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rpp1_1.ok, Rpp1_2.ok, Rpp1_3.ok, Rpp1_4.ok, Rpp1_5.ok, Rpp1_6.ok, Rpp1_7.ok, Rpp1_8.ok⟩

theorem Rpm0 : ∀ C ∈ cells, Passes (Case.mk true true false .mixed).system C.root := by
  rw [system_sysR]
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Right1.ok, Right2.ok, Right3.ok, Right4.ok, Right5.ok, Right6.ok, Right7.ok, Right8.ok⟩

theorem Rpm1 : ∀ C ∈ cells, Passes (Case.mk true true false .neg).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rpm1_1.ok, Rpm1_2.ok, Rpm1_3.ok, Rpm1_4.ok, Rpm1_5.ok, Rpm1_6.ok, Rpm1_7.ok, Rpm1_8.ok⟩

theorem Rpm2 : ∀ C ∈ cells, Passes (Case.mk true true false .pos).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rpm2_1.ok, Rpm2_2.ok, Rpm2_3.ok, Rpm2_4.ok, Rpm2_5.ok, Rpm2_6.ok, Rpm2_7.ok, Rpm2_8.ok⟩

theorem Lpp0 : ∀ C ∈ cells, Passes (Case.mk false true true .mixed).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lpp0_1.ok, Lpp0_2.ok, Lpp0_3.ok, Lpp0_4.ok, Lpp0_5.ok, Lpp0_6.ok, Lpp0_7.ok, Lpp0_8.ok⟩

theorem Lpp1 : ∀ C ∈ cells, Passes (Case.mk false true true .pos).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lpp1_1.ok, Lpp1_2.ok, Lpp1_3.ok, Lpp1_4.ok, Lpp1_5.ok, Lpp1_6.ok, Lpp1_7.ok, Lpp1_8.ok⟩

theorem Lpm0 : ∀ C ∈ cells, Passes (Case.mk false true false .mixed).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lpm0_1.ok, Lpm0_2.ok, Lpm0_3.ok, Lpm0_4.ok, Lpm0_5.ok, Lpm0_6.ok, Lpm0_7.ok, Lpm0_8.ok⟩

theorem Lpm1 : ∀ C ∈ cells, Passes (Case.mk false true false .neg).system C.root := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lpm1_1.ok, Lpm1_2.ok, Lpm1_3.ok, Lpm1_4.ok, Lpm1_5.ok, Lpm1_6.ok, Lpm1_7.ok, Lpm1_8.ok⟩

theorem Lpm2 : ∀ C ∈ cells, Passes (Case.mk false true false .pos).system C.root := by
  rw [system_sys]
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Left1.ok, Left2.ok, Left3.ok, Left4.ok, Left5.ok, Left6.ok, Left7.ok, Left8.ok⟩

theorem Rmm0 : ∀ C ∈ negCells, Passes (Case.mk true false false .mixed).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rmm0_1.ok, Rmm0_2.ok, Rmm0_3.ok, Rmm0_4.ok⟩

theorem Rmm1 : ∀ C ∈ negCells, Passes (Case.mk true false false .neg).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rmm1_1.ok, Rmm1_2.ok, Rmm1_3.ok, Rmm1_4.ok⟩

theorem Rmp0 : ∀ C ∈ negCells, Passes (Case.mk true false true .mixed).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rmp0_1.ok, Rmp0_2.ok, Rmp0_3.ok, Rmp0_4.ok⟩

theorem Rmp1 : ∀ C ∈ negCells, Passes (Case.mk true false true .neg).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rmp1_1.ok, Rmp1_2.ok, Rmp1_3.ok, Rmp1_4.ok⟩

theorem Rmp2 : ∀ C ∈ negCells, Passes (Case.mk true false true .pos).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Rmp2_1.ok, Rmp2_2.ok, Rmp2_3.ok, Rmp2_4.ok⟩

theorem Lmm0 : ∀ C ∈ negCells, Passes (Case.mk false false false .mixed).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lmm0_1.ok, Lmm0_2.ok, Lmm0_3.ok, Lmm0_4.ok⟩

theorem Lmm1 : ∀ C ∈ negCells, Passes (Case.mk false false false .neg).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lmm1_1.ok, Lmm1_2.ok, Lmm1_3.ok, Lmm1_4.ok⟩

theorem Lmp0 : ∀ C ∈ negCells, Passes (Case.mk false false true .mixed).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lmp0_1.ok, Lmp0_2.ok, Lmp0_3.ok, Lmp0_4.ok⟩

theorem Lmp1 : ∀ C ∈ negCells, Passes (Case.mk false false true .neg).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lmp1_1.ok, Lmp1_2.ok, Lmp1_3.ok, Lmp1_4.ok⟩

theorem Lmp2 : ∀ C ∈ negCells, Passes (Case.mk false false true .pos).system C.root := by
  simp only [negCells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨Lmp2_1.ok, Lmp2_2.ok, Lmp2_3.ok, Lmp2_4.ok⟩

/-- The cases of the certificate are `cases`, in this order. -/
theorem cases_eq : cases = [
    Case.mk true true true .mixed,
    Case.mk true true true .pos,
    Case.mk true true false .mixed,
    Case.mk true true false .neg,
    Case.mk true true false .pos,
    Case.mk true true false .crossed,
    Case.mk false true true .mixed,
    Case.mk false true true .pos,
    Case.mk false true false .mixed,
    Case.mk false true false .neg,
    Case.mk false true false .pos,
    Case.mk false true false .crossed,
    Case.mk true false false .mixed,
    Case.mk true false false .neg,
    Case.mk true false true .mixed,
    Case.mk true false true .neg,
    Case.mk true false true .pos,
    Case.mk true false true .crossed,
    Case.mk false false false .mixed,
    Case.mk false false false .neg,
    Case.mk false false true .mixed,
    Case.mk false false true .neg,
    Case.mk false false true .pos,
    Case.mk false false true .crossed] := rfl

/-- The hypothesis of `lower_of_used_leaves`, which excludes the four crossed cases. -/
theorem all_pass : ∀ k ∈ cases, k.wave ≠ .crossed → ∀ C ∈ cellsOf k.mid, Passes k.system C.root := by
  rw [cases_eq]
  exact
    List.forall_mem_cons.2 ⟨fun _ => Rpp0,
    List.forall_mem_cons.2 ⟨fun _ => Rpp1,
    List.forall_mem_cons.2 ⟨fun _ => Rpm0,
    List.forall_mem_cons.2 ⟨fun _ => Rpm1,
    List.forall_mem_cons.2 ⟨fun _ => Rpm2,
    List.forall_mem_cons.2 ⟨fun h => absurd rfl h,
    List.forall_mem_cons.2 ⟨fun _ => Lpp0,
    List.forall_mem_cons.2 ⟨fun _ => Lpp1,
    List.forall_mem_cons.2 ⟨fun _ => Lpm0,
    List.forall_mem_cons.2 ⟨fun _ => Lpm1,
    List.forall_mem_cons.2 ⟨fun _ => Lpm2,
    List.forall_mem_cons.2 ⟨fun h => absurd rfl h,
    List.forall_mem_cons.2 ⟨fun _ => Rmm0,
    List.forall_mem_cons.2 ⟨fun _ => Rmm1,
    List.forall_mem_cons.2 ⟨fun _ => Rmp0,
    List.forall_mem_cons.2 ⟨fun _ => Rmp1,
    List.forall_mem_cons.2 ⟨fun _ => Rmp2,
    List.forall_mem_cons.2 ⟨fun h => absurd rfl h,
    List.forall_mem_cons.2 ⟨fun _ => Lmm0,
    List.forall_mem_cons.2 ⟨fun _ => Lmm1,
    List.forall_mem_cons.2 ⟨fun _ => Lmp0,
    List.forall_mem_cons.2 ⟨fun _ => Lmp1,
    List.forall_mem_cons.2 ⟨fun _ => Lmp2,
    List.forall_mem_cons.2 ⟨fun h => absurd rfl h,
    List.forall_mem_nil _⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩⟩

/-- **The lower bound.** One step of the scheme in the file keeps the depth positive if `lam * S ≤ 333/400`. -/
theorem lower : p.LowerBound (333 / 400) := lower_of_used_leaves all_pass

/-- **The whole result**, about the bytes of the file: what they say, the lower bound, and a failing case above it. -/
theorem result : ∃ p, readProblem bytes = some p ∧ p.LowerBound (333 / 400) ∧ p.FailingCase (442853 / 500000) :=
  ⟨p, reads, lower, failing⟩

#print axioms lower
#print axioms result
end OneStep
