# Exact flux checks on the two shallow-water specs

At `7d2fb2f8`, both functions in `physverify/schemes/systems.py` stop with
`UNKNOWN` and the exact detail **“division by a square root”** on each spec.
The script prints those four calls first. Both functions try to normalize the
full two-state flux or update before using its special structure.

Run from the repository root with `uv run python research/milestone-sw/flux_probe.py`
(we set `UV_OFFLINE=1`). The run exited 0. These are research results only.

| Spec in `specs/shallow-water/` | Row | Production | Probe for h | Probe for m |
|---|---|---|---|---|
| `broken-shallow-water-roe-order1.json` | consistency | UNKNOWN | zero numerator | zero numerator |
| same | conservation | UNKNOWN | update matches | update matches |
| `shallow-water-hll-order1.json` | consistency | UNKNOWN | zero numerator | zero numerator |
| same | conservation | UNKNOWN | update matches | update matches |

## Domain first

We require an explicit two-component numerical flux, state `[h,m]`, exactly
`h > 0` and `g > 0`, and arbitrary real momentum. The PDE flux uses only
`h,m,g` and the interface flux only `hL,mL,hR,mR,g`. No parameter substitutions,
update inputs or additional scheme fields. The domain is inhabited, for example
at unit depth and gravity with zero momentum. Names and CFL data supply no
evidence. Consistency is relative to the supplied PDE flux, here
`(m, m²/h + g h²/2)`.

`systems.read` parses without simplification. We visit every child before its
parent, including both factors of a zero product and the internals of speed
expressions. We also visit the guard's parseable claim expressions as closed
expressions. We accept rational literals, declared variables, negation,
addition, subtraction, multiplication, division, squares and square roots in
the expanded AST. Other operations (including negative powers), stray symbols,
unknown signs at obligations and unsupported inputs give undecided.

Write `a = (mL/√hL + mR/√hR)/(√hL + √hR)`, `b = √(g(hL+hR)/2)`,
`uJ = mJ/hJ`, `cJ = √(g hJ)` for J = L, R. Let `s1` be the minimum of
`a+b, a-b, uL+cL, uL-cL` and `s2` the maximum of `a+b, a-b, uR+cR, uR-cR`.
These abbreviations describe the output. The checker has no speed or
denominator table.

| Distinct divisors inspected | Where | Justification |
|---|---|---|
| h, hL | both | positive depths |
| hR | HLL | positive depth |
| √hL, √hR | both | roots of positive depths |
| √hL + √hR | both | sum of positives |
| 2b | Roe | product of positives |
| s1 − s2 | HLL | at most −2b < 0 by the matched pair below |
| 2, 5 | both | positive constants, including the Riemann data fractions |

After the walk, the nonconstant divisor trees coincide with the values from
`schemes._denominators`, **6/6 Roe, 7/7 HLL**. The guard omits nonzero constants
and indexes by text. Our proof uses structural `E` keys throughout and checks
every occurrence independently of that inventory.

The script prints every distinct radicand and reason (5 Roe, 12 HLL).
Both specs use hL, hR and g(hL+hR)/2, all positive by the domain and closure
under positive sums, products and quotients. HLL also uses g hL and g hR,
both positive. All remaining radicands are squares of real differences and
can be zero. Roe has two, comparing a−b and a+b with zero. HLL has seven
distinct squares from comparing the common a±b pair, each local uJ±cJ pair,
the two inner minima, the two inner maxima, and each of s1 and s2 with zero.

The parser expands min/max as `((x+y) ∓ √((x−y)²))/2`. We reconstruct with
`expr.piecewise` and require equality of the entire tree. For the gap we
descend only through minima on the left and maxima on the right. A leaf
`sub(a,b)` and a matching `add(a,b)` with structurally identical operands and
previously established b > 0 give

    s1 − s2 ≤ (a − b) − (a + b) = −2b < 0.

This works at equal and unequal states. It needs no sign for a or momentum.

## Two separate certificates

**Consistency.** Only after the domain check, substitute the same h,m for
both states. In each difference `F_k(q,q) − f_k(q)`, replace roots and
recognized extrema by opaque variables shared by structurally equal trees.
The fresh names are outside the allowed input names. `defined._nf` computes
a rational numerator and denominator over exact fractions. A zero polynomial
numerator suffices because the real substitutions satisfy all original
division requirements. A nonzero formal residual gives only undecided.
As a check by hand, both Roe jumps vanish. HLL's intermediate numerator
becomes `(s1−s2)q`, so the intermediate state is q and both corrections vanish.

**Conservation.** We compare the actual reader output for each k with the tree

    q[k,0] − lam * (F_k(q[0],q[p1]) − F_k(q[m1],q[0])).

Both interfaces use the declared component with all four variables shifted.
This transfers the domain proof to both copies. For any finite periodic grid
of N ≥ 1 cells at the current step, with common g, positive cell depths,
real momenta and spatially constant real lam = dt/dx, set
`G_i = F_k(q_i,q_{i+1})` with indices modulo N. The summed change is
`−lam (Σ_i G_i − Σ_i G_{i−1}) = 0` because subtracting one permutes the indices.
There is no CFL restriction or division by lam. No next-step positivity is
assumed. Roe's R3 depth failure is compatible with both identities.

## Controls and limits

All 17 in-memory controls per spec passed. The assertions check each component
or the reason for refusal.

- Adding 1 to the momentum flux leaves only momentum consistency undecided.
  Adding `√(g hL) − √(hL g)` does too, despite being zero over the reals.
  Multiplying the flux by `(hL+hR)/(hR+hL)` passes both checks with a new divisor.
- Replacing mm1 by mp1, flipping the outer sign, or replacing lam by 1 in
  the parsed momentum update each loses only its conservation match. Even
  some conservative variants can fail this sufficient structural test.
- Removing either strict domain declaration or supplying only an update
  blocks both rows.
- Zero multiples of a removable `(hL−hR)/(hL−hR)` pole, `√(−hL)`, a stray
  symbol under min, log, and a negative power all block both rows.
- Three more zero terms divide by unsafe gaps. With a max nested under the
  left min, both sides can equal hL at mL = 0. With different centers take
  mL = hL and mR = −hL. With width `√(mL²)` take mL = 0. Each is refused.

The probe trusts parsing, substitution, Python structural equality, the sign
and extremum rules, and the private rational normalizer. It caps each flux
string at 8192 characters and each expanded tree at 30000 nodes, and inherits
the parser and algebra limits including `defined.LIMIT` (4000 terms).
There is no sampling, independent proof replay or Lean check. The argument
concerns these real-valued formulas. Equivalence to PyClaw's fluctuation
update in [SCOPE.md §a](SCOPE.md), floating-point behavior, boundary handling
in an implementation and depth preservation are separate questions.

**Production estimate.** Roughly 150–200 lines plus focused tests seem
worthwhile for an explicit-flux fallback on undecided systems. Reuse the
bounded rational helper behind a small supported interface. Share the
pre-cancellation domain walk and issue per-row denominator evidence.
Both rows quantify over all states. The partial-domain guard would still
downgrade a bare success because some divisors lie outside its monomial rule.
Extend its settlement path narrowly for these certificates, checking structural
coverage before rendering witness text and preserving the zero-state guard.
Keep existing general update and refutation paths. This probe changes no verdict.
