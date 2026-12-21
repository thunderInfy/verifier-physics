namespace NumSpec.Edge

-- Clear the mesh in the cost parabola and keep each cap paired with its D bound.
private theorem r57SizeCaps {k M h n β L : ℤ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2)) (hl : L = 3090000) (hp : 0 < h)
    (bot : |β-5*k*h| ≤ 5*M*L) (top : |β| ≤ 5*M*L)
    (cost : 319*k*n*M^2 ≤ 100*k*h*(5*L*M-3*k*h)) :
    h < 2000000 ∧ n < 2000000000000 ∧
    ((k*n ≤ 5250000000000 ∧ |2*β-5*k*h| ≤ M*30900000) ∨
     (k*n ≤ 6300000000000 ∧ |2*β-5*k*h| ≤ M*23175000)) := by
  have mp : 0 < M := by omega
  obtain ⟨lo, _⟩ := abs_le.mp bot
  obtain ⟨_, hi⟩ := abs_le.mp top
  have d : |2*β-5*k*h| ≤ 10*M*L-5*k*h := by
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi]
  have ht : h < 2000000 := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> linarith only [lo, hi, hl]
  have cap : k*n ≤ 6300000000000 := by
    apply le_of_mul_le_mul_right _ (show 0 < M^2 by positivity)
    have sq := sq_nonneg (5*L*M-6*k*h)
    rw [hl] at sq cost
    linarith only [cost, sq, sq_nonneg M]
  have nt : n < 2000000000000 := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> linarith only [cap]
  refine ⟨ht, nt, ?_⟩
  by_cases cut : 2*k*h ≤ L*M
  · left
    constructor
    · apply le_of_mul_le_mul_right _ (show 0 < M^2 by positivity)
      have lm : 0 < L*M := mul_pos (by omega) mp
      have fact := mul_nonneg (sub_nonneg.mpr cut)
        (show 0 ≤ 7*L*M-6*k*h by linarith only [cut, lm])
      rw [hl] at fact cost
      linarith only [cost, fact, sq_nonneg M]
    · rw [hl] at d
      rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> linarith only [d, hp]
  · right
    rw [hl] at d cut
    exact ⟨cap, by linarith only [cut, d]⟩

private theorem r57SizeGap {x y z w t : ℤ} (gap : |x+y-z+w| ≤ t) :
    |x| ≤ t+|y|+|z|+|w| := by
  obtain ⟨lo, hi⟩ := abs_le.mp gap
  apply abs_le.mpr
  constructor
  · linarith only [lo, le_abs_self y, neg_le_abs z, le_abs_self w]
  · linarith only [hi, neg_le_abs y, le_abs_self z, neg_le_abs w]

private theorem r57SizeA {k M P h n e X A β Q L N : ℤ}
    (kp : 0 < k) (mp : 0 < M) (pp : 0 < P) (lp : 0 < L)
    (hp : 0 < h) (np : 0 ≤ n) (nt : n < N) (he : |e| = 1)
    (top : |β| ≤ 5*M*L) (small : |X| ≤ 2*(M*P)) (bound : |Q| ≤ h*(P+N))
    (gap : |A*P^2+2*n*β*P-5*k*e*n^2+10*k*Q*X| ≤ 5*2^24)
    (room : 5*2^24+2*N*(5*M*L)*P+5*k*N^2+20*k*(P+N)*(M*P) < 200*M*P^2) :
    |A| ≤ h*(200*M) := by
  have nn := np.trans nt.le
  have aux := r57SizeGap gap
  simp only [abs_mul, abs_of_pos pp, abs_of_pos kp, abs_of_nonneg np,
    abs_of_nonneg (sq_nonneg P), abs_of_nonneg (sq_nonneg n), he, mul_one,
    abs_of_nonneg (by decide : (0 : ℤ) ≤ 2), abs_of_nonneg (by decide : (0 : ℤ) ≤ 5),
    abs_of_nonneg (by decide : (0 : ℤ) ≤ 10)] at aux
  have linear : 2*n*|β| * P ≤ 2*N*(5*M*L)*P := by
    apply mul_le_mul_of_nonneg_right _ pp.le
    exact mul_le_mul (mul_le_mul_of_nonneg_left nt.le (by decide)) top
      (abs_nonneg _) (by positivity)
  have quad := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ np nt.le 2)
    (show 0 ≤ 5*k by positivity)
  have motion : 10*k*|Q| * |X| ≤ 10*k*(h*(P+N))*(2*(M*P)) :=
    mul_le_mul (mul_le_mul_of_nonneg_left bound (by positivity)) small
      (abs_nonneg _) (by positivity)
  have base : 0 ≤ 5*2^24+2*N*(5*M*L)*P+5*k*N^2 := by positivity
  apply le_of_mul_le_mul_right _ (show 0 < P^2 by positivity)
  calc
    _ ≤ _ := aux
    _ ≤ 5*2^24+2*N*(5*M*L)*P+5*k*N^2+10*k*(h*(P+N))*(2*(M*P)) :=
      add_le_add (add_le_add (add_le_add_right linear _) quad) motion
    _ ≤ h*(5*2^24+2*N*(5*M*L)*P+5*k*N^2)+10*k*(h*(P+N))*(2*(M*P)) :=
      add_le_add_left (le_mul_of_one_le_left base (show 1 ≤ h from hp)) _
    _ = h*(5*2^24+2*N*(5*M*L)*P+5*k*N^2+20*k*(P+N)*(M*P)) := by ring
    _ ≤ h*(200*M*P^2) := mul_le_mul_of_nonneg_left room.le hp.le
    _ = _ := by ring

private theorem r57SizeLimit {k M P n D b f : ℤ}
    (kp : 0 < k) (mp : 0 < M) (np : 0 ≤ n)
    (cap : k*n ≤ b) (db : |D| ≤ M*f)
    (room : 5*2000000*2^24*k^2+M*(f+200)*b^2 < (P-2000000000000)*k^2) :
    5*2000000*2^24+n^2*(200*M+|D|) < P-2000000000000 := by
  have coeff : 200*M+|D| ≤ M*(f+200) := by linarith only [db]
  apply lt_of_mul_lt_mul_right _ (sq_nonneg k)
  calc
    _ = 5*2000000*2^24*k^2+(200*M+|D|)*(k*n)^2 := by ring
    _ ≤ 5*2000000*2^24*k^2+M*(f+200)*b^2 := by
      apply add_le_add_right
      exact mul_le_mul coeff (pow_le_pow_left₀ (by positivity) cap 2)
        (sq_nonneg _) (le_trans (by positivity) coeff)
    _ < _ := room

private theorem r57SizeCancel {k P h n e X A β W G : ℤ}
    (side : e = -1 ∨ e = 1)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) :
    (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)) := by
  rw [hw, gap]
  rcases side with rfl | rfl <;> ring

private theorem r57SizeZero {M P h n e A D W G Q : ℤ}
    (hp : 0 < h) (ht : h < 2000000) (he : |e| = 1)
    (ha : |A| ≤ h*(200*M)) (tiny : |5*G| ≤ 5*2^24)
    (eq : Q*W = h^2*(5*G)-n^2*(A+e*h*D))
    (lower : h*(P-2000000000000) ≤ Q)
    (limit : 5*2000000*2^24+n^2*(200*M+|D|) < P-2000000000000) :
    W = 0 := by
  have inner : |A+e*h*D| ≤ h*(200*M+|D|) := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul e, he, one_mul, abs_of_pos hp, mul_add]
    exact add_le_add_left ha _
  have first : h^2*|5*G| ≤ h*(5*2000000*2^24) := by
    apply (mul_le_mul_of_nonneg_left tiny (sq_nonneg h)).trans
    linarith only [mul_le_mul_of_nonneg_left ht.le hp.le]
  have lt : |Q*W| < Q := by
    rw [eq]
    apply lt_of_le_of_lt (abs_sub _ _)
    rw [abs_mul, abs_mul (n^2), abs_of_nonneg (sq_nonneg h), abs_of_nonneg (sq_nonneg n)]
    calc
      _ ≤ _ := add_le_add first (mul_le_mul_of_nonneg_left inner (sq_nonneg n))
      _ = h*(5*2000000*2^24+n^2*(200*M+|D|)) := by ring
      _ < _ := mul_lt_mul_of_pos_left limit hp
      _ ≤ _ := lower
  by_contra ne
  have one : 1 ≤ |W| := abs_pos.mpr ne
  rw [abs_mul] at lt
  exact lt.not_ge ((le_abs_self Q).trans (le_mul_of_one_le_right (abs_nonneg Q) one))

theorem compactDyadic_57_size {k M P h n e X A β W G L : ℤ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (scale : M*P = 2^106) (side : e = -1 ∨ e = 1)
    (hl : L = 3090000) (hp : 0 < h) (np : 0 ≤ n)
    (bot : |β-5*k*h| ≤ 5*M*L) (top : |β| ≤ 5*M*L)
    (small : |X| ≤ 2*(M*P))
    (cost : 319*k*n*M^2 ≤ 100*k*h*(5*L*M-3*k*h))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 2^24)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) :
    W = 0 := by
  have mesh : (k = 5 ∧ M = 1 ∧ P = 2^106) ∨ (k = 7 ∧ M = 2 ∧ P = 2^105) := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> omega
  have kp : 0 < k := by omega
  have mp : 0 < M := by omega
  have pp : 0 < P := by omega
  obtain ⟨ht, nt, caps⟩ := r57SizeCaps step hl hp bot top cost
  have he : |e| = 1 := by rcases side with rfl | rfl <;> decide
  have en : |e*n| ≤ h*2000000000000 := by
    rw [abs_mul, he, one_mul, abs_of_nonneg np]
    exact nt.le.trans (le_mul_of_one_le_left (np.trans nt.le) hp)
  have lower : h*(P-2000000000000) ≤ h*P-e*n := by
    rw [mul_sub]
    exact sub_le_sub_left ((le_abs_self _).trans en) _
  have bound : |h*P-e*n| ≤ h*(P+2000000000000) := by
    apply (abs_sub _ _).trans
    rw [abs_of_pos (mul_pos hp pp), mul_add]
    exact add_le_add_right en _
  have five : |5*G| ≤ 5*2^24 := by
    rw [abs_mul, abs_of_pos (by decide : (0 : ℤ) < 5)]
    exact mul_le_mul_of_nonneg_left tiny (by decide)
  have ha := r57SizeA kp mp pp (show 0 < L by omega) hp np nt he top small bound
    (by rw [← gap]; exact five) (by
      rw [hl]
      rcases mesh with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ <;> decide +kernel)
  apply r57SizeZero hp ht he ha five (r57SizeCancel side gap hw) lower
  rcases caps with ⟨cap, db⟩ | ⟨cap, db⟩
  · apply r57SizeLimit kp mp np cap db
    rcases mesh with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ <;> decide +kernel
  · apply r57SizeLimit kp mp np cap db
    rcases mesh with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ <;> decide +kernel

end NumSpec.Edge
