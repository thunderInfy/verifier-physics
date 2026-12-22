namespace Direct

-- Unrun proposal. The batches retain the original index intervals.

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

-- Indices in [lo, lo + count) represent the odd steps 2*i + 1.
private def tailClosedOdd (lo count : Nat) : Bool :=
  Nat.rec (motive := fun _ => Bool) true
    (fun j rest => tailCheck (2 * (lo + j) + 1) && rest) count

private theorem tailClosedOdd_member (i : Nat) {lo count : Nat}
    (ok : tailClosedOdd lo count = true) (hl : lo ≤ i) (hu : i < lo + count) :
    tailCheck (2 * i + 1) = true := by
  induction count with
  | zero => omega
  | succ n ih =>
    change (tailCheck (2 * (lo + n) + 1) && tailClosedOdd lo n) = true at ok
    have both := Bool.and_eq_true_iff.mp ok
    by_cases h : i = lo + n
    · rw [h]
      exact both.1
    · exact ih both.2 (by omega)

private theorem tailClosedFour : tailCheck 4 = true := by decide +kernel
private theorem tailClosedFrom1 : tailClosedOdd 1 1 = true := by decide +kernel
private theorem tailClosedFrom2 : tailClosedOdd 2 1 = true := by decide +kernel
private theorem tailClosedFrom3 : tailClosedOdd 3 1 = true := by decide +kernel
private theorem tailClosedFrom4 : tailClosedOdd 4 1 = true := by decide +kernel
private theorem tailClosedFrom5 : tailClosedOdd 5 1 = true := by decide +kernel
private theorem tailClosedFrom6 : tailClosedOdd 6 2 = true := by decide +kernel
private theorem tailClosedFrom8 : tailClosedOdd 8 4 = true := by decide +kernel
private theorem tailClosedFrom12 : tailClosedOdd 12 4 = true := by decide +kernel
private theorem tailClosedFrom16 : tailClosedOdd 16 8 = true := by decide +kernel
private theorem tailClosedFrom24 : tailClosedOdd 24 8 = true := by decide +kernel
private theorem tailClosedFrom32 : tailClosedOdd 32 16 = true := by decide +kernel
private theorem tailClosedFrom48 : tailClosedOdd 48 16 = true := by decide +kernel
private theorem tailClosedFrom64 : tailClosedOdd 64 16 = true := by decide +kernel
private theorem tailClosedFrom80 : tailClosedOdd 80 16 = true := by decide +kernel
private theorem tailClosedFrom96 : tailClosedOdd 96 16 = true := by decide +kernel
private theorem tailClosedFrom112 : tailClosedOdd 112 16 = true := by decide +kernel
private theorem tailClosedFrom128 : tailClosedOdd 128 16 = true := by decide +kernel
private theorem tailClosedFrom144 : tailClosedOdd 144 16 = true := by decide +kernel
private theorem tailClosedFrom160 : tailClosedOdd 160 16 = true := by decide +kernel
private theorem tailClosedFrom176 : tailClosedOdd 176 16 = true := by decide +kernel
private theorem tailClosedFrom192 : tailClosedOdd 192 32 = true := by decide +kernel
private theorem tailClosedFrom224 : tailClosedOdd 224 32 = true := by decide +kernel
private theorem tailClosedFrom256 : tailClosedOdd 256 32 = true := by decide +kernel
private theorem tailClosedFrom288 : tailClosedOdd 288 32 = true := by decide +kernel
private theorem tailClosedFrom320 : tailClosedOdd 320 32 = true := by decide +kernel
private theorem tailClosedFrom352 : tailClosedOdd 352 32 = true := by decide +kernel
private theorem tailClosedFrom384 : tailClosedOdd 384 128 = true := by decide +kernel

theorem tailCheck_closed {k : Nat} (kl : 3 ≤ k) (ku : k ≤ 1024)
    (step : k % 2 = 1 ∨ k = 4) : tailCheck k = true := by
  rcases step with odd | rfl
  · obtain ⟨i, rfl⟩ : ∃ i : Nat, k = 2 * i + 1 := ⟨k / 2, by omega⟩
    by_cases h80 : i < 80
    · by_cases h8 : i < 8
      · by_cases h4 : i < 4
        · by_cases h2 : i < 2
          · exact tailClosedOdd_member i tailClosedFrom1 (by omega) (by omega)
          by_cases h3 : i < 3
          · exact tailClosedOdd_member i tailClosedFrom2 (by omega) (by omega)
          exact tailClosedOdd_member i tailClosedFrom3 (by omega) (by omega)
        by_cases h5 : i < 5
        · exact tailClosedOdd_member i tailClosedFrom4 (by omega) (by omega)
        by_cases h6 : i < 6
        · exact tailClosedOdd_member i tailClosedFrom5 (by omega) (by omega)
        exact tailClosedOdd_member i tailClosedFrom6 (by omega) (by omega)
      by_cases h24 : i < 24
      · by_cases h12 : i < 12
        · exact tailClosedOdd_member i tailClosedFrom8 (by omega) (by omega)
        by_cases h16 : i < 16
        · exact tailClosedOdd_member i tailClosedFrom12 (by omega) (by omega)
        exact tailClosedOdd_member i tailClosedFrom16 (by omega) (by omega)
      by_cases h48 : i < 48
      · by_cases h32 : i < 32
        · exact tailClosedOdd_member i tailClosedFrom24 (by omega) (by omega)
        exact tailClosedOdd_member i tailClosedFrom32 (by omega) (by omega)
      by_cases h64 : i < 64
      · exact tailClosedOdd_member i tailClosedFrom48 (by omega) (by omega)
      exact tailClosedOdd_member i tailClosedFrom64 (by omega) (by omega)
    by_cases h192 : i < 192
    · by_cases h128 : i < 128
      · by_cases h96 : i < 96
        · exact tailClosedOdd_member i tailClosedFrom80 (by omega) (by omega)
        by_cases h112 : i < 112
        · exact tailClosedOdd_member i tailClosedFrom96 (by omega) (by omega)
        exact tailClosedOdd_member i tailClosedFrom112 (by omega) (by omega)
      by_cases h160 : i < 160
      · by_cases h144 : i < 144
        · exact tailClosedOdd_member i tailClosedFrom128 (by omega) (by omega)
        exact tailClosedOdd_member i tailClosedFrom144 (by omega) (by omega)
      by_cases h176 : i < 176
      · exact tailClosedOdd_member i tailClosedFrom160 (by omega) (by omega)
      exact tailClosedOdd_member i tailClosedFrom176 (by omega) (by omega)
    by_cases h288 : i < 288
    · by_cases h224 : i < 224
      · exact tailClosedOdd_member i tailClosedFrom192 (by omega) (by omega)
      by_cases h256 : i < 256
      · exact tailClosedOdd_member i tailClosedFrom224 (by omega) (by omega)
      exact tailClosedOdd_member i tailClosedFrom256 (by omega) (by omega)
    by_cases h352 : i < 352
    · by_cases h320 : i < 320
      · exact tailClosedOdd_member i tailClosedFrom288 (by omega) (by omega)
      exact tailClosedOdd_member i tailClosedFrom320 (by omega) (by omega)
    by_cases h384 : i < 384
    · exact tailClosedOdd_member i tailClosedFrom352 (by omega) (by omega)
    exact tailClosedOdd_member i tailClosedFrom384 (by omega) (by omega)
  · exact tailClosedFour

end Direct
