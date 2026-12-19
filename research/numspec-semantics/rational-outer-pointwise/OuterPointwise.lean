namespace NumSpec.Edge

/-- At precision p only the left neighbor moves. -/
def outerPoint (p : ℕ) : Witness :=
  let pair := fun (a d b c r : ℚ) => (⟨r, (a,b,c), (d,b,c)⟩ : Witness)
  if p = 1 then pair (-1) (-1/2) 1 (1/2) (1/4)
  else if p = 2 then pair (-1) (-3/4) (3/2) (-2) (1/8)
  else if p ≤ 9 then
    let h : ℚ := 1/2^p
    let small := pair (-1+3*h) (-1+4*h) 1
    if p = 4 ∨ p = 5 then small (2*h) ((20-p)/64) else small (-6*h) (1/4)
  else
    let n := p/2
    let S : ℚ := (if p % 2 = 0 then 6 else 9) * 2^(n-3) - 1
    pair (-S) (1-S) S (if p = 11 then -1 else 3) (1/2^(n+2+p%2))

private def pointStates (p : ℕ) (t : Triple ℚ) : Bool :=
  decide (Prod.map (RN p) (Prod.map (RN p) (RN p)) t = t ∧
    CompactStates t ∧ ∀ q ∈ [t.1, t.2.1, t.2.2], q.den = 2^q.den.log2)

private def pointTest (p : ℕ) : Bool :=
  let w := outerPoint p
  let s : Claim := ⟨Paper.localFlux, 1/4⟩
  decide ((w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 ∧ w.lam.den = 2^w.lam.den.log2) ∧
    pointStates p w.u = true ∧ pointStates p w.v = true ∧
    RN p w.lam = w.lam ∧
    w.u.1 < w.v.1 ∧ w.u.2.1 = w.v.2.1 ∧ w.u.2.2 = w.v.2.2 ∧
    H s.flux w.lam w.u < H s.flux w.lam w.v ∧
    check s w = false ∧ checkRounded p s w = true)

-- Keep each kernel reduction local to one block of at most 32 precisions.
set_option maxHeartbeats 800000 in
private theorem pointRange {p : ℕ} (hp : 1 ≤ p) (cap : p ≤ 213) : pointTest p = true := by
  have block (i : ℕ) (hi : i ≤ 6) :
      (List.range' (1+32*i) (min 32 (213-32*i))).all pointTest = true := by
    have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 := by omega
    rcases cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  apply List.all_eq_true.mp (block ((p-1)/32) (by omega))
  exact List.mem_range'.mpr ⟨(p-1)%32, by omega, by omega⟩

/-- Compactness, exact inputs, strict order and both verdicts at the common bound. -/
theorem outerPoint_data {p : ℕ} (hp : 1 ≤ p) (cap : p ≤ 213) :
    let w := outerPoint p
    let s : Claim := ⟨Paper.localFlux, 1/4⟩
    CompactDyadicWitness w ∧ RN p w.lam = w.lam ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v ∧
      w.u.1 < w.v.1 ∧ w.u.2.1 = w.v.2.1 ∧ w.u.2.2 = w.v.2.2 ∧
      H s.flux w.lam w.u < H s.flux w.lam w.v ∧
      check s w = false ∧ checkRounded p s w = true := by
  have states {t : Triple ℚ} (h : pointStates p t = true) :
      CompactDyadicStates t ∧ Prod.map (RN p) (Prod.map (RN p) (RN p)) t = t := by
    unfold pointStates at h
    obtain ⟨fixed, size, den⟩ := of_decide_eq_true h
    exact ⟨⟨size, fun q hq => ⟨q.den.log2, den q hq⟩⟩, fixed⟩
  have test := pointRange hp cap
  unfold pointTest at test
  obtain ⟨⟨num, den, pow⟩, u, v, step, rest⟩ := of_decide_eq_true test
  exact ⟨⟨⟨num, den, _, pow⟩, (states u).1, (states v).1⟩, step, (states u).2, (states v).2, rest⟩

/-- Both boxes widen without changing the witness or either update. -/
theorem outerPoint_verdict {p : ℕ} (hp : 1 ≤ p) (cap : p ≤ 213) (c : ℚ) (lo : 1/4 ≤ c) :
    let w := outerPoint p
    let s : Claim := ⟨Paper.localFlux, c⟩
    check s w = false ∧ checkRounded p s w = true := by
  obtain ⟨_, _, _, _, _, _, _, up, _, hit⟩ := outerPoint_data hp cap
  rw [checkRounded, decide_eq_true_eq] at hit
  obtain ⟨pos, hu, hv, ord, drop⟩ := hit
  have widen {t : Triple ℚ} (box : inBox (outerPoint p).lam (1/4) t) :
      inBox (outerPoint p).lam c t :=
    ⟨box.1.trans lo, box.2.1.trans lo, box.2.2.trans lo⟩
  constructor
  · rw [check, decide_eq_false_iff_not]
    exact fun h => up.not_ge h.2.2.2.2.le
  · rw [checkRounded, decide_eq_true_eq]
    exact ⟨pos, widen hu, widen hv, ord, drop⟩

/-- On the true side of the CFL threshold the rounded hit is a false refutation. -/
theorem outerPoint_false_refutation {p : ℕ} (hp : 1 ≤ p) (cap : p ≤ 213)
    (c : ℚ) (lo : 1/4 ≤ c) (hi : c ≤ 1/3) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    s.holds ∧ check s (outerPoint p) = false ∧ checkRounded p s (outerPoint p) = true :=
  ⟨(local_holds_iff c).mpr hi, outerPoint_verdict hp cap c lo⟩

/-- Agreement at a single positive precision on all equal-center compact dyadic witnesses. -/
theorem compactDyadic_outer_pointwise_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ) (lo : 1/4 ≤ c) :
    (∀ w : Witness, CompactDyadicWitness w → w.u.2.1 = w.v.2.1 →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ p := by
  constructor
  · intro agree
    by_contra! low
    have cap : p ≤ 213 := by omega
    obtain ⟨fields, _, _, _, _, center, _⟩ := outerPoint_data hp cap
    obtain ⟨miss, hit⟩ := outerPoint_verdict hp cap c lo
    exact Bool.noConfusion (hit.symm.trans ((agree _ fields center).trans miss))
  · intro high w hw center
    exact (compactDyadic_outer_verdict (c := c) high hw.2.1 hw.2.2 center).1

/-- Dropping the center restriction preserves the necessary precision. -/
theorem compactDyadic_quarter_lower {p : ℕ} (hp : 1 ≤ p) (c : ℚ) (lo : 1/4 ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    214 ≤ p :=
  (compactDyadic_outer_pointwise_iff hp c lo).mp fun w hw _ => agree w hw

end NumSpec.Edge
