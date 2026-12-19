/-! Evaluate the returned pair, including a fresh call to the forward checker. -/

namespace NumSpec.Rigidity.Synthesis.Examples

private def display (A B C W : ℚ) : IO Unit := do
  let label := s!"({A}, {B}, {C}, {W})"
  match synthesize A B C W with
  | none => IO.println s!"{label} rejected"
  | some (f, d) =>
    let matchesData := decide (observe f = (A, B, C, W))
    let probe := eval (1/2 : ℚ) (-1) f
    IO.println s!"{label} radius={d.radius} certified={Center.certify f d} matched={matchesData} probe={probe}"

private def localData (W : ℚ) : IO Unit :=
  let (A, B, C) := Inverse.observe Paper.localFlux
  display A B C W

#eval localData (3/4)
#eval localData (3/2)
#eval localData 2
#eval localData (17/11)
#eval localData (1/2)

-- Unequal axes, then the two orientations of the lift and a lift plus product.
#eval display (3/2) (1/2) (-1/4) (3/2)
#eval display (3/2) (1/2) (-1/4) (9/4)
#eval display (1/2) (3/2) (-1/4) (9/4)
#eval display (3/2) (1/2) (-1/4) 3

end NumSpec.Rigidity.Synthesis.Examples
