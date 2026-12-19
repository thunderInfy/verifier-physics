namespace NumSpec.Edge

/-- The cap forces a strict threshold for any independently accepted witness. -/
theorem checkFirstCenter_cap_lt {c : ℚ} {N : ℕ} {w : Witness} (cap : N ≤ 64)
    (ok : (checkFirstCenter c N w).1 = true) : 8/23 < c := by
  rw [checkFirstCenter_fst, checkFirstPrefix_iff] at ok
  obtain ⟨_, _, _, least⟩ := ok
  exact lt_of_not_ge fun hc =>
    least.1 (refineBound_restrict (levels_subset cap) ((local_cap_iff c).mpr hc))

/-- Exact fit for the returned prefix and reduced witness fields. -/
theorem localDirectCenter_fit_iff (c : ℚ) (num : c.num.natAbs < 10^32) (den : c.den < 10^32) :
    (∃ N bs w, localDirectCenter c = some (N, bs, w) ∧ 1 ≤ N ∧ N ≤ 64 ∧
      TripleWidth w.u ∧ TripleWidth w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 ∧
      (checkFirstCenter c N w).1 = true) ↔ 8/23 < c := by
  constructor
  · rintro ⟨N, bs, w, _, _, cap, _, _, _, _, ok⟩
    exact checkFirstCenter_cap_lt cap ok
  · intro hc
    obtain ⟨N, least, cap⟩ := (localLeast_cap_iff c).mpr hc
    obtain ⟨bs, w, out, _, _, ok, _⟩ := localDirectCertificate_spec least
    rw [← localDirectCenter_eq] at out
    have pos : 1 ≤ N := by
      have := (localLeast_interior least).1
      omega
    obtain ⟨hu, hv, _⟩ := localDirectCenter_width out cap
    obtain ⟨hn, hd⟩ := localDirectCenter_digits out cap num den
    exact ⟨N, bs, w, out, pos, cap, hu, hv, hn, hd, (checkFirstCenter_fst c N w).trans ok⟩

end NumSpec.Edge
