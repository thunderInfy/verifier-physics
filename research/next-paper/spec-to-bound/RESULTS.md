# From a Burgers spec's bytes to its sharp monotone CFL radius

## Baseline, recorded before any code in this folder was written

A crude probe looked at the distinct Burgers `numerical_flux` strings in the repo's specs, broken twins included. It
found 17. A script rewrote each string by hand-chosen identities into the fixed file layout that
`research/numspec-semantics/pipeline` accepts, and the verified solver was run on the rewritten text. The identities were
tested at 200 points each, not proved.

| outcome of the old route | strings | which |
|---|---|---|
| certified | 4 | Rusanov (1/3), Engquist-Osher (1), Godunov in square form (1), the broken twin of BA-09 (0) |
| `unsupported` by the solver | 2 | Godunov in max form, and its broken twin |
| not rewritten by the script | 11 | 5 divide by something that is not a numeral, 6 are wave-propagation rows |

One file took 84 to 247 s, because the whole proof source is sent to Lean on every call.

These 17 strings are the **development set**: we knew them, and these outcomes, before writing the reader below. They
cannot be counted as unseen inputs later.

## What was built

| file | what it is |
|---|---|
| `SpecToBound.lean` | the statement, a wider formula parser, the translation `toFlux`, the program `run`, and the proofs |
| `Controls.lean` | small inputs with the answer each must get, checked by Lean |
| `check.py` | the recorded runs (`build`, `measure`, `mutants`, `coverage`), kept in `runs.json` |
| `tools/sharp_bound.py` | the command: compiles the modules once, asks Lean about one file, compares with exact Python |

`SpecReader.lean`, the solver and the files of `research/numspec-semantics` are used unchanged.

To run it (DIR is a `.lake/packages` with a built Mathlib; without the option, `lean/.lake/packages`):

    uv run python tools/sharp_bound.py build --lean-packages=DIR
    uv run python -m physverify specs/generated/burgers/rusanov.json --lean-packages=DIR
    uv run python research/next-paper/spec-to-bound/check.py build measure mutants coverage --lean-packages=DIR

## Part A: the theorem

### The statements, as compiled

```lean
def update (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : Cells) : ℝ := u.2.1 - lam * (F u.2.1 u.2.2 - F u.1 u.2.1)
def Box (lam c : ℝ) (u : Cells) : Prop := lam * |u.1| ≤ c ∧ lam * |u.2.1| ≤ c ∧ lam * |u.2.2| ≤ c
def MonotoneAt (F : ℝ → ℝ → ℝ) (c lam : ℝ) : Prop :=
  ∀ u v : Cells, Box lam c u → Box lam c v → Below u v → update F lam u ≤ update F lam v

structure SharpRadius (F : ℝ → ℝ → ℝ) (R : ℚ) : Prop where
  bounds : 0 ≤ R ∧ R ≤ 1
  exactly : ∀ c lam : ℝ, 0 ≤ c → 0 < lam → (MonotoneAt F c lam ↔ c ≤ R)
  fails : ∀ c lam : ℝ, (R : ℝ) < c → 0 < lam →
    ∃ u v : Cells, Below u v ∧ Box lam c u ∧ Box lam c v ∧ update F lam v < update F lam u

theorem sound {R : ℚ} (h : run row bytes = .certified R) :
    ∃ w, read row bytes = .ok w ∧ (∀ u, w.f u = u ^ 2 / 2) ∧ (∀ u, w.F u u = u ^ 2 / 2) ∧ SharpRadius w.F R
theorem sound_pde (h : run row bytes = .pdeNotBurgers) :
    ∃ w, read row bytes = .ok w ∧ ¬ ∀ u, w.f u = u ^ 2 / 2
theorem sound_inconsistent (h : run row bytes = .inconsistent) :
    ∃ w, read row bytes = .ok w ∧ (∀ u, w.f u = u ^ 2 / 2) ∧ ¬ ∀ u, w.F u u = u ^ 2 / 2
theorem toFlux_meaning {e : Expr} {f : Flux} (h : toFlux e = .ok f) (uL uR : ℝ) :
    NumSpec.eval uL uR f = e.flux uL uR
```

`w.F` and `w.f` are the two formulas the reader returns, valued by the reader's own `Expr.meaning`. The solver's `Flux`
tree appears in none of the three `sound` statements. `row` is `none` for a file with one scheme, or the slug of a row.

All four theorems depend on `propext`, `Classical.choice` and `Quot.sound` only. The report is recorded in `runs.json`,
and `build` does not accept a module with another axiom or a warning. For each file, `run row bytes = answer` is a
theorem checked by the kernel (`decide +kernel`), `sound` (or its sibling) is applied to it, and the axioms are read again.

### At c = 0 and R = 0

At `c = 0` the condition `lam |u| <= 0` leaves only the zero state, so a step is trivially monotone there. This is why
`R = 0` means: monotone at no positive CFL number. It says nothing good about the scheme. For `c < 0` nothing is claimed
(no state is allowed). `R` never exceeds 1.

### What is refused

- **not readable**: not JSON, a missing or repeated key, no such row, a formula that does not parse.
- **outside the fragment**, by name: an unknown key (so `update` beside the flux), a name other than `uL` and `uR`
  (`lam`, `delta`, `uLL`), an unknown function (`minmod`), a decimal number, division by zero, division by anything that
  is not a numeral, a `sqrt` that is not `sqrt(x^2)`, a power above 4, a PDE flux we cannot compare with `u^2/2`.
- **PDE flux is not u^2/2** and **inconsistent**: both are proofs.
- **unsupported**: the file was read, and the solver does not decide this form.

The refusals carry no theorem. They say only that no bound is given.

`max`, `min`, `abs` and a leading minus were small, so they are included: they are rewritten to the `sqrt(x^2)` form,
and `maxE_meaning`, `minE_meaning`, `absE_meaning` and `negE_meaning` prove that the rewriting has the intended value.

### Controls

`Controls.lean` holds small inputs. The table is for changed copies of real spec files (`check.py mutants`):

| change | file | answer |
|---|---|---|
| none | Engquist-Osher | certified 1 |
| twice the viscosity | Rusanov (1/3) | certified **1/6** (exact Python: 1/6 verified, 17/100 refuted) |
| first half divided by 3, not 2 | Engquist-Osher | inconsistent |
| PDE flux `u^2/3` | Engquist-Osher | PDE flux is not u^2/2 |
| `update` beside the flux | Engquist-Osher | outside: unknown key `update` |
| `sqrt(uL)` for `sqrt(uL^2)` | Engquist-Osher | outside: bare sqrt |
| `lam` in the flux | Engquist-Osher | outside: unknown name `lam` |
| division by a state | Engquist-Osher | outside: division by a formula |
| division by zero | Engquist-Osher | outside: division by zero |
| a missing colon | Engquist-Osher | not readable |

### Coverage of the development set, before and after

After: the real bytes of the files, no rewriting script. The counts did not change: 4 certified, 2 unsupported, 11 not
handled. What changed is that the 4 are now theorems about the files' bytes, and each of the 11 has a stated reason.

| numerical flux | before (script, 200-point tests) | after (Lean reader) |
|---|---|---|
| Rusanov | certified 1/3 | certified 1/3 |
| Engquist-Osher | certified 1 | certified 1 |
| Godunov, square form | certified 1 | certified 1 |
| Roe without entropy fix (broken twin) | certified 0 | certified 0 |
| Godunov, max form | unsupported | unsupported |
| Godunov, min form (broken twin) | unsupported | unsupported |
| Lax-Friedrichs, `/(2*lam)` | not rewritten | outside: name `lam` |
| Lax-Friedrichs times 1.01 (broken twin) | not rewritten | outside: decimal number |
| Roe with Harten's fix, `/(2*delta)` | not rewritten | outside: name `delta` |
| HLL middle state (broken twin) | not rewritten | outside: division by a formula |
| HLL with one wave (broken twin) | not rewritten | outside: division by a formula |
| wave propagation, 6 rows | not rewritten | outside: name `lam` (all 6) |

**The 6 wave-propagation rows: the language is the limit, not the old script.** All six fluxes contain `lam`, and four
also use `minmod` and the outer states `uLL`, `uRR`. Our reader's formulas, the solver, and the statement itself know
only a flux `F(uL, uR)` that does not change with the step ratio. No rewriting script can remove that; it needs a new
statement. The reader stops at the first thing it cannot read, so only `lam` is reported.

**The same Godunov flux, certified in one form and `unsupported` in the other.** The solver takes `abs` and `max` of
expressions linear in the states, and then squares, sums and scales the pieces. The square form is written in that order.
The max form takes the maximum of two squares, and the solver has no rule for a maximum of quadratic expressions, so it
refuses. We did not extend it.

### Other strings in the repo

The repo has 25 more distinct strings outside `specs/` with PDE flux `u^2/2` or `u^2`. The old probe did not list them.
We do not call them unseen: they were in the repo while we wrote the reader. 10 are certified (five at 0, 1/3 for three
spellings of Rusanov, 1 for two of Engquist-Osher; the full list is in `runs.json`), 4 are unsupported, 1 is
inconsistent, 3 have another PDE, and 7 are outside (4 `lam`, 3 `minmod`).

Over all 123 files and rows of the 42 strings, no answer contradicts exact Python. In 18 files Lean certified a radius
and exact Python decided a claimed bound, and they agree in all 18.

### Seconds per file

Three runs each, one process at a time, on this 4-CPU VM, which other jobs share.

| file | answer | Lean process (s) | whole command (s) |
|---|---|---|---|
| (import only) | | 3.31, 3.38, 3.29 | |
| Engquist-Osher | 1 | 4.57, 4.50, 3.95 | 9.95, 9.06, 9.36 |
| Rusanov | 1/3 | 3.96, 8.16, 7.05 | 9.85, 10.25, 9.81 |
| Godunov, square form | 1 | 13.07, 10.35, 14.68 | |
| Roe without entropy fix | 0 | 6.75, 4.04, 3.97 | |
| Godunov, max form | unsupported | 3.90, 3.81, 3.78 | |

The old route took 84 to 247 s per file. Inside the Lean time: the whole process, with start, imports, reading the bytes,
solving, the kernel's check and the axiom report. The command adds Python and the exact Python checks. Outside: compiling the modules once
(29.8 s and 31.1 s at the same time, then 6.5 s), and building Mathlib.

### Proven, tested, not covered

**Proven** (Lean, the three axioms above):
- for each file with a certified radius, that it is the sharp one in the sense of `SharpRadius` for the flux the reader
  finds in those bytes, that the flux is consistent, and that the PDE flux read is `u^2/2`;
- the answers "PDE flux is not u^2/2" and "inconsistent";
- that `toFlux` keeps the real value of a formula at every pair of states.

**Tested**: the controls and changed files above, the 42 strings, and the agreement with exact Python on 18 claims.

**Trusted, not proved**:
- the reader's meaning of JSON and formulas. `read` and `Expr.meaning` *define* what the file says. That this is what a
  person or `physverify` reads there is tested only. This covers our parser for `max`, `min`, `abs` and the leading minus.
- that a step is `u - lam (F(u, right) - F(left, u))` and the CFL condition is `lam |u| <= c`: definitions, to be read;
- the Lean kernel, and the compiled Mathlib we were given;
- `tools/sharp_bound.py`: it copies the bytes into a Lean file, reads back one line and checks the stamps (sha256 of the
  toolchain name and the sources) of the compiled modules. The stamps do not cover Mathlib or a compiled file that
  somebody replaced.

**Read past without a check**: the value of every known key but `pde`, `scheme` and `slug`, so `name`, `claims`,
`named_claims`, `params`, `test`, `source`, and in files with rows `format`, `shared`, `identities`, `solver_binding`,
`licensed_by` and the rows not asked for. They do not enter the theorem. The claims are checked by exact Python.

**Not covered**: fluxes with `lam`, a parameter, limiters or more than two states; decimals; division by a formula; `abs`
or `max` of quadratic expressions; any PDE but Burgers; `update` forms; boundaries, floating point and time integrators
other than one forward Euler step.

## Part B: the command

`python -m physverify SPEC.json` now takes a scheme spec. It prints the report of `python -m physverify.schemes`,
unchanged, and then who decided the sharp bound. For Rusanov (real run, with Lean):

    sharp monotone CFL bound: decided by the verified Lean program
        sharp bound 1/3, certified: monotone at the CFL number c exactly when c <= 1/3
        Lean: read from the bytes of the file
        claimed bound 1/3: VERIFIED by exact Python, in agreement; it is sharp

1. **The Lean program**, on the bytes of the file.
2. If it refuses, or Lean, Mathlib or the compiled modules are missing: **exact Python**. It cannot give a sharp value,
   only an interval: the claimed bound holds and 101/100 of it fails. It never prints "certified" for the sharp bound.
3. Else **nobody**. In the cases 2 and 3 the reason for not using Lean is printed. For the max form of Godunov: the
   solver does not support this form of the flux.

A claimed bound is still checked by exact Python. If the two routes contradict each other (on the claimed bound, on
consistency, or on the PDE flux), the command prints `THE TWO ROUTES DISAGREE`, gives no bound and exits with 5. If
exact Python leaves a claim open and it is above the proven sharp bound, the claim is reported as failing and the exit code is
1. Other exit codes are those of `python -m physverify.schemes`. `--json` adds the key `sharp_cfl_bound`.

Existing verdicts do not change: `physverify/schemes` was not edited, and `python -m physverify.schemes` does not call
the new route. Theories against data work as before, and a file that is neither still gives `MALFORMED`, exit 3.

**Limits.** A file with several rows is refused with exit 2 (`specs/generated` has one file per row; `run` itself takes
a row). The modules are not compiled by themselves: the command says which line to run. For another PDE the command says
that the sharp bound was not asked for. The route lives in `tools/`, so an installed package without the repo does not have it.

**Tested** (not proved) in `tests/test_sharp_bound.py`, which needs no Lean: the choice of the route, the refusals, the
disagreement, the reading of Lean's line, the copy of the bytes, the unchanged report, and that `runs.json` was made from these Lean sources.
