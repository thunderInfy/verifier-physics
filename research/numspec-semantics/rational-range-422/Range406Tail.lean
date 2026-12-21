namespace NumSpec.Edge

private def r406TailFits (x : ℚ) : Bool :=
  decide (x.den = 2^x.den.log2 ∧ x.num.natAbs < 2^421)

set_option exponentiation.threshold 421 in
private theorem r406TailFixed {p : ℕ} (hp : 421 ≤ p) {x : ℚ}
    (hx : r406TailFits x = true) : RN p x = x := by
  obtain ⟨hd, hn⟩ := of_decide_eq_true hx
  have bound := Nat.pow_le_pow_right (by decide : 0 < 2) hp
  have h := RN_fixed_scaled_int (by omega : 3 ≤ p) x.num x.den.log2 (hn.trans_le bound)
  rw [← Nat.cast_ofNat (n := 2), ← Nat.cast_pow, ← hd, Rat.num_div_den] at h
  exact h

-- Ten rounding inputs per interface, including the two scale factors.
private def r406TailFace (a b : ℚ) : Bool :=
  let s := a * a + b * b
  let d := max |a| |b| * (b - a)
  [1/4, a * a, b * b, s, 1/4 * s, 1/2, b - a, d, 1/2 * d, 1/4 * s - 1/2 * d].all r406TailFits

private theorem r406TailFaceExact {p : ℕ} (hp : 421 ≤ p) {a b : ℚ}
    (h : r406TailFace a b = true) :
    evalRounded p a b Paper.localFlux = eval a b Paper.localFlux := by
  simp only [r406TailFace, List.all_cons, List.all_nil, Bool.and_eq_true, and_true] at h
  obtain ⟨q, aa, bb, s, qs, half, diff, d, hd, out⟩ := h
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two,
    r406TailFixed hp q, r406TailFixed hp aa, r406TailFixed hp bb, r406TailFixed hp s,
    r406TailFixed hp qs, r406TailFixed hp half, r406TailFixed hp diff, r406TailFixed hp d,
    r406TailFixed hp hd, r406TailFixed hp out]

private def r406TailAudit (r : ℚ) (t : Triple ℚ) : Bool :=
  let (a, b, c) := t
  let d := eval b c Paper.localFlux - eval a b Paper.localFlux
  r406TailFace b c && r406TailFace a b && r406TailFits d &&
    r406TailFits (r * d) && r406TailFits (b - r * d)

private theorem r406TailExact {p : ℕ} (hp : 421 ≤ p) {r : ℚ} {t : Triple ℚ}
    (h : r406TailAudit r t = true) :
    HRounded p Paper.localFlux r t = H Paper.localFlux r t := by
  obtain ⟨a, b, c⟩ := t
  simp only [r406TailAudit, Bool.and_eq_true] at h
  obtain ⟨⟨⟨⟨right, left⟩, diff⟩, prod⟩, out⟩ := h
  simp only [HRounded, H, r406TailFaceExact hp right, r406TailFaceExact hp left,
    r406TailFixed hp diff, r406TailFixed hp prod, r406TailFixed hp out]

theorem spurious406_exact_tail {p : ℕ} (hp : 421 ≤ p) :
    let w := spurious406
    HRounded p Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.u ∧
    HRounded p Paper.localFlux w.lam w.v = H Paper.localFlux w.lam w.v := by
  exact ⟨r406TailExact hp (by decide +kernel), r406TailExact hp (by decide +kernel)⟩

theorem spurious406_tail {p : ℕ} (hp : 407 ≤ p) (c : ℚ) :
    checkRounded p ⟨Paper.localFlux,c⟩ spurious406 = false := by
  by_cases high : 421 ≤ p
  · obtain ⟨hu, hv⟩ := spurious406_exact_tail high
    simpa only [checkRounded, hu, hv, check] using (spurious406_verdicts c).1
  -- Ties at 407 and 408 also rule out a strict drop.
  have finite : ∀ q ∈ List.range' 407 14,
      HRounded q Paper.localFlux spurious406.lam spurious406.u ≤
      HRounded q Paper.localFlux spurious406.lam spurious406.v := by decide +kernel
  simp only [checkRounded, decide_eq_false_iff_not]
  exact fun h => (finite p (List.mem_range'_1.mpr ⟨hp, lt_of_not_ge high⟩)).not_gt h.2.2.2.2

theorem spurious406_least_cutoff {c : ℚ} (hc : spurious406Guard ≤ c) :
    IsLeast {p₀ : ℕ | 1 ≤ p₀ ∧ ∀ p : ℕ, p₀ ≤ p →
      checkRounded p ⟨Paper.localFlux,c⟩ spurious406 =
        check ⟨Paper.localFlux,c⟩ spurious406} 407 := by
  obtain ⟨miss, _, hit, _⟩ := spurious406_verdicts c
  refine ⟨⟨by decide, fun p hp => (spurious406_tail hp c).trans miss.symm⟩, ?_⟩
  intro p hp
  by_contra! low
  have agree := hp.2 406 (Nat.le_of_lt_succ low)
  exact Bool.noConfusion ((hit.mpr hc).symm.trans (agree.trans miss))

end NumSpec.Edge
