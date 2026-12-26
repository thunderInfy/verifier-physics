# Systems: shallow water

`physverify/schemes/systems.py` takes systems q_t + f(q)_x = 0. The only system so far is shallow water,
q = (h, m), m = h u, f(q) = (m, m^2/h + g h^2/2). Specs are in `schemes/systems/`:

```
"pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"],
        "parameters": {"g": "positive"}, "domain": {"h": "positive"}}
```

A scalar spec is the 1-component case; on all 17 scalar specs the system code returns the same consistency and
conservation verdicts as the scalar checks, and scalar specs still go through the scalar code.

| Spec | `hyperbolic` | `conservative` | `consistent` | `positive_depth_under_cfl` | `converges_to_riemann_solution` |
|---|---|---|---|---|---|
| Lax-Friedrichs | VERIFIED | VERIFIED | VERIFIED | VERIFIED | NOT_REFUTED |
| Rusanov, wave speed max(\|u\| + sqrt(g h)) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | NOT_REFUTED |
| BROKEN: pressure sign flipped, f2 = m^2/h - g h^2/2 | REFUTED (discriminant -4 at g = h = 1) | VERIFIED | VERIFIED | not claimed | not claimed |
| BROKEN: m_t + u m_x + h (u u_x + g h_x) = 0, LxF averaging | VERIFIED | REFUTED (exact periodic state) | UNKNOWN (no flux form) | VERIFIED (LxF depth update) | UNKNOWN |

The exact checks here assume g > 0 and h > 0 in every cell.

**System inputs.** Hyperbolicity, consistency and conservation require a nonempty list of distinct
state names. Domain constraints refer only to states. State names, positive symbolic parameters
(`pde.parameters`) and fixed constants (`params`) must be disjoint. The physical flux reads states
and parameters. Hyperbolicity reads the PDE alone and assumes positivity only where declared.

For consistency and conservation, each component `q` supplies interface names `qL`, `qR` and stencil
names `qm1`, `q0`, `qp1`. These names and `lam` are reserved against state and parameter declarations.
Numerical fluxes can read interface data, direct updates can read stencil data, and both can use
parameters and `lam`. Fixed constants are substituted before checking free variables. An unbound
input still counts under a zero factor or cancellation. A declared numerical flux takes precedence
over a direct update. The reader requires each flux list to match the state length. A direct update
with missing or surplus components gives `UNKNOWN` before componentwise algebra, even without
empirical claims. These checks are local to the system routes. The public reader and its refusal
of identically zero denominators still apply.

**Hyperbolicity.** A real 2x2 matrix has real, distinct eigenvalues exactly when tr(A)^2 - 4 det(A) > 0; for
shallow water the discriminant is 4 g h, certified positive by form. A refutation is an exact domain point
where it is <= 0. The test decides n = 2 only; for n > 2 it returns `UNKNOWN` (at single states, see "Stated wave
speeds" below). The eigenvalues u ± sqrt(g h)
are reported for information; no check depends on them.

**Conservation and consistency** work componentwise with the scalar telescoping argument.
To recover a flux from a direct update, the checker uses `qL` and `qR` for the two arguments of
each component `q`. These names are fresh because the input checks reserve them against declarations
and the update uses only stencil slots, parameters and `lam`. Substituting cell values for the two
arguments therefore leaves symbolic coefficients such as `_x_q` and `_y_q` unchanged.

`poly.py` handles 1/h
as a Laurent monomial. Division by a sum is outside this normal form. A caller may declare
variables positive on its domain; sqrt(p) is then accepted when p is non-negative by form, which is sound on
the domain and only there. With h not declared positive, Rusanov's consistency and conservation return
`UNKNOWN` (tested). The centred quasi-linear terms u_i (m_{i+1} - m_{i-1}) + m_i (u_{i+1} - u_{i-1}) telescope
(a discrete product rule), so that update is in flux form and is `VERIFIED` conservative; the broken spec uses
h_i ((u^2)_{i+1} - (u^2)_{i-1}), which does not telescope.

**Explicit shallow-water fluxes.** When the polynomial check cannot decide consistency or conservation,
`schemes/sw_flux.py` can verify that row for a two-component numerical flux on real states (h, m) with
h > 0 in every cell and common g > 0. Both order-1 specs in `specs/shallow-water/` (Roe and HLL) pass
both checks. These are exact Python results for the written formulas. Neither requires a CFL bound.

First the checker establishes that the expressions have a real value throughout this domain. It walks the
physical and numerical fluxes and the expressions in `claims` before any cancellation, even under a zero
factor. It checks every radicand is nonnegative and every divisor is nonzero. In HLL the minimum s1
includes a − b and the maximum s2 includes a + b, where a is the Roe velocity and
b = sqrt(g (hL + hR)/2) > 0. Hence s1 − s2 ≤ (a − b) − (a + b) = −2b < 0. Both rows record this bound.

- For conservation the checker matches each component of the actual update to
  q_i − lam (G_i − G_{i−1}), with G_i = F(q_i, q_{i+1}) and spatially constant real lam = dt/dx.
  On a finite periodic grid of N ≥ 1 cells, shifting i by one permutes the indices modulo N.
  The two sums of interface fluxes are equal, so the total change in each component is zero.
- For consistency it sets the left and right states equal to q, then replaces structurally identical
  roots and extrema by shared symbols. Both components of F(q,q) − f(q) must have zero numerator in
  exact rational arithmetic. A nonzero numerator in those symbols leaves the row `UNKNOWN` because
  distinct symbols can still represent equal values. Adding 1 to the momentum flux alone leaves
  conservation `VERIFIED` and makes consistency `UNKNOWN` on both specs.

These checks leave hyperbolicity separate. They neither establish positive depth after a step nor compare
the formulas with solver code. The sole named claim in each order-1 spec concerns depth.

**Inputs to the depth step.** The shallow-water checks require exactly one symbolic parameter,
positive `g`. Fixed constants cannot shadow `g`, `lam`, `h`, `m` or the interface and stencil copies of `h` and `m`.
This prevents a substitution from changing the step while the CFL still uses the original inputs.
Both the exact depth check and the empirical Riemann study inspect the original flux expressions
after fixed constants are substituted. The physical flux may read `h`, `m` and `g`. A written
two-point numerical flux may read only `hL`, `mL`, `hR`, `mR`, `g` and `lam`. Both routes also
require two updates using only the three pairs of step-n stencil values, `g` and `lam`.

Expansion alone loses the distinction. A stray `h0` in a numerical flux survives expansion as a
legal stencil input, even though the interface has no centre cell. Such a flux gives `UNKNOWN`
for exact depth and both empirical rows, even under a zero factor. A direct three-point update
can use `h0` freely. For example, adding `100*h0*mR` to the Lax-Friedrichs depth flux gives an
invalid interface. Writing its expanded trees directly as the update gives an exact depth
refutation. With `0*h0` added to the momentum flux instead, the direct update verifies exact depth.

The exact route additionally requires exactly the positive-depth domain with unrestricted momenta.
It applies these checks in the direct LP entry point used by `tools/sign_cover.py` and again before
trying witnesses or a citation.

**A real vector step.** A depth proof needs both updated components to be real for all admissible
inputs. The guard checks each expression before cancellation, including operands of zero powers
and products. It can use the polynomial normal form when all divisors (including bases of negative
powers) are nonzero monomials after reduction in positive inputs. Alternatively it proves signs
directly on the expression tree, including the HLL gap above. A real square root may be irrational.

A refutation needs a real vector step on the proposed grid. For the LP search and supplied R3,
take exactly three physical cells `a,b,c`, with one ghost copying the adjacent cell at each end.
The copies preserve positive depth and the state CFL. For either component without a general
domain proof, replay its written expression in fractions on **all three** stencils `aab`, `abc`
and `bcc`. Separately, replay the middle depth, its reported value, positive inputs and all three
CFL inequalities. The middle depth alone must be nonpositive. The constructed pinned Roe witness
below uses three periodic cells and has a general domain proof for both components.

For example, at state CFL 11/10 the search on the non-conservative update finds
`g = lam = 1`, depths (121/1000000, 121/100, 121/1000000) and momenta (−r, 0, r) with
r = 131769/1000000000. The middle depth becomes −10769/1000000000. Adding either
`sqrt(1 + 3*m0/r)` or `sqrt(1 - 3*m0/r)` to momentum leaves that depth unchanged but fails
at one end, so the exact row is `UNKNOWN`. For `sqrt(3*(mp1-mm1)/r - 2)` the radicands are
1, 4, 1. That witness survives on the stated grid. Longer constant runs can introduce `aaa`
or `ccc`, and periodic closure changes the edge stencils. The control fails in both settings.

**Depth positivity, exact (`depth_positivity_exact`, equivalent).** The check certifies one induction step: if
g > 0, h_j^n > 0 and lam(|u_j| + sqrt(g h_j)) <= c at the three stencil cells, then h_i^{n+1} > 0. Induction
over n gives h > 0 at every step from positive data as long as the CFL condition holds at each step. Method:
split every |x| into sign cells (32 for Rusanov, 1 for LxF), keep z_j = lam sqrt(g h_j) as a variable with only
z_j > 0 (forgetting z_j^2 = lam^2 g h_j: a weaker hypothesis over more variables, so a certificate still
decides the claim), and certify each coefficient of h_i^{n+1} = sum_j c_j h_j non-negative by an affine Farkas
identity found by an exact LP and replayed in the normal form. `REFUTED` needs an exact positive stencil state
within the bound whose step gives h <= 0. `positive=` only ever sees g, the step-n depths and lam (a test spies
on every call); h^{n+1} is never declared positive. A domain that does not state h > 0 (wet/dry) is
`NOT_APPLICABLE`.

| Scheme | c = 1/2 | c = 9/10 (claimed) | c = 1 | c = 101/100 | c = 1001/1000 | c = 10001/10000 |
|---|---|---|---|---|---|---|
| LxF | VERIFIED | VERIFIED | VERIFIED | REFUTED | REFUTED | UNKNOWN (search grid too coarse) |
| Rusanov | VERIFIED | VERIFIED | VERIFIED | REFUTED | REFUTED | REFUTED |

With this CFL number, lam·max(|u| + sqrt(g h)), the sharp bound for both schemes is 1. The non-conservative
spec has the LxF depth update, so its depth positivity is also `VERIFIED`.

**PyClaw's order-1 Roe and HLL (specs/shallow-water/, `schemes/sw_lean.py`).** Both fluxes divide by square
roots (sqrt(hL) + sqrt(hR), the Roe sound speed sqrt(g (hL + hR)/2)), so the LP above returns `UNKNOWN` ("division
by a square root"). On that row only, `sw_lean.depth_positivity_exact` tries the following routes.

- A supplied witness. R3 of research/milestone-sw/SCOPE.md: stencil h = (49, 289, 961), u = (-155/2, -155/2, 31/2),
  g = 1, dt/dx = 2/189, with state CFL numbers 169/189, 1, 93/189. It is replayed in Fractions from the spec's own
  depth update on the original Roe spec (every square root is of a rational square) and needs a claimed
  CFL of at least 1. These are cells 0–2 of the four-cell periodic research run, whose fourth cell
  has h = 289 and u = 0. The three-cell grid with copied ends has the same two middle faces. The Roe step gives
  h_1 = -121/400, so the Roe spec is `REFUTED`, and the row says "supplied (SCOPE.md R3)": the witness was found by
  hand, not by a search here. On the HLL spec R3 gives h > 0 and nothing is refuted.
  The claim refuted here assumes positive depths only. If every pair of neighbours also satisfies
  u_R − u_L < 2(√(g h_L) + √(g h_R)), one step in exact arithmetic has an exact state CFL limit, about 0.885433:
  [a separate Lean proof](../research/next-paper/roe-limit-lean/RESULTS.md), not a verdict of the checker. R3 meets that
  condition too, and its state CFL 1 is above the limit.
- A constructed witness for rational 0 < C < 1 on the pinned order-1 Roe flux with efix off. The checker
  matches both components of the PDE and numerical flux by parsed expression trees. It requires exactly
  the positive h and g domain, state (h,m), no parameter substitutions and no alternative update.
- A Lean citation, for HLL only. `VERIFIED` covers one step in real arithmetic. With positive input depths,
  g > 0, lam > 0 and state CFL ≤ 1, every updated depth is strictly positive. This theorem does not guarantee
  strict positivity of the rounded binary64 update. In [one binary64 replay](../research/milestone-sw/HLL_FLOAT.md)
  on the documented build, PyClaw accepted an HLL step at extreme velocity and depth ratio
  and returned `h'[1] = 0.0`. The same inputs give `h'[1] ≈ 1.85e-15` in real arithmetic.
  The row requires the pinned HLL flux (`sw_lean.PINNED`,
  equal as parsed expressions, no params) and a claimed CFL of at most 1. `lean/PhysVerify/ShallowWaterHLL.lean`
  must declare `pyclaw_hll_depth_pos` together with `hll_depth_pos` and `hll_speed_le_state`, with no sorry, admit or
  axiom. As with `courant.lean_citation`, the Lean build checks the proof, and we trust that the theorem states this
  claim. The measured registry now accepts all three names. The Roe spec never takes this route.

The file's text is not enough on its own (`schemes/lean_cite.py`, 2026-12-18). The row also needs the registry of
the measured Lean store the paper reads (`paper_numbers.MAIN_STORE`) to hold all three names under
`registry.citations`, each accepted by the kernel, under the full name the file declares and with only the standard
axioms (propext, Classical.choice, Quot.sound). A measured run writes that block: `measure_lean.py registry`, whose
registry.lean ends with a `#print axioms` line for every cited name a file under lean/PhysVerify declares, then
`ingest-registry`. `carry` refuses a changed list of cited names, and the store's key covers lean/, so the gate does
not let a store older than the file stand. `#print axioms` shows the proof is complete and what it rests on. It says
nothing about whether the statement is the claim; that part is still trusted as above. A store without the block, or
with any of the names missing, not accepted or resting on sorryAx, leaves the row `UNKNOWN` with the name and the
store in its detail.

**When evidence runs out.** Only an eligible pinned HLL step missing citation evidence
awaits the Lean theorem. A different flux or a larger bound is outside that theorem. A failed
certificate, incomplete real-domain argument or inconclusive rational replay leaves the exact
row `UNKNOWN` unless another route succeeds. A known denominator zero keeps its existing
precedence. Failure to evaluate a root exactly says nothing about the sign of the updated depth.
The empirical row can still inform a named verdict within its own scope.

The [R3 interval experiment](../research/milestone-sw/R3_ROOTS.md) also treats the spelling
`sqrt(g*(hL+hR))/sqrt(2)`, whose intermediate roots can be irrational even though the ratio
equals the original Roe speed term. The [modified Rusanov experiment](../research/milestone-sw/RUSANOV_IRRATIONAL.md)
encloses negative middle depths on three periodic cells with a different viscosity. These research
calculations use outward bounds on the center updates. Production witness replay uses fractions
and needs exact rational values for the trees it evaluates. Neither experiment changes a spec,
a pin or the claim.

**CFL on the physical grid.** For lam = dt/dx, the verifier uses the state CFL,
`lam·max_j(|u_j| + sqrt(g h_j))`. On a periodic grid of N ≥ 1 cells, define the wave CFL
(SCOPE.md gap 4) over the N physical faces, with cell indices modulo N and p ranging over both waves.

    nu = lam·max_{0 ≤ k < N, p} |s_p(q[k], q[k+1])|.

In real arithmetic with positive input depths, g > 0 and lam > 0, each Roe or HLL speed has
magnitude at most the larger of the two adjacent values of `|u_j| + c_j`, where `c_j = sqrt(g h_j)`.
Thus the wave CFL is at most the state CFL for both schemes. In particular, state CFL ≤ 1 implies
wave CFL ≤ 1. `hll_speed_le_state` proves this implication for HLL.

On the physical periodic grid, the HLL wave CFL equals the state CFL in real arithmetic.
Periodic closure includes both faces of every cell j. Einfeldt's speeds satisfy `s1 ≤ u_j − c_j`
at its right face and `s2 ≥ u_j + c_j` at its left face. Hence the maximum absolute wave speed
is at least `|u_j| + c_j` for every j, giving the reverse inequality.

On a three-cell stencil, the HLL wave CFL over the central cell's two faces is at most the
three-state CFL and can be strictly smaller. For `g = h_j = 1`, `u = (4, 0, 0)` and `dt/dx = 1/5`,
the speed pairs are (1, 3) and (−1, 1), giving a two-face wave CFL of 3/5. The closing face
from the last cell to the first has speeds (−1, 5), so the periodic wave CFL and state CFL are both 1.

R3 has state CFL 1 and Roe nu = 181/189. R2 has Roe nu = 1/2 but state CFL 6760/6529, so R2 at that
step cannot refute the state CFL 1/2 claim.

**PyClaw's local CFL.** On the order-1 Python path with two ghost cells per side, PyClaw
solves N+3 Riemann pairs. Number them from j = 0, with pair j on padded columns (j, j+1).
Without a capacity term, the loop takes both signs of each speed scaled by lam ≥ 0. Thus
the local CFL passed to `update_global_max` is lam times the largest absolute wave speed
over j = 0,…,N+1. Pair j = 0 counts even though it updates only ghosts. PyClaw solves
j = N+2 but omits it from both this reduction and the order-1 update.

[PERIODIC_STEP.md](../research/milestone-sw/PERIODIC_STEP.md) gives the composition argument
by hand for the first serial order-1 periodic Python step. Under the other assumptions there,
keeping the data and padded buffer undisturbed after fresh setup suffices for the local CFL
to equal nu. The two periodic fills, at setup and at step entry, make pair j represent the
face with left cell (j−2) mod N. For N = 1 the first fill copies the cell into the inner
ghosts and the second reaches the outer ghosts. Pairs j = 2,…,N+1 cover every physical face
once, so the extra pairs j = 0,1 duplicate faces and leave the maximum unchanged.
The mathematical HLL equality on the physical grid requires no setup assumption.

For example, take one cell at rest with g = 1 and dt/dx = 1/10. Set up with h = 49, then
change the physical depth to 1 before the first step. The padded depths at solve entry are
`[49, 1, 1, 1, 49]`. Pair j = 0 has Roe speeds (−5, 5) and HLL speeds (−7, 5), giving local
CFLs of 1/2 and 7/10 respectively. The physical face pairs (1, 0) with itself, giving speeds
(−1, 1) and CFL 1/10 for both solvers. Only j = 1,2 update the physical cell, and both have
zero fluctuations, so it remains (1, 0).

This first-step argument is separate from the single-interface `sw_interface` check. It makes
no claim about arbitrary runs, later steps, global CFL history, step acceptance, binary64 or Lean.

**What follows at later steps?** `depth_positivity_exact` checks one spec update in real
arithmetic. To reuse a `VERIFIED` result, show that each accepted step uses that update
and meets its input hypotheses. The empirical `depth_positivity` row covers only tested runs.

For HLL, a [separate hand proof](../research/milestone-sw/HISTORY.md) covers one pinned serial
Python first-order periodic `evolve_to_time` call in real arithmetic. Under the linked assumptions,
with positive initial depths and wave CFL limit 1, depths remain strictly positive
after every finite prefix of attempts ending in acceptance or adaptive rollback.
A [fixed-step rejection](../research/milestone-sw/ATTEMPTS.md) raises an exception and leaves
the possibly negative trial visible. Reaching the target time is not guaranteed.

The checker accepts one-step Roe witnesses with positive depths even if an exact fan is dry.
With positive depths only, [no positive CFL bound is safe](../research/milestone-sw/ROE_CFL.md) (by hand). With wet
exact fans at both faces of a cell, one step has [an exact state CFL limit, about
0.885433](../research/next-paper/roe-limit-lean/RESULTS.md) (proved in Lean, in real arithmetic, separately from the
checker). More than one step is a different question.
Now require positive initial depths and initially wet exact fans at every face, including closure
(`u_R − u_L < 2(√h_L + √h_R)`). Use the pinned first-order Python Roe update in real arithmetic on a
finite periodic grid with `efix=False`, g = dx = 1, no sources or capacity scaling, and
dt ≥ 0 with state CFL ≤ 1/2 on each input. Hand proofs give strict positivity for
[any finite horizon on one or two cells](../research/milestone-sw/ROE_TWO_CELLS.md)
and [two steps on every grid](../research/milestone-sw/ROE_HALF.md). A
[three-cell interval certificate](../research/milestone-sw/ROE_LATER.md) shows negative depth
at step three.

In the [adaptive Roe example](../research/milestone-sw/ROE_OUTPUTS.md), targeting .205 alone
gives negative depth in cell 1. Prescribing .1025 first with the same solver clips step two
and gives positive depth at .205. The finite binary64 replay reproduces both certified signs
but gives no rounding guarantee.

**Constructing a Roe stencil.** For the claimed bound C, start at (r,b) = (7,5) and advance to
(3r + 4b, 2r + 3b). Take the first pair satisfying 2(U + 1) ≤ C D, where

    U = r b (r − 1)              D = b (r − 1)² (r + 1) / 2
    h = (1, 1, r²)              m = (−U, −U, rU)
    g = 1                       lam = 2/D.

The recurrence preserves r² − 2b² = −1, so the unequal interfaces have mean depth b².
Their Roe velocity is zero and their speeds are ±b. The repeated state has zero fluctuations
and gives the maximum speed U + 1 in both CFL conventions. At the expanding interface from cell
1 to cell 2 (indices start at 0), the left-going depth fluctuation is
((r + 1)U − b(r² − 1))/2 = D. This predicts h′₁ = 1 − lam D = −1.
For C = 1/2 the first pair is (41,29), lam = 1/487200 and the maximum state CFL is 47561/487200.
The illustrative (7,5) step at lam = 1/422 uses a different choice of lam.

The formula only proposes the three periodic cells. Before reporting `REFUTED`, the checker replays
the parsed depth update with `systems._replay_depth`, requiring positive lam, g and all three input
depths, each state CFL within C and the exact reported depth. It checks each printed CFL against the
state and requires complete divisor evidence. The claim ranges over all positive input depths.
Here u₂ − u₁ = (r + 1)b(r − 1) > 2(1 + r), so the exact Riemann fan has a dry middle.
These inputs lie outside the subclass in which every exact interface solution stays wet.
We attribute no positivity guarantee to the solver.

**Search budget.** For rational 0 < C = p/q < 1 the checker tries at most 52 pairs, counting
(7,5) as pair 1. It compares 2(U + 1)q ≤ pD exactly and stops at the first match. Each comparison
costs more as the input bit lengths grow. The witness integers stay bounded (r < 10^40 even at
pair 52, so D and rU are below 10^160). There is at most one replay. If no pair qualifies,
`depth_positivity_exact` reports `UNKNOWN` due to the candidate budget. This gives no assurance
of positive depth. The general input and printing limits still apply.

The former 128-bit limit on the reduced denominator admitted bounds down to 1/(2^128 − 1).
All of the first 51 values of 2(U + 1)/D exceed that bound and the 52nd falls below it.
The new budget therefore preserves the largest stencil of the earlier search while allowing
larger denominators. See [the family and its derivation](../research/milestone-sw/ROE_CFL.md).
At `8df972ed` the checker supplied only R3 for C ≥ 1.

For example, change only `claims.riemann.cfl` in the Roe spec to the rational string for
C = (2^128 − 1)/2^128. With the default dt/dx values and `riemann_grids=(10, 20)`, the empirical
`depth_positivity` row is `NOT_REFUTED`. The exact row replays (7,5) at lam = 1/360 and gives
`REFUTED`, so the named claim `positive_depth_under_cfl` is now `REFUTED` (exact).

**Denominator evidence.** For `depth_positivity_exact`, `schemes._settled` requires evidence covering
every written nonconstant denominator. Both Roe witnesses supply exact values at both interfaces and all three cells.
The HLL citation uses positivity of depths, their square roots and sums, and the bound on s1 − s2 above.
For `consistency` and `conservation`, `_settled` requires a `VERIFIED` row with the matching explicit flux
method and a nonempty reason for each denominator, with exactly the keys of the partial-domain check.
The flux audit also compares the divisor expressions themselves. A replayed zero still takes precedence.

`tests/test_sw_verdicts.py` checks the depth verdicts and exercises the citation with a temporary file and
a fake store. Separately, `tests/test_sw_spec_fidelity.py` compares both components of the spec update
with the vendored step in exact arithmetic on 296 Roe and 295 HLL corpus cases and six constructed stencils,
including the largest pair in the search.
These tests support correspondence with the solver only on the exact inputs checked.

**Depth positivity and the Riemann solution, empirical (necessary).** Two Riemann problems on [0, 1], g = 1,
transmissive boundaries: the dam break h = 2 | 1, u = 0 (Stoker solution), and a near-dry double rarefaction
h = 1, u = -3/2 | 3/2 with exact middle depth 1/16. Each runs at two dt/dx values, one incommensurate, on
N = 100 to 800, against the exact Riemann solver. `depth_positivity` requires min h > 0 at every step with the
observed CFL number at most the claimed 0.9; a run past the bound is outside the claim and counts as
`UNKNOWN`. `riemann_l1` requires the L1 error of (h, m) on the last two grids to fall at observed order >= 0.3.

Lax-Friedrichs and Rusanov converge at observed orders 0.68 to 0.80 on all eight runs (`NOT_REFUTED`), with min h
0.034 to 0.047 on the near-dry case and observed CFL at most 0.833 (printed by
`uv run python -m physverify.schemes schemes/systems/*.json`).

The dam break never comes near h = 0, so only the near-dry case tests positivity empirically. The
non-conservative scheme goes past the CFL bound and blows up on the near-dry case, so both of its studies are
`UNKNOWN`. On the dam break alone its observed order falls from 0.52 to 0.23 between N = 800 and 3200, which
looks like convergence to the wrong shock, but the error has not settled by the 10% rule. A spec whose PDE flux
writes a denominator other than h is not taken for the shallow-water flux, and its Riemann studies are
`UNKNOWN` (the exact Riemann solver is for shallow water only).

**Stated wave speeds (`schemes/wavespeeds.py`).** A system spec can state its wave speeds,
`"wave_speeds": ["m/rho - a", "m/rho + a"]`, with multiplicity. `wavespeeds.at_state(spec, state)` compares them with
df/dq at one rational state, in fractions, for any number of components. With sL = min(0, smallest speed) and
sR = max(0, largest), the two-wave HLL flux has viscosity Q(lam) = ((sL + sR) lam - 2 sL sR)/(sR - sL) on a wave of
speed lam. That Q must not be negative is a known condition (Einfeldt 1988). If the fan is built from only some of the
stated speeds, list those in `"fan_speeds"`. The rows are:

- `real_speeds`: REFUTED (not hyperbolic) if an eigenvalue is not real; it says when df/dq is defective.
- `wave_spectrum`: REFUTED if the product of (x - s_i) is not the characteristic polynomial. It names the stated speeds
  that are not eigenvalues and counts the real ones missing.
- `wave_bracket`: WARNING if a true speed lies outside [sL, sR]. This refutes nothing: with speeds ±1/2 and the fan
  [-1/4, 1/4], Q = 1/4 and SSP-RK3 at dt/dx = 1.6 is stable, though forward Euler at 1.6 is not.
- `hll_viscosity`: REFUTED if Q < 0 on a true speed, with the state, the speed (or its isolating interval) and the sign.
  Otherwise there is no refutation from Q, which is not a stability statement.
- `hll_step`, only if a stepper and dt/dx = r are given. Forward Euler is stable on a wave iff r lam² <= Q and r Q <= 1
  (derived in the module), decided at irrational speeds too. SSP-RK3 is decided at rational speeds, else UNKNOWN.

A pass is TESTED: it holds at that state only, for the linear system with frozen coefficients, and for the two-wave HLL
flux only. Local Lax-Friedrichs has Q >= 0 always; Roe and other fluxes are not checked. A stated speed that is irrational
at the state is refused. No named claim and no command uses these rows yet.

**Not carried over from the scalar case.** Tadmor's entropy test (it needs vector entropy variables and an
entropy-conservative flux defined by a line integral) is not ported. Monotonicity has no direct analogue for
systems, and the Crandall-Majda route does not apply; invariant domains take its place, of which positivity of
h is checked and the Riemann-invariant bounds are not.
