namespace NumSpec.Edge

private theorem r423GapGrid {P : ℤ} (grid : 2^99 ∣ P) (z : ℤ) :
    ∃ t : ℤ, ((P*z : ℤ) : ℚ)/2^106 * 2^7 = (t : ℚ) := by
  obtain ⟨q, rfl⟩ := grid
  refine ⟨q*z, ?_⟩
  push_cast
  ring

private theorem r423GapEndpoint {p : ℕ} (hp : 422 ≤ p)
    {u : Triple ℚ} {r : ℚ} {k M P e X z Y : ℤ}
    (scale : M*P = 2^106) (grid : 2^99 ∣ P)
    (hr : r = (k : ℚ)/2^109) (rp : 0 < r) (side : e = -1 ∨ e = 1)
    (hu : u = range423State e X (z*P) (Y*P)) (cu : CompactDyadicStates u)
    (lo : 352 < u.2.1) (cap : u.2.1 ≤ 11/10*2^106) (cfl : r*u.2.1 ≤ 41/100)
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) (hx : |X| ≤ 11*2^106) :
    2^323 * H Paper.localFlux r u = (r57GapVal k (M*P) e (P*z) (P*Y) X : ℚ) ∧
    |HRounded p Paper.localFlux r u - H Paper.localFlux r u| ≤ 9/4*(1/2^p)*(11/10*2^106) := by
  let x := (X : ℚ)/2^106
  let y := ((P*Y : ℤ) : ℚ)/2^106
  rw [mul_comm z P, mul_comm Y P, range423State] at hu
  have center : u.2.1 = ((P*z : ℤ) : ℚ)/2^106 := by
    rw [hu]
    split <;> rfl
  have fields : (e = -1 ∧ u.1 = x ∧ u.2.2 = y) ∨ (e = 1 ∧ u.1 = y ∧ u.2.2 = x) := by
    rw [hu]
    rcases side with h | h
    · rw [if_pos h]
      exact .inl ⟨h, rfl, rfl⟩
    · rw [if_neg (by omega)]
      exact .inr ⟨h, rfl, rfl⟩
  refine ⟨r57GapFace scale hr center speed fields, ?_⟩
  have pos : 0 < u.2.1 := lt_trans (by norm_num) lo
  have small : |x| ≤ u.2.1/32 := by
    have bound : |x| ≤ 11 := by
      unfold x
      rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106), div_le_iff₀ (by positivity)]
      exact_mod_cast hx
    linarith only [bound, lo]
  have far : |y| ≤ u.2.1 := by
    rcases fields with ⟨_, _, h⟩ | ⟨_, h, _⟩
    · exact h ▸ speed.2
    · exact h ▸ speed.1
  have gb : ∃ t : ℤ, u.2.1*2^7 = (t : ℚ) := by
    rw [center]
    exact r423GapGrid grid z
  obtain ⟨lower, upper, near⟩ := r423FacesBound hp
    (a := u.1) (d := u.2.2) cu pos small far gb (r423GapGrid grid Y)
    (fields.imp And.right And.right) rfl rfl
  exact r423RelBound hp pos rp cfl cap lower upper near

-- A tie belongs to the non-strict branch of either comparison.
private theorem r423GapCompare {a b x y δ : ℚ} (left : |x-a| ≤ δ) (right : |y-b| ≤ δ)
    (bad : ¬ (b < a ↔ y < x)) : |b-a| ≤ 2*δ := by
  obtain ⟨xl, xu⟩ := abs_le.mp left
  obtain ⟨yl, yu⟩ := abs_le.mp right
  rw [abs_le]
  by_cases h : b < a
  · have hy : x ≤ y := le_of_not_gt fun g => bad (iff_of_true h g)
    constructor <;> linarith
  · have hy : y < x := by
      by_contra g
      exact bad (iff_of_false h g)
    constructor <;> linarith

set_option exponentiation.threshold 323 in
private theorem r423GapBound {p : ℕ} (hp : 422 ≤ p) {C : ℤ}
    (budget : 2^323*(2*(9/4*(1/2^p)*(11/10*2^106))) ≤ (C : ℚ))
    {u w : Triple ℚ} {r : ℚ} {k M P h n e X A β j i m : ℤ}
    (scale : M*P = 2^106) (grid : 2^99 ∣ P)
    (hr : r = (k : ℚ)/2^109) (rp : 0 < r)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hw : w = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (cu : CompactDyadicStates u) (cw : CompactDyadicStates w)
    (lo : 352 < u.2.1) (lt : u.2.1 < w.2.1)
    (cap : w.2.1 ≤ 11/10*2^106) (cfl : r*w.2.1 ≤ 41/100)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sw : |w.1| ≤ w.2.1 ∧ |w.2.2| ≤ w.2.1)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (bad : ¬ (H Paper.localFlux r w < H Paper.localFlux r u ↔
      HRounded p Paper.localFlux r w < HRounded p Paper.localFlux r u)) :
    ∃ G : ℤ, 2^323*(H Paper.localFlux r w - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧ |G| ≤ C := by
  obtain ⟨eu, ru⟩ := r423GapEndpoint hp scale grid hr rp side hu cu lo (lt.le.trans cap)
    ((mul_le_mul_of_nonneg_left lt.le rp.le).trans cfl) su xl
  obtain ⟨ew, rw'⟩ := r423GapEndpoint hp scale grid hr rp side hw cw (lo.trans lt) cap cfl sw xu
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
  refine ⟨G, gap, poly.1, ?_⟩
  have bound : |(G : ℚ)| ≤ (C : ℚ) := by
    rw [← gap, abs_mul, abs_of_pos (by positivity : (0 : ℚ) < 2^323)]
    exact (mul_le_mul_of_nonneg_left (r423GapCompare ru rw' bad)
      (by positivity : (0 : ℚ) ≤ 2^323)).trans budget
  exact_mod_cast bound

set_option exponentiation.threshold 423 in
theorem compactDyadic_423_gap {u w : Triple ℚ} {r : ℚ} {k M P h n e X A β j i m : ℤ}
    (scale : M*P = 2^106) (grid : 2^100 ∣ P)
    (hr : r = (k : ℚ)/2^109) (rp : 0 < r)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hw : w = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (cu : CompactDyadicStates u) (cw : CompactDyadicStates w)
    (lo : 352 < u.2.1) (lt : u.2.1 < w.2.1)
    (cap : w.2.1 ≤ 11/10*2^106) (cfl : r*w.2.1 ≤ 41/100)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sw : |w.1| ≤ w.2.1 ∧ |w.2.2| ≤ w.2.1)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (bad : ¬ (H Paper.localFlux r w < H Paper.localFlux r u ↔
      HRounded 423 Paper.localFlux r w < HRounded 423 Paper.localFlux r u)) :
    ∃ G : ℤ, 2^323*(H Paper.localFlux r w - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧ |G| ≤ 320 := by
  exact r423GapBound (by decide) (by norm_num) scale (dvd_trans (by decide : (2 : ℤ)^99 ∣ 2^100) grid)
    hr rp side fixed hb ha hu hw cu cw lo lt cap cfl su sw xl xu bad

set_option exponentiation.threshold 423 in
theorem compactDyadic_422_gap {u w : Triple ℚ} {r : ℚ} {k M P h n e X A β j i m : ℤ}
    (scale : M*P = 2^106) (grid : 2^99 ∣ P)
    (hr : r = (k : ℚ)/2^109) (rp : 0 < r)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hw : w = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (cu : CompactDyadicStates u) (cw : CompactDyadicStates w)
    (lo : 352 < u.2.1) (lt : u.2.1 < w.2.1)
    (cap : w.2.1 ≤ 11/10*2^106) (cfl : r*w.2.1 ≤ 41/100)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sw : |w.1| ≤ w.2.1 ∧ |w.2.2| ≤ w.2.1)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (bad : ¬ (H Paper.localFlux r w < H Paper.localFlux r u ↔
      HRounded 422 Paper.localFlux r w < HRounded 422 Paper.localFlux r u)) :
    ∃ G : ℤ, 2^323*(H Paper.localFlux r w - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧ |G| ≤ 640 := by
  exact r423GapBound (by decide) (by norm_num) scale grid
    hr rp side fixed hb ha hu hw cu cw lo lt cap cfl su sw xl xu bad

end NumSpec.Edge
