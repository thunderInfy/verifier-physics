import Coverage
import Cells
import CellsNeg

/-! The cuts of the certificate that lead to the shared cells. Written by check.py. `Cut.check` checks them. -/

namespace OneStep

def cut : Cut :=
  (.split 2 0 1 1 [1, 0, 1]
    (.split 2 1 1 1 [0, 1, 1]
      (.split 2 1 1 1 [0, 1, 2]
        (.keep 0)
        (.split 2 0 1 2 [2, 1, 4]
          (.keep 1)
          (.split 1 0 1 1 [1, 1, 2]
            (.split 2 1 1 4 [2, 5, 8]
              (.keep 2)
              (.split 1 0 2 1 [1, 3, 4]
                (.split 2 1 1 8 [2, 13, 16]
                  (.keep 3)
                  (.split 1 0 4 1 [1, 7, 8]
                    (.keep 4)
                    (.keep 5)))
                (.keep 6)))
            (.keep 7))))
      (.drop 1))
    (.drop 1))

theorem cut_ok : cut.check cells start = true := by decide +kernel

def negCut : Cut :=
  (.split 1 0 1 1 [1, 1, 0]
    (.split 2 0 2 1 [1, 1, 2]
      (.split 2 1 1 1 [0, 1, 1]
        (.split 2 1 1 1 [0, 1, 2]
          (.keep 0)
          (.split 2 1 1 2 [0, 3, 4]
            (.keep 1)
            (.keep 2)))
        (.drop 1))
      (.drop 1))
    (.split 2 0 1 1 [1, 0, 1]
      (.split 2 1 2 1 [1, 1, 2]
        (.keep 3)
        (.drop 1))
      (.drop (-1))))

theorem negCut_ok : negCut.check negCells start = true := by decide +kernel

#print axioms cut_ok
#print axioms negCut_ok
end OneStep
