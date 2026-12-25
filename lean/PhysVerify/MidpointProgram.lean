import PhysVerify.Kernel

/-!
# The implicit-midpoint oscillator program

`benchmark/kernels/oscillator-implicit-midpoint.json` as `physverify/kernel.py` serializes it
(`Kernel.lean_prog`). Variables: `q = 0`, `p = 1`, `h = 2`, `w = 3`, `qn = 4` (temporary).
`tests/test_midpoint_rounding.py` compares the literal below with the serializer's output.
-/

namespace PhysVerify
open Expr

/-- `qn := ((4 - h²w²) q + 4 h p) / (4 + h²w²);  p := ((4 - h²w²) p - 4 h w² q) / (4 + h²w²);
q := qn`. -/
def midpointProg : Prog :=
  ([(4, (.div (.add (.mul (.sub (.lit (4 : ℚ)) (.mul (.powi (.var 2) (2)) (.powi (.var 3) (2))))
        (.var 0)) (.mul (.mul (.lit (4 : ℚ)) (.var 2)) (.var 1)))
      (.add (.lit (4 : ℚ)) (.mul (.powi (.var 2) (2)) (.powi (.var 3) (2)))))),
    (1, (.div (.sub (.mul (.sub (.lit (4 : ℚ)) (.mul (.powi (.var 2) (2)) (.powi (.var 3) (2))))
        (.var 1)) (.mul (.mul (.mul (.lit (4 : ℚ)) (.var 2)) (.powi (.var 3) (2))) (.var 0)))
      (.add (.lit (4 : ℚ)) (.mul (.powi (.var 2) (2)) (.powi (.var 3) (2)))))),
    (0, (.var 4))] : Prog)

end PhysVerify
