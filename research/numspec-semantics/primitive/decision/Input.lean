namespace NumSpec.Primitive.Decision.Input

set_option maxRecDepth 4096

-- Quote data only. The kernel recomputes the decision on the full byte list.
elab "primitiveResult%" : term => return Lean.toExpr (run bytes)

def displayed : Option (ℚ × ℚ × Bool) := primitiveResult%

theorem checked : run bytes = displayed := by decide +kernel

#eval IO.println ("File | " ++ render displayed)

end NumSpec.Primitive.Decision.Input
