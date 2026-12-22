import Left1
import Left2
import Left3
import Left4
import Left5
import Left6
import Left7
import Left8
import Right1
import Right2
import Right3
import Right4
import Right5
import Right6
import Right7
import Right8

/-! Two sign cases on every shared cell with `v2 > 0`. Written by check.py. -/

namespace OneStep

/-- Inequality (L), both wave speeds positive, no root in the target. -/
theorem sign_case : ∀ C ∈ cells, C.LeftBound := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨leftBound_of_check Left1.ok,
    leftBound_of_check Left2.ok,
    leftBound_of_check Left3.ok,
    leftBound_of_check Left4.ok,
    leftBound_of_check Left5.ok,
    leftBound_of_check Left6.ok,
    leftBound_of_check Left7.ok,
    leftBound_of_check Left8.ok⟩

/-- Inequality (R), one wave speed of each sign, with the root. -/
theorem hard_sign_case : ∀ C ∈ cells, C.RightBound := by
  simp only [cells, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨rightBound_of_check Right1.ok,
    rightBound_of_check Right2.ok,
    rightBound_of_check Right3.ok,
    rightBound_of_check Right4.ok,
    rightBound_of_check Right5.ok,
    rightBound_of_check Right6.ok,
    rightBound_of_check Right7.ok,
    rightBound_of_check Right8.ok⟩

#print axioms sign_case
#print axioms hard_sign_case
end OneStep
