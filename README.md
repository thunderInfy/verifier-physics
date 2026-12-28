# verifier-physics

A checker for claims in physics and numerical analysis that answers `REFUTED` or `VERIFIED` only with a
certificate: a Lean proof, an exact rational computation, or a validated interval enclosure, each printed with
the assumptions it rests on. Otherwise it answers `UNKNOWN` or `NOT_REFUTED`. It covers physical theories
against published measurements (units, laws, orbits, trajectories), derivations (Euler–Lagrange equations,
conserved quantities), variational integrators and update maps, finite-difference and finite-volume schemes
for 1D conservation laws (consistency, conservation, stability, TVD, entropy, order), and WENO/ENO reconstructions.
Much of it is not machine-proved; "What is trusted" and "What is not verified" say which parts.

## Install and run

Python 3.11+ and [uv](https://docs.astral.sh/uv/):

```
uv sync
uv run pytest tests/test_fast.py tests/test_schemes.py tests/test_systems.py    # a quick subset
uv run pytest -q tests/ --ignore=tests/test_lean.py                             # everything that needs no Lean
```

| Command | Checks |
|---|---|
| `uv run python -m physverify <theory.json> <evidence.json>...` | a theory against data ([docs/theories.md](docs/theories.md)) |
| `uv run python -m physverify.claims claims/` | derivations and conserved quantities; needs Lean ([docs/derivations.md](docs/derivations.md)) |
| `uv run python -m physverify.variational benchmark/variational/ benchmark/kernels/` | integrators, update maps, kernels; conservation claims need Lean ([docs/variational.md](docs/variational.md)) |
| `uv run python -m physverify.pipeline research/lagrangian-to-code/oscillator.json --out DIR` | from the oscillator's Lagrangian to a C program, one row per link, with a proved bound on the energy error in doubles on a stated range; needs Lean and a C compiler to exit 0. With `quartic.json` there, the same for a quartic oscillator, where the bounds in links 5 and 6 are about the energy only ([README](research/lagrangian-to-code/README.md)). `python -m physverify.pipeline_chain` does the same for a chain of n particles, at fixed coefficients and step ([CHAIN_LINKS.md](research/lagrangian-to-code/CHAIN_LINKS.md)) |
| `uv run python -m physverify.schemes <spec.json>... [--lean]` | discrete schemes ([docs/schemes.md](docs/schemes.md)) |
| `uv run python -m physverify.reconstruction` | WENO, ENO, cell-average and limiter claims ([docs/reconstruction.md](docs/reconstruction.md)) |

Lean is optional. Without it the theory, derivation and variational layers answer `UNKNOWN` where they need a
proof (the variational runner counts such rows as "not as expected"), and scheme verdicts keep the label
`exact (Python Fraction arithmetic; not replayed in Lean)`, or `exact (cited Lean theorem; ...)`. With it ([elan](https://github.com/leanprover/elan),
Lean v4.30.0-rc1, Mathlib pinned in `lean/lakefile.toml`; the prebuilt cache needs about 8 GB of disk):

```
cd lean && lake exe cache get && lake build && cd ..
uv run pytest tests/test_lean.py
```

Build and run times are in [docs/lean-certificates.md](docs/lean-certificates.md#costs). To reproduce the Burgers milestone (which needs the cache but no `lake build`), follow [its page](research/milestone-burgers/README.md).

## One run

Gravity with force ∝ r^-2.1 against ten days of Mercury's orbit. The output is verbatim except for the
source URL, cut at `...`. Exit code 1.

```
$ uv run python -m physverify theories/power-law-2.1.json data/trajectory-mercury-10d.json
## Power-law gravity f = GM/r^2 · (r/1 au)^(-1/10)  (i.e. r^-2.1): REFUTED
- [REFUTED] (enclosure, validated-numeric) no trajectory from trajectory-mercury-10d's initial box is inside the observed box {'x': 'x1', 'y': 'y1', 'z': 'z1'} at t = 864000
    assumes: hard bounds of trajectory-mercury-10d contain the true values (JPL Horizons DE440 heliocentric ecliptic J2000 vectors 2024-01-01 and 2024-01-11: https://ssd.jpl.nasa.gov/api/horizons.api?...; retrieved 2026-10-31)
    assumes: well-posedness: Safe on every step box ⇒ unique solutions (PhysVerify.wellPosed_exists / wellPosed_unique)
    assumes: mpmath 1.4.1 interval arithmetic: + - * / integer powers sqrt sin cos pi enclose the true result; exp and log do not always: their endpoints are taken to be off by at most a relative 2**(4 - prec), 8 to 16 ulp, and are padded by that margin (tested at the last bit on 3907 arguments in tests/test_iv_rounding.py, not proven)
    assumes: trajectory-mercury-10d: positions and velocities are from JPL Horizons (DE440), fitted with a general-relativistic N-body model, and GM_sun is the DE440 value: these data are not independent of gravitational theory
    replayed 200 steps: x(t_obs) ≈ [-5.70789e+10, -5.70727e+10], observed [-5.89517e+10, -5.89507e+10]. 200 Taylor-2 steps
```

The enclosure puts Mercury about 1.9 million km from the observed position; the allowed error is 500 km.
`validated-numeric` means the verdict comes from interval arithmetic replayed by the judge, not from a Lean
proof. The `assumes:` lines are what it rests on; the run does not check the data bounds or mpmath's
rounding. Newtonian gravity is not refuted by the same
check (the enclosure overlaps the observation): `theories/newton-gravity.json` on the same data prints
`NOT_REFUTED`, with one finding `[UNKNOWN]` and the reason `enclosure overlaps the observation (no conclusion)`.

## Claim kinds

Every claim name has one reading, in `physverify/claimkinds.py`, shared by every layer that uses it. "Decided
by" is where a `VERIFIED` or `REFUTED` for the kind comes from. A Lean meaning theorem says what a certificate
of that kind implies; it is proved once for the kind, and whether a given run replayed its certificate in Lean
is shown by that run's label. A kind without one has a gloss only: a sentence we wrote in the registry (by an
automated session); nothing checks it against the code and no specialist reviewed it. The full table (gloss,
quantifier, parameters) is [docs/claim-kinds.md](docs/claim-kinds.md); this one is generated by
`uv run python -m physverify.claimkinds_readme --write`.

<!-- claim-kinds-short:begin -->
| Claim kind | Layer | Decided by | Lean meaning theorem |
|---|---|---|---|
| `consistent` | schemes | exact Python | none (gloss only) |
| `conservative` | schemes | exact Python | `conserves_of_telescoping` |
| `positive_under_cfl` | schemes | exact Python | `NonnegComb.step_nonneg` |
| `entropy_stable_tadmor` | schemes | exact Python | none (gloss only) |
| `selects_entropy_solution_semidiscrete` | schemes | exact Python | none (gloss only) |
| `monotone_under_cfl` | schemes | exact Python | none (gloss only) |
| `selects_entropy_solution` | schemes | exact Python or float study | none (gloss only) |
| `consistent_order_p` | schemes, variational | exact Python | none (gloss only) |
| `exact_order_p` | variational | exact Python | none (gloss only) |
| `von_neumann_stable_under_cfl` | schemes | exact Python | none (gloss only) |
| `stable_for_small_cfl` | schemes | exact Python | none (gloss only) |
| `converges_order_p` | schemes | exact Python or float study | none (gloss only) |
| `correct_shock_speed` | schemes | exact Python or float study | none (gloss only) |
| `limit_is_weak_solution` | schemes | exact Python | none (gloss only) |
| `tvd_under_cfl` | schemes | exact Python | none (gloss only) |
| `local_max_principle_under_cfl` | schemes | exact Python | none (gloss only) |
| `truncation_order_smooth_data` | schemes | exact Python | none (gloss only) |
| `converges_order_p_l1` | schemes | float study only | none (gloss only) |
| `converges_order_p_linf` | schemes | float study only | none (gloss only) |
| `hyperbolic` | schemes | exact Python | none (gloss only) |
| `positive_depth_under_cfl` | schemes | exact Python or float study | none (gloss only) |
| `positive_density_pressure_under_cfl` | schemes | exact Python | none (gloss only) |
| `em_energy_nonincreasing_under_cfl` | schemes | exact Python | none (gloss only) |
| `converges_to_riemann_solution` | schemes | float study only | none (gloss only) |
| `stated_identity` | schemes | exact Python | none (gloss only) |
| `ssp_preserves` | schemes | exact Python | `ssp_preserves_meaning` |
| `ssp_class_preserves` | schemes | exact Python | `ssp_class_preserves_meaning` |
| `tvd_monotone_class` | schemes | exact Python | `tvd_monotone_class_meaning` |
| `local_max_principle_monotone_class` | schemes | exact Python | `local_max_principle_monotone_class_meaning` |
| `tvd_limiter_class` | schemes | exact Python | `tvd_limiter_class_meaning` |
| `tvd_incremental_form` | schemes | exact Python | `tvd_incremental_form_meaning` |
| `max_principle_incremental_form` | schemes | exact Python | `max_principle_incremental_form_meaning` |
| `positive_under_cfl_all_n` | all_n | as `positive_under_cfl` (exact Python), then induction (Lean, proved once; not replayed per run) | `iterate_mem` |
| `local_max_principle_under_cfl_all_n` | all_n | as `local_max_principle_under_cfl` (exact Python), then induction (Lean, proved once; not replayed per run) | `iterate_mem` |
| `tvd_under_cfl_all_n` | all_n | as `tvd_under_cfl` (exact Python), then induction (Lean, proved once; not replayed per run) | `iterate_le` |
| `ssp_preserves_all_n` | all_n | as `ssp_preserves` (exact Python), then induction (Lean, proved once; not replayed per run) | none (gloss only) |
| `tvd_monotone_class_exists` | schemes | exact Python | none (gloss only) |
| `local_max_principle_monotone_class_exists` | schemes | exact Python | none (gloss only) |
| `tvd_limiter_class_exists` | schemes | exact Python | none (gloss only) |
| `ssp_class_preserves_exists` | schemes | exact Python | none (gloss only) |
| `godunov_order_barrier` | schemes | exact Python | `godunov_order_barrier_meaning` |
| `conservation_class` | schemes | exact Python | `conservation_class_meaning` |
| `ssp_coefficient` | schemes | exact Python | none (gloss only) |
| `del_equations` | variational | Lean | `del_verified_meaning` |
| `discrete_momentum_conserved` | variational | Lean | `dmomentum_meaning` |
| `update_conserves` | variational | Lean | `update_conserves_meaning` |
| `update_conserves_order_p` | variational | exact Python; a Lean replay, when run, changes the label only | `update_order_meaning` |
| `reconstruction_order_p` | reconstruction | exact Python; a separate run checks the coefficient identities in Lean | none (gloss only) |
| `cell_average_max_principle` | reconstruction | exact Python | `cell_average_max_principle_meaning` |
| `eno_sign_property` | reconstruction | exact Python | `eno_sign_meaning` |
| `eno_jump_ratio_at_most` | reconstruction | exact Python | none (gloss only) |
| `limiter_keeps_average` | reconstruction | exact Python | none (gloss only) |
| `limiter_bounds` | reconstruction | exact Python | none (gloss only) |
| `limiter_accuracy` | reconstruction | exact Python | none (gloss only) |
| `conserved` | conserved | Lean | `conserved_meaning` |
| `el_equations` | derivation | Lean | `verified_meaning_at` |
| `dim_mismatch` | theory | Lean; only for a law whose two sides are each well-dimensioned; a type error inside a side is MALFORMED first | `Law.dimMismatch_refutes` |
| `law_vs_evidence` | theory | Lean | none (gloss only) |
| `orbit_excluded` | theory | Lean; two certificate routes for one meaning: `EccentricExcluded` (`OrbitExcluded.of_eccentric`) or, for a rational f with r³f(r) equal at both boxes' ends and midpoints, `HConstant` (`OrbitExcluded.of_hconstant`) | `OrbitExcluded.meaning` |
| `trajectory_vs_evidence` | theory | interval arithmetic (not Lean) | none (gloss only) |
<!-- claim-kinds-short:end -->

## Verdicts and guarantee labels

| Verdict | Meaning |
|---|---|
| `VERIFIED` | the claim holds, by an exact check or a Lean proof, under the printed assumptions. Never from a float study, and never in the theory layer |
| `REFUTED` | an exact witness, a validated enclosure or a Lean proof against the claim, under the printed assumptions |
| `EXCLUDED` | theory layer: refuted on boxes value ± zσ at level α (statistical; `--alpha=`, default 0.01) |
| `REFUTED_EMPIRICALLY` | a float64 study contradicts the claim on the spec's test problem and grids. Not a proof |
| `SUSPICIOUS` | a float64 study shows an order above the claimed one. Not a refutation |
| `NOT_REFUTED` | nothing refuted the claim. For a scheme claim: the studies that bear on it agree with it. It is not `VERIFIED` |
| `UNKNOWN` | no decision: a search failed, a proof failed or timed out, Lean is missing, or the input is outside the fragment |
| `OUT_OF_REGIME`, `NOT_APPLICABLE` | the theory, or the check, makes no statement about this input |
| `MALFORMED` | the input breaks the contract; not a verdict on physics. Theory layer: an ill-dimensioned law; nothing else is checked. Scheme claims: ill-posed input, with the exact witness (a range with lo > hi, a bound of the wrong sign, an empty class, an entropy pair that is none or a non-convex entropy, an expression with a value at no state); the claim is MALFORMED whatever its other rows say. Exit code 3 |
| `INCONSISTENT` | two checks decided one claim both ways: a checker, a spec or the relation table is wrong; exit code 3 |

Each finding carries a label in parentheses saying what backs it:

| Label | What backs the verdict |
|---|---|
| `proven`, `proven (Lean)` | the Lean kernel accepted a theorem whose statement the trusted judge wrote |
| `proven (Lean, per cell; cover in exact Python)` | Lean accepted every per-cell fact; that the cells cover the state space, and the step from cell facts to the claim, are exact Python |
| `coefficient identities Lean-checked` | reconstruction order: Lean checked the coefficient identities; the series model behind them is exact Python |
| `exact`, `exact (Python)`, `exact (Python Fraction arithmetic; not replayed in Lean)` | rational arithmetic in Python with a printed witness. No float decides anything, but the code is tested, not proven. `exact (cited Lean theorem; its match to this spec is checked in Python, not in Lean)`: a general theorem, accepted by Lean in the measured run, covers the spec; that the spec meets its hypotheses is checked in Python |
| `validated-numeric` | interval arithmetic (mpmath) replayed by the judge |
| `empirical (float64 refinement study; not a proof)` | a numerical experiment |

A label may be followed by a caveat, as in `proven (Lean); semi-discrete inequality only, time stepping not
certified`. The `assumes:` lines under a finding are part of the verdict. How scheme checks combine into a
claim verdict (sufficient, necessary, equivalent) is in [docs/schemes.md](docs/schemes.md#checks-and-claims).

## What is trusted

| Piece | Status | Where |
|---|---|---|
| Lean definitions and theorems | checked by the Lean kernel | `lean/PhysVerify/` |
| Judges: they write every Lean statement and assumption list from the input file | trusted | `physverify/judge.py`, `obligations.py`, `schemes/lean_cert.py`, `reconstruction_lean.py` |
| Input formats and the literal translation of a JSON file to a Lean expression | trusted | `physverify/theory.py`, `expr.py` |
| Exact checks | trusted; tested, not proven | `physverify/schemes/`: `checks.py`, `linear.py`, `systems.py`, `wavespeeds.py`, `sw_flux.py`, `sw_lean.py` (depth replay and citation), `limiters.py`, `harten.py`, `fixedjump.py`, `shockspeed.py`, `identity.py`, `ssp.py`, `state_range.py`, `euler_positivity.py`, `maxwell_energy.py`, `step_keys.py` (an unread key), `ssp_class.py`, `harten_class.py`, with the helpers `poly.py`, `univariate.py`, `exactlp.py`; `physverify/reconstruction.py`, `eno.py`, `cellaverage.py`, `limiter.py`, `variational.py` (order) |
| Relation table: which check bears on which claim, in which direction, under which theorem | trusted; tested, not proven. A wrong row can give a wrong verdict whose evidence line names the wrong rule | `physverify/schemes/claims.py` |
| Interval replay for trajectories, and mpmath under it | validated numerics; mpmath's rounding is tested, not proven, and is wrong for exp and log without our pad | `physverify/tools/enclosure.py` |
| Planners and tools that search for proofs and witnesses | Planners that search for proofs and certificates are not trusted where their output is replayed (linear-programming certificates, Lean proofs, trajectory boxes); the witness of a scheme refutation is replayed on the spec's own expressions before `REFUTED` is printed, except the cases [docs/TRUST.md](docs/TRUST.md#trusted-today-need-not-be) lists (truncation order, the "at every dt/dx" and "for every small nu" parts, the reconstruction files). | `physverify/tools/`, `planner.py`, `schemes/lean_planner.py` |
| Float64 studies | evidence only | `physverify/schemes/` |
| Per-system spec generator (`specs/burgers.json`) | Generated files, including the human-readable `lean_statements.md`, are untrusted. `python -m physverify.spec SPEC --check` compares regenerated bytes. The solver CLI treats `--required` as an asserted configuration with no spec provenance. For `--spec` it checks both manifest hashes and compares the whole generated configuration, including JSON types, with the binding derived from the spec. We trust the spec reader, row expansion, selection, binding checks and CLI dispatch. | `physverify/spec/`, `specs/generated/` |
| Convergence report for H1–H11 and the run-only H7v check | With `--scheme SLUG --run SETUP.py`, the CLI takes the PDE and scheme from the selected spec row, requires `dt_variable=false` and uses only that row's `claims.monotone_cfl` for `cfl_bound`. A matching spec hash permits cache reuse. A key under `pde` or `scheme` that no check reads makes H2–H5 NOT CERTIFIED, removes the support of H6 and H7v, and rules out cache reuse. With or without `--fresh`, the CLI rebuilds H6–H11 from the current link and checked premises. **Exit codes with `--run`:** 0 COVERED up to the requested time; 1 NOT COVERED; 2 bad usage or invalid input; 3 for two things, UNDETERMINED, or a run COVERED by our bound for one jump but short of the requested time. A script tells these two apart by `verdict`, `reached_T` and `covered_to` in the `--json` output (module docstring). The H6 shock-study note stays in the unchanged spec-only output. Other cached spec content remains unvalidated. **H6** is REFUTED if the data fail the check. With passing lines, the extension to every step is ARGUED only if guarded H2 conservation form and H5 monotonicity checks verify and agree with the report. Otherwise it is NOT CERTIFIED. For the `godunov` row a Lean theorem about the bytes of the spec gives H2–H5 and that extension, in real arithmetic, not floating point; the report uses it while its [recorded run](research/milestone-burgers/GodunovSpec.check.json) matches the spec and its sources, and then grades H6 CERTIFIED. The H6 induction applies to the selected scheme. Transferring it to the solver requires a matching update (H8 and H9). The induction is independent of H3 consistency, which convergence still requires. Without a claim the link omits the bound and exits 3 if all else passes. **H7v** shares the checked H5 bound and is independent of H2. It compares local and initial-hull Courant numbers exactly on logged accepted steps (≤ binary64 `cfl_max`, strictly below H5). Without a positive spec bound matching the reported H5 status, condition and bound it is NOT CERTIFIED with no log. H7v can pass even if H9 fails. Direct `run_rows` without checked premises assumes H2 and H5, and `per_step_row` assumes H5. These checks prove neither a run nor convergence. | `physverify/spec/convergence.py`, [scope](research/milestone-burgers/CONVERGENCE_SCOPE.md), [spec report](specs/generated/burgers/convergence_report.md) |
| PyClaw's classic Burgers solver (`burgers_1D_py`, Clawpack 5.15.0) | Exact Python checks, tested without a formal proof. H9 compares the pinned solver against the supplied expression. Only `scheme: "godunov"` can pass. Its `spec_scheme` must have exactly a nonblank string `name`, `pde: {"flux":"u^2/2"}` and `scheme: {"numerical_flux": F}`. F must match the exact square or max string in [the Burgers spec](specs/burgers.json) for a PASS. The separate `godunov-max-form` slug stays unsupported. With `efix=True` the exact Engquist-Osher and unfixed Roe substitutions give rational refutations. The setup reader uses `ast` and excludes Fortran kernels and later caller changes. The CFL check at Riemann data and the boundary certificate require an exact decimal schedule starting at zero. This cannot guarantee completion. Only unset fields default to style 1 and 10 output intervals. Invalid or unresolved settings block the schedule and step log. H10 checks L∞, BV and both dependence cones exactly. Its reduction to compact support for L1 is [argued](research/milestone-burgers/H10_REDUCTION.md). The [run summary](research/milestone-burgers/CONVERGENCE_SCOPE.md) reports COVERED, COVERED (argued), NOT COVERED with failed hypotheses, or UNDETERMINED. Coverage by the link concerns the cited theorem; in the convergence report our own error bound for one jump decides instead where it holds. The run in `research/milestone/clawpack-link/` is float evidence. | `physverify/solvers/clawpack.py`, `physverify/solvers/hypotheses.py`, pins in `physverify/solvers/vendor/clawpack/PINS.json` |

The function-level account is [docs/TRUST.md](docs/TRUST.md): 25,744 of 34,677 code lines (74%) are trusted today.

## What is not verified

- The Python that produces an `exact` verdict. It is the largest trusted piece. A mutation run over it killed
  195 of 292 decided mutants. Reading the survivors turned up one fault on main (a parser fault, since fixed)
  and 58 blind spots of the tests, where no test noticed a broken checker; 57 are closed since
  ([docs/FAULTS.md](docs/FAULTS.md), [docs/benchmarks.md](docs/benchmarks.md)).
- That a claim name means what its gloss says. For the kinds with "none (gloss only)" in the table above, no
  Lean theorem states what a verdict implies.
- That a spec, theory or claim file describes the scheme, theory or paper it is named after. The tool checks
  the file.
- The physics. That Euler–Lagrange equations are the right equations, that data bounds contain the true
  values, and that reported error bars are Gaussian are inputs. Ephemeris data are fitted with
  general-relativistic models and are not independent of gravitational theory.
- The domain. `D` in a derivation, variational or kernel claim is the author's choice, and theorems cover only
  trajectories that stay in it. A scheme spec that divides by a state variable gets UNKNOWN for every claim
  about all states; what holds where the denominator is non-zero is printed as a finding. A denominator in
  dt/dx or a named parameter is an assumption line.
- Existence of solutions behind a `REFUTED` jet. A refuted `el_equations`, `conserved` or
  `discrete_momentum_conserved` claim is a statement about one jet or one regular step; Picard–Lindelöf and
  the implicit function theorem are not instantiated.
- The cover of the state space by sign cells, the ENO branch cover (checked on 24000 exact data sets), the
  Taylor step behind every order verdict, and the composition of update-map steps: exact Python, not Lean.
- Compiled code. A `VERIFIED` kernel is a statement about the real-number program, not about the C or the
  doubles it computes; the C path has a differential test only.
- Orbits. `update_conserves_order_p` is a per-step bound; nothing is proven over a time T.
- Time stepping in entropy verdicts: Tadmor's check is semi-discrete only.
- A Lean run at this commit. Lean results quoted in the docs and the paper are stored measurements, carried
  forward when the generated theorem files are byte-identical; a carried store shows no new Lean run
  ([docs/lean-certificates.md](docs/lean-certificates.md#the-stored-measurement)). `tests/test_lean.py` is
  outside the merge gate.
- The benchmarks' expected answers. Every benchmark was collected, read and scored by automated
  language-model sessions of one family of models; no specialist checked a reading or an expected answer, and
  "blind" means an instruction in a session's brief (`benchmark/WHO_READ_WHAT.md`).

## Known limits

- Schemes: one space dimension; scalar laws, plus three systems: shallow water, the 1D Euler equations for one claim
  only (positive density and pressure after one step), and the 1D vacuum Maxwell equations for one claim only (the
  energy does not increase); three-point stencils for
  the entropy check and five points elsewhere; periodic grids; limiter checks (TVD, monotonicity, truncation)
  for linear advection only; hyperbolicity for 2x2 systems only.
- Order of accuracy and entropy claims for nonlinear schemes rest on float studies and reach `NOT_REFUTED` at
  best, except the entropy claim through monotonicity (first-order schemes only).
- A failed search is `UNKNOWN`, and several refutations come only from searches over small candidate lists
  (steady steps, TV increase, SSP violations, limiter data).
- Expressions outside polynomials, square roots of squares and division by monomials (sin, exp, log, division
  by a sum) give `UNKNOWN` in the scheme layer; stated identities are scalar and rational only.
- Theories: the statistical channel takes value ± σ error bars only, no correlated likelihoods. Interval certificates
  assume non-negative quantities under `*`, `/` and powers; `sin`, `exp` and non-integer powers go to the trajectory
  tool only. The orbit check is deliberately weak: it refutes when r³f(r) is smaller at aphelion than at perihelion or the
  same at every r > 0 (1/r³), not when it is constant on part of (0, ∞) only. The radial equation is assumed, not proven.
- Derivations: the tactics do not try double-angle identities (the textbook double pendulum is `UNKNOWN`).
  Variational order checks handle polynomial Lagrangians only.
- Reconstructions: ENO enumeration stops at order 3; above it the ratio bound can be refuted and not
  verified. Two WENO-Z source statements were checked through secondary sources only.
- On the held-out outside benchmarks most items cannot be stated in the claim language, and the frozen score
  of the second set has 2 wrong fields of 16 decided (`uv run python benchmark/tally.py`).

## Documentation

| File | Contents |
|---|---|
| [docs/theories.md](docs/theories.md) | theories against data: checks, outcomes, statistics, the interval arithmetic and its known fault, data sources |
| [docs/derivations.md](docs/derivations.md) | Euler–Lagrange and conserved-quantity claims: Lean statements, meaning theorems, benchmark, measured run |
| [docs/variational.md](docs/variational.md) | discrete Lagrangians, explicit update maps, straight-line kernels and their C path |
| [docs/schemes.md](docs/schemes.md) | scheme checks, the check-to-claim table, denominators, float studies, entropy, order and stability, shock speed, stated identities |
| [docs/spec-format.md](docs/spec-format.md) | the fields of a scheme spec, the expression language, the keys under `claims`, what makes a spec invalid |
| [docs/limiters.md](docs/limiters.md) | five-point stencils: sign cells, TVD both ways, truncation per branch, global order by norm |
| [docs/systems.md](docs/systems.md) | shallow water: hyperbolicity, depth positivity, Riemann studies. Not a verdict of the checker but a separate research proof in Lean: [the exact CFL limit for a positive depth after one step of Roe's scheme](research/next-paper/roe-limit-lean/RESULTS.md), in exact arithmetic and for wet data (`research/` is in `.gitignore`: search it with `git grep`) |
| [docs/reconstruction.md](docs/reconstruction.md) | WENO order at critical points, cell-average maximum principle, ENO sign and jump ratio, the scaling limiter |
| [docs/reconstruction-spec-format.md](docs/reconstruction-spec-format.md) | the fields of a reconstruction spec, its formulas, the keys of each claim kind, what raises and what is undecided |
| [docs/ALL_N_LAYER.md](docs/ALL_N_LAYER.md) | claims "for every time step n" from a one-step kind by induction: the kinds that qualify, the refusal rule |
| [docs/class-theorems.md](docs/class-theorems.md) | Harten's lemma and SSP time stepping in Lean, and which verdicts use them |
| [docs/lean-certificates.md](docs/lean-certificates.md) | what `--lean` replays, what stays trusted after a replay, the stored measurement and `carry`, costs |
| [docs/claim-kinds.md](docs/claim-kinds.md) | every claim kind in full (generated) |
| [docs/claim-kind-counts.md](docs/claim-kind-counts.md) | why the papers say 27, 36 (now 38) and 47 (now 49) claim kinds: what each number counts, and when each kind was added |
| [docs/kind-exclusions.md](docs/kind-exclusions.md) | which kinds exclude part of their class (the audit of amendment (a)); only the order barrier does |
| [docs/claims-necessity-sweep.md](docs/claims-necessity-sweep.md) | every row of the check-to-claim table, sound or not: does the check rest on a property the claim does not assert |
| [docs/benchmarks.md](docs/benchmarks.md) | the benchmark sets, who read what, the canonical tally, the mutation run |
| [docs/FAULTS.md](docs/FAULTS.md) | faults found, one row each with its status (not all are fixed) |
| [docs/TRUST.md](docs/TRUST.md) | which function is trusted, which is re-checked and by what |
| [docs/dev-rerun-wrong-fields.md](docs/dev-rerun-wrong-fields.md) | development rerun: the six wrong decided fields classified (development, not a result) |

The paper is `papers/scheme-claims/main.tex`; its numbers are generated by `papers/scheme-claims/paper_numbers.py`.
The SCLIT 2027 paper [Specifying and Verifying Properties of Numerical Schemes](papers/sclit-2027/paper.tex) has a [supplement (PDF)](papers/sclit-2027/claim_kinds_supplement.pdf) and [build instructions](papers/sclit-2027/README.md). The [Lean solver](research/numspec-semantics/README.md) finds the sharp CFL bound of 1/3 for the [Burgers example](papers/sclit-2027/local.json). The [Workshop draft](papers/workshop-numspec-inverse/README.md) asks how large a bound is possible if we keep just three flux values.

## Citing and licence

Cite the repository by its URL and the commit hash you ran (`git rev-parse HEAD`); verdicts and labels are
tied to a commit. MIT licence, see [LICENSE](LICENSE).
