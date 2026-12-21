namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
theorem compactDyadic_405_stages {p : ℕ} (hp : 405 ≤ p)
    {k e z X Y : ℤ} {s x y r R S A D C O : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (side : e = -1 ∨ e = 1)
    (hs : s = (z : ℚ)/2^106) (hx : x = (X : ℚ)/2^106) (hy : y = (Y : ℚ)/2^106)
    (hr : r = (k : ℚ)/2^109) (scale : 5*(k : ℚ)*R = 16*2^106)
    (center : 2^82 < s) (bound : s ≤ 11/10*2^106)
    (near : |s-R| ≤ 6010) (small : |x| ≤ 6001) (far : 0 ≤ s+y ∧ s+y ≤ 9010)
    (pos : 0 < r) (step : r*R = 2/5) (top : r*s ≤ 41/100)
    (sum : S = s^2+x^2)
    (face : A = (RN p S+2*(e : ℚ)*s*(s-x))/4)
    (diff : D = (e : ℚ)*RN p A-((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4)
    (prod : C = r*RN p D) (out : O = s-RN p C) :
    let a := range405Grid p k 1
    let f := range405Grid p k (2+e)
    let d := range405Grid p k (6-e)
    let w := range405Grid p k (k*(6-e))
    let o := range405Grid p k (k*(4+e))
    RN p S = (range424Sum a z X : ℚ)/2^212 ∧
    RN p A = (range424Face e a f z X : ℚ)/2^214 ∧
    RN p D = (range424Diff e a f d z X Y : ℚ)/2^214 ∧
    RN p C = (range424Corr k e a f d w z X Y : ℚ)/2^323 ∧
    RN p O = (range424Round o (range424Out k e a f d w z X Y) : ℚ)/2^323 := by
  intro a f d w o
  obtain ⟨mS, mA, mD, mC, mO⟩ := compactDyadic_405_perturb hp side center bound
    near small far pos step top sum face diff prod out
  have rawS : S = ((z^2 + X^2 : ℤ) : ℚ)/2^212 := by
    rw [sum, hs, hx]
    push_cast
    ring
  rw [rawS] at mS
  have rnS : RN p S = (range424Sum a z X : ℚ)/2^212 := by
    rw [rawS]
    exact compactDyadic_405_raw_sum hp kl ku scale hr mS

  let ZA := range424Sum a z X - 2*z*(e*(X-z))
  have rawA : A = (ZA : ℚ)/2^214 := by
    rw [face, rnS, hs, hx]
    unfold ZA
    push_cast
    ring
  rw [rawA] at mA
  have rnA : RN p A = (range424Face e a f z X : ℚ)/2^214 := by
    rw [rawA]
    exact compactDyadic_405_raw_flux (Z := ZA) (c := 2+e) hp kl ku (by omega)
      scale hr (by push_cast; exact mA)

  let ZD := e*(range424Face e a f z X - range424Far e z Y)
  have rawD : D = (ZD : ℚ)/2^214 := by
    rw [diff, rnA, hs, hy]
    unfold ZD range424Far
    rcases side with rfl | rfl <;> push_cast <;> ring
  rw [rawD] at mD
  have coeff : 6-e = 3 ∨ 6-e = 5 ∨ 6-e = 7 := by omega
  have rnD : RN p D = (range424Diff e a f d z X Y : ℚ)/2^214 := by
    rw [rawD]
    exact compactDyadic_405_raw_flux (Z := ZD) (c := 6-e) hp kl ku (by omega)
      scale hr (by push_cast; exact mD)

  let ZC := k * range424Diff e a f d z X Y
  have rawC : C = (ZC : ℚ)/2^323 := by
    rw [prod, hr, rnD]
    unfold ZC
    push_cast
    ring
  rw [rawC] at mC
  have rnC : RN p C = (range424Corr k e a f d w z X Y : ℚ)/2^323 := by
    rw [rawC]
    exact compactDyadic_405_raw_late (Z := ZC) hp kl ku coeff scale (by push_cast; exact mC)

  refine ⟨rnS, rnA, rnD, rnC, ?_⟩
  have rawO : O = (range424Out k e a f d w z X Y : ℚ)/2^323 := by
    rw [out, rnC, hs, range424Out]
    push_cast
    ring
  rw [rawO] at mO ⊢
  exact compactDyadic_405_raw_late (Z := range424Out k e a f d w z X Y) (a := 4+e)
    hp kl ku (by omega) scale (by push_cast; exact mO)

end NumSpec.Edge
