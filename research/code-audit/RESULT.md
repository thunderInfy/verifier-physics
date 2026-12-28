# Code audit pilot: result (2026-12-28)

**The chain works on these four files.** From C source and a short mapping, the tool extracts the formulas, derives the
wave speeds itself and decides the properties. Each failure gets an exact state, a Lean proof, and a C program calling
the original functions. The solvers' own proofs, Jacobians and comments are not read.

S1 to S4 are four generated solver files from public repositories (1D finite volume C; the key is kept elsewhere). We had
studied them before, so they are **development cases** and nothing here is a discovery by the tool. Their functions
are straight-line, without branches or loops: an easy case for scientific C.

The (b) failures, in S1 and S2, are **re-detections**: people outside the team had reported both publicly. For S1 they
compared the symbolic Jacobian with the stated speeds and said that the stated speeds fail when there is a shift. For S2
they named the missing speed 0 and the flow speed stated twice. So the comparison behind (b) is not new either.
The (c) failures, in S1 only, are a further consequence of a fault already reported: outer speeds built from the wrong
stated speeds. A public report shows a related form, for another update in the same file (Lax-Friedrichs) and at zero
shift: its speed can be smaller than the true largest speed, and the solution then grows. In the reports we read we did
not find the negative viscosity of the two-wave update checked here, or our shifted states. We did not search further,
and we claim no novelty for the (c) failures. We do not claim that any other part is new either.

## Verdicts

The properties are in `PROPERTIES.md`, committed before the tool existed and unchanged since. (a), the Jacobian and its
characteristic polynomial, is DERIVED for all files.

| file (unknowns) | (b) stated speeds are the true ones | (c) viscosity >= 0 on every true wave | (d) equal states | (e) updates sum to flux difference |
|---|---|---|---|---|
| S1 (12) | **REFUTED** | **REFUTED** | VERIFIED | VERIFIED |
| S1, shift at most half the lapse | **REFUTED** | **REFUTED** | VERIFIED | VERIFIED |
| S2 (8) | **REFUTED** | VERIFIED | VERIFIED | VERIFIED |
| S3 (6), S4 (3) | VERIFIED | VERIFIED | VERIFIED | VERIFIED |

VERIFIED: for all admissible states of the extracted formulas, over the reals, rounding excluded. (c) concerns small
waves on a constant state.

(c) is checked only on **real** true speeds. If the Jacobian has non-real speeds, (c) skips them. So this loss of
hyperbolicity shows only as a failure of (b), never as a failure of (c), and property (c) by itself says nothing about it.
The present tool is stricter than the property: it gives VERIFIED for (c) only after it has written all true speeds as
real expressions, and otherwise (c) stays UNKNOWN unless a real speed or the form of the update fails.

**Missing eigenvectors are not checked.** No property asks whether the Jacobian has a full set of eigenvectors. (b) looks
only at the characteristic polynomial, so it would not catch a file with real, correctly stated speeds and missing
eigenvectors. Such a system is only weakly hyperbolic, and its solutions can grow even at an allowed time step.
It happens at the S1 (b) state below (lapse 1, transverse shift 1, zero fields): speed 0 is counted 8 times but has only
6 independent eigenvectors. Correcting the stated speeds would not repair that state. It is an edge case: there the
transverse shift equals the lapse. At transverse shift 1/2, and at the other four states in the failures table, all
eigenvectors are there. We computed this exactly at these single states, with a separate script that is not part of the
tool. It is not proved in Lean and says nothing about other states.

## Failures

Every state is exact in double, passes the file's own validity functions and meets our admissibility condition.
Unlisted fields are 0; c = chi = gamma = 1 in S1.
A REFUTED (b) shows that the flux and the stated speeds disagree; the tool cannot say which of the two is the mistake.

| case | state | what is wrong | our time-stepping run |
|---|---|---|---|
| S1 (b) | lapse 1, transverse shift 1 | stated -1, 0, 1 (x4 each); true ±√2 (x2 each), 0 (x8). At x = -1: determinant 1, stated product 0 | CFL 0.8 on the stated speed is 1.13 on the true one: noise x10⁴ in 66 steps. True CFL 0.5 or 0.57: not visible |
| S1 (c) | lapse 1, normal shift 1 | outer speeds [-2, 0] miss the true speed 1; viscosity **-1** (upwind 1) | x10⁴ in 25 steps at CFL 0.5 |
| S1 small shift (b) | lapse 1, normal shift 1/2 | stated -1/2 is no speed: determinant 9/256, product 0 | CFL 0.5: x10 in 1000 steps (not visible), x10⁴ by step 2906. CFL 0.3: not visible |
| S1 small shift (c) | lapse 1/4, normal shift 1/8 | outer speeds [-3/8, 1/8] miss the true speed 1/2; viscosity **-1/16** (upwind 1/2) | x10⁴ in 56 steps at CFL 0.5 |
| S2 (b) | density 1, momentum 1, energy 2, gamma 3 | true speed 0 missing, flow speed stated once too often. At x = 0: determinant 0, product -8 | **no visible effect** (x0.26); number only |

- Each program first prints the original function's value next to the correct one, without a driver. The stepping driver
  is **ours** (first order, 100 cells, noise 1e-6); the files have none. The controls, S1 at shift 0 and S3 or S4, never grew.
- "Visible" (above x1000, controls below x10) was fixed beforehand. Runs beyond the first 1000 steps at CFL 0.5 were
  added after seeing those.
- S1 small shift (b) grows because forward Euler also needs dt/dx · x² <= Q(x). Here Q(1) = 1/4, and CFL 0.5 means
  dt/dx = 1/3, CFL 0.3 means 1/5.

## Controls

The good files S3, S4 and our `examples/shallow.c` give no false alarm. Faults planted in copies of them:

| planted in | faults | caught | UNKNOWN | missed |
|---|---|---|---|---|
| S3, S4 | 13 | 10 | 1 (sound speed off by 1e-9, too small for a witness) | 2 |
| `shallow.c` | 7 | 6 | 1 (outer speeds exchanged) | 0 |

- **Missed:** two flux signs flipped consistently, in flux and update. That is another valid system, and the tool cannot
  know which equations were intended. Also missed: two stated speeds exchanged, since order is not a property.
- (b) catches wrong fluxes and stated speeds, (c) wrong outer speeds and clipping, (d) and (e) wrong updates. A harmless
  change (0 added to a sound speed) stays VERIFIED.
- After the first run left two of the faults UNKNOWN, we widened the witness search, not the properties.
- REFUTED also needs a second computation from the compiled functions. VERIFIED also needs the compiled code to agree
  at random states.
- The tool's own tests (`test_audit.py`) are outside `tests/`, so the merge gate does not run them; run them with
  `uv run --with pycparser python -m pytest -q research/code-audit/test_audit.py`.

## Trust and cost

**Supplied by a person**, per file: seven function names, argument roles, and the admissible set with coordinates (such
as pressure for energy). For S1 small shift also the values at which to search. The rest is automatic.

| link | status | trusted |
|---|---|---|
| C to formulas | **tested**: bit-equal on all inputs (S1 60000, small shift 55950, S2 34340, S3 26364, S4 16800). Both sides and ties of each fmin, fmax, fabs were hit; the small-shift sample missed 4, which the S1 run of the same code hit | reader, pycparser, gcc |
| VERIFIED | argued: exact algebra in Python, not replayed in Lean | our algebra code |
| REFUTED | **proved in Lean** for the printed formulas, Jacobian defined by `deriv`, standard axioms only | Lean, Mathlib, our printer |
| effect in a run | tested | our driver |

The reader refuses by name what it does not understand. The algebra is incomplete: outer speeds are treated as unknowns,
so an identity that needs s1 = -s2 stays UNKNOWN.

**The repository's existing check** (`wavespeeds.at_state`), fed our formulas, refutes the stated wave speeds at all
five states and the viscosity at the two (c) states, as it should. Alone it needs a hand-written specification, tests one rational state at a time and refuses irrational stated speeds.
`systems.hyperbolicity` decides all states only for two unknowns. `physverify/schemes/` and `lean/` needed no change.

**Cost** on a shared 4-core machine: S1 11 s, small shift 33 s, S2 54 s, S3 3 s, S4 9 s, at most 46 MB. Lean, in the order
of the failures table: 111, 50, 139, 34, 43 s, at most 4.2 GB.

## What stops this elsewhere

1. **Second-order update.** It depends on four or more cells through limiters, with branches or loops, which the reader
   refuses. (d) and (e) carry over. (c) does not: the update is nonlinear even for a linear flux, so stability needs
   another property, such as total variation.
2. **Fortran or Python, such as PyClaw's solvers.** Each needs a new reader for loops over cells and waves, array
   indices and entropy-fix branches. Many are Roe type, so (c) needs another formula. (b), (d), (e) can stay where a
   flux function exists; many of these solvers return only waves and speeds, and then a person must supply the flux.

## Commands

From the repository root; `$AUDIT` is the outside directory with the files, mappings and scripts.
`RUN` stands for `uv run --with pycparser python research/code-audit`.

| what | command |
|---|---|
| tests | `uv run --with pycparser pytest -q research/code-audit/test_audit.py` |
| verdicts, states, input counts, cost | `sh $AUDIT/audits.sh .` |
| planted faults | `RUN/plants.py $AUDIT/plants.json` and `RUN/plants.py research/code-audit/examples/plants.json` |
| Lean files | `sh $AUDIT/lean-write.sh . && sh $AUDIT/lean.sh .` |
| C programs | `sh $AUDIT/repro.sh .` |
| existing check at the five states | `uv run --with pycparser python $AUDIT/existing.py` |
