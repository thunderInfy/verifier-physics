namespace NumSpec.Edge

example : IsLeast (compactDyadicPrecisions earlySpuriousGuard) 405 ∧
    IsLeast (compactDyadicCutoffs earlySpuriousGuard) 405 := by
  have h : earlySpuriousGuard < spurious406Guard := by decide +kernel
  simpa only [if_pos h] using
    compactDyadic_tail_minima (c := earlySpuriousGuard) le_rfl (by decide +kernel)

example : 406 ∈ compactDyadicPrecisions (spurious406Guard - 1/2^133) ∧
    IsLeast (compactDyadicCutoffs (spurious406Guard - 1/2^133)) 405 := by
  have lo : earlySpuriousGuard ≤ spurious406Guard - 1/2^133 := by decide +kernel
  have hi : spurious406Guard - 1/2^133 < spurious406Guard + 1/2^133 := by decide +kernel
  have h : spurious406Guard - 1/2^133 < spurious406Guard := by decide +kernel
  refine ⟨(compactDyadic_tail_precisions lo hi (p := 406)).mpr ⟨by decide, fun _ => h⟩, ?_⟩
  simpa only [if_pos h] using (compactDyadic_tail_minima lo hi).2

example : 406 ∉ compactDyadicPrecisions spurious406Guard ∧
    IsLeast (compactDyadicPrecisions spurious406Guard) 405 ∧
    IsLeast (compactDyadicCutoffs spurious406Guard) 407 := by
  have lo : earlySpuriousGuard ≤ spurious406Guard := by decide +kernel
  have hi : spurious406Guard < spurious406Guard + 1/2^133 := by decide +kernel
  constructor
  · intro mem
    exact (lt_irrefl _) (((compactDyadic_tail_precisions lo hi (p := 406)).mp mem).2 rfl)
  · simpa only [if_neg (lt_irrefl spurious406Guard)] using compactDyadic_tail_minima lo hi

example : IsLeast (compactDyadicPrecisions (spurious406Guard + 1/2^134)) 405 ∧
    IsLeast (compactDyadicCutoffs (spurious406Guard + 1/2^134)) 407 := by
  have h : ¬ spurious406Guard + 1/2^134 < spurious406Guard := by decide +kernel
  have hm := compactDyadic_tail_minima (c := spurious406Guard + 1/2^134)
    (by decide +kernel) (by decide +kernel)
  have hk : (if spurious406Guard + 1/2^134 < spurious406Guard
      then 405 else 407 : ℕ) = 407 := if_neg h
  exact ⟨hm.1, (congrArg (IsLeast (compactDyadicCutoffs
    (spurious406Guard + 1/2^134))) hk).mp hm.2⟩

end NumSpec.Edge
