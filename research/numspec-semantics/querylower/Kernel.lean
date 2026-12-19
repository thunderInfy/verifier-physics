namespace NumSpec.QueryLower

open Fan (Table compile)

/-- Independent axis, diagonal and mixed coefficients with pointwise operations. -/
abbrev Coordinates :=
  (Bool → Bool → ℚ) × (Bool → Bool → ℚ) × (Bool → Bool → Bool → ℚ)

def table (v : Coordinates) : Table := ⟨v.1, v.2.1, v.2.2⟩

theorem dimension : Module.finrank ℚ Coordinates = 16 := by
  simp [Coordinates, Module.finrank_pi_fintype]

private theorem cast_inj {a b : ℚ} (h : (a : ℝ) = (b : ℝ)) : a = b := by
  exact_mod_cast h

/-- Choose the cone and weights once for the point, independently of the table. -/
def observation (p q : ℚ) : Coordinates →ₗ[ℚ] ℚ where
  toFun v := eval p q (compile (table v))
  map_add' u v := by
    apply cast_inj
    rw [Rat.cast_add, ← eval_cast, ← eval_cast, ← eval_cast]
    obtain ⟨i, j, a, x, y, hx, hy, hp, hq⟩ := Fan.cover p q
    rw [← hp, ← hq]
    simp only [Fan.eval_compile _ i j a hx hy, table, Prod.fst_add, Prod.snd_add,
      Pi.add_apply, Rat.cast_add]
    ring
  map_smul' k v := by
    apply cast_inj
    change ((eval p q (compile (table (k • v))) : ℚ) : ℝ) =
      ((k * eval p q (compile (table v)) : ℚ) : ℝ)
    rw [Rat.cast_mul, ← eval_cast, ← eval_cast]
    obtain ⟨i, j, a, x, y, hx, hy, hp, hq⟩ := Fan.cover p q
    rw [← hp, ← hq]
    simp only [Fan.eval_compile _ i j a hx hy, table, Prod.smul_fst, Prod.smul_snd,
      Pi.smul_apply, smul_eq_mul, Rat.cast_mul]
    ring

/-- Append the two consistency constraints to the query transcript. -/
def constraints {n : ℕ} (S : Fin n → ℚ × ℚ) :
    Coordinates →ₗ[ℚ] (Fin n → ℚ) × ℚ × ℚ :=
  (LinearMap.pi fun i => observation (S i).1 (S i).2).prod
    ((observation 1 1).prod (observation (-1) (-1)))

theorem exists_kernel {n : ℕ} (hn : n < 14) (S : Fin n → ℚ × ℚ) :
    ∃ v : Coordinates, v ≠ 0 ∧ constraints S v = 0 := by
  by_contra! h
  have inj : Function.Injective (constraints S) := by
    intro u v he
    by_contra hne
    exact h (u - v) (sub_ne_zero.mpr hne) (by rw [map_sub, he, sub_self])
  have le := LinearMap.finrank_le_finrank_of_injective inj
  rw [dimension] at le
  simp at le
  omega

/-- A nonzero vector is visible at some rational input by exact reconstruction. -/
theorem exists_nonzero_sample {v : Coordinates} (hv : v ≠ 0) :
    ∃ p q : ℚ, eval p q (compile (table v)) ≠ 0 := by
  by_contra! h
  have he : Fan.sampleFlux (compile (table v)) = Fan.sampleFlux (compile (table 0)) := by
    unfold Fan.sampleFlux
    apply congrArg Fan.samples
    funext p q
    exact (h p q).trans (map_zero (observation p q)).symm
  rw [Fan.sampleFlux_compile, Fan.sampleFlux_compile] at he
  exact hv (congrArg (fun t : Table => (t.A, t.D, t.B)) he)

/-- A rational table invisible to all given queries and both diagonal probes. -/
theorem invisible_table {n : ℕ} (hn : n < 14) (S : Fin n → ℚ × ℚ) :
    ∃ t : Table, (∀ i, eval (S i).1 (S i).2 (compile t) = 0) ∧
      eval (1 : ℚ) 1 (compile t) = 0 ∧ eval (-1 : ℚ) (-1) (compile t) = 0 ∧
      ∃ p q : ℚ, eval p q (compile t) ≠ 0 := by
  obtain ⟨v, hv, he⟩ := exists_kernel hn S
  exact ⟨table v, fun i => congrFun (congrArg Prod.fst he) i,
    congrArg Prod.fst (congrArg Prod.snd he), congrArg Prod.snd (congrArg Prod.snd he),
    exists_nonzero_sample hv⟩

#print axioms dimension
#print axioms observation
#print axioms constraints
#print axioms exists_kernel
#print axioms exists_nonzero_sample
#print axioms invisible_table

end NumSpec.QueryLower
