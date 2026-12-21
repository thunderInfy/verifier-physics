namespace NumSpec.Edge

-- The key (k, M, e, g) uses g = -G. Its witnesses are the scale P, cap H
-- and a common multiple d of the possible reduced denominators.
private abbrev r424RowsEntry := (ℤ × ℤ × ℤ × ℤ) × ℤ × ℤ × ℤ

private def r424RowsCover (g d : ℤ) : Bool :=
  (List.range 13).all fun i =>
    let z : ℤ := i + 1
    decide (z^2 ∣ 5*g → z ∣ d)

private def r424RowsCheck (entry : r424RowsEntry) : Bool :=
  let ((k, M, e, g), P, H, d) := entry
  decide (0 < M ∧ M*P = 2^106 ∧ g ≠ 0 ∧ |g| ≤ 35 ∧ |g| < 20*k ∧ 0 < d ∧
    4*((5-e)*(60*k*M+1)) < (20*k-|g|)*(H+1) ∧
    ((0 < 5*k+e*g ∧ (5-e)*(60*k*M+1) < (5*k+e*g)*(H+1)) ∨
      (e = -1 ∧ M = 1 ∧ 800 ≤ H))) &&
  r424RowsCover g d && range424Clear k M P e g H d

-- Check each batch separately to bound the cost of kernel reduction.
private abbrev r424RowsBatch :=
  {entries : List r424RowsEntry // entries.all r424RowsCheck = true}

private def r424RowsBatch01 : r424RowsBatch :=
  ⟨[((3, 1, -1, -3), 2^106, 76, 1),
    ((3, 1, -1, 1), 2^106, 77, 1),
    ((3, 1, -1, 3), 2^106, 90, 1),
    ((3, 1, -1, 4), 2^106, 98, 2),
    ((3, 1, -1, 5), 2^106, 108, 5),
    ((3, 1, -1, 7), 2^106, 135, 1),
    ((3, 1, -1, 8), 2^106, 155, 2),
    ((3, 1, -1, 9), 2^106, 181, 3),
    ((3, 1, -1, 11), 2^106, 271, 1),
    ((3, 1, -1, 12), 2^106, 362, 2),
    ((3, 1, -1, 13), 2^106, 543, 1)], by decide +kernel⟩

private def r424RowsBatch02 : r424RowsBatch :=
  ⟨[((3, 1, -1, 15), 2^106, 800, 5)], by decide +kernel⟩

private def r424RowsBatch03 : r424RowsBatch :=
  ⟨[((3, 1, -1, 16), 2^106, 800, 4),
    ((3, 1, -1, 17), 2^106, 800, 1),
    ((3, 1, -1, 19), 2^106, 800, 1)], by decide +kernel⟩

private def r424RowsBatch04 : r424RowsBatch :=
  ⟨[((3, 1, -1, 24), 2^106, 800, 2)], by decide +kernel⟩

private def r424RowsBatch05 : r424RowsBatch :=
  ⟨[((3, 1, -1, 25), 2^106, 800, 5)], by decide +kernel⟩

private def r424RowsBatch06 : r424RowsBatch :=
  ⟨[((3, 1, -1, 27), 2^106, 800, 3),
    ((3, 1, -1, 28), 2^106, 800, 2)], by decide +kernel⟩

private def r424RowsBatch07 : r424RowsBatch :=
  ⟨[((3, 1, -1, 32), 2^106, 800, 4)], by decide +kernel⟩

private def r424RowsBatch08 : r424RowsBatch :=
  ⟨[((3, 1, -1, 35), 2^106, 800, 5)], by decide +kernel⟩

private def r424RowsBatch09 : r424RowsBatch :=
  ⟨[((3, 1, 1, -3), 2^106, 60, 1),
    ((3, 1, 1, 1), 2^106, 49, 1),
    ((3, 1, 1, 3), 2^106, 50, 1),
    ((3, 1, 1, 4), 2^106, 51, 2),
    ((3, 1, 1, 5), 2^106, 52, 5),
    ((3, 1, 1, 7), 2^106, 54, 1),
    ((3, 1, 1, 8), 2^106, 55, 2),
    ((3, 1, 1, 9), 2^106, 56, 3),
    ((3, 1, 1, 11), 2^106, 59, 1),
    ((3, 1, 1, 12), 2^106, 60, 2),
    ((3, 1, 1, 13), 2^106, 61, 1),
    ((3, 1, 1, 15), 2^106, 64, 5)], by decide +kernel⟩

private def r424RowsBatch10 : r424RowsBatch :=
  ⟨[((3, 1, 1, 16), 2^106, 65, 4),
    ((3, 1, 1, 17), 2^106, 67, 1),
    ((3, 1, 1, 19), 2^106, 70, 1),
    ((3, 1, 1, 24), 2^106, 80, 2),
    ((3, 1, 1, 25), 2^106, 82, 5),
    ((3, 1, 1, 27), 2^106, 87, 3),
    ((3, 1, 1, 28), 2^106, 90, 2),
    ((3, 1, 1, 32), 2^106, 103, 4),
    ((3, 1, 1, 35), 2^106, 115, 5),
    ((4, 1, -1, 4), 2^106, 90, 2),
    ((4, 1, -1, 12), 2^106, 180, 2),
    ((4, 1, -1, 16), 2^106, 361, 4)], by decide +kernel⟩

private def r424RowsBatch11 : r424RowsBatch :=
  ⟨[((4, 1, 1, 4), 2^106, 50, 2),
    ((5, 1, -1, 1), 2^106, 75, 1),
    ((5, 1, -1, 3), 2^106, 82, 1),
    ((5, 1, -1, 4), 2^106, 86, 2),
    ((5, 1, -1, 5), 2^106, 90, 5),
    ((5, 1, -1, 7), 2^106, 100, 1),
    ((5, 1, -1, 8), 2^106, 106, 2),
    ((5, 1, -1, 9), 2^106, 112, 3),
    ((5, 1, -1, 13), 2^106, 150, 1),
    ((5, 1, -1, 16), 2^106, 200, 4),
    ((5, 1, 1, 1), 2^106, 48, 1),
    ((5, 1, 1, 3), 2^106, 49, 1)], by decide +kernel⟩

private def r424RowsBatch12 : r424RowsBatch :=
  ⟨[((5, 1, 1, 4), 2^106, 50, 2),
    ((5, 1, 1, 5), 2^106, 50, 5),
    ((5, 1, 1, 7), 2^106, 51, 1),
    ((5, 1, 1, 8), 2^106, 52, 2),
    ((5, 1, 1, 9), 2^106, 52, 3),
    ((5, 1, 1, 13), 2^106, 55, 1),
    ((5, 1, 1, 16), 2^106, 57, 4),
    ((6, 2, -1, 2), 2^105, 154, 1),
    ((6, 2, -1, 6), 2^105, 180, 1),
    ((6, 2, -1, 8), 2^105, 196, 2),
    ((6, 2, -1, 14), 2^105, 270, 1),
    ((6, 2, 1, 2), 2^105, 97, 1)], by decide +kernel⟩

private def r424RowsBatch13 : r424RowsBatch :=
  ⟨[((6, 2, 1, 6), 2^105, 101, 1),
    ((6, 2, 1, 8), 2^105, 103, 2),
    ((6, 2, 1, 14), 2^105, 108, 1),
    ((7, 2, -1, -3), 2^105, 147, 1),
    ((7, 2, -1, 1), 2^105, 148, 1),
    ((7, 2, -1, 3), 2^105, 157, 1),
    ((7, 2, -1, 4), 2^105, 162, 2),
    ((7, 2, -1, 7), 2^105, 180, 1),
    ((7, 2, -1, 8), 2^105, 186, 2),
    ((7, 2, -1, 11), 2^105, 210, 1),
    ((7, 2, -1, 15), 2^105, 252, 5),
    ((7, 2, -1, 16), 2^105, 265, 4)], by decide +kernel⟩

private def r424RowsBatch14 : r424RowsBatch :=
  ⟨[((7, 2, -1, 19), 2^105, 315, 1),
    ((7, 2, 1, -3), 2^105, 105, 1),
    ((7, 2, 1, 1), 2^105, 96, 1),
    ((7, 2, 1, 3), 2^105, 98, 1),
    ((7, 2, 1, 4), 2^105, 98, 2),
    ((7, 2, 1, 7), 2^105, 101, 1),
    ((7, 2, 1, 11), 2^105, 104, 1),
    ((8, 2, -1, 8), 2^105, 180, 2),
    ((9, 2, -1, 1), 2^105, 147, 1),
    ((9, 2, -1, 3), 2^105, 154, 1),
    ((9, 2, -1, 4), 2^105, 158, 2),
    ((9, 2, 1, 1), 2^105, 96, 1)], by decide +kernel⟩

private def r424RowsBatch15 : r424RowsBatch :=
  ⟨[((9, 2, 1, 3), 2^105, 97, 1),
    ((9, 2, 1, 4), 2^105, 98, 2),
    ((10, 2, -1, 2), 2^105, 150, 1),
    ((10, 2, 1, 2), 2^105, 97, 1),
    ((11, 4, -1, 1), 2^104, 293, 1),
    ((11, 4, -1, 3), 2^104, 304, 1),
    ((11, 4, -1, 4), 2^104, 310, 2),
    ((11, 4, -1, 7), 2^104, 330, 1),
    ((11, 4, 1, 1), 2^104, 192, 1),
    ((11, 4, 1, 3), 2^104, 194, 1),
    ((11, 4, 1, 4), 2^104, 195, 2),
    ((11, 4, 1, 7), 2^104, 198, 1)], by decide +kernel⟩

private def r424RowsBatch16 : r424RowsBatch :=
  ⟨[((12, 4, -1, 4), 2^104, 308, 2),
    ((12, 4, 1, 4), 2^104, 195, 2),
    ((13, 4, -1, 1), 2^104, 292, 1),
    ((13, 4, -1, 3), 2^104, 302, 1),
    ((13, 4, -1, 4), 2^104, 306, 2),
    ((13, 4, -1, 7), 2^104, 322, 1),
    ((13, 4, 1, 1), 2^104, 192, 1),
    ((14, 4, -1, 2), 2^104, 296, 1),
    ((14, 4, 1, 2), 2^104, 193, 1),
    ((15, 4, -1, 1), 2^104, 291, 1),
    ((15, 4, -1, 3), 2^104, 300, 1),
    ((15, 4, -1, 4), 2^104, 304, 2)], by decide +kernel⟩

private def r424RowsBatch17 : r424RowsBatch :=
  ⟨[((15, 4, 1, 1), 2^104, 192, 1),
    ((17, 4, -1, 1), 2^104, 291, 1),
    ((17, 4, -1, 3), 2^104, 298, 1),
    ((17, 4, -1, 4), 2^104, 302, 2),
    ((17, 4, 1, 1), 2^104, 192, 1),
    ((18, 4, -1, 2), 2^104, 294, 1),
    ((18, 4, 1, 2), 2^104, 193, 1),
    ((19, 4, -1, 1), 2^104, 291, 1),
    ((19, 4, 1, 1), 2^104, 192, 1),
    ((21, 8, -1, 1), 2^103, 581, 1),
    ((21, 8, 1, 1), 2^103, 384, 1),
    ((22, 8, -1, 2), 2^103, 586, 1)], by decide +kernel⟩

private def r424RowsBatch18 : r424RowsBatch :=
  ⟨[((22, 8, 1, 2), 2^103, 385, 1),
    ((23, 8, -1, 1), 2^103, 581, 1),
    ((23, 8, 1, 1), 2^103, 384, 1),
    ((25, 8, -1, 1), 2^103, 580, 1),
    ((25, 8, 1, 1), 2^103, 384, 1),
    ((26, 8, -1, 2), 2^103, 585, 1),
    ((27, 8, -1, 1), 2^103, 580, 1)], by decide +kernel⟩

private def r424RowsBatch19 : r424RowsBatch :=
  ⟨[((27, 8, 1, 1), 2^103, 384, 1),
    ((29, 8, -1, 1), 2^103, 580, 1),
    ((29, 8, 1, 1), 2^103, 384, 1),
    ((30, 8, -1, 2), 2^103, 583, 1),
    ((31, 8, -1, 1), 2^103, 579, 1),
    ((31, 8, 1, 1), 2^103, 384, 1),
    ((33, 8, -1, 1), 2^103, 579, 1)], by decide +kernel⟩

private def r424RowsBatch20 : r424RowsBatch :=
  ⟨[((33, 8, 1, 1), 2^103, 384, 1),
    ((34, 8, -1, 2), 2^103, 582, 1),
    ((35, 8, -1, 1), 2^103, 579, 1),
    ((35, 8, 1, 1), 2^103, 384, 1),
    ((37, 8, -1, 1), 2^103, 579, 1),
    ((37, 8, 1, 1), 2^103, 384, 1),
    ((39, 8, -1, 1), 2^103, 579, 1)], by decide +kernel⟩

private def r424RowsBatch21 : r424RowsBatch :=
  ⟨[((39, 8, 1, 1), 2^103, 384, 1),
    ((41, 8, -1, 1), 2^103, 578, 1),
    ((41, 8, 1, 1), 2^103, 384, 1),
    ((43, 16, -1, 1), 2^102, 1157, 1),
    ((43, 16, 1, 1), 2^102, 768, 1)], by decide +kernel⟩

private def r424RowsBatch22 : r424RowsBatch :=
  ⟨[((45, 16, -1, 1), 2^102, 1157, 1),
    ((45, 16, 1, 1), 2^102, 768, 1),
    ((47, 16, -1, 1), 2^102, 1156, 1)], by decide +kernel⟩

private def r424RowsBatch23 : r424RowsBatch :=
  ⟨[((47, 16, 1, 1), 2^102, 768, 1),
    ((49, 16, -1, 1), 2^102, 1156, 1),
    ((49, 16, 1, 1), 2^102, 768, 1)], by decide +kernel⟩

private def r424RowsBatch24 : r424RowsBatch :=
  ⟨[((51, 16, -1, 1), 2^102, 1156, 1),
    ((51, 16, 1, 1), 2^102, 768, 1),
    ((53, 16, -1, 1), 2^102, 1156, 1)], by decide +kernel⟩

private def r424RowsBatch25 : r424RowsBatch :=
  ⟨[((55, 16, -1, 1), 2^102, 1156, 1),
    ((57, 16, -1, 1), 2^102, 1156, 1)], by decide +kernel⟩

private def r424RowsBatch26 : r424RowsBatch :=
  ⟨[((59, 16, -1, 1), 2^102, 1155, 1),
    ((61, 16, -1, 1), 2^102, 1155, 1)], by decide +kernel⟩

private def r424RowsBatch27 : r424RowsBatch :=
  ⟨[((63, 16, -1, 1), 2^102, 1155, 1),
    ((65, 16, -1, 1), 2^102, 1155, 1)], by decide +kernel⟩

private def r424RowsBatch28 : r424RowsBatch :=
  ⟨[((67, 16, -1, 1), 2^102, 1155, 1),
    ((69, 16, -1, 1), 2^102, 1155, 1)], by decide +kernel⟩

private def r424RowsBatch29 : r424RowsBatch :=
  ⟨[((71, 16, -1, 1), 2^102, 1155, 1)], by decide +kernel⟩

private def r424RowsData : List r424RowsBatch :=
  [r424RowsBatch01, r424RowsBatch02, r424RowsBatch03, r424RowsBatch04,
   r424RowsBatch05, r424RowsBatch06, r424RowsBatch07, r424RowsBatch08,
   r424RowsBatch09, r424RowsBatch10, r424RowsBatch11, r424RowsBatch12,
   r424RowsBatch13, r424RowsBatch14, r424RowsBatch15, r424RowsBatch16,
   r424RowsBatch17, r424RowsBatch18, r424RowsBatch19, r424RowsBatch20,
   r424RowsBatch21, r424RowsBatch22, r424RowsBatch23, r424RowsBatch24,
   r424RowsBatch25, r424RowsBatch26, r424RowsBatch27, r424RowsBatch28,
   r424RowsBatch29]

/-- Nonzero signed gaps for the 424 through 426 bit checks, keyed by (k, M, e, g). -/
def range424Rows : List (ℤ × ℤ × ℤ × ℤ) :=
  (r424RowsData.flatMap Subtype.val).map Prod.fst

theorem compactDyadic_424_rows {k M P e g : ℤ}
    (row : (k,M,e,g) ∈ range424Rows) (scale : M*P = 2^106) :
    g ≠ 0 ∧ |g| ≤ 35 ∧ |g| < 20*k ∧
    ∃ H d : ℤ, 0 < d ∧
      (∀ z : ℤ, 1 ≤ z → z ≤ 13 → z^2 ∣ 5*g → z ∣ d) ∧
      4*((5-e)*(60*k*M+1)) < (20*k-|g|)*(H+1) ∧
      ((0 < 5*k+e*g ∧ (5-e)*(60*k*M+1) < (5*k+e*g)*(H+1)) ∨
        (e = -1 ∧ M = 1 ∧ 800 ≤ H)) ∧
      range424Clear k M P e g H d = true := by
  obtain ⟨⟨key, Q, H, d⟩, mem, eq⟩ := List.mem_map.mp row
  change key = (k, M, e, g) at eq
  subst key
  obtain ⟨batch, _, inside⟩ := List.mem_flatMap.mp mem
  have checked := List.all_eq_true.mp batch.property _ inside
  simp only [r424RowsCheck, Bool.and_eq_true, decide_eq_true_eq] at checked
  obtain ⟨⟨⟨mp, mq, nz, bound, small, dp, high, cases⟩, cover⟩, clear⟩ := checked
  have same : Q = P := mul_left_cancel₀ mp.ne' (mq.trans scale.symm)
  subst Q
  refine ⟨nz, bound, small, H, d, dp, ?_, high, cases, clear⟩
  intro z lo hi
  have test := List.all_eq_true.mp cover (z-1).toNat (List.mem_range.mpr (by omega))
  dsimp only at test
  rw [show ((z-1).toNat : ℤ) + 1 = z by omega] at test
  exact of_decide_eq_true test

end NumSpec.Edge
