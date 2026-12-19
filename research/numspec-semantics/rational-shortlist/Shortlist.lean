namespace NumSpec.Edge

/-- Three blocks in placement order, with one center pair per nonempty suffix. -/
def shortlist (s : Claim) (x y : ℚ) (zs : List ℚ) : List Witness :=
  zs.map (fun a => candidate s ((x, a, a), (y, a, a))) ++
  (bestPairs (leftScore s x y) (rightScore s x y) zs).map
    (fun p => candidate s ((p.1, x, p.2), (p.1, y, p.2))) ++
  zs.map (fun b => candidate s ((b, b, x), (b, b, y)))

theorem shortlist_length (s : Claim) (x y : ℚ) (zs : List ℚ) :
    (shortlist s x y zs).length = 3 * zs.length := by
  simp only [shortlist, List.length_append, List.length_map, bestPairs_length]
  rw [Nat.succ_mul 2, Nat.two_mul]

theorem shortlist_iff (s : Claim) {x y : ℚ} (hxy : x < y) {zs : List ℚ}
    (hs : zs.Pairwise (fun a b => |b| ≤ |a|)) :
    (∃ w ∈ shortlist s x y zs, check s w = true) ↔
    ∃ a ∈ zs, ∃ b ∈ zs, ∃ e ∈ placements x y a b, check s (candidate s e) = true := by
  simp only [shortlist, List.mem_append, List.mem_map]
  constructor
  · rintro ⟨w, hw, h⟩
    rcases hw with (⟨a, ha, rfl⟩ | ⟨p, hp, rfl⟩) | ⟨b, hb, rfl⟩
    · exact ⟨a, ha, a, ha, _, .head _, h⟩
    · obtain ⟨ha, hb⟩ := bestPairs_mem hp
      exact ⟨p.1, ha, p.2, hb, _, .tail _ (.head _), h⟩
    · exact ⟨b, hb, b, hb, _, .tail _ (.tail _ (.head _)), h⟩
  · rintro ⟨a, ha, b, hb, e, he, h⟩
    simp only [placements, List.mem_cons, List.not_mem_nil, or_false] at he
    rcases he with rfl | rfl | rfl
    · exact ⟨_, .inl (.inl ⟨a, ha, rfl⟩),
        (left_iff s a a hxy).mpr ((left_iff s a b hxy).mp h)⟩
    · obtain ⟨p, hp, hl, hr, hm⟩ :=
        bestPairs_cover (leftScore s x y) (rightScore s x y) hs ha hb
      exact ⟨_, .inl (.inr ⟨p, hp, rfl⟩), center_dominates hxy hl hr hm h⟩
    · exact ⟨_, .inr ⟨b, hb, rfl⟩,
        (right_iff s b b hxy).mpr ((right_iff s a b hxy).mp h)⟩

-- Only the center with neighbors -1 and 1 passes for F(p,q) = p - q + p*q.
example :
    let s : Claim := ⟨.add (.sub .L .R) (.mul .L .R), 1/3⟩
    (shortlist s 0 1 [-1, 1]).map (check s) = [false, false, true, false, false, false] := by
  decide +kernel

-- Both scores tie, so each suffix keeps its first entry for both neighbors.
example :
    let ws := shortlist ⟨.L, 1⟩ 0 1 [-2, 2]
    ((ws.drop 2).take 2).map Witness.u = [(-2, 0, -2), (2, 0, 2)] := by
  decide +kernel

-- At the smaller bound even the mixed center gives equality.
example :
    let s : Claim := ⟨.add (.sub .L .R) (.mul .L .R), 1/4⟩
    (shortlist s 0 1 [-1, 1]).any (check s) = false := by decide +kernel

end NumSpec.Edge
