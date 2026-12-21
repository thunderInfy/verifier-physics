namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
private theorem r405GapEndpoint {u : Triple ℚ} {r : ℚ} {k M P e X z Y : ℤ}
    (scale : M*P = 2^106) (hr : r = (k : ℚ)/2^109) (side : e = -1 ∨ e = 1)
    (hu : u = range423State e X (z*P) (Y*P))
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) :
    2^323 * H Paper.localFlux r u = (r57GapVal k (M*P) e (P*z) (P*Y) X : ℚ) := by
  rw [mul_comm z P, mul_comm Y P, range423State] at hu
  refine r57GapFace scale hr ?_ speed ?_
  · rw [hu]
    split <;> rfl
  · rw [hu]
    rcases side with h | h
    · rw [if_pos h]
      exact .inl ⟨h, rfl, rfl⟩
    · rw [if_neg (by omega)]
      exact .inr ⟨h, rfl, rfl⟩

set_option exponentiation.threshold 323 in
theorem compactDyadic_405_gap {u w : Triple ℚ} {r : ℚ} {k M P h n e X A β j i m : ℤ}
    (scale : M*P = 2^106) (hr : r = (k : ℚ)/2^109)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hw : w = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sw : |w.1| ≤ w.2.1 ∧ |w.2.2| ≤ w.2.1)
    (tiny : |H Paper.localFlux r w - H Paper.localFlux r u| < 1/2^293)
    (weighted : (k : ℚ)*|H Paper.localFlux r w - H Paper.localFlux r u| < 15000/2^306) :
    ∃ G : ℤ, 2^323*(H Paper.localFlux r w - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧
      k ∣ G - 32*(M*P)^2*h*P ∧ |G| < 2^30 ∧ k*|G| < 15000*2^17 := by
  have eu := r405GapEndpoint scale hr side hu su
  have ew := r405GapEndpoint scale hr side hw sw
  let l := j-h
  let a := i-j+h
  let d := a+m
  let Z := 2*h*(a-2*(l+j))+(d-a)*(2*j+a+d)
  have oldA : A = 160*M^2*h*P + 5*k*Z + 32*M^2*n := by
    rw [ha, hb]
    unfold Z d a l
    ring
  have same (he : e = -1) : a = d := by rw [show d = a+m from rfl, fixed he, add_zero]
  have poly := r57GapPoly (X := X) (show h = j-l by unfold l; ring) side same rfl oldA hb
  let G := r57GapVal k (M*P) e (P*j) (P*d) (X+n) - r57GapVal k (M*P) e (P*l) (P*a) X
  have gap : 2^323*(H Paper.localFlux r w - H Paper.localFlux r u) = (G : ℚ) := by
    unfold G
    rw [mul_sub, ew, eu, Int.cast_sub]
  refine ⟨G, gap, poly.1, poly.2, ?_, ?_⟩
  · have bound : |(G : ℚ)| < 2^30 := by
      rw [← gap, abs_mul, abs_of_pos (by positivity : (0 : ℚ) < 2^323)]
      exact (mul_lt_mul_of_pos_left tiny (by positivity : (0 : ℚ) < 2^323)).trans_eq (by norm_num)
    exact_mod_cast bound
  · have bound : (k : ℚ)*|(G : ℚ)| < 15000*2^17 := by
      rw [← gap, abs_mul, abs_of_pos (by positivity : (0 : ℚ) < 2^323), mul_left_comm]
      exact (mul_lt_mul_of_pos_left weighted (by positivity : (0 : ℚ) < 2^323)).trans_eq
        (by norm_num)
    exact_mod_cast bound

end NumSpec.Edge
