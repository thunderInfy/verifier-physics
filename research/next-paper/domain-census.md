# Domain census: do the other "Lean, whole statement" theorems cover the claim's whole domain?

2026-12-13. Read-only census, no Lean run. It covers every claim kind that `research/next-paper/grades.py` grades
"Lean, whole statement" in MAIN_STORE (`papers/scheme-claims/lean_measured_key_60c39062c670.json`) or PAPER_STORE
(`papers/scheme-claims/lean_measured_b2cafbe.json`, the pin), except `positive_under_cfl` and `tvd_under_cfl`,
which were done before (they assume `0 < lam` where the claimed range contains nu = 0).

Labels: **[code]** read from code; **[computed]** checked by exact computation (Fraction / the package's own `poly`
evaluation, see "Method"); **[unclear]** not settled by anything written down.

## Bottom line

- Seven kinds are in scope: `conservative`, `consistent`, `del_equations`, `discrete_momentum_conserved`,
  `tvd_monotone_class`, `update_conserves`, `update_conserves_order_p`. They account for 101 VERIFIED verdicts in
  MAIN and 80 in PIN.
- **Five kinds match exactly** [code]: `tvd_monotone_class` and the four variational/update kinds. Their statement
  writers copy the spec's own conditions or `domain` atoms into the Lean statement verbatim and add no hypothesis
  of their own. The variational loader adds `h > 0`, but the format defines that as part of every spec's domain.
  Affected verdicts: 0.
- **`conservative` and `consistent`** quantify over the claim's states, grids, parameters and state domain
  exactly [code]. The one difference is `lam`. Each statement starts `∀ lam, 0 < lam →`, but neither the claim
  registry nor any spec states a range for lam. The conservation check prints the side condition
  "lam = dt/dx != 0", and the identity both checks establish holds for every lam ≠ 0 [code, computed].
  - If the claim's lam is dt/dx with dt, dx > 0, the domain is lam > 0 and both kinds **match**. That is how
    `checks.py:3` defines lam. On that reading, 0 verdicts are affected.
  - Measured against the printed side condition "lam != 0", the statements are **narrower by lam < 0**. That
    region is not a time step, and the claim is true there anyway [computed].
  - lam = 0 is not claimed anywhere. The conservation verdict's own side condition excludes it. Where a spec
    divides by lam (7 conservative, 5 consistent units), its formula is undefined there.
  - Which reading is the claim is **[unclear]**, because nothing states it. Verdicts exposed if the wider reading
    were taken: MAIN 38 conservative + 13 consistent = 51; PIN 30 + 13 = 43. For the other consistent verdicts
    (MAIN 22, PIN 13) the numerical flux does not contain lam. There `∀ lam, 0 < lam → P` is equivalent to P, so
    the statement is the claim for every lam [code].
- Nothing here is like the positivity gap. There the spec itself claims a closed range containing nu = 0 and the
  statement leaves that endpoint out. No in-scope spec states a lam range that the statement narrows.

## Table

MAIN = MAIN_STORE, PIN = PAPER_STORE. "Affected" = VERIFIED verdicts whose Lean statement is narrower than the
claim's domain as stated. Where a second number is given, it is the count under the wider reading of lam (any
lam ≠ 0), which no spec or registry entry states.

| kind | writer (file:line) | Lean hypotheses | claim's domain (source) | verdict on domain | VERIFIED (MAIN, PIN) | affected (MAIN, PIN) |
|---|---|---|---|---|---|---|
| `conservative`, scalar | `physverify/schemes/lean_cert.py:142` (`conservation_statement`), head `:122`, layout `:104` | `∀ lam, 0 < lam →` then `Scheme.Conserves (fun q => True) g`, i.e. `∀ n, ∀ u : Fin (n+1) → ℝ` (every periodic grid of size ≥ 1, every real state; `lean/PhysVerify/Scheme.lean:47`). Spec numbers (e.g. a = 1) are substituted, so there are no free parameters. Strict `0 < lam`. | `physverify/claimkinds.py:51-54`: "every periodic grid of any size and every state in the domain"; no lam range in the registry or the specs. Checker side condition "lam = dt/dx != 0" (`physverify/schemes/checks.py:263`, `:274`); lam = dt/dx (`checks.py:3`). | grids, states: **match** [code]. lam: **match** if lam = dt/dx > 0; **narrower by lam < 0** against the printed "lam != 0" [code]. The claim holds at lam < 0 [computed, lam = -1/3 and -1/2]. lam = 0 is excluded by the side condition; 5 of these specs divide by lam (undefined there as written); for the others the sum is 0 at lam = 0 too [computed]. | 35, 27 | 0, 0 (35, 27 under the wider reading) |
| `conservative`, systems (shallow water: `schemes/systems/{shallow-water-lax-friedrichs, shallow-water-rusanov, broken-shallow-water-elliptic}.json`) | same | `∀ (lam g : ℝ), 0 < lam → 0 < g →` then `Conserves (fun q : Fin 2 → ℝ => 0 < q 0) g`: depth h > 0 in every cell. | Spec `pde.parameters: {g: positive}`, `pde.domain: {h: positive}` (read by `physverify/schemes/systems.py:75`); checker side conditions "lam = dt/dx != 0" + "on the stated domain g > 0, h > 0, in every cell" (`systems.py:219`, `:81-83`). | g, h, grids: **match** (both strict, as the spec states) [code]. lam: as in the scalar row. 2 of 3 divide by lam. | 3, 3 | 0, 0 (3, 3) |
| `consistent`, flux without lam | `lean_cert.py:151` (`consistency_statement`) | `∀ lam, 0 < lam → ∀ q, D q → F(q,…,q) = f(q)`, D = True (scalar) or `0 < q 0` (the system), `0 < g` for the system. lam does not occur in the body, so the lam hypothesis is vacuous. Square roots get a separate `_sqrt` theorem (`:134`), which makes the statement stronger. | `claimkinds.py:47-50`: "for all states u: F(u, ..., u) = f(u), as an identity"; system: the stated domain (`systems.py:297-298`). | **match**, for every lam [code]. | 22, 13 (21 + 1 system; PIN 12 + 1) | 0, 0 |
| `consistent`, flux with lam | same | as above, and the body mentions lam (LF-type `-(uR-uL)/(2 lam)`, LW/limiter-type `lam·(…)`). | as above; the consistency check prints no lam condition (`checks.py:310-337`, `systems.py:298`). | **match** if lam = dt/dx > 0; otherwise **narrower by lam < 0** (true there: residual 0 [computed, lam = -1/3, -1/2]) and, for the 8 fluxes that do not divide by lam, by lam = 0 (true there too [computed]). 5 divide by lam (advection LF, broken LF wide-cfl, Burgers LF, shallow-water LF, the elliptic one): undefined at lam = 0. [unclear] which reading is meant. | 13, 13 (11 scalar + 2 systems) | 0, 0 (13, 13) |
| `tvd_monotone_class` | `lean_cert.py:394` (`class_statement`), conditions `:376` (`class_layout`), forms `:366` | `∀` every condition variable and `lam, a_lo, a_hi, b_lo, b_hi : ℝ`, each spec condition as stated (non-strict stays non-strict: `0 ≤ v_lam`), then `∀ N [NeZero N] (F : ℝ → ℝ → ℝ), FluxBounds F … → ∀ u : ZMod N → ℝ, TV (consStep F lam u) ≤ TV u`. No other hypothesis; the class theorem's four inequalities must be derived in the proof. | `claimkinds.py:201-208`: "for every (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions, every F with those bounds and every periodic state"; the specs' conditions include `lam >= 0` (`benchmark/classes/monotone-flux-class.json:4-5`, `benchmark/outside_v3/specs/three-point-monotone-flux-class.json:8-13`). `FluxBounds` (`lean/PhysVerify/Harten.lean:311`) is the difference-quotient bound written without division (equivalent for a ≠ a', trivial for a = a'). | **match** [code]: lam = 0 is in both, as the specs state. Statement text printed for both condition sets (see Method). | 4, 0 (not in PIN) | 0, 0 |
| `del_equations` | `physverify/variational.py:237` (`statement`), D from `:220` (`lean_terms`), atoms from `:116` (`_parse_domain`) | `DELVerified n Ld D cs` (`lean/PhysVerify/Discrete.lean:186`): `(∃ env, D env) ∧ ∀ env : ℕ → ℝ, D env → StepOK ∧ PhysOK ∧ (DEL = 0 ↔ update)`. env covers levels 0, 1, 2, h and every parameter; D = the spec's `domain` atoms ∧ `h > 0`, strict as written. The dimension check, NoAccel, non-emptiness and no-junk conjuncts make it stronger, not narrower. | `claimkinds.py:374-377`: "for every triple (q_k, q_k+1, q_k+2) in D"; D = the spec's `domain` + `h > 0` "always added" (`variational.py:16-17`). Domains: oscillator-midpoint, oscillator-rectangle-rule `m > 0, k > 0`. | **match** [code]. | 2, 2 | 0, 0 |
| `discrete_momentum_conserved` | `variational.py:237` (same) | `∃ mus, … DMomentumVerified n Ld D J mus` (`Discrete.lean:300`): `∀ env, D env → … J(shifted) − J = Σ mus·DEL`; the meaning (`:322`) is over trajectories whose triples stay in D. | `claimkinds.py:378-383`: "every discrete trajectory q_0..q_N+1 in D solving the DEL". Domains: free-particle-2d `m > 0`; central-quartic-trapezoid `m, k, a > 0`; kepler-trapezoid `m > 0, GM > 0, x_j^2 + y_j^2 > 0` (j = 0, 1, 2); oscillator-midpoint `m, k > 0`. | **match** [code]. | 5, 5 | 0, 0 |
| `update_conserves` | update maps `variational.py:836` (`update_statement`), D `:823`; kernels `physverify/kernel.py:63` (same D via `update_terms`) | `UpdateVerified Phi D J` (`lean/PhysVerify/Update.lean:70`) / `KernelVerified prog D J` (`lean/PhysVerify/Kernel.lean:77`): `(∃ env, D env) ∧ ∀ env, D env → OK ∧ J(Φ env) = J env`; D = spec atoms ∧ `h > 0`. | `claimkinds.py:384-388`: "for all z in D"; format `variational.py:572` ("h > 0 added"). Domains: `k > 0` (central-quartic) or `w > 0` (oscillator). | **match** [code]. | 10, 10 | 0, 0 |
| `update_conserves_order_p` | `variational.py:836` / `kernel.py:63` | `UpdateOrderVerified` / `KernelOrderVerified` (`lean/PhysVerify/UpdateOrder.lean:194`, `:202`, via `OrderVerified` `:85`): `(∃ env, D env) ∧ ∀ env, D env → OK ∧ R junk-free ∧ J(Φ env) − J env = h^(p+1)·R`; also `Expr.isPoly R`. | `claimkinds.py:389-395`: "for all z in D: J(Φ(z)) - J(z) = h^{p+1} R(z, h) with R a polynomial". Domains as above. | **match** [code]. | 7, 7 | 0, 0 |
| **total** | | | | | **101, 80** | **0, 0** (51, 43 under the wider lam reading) |

Count check: `grades.py` lists the same per-kind VERIFIED counts. Its whole-statement total also includes
positive_under_cfl and tvd_under_cfl: MAIN 114 = 101 + 8 + 5, PIN 91 = 80 + 8 + 3 [computed].

## Gaps and suggested fixes

1. **lam < 0 for `conservative` (all) and `consistent` with lam in the flux.** This gap exists only against the
   wider reading. It is the only place where a written condition, the conservation check's "lam = dt/dx != 0", is
   wider than the Lean statement's `0 < lam`. The spec's formula is defined there and the claim is true there
   [computed]. Suggested fix: **a dated reading note**, not a statement change. It would say that for
   `conservative` and `consistent`, lam is dt/dx > 0 (`checks.py:3`), that the check's "lam != 0" is an
   algebraic side condition and not a claimed domain, and so that the `0 < lam` in the Lean statement is the
   claim's whole lam domain.
   - Changing the printed text in `checks.py` would also work, but `checks.py` is pinned by the R5
     preregistration, so the note is cheaper.
   - Extending the statement to `lam ≠ 0` is possible in principle: the proofs are algebraic identities. But
     `lean_cert._nonzero` (`lean_cert.py:91`) accepts a denominator only if it is a monomial in variables
     assumed > 0, so a `lam ≠ 0` binder would need a change there. Any change to the statement text moves the
     Lean key and needs a new measured run, which is not worth it for a region that is no time step.
2. **lam = 0.** No gap: no spec or registry entry claims dt = 0, and the conservation verdict excludes it. The note
   in item 1 could add one line on it. Where the spec divides by lam (7 conservative, 5 consistent units: the
   Lax-Friedrichs fluxes, `broken-burgers-scaled-flux`, both shallow-water LF units), the formula is undefined at
   lam = 0, as for the positivity specs. For the others both identities also hold at lam = 0 [computed].
3. **Variational `h > 0`.** No gap. The loader adds `h > 0` to every spec's domain (`variational.py:120-121`) and
   the format docs define it as part of D, so statement and claim agree. Note that this is an added hypothesis the
   spec files do not spell out. A future source claim at h < 0 (a backward step) would be narrowed silently. The
   fix, if ever needed: a spec key to opt out, or a test that no spec's `why` text mentions negative h.

## Notes (nothing to fix, recorded so nobody re-checks them)

- Stronger, not narrower [code]: the separate `_sqrt` theorems of conservation/consistency (square-root arguments
  ≥ 0 on the domain); for the variational kinds, `∃ env, D env` (never vacuous), the junk-freeness conjuncts
  (`StepOK`, `physOK`, `UpdateOK`), the dimension checks, `NoAccel` and `Expr.isPoly R`. Each would make Lean
  reject a statement that fails it. None restricts the quantified domain.
- `Conserves` covers periodic grids of every size n + 1 ≥ 1 [code]. That includes sizes 1-4, where a five-point
  stencil wraps onto itself. The claim says "any size", so it matches.
- Scalar specs' numeric parameters (e.g. `a = 1`) are substituted before the statement is written
  (`schemes.exact_numbers`), so statement and claim are for that one value. No `a < 0`-type gap can arise.
- PIN has no class units at all (no `benchmark/classes/...` or `.../monotone-flux-class.json` in
  `lean_measured_b2cafbe.json`), hence 0 `tvd_monotone_class` there [computed].
- The stores record verdict, guarantee and `lean_check` only, not the check's printed side conditions. So
  "lam = dt/dx != 0" is cited from the code that writes the check result, not from the store [code].

## Method

All by reading the cited code, plus scratch scripts in /tmp (not committed; they only import, as `grades.py` does):

- Unit lists per store and kind: the selection of `grades.report` (`sign_cover.level_rows`, `level`, `lifted`),
  keeping VERIFIED verdicts at "Lean, whole statement". Specs come from `sign_cover.unit_specs` and are read with
  `schemes.exact_numbers`, then `lean_cert.layout`.
- Per unit: whether lam occurs in the update (conservative) or numerical flux (consistent) that the statement
  writes, and whether that expression divides by lam (a `div` or negative `powi` whose denominator mentions lam,
  as `grades.lam_divides`).
- Exact evaluation at points outside `0 < lam`, all with Fraction values:
  - conservation: `checks.periodic_change` (sum_i (u_i^{n+1} - u_i^n) on a random periodic state of size 7) at
    lam = -1/3, -1/2 and, where nothing divides by lam, lam = 0;
  - consistency: `F(u,…,u) - f(u)` with `poly.evaluate` at the same lam values.
  - Every value was 0. This is a spot check, not a proof. The proof that the identities hold for every lam ≠ 0 is
    the checks' own normal-form residual 0, a Laurent-polynomial identity in lam [code].
  - Systems were not evaluated numerically; for them that rests on the same normal-form argument [code].
- Statement text: `lean_cert.conservation_statement`, `consistency_statement` and `class_statement` printed for
  sample units. Examples:
  `∀ (lam g : ℝ), 0 < lam → 0 < g → PhysVerify.Scheme.Conserves (fun q : Fin 2 → ℝ => 0 < q 0) (…)` and
  `∀ (v_L1 v_L2 v_lam v_a_lo v_a_hi v_b_lo v_b_hi : ℝ), 0 ≤ (v_a_lo) → … → 0 ≤ (v_lam) → … → ∀ (N : ℕ) [NeZero N] (F : ℝ → ℝ → ℝ), PhysVerify.Harten.FluxBounds F … → ∀ u : ZMod N → ℝ, PhysVerify.Harten.TV (…) ≤ PhysVerify.Harten.TV u`.
