namespace NumSpec.RealProbes

open Identify (Promise Agree Distinguishes)

theorem encard_range_le {α β : Type} (f : α → β) :
    (Set.range f).encard ≤ ENat.card α := by
  rw [← Set.image_univ]
  exact (Set.encard_image_le f Set.univ).trans_eq (Set.encard_univ α)

theorem sector_card : Fintype.card Sector = 8 := by
  simp [Sector, Fintype.card_prod]

/-- Only the mixed coefficients vary. The two unit diagonal values stay fixed. -/
def table (b : Sector → ℚ) : Fan.Table where
  A _ _ := 0
  D _ _ := 1/2
  B i j first := b (i, j, first)

theorem table_promise (b : Sector → ℚ) : Promise (Fan.compile (table b)) := by
  refine ⟨Fan.compile_mem _, (consistency_iff_diagonal (Fan.compile_resolved _)).mpr ?_⟩
  rw [Fan.sampleFlux_compile]
  exact fun _ => rfl

/-- Choose just one representation of each input, even on a shared ray.
    Changing the mixed term of an unchosen sector preserves all observed values. -/
theorem ambiguity_of_lt_eight {S : Set (ℝ × ℝ)} (hS : S.encard < 8) :
    ∃ a b : Flux, Promise a ∧ Promise b ∧ Agree S a b ∧
      ¬ ∀ p q : ℝ, eval p q a = eval p q b := by
  choose i j first x y h using fun z : S => Fan.cover z.val.1 z.val.2
  let sector : S → Sector := fun z => (i z, j z, first z)
  have missed : ¬ Function.Surjective sector := by
    intro onto
    have le := encard_range_le sector
    rw [onto.range_eq, Set.encard_univ, ENat.card_eq_coe_fintype_card, sector_card] at le
    exact hS.not_ge (by simpa only [Nat.cast_ofNat] using le)
  obtain ⟨s, hs⟩ := not_forall.mp missed
  let a := table (fun _ => 0)
  let b := table (fun t => if t = s then 1 else 0)
  refine ⟨Fan.compile a, Fan.compile b, table_promise _, table_promise _, ?_, ?_⟩
  · intro p q hpq
    let z : S := ⟨(p, q), hpq⟩
    obtain ⟨hx, hy, hp, hq⟩ := h z
    have ne : sector z ≠ s := fun e => hs ⟨z, e⟩
    have same : a.B (i z) (j z) (first z) = b.B (i z) (j z) (first z) :=
      (if_neg ne).symm
    change eval z.val.1 z.val.2 _ = eval z.val.1 z.val.2 _
    rw [← hp, ← hq, Fan.eval_compile a _ _ _ hx hy, Fan.eval_compile b _ _ _ hx hy, same]
    rfl
  · intro he
    have eq : a = b := (Fan.eval_compile_iff a b).mp he
    have coeff := congrArg (fun t : Fan.Table => t.B s.1 s.2.1 s.2.2) eq
    simp [a, b, table] at coeff

theorem eight_le_encard {S : Set (ℝ × ℝ)} (h : Distinguishes S) : 8 ≤ S.encard := by
  by_contra! lt
  obtain ⟨a, b, ha, hb, agree, ne⟩ := ambiguity_of_lt_eight lt
  exact ne (h a b ha hb agree)

#print axioms encard_range_le
#print axioms sector_card
#print axioms table_promise
#print axioms ambiguity_of_lt_eight
#print axioms eight_le_encard

end NumSpec.RealProbes
