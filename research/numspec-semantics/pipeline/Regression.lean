namespace NumSpec.Pipeline.Input

set_option maxRecDepth 4096

private def summary : Result → Option (ℚ × Option Bool)
  | .certified d v => some (d.radius, v)
  | _ => none

theorem submitted : summary (run bytes) = some (1/3, some false) := by
  rw [checked]
  decide +kernel

theorem stripped : summary (run (Decode.deleteProposal bytes)) = some (1/3, none) := by
  decide +kernel

-- Identify the computed tree only for the independent update comparison.
theorem compilation :
    (Decode.decode bytes).map (fun p => (p.1, p.2.compile)) = some (true, Paper.localFlux) := by
  rfl

private theorem recover {r : Result} {q : ℚ} {v : Option Bool}
    (h : summary r = some (q, v)) : ∃ d, r = .certified d v ∧ d.radius = q := by
  cases r <;> simp [summary] at h
  obtain ⟨rfl, rfl⟩ := h
  exact ⟨_, rfl, rfl⟩

theorem paper :
    ∃ t d, Spec bytes d (some false) true t ∧ t.compile = Paper.localFlux ∧
      d.radius = 1/3 ∧ run (Decode.deleteProposal bytes) = .certified d none ∧
      ¬ File.proposed t := by
  obtain ⟨d, hd, hr⟩ := recover submitted
  obtain ⟨flag, t, hs⟩ := sound hd
  have he := compilation
  rw [hs.decoded, Option.map_some, Option.some.injEq, Prod.mk.injEq] at he
  obtain ⟨rfl, hf⟩ := he
  refine ⟨t, d, hs, hf, hr, delete hd, ?_⟩
  obtain ⟨b, hb, hv⟩ := hs.verdict
  intro hp
  exact Bool.false_ne_true ((Option.some.inj hb).trans (hv.mpr hp))

theorem target_i : IndependentTargetFull.target_i := by
  obtain ⟨t, d, hs, hf, hr, _, _⟩ := paper
  intro c hc hle lam hl u w hu hw ho
  have bound : c ≤ (d.radius : ℝ) := by simpa [hr] using hle
  have hm := (hs.sharp c lam hc.le hl).mpr bound u w hu hw ho
  simpa only [File.update_eq, hf, Paper.update_eq] using hm

theorem target_ii : IndependentTargetFull.target_ii := by
  obtain ⟨t, d, hs, hf, hr, _, _⟩ := paper
  intro c _ hlt lam hl
  have above : (d.radius : ℝ) < c := by simpa [hr] using hlt
  obtain ⟨u, w, ho, hu, hw, h⟩ := hs.counterexample c above lam hl
  exact ⟨u, w, ho, hu, hw, by simpa only [File.update_eq, hf, Paper.update_eq] using h⟩

private def asymmetricBytes : List ℕ :=
  Decode.withoutProposal (Decode.extract bytes ++ "+(uL+abs(uL))*(uL-uR)/8".toList.map Char.toNat)

theorem asymmetric : summary (run asymmetricBytes) = some (4/15, none) := by decide +kernel

-- Exercise the inclusive comparison at the discovered endpoint.
private def endpointBytes : List ℕ :=
  let s := "(max(uL,uL-uL)^2+max(uL-uL-uR,uL-uL)^2+max(uL-max(uR,uL-uL),uL-uL)^2)/2"
  File.layout (s.toList.map Char.toNat)

theorem endpoint : summary (run endpointBytes) = some (1/2, some true) := by decide +kernel

private def testFile (s : String) : List ℕ := Decode.withoutProposal (s.toList.map Char.toNat)

theorem controls :
    run (testFile "abs(uL-uR-uR)^2/2") = .unsupported ∧
    run (testFile "uL*abs(uL)/2") = .inconsistent ∧
    run (testFile "uL+") = .malformed ∧
    run (bytes ++ [0]) = .malformed ∧
    summary (run (testFile "uL^2/2")) = some (0, none) := by decide +kernel

#print axioms submitted
#print axioms stripped
#print axioms compilation
#print axioms paper
#print axioms target_i
#print axioms target_ii
#print axioms asymmetric
#print axioms endpoint
#print axioms controls

end NumSpec.Pipeline.Input
