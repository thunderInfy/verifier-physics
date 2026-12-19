namespace NumSpec.Edge

/-- Only the left neighbor increases. The two centers coincide. -/
def compactOuter : Witness :=
  let q := 1 / (2 : ℚ)^106
  let S := 19 * (2 : ℚ)^102 - 1
  ⟨q/4, (-S, S, 1), (-S+1, S, 1)⟩

private theorem outer_integer_states :
    CompactDyadicStates compactOuter.u ∧ CompactDyadicStates compactOuter.v := by
  have states (t : Triple ℚ) (bounds : CompactStates t)
      (ints : ∀ a ∈ [t.1, t.2.1, t.2.2], a.den = 1) : CompactDyadicStates t :=
    ⟨bounds, fun a ha => ⟨0, ints a ha⟩⟩
  constructor <;> apply states <;> decide +kernel

theorem compactOuter_fields : CompactDyadicWitness compactOuter :=
  ⟨⟨by decide +kernel, by decide +kernel, 108, by decide +kernel⟩, outer_integer_states⟩

theorem compactOuter_inputs :
    let w := compactOuter
    let q := 1 / (2 : ℚ)^106
    let R := RN 213
    R w.lam = w.lam ∧ Prod.map R (Prod.map R R) w.u = w.u ∧
      Prod.map R (Prod.map R R) w.v = w.v ∧
      w.lam * w.u.2.1 = 19/64 - q/4 ∧ 0 < w.lam ∧
      inBox w.lam (19/64) w.u ∧ inBox w.lam (19/64) w.v ∧ ordered w.u w.v := by
  decide +kernel

/-- Both squares are exact. In the next binade the sum rounds down and the product up. -/
theorem compactOuter_ties :
    let w := compactOuter
    let S := w.u.2.1
    let a := w.v.1
    let R := RN 213
    let total := a*a + S*S
    let product := S*(S-a)
    S.num % 4 = 3 ∧ binaryExponent (S*S) = 212 ∧ binaryExponent (a*a) = 212 ∧
      R (S*S) = S*S ∧ R (a*a) = a*a ∧ R (S-a) = S-a ∧
      binaryExponent total = 213 ∧ binaryExponent product = 213 ∧
      R total = total-1 ∧ R product = product+1 ∧
      R (2*S*S) = 2*S*S := by
  decide +kernel

/-- The right flux is shared. Rounding the difference amplifies the left flux reversal. -/
theorem compactOuter_flux :
    let w := compactOuter
    let S := w.u.2.1
    let F := fun a => eval a S Paper.localFlux
    let G := fun a => evalRounded 213 a S Paper.localFlux
    let right := evalRounded 213 S w.u.2.2 Paper.localFlux
    let D := fun a => RN 213 (right - G a)
    let z := fun a => S - RN 213 (w.lam * D a)
    F w.v.1 - F w.u.1 = 1/4 ∧ G w.u.1 = F w.u.1 ∧
      G w.v.1 - G w.u.1 = -(1/2) ∧ D w.v.1 - D w.u.1 = 1 ∧
      z w.u.1 - z w.v.1 = w.lam ∧ RN 213 (z w.u.1) = z w.u.1 ∧
      RN 213 (z w.v.1) = z w.v.1 - w.lam := by
  decide +kernel

theorem compactOuter_gaps :
    let w := compactOuter
    let q := 1 / (2 : ℚ)^106
    let h := H Paper.localFlux w.lam
    let g := HRounded 213 Paper.localFlux w.lam
    h w.v - h w.u = q/16 ∧ 0 < q/16 ∧ g w.u - g w.v = q/2 ∧ 0 < q/2 := by
  decide +kernel

/-- One witness per precision works throughout the interval of true proposals. -/
theorem compactDyadic_false_refutation_213 (p : ℕ) (hp : 1 ≤ p) (cap : p ≤ 213) :
    ∃ w : Witness, CompactDyadicWitness w ∧ RN p w.lam = w.lam ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v ∧
      H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
      ∀ c : ℚ, 19/64 ≤ c → c ≤ 1/3 →
        let s : Claim := ⟨Paper.localFlux, c⟩
        check s w = false ∧ checkRounded p s w = true ∧ s.holds := by
  rcases cap.eq_or_lt with rfl | lt
  · obtain ⟨step, u, v, _, pos, hu, hv, ord⟩ := compactOuter_inputs
    obtain ⟨gap, up, drop, down⟩ := compactOuter_gaps
    rw [← gap] at up
    have inc := sub_pos.mp up
    refine ⟨compactOuter, compactOuter_fields, step, u, v, inc, ?_⟩
    intro c lo hi s
    have widen {t : Triple ℚ} (box : inBox compactOuter.lam (19/64) t) :
        inBox compactOuter.lam c t :=
      ⟨box.1.trans lo, box.2.1.trans lo, box.2.2.trans lo⟩
    refine ⟨?_, ?_, (local_holds_iff c).mpr hi⟩
    · rw [check, decide_eq_false_iff_not]
      exact fun h => inc.not_ge h.2.2.2.2.le
    · rw [checkRounded, decide_eq_true_eq]
      exact ⟨pos, widen hu, widen hv, ord, sub_pos.mp (drop.symm ▸ down)⟩
  · exact compactDyadic_false_refutation p hp (by omega)

/-- Uniform verdict agreement at any one bound in the interval requires at least 214 bits. -/
theorem compactDyadic_verdict_lower_214 {p : ℕ} (hp : 1 ≤ p)
    (c : ℚ) (lo : 19/64 ≤ c) (hi : c ≤ 1/3)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w) :
    214 ≤ p := by
  by_contra! low
  obtain ⟨w, fields, _, _, _, _, all⟩ := compactDyadic_false_refutation_213 p hp (by omega)
  obtain ⟨miss, hit, _⟩ := all c lo hi
  exact Bool.noConfusion (hit.symm.trans ((agree w fields).trans miss))

end NumSpec.Edge
