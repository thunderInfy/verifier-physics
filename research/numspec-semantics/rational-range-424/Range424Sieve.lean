namespace NumSpec.Edge

private def r424SieveAll (bound : ℤ) (test : ℕ → Bool) : Bool :=
  (List.range bound.toNat).all fun i => test (i + 1)

private theorem r424SieveAt {bound i : ℤ} {test : ℕ → Bool}
    (all : r424SieveAll bound test = true) (pos : 0 < i) (le : i ≤ bound) :
    test i.toNat = true := by
  have atIndex := List.all_eq_true.mp all (i - 1).toNat (List.mem_range.mpr (by omega))
  rwa [show (i - 1).toNat + 1 = i.toNat by omega] at atIndex

-- Test the gap and integrality before computing the signed quotient.
private def r424SievePass (k M P e g h n : ℤ) : Bool :=
  let D := -32*M^2*P-5*k*h
  decide (k ∣ 32*(M*P)^2*h*P+g) &&
  decide (10*k*n^2 ∣ e*D*P*n^2+5*g*(h*P+e*n)-5*k*n^3) &&
  let t := 5*g*h^2 / n^2
  let cost := 5*k*h^2+32*M^2*n+5*e*t
  decide (n^2*t = 5*g*h^2) &&
  decide (cost ≤ (5-e)*(60*k*M+1)*h) &&
  decide (n % 2 = 1 → 4*cost ≤ (5-e)*(50*k*M+4)*h) &&
  decide (e = -1 → 10*k*h ∣ 6*h*D-5*k*h^2-32*M^2*n-t)

/-- Check that no signed gap candidate (g = -G) survives with 0 < h ≤ H.
For positive d we enumerate n = 5*v and d*h = n*u with positive v,u,
skipping nonintegral h. Only the indices and their products use naturals. -/
def range424Clear (k M P e g H d : ℤ) : Bool :=
  r424SieveAll (d*H / 5) fun v =>
    let n := 5*v
    r424SieveAll (d*H / n) fun u =>
      !(decide (d.toNat ∣ n*u) && r424SievePass k M P e g (↑(n*u / d.toNat)) n)

theorem compactDyadic_424_sieve {k M P h n e g t H d : ℤ}
    (hp : 0 < h) (np : 0 < n) (dp : 0 < d) (five : 5 ∣ n)
    (high : h ≤ H) (divides : n ∣ d*h) (gap : k ∣ 32*(M*P)^2*h*P+g)
    (square : n^2*t = 5*g*h^2)
    (cost : 5*k*h^2+32*M^2*n+5*e*t ≤ (5-e)*(60*k*M+1)*h)
    (oddCost : n % 2 = 1 → 4*(5*k*h^2+32*M^2*n+5*e*t) ≤ (5-e)*(50*k*M+4)*h)
    (integral : 10*k*n^2 ∣ e*(-32*M^2*P-5*k*h)*P*n^2+5*g*(h*P+e*n)-5*k*n^3)
    (left : e = -1 → 10*k*h ∣ 6*h*(-32*M^2*P-5*k*h)-5*k*h^2-32*M^2*n-t)
    (clear : range424Clear k M P e g H d = true) : False := by
  obtain ⟨v, hv⟩ := five
  obtain ⟨u, hu⟩ := divides
  have up : 0 < u := pos_of_mul_pos_right (hu ▸ mul_pos dp hp : 0 < n*u) np.le
  have bound : n*u ≤ d*H := hu ▸ mul_le_mul_of_nonneg_left high dp.le
  have vb : v ≤ d*H / 5 := by
    rw [Int.le_ediv_iff_mul_le (by decide), mul_comm, ← hv]
    exact (le_mul_of_one_le_right np.le (by omega : 1 ≤ u)).trans bound
  have ub : u ≤ d*H / n := (Int.le_ediv_iff_mul_le np).mpr (by rwa [mul_comm])
  have row := r424SieveAt clear (by omega : 0 < v) vb
  dsimp only at row
  rw [show 5*v.toNat = n.toNat by omega, Int.toNat_of_nonneg np.le] at row
  have test := r424SieveAt row up ub
  have ht : 5*g*h^2 / n^2 = t :=
    Int.ediv_eq_of_eq_mul_right (pow_ne_zero _ np.ne') square.symm
  have pass : r424SievePass k M P e g h n = true := by
    simp only [r424SievePass, ht, Bool.and_eq_true, decide_eq_true_eq]
    exact ⟨⟨gap, integral⟩, ⟨⟨⟨square, cost⟩, oddCost⟩, left⟩⟩
  have prod : n.toNat*u.toNat = d.toNat*h.toNat := by
    rw [← Int.toNat_mul np.le up.le, ← hu, Int.toNat_mul dp.le hp.le]
  simp only [prod, dvd_mul_right, decide_true, Nat.mul_div_cancel_left _ (by omega : 0 < d.toNat),
    Int.toNat_of_nonneg hp.le, pass, Bool.and_true, Bool.not_true, Bool.false_eq_true] at test

end NumSpec.Edge
