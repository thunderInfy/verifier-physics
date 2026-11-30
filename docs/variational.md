# Variational integrators, update maps and kernels

Run: `uv run python -m physverify.variational benchmark/variational/ benchmark/kernels/`.

Three file kinds share the expression syntax: `variational` (a discrete Lagrangian), `update_map` (an explicit
map) and `kernel` (a straight-line program); formats in `physverify/variational.py` and `kernel.py`. For all
three:

- the domain `D` is chosen by the claim's author, `h > 0` is always added, and every theorem covers only
  trajectories or orbits that stay in `D`;
- a `VERIFIED` statement requires `D` to have a rational point and every expression to be junk-free (`physOK`:
  no division by zero, no root of a negative) on `D`;
- the claim file is serialized to Lean literally, and that printer is trusted;
- the Lean modules (`Discrete`, `Update`, `UpdateOrder`, `Kernel`) have no `sorry`, no `native_decide` and
  only the axioms `propext`, `Classical.choice`, `Quot.sound`.

## Discrete Lagrangians

`L_d(q0, q1; h)` approximates the action over one step; its discrete Euler–Lagrange equations
`DEL = D2 L_d(q_{k-1}, q_k) + D1 L_d(q_k, q_{k+1}) = 0` define the integrator (Marsden and West, Acta Numerica
2001).

| Claim | Meaning | Decided by |
|---|---|---|
| `del_equations` | the claimed update is the DEL of `L_d` | Lean |
| `discrete_momentum_conserved` | `J(q0, q1)` is constant along DEL solutions, exactly. The name is historical: any `J` with `J(q1, q2) − J(q0, q1)` in the ideal of the DEL expressions on `D` is certified, Noether momentum or not | Lean |
| `consistent_order_p` | the DEL is consistent with the continuous EL of `L` to order at least `p` | exact Python |
| `exact_order_p` | order at least `p` and not at least `p + 1` | exact Python |

Lean (`lean/PhysVerify/Discrete.lean`):

- `DEL_bridge`: where `L_d` is differentiable at both pairs (`StepOK`), the symbolic `DEL` equals `realDEL`,
  built from Mathlib derivatives.
- `del_verified_meaning`: at every step whose triple is in `D`, the real DEL equations hold iff the claimed
  update holds (certificate `DEL = C · (lhs − rhs)`, `det C ≠ 0`). `del_refuted_meaning`: a rational triple in
  `D` where one holds and the other does not.
- `dmomentum_meaning`: from the identity `J(q1, q2) − J(q0, q1) = Σ_k μ_k · DEL_k` on `D` (multipliers
  existentially quantified), along every discrete trajectory whose triples all lie in `D` and satisfy the real
  DEL equations, `J(q_N, q_{N+1}) = J(q_0, q_1)` for every `N`, with no `O(h^p)` error.
- `dmomentum_refuted_meaning`: a rational triple in `D` satisfying the real DEL equations, with `RegularStep`
  (`∂DEL/∂q2` has non-zero determinant there, checked exactly), on which `J` changes.

Exact Python (label `exact (Python)`): the order check expands `(1/h)·DEL + EL` exactly in rationals along a
Taylor polynomial centred on the middle level. `consistent_order_p` is `VERIFIED` when the coefficients of
`h^0 … h^{p−1}` vanish identically; `exact_order_p` also needs the `h^p` coefficient not to vanish; `REFUTED`
reports the offending coefficient with a rational point. Only polynomial `L_d` and `L` (division by monomials
allowed) are handled; `sqrt` gives `UNKNOWN`. A verdict whose spec divides by `h` or a variable names the
denominators it cancelled.

Assumed, not proven:

- That `q2` is locally the unique step from `(q0, q1)` under `RegularStep` is the implicit function theorem,
  which is not formalised. A `REFUTED` momentum is a statement about one regular three-level trajectory.
- The Taylor step behind the order check (the expansion gives the coefficients exactly and the remainder is
  `O(h^{p+1})`) is not proven in Lean.
- Energy is not in scope: `L_d` has no time-translation symmetry. The midpoint oscillator's quadratic form is
  `VERIFIED` only because the linear step has determinant 1; the same claim for the nonlinear trapezoidal
  quartic oscillator is `REFUTED`.

## Explicit update maps

The update is a list of steps on the state `z = (q, p)`, each a simultaneous assignment; later steps read what
earlier ones wrote. Claims: `update_conserves` (`J(Φ(z)) = J(z)` on `D`; no variational structure assumed) and
`update_conserves_order_p` (the coefficients of `h^0 … h^p` of `J(Φ(z)) − J(z)` vanish: order at least `p`, per
step).

Lean (`Update.lean`, `UpdateOrder.lean`):

- `update_conserves_meaning`: along every orbit whose points `z_0 … z_{N−1}` lie in `D`, `J(z_N) = J(z_0)`
  exactly. `update_refuted_meaning`: a rational `z ∈ D` whose orbit changes `J` at its first step; `Φ` is
  explicit, so no regularity condition is needed.
- Order claims are decided in exact Python first (a map that divides by a non-monomial gives `UNKNOWN`), then
  replayed; a replay changes the label from `exact (Python)` to `proven (Lean)`, never the verdict.
  `VERIFIED`: the judge puts the polynomial quotient `R = drift / h^{p+1}` in the statement and Lean proves
  `J(Φ(z)) − J(z) = h^{p+1}·R` on `D`; a wrong `R` does not check. `update_order_meaning`: where `|R| ≤ M`,
  `|drift| ≤ M·|h|^{p+1}`; `order_drift_compact`: some `M` works on every compact set. `REFUTED`: a rational
  `z`, a `k ≤ p` and a polynomial `S` with `S(0) ≠ 0` and drift `t^k·S(t)` for every `h = t ∈ (0, 1)`;
  `update_order_refuted_meaning`: the drift at `z` is not `O(h^{p+1})` as `h → 0⁺`.

Limits:

- Nothing is proven about orbits. A drift bound over `N = T/h` steps would need the orbit to stay where `R` is
  bounded, which Lean does not know; the theorem is per step.
- Not replayed (label stays `exact (Python)`): an `R` with a negative power of a variable, and a `REFUTED`
  claim whose domain has an atom other than `h > 0` that mentions `h`. No bench row is in either case.
- The routing (which certificate to try) is exact Python.
- The judge composes the steps into one `Φ` by substitution in Python, and Lean sees only `Φ`: that
  composition is trusted (`tests/test_update_conserves.py` checks it on rational numbers). Kernels remove this
  trust.

## Kernels

A kernel is one time step as an ordered list of assignments `x := e` to state variables or temporaries, with
no loops, branches, arrays or pointers. The program is serialised node for node into Lean, where its meaning
is `exec`, and printed as C by `physverify/kernel_c.py`, one statement per assignment. Claims as for update
maps.

Lean (`Kernel.lean`): `exec` runs the assignments in order and leaves unwritten variables unchanged, so the
sub-steps are composed by Lean. Junk-freeness is per step (`ExecOK`), so a dead temporary `t := 1/(w − w)`
keeps a kernel from being `VERIFIED` (tested). `kernel_conserves_meaning` and `kernel_refuted_meaning` are the
orbit statements of update maps for `exec`. Order claims are decided in Python on the map composed by
`kernel.compose`, and the replay (`kernel_order_meaning`, `kernel_order_refuted_meaning`) checks the drift
identity against `exec` itself, so the composition only proposes `R`.

| Piece | Status |
|---|---|
| `exec` semantics, conservation along orbits, the per-step drift identity | proven (Lean) |
| order claims over a time T (orbits) | not claimed |
| JSON-to-Lean serialisation of the program, `D` and `J` | trusted (literal printer) |
| C path: the printer, the C compiler, IEEE double arithmetic | empirical (differential test); untrusted |

Lean proves the semantics of the program, not of the compiled C. A `VERIFIED` kernel says the real-number
program conserves `J` exactly; the doubles the C computes conserve it only up to rounding. The differential
test (`tests/test_kernel.py`; skipped without `cc`) compiles the step with `cc -O2 -std=c99 -ffp-contract=off`,
runs 8 or 200 steps from dyadic start values, and checks that every step is bit for bit equal to a Python
double evaluation in the same operation order, and that the final state is within a relative 1e-12 of the
exact rational orbit (measured: 3e-17 to 1.4e-15). A printer that swaps two assignments is caught at the first
step (tested).

## Benches

`benchmark/variational/` (9 integrators with 24 claims, 5 update maps with 14) and `benchmark/kernels/` (the
five maps in program form and two trap kernels; 19 claims).

- Traps on discrete Lagrangians: an explicit-Euler update claimed as the DEL of the rectangle rule; a
  wrong-sign cross product and linear momentum under a central potential; an `L_d` that breaks the rotation
  symmetry of `L`; exact order 1 claimed for the Störmer–Verlet DEL of the rectangle rule (it is exact order
  2); order 2 claimed for the rectangle rule with a position-dependent mass.
- Update maps: for `V = k|q|⁴/4`, explicit Euler does not conserve the angular momentum (order 1, not 2);
  symplectic Euler and Störmer–Verlet conserve it exactly. For the oscillator, symplectic Euler conserves
  `H − h w² p q/2` exactly and `H` to order 1 only. The implicit midpoint rule for the linear case is an
  explicit rational map that conserves `H`; its order claim is `UNKNOWN` (the map divides by `4 + h²w²`).
- The step-order trap: `q := q + h p; p := p − h∇V(q)` looks like explicit Euler written sequentially but is
  the adjoint symplectic Euler method (the kick reads the new `q`). It conserves the angular momentum, and the
  oscillator's exact invariant becomes `H + h w² p q/2`. Explicit Euler as straight-line code needs a
  temporary.

Recorded runs with Lean on a 2-CPU VM; the tables are printed by the command at the top:

| Run | Result | Labels |
|---|---|---|
| `benchmark/variational/` | 38 claims: 23 VERIFIED, 13 REFUTED, 2 UNKNOWN, 0 not as expected; 138 s | `proven (Lean)`, except the 11 decided `consistent_order_p` / `exact_order_p` rows, which are `exact (Python)` |
| `benchmark/kernels` and the five maps | 33 claims (19 kernel, 14 map), 0 not as expected; every map verdict equals its program-form verdict | `proven (Lean)`, except the one `UNKNOWN` |

Tests: `tests/test_variational.py`, `test_update_conserves.py`, `test_update_order.py`, `test_kernel.py` (no
Lean). With Lean, `tests/test_lean.py` applies each meaning theorem to a generated statement and checks that
corrupted or junk multipliers, a junk `J = H + 1/(w − w)`, a junk kernel step and a wrong `R` are rejected.
Timings: [lean-certificates.md](lean-certificates.md#costs).
