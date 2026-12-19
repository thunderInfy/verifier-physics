namespace NumSpec.Edge

private def pick (f : ℚ → ℚ) (x y : ℚ) : ℚ :=
  if f y ≤ f x then x else y

/-- One pair of independent maximizers per nonempty suffix. Ties favor the first entry. -/
def bestPairs (L R : ℚ → ℚ) (xs : List ℚ) : List (ℚ × ℚ) :=
  match xs with
  | [] => []
  | x :: ys =>
    let ps := bestPairs L R ys
    let p := match ps with
      | [] => (x, x)
      | q :: _ => (pick L x q.1, pick R x q.2)
    p :: ps

theorem bestPairs_length (L R : ℚ → ℚ) (xs : List ℚ) :
    (bestPairs L R xs).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [bestPairs, List.length_cons, ih, List.length_cons]

theorem bestPairs_mem {L R : ℚ → ℚ} {xs : List ℚ} {p : ℚ × ℚ}
    (hp : p ∈ bestPairs L R xs) : p.1 ∈ xs ∧ p.2 ∈ xs := by
  induction xs generalizing p with
  | nil => simp [bestPairs] at hp
  | cons x xs ih =>
    rw [bestPairs] at hp
    rcases List.mem_cons.mp hp with rfl | ht
    · cases h : bestPairs L R xs with
      | nil => simp
      | cons q qs =>
        have hq : q ∈ bestPairs L R xs := by rw [h]; exact .head _
        obtain ⟨hl, hr⟩ := ih hq
        have keep (f : ℚ → ℚ) {y : ℚ} (hy : y ∈ xs) : pick f x y ∈ x :: xs := by
          unfold pick
          split <;> simp [hy]
        exact ⟨keep L hl, keep R hr⟩
    · exact ⟨.tail _ (ih ht).1, .tail _ (ih ht).2⟩

/-- The head maximizes both scores independently, in any input order. -/
theorem bestPairs_head (L R : ℚ → ℚ) (x : ℚ) (xs : List ℚ) :
    ∃ p, bestPairs L R (x :: xs) = p :: bestPairs L R xs ∧
      ∀ y ∈ x :: xs, L y ≤ L p.1 ∧ R y ≤ R p.2 := by
  have score (f : ℚ → ℚ) (u v : ℚ) : f (pick f u v) = max (f u) (f v) := by
    unfold pick
    split <;> rename_i h
    · exact (max_eq_left h).symm
    · exact (max_eq_right (le_of_not_ge h)).symm
  induction xs generalizing x with
  | nil => exact ⟨(x, x), rfl, by simp⟩
  | cons y ys ih =>
    obtain ⟨p, hp, hmax⟩ := ih y
    refine ⟨(pick L x p.1, pick R x p.2), ?_, ?_⟩
    · rw [bestPairs, hp]
    · intro z hz
      simp only [score]
      rcases List.mem_cons.mp hz with rfl | ht
      · exact ⟨le_max_left _ _, le_max_left _ _⟩
      · obtain ⟨hl, hr⟩ := hmax z ht
        exact ⟨hl.trans (le_max_right _ _), hr.trans (le_max_right _ _)⟩

theorem bestPairs_cover (L R : ℚ → ℚ) {xs : List ℚ}
    (hs : xs.Pairwise (fun x y => |y| ≤ |x|)) {a b : ℚ} (ha : a ∈ xs) (hb : b ∈ xs) :
    ∃ p ∈ bestPairs L R xs, L a ≤ L p.1 ∧ R b ≤ R p.2 ∧ max |p.1| |p.2| ≤ max |a| |b| := by
  induction xs with
  | nil => simp at ha
  | cons x xs ih =>
    obtain ⟨hbound, hsorted⟩ := List.pairwise_cons.mp hs
    obtain ⟨p, hp, hmax⟩ := bestPairs_head L R x xs
    by_cases ht : a ∈ xs ∧ b ∈ xs
    · obtain ⟨q, hq, h⟩ := ih hsorted ht.1 ht.2
      rw [hp]
      exact ⟨q, .tail _ hq, h⟩
    have hx : |x| ≤ max |a| |b| := by
      rcases List.mem_cons.mp ha with rfl | ha'
      · exact le_max_left _ _
      rcases List.mem_cons.mp hb with rfl | hb'
      · exact le_max_right _ _
      exact (ht ⟨ha', hb'⟩).elim
    have bound (y : ℚ) (hy : y ∈ x :: xs) : |y| ≤ max |a| |b| := by
      rcases List.mem_cons.mp hy with rfl | hy'
      · exact hx
      · exact (hbound y hy').trans hx
    have hm : p ∈ bestPairs L R (x :: xs) := by rw [hp]; exact .head _
    obtain ⟨hl, hr⟩ := bestPairs_mem hm
    exact ⟨p, hm, (hmax a ha).1, (hmax b hb).2, max_le (bound _ hl) (bound _ hr)⟩

example : bestPairs id (fun x => -x) [] = [] := by decide +kernel

example : bestPairs id (fun x => -x) [-3, 2, -1] = [(2, -3), (2, -1), (-1, -1)] := by
  decide +kernel

example : bestPairs abs (fun _ => 0) [-2, 2, 2] = [(-2, -2), (2, 2), (2, 2)] := by
  decide +kernel

end NumSpec.Edge
