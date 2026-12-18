/- Kernel checks of both tree shape and refusal on other inputs. -/
namespace NumSpec.Text

example : translate "abs(max(uR,(uL-uR)^2)/9)".toList =
    some (.abs (.scale (1/9) (.max .R (.square (.sub .L .R))))) := by rfl

example : translate "uR-uL-uR+uL/3*uR^2/7".toList =
    some (.add (.sub (.sub .R .L) .R)
      (.scale (1/7) (.mul (.scale (1/3) .L) (.square .R)))) := by rfl

example : translate "uR-(uL-uR)".toList = some (.sub .R (.sub .L .R)) := by rfl

-- Each edit is legal and changes the compiled tree.
example : translate "uL-uR/2".toList = some (.sub .L (.scale (1/2) .R)) := by rfl
example : translate "uL-uR/3".toList = some (.sub .L (.scale (1/3) .R)) := by rfl
example : translate "uL-uL/2".toList = some (.sub .L (.scale (1/2) .L)) := by rfl
example : translate "uL+uR/2".toList = some (.add .L (.scale (1/2) .R)) := by rfl

-- A derivation with regrouped subtraction cannot be bound to the original.
example : parse "uR-uL-uR".toList ≠ parse "uR-(uL-uR)".toList := by
  intro h
  have hs := congrArg (Option.map Tree.spell) h
  exact (by decide +kernel :
    (parse "uR-uL-uR".toList).map Tree.spell ≠
    (parse "uR-(uL-uR)".toList).map Tree.spell) hs

example : ["", "uL^", "uR^3", "uL^22", "uR^2^2", "uL**2", "uR/0", "uL/12",
    "uL/uR", "uR/", "uX", "uL%uR", "uL+uR!", "uRuL", "uL ", "uL)", "(uL",
    "abs(uL,uR)", "max(uL)", "max(uL,uR,uL)"].all
    (fun s => (translate s.toList).isNone) = true := by decide +kernel

end NumSpec.Text
