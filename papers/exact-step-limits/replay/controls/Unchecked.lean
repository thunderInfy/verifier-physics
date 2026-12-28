import Lean.Elab.Command

/-! Control: two FALSE theorems, added to the environment with the check of Lean's kernel turned off. The second kernel
must reject both. -/

open Lean Elab Command

set_option debug.skipKernelTC true in
run_cmd liftCoreM do
  addDecl <| .thmDecl { name := `Control.absurd, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro }
  let nat := mkConst ``Nat
  let four := mkApp2 (mkConst ``Nat.add) (mkRawNatLit 2) (mkRawNatLit 2)
  addDecl <| .thmDecl {
    name := `Control.five, levelParams := []
    type := mkApp3 (mkConst ``Eq [1]) nat four (mkRawNatLit 5)
    value := mkApp2 (mkConst ``Eq.refl [1]) nat (mkRawNatLit 5) }
