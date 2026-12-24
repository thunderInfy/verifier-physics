# Proof-assistant work on numerical schemes, and what ours adds

**The referee's question:** "People have verified numerical schemes in Coq, Isabelle and Lean for fifteen years. What does this add?"

**Answer.** On positivity and monotonicity under a CFL condition: little. AI-written Lean 4 libraries published in 2026 prove
monotonicity for general scalar fluxes, and positive shallow-water depths over a whole run for a Lax–Friedrichs-type scheme.
On rounding error and real C code we add nothing: Coq and Isabelle work covers both, and we work in exact real arithmetic.
Exact CFL limits proved in Lean also exist, for schemes on linear advection.
We found no other work, in the sources listed, that has any of these three:
(a) a proved program that reads a scheme from a file and *finds* its exact monotonicity limit, for a nonlinear flux;
(b) an exact one-step depth-positivity limit for Roe's flux in shallow water;
(c) a proof that Roe's scheme has no CFL limit that keeps depths positive over a whole run.

**Limits of this answer.** Results (a) to (c) are narrow: (a) accepts Burgers fluxes in a closed formula syntax only, and (b) and (c) are
proofs for one scheme each. The Lean libraries change daily. We read their statements but compiled none of them, and their
authors warn that AI-written statements may not say what the source paper says. Of 24,831 formalised papers we searched the
Lean sources of 184, by name, docstring and statement pattern; a result under an unexpected name would be missed.

## Comparison

"Input" = the time-step limit is a hypothesis. "Found" = a program computes it. "None seen" = not in the parts read (listed in the next section).
"FP" = the google-deepmind/formal-papers repositories (Lean 4, AI-written); those rows are named by the arXiv number of the formalised paper.

### Our three results

| Work | Prover | Equation, scheme | Property proved | Time-step limit | Sharpness proved | Rounding / real code | Starts from a user's file |
|---|---|---|---|---|---|---|---|
| 1. File to certificate, `research/numspec-semantics/pipeline/`, `spec-to-bound/` | Lean 4 | Burgers; three-point schemes with fluxes quadratic on cones, incl. local-speed Rusanov | One step is monotone | **Found** by a proved program (1/3 for the paper's file) | Yes: monotone at c if and only if c ≤ the limit, with a failing case for every larger c | No / no | **Yes**, the bytes of the user's own JSON spec, for flux formulas in a closed syntax; others get no answer. `python -m physverify SPEC.json` uses it when Lean and the compiled modules are there; otherwise it uses exact Python, with no Lean proof |
| 2. Roe, `roe-limit-lean/`, `roe-run-lean/` | Lean 4 | Shallow water, Roe without entropy fix | One step on three wet cells: depth positive exactly up to a cubic's root (about 0.8854). Whole run: no CFL limit suffices | Found by hand, then proved | Yes for one step; over a run, failure at every CFL limit | No / no | Flux read from a file's bytes; the proof is for that one flux |
| 3. HLL, `hll-run-lean/` | Lean 4 | Shallow water, HLL with Einfeldt speeds, any row of cells | All depths stay positive for a whole run | Input (CFL ≤ 1) | **No** | No / no (a test compares it with PyClaw; binary64 can return depth 0.0) | Flux read from a file's bytes; the proof is for that one flux |

### Conservation laws and shallow water (the closest work)

| Work | Prover | Equation, scheme | Property proved | Time-step limit | Sharpness proved | Rounding / real code | Starts from a user's file |
|---|---|---|---|---|---|---|---|
| FP 2512.02989 | Lean 4 | Shallow water on two joined canals, Lax–Friedrichs-type | **All depths stay positive for a whole run** | Input (CFL ≤ 1) | No; one failing case at CFL 8, and one at exactly 1 with dry cells | None seen | None seen |
| TauCeti, `ConservationLaws/` | Lean 4 | General scalar flux, Lax–Friedrichs | **Monotone; hence L¹-contractive, TVD, bounded; bounds for any number of steps** | Input (μL ≤ 1) | No (a roadmap has a computed check for Burgers) | No / no | No |
| FP library, `ScalarRiemannEntropy.lean`, `GodunovFlux.lean` | Lean 4 | General scalar flux; monotone fluxes, Godunov, constant-speed Rusanov | **Monotone, stays in bounds; TVD (Godunov)** | Input | **For the class of fluxes**: above the bound some linear flux fails. Not for each scheme | None seen | None seen |
| FP library, `KineticFlux.lean` | Lean 4 | Shallow-water mass update, any flux | Depth ≥ 0 (or > 0) in one step | Input (bound on outflow) | None seen | None seen | None seen |
| FP 2604.26383 | Lean 4 | **Burgers**, quantised split flux | Monotone in one step | Input | No | None seen | None seen |
| FP 2207.07261, 2011.06143, 2510.26862 | Lean 4 | Shallow water: flux-corrected; central-upwind; first-order well-balanced | Depth > 0 (first) or ≥ 0 (others) in one step | Input | None seen | None seen | None seen |
| FP 2111.03709, 2203.11184, 2410.14292 | Lean 4 | Five-moment system, **local-speed Rusanov**; two-phase HLLC; Euler, blended | State stays admissible in one step | Input | None seen | None seen | None seen |
| FP 2102.11383, 2406.14317 | Lean 4 | Moving-mesh advection; interface flux | **A published CFL condition fails**, by a counterexample | Input; repaired condition | No (names say "sharp"; statements are sufficient conditions) | None seen | None seen |
| FP 2411.06152 | Lean 4 | Linear advection, THINC (a nonlinear reconstruction) | Boundedness across every isolated jump | Input to an exact formula | **Yes, if and only if** (c ≤ 2/5 for one variant; a formula in β for the family) | None seen | None seen |
| FP 2310.08356, 2310.16101, 2105.07403 | Lean 4 | Linear advection: deferred correction, Runge–Kutta, upwind | Von Neumann stability; positivity (last) | Exact condition | **Yes, if and only if**, some with cubic thresholds | None seen | None seen |
| `shockconfidence2025` | Custom prover in Racket, not a proof-assistant kernel | Advection, **Burgers**, Maxwell, isothermal Euler; Lax–Friedrichs, Roe | Hyperbolicity, CFL stability, flux conservation, limiter TVD. Density positivity not proved; some checks fail | Input, checked in (0,1] | No | Rewriting respects float algebra, no error bound seen / **generates C** | **Yes**: the user writes the PDE system in a DSL |

### Other equations

| Work | Prover | Equation, scheme | Property proved | Time-step limit | Sharpness proved | Rounding / real code | Starts from a user's file |
|---|---|---|---|---|---|---|---|
| Boldo et al., ITP 2010 | Coq | 1D wave, three-point | Convergence of order (2,2) | Input | No | Not here | No |
| Boldo et al., 2013 and 2014 | Coq, Frama-C, Gappa | Same | Convergence, rounding error, total error, safe memory access | Input (c∆t/∆x ≤ 1 − ξ) | No | **Yes, binary64 / yes, a C program** | An annotated C program, one scheme |
| Tekriwal et al., 2021 | Coq | Lax equivalence; example u″ = 1, central difference | Consistent and stable ⇒ convergent; both premises proved for the example | No time step | n/a | Future work | No |
| Tekriwal et al., 2023 | Coq, VST | Jacobi iteration for Ax = b | Convergence and accuracy | No time step | n/a | **Yes / yes, C** | No |
| Kellison and Appel, 2022 | Coq, VST | Harmonic oscillator, leapfrog | Total error after 1000 steps | Fixed step 1/32 | No (range only cited) | **Yes, single precision / yes, C** | No |
| Faissole, 2024 | Coq | Linear ODEs, Runge–Kutta | Rounding error bounds | not checked | not checked | **Yes, with underflow** / not checked | not checked |
| Immler and Hölzl, 2012 | Isabelle | ODEs, one-step methods, Euler | Convergence, stability | Input | No | **Yes**, software floats / not checked | No |
| Immler, 2018 | Isabelle | ODEs, Runge–Kutta enclosures | Computed sets contain the solution (Lorenz) | Adaptive, no stability limit | n/a | **Yes, outward rounding / yes, generated SML** | The ODE, as an Isabelle expression |
| lean-NASC, 2026 | Lean 4 | Difference schemes, heat θ-method | Lax equivalence both ways; convergent three-point schemes need abs(aμ) ≤ 1 | Input | Necessary side, for advection | None seen | None seen |
| arXiv 2611.31033 | Lean 4 | Solvers, stencils, SPIRAL code | Solver convergence, stencil accuracy, code equivalence | None seen | None seen | **Yes**, for reductions / link to code is future work | A TeX file with statement and proof, formalised by AI |
| Preprints.org 202612.0587 | Lean 4 | Advection, heat, Burgers, Fisher | Step equals a convolution layer; maximum principle | Input (0 ≤ C ≤ 1) | not checked | not checked | not checked |

**Where others do more.** Rounding and C code: the Boldo, Tekriwal (2023), Kellison and Immler rows. Generality: the Lean libraries cover any scalar
flux, where result 1 covers one family of Burgers fluxes. Equations and code output: `shockconfidence2025`. Result 3 is the same
kind of theorem as FP 2512.02989, for another flux.

**Tools that generate a proof from a scheme's description.** We found two: `shockconfidence2025` (from a DSL) and arXiv 2611.31033 (AI formalises a
written proof). Neither searches for a limit in the parts read. Phocus and Hückelheim et al. 2017, already cited in our workshop paper, were seen as search snippets only.

## What was read, and where the statements are

FP line numbers are for the main branches on 2026-12-23: `formal-papers-YYYY/…/Papers/arxiv_<id>/<File>.lean`, YYYY from the arXiv number. "Read" there means the statement, not the proof.

- **FP 2512.02989**, `SchemePositivity.lean`: `twoCanalIter_sw_pos` :911 (whole run), `twoCanalIter_sw_nonneg` :933, `counterexample_positivity_without_cfl` :1136, `counterexample_dry_unit_cfl_negativity` :1161.
- **FP 2604.26383**, `MonotoneShock.lean`: `isBoxMonotoneStep_burgers_fqnm` :918.
- **FP depth**: 2207.07261 `EntropyFixAndProperties.lean`:406; 2011.06143 `CentralUpwindScheme.lean`:838 (one triangle; mass outflow bound is a hypothesis); 2510.26862 `Positivity.lean`:504 (the CFL ≤ 1/4 is from the docstring).
- **FP admissible states**: 2111.03709 `RusanovPositivity.lean`:928; 2203.11184 `HLLCPositivity.lean`:597 (pure phase, CFL ≤ 1/2); 2410.14292 `EulerSystem.lean`:503.
- **FP counterexamples**: 2102.11383 `DGCLAndLimiters.lean`:679, :704; 2406.14317 `Witnesses.lean`:591, :655.
- **FP exact conditions**: 2411.06152 `THINC.lean` :284, :316, :406, :747; 2310.08356 `LinearStabilityOrderFour.lean`:977, `LinearStabilityOrderOneTwo.lean`:815; 2310.16101 `Mprkc1D.lean`:528; 2105.07403 `Defs.lean`:351.
- **FP library**, `PaperLib/NumericalAnalysis/FiniteVolume/`: `KineticFlux.lean` (`fvMassUpdate_nonneg_of_cfl`, `_pos_of_cfl`); `ScalarRiemannEntropy.lean` (`threePointStep_mono`, `threePointStep_cfl_sharp_counterexample`); `GodunovFlux.lean`, in part (`godunovFVStep_mono`, `discreteTotalVariation_godunovFVStep_le`). TPFA, ActiveFlux and the limiter files were not opened. No `sorry`, says the README, but some cited theorems are axioms. Checked again later on 2026-12-23 in the raw text at revision `91adefe6461210c45db016e24d90cbff62062886`: the row above agrees with it. A text search of all 81 files of the directory found no Engquist-Osher flux, and no `axiom` or `sorry` outside comments. Quotes, sha256 and the numbers it gives for our fluxes: `spec-to-bound/GENERAL_THEOREM.md`.
- **TauCeti** (github.com/TauCetiProject/TauCeti), `TauCeti/NumericalAnalysis/ConservationLaws/`: whole files `MonotoneScheme.lean` (`monotoneOn_conservativeUpdate_laxFriedrichsFlux`), `TVDScheme.lean`, `DiscreteEstimates.lean` (`iterate_conservativeUpdate_bounds`), `ConservativeScheme.lean`. Also `LinearScheme.lean`: a linear stencil preserves monotonicity if and only if its coefficients are ≥ 0. Roadmap §3.4: the Burgers check at 0.9 and 1.1.
- **`shockconfidence2025`** (its arXiv version 1): introduction, Sect. 2 (Theorems 2.1–2.8), 3.1, 3.2 (start), 3.4 (Eq. 44, the CFL check), 3.6 (Eqs. 50–51, density), conclusions.
- **Boldo ITP 2010** (arXiv 1005.0824v2): Sect. 2.3 (Eq. 14) read, Sect. 4 searched. **2013** (arXiv 1112.1795v3): Sects. 2.3 (Eq. 15), 3.1.3–3.3, 5; rounding is Theorem 2. **2014** (arXiv 1212.6641): Theorems 4.1 and 5.2, Eq. 29. Some facts about the exact solution stay axioms (2013, Sect. 5).
- **Tekriwal 2021** (arXiv 2103.13534): Theorem 1 (Sect. 2); example in Sects. 3–5; floating point in Sect. 6. **2023** (Jacobi, CICM): abstract, Theorems 1–2, Sect. 7.
- **Kellison and Appel** ("Verified Numerical Methods for Ordinary Differential Equations"): introduction and Sect. 3. **Faissole** (JAR 68:1): abstract only.
- **Immler and Hölzl** (ITP 2012): Sects. 5–7, Theorems 4–7. **Immler** (JAR 2018, PMC6044317): Theorems 1, 2 and 9, and sections on arithmetic and code. The Archive of Formal Proofs entry was not opened.
- **lean-NASC** (github.com/bjbraams/lean-NASC): statements in `FiniteDifferences/Stability.lean` (`stable_iff_convergent_of_consistent`, `cfl_of_threePoint_convergence`) and `ConservationLaws/Basic.lean`, where Lax–Wendroff and the upwind error bound are still `sorry`.
- **arXiv 2611.31033**: Theorems 3.1, 3.2, D.1 and nearby sections. **Preprints.org 202612.0587**: abstract only; not peer-reviewed.
- **Read and left out of the table**: Altuntas and Baugh 2018 (KeYmaera X, positive diffusivity in an ocean model, no PDE scheme); Baugh and Altuntas 2016 (Alloy, wet/dry logic, model checking); a July 2026 Lean draft on the heat equation whose key theorems are `sorry`.
- **Ours**: the README or RESULTS file in each folder. The Lean runs for results 2 and 3 are of 2026-12-23; CI does not repeat them.

## Searches, all on 2026-12-23

General web search, 10 results each. The queries, grouped by what they returned:
- **Works in the table:** "formal verification finite volume scheme conservation law proof assistant Coq Isabelle Lean"; "monotone scheme Burgers equation formalized Lean 4 Mathlib CFL condition theorem"; "machine-checked proof Riemann solver Godunov Roe HLL positivity theorem prover"; "Boldo wave equation numerical resolution mechanized proof C program Coq method error rounding error"; "Tekriwal Lax equivalence theorem Coq finite difference; verified iterative methods Jacobi convergence floating-point"; "Immler verified ODE solver Isabelle Runge-Kutta rigorous enclosure Lorenz attractor"; "Lean 4 formalization numerical PDE scheme stability convergence finite difference heat equation Mathlib AI-generated proof"; "automatically generate formal proof of numerical scheme stability from scheme description domain-specific language theorem prover PDE solver"; "Lean 4 machine-checked Rusanov OR HLL OR Roe scheme Burgers OR shallow water positivity CFL counterexample formalized 2026 arXiv"; "verified compiler or code generator finite difference stencil PDE solver Coq correctness proof from specification discretization rounding error end-to-end"; "Lax-Milgram finite element Coq formal proof Runge-Kutta rounding error Coq numerical scheme stability formalization"; "Isabelle HOL formalization Euler method finite difference PDE heat equation convergence discretisation Archive of Formal Proofs".
- **The Lean libraries, by name:** "TauCeti Lean NumericalAnalysis ConservationLaws CFL Lax-Friedrichs Godunov Engquist-Osher Rusanov monotone"; "formal-papers PaperLib NumericalAnalysis FiniteVolume Lean positivity CFL HLL Rusanov invariant domain"; "google-deepmind formal-papers Lean shallow water positivity preserving scheme water height CFL theorem"; "lean-NASC Braams numerical analysis scientific computing Lean conservation laws monotone scheme"; "Lean formalization positivity preserving HLL flux shallow water depth theorem formal-papers OR TauCeti OR PhysLean OR SciLean"; "formal-papers-2026 Lean Papers arxiv finite volume scheme shallow water positivity preserving CFL MainTheorem"; "github google-deepmind formal-papers-2025 arxiv README formalization hyperbolic conservation laws monotone scheme Riemann solver invariant domain Lean".
- **No proof about a scheme for a conservation law that the queries above had not returned:** "shallow water equations formal proof positivity water depth Coq OR Isabelle OR Lean OR PVS verified numerical scheme"; "shallow water wetting drying formally verified model checking theorem proving numerical ocean model KeYmaera Alloy"; "compressible Euler positivity preserving density pressure numerical scheme formally verified proof assistant Isabelle Coq Lean"; "PVS OR ACL2 OR "HOL Light" OR "KeYmaera X" formal verification finite difference scheme partial differential equation CFL stability theorem"; "Coq Rocq formalization conservation law Burgers equation entropy solution finite volume Godunov scheme"; "largest stable time step sharp CFL number necessary and sufficient formally proved theorem prover numerical scheme computed bound certificate"; and, in WebSearch's extended mode, "Lean 4 formal proof finite volume scheme shallow water HLL Roe positivity water depth machine-checked" and "formally verified exact CFL bound monotone scheme nonlinear conservation law Coq OR Rocq OR Isabelle OR Lean necessary and sufficient".

General web search did not return the FP per-paper files, so "we found none" rests mainly on this offline search of the FP catalogue (built 2026-12-22):
1. Titles of all 24,831 formalised papers: 315 on schemes or conservation laws.
2. Full records of 1,872 numerical-analysis papers, ranked by law, positivity and CFL terms.
3. All 1,686 Lean files of the 184 papers that name both a hyperbolic law and a scheme: theorem names and docstrings for positivity, sharp CFL limits, Burgers with monotone or CFL, HLL or Roe with positivity, rounding.
4. The same files, for "if and only if" beside a bound on a time step: 70 theorems, none for a scheme with a nonlinear flux.

For Roe, step 3 gave a divergence result for a 2×2 system (2105.14297) and a lake-at-rest result (1907.06421), and nothing on positive depth.

## Corrections to our existing texts (listed, not edited)

1. `papers/scheme-claims/main.tex:1269–1274` says Tekriwal et al. decide neither consistency nor stability "for a given scheme". True of the general theorem, but the paper proves both for its example.
2. Same place: "A formal library of such theorems would let the premises of our relation table be checked." Such libraries now exist (TauCeti, FP), including monotone ⇒ L¹-contractive ⇒ TVD.
3. `papers/workshop-exact-checker/main.tex:457–461` and its table row at 480 give Coq as "one scheme" and one direction of Lax. Too narrow: later Coq work covers a C program with rounding, Jacobi, leapfrog and Runge–Kutta.
4. `papers/workshop-exact-checker-supplement/main.tex:594–595`, note e ("Proofs over Coq's reals; nothing is computed"): right for the two papers cited, wrong for Coq work on schemes in general.
5. `papers/sclit-2027/discussion.tex:19–24` and the same text in `papers/workshop-sclit-2027/`: true, but omits the rounding and C work and the 2026 Lean libraries.
6. `research/next-paper/priority-audit.md`: "no theorem-prover comparison" is closed by this file. Its "no Lean" for the Roe limits is out of date for the state-CFL limit (`roe-limit-lean/`), still true for the wave-CFL limit.
7. The `boldo2010` entry matches the report we opened in title and subject; venue and pages were not checked with the publisher.

## Related-work paragraph

Proof assistants have been applied to numerical schemes for over a decade. Boldo et al. verified a C program for the wave equation in Coq, including rounding error; Tekriwal et al. proved the Lax equivalence theorem and the accuracy of a Jacobi solver; Immler verified ODE enclosures in Isabelle. We treat neither rounding nor compiled code. Recent AI-written Lean libraries prove monotonicity of scalar schemes and positivity of shallow-water depths under an assumed CFL condition, and exact stability limits for linear advection; our HLL theorem is of this kind. A separate tool \cite{shockconfidence2025} generates solvers and proofs from a description of the equations, with the CFL number as input. We found no verified program, in the sources listed, that computes the exact monotonicity limit of a nonlinear scheme from its description, and no machine-checked depth-positivity limit for Roe's scheme.
