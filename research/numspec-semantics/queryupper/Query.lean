namespace NumSpec.QueryUpper

open Sectors (generators sign)
open Rays (Certificate)

abbrev Replies := Fin 14 → ℚ

/-- Four axes, two diagonals and eight sums of incident generators. -/
def position (k : Fin 14) : ℚ × ℚ :=
  (#v[(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1),
      (2, 1), (2, -1), (-2, 1), (-2, -1),
      (1, 2), (1, -2), (-1, 2), (-1, -2)] : Vector (ℚ × ℚ) 14)[k]

theorem position_injective : Function.Injective position := by
  have h : ∀ i j : Fin 14, position i = position j → i = j := by decide +kernel
  exact fun _ _ => h _ _

def Agrees (G : ℝ → ℝ → ℝ) (r : Replies) : Prop :=
  ∀ k, (r k : ℝ) = G (position k).1 (position k).2

private def axis (r : Replies) (first s : Bool) : ℚ :=
  r (if first then (if s then 0 else 1) else (if s then 2 else 3))

private def diagonal (r : Replies) (i j : Bool) : ℚ :=
  if i = j then 1/2 else r (if i then 4 else 5)

private def interior (i j first : Bool) : Fin 14 :=
  if first then
    if i then (if j then 6 else 7) else (if j then 8 else 9)
  else
    if i then (if j then 10 else 11) else (if j then 12 else 13)

/-- At weights (1,1) the value is A + B + D. Consistency supplies D at equal signs. -/
def table (r : Replies) : Fan.Table where
  A := axis r
  D := diagonal r
  B i j first := r (interior i j first) - axis r first (if first then i else j) - diagonal r i j

def flux (r : Replies) : Flux := Fan.compile (table r)

def discover (r : Replies) : Discover.BurgersResult := Discover.burgers (flux r)

private theorem interior_position : ∀ i j first : Bool,
    position (interior i j first) =
      ((generators i j first).1.1 + (generators i j first).1.2,
       (generators i j first).2.1 + (generators i j first).2.2) := by decide +kernel

variable {G : ℝ → ℝ → ℝ} {r : Replies} {d : Certificate}

/-- A semantic flux in the class has exact rational replies at the requested points. -/
theorem exists_replies (hG : Fan.ConeQuadratic G) : ∃ r, Agrees G r := by
  obtain ⟨t, ht⟩ := Fan.represent G hG
  refine ⟨fun k => eval (position k).1 (position k).2 (Fan.compile t), fun k => ?_⟩
  rw [← eval_cast, ht]

theorem recover {t : Fan.Table} (ht : ∀ p q : ℝ, eval p q (Fan.compile t) = G p q)
    (hc : ∀ x : ℝ, G x x = x ^ 2 / 2) (hr : Agrees G r) : table r = t := by
  let f := Fan.compile t
  have sample (k : Fin 14) : r k = eval (position k).1 (position k).2 f := by
    apply Rat.cast_injective (α := ℝ)
    rw [← eval_cast, show ∀ p q : ℝ, eval p q f = G p q from ht, hr k]
  have ha (a s : Bool) : axis r a s = (Fan.sampleFlux f).A a s := by
    unfold axis
    rw [sample]
    cases a <;> cases s <;> rfl
  have hd (i j : Bool) : diagonal r i j = eval (sign i) (sign j) f := by
    have h := (Fan.compile_resolved t).consistency_iff.mpr fun x => (ht x x).trans (hc x)
    cases i <;> cases j
    · exact h.2.symm
    · exact sample 5
    · exact sample 4
    · exact h.1.symm
  have he : table r = Fan.sampleFlux f := by
    refine Fan.Table.ext ha hd ?_
    intro i j first
    simp only [table, sample, interior_position, ha, hd]
    rfl
  exact he.trans (Fan.sampleFlux_compile t)

/-- The only information about values away from the queries comes from the promise. -/
theorem reconstruct (hG : Fan.ConeQuadratic G) (hc : ∀ x : ℝ, G x x = x ^ 2 / 2)
    (hr : Agrees G r) : ∀ p q : ℝ, eval p q (flux r) = G p q := by
  obtain ⟨t, ht⟩ := Fan.represent G hG
  rw [flux, recover ht hc hr]
  exact ht

/-- The two filled diagonals force consistency of the compiled flux for every input. -/
theorem accepts (r : Replies) : ∃ d, discover r = .accepted d := by
  have h := Fan.sampleFlux_compile (table r)
  have hdiag (s : Bool) : eval (sign s) (sign s) (flux r) = 1/2 := by
    change (Fan.sampleFlux (Fan.compile (table r))).D s s = 1/2
    rw [h]
    simp [table, diagonal]
  have resolved := Fan.compile_resolved (table r)
  exact Discover.accepts_iff.mpr
    ⟨resolved, resolved.consistency_iff.mp ⟨hdiag true, hdiag false⟩⟩

theorem certificate (h : discover r = .accepted d) :
    0 ≤ d.radius ∧ d.radius ≤ 1 ∧ Join.TernaryCert d ∧ Center.certify (flux r) d = true := by
  obtain ⟨_, le, spec⟩ := Discover.burgers_spec (f := flux r) h
  exact ⟨spec.nonneg, le, spec.ternary, spec.certified⟩

/-- End-to-end recovery and checker acceptance under the semantic promise. -/
theorem spec (hG : Fan.ConeQuadratic G) (hc : ∀ x : ℝ, G x x = x ^ 2 / 2)
    (hr : Agrees G r) :
    (∀ p q : ℝ, eval p q (flux r) = G p q) ∧
    ∃ d, discover r = .accepted d ∧ 0 ≤ d.radius ∧ d.radius ≤ 1 ∧
      Join.TernaryCert d ∧ Center.certify (flux r) d = true := by
  obtain ⟨d, h⟩ := accepts r
  exact ⟨reconstruct hG hc hr, d, h, certificate h⟩

noncomputable def update (G : ℝ → ℝ → ℝ) (lam : ℝ) (u : Triple ℝ) : ℝ :=
  let (a, b, d) := u
  b - lam * (G b d - G a b)

theorem update_eq (hG : Fan.ConeQuadratic G) (hc : ∀ x : ℝ, G x x = x ^ 2 / 2)
    (hr : Agrees G r) (lam : ℝ) (u : Triple ℝ) :
    H (flux r) lam u = update G lam u := by
  rcases u with ⟨a, b, e⟩
  simp only [H, update, reconstruct hG hc hr]

theorem step_iff (hG : Fan.ConeQuadratic G) (hc : ∀ x : ℝ, G x x = x ^ 2 / 2)
    (hr : Agrees G r) (h : discover r = .accepted d)
    {c lam : ℝ} (hn : 0 ≤ c) (hl : 0 < lam) :
    (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      update G lam u ≤ update G lam v) ↔ c ≤ (d.radius : ℝ) := by
  simpa only [update_eq hG hc hr] using Center.step_iff (certificate h).2.2.2 hn hl

theorem counterexample (hG : Fan.ConeQuadratic G) (hc : ∀ x : ℝ, G x x = x ^ 2 / 2)
    (hr : Agrees G r) (h : discover r = .accepted d)
    (c : ℝ) (gt : (d.radius : ℝ) < c) (lam : ℝ) (hl : 0 < lam) :
    ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
      update G lam v < update G lam u := by
  simpa only [update_eq hG hc hr] using (Center.sharp (certificate h).2.2.2).2 c gt lam hl

#print axioms position_injective
#print axioms exists_replies
#print axioms recover
#print axioms reconstruct
#print axioms accepts
#print axioms certificate
#print axioms spec
#print axioms update_eq
#print axioms step_iff
#print axioms counterexample

end NumSpec.QueryUpper
