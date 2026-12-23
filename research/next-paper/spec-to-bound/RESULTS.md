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
| `SpecToBound.lean` | the statement, a wider formula parser, the rule for the maximum of two squares, the translation `toFlux`, the program `run`, and the proofs |
| `Controls.lean` | small inputs with the answer each must get, checked by Lean |
| `check.py` | the recorded runs (`build`, `measure`, `mutants`, `coverage`), kept in `runs.json`, and `parser`, kept in `parsers.json` |
| `parsers.py` | the formulas on which our parser is compared with `physverify/expr.py`, and the comparison |
| `GENERAL_THEOREM.md` | a public library's general CFL theorem, quoted and checked in its source, and what it gives for our fluxes |
| `slopes.py` | the grid check of the slopes used there, in exact fractions, without Lean |
| `tools/sharp_bound.py` | the command: compiles the modules once, asks Lean about one file, compares with exact Python |

`SpecReader.lean`, the solver and the files of `research/numspec-semantics` are used unchanged.

To run it (DIR is a `.lake/packages` with a built Mathlib; without the option, `lean/.lake/packages`):

    uv run python tools/sharp_bound.py build --lean-packages=DIR
    uv run python -m physverify specs/generated/burgers/rusanov.json --lean-packages=DIR
    uv run python research/next-paper/spec-to-bound/check.py build measure mutants coverage parser --lean-packages=DIR
    uv run python research/next-paper/spec-to-bound/slopes.py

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
  (`lam`, `delta`, `uLL`), an unknown function (`minmod`), a number with an exponent (`1e-3`), division by zero, division
  by anything that is not a constant the reader can evaluate, a `sqrt` that is not `sqrt(x^2)`, a power above 4, a PDE
  flux we cannot compare with `u^2/2`.
- **PDE flux is not u^2/2** and **inconsistent**: both are proofs.
- **unsupported**: the file was read, and the solver does not decide this form.

The refusals carry no theorem. They say only that no bound is given.

`max`, `min`, `abs` and a leading minus were small, so they are included: they are rewritten to the `sqrt(x^2)` form,
and `maxE_meaning`, `minE_meaning`, `absE_meaning` and `negE_meaning` prove that the rewriting has the intended value.

### The accepted syntax, and what is refused by design

This is the whole list for `scheme.numerical_flux`, as the code has it. It is closed: we add a spelling only if it means
the same as one that is listed.

Accepted:

- **Names**: `uL` and `uR`. (In the PDE flux: `u`.)
- **Numbers**: `12`, `1.2`, `1.`, `.2`, read exactly.
- **Operators**: `+`, `-`, `*`, `/` and round brackets, with Python's precedence, from left to right.
- **A leading minus** at the start of the formula, of a bracket or of an argument. `-x^2` is `-(x^2)`.
- **Powers**: `x^n` or `x**n`, where `n` is one plain numeral, at most 4. In a divisor at most 32.
- **Division** by one number, or by one power or bracket made only of numbers, `+ - * /` and powers, with a value that is
  not 0.
- **Functions**: `abs(x)`; `sqrt(x^2)` for any accepted `x`; `max` and `min` with two or more arguments.
  `max(a, b, c)` is `max(max(a, b), c)`, and so on to the left.
- **Spaces** between any two of these, but not inside a number, a name or `**`.

Refused by design:

- `lam`, named parameters, and the states of other cells (`uLL`, `uRR`);
- every other function: `sign`, `minmod`, `tanh`, `sin`, `exp`;
- cases: `if`, `else`, and comparisons;
- division by a formula with a state, by `sqrt`, `abs`, `max` or `min`, and by zero;
- `sqrt` of anything that is not written as a square, also `sqrt(4)`;
- a power above 4, also of a number (`2^5*uL`), and an exponent that is not one plain numeral: `x^0.5`, `x^2.0`, `x^(2)`,
  `x^uR`, `x^2^3`;
- a sign inside a product, a doubled sign and a leading plus: `2*-x`, `--x`, `+x`;
- numbers with an exponent: `1e-3`;
- `max` or `min` of one argument or none, an empty argument (`max(x, y,)`), `* *` for `**`, tabs, and every character
  that is not ASCII.

A formula that is read may still get no bound: the solver answers `unsupported` for some forms. One of them is the maximum
of three squares, below. The command also runs exact Python on the same file, and Python has its own bounds
(`physverify/limits.py`: for example nesting up to 7). A text past them gets `NOT CHECKED`, exit 3, before Lean is asked.

### `**`, and `max` and `min` with more than two arguments

`lexemes` reads two `*` with nothing between them as the token of `^`. One loop beside `watom` reads the arguments after
the second and folds them to the left with `maxE` or `minE`, the functions that two arguments already used. No statement
and no proof changed. The value is right because `maxE_meaning` and `minE_meaning` hold for every fold step; that the loop
builds this fold is a definition, checked on trees in `Controls.lean`.

### Decimals and constant divisors

A decimal `digits.digits`, `digits.` or `.digits` is one token of the second parser, read from the bytes, so `0.05` is
5/100 and not 5/10. The tokenizer of `SpecReader.lean` drops the zeros after the point, so we do not use it there.
`Expr` has no rational literal: a decimal is `.divNum (.num m) (10^k)`.

A divisor is read when `constant` gives it a value that is not 0. `constant` knows numbers, `+`, `-`, `*`, `/` and
powers up to 32. Precedence is Python's: `a/2^2` is `a/(2^2)`, and `a/2*b` is `(a/2)*b`.

```lean
theorem decimal_meaning (env : ℕ → ℝ) (whole part : Bytes) :
    (decE (numeral (whole ++ part)) part.length).meaning env = numeral whole + (numeral part : ℝ) / 10 ^ part.length
theorem divE_meaning (env : ℕ → ℝ) (a : Expr) (q : ℚ) : (divE a q).meaning env = a.meaning env / q
theorem divE_constant (env : ℕ → ℝ) (a : Expr) {d : Expr} {q : ℚ} (h : constant d = some q) :
    (divE a q).meaning env = a.meaning env / d.meaning env
```

An exponent stays a plain numeral: `x^0.5` and `x^2.0` are refused as syntax. A divisor with `sqrt`, `abs`, `max` or
`min` is refused even if it has no state, and so is one with a power above 32. Both get the reason "division by a formula".

### The maximum of two squares

The solver has no rule for `max` or `abs` of quadratic expressions, and the max form of Godunov's flux is one. We did not
extend the solver. A step before it, `factorSquares`, rewrites the formula, and is proved to keep its value:

```lean
def absDiffSquares (k : ℚ) (p q : Expr) : Expr :=
  .divNum (.mul (.num k.num.natAbs) (.mul (absE (.sub p q)) (absE (.add p q)))) k.den

theorem absDiffSquares_meaning (env : ℕ → ℝ) (k : ℚ) (p q : Expr) :
    (absDiffSquares k p q).meaning env = |k * p.meaning env ^ 2 - k * q.meaning env ^ 2|
theorem factorSquares_meaning (env : ℕ → ℝ) (e : Expr) : (factorSquares e).meaning env = e.meaning env
```

In words: `|k p^2 - k q^2| = |k| |p - q| |p + q|`, for all real `p`, `q` and every rational `k`. On the right, `abs` is
taken of `p - q` and `p + q` only, and the solver can do that when they are linear in the states on each of its pieces.

- `max a b`, `min a b` and the spelling `(a + b ± sqrt((a - b)^2))/2` give the same `Expr` tree (checked in
  `Controls.lean`), and all contain `|a - b|`. So one rule at the square root serves `max`, `min` and `abs`.
- The scale may be written as `/n`, as a constant factor on either side, with a leading minus, or outside the `max`.
- A negative `k` is rewritten too, correctly: the rule has `|k|`. Controls: `max(-A, -B)` for the two halves `A`, `B` of
  Godunov's flux is inconsistent, and `-min(-A, -B)` is certified 1.
- Unequal scales are not rewritten, and those controls are `unsupported`. The same holds for a square written `p*p`, and
  for a `max` of three squares. Real runs of `max(max(uL, 0)^2/2, min(uR, 0)^2/2, 0)` and of the same with `uL^2/2` as
  the third argument: both are read and both are `unsupported`. Exact Python verifies the claimed bound 1/3 for the
  first and refutes it for the second.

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
| `0.25*(uL^2 + uR^2)` for `(uL^2 + uR^2)/4` | Rusanov (1/3) | certified 1/3 |
| `/(2^2)` for `/4` | Rusanov | certified 1/3 |
| `0.249*(uL^2 + uR^2)` for `(uL^2 + uR^2)/4` | Rusanov | inconsistent |
| `2.5e-1*(uL^2 + uR^2)` for `(uL^2 + uR^2)/4` | Rusanov | outside: number with an exponent |
| `/(1-1)` for `/4` | Rusanov | outside: division by zero |
| `(uL**2 + uR ** 2)/2**2` for `(uL^2 + uR^2)/4` | Rusanov | certified 1/3 |
| `max(abs(uL), abs(uR), 0)/2` for the maximum written with `sqrt` | Rusanov | certified 1/3 |
| `max(uL, -uL, uR, -uR)/2` for the same | Rusanov | certified 1/3 |
| `max(uL, uR, 0)/2` for the same, so no absolute values | Rusanov | certified **0** |
| `uL* *2` for `uL^2` | Rusanov | not readable: syntax |
| a missing colon | Engquist-Osher | not readable |

### Coverage of the development set, before and after

After: the real bytes of the files, no rewriting script. The first Lean reader had the same counts as the script: 4
certified, 2 unsupported, 11 not handled. With the rule for two squares: **5 certified, 1 proved inconsistent, 11 not
handled**. Each answer in the first two groups is a theorem about the files' bytes, and each of the 11 has a stated reason.

| numerical flux | script, 200-point tests | first Lean reader | with the rule for two squares | general theorem | our exact limit |
|---|---|---|---|---|---|
| Rusanov | certified 1/3 | certified 1/3 | the same | 1/4 | 1/3 |
| Engquist-Osher | certified 1 | certified 1 | the same | 1/2 | 1 |
| Godunov, square form | certified 1 | certified 1 | the same | 1/2 | 1 |
| Roe without entropy fix (broken twin) | certified 0 | certified 0 | the same | - | 0 |
| Godunov, max form | unsupported | unsupported | **certified 1** | 1/2 | 1 |
| Godunov, min form (broken twin) | unsupported | unsupported | **inconsistent** | - | - |
| Lax-Friedrichs, `/(2*lam)` | not rewritten | outside: name `lam` | the same | - | - |
| Lax-Friedrichs times 1.01 (broken twin) | not rewritten | outside: decimal number | the same; since decimals are read, outside: name `lam` | - | - |
| Roe with Harten's fix, `/(2*delta)` | not rewritten | outside: name `delta` | the same | - | - |
| HLL middle state (broken twin) | not rewritten | outside: division by a formula | the same | - | - |
| HLL with one wave (broken twin) | not rewritten | outside: division by a formula | the same | - | - |
| wave propagation, 6 rows | not rewritten | outside: name `lam` (all 6) | the same | - | - |

**The last two columns** are CFL numbers `M dt/dx`, for states in `[-M, M]`. "General theorem" is `M/(L1 + L2)`, from the theorem
`threePointStep_mono` of a public Lean library (google-deepmind/formal-papers). It holds for every monotone three-point flux with
slopes at most L1 and L2. "Our exact limit" is Lean's answer in `runs.json`. The source, the quotes and the slopes are in
`GENERAL_THEOREM.md`. "-" means that we have no such number. Roe's flux without entropy fix is not monotone, so the theorem
does not apply to it.

- The slopes behind the general column are derived by hand and checked on grids (`slopes.py`). They are not proved in Lean. Our
  exact limits are proved in Lean.
- Our Rusanov flux uses the local speed `max(abs uL, abs uR)`. The library's Rusanov instance uses a constant speed. That is a
  different flux, and for it their theorem gives 1/2 on Burgers. Our 1/4 is their general theorem with our slopes, not a number they state.
- The gap is no weakness of their theorem. It is sharp for the class: above the bound some flux with these slopes fails.
- A pen-and-paper condition, with one supremum over the shared middle state, also gives 1/3, 1 and 1 for these monotone
  fluxes. We do not claim that condition. What we add: the program computes the number from the file, with a Lean proof that it
  is exact. For a broken flux the command also prints a failing pair of states: that pair is found and checked by exact
  Python, while Lean proves that one exists above the limit (`fails`).

**The 6 wave-propagation rows: the language is the limit, not the old script.** All six fluxes contain `lam`, and four
also use `minmod` and the outer states `uLL`, `uRR`. Our reader's formulas, the solver, and the statement itself know
only a flux `F(uL, uR)` that does not change with the step ratio. No rewriting script can remove that; it needs a new
statement. The reader stops at the first thing it cannot read, so only `lam` is reported.

**The two forms of Godunov's flux now get the same answer.** The solver takes `abs` and `max` of expressions linear in
the states, and then squares, sums and scales the pieces. The square form is written in that order. The max form takes
the maximum of two squares, and was `unsupported` until the rule above put it in an order the solver handles. Both are
certified at 1. The min form in place of the max form is wrong (at `u > 0` it gives 0, not `u^2/2`), and Lean now proves
that it is inconsistent.

Four strings changed their answer, all four on purpose, and no other did:

| string | files and rows | before | now |
|---|---|---|---|
| `max(max(uL, 0)^2/2, min(uR, 0)^2/2)` | 3 | unsupported | certified 1 |
| the same with `sqrt((a - b)^2)` written out | 6 | unsupported | certified 1 |
| `max(max(uL, 0)^2, min(uR, 0)^2)/2` | 1 | unsupported | certified 1 |
| the min form (broken twin) | 1 | unsupported | inconsistent |

We knew these strings when we wrote the rule. They are development inputs, not a test on unseen ones.

### Decimals and constant divisors: what we expected, and what came out

Written before the code was changed, but for the last column and the last paragraph. The formula parser is about to read decimals (`0.05`, `.5`, `2.`) exactly, and
division by any formula without a state that it can evaluate (`/(2*2)`, `/2^2`, `/0.5`, `/(1-3)`). We looked at the 42
strings recorded in `runs.json` (the 17 of the development set and the 25 others):

- One string has a decimal, Lax-Friedrichs times 1.01 (broken twin). It occurs in 4 files. It also has `/(2*lam)`.
- Every divisor in the 42 strings is a plain numeral, or contains `lam`, `delta` or a state. No string has a constant
  divisor of the new kind.

| string | files and rows | before | expected | found |
|---|---|---|---|---|
| `1.01*(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)` | 4 | outside: decimal number | outside: name `lam` | outside: name `lam` |
| the other 41 | 119 | see `runs.json` | the same | the same |

So we expect no new certified bound. The change is for fluxes that others write.

Found: what we expected, in all 123 files and rows. Coverage before and after is the same: 5 certified, 1 inconsistent
and 11 not handled in the development set, and 12 certified of the 25 others.

### Other strings in the repo

The repo has 25 more distinct strings outside `specs/` with PDE flux `u^2/2` or `u^2`. The old probe did not list them.
We do not call them unseen: they were in the repo while we wrote the reader. 12 are certified (five at 0, 1/3 for three
spellings of Rusanov, 1 for two of Engquist-Osher and two of Godunov; the full list is in `runs.json`), 2 are
unsupported, 1 is inconsistent, 3 have another PDE, and 7 are outside (4 `lam`, 3 `minmod`). Before the rule for two
squares, 10 were certified and 4 unsupported. The two that are left are `(uL^2 + uL*uR + uR^2)/6 - (uR - uL)/2` and
`(uL^2/2 + uR^2/2)/2 - ((uR - uL) + sqrt((uR - uL)^2))/2/8`. Both have a linear term beside the squares, and no maximum
of two squares.

Over all 123 files and rows of the 42 strings, no answer contradicts exact Python. In 21 files Lean certified a radius
and exact Python decided a claimed bound, and they agree in all 21.

### Seconds per file

Three runs each, one process at a time, on this 4-CPU VM, which other jobs share.

| file | answer | Lean process (s) | whole command (s) |
|---|---|---|---|
| (import only) | | 3.36, 3.03, 3.00 | |
| Engquist-Osher | 1 | 4.11, 4.03, 3.97 | 8.96, 9.00, 9.05 |
| Rusanov | 1/3 | 4.09, 4.19, 4.13 | 11.77, 12.10, 16.38 |
| Godunov, square form | 1 | 4.39, 4.21, 4.07 | |
| Roe without entropy fix | 0 | 3.76, 3.90, 3.86 | |
| Godunov, max form | 1 | 4.31, 4.27, 4.31 | |

These are the runs of the present reader. The runs before the last two spellings took 4.5 to 7.0 s per file in Lean, on a
busier machine (the import alone took 3.1 to 4.2 s then). We did not time the versions side by side.

The old route took 84 to 247 s per file. Inside the Lean time: the whole process, with start, imports, reading the bytes,
solving, the kernel's check and the axiom report. The command adds Python and the exact Python checks. Outside: compiling the modules once
(72.7 s and 75.2 s at the same time, then 7.9 s), and building Mathlib.

### Proven, tested, not covered

**Proven** (Lean, the three axioms above):
- for each file with a certified radius, that it is the sharp one in the sense of `SharpRadius` for the flux the reader
  finds in those bytes, that the flux is consistent, and that the PDE flux read is `u^2/2`;
- the answers "PDE flux is not u^2/2" and "inconsistent";
- that `toFlux`, with the rule for two squares in it, keeps the real value of a formula at every pair of states;
- that the `Expr` built for a decimal has the value of its digits, and the one built for a constant divisor has the value
  of the quotient (`decimal_meaning`, `divE_constant`). That the tokenizer cuts the bytes into the right digits is a
  definition, and is tested only.

**Tested**: the controls and changed files above, the 42 strings, the agreement with exact Python on 21 claims, and our
formula parser against Python's on 2,816 texts (next section).

**Trusted, not proved**:
- the reader's meaning of JSON and formulas. `read` and `Expr.meaning` *define* what the file says. That this is what a
  person or `physverify` reads there is tested only. This covers our parser for `max`, `min`, `abs`, the leading
  minus, decimals, constant divisors, `**` and longer `max` and `min`, compared with Python's;
- that a step is `u - lam (F(u, right) - F(left, u))` and the CFL condition is `lam |u| <= c`: definitions, to be read;
- the Lean kernel, and the compiled Mathlib we were given;
- `tools/sharp_bound.py`: it copies the bytes into a Lean file, reads back one line and checks the stamps (sha256 of the
  toolchain name and the sources) of the compiled modules. The stamps do not cover Mathlib or a compiled file that
  somebody replaced.

**Read past without a check**: the value of every known key but `pde`, `scheme` and `slug`, so `name`, `claims`,
`named_claims`, `params`, `test`, `source`, and in files with rows `format`, `shared`, `identities`, `solver_binding`,
`licensed_by` and the rows not asked for. They do not enter the theorem. The claims are checked by exact Python.

**Not covered**: fluxes with `lam`, a parameter, limiters or more than two states; numbers like `1e-3`; division by
a formula with a state, a root, `abs`, `max` or `min` in it; `abs`
or `max` of quadratic expressions, but for two squares with the same scale; any PDE but Burgers; `update` forms;
boundaries, floating point and time integrators other than one forward Euler step.

### Our parser against Python's

`check.py parser` asks Lean for the tree of each text and keeps it in `parsers.json`. `parsers.py` reads the same text with
`physverify/expr.py` and compares the two trees, and their values at 10 pairs of rational states, without rounding.

| texts | number | same tree | other tree, same values | both refuse | only Python reads | past Python's bounds, Lean reads |
|---|---|---|---|---|---|---|
| written by hand | 163 | 101 | 9 | 27 | 26 | 0 |
| generated (seed 2645) | 500 | 230 | 270 | 0 | 0 | 0 |
| the first 300 of these, one token damaged | 300 | 27 | 33 | 205 | 35 | 0 |
| decimals and constant divisors, by hand | 143 | 6 | 69 | 27 | 41 | 0 |
| the same, generated (seed 2648) | 500 | 33 | 295 | 0 | 172 | 0 |
| the first 300 of these, one token damaged | 300 | 4 | 28 | 222 | 46 | 0 |
| `**` and longer `max` and `min`, by hand | 110 | 55 | 4 | 36 | 13 | 2 |
| the same, generated (seed 2652) | 500 | 123 | 323 | 1 | 47 | 6 |
| the first 300 of these, one token damaged | 300 | 13 | 37 | 210 | 38 | 2 |

Two more outcomes are possible, a different value and a text inside Python's bounds that only Lean reads. Both are 0 in
every row.

The first six rows are the texts from before the last two spellings. Every text that Lean read then gets the same answer
now. Six of the others are read now: `x**2`, `x**2*y`, `x/2**2`, `x -y**1`, `max(x,y,0)` and a damaged text with a `min`
of three. One more, `-x**2 + ... /.0 ...`, is still refused, now for its division by zero and not as syntax.

| why Lean refuses what Python reads | by hand | damaged | numbers, by hand | numbers, generated | numbers, damaged | spellings, by hand | spellings, generated | spellings, damaged |
|---|---|---|---|---|---|---|---|---|
| syntax | 14 | 12 | 8 | 0 | 7 | 7 | 0 | 13 |
| unknown name | 5 | 14 | 2 | 0 | 8 | 2 | 0 | 12 |
| unknown function | 4 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| division by a formula | 1 | 9 | 15 | 0 | 5 | 2 | 0 | 8 |
| division by zero | 1 | 0 | 10 | 172 | 26 | 1 | 47 | 5 |
| number with an exponent | 1 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |

- **No text is read by both with different values.** This is a test on these texts, not a proof.
- "Other tree, same values" was looked at for the texts written by hand: a leading minus before a product or a
  quotient (Python reads `-x*y` as `(-x)*y`, Lean as `0 - x*y`), a decimal (a literal in Python, a quotient in Lean), and
  a constant divisor (its formula in Python, its value in Lean). For the generated and damaged texts of this kind we rely on
  the values.
- Only Python reads: a sign inside a product or doubled (`2*-x`, `--x`, `+x`), a power that is not a plain
  numeral, `x/-2`, numbers like `1e-3`, division by a formula, division by zero, `minmod`, `sin`, `exp`, `log`, `pi`,
  names with a digit or `_`, and a tab. Our reader refuses these, so they cost an answer and cannot make a wrong one.
- **Division by zero.** Python's parser reads `x/(1-1)`, and the failure comes only when it is evaluated. For each of the
  262 texts Lean refuses for this reason, Python's own tree divides by 0 at all 10 states. So 328 of the 500 generated
  texts with decimals are compared by value, not 500.
- **A sign is no longer a name in Python.** Before, `expr.parse("/")` was a variable called `/`, and 30 damaged texts were
  read that way. Now `physverify/expr.py` raises a `ValueError` there, and both parsers refuse the 30. On all 2,816 texts
  Python fails with no other error than `ValueError`. `tools/sharp_bound.py` and `python -m physverify.schemes` print
  `MALFORMED:` with the reason for such a file and exit with 3 (`tests/test_formula_errors.py`).
- **Python has a bound on nesting, 7, and Lean has none.** Ten texts are past it and Lean reads them:
  `max(x,y,0,1,2,3,4,5,6)`, `max(max(x,y,0,1,2),y,0,1,2)`, six generated and two damaged ones. Each argument after
  the second counts as one more level, as in the form written out. The command refuses such a file before Lean is asked.
- **A third reader**, written separately and built on Python's own syntax, read the same 2,816 texts. It gives no
  different value on any of them. What it accepts differs. It refuses 107 texts that Lean reads: 106 with a leading zero
  in a number (`03`), and one for the power 224. Lean refuses texts that it reads: a sign inside a product or an exponent
  (`x*-2`, `x**-2`), `x**(2)`, `x**2.0`, `max(x,y,)`, `1e-3`, and division by a formula. That reader is not in this folder,
  and `parsers.json` does not record this run.
- A root of a number that is not a square has no exact rational value. There both sides use the same rational stand-in.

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
3. Else **nobody**. In the cases 2 and 3 the reason for not using Lean is printed. For the flux
   `(uL^2 + uL*uR + uR^2)/6 - (uR - uL)/2`: the solver does not support this form of the flux.

A claimed bound is still checked by exact Python. If the two routes contradict each other (on the claimed bound, on
consistency, or on the PDE flux), the command prints `THE TWO ROUTES DISAGREE`, gives no bound and exits with 5. If
exact Python leaves a claim open and it is above the proven sharp bound, the claim is reported as failing and the exit code is
1. Other exit codes are those of `python -m physverify.schemes`. `--json` adds the key `sharp_cfl_bound`.

Existing verdicts do not change, and `python -m physverify.schemes` does not call the new route. For a file with a damaged
formula that command and ours print `MALFORMED:` and the reason, exit 3. For an input past the checker's size bounds they print
`NOT CHECKED:`, exit 3. Before, both ended in a traceback. Theories against data work as before, and a file that is neither still gives `MALFORMED`, exit 3.

**Limits.** A file with several rows is refused with exit 2 (`specs/generated` has one file per row; `run` itself takes
a row). The modules are not compiled by themselves: the command says which line to run. For another PDE the command says
that the sharp bound was not asked for. The route lives in `tools/`, so an installed package without the repo does not have it.

**Tested** (not proved) in `tests/test_sharp_bound.py`, which needs no Lean: the choice of the route, the refusals, the
disagreement, the reading of Lean's line, the copy of the bytes, the unchanged report, that
`runs.json` and `parsers.json` were made from these Lean sources, and that Python still reads the texts in `parsers.json` as Lean did.
