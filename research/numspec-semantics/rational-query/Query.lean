/-! Enumerating rational order comparisons at the half step. -/

namespace NumSpec.Adaptive.Order

/-- Failed decoding and invalid pairs both give the zero comparison. -/
def probe (n : ℕ) : Witness :=
  let p : Triple ℚ × Triple ℚ := (Encodable.decode n).getD (0, 0)
  if inBox (1/2) (1/2) p.1 ∧ inBox (1/2) (1/2) p.2 ∧ ordered p.1 p.2 then
    ⟨1/2, p.1, p.2⟩
  else
    ⟨1/2, 0, 0⟩

theorem probe_valid (n : ℕ) :
    (probe n).lam = 1/2 ∧ inBox (1/2) (1/2) (probe n).u ∧
      inBox (1/2) (1/2) (probe n).v ∧ ordered (probe n).u (probe n).v := by
  simp only [probe]
  split
  · exact ⟨rfl, by assumption⟩
  · decide +kernel

theorem probe_encode (u v : Triple ℚ) (hu : inBox (1/2) (1/2) u)
    (hv : inBox (1/2) (1/2) v) (ho : ordered u v) :
    probe (Encodable.encode (u, v)) = ⟨1/2, u, v⟩ := by
  simp only [probe, Encodable.encodek, Option.getD_some]
  exact if_pos ⟨hu, hv, ho⟩

theorem probe_covers (f : Flux) (u v : Triple ℚ)
    (h : check ⟨f,1/2⟩ ⟨1/2,u,v⟩ = true) :
    ∃ n, probe n = ⟨1/2,u,v⟩ := by
  obtain ⟨_, hu, hv, ho, _⟩ := of_decide_eq_true h
  exact ⟨_, probe_encode u v hu hv ho⟩

noncomputable def probeQuery (n : ℕ) : Query := by
  have valid :
      inBox ((1/2 : ℚ) : ℝ) ((1/2 : ℚ) : ℝ) (toReal (probe n).u) ∧
      inBox ((1/2 : ℚ) : ℝ) ((1/2 : ℚ) : ℝ) (toReal (probe n).v) ∧
      ordered (toReal (probe n).u) (toReal (probe n).v) := by
    simp only [inBox, ordered, toReal]
    norm_cast
    exact (probe_valid n).2
  push_cast at valid
  exact ⟨1/2, toReal (probe n).u, toReal (probe n).v, by norm_num,
    valid.1, valid.2.1, valid.2.2⟩

theorem probeQuery_lam (n : ℕ) : (probeQuery n).lam = 1/2 := rfl

theorem probe_answer (t : Text.Tree .expr) (n : ℕ) :
    answer (Text.Optimal.meaning t) (probeQuery n) = false ↔
    check ⟨t.compile,1/2⟩ (probe n) = true := by
  rw [Bool.eq_false_iff, Ne, answer_true_iff, not_le, check_iff, (probe_valid n).1]
  simp only [Rat.cast_div, Rat.cast_one, Rat.cast_ofNat]
  -- File.update_eq applies Text.Tree.correct at both interfaces.
  change File.update t (1/2) (probeQuery n).v < File.update t (1/2) (probeQuery n).u ↔ _
  rw [File.update_eq, File.update_eq]
  exact ⟨fun drop => ⟨(probeQuery n).positive, (probeQuery n).left, (probeQuery n).right,
    (probeQuery n).le, drop⟩, fun h => h.2.2.2.2⟩

-- Double both triples of Paper.witness and halve the step ratio.
example : check Paper.spec (probe (Encodable.encode
    (((-4/5, 4/5, -4/5), (-4/5, 1, -4/5)) : Triple ℚ × Triple ℚ))) = true := by
  decide +kernel

end NumSpec.Adaptive.Order
