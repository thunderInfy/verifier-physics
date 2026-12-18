# Inferring a sharp monotonicity CFL

This standalone experiment asks for the largest admissible bound from a
two-state flux. It recovers **1/3** for the local-speed Rusanov example in
[`rusanov.tex`](../../papers/sclit-2027/rusanov.tex) and **1** for both Burgers
Godunov and Engquist–Osher. All arithmetic uses Python fractions. There is no
cutoff search, catalogue, consistency check, or claim of novelty.

## Reproduce from the repository root

Use Python 3.11+ with the repository available locally. These commands run
offline without project installation. Each command stands alone given the
files written by earlier commands.

```bash
uv run --offline --no-project python -B research/numspec-sharp/test_sharp.py -v
uv run --offline --no-project python -B research/numspec-sharp/example.py local > /tmp/w1861-local.json
uv run --offline --no-project python -B research/numspec-sharp/sharp.py infer /tmp/w1861-local.json --json > /tmp/w1861-cert.json
uv run --offline --no-project python -B research/numspec-sharp/sharp.py check /tmp/w1861-local.json /tmp/w1861-cert.json
uv run --offline --no-project python -B research/numspec-sharp/sharp.py witness /tmp/w1861-local.json /tmp/w1861-cert.json 1/2 2 > /tmp/w1861-pair.json
uv run --offline --no-project python -B research/numspec-sharp/sharp.py replay /tmp/w1861-local.json /tmp/w1861-pair.json 1/2 2
```

Omit `--json` for a checked summary. Replace `local` with `godunov` or
`engquist-osher` for the other inputs and use e.g. `7/6 2` for their witness
and replay commands. Parameters are `c lambda`, each an integer or fraction.
`example.py` explicitly deletes `claims.monotone_cfl` from
[`local.json`](../../papers/sclit-2027/local.json). For the other examples
it substitutes only the name, PDE and scheme from
[`godunov.json`](../../specs/generated/burgers/godunov.json) or
[`engquist-osher.json`](../../specs/generated/burgers/engquist-osher.json)
into that empty-claims template. Discovery reads only the resulting spec.
The original paper file as input to `infer` must fail.

### Results

The intervals are extrema of **branch partials of P** on closures of
full-dimensional cells. They include one-sided limits. Counts exclude
duplicate branches from identically zero guards.

| Flux or control | Full | Thin | x | y | z | Radius |
|---|---:|---:|---|---|---|---:|
| Local Rusanov | 32 | 0 | [0,2] | [−3,0] | [0,2] | 1/3 |
| Godunov | 12 | 12 | [0,1] | [−1,0] | [0,1] | 1 |
| Engquist–Osher | 8 | 0 | [0,1] | [−1,0] | [0,1] | 1 |
| Local viscosity multiplied by 11/7 | 32 | 0 | [0,20/7] | [−33/7,0] | [0,20/7] | 7/33 |
| Central average | 1 | 0 | [−1/2,1/2] | [0,0] | [−1/2,1/2] | 0 |
| `(abs(uL)-abs(-uL))*uR` | 4 | 12 | [0,0] | [0,0] | [0,0] | ∞ |

For the commands above, the certificate is about 9 KiB. At λ = 2 and
c = 1/2 the generated inputs are (7/40, −19/80, 7/40) and
(7/40, −17/80, 7/40). The update drops from −133/3200 to −153/3200.
The tests also cover c just 10⁻⁶⁰ above finite radii, two distinct bad
outer signs, an oblique tie at |y| = 2|z|, malformed specs, and mutations of
the certificate and pair. A grid test checks cover and polynomial agreement
on all 125 triples from {−1, −1/3, 0, 1/3, 1} for each of the three schemes.

## Exact scope

The spec has exactly a string `name` (ignored), `pde = {"flux":"u^2/2"}`,
`scheme = {"numerical_flux": ...}`, `named_claims = ["monotone_under_cfl"]`
and `claims = {}`. Extra restrictions, parameters, duplicate JSON keys,
other PDE spellings and even a null bound are refused. No projection or
deletion takes place in `infer` or `check`.

`fragment.py` types the [repository parser](../../physverify/expr.py) output
before cancellation. The only variables are uL and uR, of degree one.
Rational literals have degree zero, with literal zero compatible with any
degree. Negation preserves degree, addition and subtraction require like
degrees, products add degrees up to two, and divisors must be nonzero
literals. A zero factor gives compatible zero. Squares take degree one
or compatible zero. The only root is sqrt(L²) = |L| with L piecewise
linear homogeneous. This also handles the parser's expansions of linear
min/max and nested absolute values. Require degree two or compatible zero
at the root. These rules ensure continuity, totality and positive homogeneity,
including on ties. Variable divisors even under cancellation, discontinuous
guards and comparisons of quadratics lie outside this experiment.

The source limit is 512 characters. Repository parser limits and a maximum
of 256 raw sign masks apply. Cost grows exponentially in the number of
distinct absolute values and vertex enumeration tries triples of facets.
Very large rationals can reach Python integer conversion limits. A refusal,
failed identity or resource failure gives no radius.

## Why the threshold is sharp

For each real c ≥ 0 and each real λ > 0 let B = [−c/λ,c/λ]³. With
Hλ(a,b,d) = b + λ(F(a,b) − F(b,d)), the claim for c is

```
∀ λ > 0, ∀ u,v ∈ B, u ≤ v componentwise → Hλ(u) ≤ Hλ(v).
```

Both evaluations recompute the flux. B is nonempty and c = 0 is automatic
on the singleton. For c > 0 put p = (x,y,z) in [−1,1]³ and s = c.
Positive homogeneity gives

```
P(p) = F(x,y) − F(y,z)
Hλ((c/λ)p) = (c/λ) H_s(p),    H_s(p) = y + s P(p).
```

The same positive scale preserves input and output order.

### Cells and lower bound

Expand P with shared subexpressions. For each assignment of signs to
absolute values in postorder, replace |L| by σL and impose σL ≥ 0 using
the earlier replacements. Store only the plus choice when L vanishes
identically for this branch. The resulting closed convex cells include the
six box inequalities. Induction through the expression gives agreement
on each cell, including equality in any guard, and choosing actual signs
covers the cube. The linear guards are recovered at the three unit vectors.
The branch quadratic extends to all space, so evaluating that **fixed**
polynomial at the same vectors and their pairwise sums gives its Hessian
exactly by polarization. If P(p) = pᵀAp/2 then ∇P = Ap.

Every cell contains the origin. A cell with all nontrivial inequalities
strict somewhere is full-dimensional. Conversely, a nonempty positive
combination of its rows identically zero forces every participating row to
be tight everywhere on the cell. Such a thin cell lies in a proper plane.
The union of the full closed cells covers the cube since it is closed and
contains the dense subset off those finitely many planes. This handles
coordinate lines lying entirely in ties.

Let mᵢ be the minimum of (Ap)ᵢ across the full cells. On these cells the
least partials of H_s are s mₓ, 1 + s mᵧ and s m_z. Thus use

```
R = 0         if mₓ < 0 or m_z < 0
    −1/mᵧ     otherwise if mᵧ < 0
    ∞         otherwise.
```

For 0 < c ≤ R all three partials are nonnegative. Intersect a coordinate
segment with the finite closed convex cover. Split at the interval endpoints.
Each subsegment lies in a cell and the quadratic difference is its length
times the midpoint partial. The subsegment inequalities join because the
formulas agree at shared endpoints. Increasing the coordinates in sequence
stays in the box. This proves the lower direction including any finite R.

### A decreasing pair for every real c > R and every real λ > 0

Select a bad outer coordinate if present, else the central coordinate i.
Use its certified minimizing vertex v, a strict interior point g of the same
cell, and D(p) = [i = y] + c (Ap)ᵢ. Even when v lies on a tie we have
m = −D(v) > 0 for the chosen polynomial. Set

```
t = m / (2 (m + |D(g)|))
w = (1−t)v + t g
h = min over rows r(p) = b + a·p with aᵢ ≠ 0 of r(w)/(2 |aᵢ|).
```

Here 0 < t ≤ 1/2, w is strict, and affinity gives D(w) ≤ −m/2.
The box supplies rows for the minimum, so h > 0. Both w ± h eᵢ retain
at least half of every slack. The exact quadratic difference is
H_s(w + h eᵢ) − H_s(w − h eᵢ) = 2h D(w) < 0. Multiply both states by c/λ
to obtain the ordered physical inputs. This proves failure for **each**
larger bound at **each** positive step ratio. A thin branch alone provides
no such g. For instance the last control in the table is identically zero
even though a thin branch gives a negative x partial at (0,1,0).

## Evidence and trust boundary

* `infer.py` enumerates vertices by intersecting triples of planes as in
  [the existing checker](../../physverify/schemes/checks.py). The vertex
  average is strict exactly for full cells since each nontrivial row must
  be positive at some vertex there. It uses
  [exactlp.py](../../physverify/schemes/exactlp.py) for sparse Farkas
  multipliers and thin-cell dependencies. No LP correctness assumption is
  needed for accepted evidence.
* `verify.py` re-expands the supplied flux, requires the exact set of masks
  and checks all records without the solver. Rows are ordered 1+x, 1−x,
  then likewise y and z, then nonzero signed guards in postorder.
  Multipliers map zero-based row indices to positive rational strings.
  A `thin` record must give a nonempty combination equal to zero. Otherwise
  `inside` must be strict and `bounds` lists min/max for x, y, z in order.
  Each entry supplies a feasible vertex v with three independent active
  normals and a combination equal coefficientwise to ±((Ap)ᵢ − (Av)ᵢ),
  positive sign for a minimum. This proves both attainment and the bound.
  Replay derives R and checks the stored radius and flux text.
* `witness` computes both outputs from the branch matrix and calls
  `replay_pair`. The latter checks parameters, both boxes, order, outputs
  and strict decrease from the original flux AST using
  [replay.py](../../physverify/schemes/replay.py). Standalone `replay`
  needs neither a certificate nor the sign expansion. The two stdlib-only
  scheme modules load directly to avoid the package's optional imports.
* These are exact Python checks on finite data and individual rational
  instances. Discovery and certificate checking share parsing, typing,
  splitting and polarization. Bugs there can compromise a universal
  answer. The real quantified argument above is mathematical reasoning.
  No Lean check was run.

### Remaining work for Lean

1. Connect typed expressions and box semantics to an independent target,
   including c = 0, homogeneity and normalization at arbitrary λ. The
   [prior bridge](../next-paper/independent-target/full/) handles a
   particular flux and positive c.
2. Prove branch agreement, guard and Hessian reconstruction, exhaustive
   sign splitting and preservation of closed cover after thin-cell removal.
3. Replay the rational identities over the reals. Adapt the existing
   [Farkas emitter](../../physverify/schemes/lean_planner.py) and line
   gluing argument to the unit cube and parametric s, including the zero
   and infinite cases.
4. Prove the vertex-to-interior construction, slack bounds, symmetric
   difference and scaling of both states uniformly in c and λ. This would
   replace reliance on a separately supplied witness family for each flux.
