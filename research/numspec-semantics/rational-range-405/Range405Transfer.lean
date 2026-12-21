namespace NumSpec.Edge

theorem compactDyadic_405_search_mesh {k : ℕ} {M P : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 1024) (mesh : M = range405Mesh k)
    (scale : M*P = 2^106) (grid : 2^82 ∣ P) :
    let S := (2 : ℤ)^range405Bits ((k-1)/5)
    ∃ t : ℤ, (t = 1 ∨ t = 2) ∧ S = t*M ∧ t*(2^106/S) = P := by
  intro S
  let b := range405Bits ((k-1)/5)
  have fits : k ≤ 5*2^b := by
    have bound := (compactDyadic_405_bits_le ((k-1)/5) b).mp (le_refl b)
    omega
  have least : b = 0 ∨ 5*2^b < 2*k := by
    by_cases hb : b = 0
    · exact Or.inl hb
    right
    have bound := mt (compactDyadic_405_bits_le ((k-1)/5) (b-1)).mpr
      (show ¬ b ≤ b-1 by omega)
    have step : 2^b = (2 : ℕ)^(b-1)*2 := by
      rw [← pow_succ, Nat.sub_add_cancel (by omega : 1 ≤ b)]
    rw [step]
    omega
  obtain ⟨t, ht, sm⟩ : ∃ t : ℤ, (t = 1 ∨ t = 2) ∧ S = t*M := by
    rcases compactDyadic_405_refine (b := b) (by omega) (by omega) mesh
        (by exact_mod_cast fits) (by exact_mod_cast least) with one | two
    · exact ⟨1, Or.inl rfl, by rw [one_mul]; exact one⟩
    · exact ⟨2, Or.inr rfl, two⟩
  have dvd : t ∣ P := by
    rcases ht with rfl | rfl
    · exact one_dvd P
    · exact dvd_trans (dvd_pow_self 2 (by decide : 82 ≠ 0)) grid
  obtain ⟨q, hq⟩ := dvd
  have prod : 2^106 = S*q := by rw [← scale, sm, hq]; ring
  have sp : 0 < S := by unfold S; positivity
  exact ⟨t, ht, sm, by rw [Int.ediv_eq_of_eq_mul_right sp.ne' prod, hq]⟩

theorem compactDyadic_405_transfer {k M P h n e X A β j i m G g t S Q : ℤ}
    (scale : M*P = 2^106) (tp : 0 < t) (sm : S = t*M) (sq : t*Q = P)
    (hb : β = 5*k*j-16*M^2*P) (top : 4*β ≤ 89*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (zero : A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0)
    (eq : n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) < h*(100*β+125*g*M*k-300*k*h)) :
    let H' := t*h
    let I' := t*i
    let J' := t*j
    let m' := t*m
    let b' := t*β
    let A' := t^2*A
    H'*Q = h*P ∧ b' = 5*k*J'-16*S*2^106 ∧ 4*b' ≤ 89*S ∧
    A' = -10*H'*b' + 10*k*H'*(I'+3*H') + 5*k*m'*(2*H'+2*I'+m') + 32*S^2*n ∧
    A'*(H'*Q+e*n)+2*n*H'*b'+10*k*H'^2*X = 0 ∧
    n^2*(A'+e*H'*(2*b'-5*k*H')) = 5*H'^2*G ∧
    319*S^2*n + 100*k*H'*I' + 50*k*m'*(2*H'+2*I'+m') <
      H'*(100*b'+125*g*S*k-300*k*H') := by
  dsimp only
  have stride : t*h*Q = h*P := by rw [← sq]; ring
  refine ⟨stride, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [hb, sm, ← scale]
    ring
  · rw [sm]
    have scaled := mul_le_mul_of_nonneg_left top tp.le
    ring_nf at scaled ⊢
    exact scaled
  · rw [ha, sm]
    ring
  · rw [stride]
    calc
      _ = t^2*(A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) := by ring
      _ = 0 := by rw [zero, mul_zero]
  · calc
      _ = t^2*(n^2*(A+e*h*(2*β-5*k*h))) := by ring
      _ = _ := by rw [eq]; ring
  · rw [sm]
    have scaled := mul_lt_mul_of_pos_left cost (pow_pos tp 2)
    ring_nf at scaled ⊢
    exact scaled

end NumSpec.Edge
