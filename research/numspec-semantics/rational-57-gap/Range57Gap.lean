namespace NumSpec.Edge

/-- Large compact fields lie on the integer grid at five and the half grid at seven. -/
theorem compactDyadic_57_mesh {k M : ℤ} {R x : ℚ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (hR : R = 16*2^106/(5*(k : ℚ)))
    (hx : MarginState x) (large : R-20000000 ≤ |x|) :
    ∃ i : ℤ, x = (i : ℚ)/M := by
  obtain ⟨b, hm, bound⟩ :
      ∃ b : ℕ, M = 2^b ∧ (10 : ℚ)^32/2^(b+1) < R-20000000 := by
    rw [hR]
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨0, rfl, by decide +kernel⟩
    · exact ⟨1, rfl, by decide +kernel⟩
  have size : x.den < 2^(b+1) := by
    by_contra! den
    apply (bound.trans_le large).not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)
  obtain ⟨i, hi⟩ := margin_grid (compactExact_dvd hx.2.2 size)
  rw [hm, Int.cast_pow, Int.cast_ofNat]
  exact ⟨i, (eq_div_iff (by positivity)).mpr (by exact_mod_cast hi)⟩

private def r57GapVal (k B e z Y X : ℤ) : ℤ :=
  32*B^2*z - k*(e*(X^2-Y^2)+2*z*(2*z-X-Y))

-- The center sets each maximum, including equality on either face.
set_option exponentiation.threshold 323 in
private theorem r57GapFace {u : Triple ℚ} {r : ℚ} {k B e z Y X : ℤ}
    (hb : B = 2^106) (hr : r = (k : ℚ)/2^109) (hu : u.2.1 = (z : ℚ)/2^106)
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (side : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = (Y : ℚ)/2^106) ∨
      (e = 1 ∧ u.1 = (Y : ℚ)/2^106 ∧ u.2.2 = (X : ℚ)/2^106)) :
    2^323 * H Paper.localFlux r u = (r57GapVal k B e z Y X : ℚ) := by
  have center := (abs_nonneg _).trans speed.1
  simp only [H, local_eval, threeG, abs_of_nonneg center, max_eq_left speed.2,
    max_eq_right speed.1, r57GapVal]
  rcases side with ⟨he, hl, hd⟩ | ⟨he, hl, hd⟩ <;>
    rw [hl, hd, hu, he, hb, hr] <;> push_cast <;> ring

private theorem r57GapPoly {k M P l j a d h n X e Z A β : ℤ}
    (hh : h = j-l) (sign : e = -1 ∨ e = 1) (fixed : e = -1 → a = d)
    (hz : Z = 2*h*(a-2*(l+j))+(d-a)*(2*j+a+d))
    (ha : A = 160*M^2*h*P + 5*k*Z + 32*M^2*n)
    (hb : β = 5*k*j - 16*M^2*P) :
    let G := r57GapVal k (M*P) e (P*j) (P*d) (X+n) - r57GapVal k (M*P) e (P*l) (P*a) X
    5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧
      k ∣ G - 32*(M*P)^2*h*P := by
  dsimp only [r57GapVal]
  constructor
  · have far : (e-1)*(d-a) = 0 := by
      rcases sign with neg | pos
      · rw [fixed neg, sub_self, mul_zero]
      · rw [pos, sub_self, zero_mul]
    apply sub_eq_zero.mp
    calc
      _ = (e-1)*(d-a)*(5*k*P^2*(a+d)) := by
        rw [ha, hz, hb, hh]
        ring
      _ = 0 := by rw [far, zero_mul]
  · -- Keep the original difference here since five need not be a unit modulo k.
    refine ⟨(e*(X^2-(P*a)^2)+2*(P*l)*(2*(P*l)-X-P*a)) -
      (e*((X+n)^2-(P*d)^2)+2*(P*j)*(2*(P*j)-(X+n)-P*d)), ?_⟩
    rw [hh]
    ring

/-- Exact scaled gap, its expansion and its residue under the two speed hypotheses. -/
theorem compactDyadic_57_gap {u v : Triple ℚ} {r : ℚ}
    {k M P l j a d h n X e Z A β : ℤ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (scale : M*P = 2^106) (hr : r = (k : ℚ)/2^109)
    (hh : h = j-l) (fixed : e = -1 → a = d)
    (hz : Z = 2*h*(a-2*(l+j))+(d-a)*(2*j+a+d))
    (ha : A = 160*M^2*h*P + 5*k*Z + 32*M^2*n)
    (hb : β = 5*k*j - 16*M^2*P)
    (hu : u.2.1 = (l : ℚ)/M) (hv : v.2.1 = (j : ℚ)/M)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (side :
      let x := (X : ℚ)/2^106
      let x' := ((X : ℚ)+n)/2^106
      let y := (a : ℚ)/M
      let y' := (d : ℚ)/M
      (e = -1 ∧ u.1 = x ∧ u.2.2 = y ∧ v.1 = x' ∧ v.2.2 = y') ∨
      (e = 1 ∧ u.1 = y ∧ u.2.2 = x ∧ v.1 = y' ∧ v.2.2 = x')) :
    let Δ := H Paper.localFlux r v - H Paper.localFlux r u
    ∃ G : ℤ, 2^323*Δ = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧
      k ∣ G - 32*(M*P)^2*h*P := by
  have nz : (M : ℚ) ≠ 0 := by
    rcases step with ⟨_, rfl⟩ | ⟨_, rfl⟩ <;> norm_num
  have mesh (t : ℤ) : (t : ℚ)/M = ((P*t : ℤ) : ℚ)/2^106 := by
    rw [div_eq_div_iff nz (by positivity)]
    exact_mod_cast (show t*2^106 = P*t*M by rw [← scale]; ring)
  dsimp only at side ⊢
  rw [mesh l] at hu
  rw [mesh j] at hv
  rw [mesh a, mesh d, ← Int.cast_add] at side
  refine ⟨_, ?_, r57GapPoly (X := X) hh (side.imp And.left And.left) fixed hz ha hb⟩
  rw [mul_sub, Int.cast_sub]
  congr 1
  · apply r57GapFace scale hr hv sv
    exact side.imp (fun t => ⟨t.1, t.2.2.2⟩) (fun t => ⟨t.1, t.2.2.2⟩)
  · apply r57GapFace scale hr hu su
    exact side.imp (fun t => ⟨t.1, t.2.1, t.2.2.1⟩) (fun t => ⟨t.1, t.2.1, t.2.2.1⟩)

end NumSpec.Edge
