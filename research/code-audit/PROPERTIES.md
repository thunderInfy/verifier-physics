# Code audit pilot: the properties, fixed before the run

This file is committed before the tool exists and before any property is evaluated on the four files. All four
files were studied by us earlier, so they are development cases: we already know that S1 can go unstable and that one
stated eigenvalue of S2 is wrong. Nothing here may be called a blind test or a discovery by the tool. If a statement
below has to change later, the change goes in a dated section at the end, with the reason.

## Objects

The reader gets a C file and a mapping that names functions and says which states are admissible. It returns
formulas over the real numbers (every C `double` operation is read as the exact real operation):

- `f(U)`: the flux, n components, parameters P fixed.
- `mu_1(U) .. mu_n(U)`: the stated wave speeds.
- `s1(UL,UR)`, `s2(UL,UR)`: the two outer speeds the interface function uses.
- `L(UL,UR)`, `R(UL,UR)`: the left and right fluctuations (the interface update).

`A(U)` is the Jacobian of the extracted `f`, by symbolic differentiation. The solver's own Jacobian, comments,
theorem names and proofs are not read. The solver's validity functions are used only to reject witnesses.

**Admissible** means our own condition, written in the mapping: density > 0, pressure > 0, gamma > 1 for the gas
systems (S2, S4); speed of light > 0 (S3); lapse > 0, c > 0, 0 <= chi <= c, 0 <= gamma <= c (S1).

## Statements

Each is for all admissible states (UL and UR both admissible, same parameters).

- **(a) Jacobian and true speeds.** `A(U)` and its characteristic polynomial `p_U(x) = det(x I - A(U))` are computed.
  The true wave speeds are the roots of `p_U` with multiplicity. This is a derivation, not a claim about the code,
  so its verdict is only DERIVED or UNKNOWN.
- **(b) Stated speeds.** `p_U(x) = (x - mu_1(U)) ... (x - mu_n(U))` as polynomials in x. This is equality with
  multiplicity.
- **(c) Viscosity.** First, form: `R - L = [(a+b)(f(UR)-f(UL)) - 2ab(UR-UL)]/(b-a)` with `a = min(0,s1)`,
  `b = max(0,s2)`, that is, the update is the two-wave scheme with those outer speeds. Second, sign: with
  UL = UR = U, every true speed x at U that is real has `Q(x) = [(a+b)x - 2ab]/(b-a) >= 0`. This concerns frozen
  coefficients (a small wave on a constant state). It is not a statement about nonlinear runs.
- **(d) Consistency.** `L(U,U) = R(U,U) = 0`. So `f(UL) + L` and `f(UR) - R`, the two forms of the interface flux,
  both equal `f(U)`.
- **(e) Conservation.** `L(UL,UR) + R(UL,UR) = f(UR) - f(UL)`.

(b) and (c) are reported apart. A wrong stated speed need not make a run unstable.

Side conditions of every statement: each denominator is nonzero and each square root has a non-negative argument.
These must be shown too, for all admissible states, before VERIFIED is used. If they are not shown the verdict is
UNKNOWN with the missing condition named.

## Verdict words

- **VERIFIED**: shown for all admissible states of the extracted formulas, over the reals, side conditions included.
  It is not a statement about floating-point arithmetic.
- **TESTED**: checked at finitely many states, which are counted.
- **REFUTED**: an exact rational witness is given, and a second, separate computation agrees with it.
- **UNKNOWN**: everything else, with the reason.

The extraction itself is TESTED (against the compiled C), never VERIFIED.

## Extraction test

Every mapped function is evaluated by the extracted formula in double arithmetic and by the compiled C, on the same
inputs. For every `fmin`, `fmax`, `fabs` the test counts the inputs with first argument smaller, larger, and equal
(for `fabs`: negative, positive, zero). Each of the three counts must be positive or the shortfall is reported, with
the reason if a case cannot happen. Ties UL = UR and zero speeds are included on purpose.

## Witnesses

1. All values are rational and exactly representable in double. The search goes from simple to less simple values and
   takes the first hit.
2. The witness satisfies the file's own validity functions (called in the compiled C, result reported) and our
   admissibility condition. Both, because a shipped check can be too weak (energy > 0 without pressure > 0).
3. The violation is reported next to the rounding error at that size. Below 1e-6 relative it does not count as a
   counterexample to the code.
4. A second path rechecks it from the numbers alone: values of the compiled original functions, and a separate exact
   computation. If the paths disagree the verdict is UNKNOWN.
5. A Lean file states the failure from the extracted formulas and proves it. Standard axioms only, no
   `native_decide`, no `sorry`. For (b): the two polynomials in (b) differ. For (c): a true speed with Q < 0.

## Reproductions

1. First, without a driver: a C program calls the original compiled function at the witness and prints its value next
   to the correct one.
2. Second, a time-stepping run where the failure could matter. The driver is ours, not the solver's, and the output
   says so. It prints the CFL number (with the true and with the stated largest speed) and runs the same driver on a
   known-good case as control. "Visible" means a perturbation of size 1e-6 grows by more than 1000 times in the run
   while the control's does not grow by more than 10 times.
3. If no consequence is visible, the report says so and gives only the number.

## Controls

At least six faults are planted in copies of the good files: a sign, a dropped term, a swapped speed, a wrong factor,
a repeated or missing eigenvalue, a wrong fluctuation. For each we report which property catches it, or that it is
missed. The unmodified good files must give no REFUTED.
