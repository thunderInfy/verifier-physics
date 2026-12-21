namespace NumSpec.Edge

def range424Safe (p : ℕ) (u v : ℤ) : Prop :=
  ∀ x : ℤ, |x-v| ≤ 2^368 → range424Band p u x

private def r424TableMargin (p : ℕ) (u v : ℤ) : Bool :=
  decide (0 < u ∧ u ∣ 32 ∧ |v| + 2^368 < u * 2^p ∧
    (u = 1 ∨ u * 2^(p-1) + 2^368 ≤ |v|))

private theorem r424TableSafe {p : ℕ} {u v : ℤ}
    (ok : r424TableMargin p u v = true) : range424Safe p u v := by
  obtain ⟨pos, dvd, hi, lo⟩ := of_decide_eq_true ok
  intro x hx
  refine ⟨pos, dvd, lo.imp_right (fun h => ?_), ?_⟩
  · have bound := abs_sub_le v x 0
    rw [sub_zero, sub_zero, abs_sub_comm v x] at bound
    omega
  · have bound := abs_sub_le x v 0
    rw [sub_zero, sub_zero] at bound
    omega

-- Each choice gives (a, f, d, w, l), the distinct errors and the nonzero gaps g = -G.
private abbrev r424TableChoice := (ℤ × ℤ × ℤ × ℤ × ℤ) × List ℤ × List ℤ

private def r424TableCheck (p : ℕ) (k e : ℤ) (choice : r424TableChoice) : Bool :=
  let ((a, f, d, w, l), errors, gaps) := choice
  let q := 16*(2^106)^2 / (5*k)
  r424TableMargin p a (q^2) &&
  r424TableMargin p f ((1+2*e)*q^2) &&
  r424TableMargin p d ((6-e)*q^2) &&
  r424TableMargin p w (k*(6-e)*q^2) &&
  r424TableMargin p l (32*(2^106)^2*q-k*(6-e)*q^2) &&
  decide (l ∣ w) && range424Residues k e a f d w errors && range424Cover w errors gaps

-- The three columns for each (k, e) are in increasing precision order.
private abbrev r424TableGroup := (ℤ × ℤ) × r424TableChoice × r424TableChoice × r424TableChoice

private def r424TableCheckGroup (group : r424TableGroup) : Bool :=
  let ((k, e), x, y, z) := group
  r424TableCheck 424 k e x && r424TableCheck 425 k e y && r424TableCheck 426 k e z

private abbrev r424TableBatch :=
  {groups : List r424TableGroup // groups.all r424TableCheckGroup = true}

private def r424TableUnit : r424TableChoice := ((1, 1, 1, 1, 1), [0], [])

private def r424TableBatch01 : r424TableBatch :=
  ⟨[((3, -1),
      ((2, 2, 8, 32, 16), [-19, -12, -11, -3, 0, 5, 13, 16],
        [-3, 1, 3, 5, 7, 8, 9, 11, 12, 13, 16, 17, 19, 24, 25, 27, 28, 32, 35]),
      ((1, 1, 4, 16, 8), [-11, -3, 0, 4, 5], [1, 3, 4, 5, 7, 8, 11, 15, 16]),
      ((1, 1, 2, 8, 4), [-3, 0, 4], [3, 4, 7])),
    ((3, 1),
      ((2, 4, 8, 32, 32), [-16, -13, -5, 0, 3, 11, 12, 19],
        [-3, 1, 3, 5, 7, 8, 9, 11, 12, 13, 16, 17, 19, 24, 25, 27, 28, 32, 35]),
      ((1, 2, 4, 16, 16), [-5, -4, 0, 3, 11], [1, 3, 4, 5, 7, 8, 11, 15, 16]),
      ((1, 1, 2, 8, 8), [-4, 0, 3], [3, 4, 7]))], by decide +kernel⟩

private def r424TableBatch02 : r424TableBatch :=
  ⟨[((4, -1),
      ((1, 1, 8, 32, 8), [-16, -4, 0], [4, 12, 16]),
      ((1, 1, 4, 16, 4), [-4, 0], [4]),
      ((1, 1, 2, 8, 2), [-4, 0], [4])),
    ((4, 1),
      ((1, 2, 4, 16, 16), [0, 4], [4]),
      ((1, 1, 2, 8, 8), [0, 4], [4]),
      ((1, 1, 1, 4, 4), [0], [])),
    ((5, -1),
      ((1, 1, 4, 16, 8), [-13, -5, -4, 0, 3], [1, 3, 4, 5, 7, 8, 9, 13, 16]),
      ((1, 1, 2, 8, 4), [-5, -4, 0], [1, 4, 5]),
      ((1, 1, 1, 4, 2), [-1, 0], [1])),
    ((5, 1),
      ((1, 2, 4, 16, 16), [-3, 0, 4, 5, 13], [1, 3, 4, 5, 7, 8, 9, 13, 16]),
      ((1, 1, 2, 8, 8), [0, 4, 5], [1, 4, 5]),
      ((1, 1, 1, 4, 4), [0, 1], [1])),
    ((6, -1),
      ((1, 1, 2, 16, 8), [-6, 0, 8], [6, 8, 14]),
      ((1, 1, 1, 8, 4), [0, 2], [2]),
      ((1, 1, 1, 4, 2), [0, 2], [2])),
    ((6, 1),
      ((1, 1, 2, 16, 16), [-8, 0, 6], [6, 8, 14]),
      ((1, 1, 1, 8, 8), [-2, 0], [2]),
      ((1, 1, 1, 4, 4), [-2, 0], [2])),
    ((7, -1),
      ((1, 1, 2, 16, 8), [-15, -7, 0, 1, 4], [-3, 1, 3, 4, 7, 8, 11, 15, 16, 19]),
      ((1, 1, 1, 8, 4), [0, 1, 4], [1, 3, 4]),
      ((1, 1, 1, 4, 2), [0, 1], [1])),
    ((7, 1),
      ((1, 1, 2, 8, 8), [-4, 0, 7], [-3, 3, 4, 7, 11]),
      ((1, 1, 1, 4, 4), [-1, 0], [1]),
      ((1, 1, 1, 2, 2), [-1, 0], [1]))], by decide +kernel⟩

private def r424TableBatch03 : r424TableBatch :=
  ⟨[((8, -1),
      ((1, 1, 2, 16, 4), [-8, 0], [8]),
      ((1, 1, 1, 8, 2), [0], []),
      ((1, 1, 1, 4, 1), [0], [])),
    ((8, 1), ((1, 1, 1, 8, 8), [0], []), ((1, 1, 1, 4, 4), [0], []), ((1, 1, 1, 2, 2), [0], [])),
    ((9, -1),
      ((1, 1, 1, 8, 4), [-4, -1, 0], [1, 3, 4]),
      ((1, 1, 1, 4, 2), [-1, 0], [1]),
      ((1, 1, 1, 2, 1), [-1, 0], [1])),
    ((9, 1),
      ((1, 1, 1, 8, 8), [0, 1, 4], [1, 3, 4]),
      ((1, 1, 1, 4, 4), [0, 1], [1]),
      ((1, 1, 1, 2, 2), [0, 1], [1])),
    ((10, -1),
      ((1, 1, 1, 8, 4), [-2, 0], [2]),
      ((1, 1, 1, 4, 2), [-2, 0], [2]),
      ((1, 1, 1, 2, 1), [0], [])),
    ((10, 1),
      ((1, 1, 1, 8, 8), [0, 2], [2]),
      ((1, 1, 1, 4, 4), [0, 2], [2]),
      ((1, 1, 1, 2, 2), [0], [])),
    ((11, -1),
      ((1, 1, 1, 8, 4), [-3, 0, 4], [3, 4, 7]),
      ((1, 1, 1, 4, 2), [0, 1], [1]),
      ((1, 1, 1, 2, 1), [0, 1], [1])),
    ((11, 1),
      ((1, 1, 1, 8, 8), [-4, 0, 3], [3, 4, 7]),
      ((1, 1, 1, 4, 4), [-1, 0], [1]),
      ((1, 1, 1, 2, 2), [-1, 0], [1])),
    ((12, -1),
      ((1, 1, 1, 8, 4), [0, 4], [4]),
      ((1, 1, 1, 4, 2), [0], []),
      ((1, 1, 1, 2, 1), [0], [])),
    ((12, 1),
      ((1, 1, 1, 8, 8), [-4, 0], [4]),
      ((1, 1, 1, 4, 4), [0], []),
      ((1, 1, 1, 2, 2), [0], []))], by decide +kernel⟩

private def r424TableBatch04 : r424TableBatch :=
  ⟨[((13, -1),
      ((1, 1, 1, 8, 4), [-4, 0, 3], [3, 4, 7]),
      ((1, 1, 1, 4, 2), [-1, 0], [1]),
      ((1, 1, 1, 2, 1), [-1, 0], [1])),
    ((13, 1), ((1, 1, 1, 4, 4), [0, 1], [1]), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit),
    ((14, -1),
      ((1, 1, 1, 8, 4), [0, 2], [2]),
      ((1, 1, 1, 4, 2), [0, 2], [2]),
      ((1, 1, 1, 2, 1), [0], [])),
    ((14, 1), ((1, 1, 1, 4, 4), [-2, 0], [2]), ((1, 1, 1, 2, 2), [0], []), r424TableUnit),
    ((15, -1),
      ((1, 1, 1, 8, 4), [0, 1, 4], [1, 3, 4]),
      ((1, 1, 1, 4, 2), [0, 1], [1]),
      ((1, 1, 1, 2, 1), [0, 1], [1])),
    ((15, 1), ((1, 1, 1, 4, 4), [-1, 0], [1]), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit),
    ((16, -1), ((1, 1, 1, 8, 2), [0], []), ((1, 1, 1, 4, 1), [0], []), ((1, 1, 1, 2, 1), [0], [])),
    ((16, 1), ((1, 1, 1, 4, 4), [0], []), ((1, 1, 1, 2, 2), [0], []), r424TableUnit),
    ((17, -1),
      ((1, 1, 1, 8, 2), [-4, -1, 0], [1, 3, 4]),
      ((1, 1, 1, 4, 1), [-1, 0], [1]),
      ((1, 1, 1, 2, 1), [-1, 0], [1])),
    ((17, 1), ((1, 1, 1, 4, 4), [0, 1], [1]), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit),
    ((18, -1), ((1, 1, 1, 4, 2), [-2, 0], [2]), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((18, 1), ((1, 1, 1, 4, 4), [0, 2], [2]), ((1, 1, 1, 2, 2), [0], []), r424TableUnit),
    ((19, -1), ((1, 1, 1, 4, 2), [0, 1], [1]), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit),
    ((19, 1), ((1, 1, 1, 4, 4), [-1, 0], [1]), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit),
    ((20, -1), ((1, 1, 1, 4, 2), [0], []), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((20, 1), ((1, 1, 1, 4, 4), [0], []), ((1, 1, 1, 2, 2), [0], []), r424TableUnit),
    ((21, -1), ((1, 1, 1, 4, 2), [-1, 0], [1]), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit),
    ((21, 1), ((1, 1, 1, 4, 4), [0, 1], [1]), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit),
    ((22, -1), ((1, 1, 1, 4, 2), [0, 2], [2]), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((22, 1),
      ((1, 1, 1, 4, 4), [-2, 0], [2]),
      ((1, 1, 1, 2, 2), [0], []),
      r424TableUnit)], by decide +kernel⟩

private def r424TableBatch05 : r424TableBatch :=
  ⟨[((23, -1), ((1, 1, 1, 4, 2), [0, 1], [1]), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit),
    ((23, 1), ((1, 1, 1, 4, 4), [-1, 0], [1]), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit),
    ((24, -1), ((1, 1, 1, 4, 2), [0], []), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((24, 1), ((1, 1, 1, 4, 4), [0], []), ((1, 1, 1, 2, 2), [0], []), r424TableUnit),
    ((25, -1), ((1, 1, 1, 4, 2), [-1, 0], [1]), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit),
    ((25, 1), ((1, 1, 1, 4, 4), [0, 1], [1]), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit),
    ((26, -1), ((1, 1, 1, 4, 2), [-2, 0], [2]), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((26, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((27, -1), ((1, 1, 1, 4, 2), [0, 1], [1]), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit),
    ((27, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((28, -1), ((1, 1, 1, 4, 2), [0], []), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((28, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((29, -1), ((1, 1, 1, 4, 2), [-1, 0], [1]), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit),
    ((29, 1), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((30, -1), ((1, 1, 1, 4, 2), [0, 2], [2]), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((30, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((31, -1), ((1, 1, 1, 4, 1), [0, 1], [1]), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit),
    ((31, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((32, -1), ((1, 1, 1, 4, 1), [0], []), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((32, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch06 : r424TableBatch :=
  ⟨[((33, -1), ((1, 1, 1, 4, 1), [-1, 0], [1]), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit),
    ((33, 1), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((34, -1), ((1, 1, 1, 4, 1), [-2, 0], [2]), ((1, 1, 1, 2, 1), [0], []), r424TableUnit),
    ((34, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((35, -1), ((1, 1, 1, 4, 1), [0, 1], [1]), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit),
    ((35, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((36, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((36, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((37, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((37, 1), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((38, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((38, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((39, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((39, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((40, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((40, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((41, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((41, 1), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((42, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((42, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch07 : r424TableBatch :=
  ⟨[((43, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((43, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((44, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((44, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((45, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((45, 1), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((46, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((46, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((47, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((47, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((48, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((48, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((49, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((49, 1), ((1, 1, 1, 2, 2), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((50, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((50, 1), ((1, 1, 1, 2, 2), [0], []), r424TableUnit, r424TableUnit),
    ((51, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((51, 1), ((1, 1, 1, 2, 2), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((52, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((52, 1), r424TableUnit, r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch08 : r424TableBatch :=
  ⟨[((53, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((53, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((54, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((54, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((55, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((55, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((56, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((56, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((57, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((57, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((58, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((58, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((59, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((59, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((60, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((60, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((61, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((61, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((62, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((62, 1), r424TableUnit, r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch09 : r424TableBatch :=
  ⟨[((63, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((63, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((64, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((64, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((65, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((65, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((66, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((66, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((67, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((67, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((68, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((68, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((69, -1), ((1, 1, 1, 2, 1), [-1, 0], [1]), r424TableUnit, r424TableUnit),
    ((69, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((70, -1), ((1, 1, 1, 2, 1), [0], []), r424TableUnit, r424TableUnit),
    ((70, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((71, -1), ((1, 1, 1, 2, 1), [0, 1], [1]), r424TableUnit, r424TableUnit),
    ((71, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((72, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((72, 1), r424TableUnit, r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch10 : r424TableBatch :=
  ⟨[((73, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((73, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((74, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((74, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((75, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((75, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((76, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((76, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((77, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((77, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((78, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((78, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((79, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((79, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((80, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((80, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((81, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((81, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((82, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((82, 1), r424TableUnit, r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch11 : r424TableBatch :=
  ⟨[((83, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((83, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((84, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((84, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((85, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((85, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((86, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((86, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((87, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((87, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((88, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((88, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((89, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((89, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((90, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((90, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((91, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((91, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((92, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((92, 1), r424TableUnit, r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableBatch12 : r424TableBatch :=
  ⟨[((93, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((93, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((94, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((94, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((95, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((95, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((96, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((96, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((97, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((97, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((98, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((98, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((99, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((99, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((100, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((100, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((101, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((101, 1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((102, -1), r424TableUnit, r424TableUnit, r424TableUnit),
    ((102, 1), r424TableUnit, r424TableUnit, r424TableUnit)], by decide +kernel⟩

private def r424TableData : List r424TableBatch :=
  [r424TableBatch01, r424TableBatch02, r424TableBatch03, r424TableBatch04,
   r424TableBatch05, r424TableBatch06, r424TableBatch07, r424TableBatch08,
   r424TableBatch09, r424TableBatch10, r424TableBatch11, r424TableBatch12]

private def r424TableGroups : List r424TableGroup :=
  r424TableData.flatMap Subtype.val

private theorem r424TableKeys :
    r424TableGroups.map Prod.fst =
      (List.range 100).flatMap (fun i : ℕ => [((i : ℤ)+3, -1), ((i : ℤ)+3, 1)]) := by
  decide +kernel

-- Sort only the short lists for a single step and side. Comparing the resulting
-- concatenation once avoids looking up each gap separately in the full list.
private def r424TableRows (group : r424TableGroup) : List (ℤ × ℤ × ℤ × ℤ) :=
  let ((k, e), x, y, z) := group
  let gaps := (x.2.2 ++ y.2.2 ++ z.2.2).eraseDups.insertionSort (· ≤ ·)
  gaps.map fun g => (k, range424Mesh k, e, g)

private theorem r424TableSigned :
    r424TableGroups.flatMap r424TableRows = range424Rows := by
  decide +kernel

private theorem r424TableLookup {p : ℕ} {k e : ℤ}
    (pl : 424 ≤ p) (pu : p ≤ 426) (kl : 3 ≤ k) (ku : k ≤ 102)
    (side : e = -1 ∨ e = 1) :
    ∃ c : r424TableChoice, r424TableCheck p k e c = true ∧
      ∀ g ∈ c.2.2, (k, range424Mesh k, e, g) ∈ range424Rows := by
  have key : (k, e) ∈ r424TableGroups.map Prod.fst := by
    rw [r424TableKeys]
    have index : (k-3).toNat ∈ List.range 100 := List.mem_range.mpr (by omega)
    refine List.mem_flatMap.mpr ⟨_, index, ?_⟩
    have step : ((k-3).toNat : ℤ)+3 = k := by omega
    simp only [step]
    rcases side with rfl | rfl <;> simp
  obtain ⟨⟨pair, x, y, z⟩, mem, eq⟩ := List.mem_map.mp key
  change pair = (k, e) at eq
  subst pair
  obtain ⟨batch, _, inside⟩ := List.mem_flatMap.mp mem
  have checked := List.all_eq_true.mp batch.property _ inside
  simp only [r424TableCheckGroup, Bool.and_eq_true] at checked
  have signed (g : ℤ) (hg : g ∈ x.2.2 ∨ g ∈ y.2.2 ∨ g ∈ z.2.2) :
      (k, range424Mesh k, e, g) ∈ range424Rows := by
    rw [← r424TableSigned]
    refine List.mem_flatMap.mpr ⟨_, mem, ?_⟩
    simp only [r424TableRows, List.mem_map, List.mem_insertionSort, List.mem_eraseDups,
      List.mem_append, or_assoc]
    exact ⟨g, hg, rfl⟩
  rcases show p = 424 ∨ p = 425 ∨ p = 426 by omega with rfl | rfl | rfl
  · exact ⟨x, checked.1.1, fun g h => signed g (.inl h)⟩
  · exact ⟨y, checked.1.2, fun g h => signed g (.inr (.inl h))⟩
  · exact ⟨z, checked.2, fun g h => signed g (.inr (.inr h))⟩

theorem compactDyadic_424_table {p : ℕ} {k e M q : ℤ}
    (pl : 424 ≤ p) (pu : p ≤ 426) (kl : 3 ≤ k) (ku : k ≤ 102)
    (side : e = -1 ∨ e = 1) (mesh : M = range424Mesh k)
    (center : q = 16*(2^106)^2 / (5*k)) :
    ∃ (a f d w l : ℤ) (errors gaps : List ℤ),
      range424Safe p a (q^2) ∧
      range424Safe p f ((1+2*e)*q^2) ∧
      range424Safe p d ((6-e)*q^2) ∧
      range424Safe p w (k*(6-e)*q^2) ∧
      range424Safe p l (32*(2^106)^2*q-k*(6-e)*q^2) ∧
      l ∣ w ∧ range424Residues k e a f d w errors = true ∧
      range424Cover w errors gaps = true ∧
      ∀ g ∈ gaps, (k,M,e,g) ∈ range424Rows := by
  subst M q
  obtain ⟨⟨⟨a, f, d, w, l⟩, errors, gaps⟩, ok, signed⟩ := r424TableLookup pl pu kl ku side
  simp only [r424TableCheck, Bool.and_eq_true, decide_eq_true_eq] at ok
  obtain ⟨⟨⟨⟨⟨⟨⟨ha, hf⟩, hd⟩, hw⟩, hl⟩, dvd⟩, residues⟩, cover⟩ := ok
  exact ⟨a, f, d, w, l, errors, gaps, r424TableSafe ha, r424TableSafe hf,
    r424TableSafe hd, r424TableSafe hw, r424TableSafe hl, dvd, residues, cover, signed⟩

end NumSpec.Edge
