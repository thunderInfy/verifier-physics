# Published claims, stage 1: preregistration

- Written 2026-12-12. Readings and predictions fixed at **2026-12-12T16:04:15Z** (`FROZEN_UTC` in build.py); the
  files were committed later the same day. No `physverify` check, of any kind, has been run on any spec here.
- Base: main at `e24e692b1b5a063b5cb8951faa8007595577266f` (checker code untouched by this stage).
- Files: [claims.json](claims.json) (machine-readable claims, readings, predictions), [CANDIDATES.md](CANDIDATES.md)
  (every sentence of the chosen sections, in or out, with the reason), [specs/](specs/) (34 spec files, all new;
  nothing under `schemes/` was touched), [build.py](build.py) (writes claims.json and specs/ from one data block;
  `--check` confirms the committed files are what it writes; `--table` prints the table of section 4),
  [SHA256SUMS](SHA256SUMS).
- Who: written by one automated session of the team (a language model). No specialist read the readings. The
  team reviews the readings before stage 2.

## 1. Selection rule

Fixed before collecting from the chosen sections:

1. **Sections.** Take whole sections of openly accessible sources. Every sentence of a chosen section is a
   candidate and goes into CANDIDATES.md.
2. **Rule (a), scope.** A sentence is in scope if it states a property of a specific numerical scheme or
   time-stepping method, or of a class of schemes or methods given by stated conditions, and some existing claim
   kind of the scheme layer (`physverify/claimkinds.py`, docs/claim-kinds.md) states that property: consistency,
   conservation, monotonicity, TVD, the maximum principle, positivity, linear (von Neumann) stability, entropy
   stability or entropy-solution selection, the SSP coefficient or SSP preservation, the class kinds. Not in scope:
   definitions, motivation, statements about the PDE, reports of what a computed experiment shows (accuracy,
   oscillations, error sizes), convergence theorems and rates, orders of accuracy of Runge-Kutta methods, identities
   between two forms of a scheme.
3. **Rule (b), formalisable.** It can be written as a spec without inventing anything beyond conventions the source
   states (its CFL condition, its flux formulas, its equation). Where the sentence leaves a choice open that a
   stated convention of the source fills (for instance the CFL condition (4.10) of the notes), the choice is
   written down; where two choices are defensible, both are readings. Where it is not, the sentence is out.
4. **No filtering on outcome.** Sentences we expect to be false, ambiguous or undecidable by the checker stay in.
   Sentences stating that a property fails ("not monotone") are in, with negated polarity.
5. **Claims and readings.** One in-scope sentence is one claim. A claim has one or more readings, each a (spec,
   claim kind) pair. Role `alternative`: two defensible readings of one sentence. Role `conjunct`: the sentence
   asserts every part. Role `instance`: the sentence is about every f or every scheme of a class and the spec fixes
   one member; a REFUTED on an instance refutes a universal sentence, a VERIFIED does not verify it (for an
   existential sentence, "may not converge", one instance confirms it).

**Section choice, disclosed.** We read more of the three sources than the chosen sections before fixing them (the
list is at the end of CANDIDATES.md), so the choice of sections was not blind. We chose: the notes' Section 4.4
(the section with the Rusanov sentence the stage brief names, chosen for that reason, and with it every other
sentence of the section); Gottlieb-Shu 1998, Sections 2 and 3 (the time-stepping statements); Tadmor 1984, Section
2 (the viscosity-class lemmas). Within them, every sentence was classified by rules (a) and (b), whatever we
expected. The brief asked for 8 to 12 claims; whole sections gave 22. We did not cut, because a cut after reading
would be a selection on content.

## 2. Sources

| Id | Source | Open copy | Sections |
|---|---|---|---|
| MFA | S. Mishra, U. S. Fjordholm, R. Abgrall, *Numerical methods for conservation laws and related equations*, lecture notes (University of Oslo course MAT4301, autumn 2023 copy) | https://www.uio.no/studier/emner/matnat/math/MAT4301/h23/numcl_notes.pdf ; PDF sha256 `c2614509e080a82f60194afe426425c52dd3e5911f1c27169c074cf238ded9d6`, read as page images; printed page = PDF page | Section 4.4, pp. 48-50. Conventions read from pp. 39-46 |
| GS98 | S. Gottlieb, C.-W. Shu, *Total variation diminishing Runge-Kutta schemes*, Math. Comp. 67 (1998) 73-85 | https://www.ams.org/journals/mcom/1998-67-221/S0025-5718-98-00913-2/S0025-5718-98-00913-2.pdf ; our fetcher got HTTP 403, so the text was read through the team's extraction tool (journal page numbers kept; formulas garbled, our transcription), extract sha256 `3983260aabf4fc740d89b74b2ce9e0920dfede2d7d9dd994e06f57244835e7e4` | Sections 2-3, pp. 75-79 |
| T84 | E. Tadmor, *Numerical viscosity and the entropy condition for conservative difference schemes*, Math. Comp. 43 (1984) 369-381 | https://math.umd.edu/~tadmor/pubs/files/Tadmor-II.MathComp1984.pdf ; scanned PDF sha256 `caf591358c56c1a44dd0406e4d415e81c6cd06d2e2174f07a7ce59aa58c3f34c`, read as page images | Section 2, pp. 370-372 |

The source copies are not committed (copyright); the URLs and hashes identify them. Quotes are verbatim up to
formula typesetting, which we write in plain text.

## 3. Conventions every reading uses

- **Prediction** = the verdict we expect the checker to print for the spec's named claim, the kind as stated, never
  its negation. **Source agrees if** = the verdict that would mean the checker agrees with the source: VERIFIED for
  an asserted property, REFUTED for a sentence saying the property fails (polarity `negated`). GS-03 ("non-TVD") is
  written as the positive claim "SSP coefficient = 0", so agreement there is VERIFIED.
- **Equation.** The notes state the Section 4.4 schemes for a general differentiable f and run every experiment of
  Chapter 4 on Burgers' equation; the monotonicity and entropy readings take Burgers, f = u^2/2, as the instance.
  Stability claims need a linear scheme (no claim kind states stability of a nonlinear one), so "unstable" is read
  on f = a u, a = 1, as the notes' "even for linear equations" invites.
- **CFL in the notes.** (4.10), p. 39: max_j |f'(U_j^n)| dt/dx <= 1/2. Footnote 1, p. 39: "In fact, we can use the
  less strict requirement max_j |f'(U_j^n)| dt/dx <= 1, but to keep some arguments simple, we stick to the strict
  version." Each monotonicity claim has two readings, c = 1/2 and c = 1. The maximum over all j in (4.10) and the
  checker's `monotone_cfl` (lam |f'(u)| <= c at each stencil state) agree for a three-point scheme: any values of a
  stencil are part of some grid data. (p. 51, outside the section, restates "(under a CFL condition like (4.10))".)
- **Fluxes for Burgers**, transcribed by us (build.py, `F`): central (4.37) (uL^2 + uR^2)/4; one-sided (4.38)
  uL^2/2; Roe (4.23) with (4.21), A = (uL + uR)/2: (uL^2 + uR^2)/4 - |uL + uR| (uR - uL)/4 (= f(uL) for A >= 0,
  f(uR) for A < 0); Lax-Friedrichs (4.30) (uL^2 + uR^2)/4 - (uR - uL)/(2 lam); Rusanov (4.32) (uL^2 + uR^2)/4 -
  max(|uL|, |uR|)(uR - uL)/2; Engquist-Osher (4.36) with omega = 0: max(uL, 0)^2/2 + min(uR, 0)^2/2; Godunov (4.15)
  in the form (4.16), omega = 0: max(max(uL, 0)^2/2, min(uR, 0)^2/2).
- **SSP coefficient.** `ssp_coefficient` is the radius of absolute monotonicity, the best c over all Shu-Osher forms
  of the method; Gottlieb-Shu's c of (1.9) is min alpha/beta of the printed form. Where the sentence says "c in
  (1.9)", a second reading uses `ssp_class_preserves` on the one-member class of the printed coefficients.

## 4. Claims, readings, predictions

The 22 claims (quotes, assumptions, every choice of every reading, the one-line reason for each prediction) are in
claims.json; the short form:

| Claim | Source, page | Sentence (short) | Kinds |
|---|---|---|---|
| MFA-01 | MFA p. 48 | central flux (4.37) "ends up being unconditionally unstable, even for linear equations" | von Neumann; stable for small CFL |
| MFA-02 | MFA p. 48 | one-sided flux (4.38), Burgers, data (4.18): "provides an incorrect approximation" | entropy-solution selection |
| MFA-03 | MFA p. 48 | "the Roe scheme (4.23) may not converge to the entropy solution in some cases" | entropy-solution selection |
| MFA-04 | MFA p. 48 | Theorem 4.5: conservative iff finite volume form | conservation class ("if" only) |
| MFA-05 | MFA p. 49 | "all the two-point numerical flux functions presented so far are consistent" | consistent (7 fluxes) |
| MFA-06 | MFA p. 49 | central (4.37) "consistent and conservative, but fails to be stable" | consistent, conservative, von Neumann |
| MFA-07 | MFA p. 49 | Roe (4.23) "consistent and conservative, but does not converge to the entropy solution" | consistent, conservative, entropy selection |
| MFA-08 | MFA p. 49 | "Conservation and consistency are shared by all the schemes discussed until now." | conservative (7 fluxes) |
| MFA-09 | MFA p. 50 | Lax-Friedrichs (4.30) monotone, (4.45) "follows from the CFL condition (4.10)" | monotone |
| MFA-10 | MFA p. 50 | "The Rusanov scheme (4.32) is monotone. The proof follows as above." | monotone |
| MFA-11 | MFA p. 50 | Engquist-Osher (4.33) monotone, (4.45) "a consequence of (4.10)" | monotone |
| MFA-12 | MFA p. 50 | Godunov (4.15) "has a Lipschitz continuous flux function and is monotone" | monotone |
| MFA-13 | MFA p. 50 | central, one-sided and Roe fluxes "are not monotone" | monotone (negated) |
| GS-01 | GS98 p. 76 | forward Euler + minmod MUSCL + Godunov flux, Burgers, TVD under dt <= dx/(2 max_j abs(u_j)) (2.3) | TVD |
| GS-02 | GS98 p. 76 | (2.4) is "The TVD second order Runge-Kutta method" | SSP coefficient > 0 |
| GS-03 | GS98 p. 76 | (2.5) "is however clearly non-TVD, since it has negative betas in both stages" | SSP coefficient = 0 |
| GS-04 | GS98 p. 77 | "the TVD Runge-Kutta method guarantees that each middle stage solution is also TVD" | SSP class (every stage) |
| GS-05 | GS98 p. 78 | Proposition 3.1: (3.2), "CFL coefficient c = 1 in (1.9)" | SSP coefficient; SSP class |
| GS-06 | GS98 p. 78 | Proposition 3.2: (3.3), "CFL coefficient c = 1 in (1.9)" | SSP coefficient; SSP class |
| T84-01 | T84 p. 371 | Lemma 2.1: lambda abs(Delta f / Delta v) <= Q <= 1 gives TV nonincreasing | TVD incremental form |
| T84-02 | T84 p. 371 | CIR scheme, Q = lambda abs(Delta f / Delta v), "may admit limit weak solutions violating the ... entropy condition" | entropy selection (negated) |
| T84-03 | T84 p. 372 | Lemma 2.2: ... <= Q <= 1/2 gives a maximum principle | max-principle incremental form |

All 48 readings (generated by `uv run python benchmark/published/build.py --table`):

| Reading | Source, page | Role | Kind | Spec | Predicted | Source agrees if | Predicted agreement |
|---|---|---|---|---|---|---|---|
| MFA-01.R1 | MFA p. 48 | alternative | `von_neumann_stable_under_cfl` | `mfa-central-linear.json` | REFUTED | REFUTED | yes |
| MFA-01.R2 | MFA p. 48 | alternative | `stable_for_small_cfl` | `mfa-central-linear.json` | REFUTED | REFUTED | yes |
| MFA-02.R1 | MFA p. 48 | alternative | `selects_entropy_solution` | `mfa-one-sided-burgers-entropy.json` | REFUTED | REFUTED | yes |
| MFA-03.R1 | MFA p. 48 | instance | `selects_entropy_solution` | `mfa-roe-burgers-entropy.json` | REFUTED | REFUTED | yes |
| MFA-04.R1 | MFA p. 48 | instance | `conservation_class` | `mfa-conservation-class.json` | VERIFIED | VERIFIED | yes |
| MFA-05.central | MFA p. 49 | conjunct | `consistent` | `mfa-central-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-05.one-sided | MFA p. 49 | conjunct | `consistent` | `mfa-one-sided-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-05.roe | MFA p. 49 | conjunct | `consistent` | `mfa-roe-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-05.lax-friedrichs | MFA p. 49 | conjunct | `consistent` | `mfa-lax-friedrichs-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-05.rusanov | MFA p. 49 | conjunct | `consistent` | `mfa-rusanov-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-05.engquist-osher | MFA p. 49 | conjunct | `consistent` | `mfa-engquist-osher-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-05.godunov | MFA p. 49 | conjunct | `consistent` | `mfa-godunov-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-06.c1 | MFA p. 49 | conjunct | `consistent` | `mfa-central-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-06.c2 | MFA p. 49 | conjunct | `conservative` | `mfa-central-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-06.c3 | MFA p. 49 | conjunct | `von_neumann_stable_under_cfl` | `mfa-central-linear.json` | REFUTED | REFUTED | yes |
| MFA-07.c1 | MFA p. 49 | conjunct | `consistent` | `mfa-roe-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-07.c2 | MFA p. 49 | conjunct | `conservative` | `mfa-roe-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-07.c3 | MFA p. 49 | conjunct | `selects_entropy_solution` | `mfa-roe-burgers-entropy.json` | REFUTED | REFUTED | yes |
| MFA-08.central | MFA p. 49 | conjunct | `conservative` | `mfa-central-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-08.one-sided | MFA p. 49 | conjunct | `conservative` | `mfa-one-sided-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-08.roe | MFA p. 49 | conjunct | `conservative` | `mfa-roe-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-08.lax-friedrichs | MFA p. 49 | conjunct | `conservative` | `mfa-lax-friedrichs-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-08.rusanov | MFA p. 49 | conjunct | `conservative` | `mfa-rusanov-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-08.engquist-osher | MFA p. 49 | conjunct | `conservative` | `mfa-engquist-osher-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-08.godunov | MFA p. 49 | conjunct | `conservative` | `mfa-godunov-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| MFA-09.R1 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-lax-friedrichs-burgers-monotone-1_2.json` | VERIFIED | VERIFIED | yes |
| MFA-09.R2 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-lax-friedrichs-burgers-monotone-1.json` | VERIFIED | VERIFIED | yes |
| MFA-10.R1 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-rusanov-burgers-monotone-1_2.json` | REFUTED | VERIFIED | **no** |
| MFA-10.R2 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-rusanov-burgers-monotone-1.json` | REFUTED | VERIFIED | **no** |
| MFA-10.R3 | MFA p. 50 | instance | `monotone_under_cfl` | `mfa-rusanov-linear-monotone-1_2.json` | VERIFIED | VERIFIED | yes |
| MFA-11.R1 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-engquist-osher-burgers-monotone-1_2.json` | VERIFIED | VERIFIED | yes |
| MFA-11.R2 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-engquist-osher-burgers-monotone-1.json` | VERIFIED | VERIFIED | yes |
| MFA-12.R1 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-godunov-burgers-monotone-1_2.json` | VERIFIED | VERIFIED | yes |
| MFA-12.R2 | MFA p. 50 | alternative | `monotone_under_cfl` | `mfa-godunov-burgers-monotone-1.json` | VERIFIED | VERIFIED | yes |
| MFA-13.central | MFA p. 50 | conjunct | `monotone_under_cfl` | `mfa-central-burgers-monotone-1_2.json` | REFUTED | REFUTED | yes |
| MFA-13.one-sided | MFA p. 50 | conjunct | `monotone_under_cfl` | `mfa-one-sided-burgers-monotone-1_2.json` | REFUTED | REFUTED | yes |
| MFA-13.roe | MFA p. 50 | conjunct | `monotone_under_cfl` | `mfa-roe-burgers-monotone-1_2.json` | REFUTED | REFUTED | yes |
| GS-01.R1 | GS98 p. 76 | alternative | `tvd_under_cfl` | `gs98-fe-muscl-minmod-godunov-burgers.json` | UNKNOWN | VERIFIED | undecided |
| GS-02.R1 | GS98 p. 76 | alternative | `ssp_coefficient` | `gs98-rk24-coefficient-positive.json` | VERIFIED | VERIFIED | yes |
| GS-03.R1 | GS98 p. 76 | alternative | `ssp_coefficient` | `gs98-rk25-coefficient.json` | VERIFIED | VERIFIED | yes |
| GS-04.R1 | GS98 p. 77 | alternative | `ssp_class_preserves` | `gs98-rk24-stages-class.json` | VERIFIED | VERIFIED | yes |
| GS-05.R1 | GS98 p. 78 | alternative | `ssp_coefficient` | `gs98-rk32-coefficient.json` | VERIFIED | VERIFIED | yes |
| GS-05.R2 | GS98 p. 78 | alternative | `ssp_class_preserves` | `gs98-rk32-class.json` | VERIFIED | VERIFIED | yes |
| GS-06.R1 | GS98 p. 78 | alternative | `ssp_coefficient` | `gs98-rk33-coefficient.json` | VERIFIED | VERIFIED | yes |
| GS-06.R2 | GS98 p. 78 | alternative | `ssp_class_preserves` | `gs98-rk33-class.json` | VERIFIED | VERIFIED | yes |
| T84-01.R1 | T84 p. 371 | alternative | `tvd_incremental_form` | `t84-tvd-viscosity-class.json` | VERIFIED | VERIFIED | yes |
| T84-02.R1 | T84 p. 371 | instance | `selects_entropy_solution` | `t84-cir-burgers-entropy.json` | REFUTED | REFUTED | yes |
| T84-03.R1 | T84 p. 372 | alternative | `max_principle_incremental_form` | `t84-max-principle-viscosity-class.json` | VERIFIED | VERIFIED | yes |

Predicted totals over 48 readings: VERIFIED 35, REFUTED 12, UNKNOWN 1. Predicted agreement with the source: 45
yes, 2 no (MFA-10.R1, R2), 1 undecided (GS-01.R1).

### 4.1 The predicted disagreement, and how we would read it

MFA-10 (Rusanov monotone). On Burgers at U_j-1 = -u, U_j = u, U_j+1 = -u, dH/dU_j = 1 - 3 lam u, negative once
lam u > 1/3, below both 1/2 ((4.10)) and 1 (footnote). The notes' proof, "as above", copies the Lax-Friedrichs
computation, where the viscosity coefficient dx/dt is a constant; in (4.32) it is max(|f'(a)|, |f'(b)|), whose
derivative enters dF/da. The sentence is for every differentiable f, so the Burgers instance refutes it as written;
the most plausible intent is the sentence as written, with the CFL (4.10). If the checker prints REFUTED we will
report it as a disagreement between the checker and the source in which we think the source is wrong (an
incomplete proof), not as a checker error; the witness must be checked by hand before it is reported. R3
(linear f, where Rusanov is upwind) is predicted VERIFIED and does not verify the sentence. The workshop paper's
"monotone for CFL <= 1" is R2's bound.

### 4.2 Risks of UNKNOWN that are not predictions

We predict the mathematics plus the checker's documented scope. Places where the checker may answer UNKNOWN
although we predict a decision (each would be reported as "undecided", not as a disagreement): Godunov and
Engquist-Osher monotonicity (nested max/min of squares; docs list `monotonicity` as exact for f' affine, through
`abs` cells); the entropy-selection refutations (they rest on a steady non-entropy step found by a search; the
stationary expansion shock -1 | 1 should be in it); the one-member SSP classes (linear programs over equality
conditions); (2.5) written in Shu-Osher form with negative beta (if the method parser rejects it, the spec is
`MALFORMED` and the reading undecided). GS-01 is predicted UNKNOWN: the TVD checks are for f = a u, and its
`tvd_cfl` range for Burgers is our transcription of lam max|u| <= 1/2, a key the docs define for f = a u only.

### 4.3 What counts as a mismatch

For each reading, a mismatch between source and checker is a decided checker verdict (VERIFIED or REFUTED) other
than "source agrees if". A mismatch between our prediction and the checker is any other verdict than "predicted"
(UNKNOWN included). Every mismatch is classified after the run, with the evidence, as one of: the source is wrong
(the checker's witness or certificate, checked by hand, shows it); our reading is wrong (we name the choice of
section 3 or of claims.json that caused it); the checker is wrong (a fault, reported in docs/FAULTS.md style); or
undecided. A refuted reading is not by itself an error in the source; claims.json says per claim which reading the
source most plausibly intends (`intended`), and only that reading can count against the source.

## 5. Stage 2: the exact command

From the repository root, at the commit stage 2 starts from (record it):

```
sha256sum -c benchmark/published/SHA256SUMS
uv run python benchmark/published/build.py --check
uv run python -m physverify.schemes $(ls benchmark/published/specs/*.json | LC_ALL=C sort) --json > /tmp/published-stage2.jsonl; echo "exit $?"
```

The first two lines must pass (files byte-identical to this freeze); otherwise stop. The third runs the checker on
every spec in one call, without `--lean` (a Lean replay, if run afterwards, may change labels, never the verdict
words that are scored). The exit code is 1 when any named claim is REFUTED, which we expect (12 predicted REFUTED).
Stage 2 commits the output under `benchmark/published/run/` with the checker commit and maps each reading of
claims.json to the verdict of its kind in its spec's report.

## 6. Reporting rule

- Every claim and every reading of claims.json is reported with its verdict, UNKNOWN and MALFORMED included, and
  every OUT sentence of CANDIDATES.md is counted as out of scope (the scope result: 22 in, 49 out, by rule (a) 39
  and (b) 10). Nothing is dropped after the run.
- No spec, reading, prediction or source verdict is edited after the run. A spec found wrong after the run gets a
  new, separately labelled post-hoc reading next to the frozen one; both are reported, the frozen one scored.
- Reported per reading: original sentence, assumptions, the reading's choices, predicted verdict, checker verdict and
  label, the evidence line (witness or certificate), agreement with the source and with the prediction. Reported
  per claim: whether the intended reading agrees with the source.
- Counts are given over readings and over claims, separately for the three sources; conjuncts are not pooled with
  alternatives.

## 7. What was run in stage 1

- `uv run python benchmark/published/build.py` (writes the files) and `--check` (prints `ok`).
- A parse-only check (`/tmp/w1300/parse_check.py`, not committed): `json.loads` of every spec, `physverify.expr.parse`
  on every `pde.flux` and `scheme.numerical_flux` string (48 strings), and a lookup of every named claim in
  `physverify.claimkinds.KINDS`. It evaluates no claim and runs no check. All 34 specs passed.
- No `python -m physverify.schemes`, no `check()`, no Lean.

## 8. sha256

claims.json `83d54a9f0dea0e5dd64818c4b22f3c8bbf3ab8abeca9e30785041cee42a0be3b`; build.py
`b53d438e6fb60caf4f258b38e53da4cdc7938d07e56dd4b25e3763cee26e831a`; CANDIDATES.md
`cf6f3067b3d0a8a691e35ccbf18b28547d81261ce895e976a18c226ad618a046`. Specs:

| Spec | sha256 |
|---|---|
| gs98-fe-muscl-minmod-godunov-burgers.json | `9d4c2c594e7cc18f38b994b3d88c4fd8820274408cdce082422731222fc12b4e` |
| gs98-rk24-coefficient-positive.json | `028eb63c41e3463765f247e078636d950719e45d7fbe49468034113fe9557f9e` |
| gs98-rk24-stages-class.json | `ee99ef2b601c3a15ed76b4e4870dbf0f32570ff14708e6128cf9f873b2e72a0d` |
| gs98-rk25-coefficient.json | `7654c2f39674aa6db640b1522e202cd3a442270d4705086f6751ad178ebd8aa3` |
| gs98-rk32-class.json | `1197909351d7b9d7c65f3b0c76cdd3ab470c4dae81ccf105d1c45d95b2cda9ef` |
| gs98-rk32-coefficient.json | `a96bfa92946fb6cfca9ce151be7230f7e3253fbbe9b07d55a7343c231b5a028d` |
| gs98-rk33-class.json | `87eecf889f59f6d8f79210cb33d367841ac4521ec24876f749b437acf87b8aeb` |
| gs98-rk33-coefficient.json | `55e0637a6b0b1cb5c0305edabc41733bf26696803a101a85cea14f022de7bbcf` |
| mfa-central-burgers-cc.json | `d34022cc756fd30182c3804e1defac33d0dce09411a2057e87a88958a57e9ea8` |
| mfa-central-burgers-monotone-1_2.json | `3c359e86dd09c5a877da67806bdf0e6f2fcf74abf1785160e0118843fa81ab9b` |
| mfa-central-linear.json | `fc8dbb7188221c72281d1d089f937315eb7f34011cb876cb8caf31a816a632b5` |
| mfa-conservation-class.json | `fdc4e2c07915aca3035e2cc9a2916a9130cf9a54b211265616c671dc0f5a9b74` |
| mfa-engquist-osher-burgers-cc.json | `7a15ae0301884578fbbce965898fb9163d5545933f8c160b60a092212b0e0c05` |
| mfa-engquist-osher-burgers-monotone-1.json | `cb2359793c63c92c7ec0fcaab69b43a35c4f93d3c12067263d265c9d58340295` |
| mfa-engquist-osher-burgers-monotone-1_2.json | `7910a5a0948edc5501254cfabe726d9a2570cb87f9bd1b009cab6c9d1d6355a7` |
| mfa-godunov-burgers-cc.json | `52b2d925b9a1cf29a6b73e1c3ae45f8094be0dbd68644bbbecdedab10de3d97f` |
| mfa-godunov-burgers-monotone-1.json | `e651132db33f446b347e22f12361dbe7f7ec36f7f596d7780ad2c42e1a858879` |
| mfa-godunov-burgers-monotone-1_2.json | `725ad1616f3864ac85c4398c0b4469c98051be69045ed69ab0817b136f8e422e` |
| mfa-lax-friedrichs-burgers-cc.json | `6b2666b84cd40b80bc67233176fa6c309cf02b7f903add95b22180b6ed7363a5` |
| mfa-lax-friedrichs-burgers-monotone-1.json | `aed5f88a6e309b37619b84342c230a359a09da87367edefac58f6b97e13e069d` |
| mfa-lax-friedrichs-burgers-monotone-1_2.json | `a66de34530528974b8456b86c4936f07d8ec423b120bd75a361780d9d11c4b2a` |
| mfa-one-sided-burgers-cc.json | `aa7a582c8145a0d802d4328976e017fefc2c4020ccfbba385139f351886c992f` |
| mfa-one-sided-burgers-entropy.json | `b03027d589b09aca4ddfe825f7571d4372316e3b306af6ec597879d31f0e07d8` |
| mfa-one-sided-burgers-monotone-1_2.json | `94089b28b5bf9a5bb5dbf8deb53a7d13fc18bfd3f871062c9342f42583856d68` |
| mfa-roe-burgers-cc.json | `951364d64f4569c7538940118a774120ebb6381c0f70bd002f2da0000dc3203d` |
| mfa-roe-burgers-entropy.json | `8707c495baf1d01c9b1f5ca24b74b42f7c5a2d4c7de1b06bd66e35c865aba60a` |
| mfa-roe-burgers-monotone-1_2.json | `c53e1dccd4291d0570b9204edbbe575316096051405dbcd16de209f890bae654` |
| mfa-rusanov-burgers-cc.json | `a71990234097d2b290ead6cb8bd7b8c00e490afc9311db623492b9390f8a5623` |
| mfa-rusanov-burgers-monotone-1.json | `60cb269dab9081dc3503adce5c4ffb08ed9aa87f79fb1051828dc4cd75fea1fb` |
| mfa-rusanov-burgers-monotone-1_2.json | `8151a3d3b789577995e5e4e773840f58d43fd1a925d43ad6807cc5f7ba539b1f` |
| mfa-rusanov-linear-monotone-1_2.json | `1a500e3a96c42fac8ea25d28172b4309ec3aa5ab0f8a0f77054b7e224f619abc` |
| t84-cir-burgers-entropy.json | `6d2b161ed25919694483e70e20737c77feba3fe0073af7f03a08949dd52f5043` |
| t84-max-principle-viscosity-class.json | `86ca5110720853d42aca5801c0b610ff5f370c82cd3347db7a35eced63244233` |
| t84-tvd-viscosity-class.json | `ce7cf96f873d2c97054f232590f1cd0e3b500acb6c974b251061af0219603760` |
