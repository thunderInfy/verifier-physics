namespace NumSpec.Edge

theorem compactDyadic_405_nonzero (p : ℕ)
    (exhaust : ∀ {N H V e g : ℤ},
      61447 < N → N < 1600000 → N % 2 = 1 →
      0 < H → H < 3600000 → V ≠ 0 → 1800000000 * |V| ≤ N^2 →
      (e = -1 ∨ e = 1) → (g = 1 ∨ g = 2) →
      (N^2 ∣ 5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83) →
      5444518 ≤ Int.gcd (32*(2^106)^2*H*2^83+g)
        (5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2) → False)
    {k M P g h n β j i m e A G W X : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (odd : k % 2 = 1)
    (mesh : M = range405Mesh k) (ml : 1 ≤ M) (ratio : 5*M ≤ 2*k)
    (scale : M*P = 2^106) (grid : 2^82 ∣ P)
    (hp : 0 < h) (np : 0 < n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (dx : g ∣ X) (dn : g ∣ n) (high : 10889036 ≤ k*g)
    (hb : β = 5*k*j-16*M^2*P) (top : 4*β ≤ 89*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X)
    (nz : W ≠ 0) (five : 5 ∣ W-e*32*((M*n)*(M*n)))
    (eq : (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (res : k ∣ G - 32*(M*P)^2*h*P)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+125*g*M*k-300*k*h))
    (height : 300*k*h < M*(125*k*g+2225)) (square : 319*1200*k*n < (125*k*g+2225)^2)
    (hu : h ≤ 6990514) (nu : n ≤ 2197346) :
    let a := range405Grid p k 1
    let f := range405Grid p k (2+e)
    let d := range405Grid p k (6-e)
    let w := range405Grid p k (k*(6-e))
    G < 0 ↔ G + (range424Error k e a f d w (X+n) - range424Error k e a f d w X) < 0 := by
  by_contra bad
  obtain ⟨⟨b, mb, _⟩, _, upper⟩ := r405MeshRatio kl ku mesh
  have dy : ∃ d : ℕ, M*g = 2^d := by
    rcases factor with one | two
    · exact ⟨b, by rw [one, mul_one, mb]⟩
    · exact ⟨b+1, by rw [two, mb, pow_succ]⟩
  have coeff := compactDyadic_405_coefficient kl ml (show 1 ≤ g by omega)
    hp np.le ip mp side top ha cost
  have align := (compactDyadic_405_shift kl (.inl odd) grid gap res).1
  obtain ⟨lost, nr, kg, mg, floorN, prod⟩ :=
    compactDyadic_405_high p kl ml ratio scale dy factor side high odd dx dn
      hp hu np nu coeff eq nz five align bad
  rw [lost] at gap res
  obtain ⟨N, H, V, nl, upperN, oddN, posH, upperH, vn, vs, residue, large⟩ :=
    compactDyadic_405_candidate kl odd ml scale upper dy side factor high kg mg
      hp hu height square floorN dx dn nr grid nz prod hb hw gap res
  exact exhaust nl upperN oddN posH upperH vn vs side factor residue large

end NumSpec.Edge
