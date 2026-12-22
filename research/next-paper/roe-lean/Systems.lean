import RightCase

/-!
# The polynomial systems of all 24 sign cases

A sign case is a face, the sign of the velocity `U` of the middle cell, the sign of the velocity `V` of the neighbour, and
the signs of the two wave speeds on the face. `Case.system` writes the inequality and the constraints of a case as
polynomials; `sys` and `sysR` are two of them, by definition (`system_sys`, `system_sysR`). Coordinates as in SignCase.lean,
but 1 is `|U|` and 5 is `|V|`: with the signs of the case, `U` is `± (f 1)` and `V` is `± (f 5)`.
-/

namespace OneStep
open Cone Cone.Poly

/-- The signs of the smaller and the larger wave speed on a face. `crossed` (smaller one positive, larger one negative)
is in the certificate and never happens. -/
inductive Wave where
  | mixed | neg | pos | crossed
deriving DecidableEq, Repr

structure Case where
  /-- the right face (inequality (R)) or the left face (inequality (L)) -/
  right : Bool
  /-- the middle cell does not move to the left; if false, it does not move to the right -/
  mid : Bool
  /-- the same for the neighbour -/
  nb : Bool
  wave : Wave
deriving DecidableEq, Repr

/-- `1` or `-1`. -/
def sg : Bool → ℤ
  | true => 1
  | false => -1

/-- `t - z - u` and `t - z + u`, in this order if the sign is `+`. -/
noncomputable def slack (s : Bool) (t z u : Poly) : List Surd :=
  match s with
  | true => [(add t (smul (-1) (add z u)), c 0), (add t (add (smul (-1) z) u), c 0)]
  | false => [(add t (add (smul (-1) z) u), c 0), (add t (smul (-1) (add z u)), c 0)]

/-- `± u ± y`. -/
noncomputable def pm (s t : Bool) (u y : Poly) : Poly :=
  match s, t with
  | true, true => add u y
  | false, false => smul (-1) (add u y)
  | true, false => add u (smul (-1) y)
  | false, true => add (smul (-1) u) y

/-- `± b ũ ± b c`: `b ũ = 2 (z U + a V)` is the sum of the wave speeds and `b c = (z + a) q` half their distance, both
times `b = 2 (z + a)`, up to the factor 2 in `b`. -/
noncomputable def speed (s t : Bool) (f : ℕ → Poly) (k : ℤ) (plus : Bool) : Surd :=
  (add (smul (k * (2 * sg s)) (mul (f 0) (f 1))) (smul (k * (2 * sg t)) (mul (f 4) (f 5))),
    match plus with
    | true => add (f 0) (f 4)
    | false => smul (-1) (add (f 0) (f 4)))

/-- The constraints on the wave speeds, in the order of the certificate. If `U` and `V` have the same sign, one of the two
speeds has that sign too and the certificate has no constraint for it. For `pos` with opposite signs the certificate also
lists that the larger speed is positive. No tree uses that, and it is left out here. -/
noncomputable def waves (s t : Bool) (w : Wave) (f : ℕ → Poly) : List Surd :=
  match s, t, w with
  | true, true, .mixed => [speed s t f (-1) true]
  | false, false, .mixed => [speed s t f 1 true]
  | _, _, .mixed => [speed s t f (-1) true, speed s t f 1 true]
  | _, _, .pos => [speed s t f 1 false]
  | false, false, .neg => [speed s t f (-1) false]
  | _, _, .neg => [speed s t f (-1) true, speed s t f (-1) false]
  | _, _, .crossed => [speed s t f 1 false, speed s t f (-1) false]

/-- `(z + a) (a⁴ - z⁴) + 2 z a (U - V) (-a V - z U)`, up to the sign of the two last factors. -/
noncomputable def rest (same : Bool) (f : ℕ → Poly) : Poly :=
  add (mul (add (f 0) (f 4)) (add (mul (mul (f 4) (f 4)) (mul (f 4) (f 4)))
      (smul (-1) (mul (mul (f 0) (f 0)) (mul (f 0) (f 0))))))
    (match same with
    | false => smul 2 (mul (mul (mul (f 0) (f 4)) (add (f 1) (f 5))) (add (mul (f 4) (f 5)) (smul (-1) (mul (f 0) (f 1)))))
    | true => smul (-2) (mul (mul (mul (f 0) (f 4)) (add (f 1) (smul (-1) (f 5)))) (add (mul (f 4) (f 5)) (mul (f 0) (f 1)))))

/-- The inequality of the case. (R) is `2^20 (φ - F) ≥ 0` and (L) is `832563 * 2^20 (T/C1 - φ + F) ≥ 0`; if a root is left,
both times `2 (1 + a) q`. The flux `F` is the momentum of the left cell of the face for `pos`, of the right cell for `neg`. -/
noncomputable def goal (k : Case) (f : ℕ → Poly) : Surd :=
  match k.right, k.wave with
  | true, .mixed => (smul 1048576 (rest (k.mid == k.nb) f), rootR k f)
  | true, .crossed => (smul (-1048576) (rest (k.mid == k.nb) f), rootR k f)
  | true, .pos => (add (f 3) (smul (-1048576 * sg k.mid) (f 1)), c 0)
  | true, .neg => (add (mul (mul (f 0) (f 0)) (f 3)) (smul (-1048576 * sg k.nb) (mul (mul (f 4) (f 4)) (f 5))), c 0)
  | false, .mixed => (smul 873005580288 (rest (k.mid == k.nb) f), rootL k f)
  | false, .crossed => (smul (-873005580288) (rest (k.mid == k.nb) f), rootL k f)
  | false, .pos => (add (mul (add (smul 1048576000000 (f 2)) (smul (-832563) (f 3))) (mul (f 0) (f 0)))
      (smul (873005580288 * sg k.nb) (mul (mul (f 4) (f 4)) (f 5))), c 0)
  | false, .neg => (add (add (smul 1048576000000 (f 2)) (smul (-832563) (f 3))) (smul (873005580288 * sg k.mid) (f 1)), c 0)
where
  rootR (k : Case) (f : ℕ → Poly) : Poly :=
    mul (add (f 0) (f 4)) (add (mul (mul (f 0) (f 0)) (add (smul 2 (f 3)) (smul (-1048576 * sg k.mid) (f 1))))
      (smul (-1048576 * sg k.nb) (mul (mul (f 4) (f 4)) (f 5))))
  rootL (k : Case) (f : ℕ → Poly) : Poly :=
    mul (add (f 0) (f 4)) (add (mul (mul (f 0) (f 0)) (add (add (smul 2097152000000 (f 2)) (smul (-1665126) (f 3)))
      (smul (873005580288 * sg k.mid) (f 1)))) (smul (873005580288 * sg k.nb) (mul (mul (f 4) (f 4)) (f 5))))

/-- The system of a case: the root `q = √(2z² + 2a²)`, the inequality, and the constraints in the order of the certificate:
`T` above the speeds of the middle cell and of the neighbour, the pair condition, the wave speeds. -/
noncomputable def Case.system (k : Case) : System where
  dim := 6
  R f := add (smul 2 (mul (f 0) (f 0))) (smul 2 (mul (f 4) (f 4)))
  target := goal k
  cons f := slack k.mid (f 2) (f 0) (f 1) ++ (slack k.nb (f 2) (f 4) (f 5) ++
    ((add (smul 2 (add (f 0) (f 4))) (pm (k.right == k.mid) (k.right != k.nb) (f 1) (f 5)), c 0) :: waves k.mid k.nb k.wave f))

/-- The case of SignCase.lean. Its proved leaves are leaves of this case. -/
theorem system_sys : (Case.mk false true false .pos).system = sys := rfl

/-- The case of RightCase.lean. -/
theorem system_sysR : (Case.mk true true false .mixed).system = sysR := rfl

/-- The cases of the certificate: both signs of `U`, both faces, and six combinations of the other signs. For `U` and `V` of
the same sign two combinations are not in the list. `wave_cases` in Links.lean proves that they are impossible. -/
def cases : List Case :=
  [true, false].flatMap fun mid => [true, false].flatMap fun right =>
    [⟨right, mid, mid, .mixed⟩, ⟨right, mid, mid, if mid then .pos else .neg⟩, ⟨right, mid, !mid, .mixed⟩,
      ⟨right, mid, !mid, .neg⟩, ⟨right, mid, !mid, .pos⟩, ⟨right, mid, !mid, .crossed⟩]

theorem cases_length : cases.length = 24 := rfl

end OneStep
