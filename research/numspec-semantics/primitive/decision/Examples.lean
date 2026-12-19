namespace NumSpec.Primitive.Decision

set_option maxRecDepth 4096

def localBytes : List ℕ :=
  File.layout ("(uL^2+uR^2)/4-max(abs(uL),abs(uR))*(uR-uL)/2".toList.map Char.toNat)

def endpointBytes : List ℕ :=
  let s := "(max(uL,uL-uL)^2+max(uL-uL-uR,uL-uL)^2+max(uL-max(uR,uL-uL),uL-uL)^2)/2"
  File.layout (s.toList.map Char.toNat)

def zeroBytes : List ℕ := Decode.withoutProposal ("uL^2/2".toList.map Char.toNat)

def malformedBytes : List ℕ := Decode.withoutProposal ("uL+".toList.map Char.toNat)

theorem rusanov : run localBytes = some (1/3, -1/2, false) := by decide +kernel

theorem endpoint : run endpointBytes = some (1/2, 0, true) := by decide +kernel

theorem radius_zero :
    (match Pipeline.run zeroBytes with
     | .certified d _ => some d.radius
     | _ => none) = some 0 ∧ run zeroBytes = none := by decide +kernel

theorem malformed :
    Pipeline.run malformedBytes = .malformed ∧ run malformedBytes = none := by
  constructor <;> rfl

def render : Option (ℚ × ℚ × Bool) → String
  | none => "no decision"
  | some (r, z, b) =>
    let result := if b then "preserved" else "valley gains a lower bound"
    s!"radius={r} corner={z} {result}"

#eval IO.println ("Local Rusanov | " ++ render (run localBytes))
#eval IO.println ("Endpoint | " ++ render (run endpointBytes))
#eval IO.println ("Zero radius | " ++ render (run zeroBytes))
#eval IO.println ("Malformed | " ++ render (run malformedBytes))

end NumSpec.Primitive.Decision
