namespace NumSpec.Edge

theorem compactDyadic_405_recovery {k M P h n e X A β j W g : ℤ}
    (side : e = -1 ∨ e = 1) (scale : M*P = 2^106)
    (hb : β = 5*k*j-16*M^2*P)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X)
    (gap : 5*(-g^2) = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X) :
    10*k*n^2*(X-e*j*P) =
      5*(g^2-e*k*n^2)*(h*P+e*n)+W*P^2-32*e*(2^106)^2*n^2 := by
  -- Expand the gap against the same factor that multiplies A in W.
  rw [hw, ← scale, mul_sub 5, show 5*g^2 = -(5*(-g^2)) by ring, gap, hb]
  rcases side with rfl | rfl <;> ring

private theorem r405RecoveryCancel {m g a : ℤ}
    (odd : m%2 = 1) (factor : g = 1 ∨ g = 2) (dvd : m ∣ g*a) : m ∣ a := by
  rcases factor with rfl | rfl
  · simpa using dvd
  obtain ⟨b, hb⟩ := dvd
  have even : 2 ∣ b := by
    have eq := congrArg (fun z : ℤ => z % 2) hb
    change 2*a % 2 = m*b % 2 at eq
    rw [Int.mul_emod m b, odd, one_mul] at eq
    rw [Int.dvd_iff_emod_eq_zero]
    omega
  obtain ⟨c, rfl⟩ := even
  refine ⟨c, mul_left_cancel₀ (by decide : (2 : ℤ) ≠ 0) ?_⟩
  rw [hb]
  ring

theorem compactDyadic_405_recovered {k P h n e X j W g r H N V : ℤ}
    (odd : k%2 = 1) (np : N%2 = 1) (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (p : P = r*g*2^83) (hh : H = r*h) (nn : n = g*N) (vv : g*V = -(r^2*W))
    (res : k ∣ -g^2 - 32*(2^106)^2*h*P)
    (recov : 10*k*n^2*(X-e*j*P) =
      5*(g^2-e*k*n^2)*(h*P+e*n)+W*P^2-32*e*(2^106)^2*n^2) :
    N^2 ∣ V*(2^83)^2-5*(H*2^83+e*N) ∧
    k ∣ 32*(2^106)^2*H*2^83+g ∧
    k ∣ 5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2 := by
  have gn : g ≠ 0 := by omega
  have reduced : 10*k*N^2*(X-e*j*P) =
      5*g*(1-e*k*N^2)*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2 := by
    apply mul_left_cancel₀ (pow_ne_zero 2 gn)
    calc
      _ = 10*k*n^2*(X-e*j*P) := by rw [nn]; ring
      _ = _ := by
        rw [recov, nn, p, hh, vv]
        rcases side with rfl | rfl <;> ring
  refine ⟨?_, ?_, ?_⟩
  · have square : N^2 % 2 = 1 := by rw [sq, Int.mul_emod, np]; decide
    apply r405RecoveryCancel square factor
    refine ⟨-10*k*(X-e*j*P)-5*g*e*k*(H*2^83+e*N)-32*e*(2^106)^2, ?_⟩
    calc
      _ = -(10*k*N^2*(X-e*j*P))-5*g*e*k*N^2*(H*2^83+e*N)-32*e*(2^106)^2*N^2 := by
        rw [reduced]
        ring
      _ = _ := by ring
  · apply r405RecoveryCancel odd factor
    rw [show g*(32*(2^106)^2*H*2^83+g) = -(-g^2 - 32*(2^106)^2*h*P) by
      rw [hh, p]; ring]
    exact dvd_neg.mpr res
  · refine ⟨10*N^2*(X-e*j*P)+5*g*e*N^2*(H*2^83+e*N), ?_⟩
    calc
      _ = 10*k*N^2*(X-e*j*P)+5*g*e*k*N^2*(H*2^83+e*N) := by rw [reduced]; ring
      _ = _ := by ring

end NumSpec.Edge
