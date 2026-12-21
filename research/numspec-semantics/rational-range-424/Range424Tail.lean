namespace NumSpec.Edge

-- At 427 bits only w and l can exceed one. The errors are for this precision.
private def r424TailChoice (k e : ℤ) : r424TableChoice :=
  if e = -1 then
    if k = 3 then ((1, 1, 1, 4, 2), [0, 1], [1])
    else if k = 4 then ((1, 1, 1, 4, 1), [0], [])
    else if k = 5 then ((1, 1, 1, 2, 1), [-1, 0], [1])
    else if k = 7 then ((1, 1, 1, 2, 1), [0, 1], [1])
    else if k ≤ 8 then ((1, 1, 1, 2, 1), [0], [])
    else r424TableUnit
  else
    if k = 3 then ((1, 1, 1, 4, 4), [-1, 0], [1])
    else if k = 5 then ((1, 1, 1, 2, 2), [0, 1], [1])
    else if k ≤ 6 then ((1, 1, 1, 2, 2), [0], [])
    else r424TableUnit

private def r424TailKeys : List (ℤ × ℤ) :=
  (List.range 100).flatMap fun i : ℕ => [((i : ℤ)+3, -1), ((i : ℤ)+3, 1)]

private theorem r424TailChecked :
    (r424TailKeys.all fun key =>
      r424TableCheck 427 key.1 key.2 (r424TailChoice key.1 key.2)) = true := by
  decide +kernel

-- Only the two sides at 3 and 5 and the negative side at 7 need a row, all with g = 1.
private theorem r424TailSigned :
    (r424TailKeys.all fun key => (r424TailChoice key.1 key.2).2.2.all fun g =>
      decide ((key.1, range424Mesh key.1, key.2, g) ∈ range424Rows)) = true := by
  decide +kernel

private theorem r424TailLookup {k e : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (side : e = -1 ∨ e = 1) :
    ∃ c : r424TableChoice, r424TableCheck 427 k e c = true ∧
      ∀ g ∈ c.2.2, (k, range424Mesh k, e, g) ∈ range424Rows := by
  have key : (k, e) ∈ r424TailKeys := by
    unfold r424TailKeys
    have index : (k-3).toNat ∈ List.range 100 := List.mem_range.mpr (by omega)
    refine List.mem_flatMap.mpr ⟨_, index, ?_⟩
    have step : ((k-3).toNat : ℤ)+3 = k := by omega
    simp only [step]
    rcases side with rfl | rfl <;> simp
  have checked := List.all_eq_true.mp r424TailChecked _ key
  have signed := List.all_eq_true.mp r424TailSigned _ key
  exact ⟨r424TailChoice k e, checked, fun g hg =>
    of_decide_eq_true (List.all_eq_true.mp signed g hg)⟩

theorem compactDyadic_424_tail_table {p : ℕ} {k e M q : ℤ}
    (pl : 424 ≤ p) (pu : p ≤ 427) (kl : 3 ≤ k) (ku : k ≤ 102)
    (side : e = -1 ∨ e = 1) (mesh : M = range424Mesh k)
    (center : q = 16*(2^106)^2 / (5*k)) :
    ∃ (a f d w l : ℤ) (errors gaps : List ℤ),
      range424Safe p a (q^2) ∧
      range424Safe p f ((1+2*e)*q^2) ∧
      range424Safe p d ((6-e)*q^2) ∧
      range424Safe p w (k*(6-e)*q^2) ∧
      range424Safe p l (32*(2^106)^2*q-k*(6-e)*q^2) ∧
      l ∣ w ∧ range424Residues k e a f d w errors = true ∧
      range424Cover w errors gaps = true ∧
      ∀ g ∈ gaps, (k,M,e,g) ∈ range424Rows := by
  by_cases prev : p ≤ 426
  · exact compactDyadic_424_table pl prev kl ku side mesh center
  have hp : p = 427 := by omega
  subst p M q
  obtain ⟨⟨⟨a, f, d, w, l⟩, errors, gaps⟩, ok, signed⟩ := r424TailLookup kl ku side
  simp only [r424TableCheck, Bool.and_eq_true, decide_eq_true_eq] at ok
  obtain ⟨⟨⟨⟨⟨⟨⟨ha, hf⟩, hd⟩, hw⟩, hl⟩, dvd⟩, residues⟩, cover⟩ := ok
  exact ⟨a, f, d, w, l, errors, gaps, r424TableSafe ha, r424TableSafe hf,
    r424TableSafe hd, r424TableSafe hw, r424TableSafe hl, dvd, residues, cover, signed⟩

end NumSpec.Edge
