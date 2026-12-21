namespace Direct

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

-- Indices in [lo, lo + count) represent the odd steps 2*i + 1.
private def closedOdd (lo count : Nat) : Bool :=
  Nat.rec (motive := fun _ => Bool) true
    (fun j rest => check (2 * (lo + j) + 1) true false && rest) count

private theorem closedOdd_member (i : Nat) {lo count : Nat}
    (ok : closedOdd lo count = true) (hl : lo ≤ i) (hu : i < lo + count) :
    check (2 * i + 1) true false = true := by
  induction count with
  | zero => omega
  | succ n ih =>
    change (check (2 * (lo + n) + 1) true false && closedOdd lo n) = true at ok
    have both := Bool.and_eq_true_iff.mp ok
    by_cases h : i = lo + n
    · rw [h]
      exact both.1
    · exact ih both.2 (by omega)

private theorem closedFour : check 4 true false = true := by decide +kernel
private theorem closedFrom1 : closedOdd 1 1 = true := by decide +kernel
private theorem closedFrom2 : closedOdd 2 1 = true := by decide +kernel
private theorem closedFrom3 : closedOdd 3 1 = true := by decide +kernel
private theorem closedFrom4 : closedOdd 4 1 = true := by decide +kernel
private theorem closedFrom5 : closedOdd 5 1 = true := by decide +kernel
private theorem closedFrom6 : closedOdd 6 2 = true := by decide +kernel
private theorem closedFrom8 : closedOdd 8 4 = true := by decide +kernel
private theorem closedFrom12 : closedOdd 12 4 = true := by decide +kernel
private theorem closedFrom16 : closedOdd 16 8 = true := by decide +kernel
private theorem closedFrom24 : closedOdd 24 8 = true := by decide +kernel
private theorem closedFrom32 : closedOdd 32 16 = true := by decide +kernel
private theorem closedFrom48 : closedOdd 48 16 = true := by decide +kernel
private theorem closedFrom64 : closedOdd 64 16 = true := by decide +kernel
private theorem closedFrom80 : closedOdd 80 16 = true := by decide +kernel
private theorem closedFrom96 : closedOdd 96 16 = true := by decide +kernel
private theorem closedFrom112 : closedOdd 112 16 = true := by decide +kernel
private theorem closedFrom128 : closedOdd 128 16 = true := by decide +kernel
private theorem closedFrom144 : closedOdd 144 16 = true := by decide +kernel
private theorem closedFrom160 : closedOdd 160 16 = true := by decide +kernel
private theorem closedFrom176 : closedOdd 176 16 = true := by decide +kernel
private theorem closedFrom192 : closedOdd 192 32 = true := by decide +kernel
private theorem closedFrom224 : closedOdd 224 32 = true := by decide +kernel
private theorem closedFrom256 : closedOdd 256 32 = true := by decide +kernel
private theorem closedFrom288 : closedOdd 288 32 = true := by decide +kernel
private theorem closedFrom320 : closedOdd 320 32 = true := by decide +kernel
private theorem closedFrom352 : closedOdd 352 32 = true := by decide +kernel
private theorem closedFrom384 : closedOdd 384 128 = true := by decide +kernel

theorem check_closed {k : Nat} (kl : 3 ≤ k) (ku : k ≤ 1024)
    (step : k % 2 = 1 ∨ k = 4) : check k true false = true := by
  rcases step with odd | rfl
  · obtain ⟨i, rfl⟩ : ∃ i : Nat, k = 2 * i + 1 := ⟨k / 2, by omega⟩
    by_cases h80 : i < 80
    · by_cases h8 : i < 8
      · by_cases h4 : i < 4
        · by_cases h2 : i < 2
          · exact closedOdd_member i closedFrom1 (by omega) (by omega)
          by_cases h3 : i < 3
          · exact closedOdd_member i closedFrom2 (by omega) (by omega)
          exact closedOdd_member i closedFrom3 (by omega) (by omega)
        by_cases h5 : i < 5
        · exact closedOdd_member i closedFrom4 (by omega) (by omega)
        by_cases h6 : i < 6
        · exact closedOdd_member i closedFrom5 (by omega) (by omega)
        exact closedOdd_member i closedFrom6 (by omega) (by omega)
      by_cases h24 : i < 24
      · by_cases h12 : i < 12
        · exact closedOdd_member i closedFrom8 (by omega) (by omega)
        by_cases h16 : i < 16
        · exact closedOdd_member i closedFrom12 (by omega) (by omega)
        exact closedOdd_member i closedFrom16 (by omega) (by omega)
      by_cases h48 : i < 48
      · by_cases h32 : i < 32
        · exact closedOdd_member i closedFrom24 (by omega) (by omega)
        exact closedOdd_member i closedFrom32 (by omega) (by omega)
      by_cases h64 : i < 64
      · exact closedOdd_member i closedFrom48 (by omega) (by omega)
      exact closedOdd_member i closedFrom64 (by omega) (by omega)
    by_cases h192 : i < 192
    · by_cases h128 : i < 128
      · by_cases h96 : i < 96
        · exact closedOdd_member i closedFrom80 (by omega) (by omega)
        by_cases h112 : i < 112
        · exact closedOdd_member i closedFrom96 (by omega) (by omega)
        exact closedOdd_member i closedFrom112 (by omega) (by omega)
      by_cases h160 : i < 160
      · by_cases h144 : i < 144
        · exact closedOdd_member i closedFrom128 (by omega) (by omega)
        exact closedOdd_member i closedFrom144 (by omega) (by omega)
      by_cases h176 : i < 176
      · exact closedOdd_member i closedFrom160 (by omega) (by omega)
      exact closedOdd_member i closedFrom176 (by omega) (by omega)
    by_cases h288 : i < 288
    · by_cases h224 : i < 224
      · exact closedOdd_member i closedFrom192 (by omega) (by omega)
      by_cases h256 : i < 256
      · exact closedOdd_member i closedFrom224 (by omega) (by omega)
      exact closedOdd_member i closedFrom256 (by omega) (by omega)
    by_cases h352 : i < 352
    · by_cases h320 : i < 320
      · exact closedOdd_member i closedFrom288 (by omega) (by omega)
      exact closedOdd_member i closedFrom320 (by omega) (by omega)
    by_cases h384 : i < 384
    · exact closedOdd_member i closedFrom352 (by omega) (by omega)
    exact closedOdd_member i closedFrom384 (by omega) (by omega)
  · exact closedFour

end Direct
