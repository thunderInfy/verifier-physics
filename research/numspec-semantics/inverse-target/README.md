# Inverse Burgers CFL theorem

[Bridge.lean](Bridge.lean) proves `IndependentInverse.inverseCFL : IndependentInverse.InverseCFL`
against the unchanged [Target.lean](Target.lean). The optimization ranges over all real
two-point fluxes. In the same namespace the three components are

| Theorem | Supplied proposition | Existing result used |
| --- | --- | --- |
| `feasibilityEquivalence` | `FeasibilityEquivalence` | `Joint.exists_iff` at the observed scale |
| `attainedOptimalValue` | `AttainedOptimalValue` | `Joint.radius_isGreatest` over matching fluxes |
| `simultaneousAttainment` | `SimultaneousAttainment` | `Joint.simultaneous` at the optimum, using feasibility at scale one |

`isConsistent_iff`, `update_eq` and `inBox_iff` align consistency, the flux difference
and the closed intervals with the scaled absolute-value bounds. For every real
`c`, `supportsCFL_iff` gives `SupportsCFL F c ↔ 0 < c ∧ NumSpec.Rigidity.UnderCFL F c`.
`fitsObservations_iff`, `attainable_iff` and `jointBounds_iff` translate the values,
the existential claim (retaining positivity) and the inequalities.

`flux_piecewiseQuadratic` gives a `Fin 6` selector and real coefficients for
`Joint.flux`. It splits each same-sign quadrant at the diagonal and uses one
formula per mixed-sign quadrant. The supplied predicate allows any finite
selector with polynomials of total degree at most two.

## Statement provenance and scope

A separate Codex CLI 0.177.3 session (model `gpt-6.3-astra`, high reasoning effort)
received only [claim.tex](claim.tex) as mathematical input. It was asked to write
propositions without proofs or Lean runs. The four recorded actions targeted
no paths outside its working directory and used no network.

Task excerpt from the prompt (full brief SHA-256
`9e465d19b9aecd0e8b0bccb6ed2cdee15dbd956ddedd0cc9e569826504e50002`)

> Read only claim.tex, an excerpt from a mathematical manuscript. Write one standalone Lean 4 file Target.lean formalizing the general theorem as you understand it. Define the notions in the excerpt yourself with elementary real arithmetic, functions and quantifiers. Express the claims as Prop definitions in namespace IndependentInverse so a later reader can prove them. Include the feasibility equivalence, the attained optimal value, and simultaneous attainment. The opening numerical illustration does not need a separate statement. If any wording is ambiguous or you omit any mathematical content, say exactly what in a short Lean comment. Do not attempt proofs, use placeholders, add axioms or assume regularity not supported by the text. Start with import Mathlib and keep names self-contained.

This tests correspondence with one independent reading of our own draft. It
establishes neither independent discovery nor priority. Readers still judge the
translation from prose. The opening numerical illustration and the agreement
on axes and diagonals are outside this target. The provenance relies on the
session record. The formal check relies on the pinned Lean kernel, prebuilt
libraries and the replay procedure.

## Offline replay

From the repository root with prebuilt dependencies, run

```sh
python3 research/numspec-semantics/inverse-target/replay.py
```

With `LEAN_PATH` unset the script uses `lean/.lake/packages/*/.lake/build/lib/lean`.
Alternatively set `LEAN_PATH` to an absolute, path-separated list of prebuilt
library directories for the pinned toolchain. The script checks both supplied
SHA-256 hashes and places the Checker imports before the complete target,
including `import Mathlib`. It then appends the Checker body, Rigidity, Sharp,
Joint and Bridge once each. It runs `lean -j1 -DwarningAsError=true --stdin`
in `lean/` and requires exactly one axiom report per named result (47 inherited,
12 new). Only `propext`, `Classical.choice` and `Quot.sound` are allowed.
