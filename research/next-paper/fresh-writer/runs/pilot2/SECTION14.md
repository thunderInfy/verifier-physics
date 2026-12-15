# Pilot 2 (run s2): the team's inspection of the non-conservation LC-PROVED units (PREREG-S section 14)

Written 2026-12-15 by the second signer (reader B). Inputs: `runs/pilot2/writer/s2/statements.json`,
`runs/pilot2/writer/s2/equiv.json`, `harness/data/references.json`. Section 14 asks for this inspection beside the
LC-PROVED count; the label stays what Lean decided (section 7). Both units below are of the consistency kind and both
references are VERIFIED. This is a reading, not a proof; the proof is Lean's `os_prove` plus the `lc_*` obligations
recorded in `equiv.json`.

## w05: `schemes/ssp/advection-upwind-ssprk33.json #0` (claim `consistent`); LC-PROVED

- Fresh: `∀ u : ℝ, (fun (uL uR : ℝ) => (1 : ℝ) * uL) u u = (1 : ℝ) * u`
- Reference: `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((1 : ℝ) * (q 0)) = ((1 : ℝ) * (q 0))`

The reference body does not mention lam, so its binder and `0 < lam` are vacuous for this claim. Leaving them out
loses nothing, and the lam <= 0 caveat of section 7 does not arise. The fresh statement says what the reference says:
the upwind flux with a = 1 is consistent, F(u, u) = f(u) = u. It keeps the numerical flux as a function applied to
(u, u), and the reference is the same identity after beta reduction. The SSP-RK3 time stepping in the spec's name has
no role in a flux-consistency claim, on either side. **Inspection: faithful up to a vacuous lam binder.**

## w10: `schemes/burgers-roe-harten-fix.json #0` (claim `consistent`); LC-PROVED

- Fresh: `∀ u : ℝ, ((u ^ 2 + u ^ 2) / 4 - (Real.sqrt (((u + u) / 2) ^ 2) + ((((1 : ℝ) / 2) - Real.sqrt (((u + u) / 2) ^ 2) + Real.sqrt ((((1 : ℝ) / 2) - Real.sqrt (((u + u) / 2) ^ 2)) ^ 2)) / 2) ^ 2 / (2 * ((1 : ℝ) / 2))) * (u - u) / 2) = u ^ 2 / 2`
- Reference: the same term with `q 0` for `u` and explicit casts, under `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q →`.

Both write the Roe flux for Burgers with Harten's entropy fix at delta = 1/2: the wave-speed magnitude is
`|a| + (max(0, delta - |a|))^2 / (2 delta)`, which equals `(a^2 + delta^2) / (2 delta)` for |a| < delta and `|a|`
otherwise, written through `Real.sqrt (x ^ 2)` for `|x|` on both sides. The fresh text matches the reference term for
term. As in w05, lam does not occur in the reference body, so its binder is vacuous. **Inspection: faithful up to a
vacuous lam binder.**

Caveat (a property of the claim, not of the writer): the entropy-fix term is multiplied by `(u - u)`, so consistency
F(u, u) = u^2 / 2 holds whatever the fix is and never exercises it. A wrong fix would pass this claim too.

## Bearing on the two-rates line (section 13)

Of the four LC-PROVED units, two (w05, w10) are of this kind: the reference's lam binder is vacuous, and the
LC-PROVED label amounts to MATCH with that binder dropped. The other two (w06, w08) are conservation units, where lam
does occur in the body; section 14 does not ask for an inspection of those, and none was made here.

## sqrt watch (`OPEN.md` item 32)

Count of equation leaves where the fresh side prints `Real.sqrt` and the reference side does not: **0** by this
reading. The fresh text prints `Real.sqrt` only in w03 (2 occurrences, reference 2, at the same leaves; read MATCH)
and w10 (4, reference 4, same leaves; LC-PROVED). The reverse case (reference sqrt, fresh `max` / `min` / `|·|`) is
w01 (read MATCH), w04 (MATCH), w07 (MATCH) and w08 (LC-PROVED), so Lean decided 3 of those 4. w01 was routed by its
`|lam| ≤ 1` hypothesis leaf (`incA`, `incB` open), not by the slope: `eqA` was proved. The report's count must be
taken from the run records at report time. This file is a cross-check, not the source.
