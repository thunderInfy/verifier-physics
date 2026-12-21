namespace NumSpec.Edge

private theorem r405SpreadOdd {k x : ℤ} {m : ℕ} (odd : k % 2 = 1)
    (h : 2^m ∣ k*x) : 2^m ∣ x := by
  induction m generalizing x with
  | zero => simp
  | succ m ih =>
    have even : 2 ∣ k*x := dvd_trans (dvd_pow_self _ (Nat.succ_ne_zero m)) h
    rw [Int.dvd_iff_emod_eq_zero, Int.mul_emod, odd, one_mul, Int.emod_emod] at even
    obtain ⟨y, rfl⟩ := Int.dvd_iff_emod_eq_zero.mpr even
    rw [pow_succ', mul_left_comm k, mul_dvd_mul_iff_left (by decide : (2 : ℤ) ≠ 0)] at h
    rw [pow_succ']
    exact mul_dvd_mul_left 2 (ih h)

theorem compactDyadic_405_shift {k M P h n e X A β G : ℤ}
    (kl : 3 ≤ k) (odd : k % 2 = 1 ∨ k = 4) (mesh : 2^82 ∣ P)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (res : k ∣ G - 32*(M*P)^2*h*P) :
    let J := G+k*e*((X+n)^2-X^2)
    2^82 ∣ J ∧ (k ∣ h*P → ∃ z : ℤ, J = k*z ∧ 2^80 ∣ z) := by
  let J := G+k*e*((X+n)^2-X^2)
  have factor : 5*J = P*(A*P+2*n*β+10*k*h*X) := by
    unfold J
    rw [mul_add, gap]
    ring
  have align : 2^82 ∣ J := by
    apply r405SpreadOdd (k := 5) (by decide)
    rw [factor]
    exact dvd_mul_of_dvd_left mesh _
  refine ⟨align, fun hp => ?_⟩
  have kg : k ∣ G := by
    rw [mul_assoc _ h P] at res
    exact (dvd_sub_left (dvd_mul_of_dvd_right hp _)).mp res
  obtain ⟨z, hz⟩ : k ∣ J :=
    dvd_add kg (dvd_mul_of_dvd_left (dvd_mul_right k e) _)
  refine ⟨z, hz, ?_⟩
  rw [hz] at align
  rcases odd with ho | four
  · exact dvd_trans (pow_dvd_pow _ (by decide : 80 ≤ 82)) (r405SpreadOdd ho align)
  · rw [show (2 : ℤ)^82 = k*2^80 by rw [four]; norm_num] at align
    have kp : 0 < k := lt_of_lt_of_le (by decide : (0 : ℤ) < 3) kl
    exact (mul_dvd_mul_iff_left kp.ne').mp align

private theorem r405SpreadMono {u : ℤ} (hu : 0 < u) : Monotone (range424Round u) := by
  intro x y h
  rw [compactDyadic_424_round hu, compactDyadic_424_round hu]
  apply mul_le_mul_of_nonneg_left (nearestEvenInt_mono _) hu.le
  exact div_le_div_of_nonneg_right (by exact_mod_cast h) (by exact_mod_cast hu.le)

private theorem r405SpreadEven {u z : ℤ} (hu : u ∣ 2^24) (hz : 2^80 ∣ z) :
    2*u ∣ z :=
  dvd_trans (mul_dvd_mul_left 2 hu) (dvd_trans (by norm_num : (2 : ℤ)*2^24 ∣ 2^80) hz)

private theorem r405SpreadPad {u : ℤ} (hu : 0 < u) (x : ℤ) :
    -u ≤ 2*(range424Round u x - x) ∧ 2*(range424Round u x - x) ≤ u := by
  apply abs_le.mp
  rw [abs_mul, abs_of_pos (by decide : (0 : ℤ) < 2)]
  exact compactDyadic_424_pad hu

theorem compactDyadic_405_spread {k e a f d w X Y G : ℤ}
    (kp : 0 < k) (side : e = -1 ∨ e = 1)
    (ha : 0 < a ∧ a ∣ 2^24) (hf : 0 < f ∧ f ∣ 2^24)
    (hd : 0 < d ∧ d ∣ 2^24) (hw : 0 < w ∧ w ∣ 2^24)
    (nonneg : 0 ≤ G)
    (bad : G + (range424Error k e a f d w Y - range424Error k e a f d w X) < 0)
    (align : 2^82 ∣ G+k*e*(Y^2-X^2)) :
    G < k*(a+f+d) ∧ ¬ (∃ z : ℤ, G+k*e*(Y^2-X^2) = k*z ∧ 2^80 ∣ z) := by
  let J := G+k*e*(Y^2-X^2)
  let T (s : ℤ) := range424Round f (range424Round a s)
  let F (s : ℤ) := range424Round d (e*T s)
  -- Align before the last round so its width contributes no error to the spread.
  have strict : k*F (X^2) + J < k*F (Y^2) := by
    apply lt_of_not_ge
    intro h
    have outer := r405SpreadMono hw.1 h
    have hj : 2^80 ∣ J := dvd_trans (pow_dvd_pow _ (by decide : 80 ≤ 82)) align
    rw [compactDyadic_424_translate hw.1 (r405SpreadEven hw.2 hj)] at outer
    unfold range424Error at bad
    unfold J F T at outer
    linarith only [outer, bad]
  constructor
  · have pad (s : ℤ) : -(a+f+d) ≤ 2*(F s - e*s) ∧ 2*(F s - e*s) ≤ a+f+d := by
      have pa := r405SpreadPad ha.1 s
      have pf := r405SpreadPad hf.1 (range424Round a s)
      have pd := r405SpreadPad hd.1 (e*T s)
      unfold F
      unfold T at pd ⊢
      rcases side with rfl | rfl <;> simp only [neg_one_mul, one_mul] at pd ⊢ <;> omega
    have lo := mul_le_mul_of_nonneg_left (pad (X^2)).1 kp.le
    have hi := mul_le_mul_of_nonneg_left (pad (Y^2)).2 kp.le
    unfold J at strict
    linarith only [strict, lo, hi]
  · rintro ⟨z, hz, even⟩
    have order : e*Y^2 ≤ e*X^2 + z := by
      apply le_of_mul_le_mul_left _ kp
      linarith only [hz, nonneg]
    have mono : Monotone T := (r405SpreadMono hf.1).comp (r405SpreadMono ha.1)
    -- The negative side reverses the order both before and after the first two rounds.
    have inner : e*T (Y^2) ≤ e*T (X^2 + e*z) := by
      rcases side with rfl | rfl
      · simp only [neg_one_mul, neg_le_neg_iff]
        apply mono
        linarith only [order]
      · simpa only [one_mul] using mono (show Y^2 ≤ X^2 + 1*z by linarith only [order])
    have shifted := r405SpreadMono hd.1 inner
    have ez := dvd_mul_of_dvd_right even e
    unfold T at shifted
    rw [compactDyadic_424_translate ha.1 (r405SpreadEven ha.2 ez),
      compactDyadic_424_translate hf.1 (r405SpreadEven hf.2 ez), mul_add e,
      show e*(e*z) = z by rcases side with rfl | rfl <;> ring,
      compactDyadic_424_translate hd.1 (r405SpreadEven hd.2 even)] at shifted
    change F (Y^2) ≤ F (X^2) + z at shifted
    unfold J at strict
    rw [hz, ← mul_add] at strict
    exact (not_lt_of_ge (mul_le_mul_of_nonneg_left shifted kp.le)) strict

end NumSpec.Edge
