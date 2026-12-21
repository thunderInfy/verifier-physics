namespace NumSpec.Edge

-- Both comparisons use the upper endpoint first. A tie makes the strict test false.
private theorem r424Agree_scaled {s u v U V : ℚ} {x y X Y G : ℤ}
    (pos : 0 < s)
    (lo : s * U = (X : ℚ) ∧ s * u = (x : ℚ))
    (hi : s * V = (Y : ℚ) ∧ s * v = (y : ℚ))
    (gap : s * (v - u) = (G : ℚ)) (bad : ¬ (V < U ↔ v < u)) :
    G = y - x ∧ ¬ (Y < X ↔ G < 0) := by
  have rounded : V < U ↔ Y < X := by
    rw [← mul_lt_mul_iff_right₀ pos, hi.1, lo.1, Int.cast_lt]
  have exactLt : v < u ↔ G < 0 := by
    rw [← sub_neg, ← mul_lt_mul_iff_right₀ pos, mul_zero, gap, Int.cast_lt_zero]
  rw [rounded, exactLt] at bad
  rw [mul_sub, hi.2, lo.2, ← Int.cast_sub] at gap
  exact ⟨by exact_mod_cast gap.symm, bad⟩

/-- Below the strict guard, the compact verdict agrees at each precision from 424 to 426. -/
theorem compactDyadic_424_426_agree {p : ℕ} (hp : 424 ≤ p) (pu : p ≤ 426) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    compactDyadicAgrees p c := by
  intro witness hw
  by_contra bad
  obtain ⟨k, M, e, z, t, X, n, Y, V, G, u, v, kl, ku, hr, mesh, side, hn,
      lower, upper, gap, change, force⟩ := compactDyadic_424_pair hp hi hw bad
  let q : ℤ := 16*(2^106)^2 / (5*k)
  obtain ⟨a, f, d, w, l, errors, gaps, sa, sf, sd, sw, sl, dvd, residues, cover, rows⟩ :=
    compactDyadic_424_table (q := q) hp pu kl ku side mesh rfl
  obtain ⟨ha, hf, hd, hwidth, mem⟩ := compactDyadic_424_residues residues
  -- The same five bands apply at both endpoints.
  have endpoint {b x y : ℤ} {s : Triple ℚ} (pt : range424Point k e b x y s) :
      2^323 * HRounded p Paper.localFlux witness.lam s = (range424Out k e a f d w b x y : ℚ) ∧
      2^323 * H Paper.localFlux witness.lam s = (range424Exact k e b x y : ℚ) := by
    obtain ⟨hs, hb, hy, small, dx, dy, close, far, mid, orient⟩ := pt
    exact compactDyadic_424_endpoint (q := q) (l := l) hp kl ku hr rfl rfl
      hs hb hy small dx dy close far mid orient sa sf sd sw sl dvd
  obtain ⟨exactGap, mismatch⟩ :=
    r424Agree_scaled (by positivity) (endpoint lower) (endpoint upper) gap change
  obtain ⟨positive, candidate, incompatible⟩ := compactDyadic_424_candidate
    side lower.2.1 upper.2.1 lower.2.2.1 upper.2.2.1 hn ha hf hd hwidth mem cover exactGap mismatch
  exact incompatible (force positive (candidate.imp_right (rows (-G)))).2

end NumSpec.Edge
