namespace NumSpec.Edge

-- A tangent of slope 800000 bounds k*n in terms of k*h/M. Rounding its
-- intercept up and adding the centered sum cancels the k*h term.
private theorem r424SizeCaps {k M h n β J : ℤ}
    (kp : 0 < k) (mp : 0 < M) (ratio : 200*M ≤ 77*k)
    (hj : J = 3333333)
    (bot : |β-5*k*h| ≤ 5*M*J) (top : |β| ≤ 5*M*J)
    (cost : 319*k*n*M^2 ≤ 100*k*h*(5*J*M-3*k*h)) :
    h < 3000000 ∧ k*n < 7500000000000 ∧
    2*(M*(k*n))+320000*(6200*M+|2*β-5*k*h|) ≤ 21100000000000*M := by
  obtain ⟨lo, _⟩ := abs_le.mp bot
  obtain ⟨_, hi⟩ := abs_le.mp top
  have d : |2*β-5*k*h| ≤ 10*M*J-5*k*h := by
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi]
  have ht : h < 3000000 := by
    apply lt_of_mul_lt_mul_left _ kp.le
    rw [hj] at lo hi
    linarith only [lo, hi, ratio, kp]
  have ms : 0 < M^2 := by positivity
  have cap : k*n < 7500000000000 := by
    apply lt_of_mul_lt_mul_right _ ms.le
    have sq := sq_nonneg (5*J*M-6*k*h)
    rw [hj] at sq cost
    linarith only [cost, sq, ms]
  have tangent : M*(k*n) ≤ 5210000000000*M+800000*k*h := by
    apply le_of_mul_le_mul_left _ mp
    have sq := sq_nonneg (600*k*h-(500*J-319*800000)*M)
    rw [hj] at sq cost
    linarith only [cost, sq, ms]
  rw [hj] at d
  exact ⟨ht, cap, by linarith only [tangent, d, mp]⟩

private theorem r424SizeGap {x y z w t : ℤ} (gap : |x+y-z+w| ≤ t) :
    |x| ≤ t+|y|+|z|+|w| := by
  obtain ⟨lo, hi⟩ := abs_le.mp gap
  apply abs_le.mpr
  constructor
  · linarith only [lo, le_abs_self y, neg_le_abs z, le_abs_self w]
  · linarith only [hi, neg_le_abs y, le_abs_self z, neg_le_abs w]

-- The residual terms fit within one unit of A even on the finest mesh.
private theorem r424SizeRoom {k M P J : ℤ}
    (ku : k ≤ 102) (scale : M*P = 2^106) (hj : J = 3333333) (pl : 2^101 ≤ P) :
    175+2*7500000000000*(5*M*J)*P+5*k*7500000000000^2+
      10*k*7500000000000*(6*(M*P)) ≤ P^2 := by
  rw [show 2*7500000000000*(5*M*J)*P = 10*7500000000000*J*(M*P) by ring,
    scale, hj]
  have ps := pow_le_pow_left₀ (by decide : (0 : ℤ) ≤ 2^101) pl 2
  norm_num at ps ⊢
  linarith only [ku, ps]

-- Retain the leading |X| term so that both X cutoffs use the same residual.
private theorem r424SizeA {k M P h n e X A β Q J N : ℤ}
    (kp : 0 < k) (mp : 0 < M) (pp : 0 < P) (jp : 0 < J)
    (hp : 0 < h) (np : 0 ≤ n) (nt : n ≤ N) (he : |e| = 1)
    (top : |β| ≤ 5*M*J) (small : |X| ≤ 6*(M*P)) (bound : |Q| ≤ h*(P+N))
    (gap : |A*P^2+2*n*β*P-5*k*e*n^2+10*k*Q*X| ≤ 175)
    (room : 175+2*N*(5*M*J)*P+5*k*N^2+10*k*N*(6*(M*P)) ≤ P^2) :
    |A| ≤ (60*k*M+1)*h ∧ (4*|X| ≤ 5*M*P → 2*|A| ≤ (25*k*M+2)*h) := by
  have nn := np.trans nt
  have aux := r424SizeGap gap
  simp only [abs_mul, abs_of_pos pp, abs_of_pos kp, abs_of_nonneg np,
    abs_of_nonneg (sq_nonneg P), abs_of_nonneg (sq_nonneg n), he, mul_one,
    abs_of_nonneg (by decide : (0 : ℤ) ≤ 2), abs_of_nonneg (by decide : (0 : ℤ) ≤ 5),
    abs_of_nonneg (by decide : (0 : ℤ) ≤ 10)] at aux
  have linear : 2*n*|β| * P ≤ 2*N*(5*M*J)*P := by
    apply mul_le_mul_of_nonneg_right _ pp.le
    exact mul_le_mul (mul_le_mul_of_nonneg_left nt (by decide)) top
      (abs_nonneg _) (by positivity)
  have quad := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ np nt 2)
    (show 0 ≤ 5*k by positivity)
  have motion : 10*k*|Q| * |X| ≤ 10*k*(h*(P+N))*|X| :=
    mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left bound (by positivity)) (abs_nonneg _)
  have base : 0 ≤ 175+2*N*(5*M*J)*P+5*k*N^2 := by positivity
  have lead : |A| * P^2 ≤ h*P^2+10*k*h*P*|X| := by
    calc
      _ ≤ _ := aux
      _ ≤ 175+2*N*(5*M*J)*P+5*k*N^2+10*k*(h*(P+N))*|X| :=
        add_le_add (add_le_add (add_le_add_right linear _) quad) motion
      _ ≤ h*(175+2*N*(5*M*J)*P+5*k*N^2)+10*k*(h*(P+N))*|X| :=
        add_le_add_left (le_mul_of_one_le_left base (show 1 ≤ h from hp)) _
      _ = h*(175+2*N*(5*M*J)*P+5*k*N^2+10*k*N*|X|)+10*k*h*P*|X| := by ring
      _ ≤ _ := by
        apply add_le_add_left
        apply mul_le_mul_of_nonneg_left _ hp.le
        exact le_trans (add_le_add_right (mul_le_mul_of_nonneg_left small (by positivity)) _) room
  have factor : 0 ≤ 10*k*h*P := by positivity
  have ps : 0 < P^2 := by positivity
  constructor
  · apply le_of_mul_le_mul_right _ ps
    linarith only [lead, mul_le_mul_of_nonneg_left small factor]
  · intro tight
    apply le_of_mul_le_mul_right _ ps
    linarith only [lead, mul_le_mul_of_nonneg_left tight factor]

-- The cubic bound keeps both factors at the same value of k*h/M.
private theorem r424SizeProduct {z x c : ℤ} (hz : 0 ≤ z) (hx : 0 ≤ x)
    (cap : 2*z+x ≤ c) : 27*z^2*x ≤ c^3 := by
  calc
    _ ≤ 27*z^2*x+(x-z)^2*(x+8*z) :=
      le_add_of_nonneg_right (mul_nonneg (sq_nonneg _) (by positivity))
    _ = (2*z+x)^3 := by ring
    _ ≤ c^3 := pow_le_pow_left₀ (by positivity) cap 3

private theorem r424SizeLimit {k M P n D : ℤ}
    (mp : 0 < M) (mu : M ≤ 32) (ratio : 200*M ≤ 77*k)
    (scale : M*P = 2^106) (np : 0 ≤ n)
    (cap : 2*(M*(k*n))+320000*(6200*M+|D|) ≤ 21100000000000*M) :
    175*3000000+n^2*(6200*M+|D|) < 2*(P-7500000000000) := by
  have mass : 200*M*n ≤ 77*(k*n) := by
    simpa only [mul_assoc] using mul_le_mul_of_nonneg_right ratio np
  have z : 0 ≤ M*(k*n) := by
    apply mul_nonneg mp.le
    linarith only [mass, show 0 ≤ 200*M*n by positivity]
  have product := r424SizeProduct z (by positivity) cap
  -- Squaring the mesh ratio contributes M^2, and z^2 contributes another
  -- M^2. Cancelling the M^3 on the right leaves one M on the left.
  have motion : 27*320000*200^2*M*n^2*(6200*M+|D|) ≤ 77^2*21100000000000^3 := by
    apply le_of_mul_le_mul_right _ (show 0 < M^3 by positivity)
    calc
      _ = (200*M*n)^2*(27*M^2*(320000*(6200*M+|D|))) := by ring
      _ ≤ (77*(k*n))^2*(27*M^2*(320000*(6200*M+|D|))) :=
        mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (by positivity) mass 2) (by positivity)
      _ = 77^2*(27*(M*(k*n))^2*(320000*(6200*M+|D|))) := by ring
      _ ≤ 77^2*(21100000000000*M)^3 :=
        mul_le_mul_of_nonneg_left product (sq_nonneg _)
      _ = _ := by ring
  have room : (175*3000000+2*7500000000000)*32*(27*320000*200^2)+
      (77:ℤ)^2*21100000000000^3 < 2*2^106*(27*320000*200^2) := by decide +kernel
  apply lt_of_mul_lt_mul_left _ mp.le
  rw [← scale] at room
  linarith only [motion, room, mu]

private theorem r424SizeCancel {k P h n e X A β W G : ℤ}
    (side : e = -1 ∨ e = 1)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) :
    (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)) := by
  rw [hw, gap]
  rcases side with rfl | rfl <;> ring

private theorem r424SizeW {M P h n e A D W G Q : ℤ}
    (hp : 0 < h) (ht : h < 3000000) (he : |e| = 1)
    (ha : |A| ≤ h*(6200*M)) (tiny : |5*G| ≤ 175)
    (eq : Q*W = h^2*(5*G)-n^2*(A+e*h*D))
    (lower : h*(P-7500000000000) ≤ Q)
    (limit : 175*3000000+n^2*(6200*M+|D|) < 2*(P-7500000000000)) :
    |W| < 2 := by
  have inner : |A+e*h*D| ≤ h*(6200*M+|D|) := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul e, he, one_mul, abs_of_pos hp, mul_add]
    exact add_le_add_left ha _
  have first : h^2*|5*G| ≤ h*(175*3000000) := by
    apply (mul_le_mul_of_nonneg_left tiny (sq_nonneg h)).trans
    linarith only [mul_le_mul_of_nonneg_left ht.le hp.le]
  apply lt_of_mul_lt_mul_left _ (abs_nonneg Q)
  rw [← abs_mul, eq]
  apply lt_of_le_of_lt (abs_sub _ _)
  rw [abs_mul, abs_mul (n^2), abs_of_nonneg (sq_nonneg h), abs_of_nonneg (sq_nonneg n)]
  calc
    _ ≤ _ := add_le_add first (mul_le_mul_of_nonneg_left inner (sq_nonneg n))
    _ = h*(175*3000000+n^2*(6200*M+|D|)) := by ring
    _ < _ := mul_lt_mul_of_pos_left limit hp
    _ ≤ _ := by linarith only [lower, le_abs_self Q]

theorem compactDyadic_424_size {k M P h n e X A β W G J : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (ml : 1 ≤ M) (mu : M ≤ 32)
    (ratio : 200*M ≤ 77*k) (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hj : J = 3333333) (hp : 0 < h) (np : 0 ≤ n)
    (bot : |β-5*k*h| ≤ 5*M*J) (top : |β| ≤ 5*M*J)
    (small : |X| ≤ 6*(M*P))
    (cost : 319*k*n*M^2 ≤ 100*k*h*(5*J*M-3*k*h))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 35)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X) :
    k*n < 7500000000000 ∧ |A| ≤ (60*k*M+1)*h ∧ |W| < 2 ∧
      (4*|X| ≤ 5*M*P → 2*|A| ≤ (25*k*M+2)*h) := by
  have kp : 0 < k := by omega
  have mp : 0 < M := ml
  have pl : 2^101 ≤ P := by
    apply le_of_mul_le_mul_left _ mp
    rw [scale]
    exact (mul_le_mul_of_nonneg_right mu (by decide)).trans (by decide)
  have pp : 0 < P := lt_of_lt_of_le (by decide) pl
  obtain ⟨ht, cap, joint⟩ := r424SizeCaps kp mp ratio hj bot top cost
  have nt : n ≤ 7500000000000 :=
    (le_mul_of_one_le_left np (show 1 ≤ k from kp)).trans cap.le
  have he : |e| = 1 := by rcases side with rfl | rfl <;> decide
  have en : |e*n| ≤ h*7500000000000 := by
    rw [abs_mul, he, one_mul, abs_of_nonneg np]
    exact nt.trans (le_mul_of_one_le_left (np.trans nt) hp)
  have lower : h*(P-7500000000000) ≤ h*P-e*n := by
    rw [mul_sub]
    exact sub_le_sub_left ((le_abs_self _).trans en) _
  have bound : |h*P-e*n| ≤ h*(P+7500000000000) := by
    apply (abs_sub _ _).trans
    rw [abs_of_pos (mul_pos hp pp), mul_add]
    exact add_le_add_right en _
  have five : |5*G| ≤ 175 := by
    rw [abs_mul, abs_of_pos (by decide : (0 : ℤ) < 5)]
    exact mul_le_mul_of_nonneg_left tiny (by decide)
  obtain ⟨ha, tight⟩ := r424SizeA kp mp pp (show 0 < J by omega) hp np nt he top small
    bound (by rw [← gap]; exact five) (r424SizeRoom ku scale hj pl)
  refine ⟨cap, ha, ?_, tight⟩
  have coarse : |A| ≤ h*(6200*M) := by
    rw [mul_comm h]
    apply ha.trans
    apply mul_le_mul_of_nonneg_right _ hp.le
    linarith only [mul_le_mul_of_nonneg_right ku mp.le, ml]
  apply r424SizeW hp ht he coarse five (r424SizeCancel side gap hw) lower
  exact r424SizeLimit mp mu ratio scale np joint

end NumSpec.Edge
