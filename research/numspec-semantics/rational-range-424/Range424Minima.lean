namespace NumSpec.Edge

def range424Least (a b d m n : ℕ) (c : ℚ) : ℕ :=
  if c < (a : ℚ)/2^114 then 424 else
  if c < (b : ℚ)/2^114 then 425 else
  if c < (d : ℚ)/2^114 then 426 else
  if c < (m : ℚ)/2^110 then 427 else
  if c < first428Step*n then 428 else 429

def range424Cutoff (a b d m n : ℕ) (c : ℚ) : ℕ :=
  if first428Step*n ≤ c then 429 else
  if (m : ℚ)/2^110 ≤ c then 428 else
  if (d : ℚ)/2^114 ≤ c then 427 else
  if (b : ℚ)/2^114 ≤ c then 426 else
  if (a : ℚ)/2^114 ≤ c then 425 else 424

private theorem r424MinClassify (P : ℕ → Prop) {a b d m n : ℕ} {c : ℚ}
    (lo : 424 ∈ lowerBounds {p : ℕ | 1 ≤ p ∧ P p})
    (hi : ∀ p, 429 ≤ p → P p)
    (ha : P 424 ↔ c < (a : ℚ)/2^114) (hb : P 425 ↔ c < (b : ℚ)/2^114)
    (hd : P 426 ↔ c < (d : ℚ)/2^114) (hm : P 427 ↔ c < (m : ℚ)/2^110)
    (hn : P 428 ↔ c < first428Step*n) :
    IsLeast {p : ℕ | 1 ≤ p ∧ P p} (range424Least a b d m n c) ∧
    IsLeast {k : ℕ | 1 ≤ k ∧ ∀ p, k ≤ p → P p} (range424Cutoff a b d m n c) := by
  constructor
  · -- Each failure raises the lower bound until the first success.
    have skip {k : ℕ} (bound : k ∈ lowerBounds {p : ℕ | 1 ≤ p ∧ P p}) (fail : ¬ P k) :
        k + 1 ∈ lowerBounds {p : ℕ | 1 ≤ p ∧ P p} := by
      intro p mem
      exact Nat.succ_le_of_lt ((bound mem).lt_of_ne fun eq => fail (eq.symm ▸ mem.2))
    unfold range424Least
    split
    · exact ⟨⟨by decide, ha.mpr ‹_›⟩, lo⟩
    have l425 := skip lo (mt ha.mp ‹_›)
    split
    · exact ⟨⟨by decide, hb.mpr ‹_›⟩, l425⟩
    have l426 := skip l425 (mt hb.mp ‹_›)
    split
    · exact ⟨⟨by decide, hd.mpr ‹_›⟩, l426⟩
    have l427 := skip l426 (mt hd.mp ‹_›)
    split
    · exact ⟨⟨by decide, hm.mpr ‹_›⟩, l427⟩
    have l428 := skip l427 (mt hm.mp ‹_›)
    split
    · exact ⟨⟨by decide, hn.mpr ‹_›⟩, l428⟩
    exact ⟨⟨by decide, hi 429 le_rfl⟩, skip l428 (mt hn.mp ‹_›)⟩
  · -- Extend the agreeing suffix downwards until a failure forces its lower endpoint.
    have extend {k : ℕ} (pass : P k) (tail : ∀ p, k + 1 ≤ p → P p) :
        ∀ p, k ≤ p → P p := by
      intro p hp
      rcases hp.eq_or_lt with rfl | lt
      · exact pass
      exact tail p (Nat.succ_le_of_lt lt)
    have after {k : ℕ} (fail : ¬ P k) (tail : ∀ p, k + 1 ≤ p → P p) :
        IsLeast {q : ℕ | 1 ≤ q ∧ ∀ p, q ≤ p → P p} (k + 1) :=
      ⟨⟨Nat.succ_pos k, tail⟩, fun _ mem =>
        Nat.succ_le_of_lt (lt_of_not_ge fun le => fail (mem.2 k le))⟩
    unfold range424Cutoff
    split
    · exact after (mt hn.mp (not_lt_of_ge ‹_›)) hi
    have t428 := extend (hn.mpr (lt_of_not_ge ‹_›)) hi
    split
    · exact after (mt hm.mp (not_lt_of_ge ‹_›)) t428
    have t427 := extend (hm.mpr (lt_of_not_ge ‹_›)) t428
    split
    · exact after (mt hd.mp (not_lt_of_ge ‹_›)) t427
    have t426 := extend (hd.mpr (lt_of_not_ge ‹_›)) t427
    split
    · exact after (mt hb.mp (not_lt_of_ge ‹_›)) t426
    have t425 := extend (hb.mpr (lt_of_not_ge ‹_›)) t426
    split
    · exact after (mt ha.mp (not_lt_of_ge ‹_›)) t425
    exact ⟨⟨by decide, extend (ha.mpr (lt_of_not_ge ‹_›)) t425⟩,
      fun p mem => lo ⟨mem.1, mem.2 p le_rfl⟩⟩

theorem compactDyadic_424_minima {a b d m n : ℕ}
    (ha : FirstRange424 424 a) (hb : FirstRange424 425 b) (hd : FirstRange424 426 d)
    (hm : First427 m) (hn : First428 n)
    {c : ℚ} (lo : first428E + 2 * first428Step ≤ c) (hi : c ≤ 1/2) :
    IsLeast (compactDyadicPrecisions c) (range424Least a b d m n c) ∧
    IsLeast (compactDyadicCutoffs c) (range424Cutoff a b d m n c) :=
  r424MinClassify (fun p => compactDyadicAgrees p c)
    (fun _ mem => compactDyadic_three_two_lower mem.1 lo mem.2)
    (fun _ hp _ hw => compactDyadic_high_verdict hp hi hw)
    (ha.agree_iff c) (hb.agree_iff c) (hd.agree_iff c) (hm.agree_iff c) (hn.agree_iff c)

end NumSpec.Edge
