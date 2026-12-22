namespace NumSpec.Edge

theorem compactDyadic_tail_zero {p : ℕ} (pl : 405 ≤ p) (pu : p ≤ 421)
    (closed : ∀ {k : ℕ}, 3 ≤ k → k ≤ 1024 → (k % 2 = 1 ∨ k = 4) → Direct.tailCheck k = true)
    {d : ℕ} {k M P h n β j i m e A G X : ℤ}
    (kl : 3 ≤ k) (odd : k % 2 = 1 ∨ k = 4)
    (mesh : M = range405Mesh k) (ml : 1 ≤ M) (ratio : 5*M ≤ 2*k)
    (scale : M*P = 2^106) (grid : 2^82 ∣ P)
    (hp : 0 < h) (np : 0 < n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (side : e = -1 ∨ e = 1) (neg : e = -1 → m = 0)
    (dx : 2^d ∣ X) (dn : 2^d ∣ n) (five : 5 ∣ n)
    (hb : β = 5*k*j-16*M^2*P) (top : 4*β ≤ 89*M)
    (strict : p = 406 → 4*β < 89*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (zero : A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0)
    (cancel : n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (res : k ∣ G - 32*(M*P)^2*h*P)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+125*2^d*M*k-300*k*h)) :
    let a := range405Grid p k 1
    let f := range405Grid p k (2+e)
    let l := range405Grid p k (6-e)
    let w := range405Grid p k (k*(6-e))
    G < 0 ↔ G + (range424Error k e a f l w (X+n) - range424Error k e a f l w X) < 0 := by
  obtain ⟨v, rfl⟩ := five
  have vp : 1 ≤ v := by omega
  apply Classical.byContradiction
  intro bad
  obtain ⟨pos, limit, lower, bound, motion⟩ :=
    compactDyadic_405_low p kl odd ml ratio scale hp vp ip mp side top hb ha
      cancel grid gap res bad
  have kv : k ≤ k*v := by
    simpa only [Int.mul_one] using Int.mul_le_mul_of_nonneg_left vp (show 0 ≤ k by omega)
  have ku : k ≤ 1024 := kv.trans limit
  have ok : Direct.tailCheck k.toNat = true :=
    closed (k := k.toNat) (by omega) (by omega) (by omega)
  exact bad (Direct.tail_corrected_of_low pl pu kl vp (by omega) side mp neg ip dx dn
    mesh scale grid pos limit lower bound motion hb top strict ha zero cancel cost ok)

end NumSpec.Edge
