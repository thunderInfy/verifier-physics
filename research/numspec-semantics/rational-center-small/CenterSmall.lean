namespace NumSpec.Edge

theorem searchCenter_two (c : ℚ) : searchCenter c (levels 2) = (none, 0) := by
  have ys : (levels 2).mergeSort = [0, 0] := by
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide +kernel
  rw [searchCenter, ys]
  rfl

theorem searchCenter_three (c : ℚ) : searchCenter c (levels 3) = (none, 0) := by
  have ys : (levels 3).mergeSort = [0, 0, 0] := by
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide +kernel
  rw [searchCenter, ys]
  rfl

-- Only the flux enters the scores, so the pair computation can use a closed claim.
private theorem centerSteps_first {c x y a b : ℚ} {zs : List ℚ} {ps : List (ℚ × ℚ)}
    (qs : List (ℚ × ℚ)) (hc : 0 < c) (hxy : x < y)
    (pairs : bestPairs (leftScore Paper.spec x y) (rightScore Paper.spec x y) zs =
      (a, b) :: qs)
    (drop : (y - x) * max (max |x| |y|) (max |a| |b|) <
      c * (leftScore Paper.spec x y a + rightScore Paper.spec x y b))
    (unit : m (a, x, b) (a, y, b) = 1) :
    centerSteps ⟨Paper.localFlux, c⟩ zs ((x, y) :: ps) =
      (some ⟨c, (a, x, b), (a, y, b)⟩, 1) := by
  let s : Claim := ⟨Paper.localFlux, c⟩
  have hit := (center_iff s a b hxy).mpr ⟨hc, drop⟩
  have first : countList s (centerBlock s x y zs) =
      (some (candidate s ((a, x, b), (a, y, b))), 1) := by
    change bestPairs (leftScore s x y) (rightScore s x y) zs = _ at pairs
    rw [centerBlock, pairs, List.map_cons, countList, if_pos hit]
  rw [centerSteps, if_pos hxy, first]
  simp only [candidate, unit, div_one, s]

theorem searchCenter_four {c : ℚ} (hc : 1 < c) :
    searchCenter c (levels 4) = (some ⟨c, (-1,-1,-1), (-1,0,-1)⟩, 1) := by
  have ys : (levels 4).mergeSort = [-1, 0, 0, 0] := by
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide +kernel
  have zs : collapseRuns ((levels 4).mergeSort (fun a b => |b| ≤ |a|)) = [-1, 0] := by
    rw [show levels 4 = [0, 0, 0, -1] by decide +kernel]
    norm_num [List.mergeSort, List.MergeSort.Internal.splitInTwo, List.merge, collapseRuns]
  simp only [searchCenter, ys, zs]
  refine centerSteps_first [(0, 0)] (zero_lt_one.trans hc) (by norm_num) (by decide +kernel)
    ?_ (by decide +kernel)
  have score : leftScore Paper.spec (-1) 0 (-1) + rightScore Paper.spec (-1) 0 (-1) = 1 := by
    decide +kernel
  rw [score]
  norm_num
  exact hc

theorem searchCenter_eight {c : ℚ} (hc : 1 < c) :
    searchCenter c (levels 8) = (some ⟨c, (0,-1,0), (0,-1/2,0)⟩, 1) := by
  have ys : (levels 8).mergeSort = [-1, -1/2, 0, 0, 0, 0, 0, 1] := by
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide +kernel
  have zs : collapseRuns ((levels 8).mergeSort (fun a b => |b| ≤ |a|)) =
      [-1, 1, -1/2, 0] := by
    rw [show levels 8 = [0, 0, 0, -1, 0, -1/2, 0, 1] by decide +kernel]
    norm_num [List.mergeSort, List.MergeSort.Internal.splitInTwo, List.merge, collapseRuns]
  simp only [searchCenter, ys, zs]
  refine centerSteps_first [(0, 0), (0, 0), (0, 0)] (zero_lt_one.trans hc) (by norm_num)
    (by decide +kernel) ?_ (by decide +kernel)
  have score : leftScore Paper.spec (-1) (-1/2) 0 + rightScore Paper.spec (-1) (-1/2) 0 =
      3/4 := by decide +kernel
  rw [score]
  norm_num
  linarith

end NumSpec.Edge
