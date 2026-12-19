namespace NumSpec.Pipeline.Input

deriving instance DecidableEq, Lean.ToExpr for Rays.Certificate
deriving instance DecidableEq, Lean.ToExpr for Result

set_option maxRecDepth 4096

-- Quotation contributes only a data literal. The kernel independently checks
-- equality with the result on the entire input, including all nine coordinates.
elab "snapshot%" : term => return Lean.toExpr (run bytes)

def displayed : Result := snapshot%

theorem checked : run bytes = displayed := by decide +kernel

def render : Result → String
  | .malformed => "malformed"
  | .unsupported => "unsupported"
  | .inconsistent => "inconsistent"
  | .certified d v =>
    let verdict := match v with
      | none => "absent"
      | some false => "1/2 refuted"
      | some true => "1/2 holds"
    s!"certified radius={d.radius} z={d.z} l={d.l} r={d.r} proposal={verdict}"

#print axioms checked
#eval IO.println (render displayed)

end NumSpec.Pipeline.Input
