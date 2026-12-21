namespace NumSpec.Edge

private theorem r423CoverageAll {lo hi value : ℤ} {test : ℤ → Bool}
    (checked : r423FiniteAll lo hi test = true) (lower : lo ≤ value) (upper : value ≤ hi) :
    test value = true := by
  have mem : (value-lo).toNat ∈ List.range (hi-lo+1).toNat :=
    List.mem_range.mpr (by omega)
  unfold r423FiniteAll at checked
  have hit := List.all_eq_true.mp checked _ mem
  change test (lo + ((value-lo).toNat : ℤ)) = true at hit
  rwa [show lo + ((value-lo).toNat : ℤ) = value by omega] at hit

private theorem r423CoverageDiv {x y d : ℤ} (hd : 0 < d) (bound : d*x ≤ y) :
    x ≤ y / d := by
  exact (Int.le_ediv_iff_mul_le hd).mpr ((mul_comm x d).le.trans bound)

theorem compactDyadic_423_coverage {k M P h n e X A β G j i m : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (mesh : M = range423Mesh k) (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hp : 0 < h)
    (ip : 0 ≤ i) (mp : 0 ≤ m) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 41*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (zero : A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0)
    (bounds :
      let T := A+e*h*(2*β-5*k*h)
      let d := (30-5*e)*k-64
      let b := 10-2*e
      let F := (b*β-d*h)*h
      let R := F-32*M^2*n
      let L := R-5*k*m*(2*h+m)
      k ≤ 12 ∧ 0 < β ∧ 0 < d ∧ d*h ≤ b*β ∧
        (∃ v : ℤ, 1 ≤ v ∧ n = 5*v ∧ 160*M^2*v ≤ F) ∧
        10*k*h*m ≤ R ∧ 10*k*(h+m)*i ≤ L ∧
        n^2*|T| ≤ 1600*h^2 ∧ (T < 0 ↔ G < 0)) :
    let u := range423State e X ((j-h)*P) ((i-j+h)*P)
    let w := range423State e (X+n) (j*P) ((i-j+h+m)*P)
    let r := (k : ℚ)/2^109
    G < 0 ↔ HRounded 423 Paper.localFlux r w < HRounded 423 Paper.localFlux r u := by
  dsimp only at bounds ⊢
  obtain ⟨ku, bp, dp, bh, ⟨v, vp, nv, bv⟩, bm, bi, tight, sign⟩ := bounds
  have kp : 0 < k := by omega
  have pp : P = 2^106 / M := Int.eq_ediv_of_mul_eq_right (by omega) scale
  have beta : β = 5*k*j-16*M*2^106 := by
    rw [hb, ← scale]
    ring
  -- The strict inequalities on β give both ends of the inclusive j interval.
  have jl : 16*M*2^106 / (5*k) + 1 ≤ j := by
    apply Int.add_one_le_of_lt
    apply (Int.ediv_lt_iff_lt_mul (by positivity : 0 < 5*k)).mpr
    rw [mul_comm j]
    omega
  have ju : j ≤ (16*M*2^106 + (41*M-1)) / (5*k) :=
    r423CoverageDiv (by positivity) (by omega)
  have checked := compactDyadic_423_clear kl ku side
  dsimp only [range423Clear] at checked
  rw [← mesh, ← pp] at checked
  have atJ := r423CoverageAll checked jl ju
  dsimp only [r423FiniteAtJ] at atJ
  rw [← beta] at atJ
  have atH := r423CoverageAll atJ (show 1 ≤ h by omega) (r423CoverageDiv dp bh)
  dsimp only [r423FiniteAtH] at atH
  rw [mul_comm h] at atH
  have atV := r423CoverageAll atH vp (r423CoverageDiv (by positivity) bv)
  dsimp only [r423FiniteAtV] at atV
  rw [← nv] at atV
  have atM := r423CoverageAll atV mp (by
    split
    · next he => exact (fixed he).le
    · exact r423CoverageDiv (by positivity) bm)
  dsimp only [r423FiniteAtM] at atM
  have atI := r423CoverageAll atM ip (r423CoverageDiv (by positivity) bi)
  -- Exact division recovers X regardless of the sign of the numerator.
  have num : -A*(h*P+e*n) - 2*n*h*β = 10*k*h^2*X := by
    rw [neg_mul]
    omega
  have divides : 10*k*h^2 ∣ -A*(h*P+e*n) - 2*n*h*β := ⟨X, num⟩
  have quotient := Int.ediv_eq_of_eq_mul_right (by positivity) num
  simp only [r423FiniteAtI, ← ha, if_pos tight, if_pos divides, quotient] at atI
  unfold r423FiniteEndpoints at atI
  exact sign.symm.trans (of_decide_eq_true atI)

end NumSpec.Edge
