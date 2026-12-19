namespace NumSpec.QueryLower

open Language (Quadratic Resolved)

/-- Nonnegative scaling preserves the cone and multiplies both weights by s. -/
theorem homogeneous {g : Flux} (hg : Resolved g) {s : ℝ} (hs : 0 ≤ s) (p q : ℝ) :
    eval (s * p) (s * q) g = s ^ 2 * eval p q g := by
  obtain ⟨i, j, a, x, y, hx, hy, rfl, rfl⟩ := Fan.cover p q
  obtain ⟨d, hd⟩ := Fan.resolved_coneQuadratic hg i j a
  dsimp only at hd
  have scale (u : Rays.Line) : s * Rays.blend x y u = Rays.blend (s * x) (s * y) u := by
    simp only [Rays.blend, mul_add, mul_assoc]
  rw [scale, scale, hd _ _ (mul_nonneg hs hx) (mul_nonneg hs hy), hd x y hx hy]
  unfold Rays.form
  ring

/-- A single decrease in the incoming flux yields strict violations at every
    positive bound and step ratio. The two inputs share their last two states. -/
theorem violation {g : Flux} (hg : Resolved g) {a b z : ℝ} (hab : a < b)
    (hdrop : eval b z g < eval a z g) (c lam : ℝ) (hc : 0 < c) (hl : 0 < lam) :
    ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
      H g lam v < H g lam u := by
  let r := 1 + |a| + |b| + |z|
  have ha := abs_nonneg a
  have hb := abs_nonneg b
  have hz := abs_nonneg z
  have hr : 0 < r := by unfold r; linarith
  let s := c / (lam * r)
  have hs : 0 < s := div_pos hc (mul_pos hl hr)
  have bound (w : ℝ) (hw : |w| ≤ r) : lam * |s * w| ≤ c := by
    rw [abs_mul, abs_of_pos hs, ← mul_assoc]
    calc
      _ ≤ lam * s * r := mul_le_mul_of_nonneg_left hw (mul_pos hl hs).le
      _ = s * (lam * r) := by ring
      _ = c := div_mul_cancel₀ _ (mul_pos hl hr).ne'
  have center : lam * |s * z| ≤ c := bound z (by unfold r; linarith)
  have zero : lam * |(0 : ℝ)| ≤ c := by simpa using hc.le
  refine ⟨(s * a, s * z, 0), (s * b, s * z, 0),
    ⟨mul_le_mul_of_nonneg_left hab.le hs.le, le_rfl, le_rfl⟩,
    ⟨bound a (by unfold r; linarith), center, zero⟩,
    ⟨bound b (by unfold r; linarith), center, zero⟩, ?_⟩
  simp only [H, homogeneous hg hs.le]
  exact sub_lt_sub_left (mul_lt_mul_of_pos_left
    (sub_lt_sub_left (mul_lt_mul_of_pos_left hdrop (pow_pos hs 2)) _) hl) _

/-- Every transcript of fewer than fourteen rational values on the local flux
    is also realized by a consistent quadratic with strict violations at all
    positive CFL bounds, for every positive step ratio. -/
theorem indistinguishable {n : ℕ} (hn : n < 14) (S : Fin n → ℚ × ℚ) :
    ∃ g : Flux, Quadratic g ∧ (∀ x : ℝ, eval x x g = x ^ 2 / 2) ∧
      (∀ i, eval (S i).1 (S i).2 g = eval (S i).1 (S i).2 Paper.localFlux) ∧
      ∀ c : ℝ, 0 < c → ∀ lam : ℝ, 0 < lam →
        ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
          H g lam v < H g lam u := by
  have hf : Quadratic Paper.localFlux :=
    .sub (.scale (1/4) (.add (.square (.atom .L)) (.square (.atom .R))))
      (.scale (1/2) (.mul (.atom (.max (.abs .L) (.abs .R))) (.sub (.atom .R) (.atom .L))))
  obtain ⟨g, hg, hc, he, a, b, z, hab, hdrop⟩ :=
    reversal hn S hf (hf.resolved.consistency_iff.mp (by decide +kernel))
  exact ⟨g, hg, hc, he, fun c h lam hl => violation hg.resolved hab hdrop c lam h hl⟩

/-- Any transcript sufficient to certify a positive CFL on the promise class
    must contain at least fourteen queries. -/
theorem positive_transcript {n : ℕ} (S : Fin n → ℚ × ℚ)
    {f : Flux} (hf : Quadratic f) (hc : ∀ x : ℝ, eval x x f = x ^ 2 / 2)
    (certifies : ∀ g : Flux, Quadratic g → (∀ x : ℝ, eval x x g = x ^ 2 / 2) →
      (∀ i, eval (S i).1 (S i).2 g = eval (S i).1 (S i).2 f) →
      ∃ c : ℝ, 0 < c ∧ MonotoneUnderCFL g c) :
    14 ≤ n := by
  by_contra! hn
  obtain ⟨g, hg, hcons, he, a, b, z, hab, hdrop⟩ := reversal hn S hf hc
  obtain ⟨c, hpos, hmono⟩ := certifies g hg hcons he
  obtain ⟨u, v, huv, hu, hv, hlt⟩ := violation hg.resolved hab hdrop c 1 hpos zero_lt_one
  exact (not_lt_of_ge (hmono 1 zero_lt_one u v hu hv huv)) hlt

#print axioms homogeneous
#print axioms violation
#print axioms indistinguishable
#print axioms positive_transcript

end NumSpec.QueryLower
