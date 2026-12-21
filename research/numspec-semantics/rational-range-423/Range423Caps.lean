namespace NumSpec.Edge

private theorem r423CapsGap {h n T G : ℤ} (hp : 0 < h) (hn : 5 ≤ n)
    (cancel : n^2*T = 5*h^2*G) (tiny : |G| ≤ 320) :
    n^2*|T| ≤ 1600*h^2 ∧ T ≤ 64*h^2 ∧ (T < 0 ↔ G < 0) := by
  have ns : 25 ≤ n^2 := pow_le_pow_left₀ (by decide) hn 2
  have hs : 0 < 5*h^2 := by positivity
  have bound : n^2*|T| ≤ 1600*h^2 := calc
    _ = |n^2*T| := by rw [abs_mul, abs_of_nonneg (sq_nonneg n)]
    _ = 5*h^2*|G| := by rw [cancel, abs_mul, abs_of_pos hs]
    _ ≤ 5*h^2*320 := mul_le_mul_of_nonneg_left tiny hs.le
    _ = _ := by ring
  refine ⟨bound, ?_, ?_⟩
  · have := (mul_le_mul_of_nonneg_right ns (abs_nonneg T)).trans bound
    exact (le_abs_self T).trans (by omega)
  · have neg {a x : ℤ} (ha : 0 < a) : a*x < 0 ↔ x < 0 := by
      simpa only [mul_zero] using (mul_lt_mul_iff_right₀ (b := x) (c := 0) ha)
    rw [← neg (show 0 < n^2 by omega), cancel, neg hs]

private theorem r423CapsSquare {M d h b β : ℤ} (ml : 1 ≤ M) (hp : 0 < h) (dp : 0 < d)
    (bp : 0 < b) (top : β ≤ 41*M) (lower : 160*M^2 ≤ (b*β-d*h)*h) :
    0 < β ∧ d*h ≤ b*β ∧ 640*d ≤ (41*b)^2 := by
  have fp := lt_of_lt_of_le (by positivity : 0 < 160*M^2) lower
  have hi := sub_pos.mp (pos_of_mul_pos_left fp hp.le)
  have prod := (mul_pos dp hp).trans hi
  refine ⟨pos_of_mul_pos_right prod bp.le, hi.le, ?_⟩
  apply le_of_mul_le_mul_right _ (show 0 < M^2 by positivity)
  calc
    640*d*M^2 = 4*d*(160*M^2) := by ring
    _ ≤ 4*d*((b*β-d*h)*h) := mul_le_mul_of_nonneg_left lower (by positivity)
    _ ≤ (2*d*h-b*β)^2 + 4*d*((b*β-d*h)*h) := le_add_of_nonneg_left (sq_nonneg _)
    _ = (b*β)^2 := by ring
    _ ≤ (b*(41*M))^2 := pow_le_pow_left₀ prod.le (mul_le_mul_of_nonneg_left top bp.le) 2
    _ = (41*b)^2*M^2 := by ring

/-- Integer search bounds after cancellation, including the endpoint β = 41*M. -/
theorem compactDyadic_423_caps {k M h n e A β G i m : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (side : e = -1 ∨ e = 1)
    (hp : 0 < h) (np : 0 < n) (five : 5 ∣ n)
    (ip : 0 ≤ i) (mp : 0 ≤ m) (top : β ≤ 41*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (cancel : n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) (tiny : |G| ≤ 320) :
    let T := A+e*h*(2*β-5*k*h)
    let d := (30-5*e)*k-64
    let b := 10-2*e
    let F := (b*β-d*h)*h
    let R := F-32*M^2*n
    let L := R-5*k*m*(2*h+m)
    k ≤ 12 ∧ 0 < β ∧ 0 < d ∧ d*h ≤ b*β ∧
      (∃ v : ℤ, 1 ≤ v ∧ n = 5*v ∧ 160*M^2*v ≤ F) ∧
      10*k*h*m ≤ R ∧ 10*k*(h+m)*i ≤ L ∧
      n^2*|T| ≤ 1600*h^2 ∧ (T < 0 ↔ G < 0) := by
  intro T d b F R L
  obtain ⟨v, hv⟩ := five
  have vp : 1 ≤ v := by omega
  obtain ⟨bound, cap, sign⟩ := r423CapsGap (T := T) hp (by omega : 5 ≤ n) cancel tiny
  have expansion : T = 64*h^2-L+10*k*(h+m)*i := by
    unfold T L R F b d
    rw [ha]
    ring
  have il : 10*k*(h+m)*i ≤ L := by omega
  have ln : 0 ≤ L := le_trans (by positivity) il
  have mr : 10*k*h*m ≤ R := calc
    _ ≤ 10*k*h*m + 5*k*m^2 := le_add_of_nonneg_right (by positivity)
    _ = 5*k*m*(2*h+m) := by ring
    _ ≤ R := sub_nonneg.mp ln
  have vf : 160*M^2*v ≤ F := calc
    _ = 32*M^2*n := by rw [hv]; ring
    _ ≤ F := sub_nonneg.mp (show 0 ≤ R from le_trans (by positivity) mr)
  have lower : 160*M^2 ≤ F :=
    (le_mul_of_one_le_right (by positivity) vp).trans vf
  have dp : 0 < d := by
    unfold d
    rcases side with rfl | rfl <;> omega
  have bp : 0 < b := by unfold b; omega
  obtain ⟨pos, height, sq⟩ := r423CapsSquare ml hp dp bp top lower
  refine ⟨?_, pos, dp, height, ⟨v, vp, hv, vf⟩, mr, il, bound, sign⟩
  unfold d b at sq
  rcases side with rfl | rfl
  · norm_num at sq
    omega
  · norm_num at sq
    exact le_trans (by omega : k ≤ 9) (by decide)

end NumSpec.Edge
