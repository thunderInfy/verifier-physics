# The spec format of the reconstruction checker

A spec is one JSON object in one file: a `reconstruction` object (the formulas) and a list `claims` (what is
said about them). `physverify.reconstruction.check(spec)` returns an object with one key, `claims`: a list with
one result per entry of the spec's `claims`, in order, each `{"claim", "verdict", "reason", ...}`. A verdict is
one of three words:

| Verdict | Meaning |
|---|---|
| `VERIFIED` | the claim is proved for everything it quantifies over (every smooth f of the regime, all data, every polynomial), in exact rational arithmetic |
| `REFUTED` | the result holds an exact counterexample: derivatives of one f, a datum, a polynomial |
| `UNKNOWN` | not decided: the entry is malformed (the reason starts with "bad spec:"), or the case is outside what the checker decides ([section 4](#4-invalid-specs-and-undecided-ones)) |

There is no `NOT_APPLICABLE` and no empirical word: nothing here is a float study, and a claim is one decision,
not a combination of check rows. There is no schema: a field is read when a claim needs it. The reading of each
claim name is in [claim-kinds.md](claim-kinds.md), layer `reconstruction`. The scheme checker has another
format: [spec-format.md](spec-format.md). The checks are described in [reconstruction.md](reconstruction.md)
(not part of the writer's files); what a writer needs from that page is repeated here.

Everything here is true of commit dbcf669 of main, called the pin below ([section 7](#7-true-of-commit-dbcf669)).
Where the pin answers wrongly, the answer is described as it is and marked "a fault of the pin".

Command line: `python -m physverify.reconstruction <spec.json>` prints a table for a spec whose claims are all
order claims (1.1); on any other claim it ends with `KeyError: 'regime'`. The other variants have
`python -m physverify.cellaverage`, `python -m physverify.eno`, `python -m physverify.limiter`. All four exit
with status 1 unless every claim carries an `expect` equal to its verdict, or `"confidence": "unsure"`
(section 3). So for a spec without `expect` the status is 1 and every row is flagged, whatever the verdicts:
the status then says nothing about the spec.

Tagged blocks are tested (`tests/test_reconstruction_spec_format_doc.py`): `json spec` gives the verdicts in
the comment under it, one per claim in order; `json invalid-spec` raises what its comment says; the `expr`
blocks go through the readers of section 2.

## 1. Top-level fields

<!-- top-level:begin -->
| Field | Type | Required | Meaning | Read by |
|---|---|---|---|---|
| `reconstruction` | object | yes, when a claim of the layer is present | the formulas; its fields depend on the claim kind (1.1 to 1.4) | every claim |
| `claims` | list of objects | yes | the claims to judge, one entry each ([section 3](#3-the-claims-list)) | `check` |
<!-- top-level:end -->

No other top-level field is read. Fields that specs commonly carry and that change nothing:

<!-- not-read:begin -->
`name`, `kind`, `source` at the top level; `why` in a claim entry
<!-- not-read:end -->

The variant is fixed by the claim kind, not by a field: each claim reads the fields of its own variant from
the one `reconstruction` object and ignores the rest. An unknown field at any level is ignored without a
message: a misspelt optional field is an absent field.

<!-- reconstruction-keys:begin -->
| Field | Type | Required | Meaning |
|---|---|---|---|
| `reconstruction.data` | string | yes (1.1) | what the stencil values are of the function f. `"point_values"`: v_k = f(x_i + k dx). `"cell_averages"`: v_k is the average of f over [x_i + (k - 1/2) dx, x_i + (k + 1/2) dx] |
| `reconstruction.target` | string | yes (1.1) | what is approximated at x_i + s dx. `"value"`: f there. `"primitive"`: h there, h the function whose average over a cell of width dx is f; with `"point_values"` only |
| `reconstruction.point` | number s | no, default `"1/2"` (1.1) | the point x_i + s dx |
| `reconstruction.candidates` | list of formulas | yes (1.1) | the candidate values q_k, in the stencil variables (2.2) |
| `reconstruction.weights.kind` | string | yes (1.1) | `"linear"`, `"js"`, `"z"` or `"m"`: how the weights omega_k are formed |
| `reconstruction.weights.d` | list of numbers | yes (1.1) | the linear weights d_k, one per candidate |
| `reconstruction.weights.beta` | list of formulas | for `js`, `z`, `m` | the smoothness indicators beta_k, one per candidate, without eps |
| `reconstruction.weights.q` | integer >= 1 | for `js`, `z`, `m` | the power q in the weights |
| `reconstruction.weights.tau` | list of two integers | for `z` | `[i, j]`, two distinct candidate indices counted from 0: tau = abs(beta_i - beta_j) |
| `reconstruction.degree` | integer >= 0 | yes (1.2, 1.4) | the degree k of the polynomials |
| `reconstruction.values` | object, name to pair | yes (1.2) | the named linear functionals: `[j, y]` is p_j(y), `[j, "avg"]` the cell average of p_j; j an integer cell offset, y a number in [-1/2, 1/2] |
| `reconstruction.update` | formula | yes (1.2) | the new cell average, in the names of `values` and `lam` (2.3) |
| `reconstruction.hypotheses` | list of formulas | yes (1.2) | the quantities assumed to lie in [m, M], in the names of `values` |
| `reconstruction.order` | integer >= 1 | yes (1.3) | k: the stencils have k points |
| `reconstruction.selection` | `"eno"` or `{"fixed": r}` | yes (1.3) | the ENO choice, or the stencil {i - r, ..., i - r + k - 1} for every cell i, r an integer with 0 <= r <= k - 1 |
| `reconstruction.tie` | string | no, default `"left"` (1.3) | `"left"` or `"right"`: the side taken when the two differences are equal in absolute value; read with `"eno"` only |
| `reconstruction.theta` | list of strings | yes (1.4) | the terms of theta, a non-empty subset of `"1"`, `"upper"`, `"lower"` |
| `reconstruction.extrema_over` | `"cell"` or list of numbers | yes (1.4) | the set S over which M_x = max p and m_x = min p are taken: the cell, or points y in [-1/2, 1/2] |
| `reconstruction.center` | `"avg"` or number | no, default `"avg"` (1.4) | the centre a of the scaling: the cell average of p, or p(y0) |
<!-- reconstruction-keys:end -->

### 1.1 WENO-type reconstructions (`reconstruction_order_p`)

The stencil values v_k sit at x_i + k dx. The reconstruction is R = sum_k omega_k q_k with

- `linear`: omega_k = d_k / sum_j d_j (`beta`, `q`, `tau` and the claim's `eps` are not read);
- `js`: alpha_k = d_k / (eps + beta_k)^q, omega_k = alpha_k / sum_j alpha_j;
- `z`: alpha_k = d_k (1 + (tau / (eps + beta_k))^q), tau = abs(beta_i - beta_j), then normalised;
- `m`: the `js` weights w_k mapped by g_k(w) = w (d_k + d_k^2 - 3 d_k w + w^2) / (d_k^2 + w (1 - 2 d_k)), then
  normalised.

eps is not written in a formula: it is a key of the claim. The claim is about the error E as dx -> 0, T being
the target: form `point`, E = (R - T) at x_i + s dx; form `flux_difference`, E = ((R - T) at x_i + s dx -
(R - T) at x_i + (s - 1) dx) / dx, the second from the same formulas on the stencil shifted one cell to the
left. `VERIFIED` means E = O(dx^p) for every smooth f in the regime: order at least p, so a smaller p is
verified too. With `"point_values"` and `"primitive"`, the flux difference is the error of the finite-difference
scheme's approximation of f'(x_i).

The regime is a condition on f at the grid point x_i (the place of `v0`), whatever the data, the target and the
form. `"generic"`: f'(x_i) != 0. `"critical"` with `n_cp` = n: f' = ... = f^(n) = 0 at x_i and f^(n+1)(x_i) != 0.
With `"primitive"` and `flux_difference` it is still f, the function of the point values (not h), and still
x_i: the shifted reconstruction uses the same f under the same condition. So the critical point is at the
centre of the first stencil and one cell to the right of the centre of the shifted one, and `"generic"` says
nothing about the shifted stencil beyond f'(x_i) != 0.

The block below has three claims in the generic regime and then, at a simple critical point (`n_cp` 1), for
each form and for eps = 0, eps = 1e-6 and eps = dx^2, the largest p that is verified and p + 1, which is
refuted and carries `"expect": "REFUTED"`.

```json spec
{"name": "WENO5-JS, finite-difference flux form: generic regime, then the order reached at a simple critical point",
 "reconstruction": {"data": "point_values", "target": "primitive", "point": "1/2",
  "candidates": ["(2*vm2 - 7*vm1 + 11*v0)/6", "(-vm1 + 5*v0 + 2*vp1)/6", "(2*v0 + 5*vp1 - vp2)/6"],
  "weights": {"kind": "js", "d": ["1/10", "6/10", "3/10"], "q": 2,
   "beta": ["13/12*(vm2 - 2*vm1 + v0)^2 + 1/4*(vm2 - 4*vm1 + 3*v0)^2",
            "13/12*(vm1 - 2*v0 + vp1)^2 + 1/4*(vm1 - vp1)^2",
            "13/12*(v0 - 2*vp1 + vp2)^2 + 1/4*(3*v0 - 4*vp1 + vp2)^2"]}},
 "claims": [
  {"claim": "reconstruction_order_p", "p": 5, "regime": "generic", "eps": {"c": "1e-6", "m": 0}},
  {"claim": "reconstruction_order_p", "p": 6, "regime": "generic", "eps": {"c": "1e-6", "m": 0}, "expect": "REFUTED"},
  {"claim": "reconstruction_order_p", "p": 5, "form": "flux_difference", "regime": "generic", "eps": "0"},
  {"claim": "reconstruction_order_p", "p": 5, "form": "point", "regime": "critical", "n_cp": 1, "eps": "0"}, {"claim": "reconstruction_order_p", "p": 6, "form": "point", "regime": "critical", "n_cp": 1, "eps": "0", "expect": "REFUTED"},
  {"claim": "reconstruction_order_p", "p": 5, "form": "point", "regime": "critical", "n_cp": 1, "eps": {"c": "1e-6", "m": 0}}, {"claim": "reconstruction_order_p", "p": 6, "form": "point", "regime": "critical", "n_cp": 1, "eps": {"c": "1e-6", "m": 0}, "expect": "REFUTED"},
  {"claim": "reconstruction_order_p", "p": 5, "form": "point", "regime": "critical", "n_cp": 1, "eps": {"c": "1", "m": 2}}, {"claim": "reconstruction_order_p", "p": 6, "form": "point", "regime": "critical", "n_cp": 1, "eps": {"c": "1", "m": 2}, "expect": "REFUTED"},
  {"claim": "reconstruction_order_p", "p": 3, "form": "flux_difference", "regime": "critical", "n_cp": 1, "eps": "0"}, {"claim": "reconstruction_order_p", "p": 4, "form": "flux_difference", "regime": "critical", "n_cp": 1, "eps": "0", "expect": "REFUTED"},
  {"claim": "reconstruction_order_p", "p": 5, "form": "flux_difference", "regime": "critical", "n_cp": 1, "eps": {"c": "1e-6", "m": 0}}, {"claim": "reconstruction_order_p", "p": 6, "form": "flux_difference", "regime": "critical", "n_cp": 1, "eps": {"c": "1e-6", "m": 0}, "expect": "REFUTED"},
  {"claim": "reconstruction_order_p", "p": 5, "form": "flux_difference", "regime": "critical", "n_cp": 1, "eps": {"c": "1", "m": 2}}, {"claim": "reconstruction_order_p", "p": 6, "form": "flux_difference", "regime": "critical", "n_cp": 1, "eps": {"c": "1", "m": 2}, "expect": "REFUTED"}]}
```
<!-- verdicts: reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED reconstruction_order_p=VERIFIED reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED -->

So at a simple critical point of these formulas the `point` form has order 5 for all three eps, and the
`flux_difference` form has order 5 for eps = 1e-6 and eps = dx^2 and order 3 for eps = 0.

```json spec
{"name": "third-order WENO from cell averages with WENO-Z weights",
 "reconstruction": {"data": "cell_averages", "target": "value",
  "candidates": ["(-vm1 + 3*v0)/2", "(v0 + vp1)/2"],
  "weights": {"kind": "z", "d": ["1/3", "2/3"], "beta": ["(v0 - vm1)^2", "(vp1 - v0)^2"], "q": 1, "tau": [0, 1]}},
 "claims": [{"claim": "reconstruction_order_p", "p": 3, "regime": "generic", "eps": "0"},
            {"claim": "reconstruction_order_p", "p": 4, "regime": "generic", "eps": "0"}]}
```
<!-- verdicts: reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED -->

```json spec
{"name": "the same third-order WENO with mapped (WENO-M) weights",
 "reconstruction": {"data": "cell_averages", "target": "value", "candidates": ["(-vm1 + 3*v0)/2", "(v0 + vp1)/2"],
  "weights": {"kind": "m", "d": ["1/3", "2/3"], "beta": ["(v0 - vm1)^2", "(vp1 - v0)^2"], "q": 2}},
 "claims": [{"claim": "reconstruction_order_p", "p": 3, "regime": "generic", "eps": "0"},
            {"claim": "reconstruction_order_p", "p": 4, "regime": "generic", "eps": "0"}]}
```
<!-- verdicts: reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED -->

```json spec
{"name": "one third-order candidate with a linear weight: no beta, no q, no eps",
 "reconstruction": {"data": "cell_averages", "target": "value", "candidates": ["(-vm1 + 5*v0 + 2*vp1)/6"],
  "weights": {"kind": "linear", "d": ["1"]}},
 "claims": [{"claim": "reconstruction_order_p", "p": 3, "regime": "generic"},
            {"claim": "reconstruction_order_p", "p": 4, "regime": "generic"}]}
```
<!-- verdicts: reconstruction_order_p=VERIFIED reconstruction_order_p=REFUTED -->

### 1.2 One cell-average step (`cell_average_max_principle`)

Each cell j (an integer offset; 0 is the cell that is updated) carries a polynomial p_j of degree <= k in the
local coordinate y = (x - x_j)/dx in [-1/2, 1/2]. `values` names point values and averages of these
polynomials; `update` is the new average of cell 0; `hypotheses` lists what is assumed in [m, M]. The claim:
for every lam = dt/dx in the claimed range, all such polynomials and all m <= M, every hypothesis in [m, M]
implies the update in [m, M].

```json spec
{"name": "degree 2, upwind flux, the three Gauss-Lobatto values of the cell and the inflow value",
 "reconstruction": {"degree": 2,
  "values": {"ubar": [0, "avg"], "um1r": [-1, "1/2"], "u0l": [0, "-1/2"], "u0c": [0, "0"], "u0r": [0, "1/2"]},
  "update": "ubar - lam*(u0r - um1r)", "hypotheses": ["um1r", "u0l", "u0c", "u0r", "ubar"]},
 "claims": [{"claim": "cell_average_max_principle", "lam": ["0", "1/6"]},
            {"claim": "cell_average_max_principle", "lam": ["0", "1/5"]}]}
```
<!-- verdicts: cell_average_max_principle=VERIFIED cell_average_max_principle=REFUTED -->

The order of `hypotheses` matters: one that is a non-negative combination of those before it is dropped (here
`ubar`, by Simpson's rule); listed first, `ubar` is kept and `u0r` then depends on the others with a negative
weight, which is `UNKNOWN`. List point values first and averages last.

### 1.3 ENO interpolation and fixed stencils (`eno_sign_property`, `eno_jump_ratio_at_most`)

Point values w_j are interpolated on a stencil of k points per cell. `"eno"` grows the stencil of cell i from
{i}: from {a..b} it compares the undivided differences A on {a-1..b} and B on {a..b+1}, and extends to the left
if abs(A) < abs(B), to the right if abs(A) > abs(B), and to the side of `tie` if they are equal. w^+_i is the
interpolant of cell i at x_{i+1/2}, w^-_{i+1} that of cell i + 1 at the same point; J = w^-_{i+1} - w^+_i and
D = w_{i+1} - w_i. The mesh is uniform and the claims are over all real data.

```json spec
{"name": "second-order ENO, ties to the left",
 "reconstruction": {"order": 2, "selection": "eno", "tie": "left"},
 "claims": [{"claim": "eno_sign_property"}, {"claim": "eno_jump_ratio_at_most", "c": "2"},
            {"claim": "eno_jump_ratio_at_most", "c": "3/2"}]}
```
<!-- verdicts: eno_sign_property=VERIFIED eno_jump_ratio_at_most=VERIFIED eno_jump_ratio_at_most=REFUTED -->

```json spec
{"name": "the fixed stencil {i-1, i} of every cell: no sign property",
 "reconstruction": {"order": 2, "selection": {"fixed": 1}},
 "claims": [{"claim": "eno_sign_property"}]}
```
<!-- verdicts: eno_sign_property=REFUTED -->

Orders 1 to 3 are decided by enumeration (order 3 takes a few seconds per claim; the tested blocks use order
2). Above order 3 nothing is verified: section 4.

### 1.4 The scaling limiter (`limiter_keeps_average`, `limiter_bounds`, `limiter_accuracy`)

For a polynomial p of degree <= k on the cell y in [-1/2, 1/2] and bounds m <= M: p~ = a + theta (p - a), a
the centre, theta the minimum of the listed terms, `"upper"` = abs(M - a) / abs(M_x - a), `"lower"` =
abs(m - a) / abs(m_x - a). A ratio with a zero denominator is left out, and theta = 1 when no term is left.
Each claim is for every p and all m <= M, with a in [m, M] unless the claim says `"average_in_bounds": false`.

```json spec
{"name": "the Zhang-Shu limiter, degree 2, extrema over the three Gauss-Lobatto points",
 "reconstruction": {"degree": 2, "theta": ["1", "upper", "lower"], "extrema_over": ["-1/2", "0", "1/2"], "center": "avg"},
 "claims": [{"claim": "limiter_keeps_average"}, {"claim": "limiter_bounds", "on": ["-1/2", "0", "1/2"]},
            {"claim": "limiter_bounds", "on": "cell"}, {"claim": "limiter_accuracy"},
            {"claim": "limiter_bounds", "on": ["-1/2", "0", "1/2"], "average_in_bounds": false}]}
```
<!-- verdicts: limiter_keeps_average=VERIFIED limiter_bounds=VERIFIED limiter_bounds=REFUTED limiter_accuracy=VERIFIED limiter_bounds=REFUTED -->

What verifies, for degrees up to 3:

- `limiter_keeps_average`: the centre is the cell average, or a point y0 at which p(y0) is the average of
  every p of the degree (y0 = 0 at degree 1).
- `limiter_bounds`: the centre is `"avg"`, theta has both `"upper"` and `"lower"`, the average is assumed in
  [m, M], and the extrema set covers `on`. `extrema_over` `"cell"` covers every `on`. A list of points covers a
  list `on` that is a subset of it; at degree 1 it covers every `on` between its smallest and largest point
  (`"cell"` when these are -1/2 and 1/2), at degree 0 everything.
- `limiter_accuracy`: the centre is `"avg"`, `"1"` is a term of theta, and at this degree the cell average is a
  combination of the values at the points of `extrema_over` with weights >= 0 (always so for `"cell"`).
  `average_in_bounds` does not enter.

Otherwise the claim is `REFUTED` when one of a fixed list of candidate data breaks it, and `UNKNOWN` when none
does.

## 2. Expressions

Formulas are strings read by `physverify.expr.parse`. Literals, operators, precedence and the rule for
exponents are those of [spec-format.md, section 2.1](spec-format.md#21-literals-operators-precedence). The
differences are all restrictions.

### 2.1 What is not carried over

- No `params`: every constant is a literal number. A symbolic constant has no spelling.
- No function, and no `pi`. `abs`, `min`, `max`, `minmod`, `sqrt`, `sin`, `cos`, `exp`, `log` parse and are then
  refused where the formula is used. "Refused" means, here and below: `check` raises `ValueError` for a
  stencil formula (section 4), and the claim is `UNKNOWN` for an `update` or a hypothesis (2.3). A limiter-type
  candidate (a `minmod` of slopes) has no spelling.
- Powers: non-negative integer exponents only.
- Division: by an expression without variables that is not zero (`/6`, `/(2*3 - 4)`).
- The variable names of the scheme checker (`u`, `uL`, `uR`, `um1`, `u0`, `nu`, `z`, `x`, `r`) mean nothing here.

### 2.2 Stencil formulas (`candidates`, `weights.beta`)

<!-- variables:begin -->
| Name | Meaning | Where |
|---|---|---|
| `v0` | the stencil value at x_i | `candidates`, `weights.beta` |
| `vm1`, `vm2`, ... | the values at x_i - dx, x_i - 2 dx, ... | `candidates`, `weights.beta` |
| `vp1`, `vp2`, ... | the values at x_i + dx, x_i + 2 dx, ... | `candidates`, `weights.beta` |
<!-- variables:end -->

No other name is accepted: `v1`, `vm0`, `vp0`, `eps`, `dx` are refused. A formula is a polynomial in the
stencil variables with rational coefficients. A formula that does not parse makes the claim `UNKNOWN` ("bad
spec"); a formula that parses and is outside this fragment makes `check` raise (section 4).

```expr formula
(2*vm2 - 7*vm1 + 11*v0)/6
13/12*(vm2 - 2*vm1 + v0)^2 + 1/4*(vm2 - 4*vm1 + 3*v0)^2
0.375*v0 + .75*vp1 - 1.25e-1*vp2
(v0 + vp1)/(2*3 - 4)
-(v0 - vp1)^2 + vm10**2
```

```expr not-formula
u0                 =>  unknown stencil variable 'u0' (use v0, vm1, vp1, ...)
v1                 =>  unknown stencil variable 'v1' (use v0, vm1, vp1, ...)
eps + v0^2         =>  unknown stencil variable 'eps' (use v0, vm1, vp1, ...)
v0/vp1             =>  a reconstruction formula may divide only by a non-zero constant
v0/0               =>  a reconstruction formula may divide only by a non-zero constant
abs(v0 - vm1)      =>  sqrt is not allowed in a reconstruction formula
minmod(v0, vp1)    =>  sqrt is not allowed in a reconstruction formula
sin(v0)            =>  app is not allowed in a reconstruction formula
pi*v0              =>  pi is not allowed in a reconstruction formula
v0^-1              =>  powi is not allowed in a reconstruction formula
v0^(1/2)           =>  rpow is not allowed in a reconstruction formula
2v0                =>  trailing input in '2v0': ['v0']
```

The words of these messages are the parser's names for what it met: `abs`, `min`, `max` and `minmod` are read
as square roots (abs(x) is sqrt(x^2)), so their message says `sqrt`; `app` is a function such as `sin`, `powi`
an integer power (refused when negative), `rpow` a rational power.

### 2.3 The update and the hypotheses of a cell-average step

<!-- update-variables:begin -->
| Name | Meaning | Where |
|---|---|---|
| `lam` | dt/dx | `update` only |
<!-- update-variables:end -->

The other variables are the names of `values` (any names except `lam`). `update` is
linear in the names, with coefficients polynomial in `lam`, and has no term free of the names. A hypothesis is
linear in the names with constant coefficients. Everything outside this makes the claim `UNKNOWN` with the
message as reason ("bad spec: ..."); nothing here raises. The blocks below use the names of the spec of 1.2.

```expr update
ubar - lam*(u0r - um1r)
(1 - lam^2)*ubar + lam^2*(u0r + um1r)/2
ubar - lam*(1 - lam)*(u0r - um1r)/2
(u0l + 4*u0c + u0r)/6
```

```expr not-update
ubar - nu*(u0r - um1r)   =>  unknown value 'nu'
ubar*u0r                 =>  the update must be linear in the values
ubar/lam                 =>  divide only by a non-zero constant
max(u0l, u0r)            =>  sqrt is not allowed in an update
ubar^2                   =>  powi is not allowed in an update
```

### 2.4 Numbers

A number outside a formula (`point`, `d`, `eps.c`, `eps.m`, `lam`, `c`, a point y) is a string (`"1/10"`,
`"0.1"`, `"1e-6"`) or a JSON number, read as an exact rational through its decimal text: a JSON `0.1` is 1/10
here. The integers (`p`, `n_cp`, `weights.q`, `weights.tau`, `degree`, `order`, `fixed`, a cell offset) are
JSON integers: `"5"` gives `UNKNOWN` ("bad spec").

Differences from the scheme format ([spec-format.md](spec-format.md)):

| | Here | Scheme format |
|---|---|---|
| a JSON `0.1` | exactly 1/10 | exactly 1/10 too, in `params` and `claims` (since 2026-12-02; a binary float before) |
| `claims` | a list of entries, one per claim, the kind under `"claim"` | an object of keys; the kinds are listed in `named_claims` |
| the order claimed | `p` in the entry | `claims.consistent_order` |
| constants | literal numbers only | `params` |
| a claim name that is no kind of the layer | `UNKNOWN` | `check` raises |

## 3. The `claims` list

`claims` is a list. Each entry is an object with `"claim"`, the kind, and the keys of that kind next to it;
there is no `claims` block and no `named_claims`. The same kind may occur several times.

<!-- claims-keys:begin -->
| Key | Type | Meaning, default |
|---|---|---|
| `claims[].claim` | string | required in every entry: the claim kind |
| `claims[].p` | integer >= 0 | required by `reconstruction_order_p`: the order claimed, read as "at least p". p = 0 claims only that E stays bounded |
| `claims[].form` | string | `reconstruction_order_p`: `"point"` or `"flux_difference"` (1.1); default `"point"` |
| `claims[].regime` | string | required by `reconstruction_order_p`: `"generic"` or `"critical"`, a condition on f at x_i (1.1) |
| `claims[].n_cp` | integer >= 1 | required by `reconstruction_order_p` with `"critical"`; not read with `"generic"` |
| `claims[].eps` | `"0"` or object | required by `reconstruction_order_p` for `js`, `z` and `m` weights; not read for `linear`. `"0"` or `0`: eps = 0. An object with `c` and `m`: eps = `c`*dx^`m` |
| `claims[].eps.c`, `claims[].eps.m` | number > 0; number >= 0 | both required in the object. A fixed eps = 1e-6 is `{"c": "1e-6", "m": 0}`; `m` may be a fraction |
| `claims[].lam` | list of two numbers | required by `cell_average_max_principle`: `[lo, hi]`, the range of lam = dt/dx, 0 <= lo <= hi |
| `claims[].c` | number | required by `eno_jump_ratio_at_most`: the bound of J / D |
| `claims[].on` | `"cell"` or list of numbers | required by `limiter_bounds`: where m <= p~ <= M is claimed, the whole cell or points y in [-1/2, 1/2] |
| `claims[].average_in_bounds` | boolean | the three limiter kinds; default `true`: the centre is assumed in [m, M]. `false`: the claim is made without it |
| `claims[].expect`, `claims[].confidence` | strings | read by the command lines only: the verdict expected (`"VERIFIED"`, `"REFUTED"`, `"UNKNOWN"`), and `"unsure"` to count a difference apart. A claim written to be refuted carries `"expect": "REFUTED"` (first block of 1.1). `check` does not read them |
<!-- claims-keys:end -->

Per claim kind: the keys of its entry and the fields of `reconstruction` it reads. `claims[].claim` is required
and `claims[].expect`, `claims[].confidence` are allowed in every entry; the rows do not repeat them. Each
minimal spec is `VERIFIED`.

<!-- claim-kinds:begin -->
| Claim kind | Keys | Minimal spec |
|---|---|---|
| `reconstruction_order_p` | `claims[].p`, `claims[].regime`, `claims[].form`, `claims[].n_cp` (required with `"critical"`), `claims[].eps` (required for `js`, `z`, `m` weights), `claims[].eps.c`, `claims[].eps.m`; `reconstruction.data`, `reconstruction.target`, `reconstruction.point`, `reconstruction.candidates`, `reconstruction.weights.kind`, `reconstruction.weights.d`, `reconstruction.weights.beta`, `reconstruction.weights.q`, `reconstruction.weights.tau` | `{"reconstruction": {"data": "point_values", "target": "value", "candidates": ["(v0 + vp1)/2"], "weights": {"kind": "linear", "d": ["1"]}}, "claims": [{"claim": "reconstruction_order_p", "p": 2, "regime": "generic"}]}` |
| `cell_average_max_principle` | `claims[].lam`; `reconstruction.degree`, `reconstruction.values`, `reconstruction.update`, `reconstruction.hypotheses` | `{"reconstruction": {"degree": 0, "values": {"u0": [0, "avg"], "um1": [-1, "avg"]}, "update": "u0 - lam*(u0 - um1)", "hypotheses": ["u0", "um1"]}, "claims": [{"claim": "cell_average_max_principle", "lam": ["0", "1"]}]}` |
| `eno_sign_property` | `reconstruction.order`, `reconstruction.selection`, `reconstruction.tie` | `{"reconstruction": {"order": 2, "selection": "eno"}, "claims": [{"claim": "eno_sign_property"}]}` |
| `eno_jump_ratio_at_most` | `claims[].c`; `reconstruction.order`, `reconstruction.selection`, `reconstruction.tie` | `{"reconstruction": {"order": 2, "selection": "eno"}, "claims": [{"claim": "eno_jump_ratio_at_most", "c": "2"}]}` |
| `limiter_keeps_average` | `claims[].average_in_bounds`; `reconstruction.degree`, `reconstruction.theta`, `reconstruction.extrema_over`, `reconstruction.center` | `{"reconstruction": {"degree": 1, "theta": ["1", "upper", "lower"], "extrema_over": "cell"}, "claims": [{"claim": "limiter_keeps_average"}]}` |
| `limiter_bounds` | `claims[].on`, `claims[].average_in_bounds`; `reconstruction.degree`, `reconstruction.theta`, `reconstruction.extrema_over`, `reconstruction.center` | `{"reconstruction": {"degree": 1, "theta": ["1", "upper", "lower"], "extrema_over": "cell"}, "claims": [{"claim": "limiter_bounds", "on": "cell"}]}` |
| `limiter_accuracy` | `claims[].average_in_bounds`; `reconstruction.degree`, `reconstruction.theta`, `reconstruction.extrema_over`, `reconstruction.center` | `{"reconstruction": {"degree": 1, "theta": ["1", "upper", "lower"], "extrema_over": "cell"}, "claims": [{"claim": "limiter_accuracy"}]}` |
<!-- claim-kinds:end -->

## 4. Invalid specs and undecided ones

A spec is invalid when `check` raises; the command line then ends with a Python traceback. This layer catches
most malformed input and answers `UNKNOWN` with a reason that starts with "bad spec:"; it has no
`NOT_APPLICABLE`. What raises is what the catch misses.

Raises (the message is the exception's text at the pin):

| Mistake | Exception |
|---|---|
| the file is not JSON (command line) | `json.JSONDecodeError` |
| no `claims`; an entry without `claim` | `KeyError: 'claims'`; `KeyError: 'claim'` |
| `claims` an object, or an entry that is a string | `TypeError: string indices must be integers, not 'str'` |
| no `reconstruction` in a spec with a claim of the layer | `KeyError: 'reconstruction'` |
| an order claim on `js`, `z` or `m` weights without `eps` | `ValueError: a js claim must name its eps scaling ('0' or {c, m})` |
| `eps` given as a number other than 0, or as a string other than `"0"` (`"1e-6"`) | `TypeError: 'float' object is not subscriptable`; `TypeError: string indices must be integers, not 'str'` |
| a candidate, or a beta of non-linear weights, that parses and is outside 2.2 | `ValueError` with a message of the `not-formula` block of 2.2 |
| `candidates` given as one string | `ValueError: unknown stencil variable 'v' (use v0, vm1, vp1, ...)` |
| a number written with a zero denominator (`"1/0"`), except under an ENO claim | `ZeroDivisionError: Fraction(1, 0)` |
| `reconstruction` or `weights` not an object, under an order claim; `values` not an object | `TypeError: list indices must be integers or slices, not str`; `AttributeError: 'list' object has no attribute 'values'` |

```json invalid-spec
{"name": "Jiang-Shu weights and no eps in the claim",
 "reconstruction": {"data": "cell_averages", "target": "value", "candidates": ["(-vm1 + 3*v0)/2", "(v0 + vp1)/2"],
  "weights": {"kind": "js", "d": ["1/3", "2/3"], "beta": ["(v0 - vm1)^2", "(vp1 - v0)^2"], "q": 2}},
 "claims": [{"claim": "reconstruction_order_p", "p": 3, "regime": "generic"}]}
```
<!-- raises: ValueError: a js claim must name its eps scaling ('0' or {c, m}) -->

```json invalid-spec
{"name": "a candidate in the variable names of the scheme checker",
 "reconstruction": {"data": "point_values", "target": "value", "candidates": ["(u0 + up1)/2"],
  "weights": {"kind": "linear", "d": ["1"]}},
 "claims": [{"claim": "reconstruction_order_p", "p": 2, "regime": "generic"}]}
```
<!-- raises: ValueError: unknown stencil variable 'u0' (use v0, vm1, vp1, ...) -->

```json invalid-spec
{"name": "a claim entry without its kind", "reconstruction": {"order": 2, "selection": "eno"}, "claims": [{"c": "2"}]}
```
<!-- raises: KeyError: 'claim' -->

Does not raise:

| Mistake | What the result shows |
|---|---|
| a required field or key that is missing | `UNKNOWN`, "bad spec: '<the name>'" |
| a value outside its set (`form`, `regime`, `data`, `target`, `weights.kind`, `selection`, `tie`, a term of `theta`); an integer written as a string; lists of different lengths; a point outside [-1/2, 1/2]; lo > hi or lo < 0 in `lam`; `n_cp` < 1; c <= 0 in `eps` | `UNKNOWN`, "bad spec:" and the rule |
| a formula that does not parse; an `update` or hypothesis outside 2.3 | `UNKNOWN`, "bad spec:" and the message |
| a claim name that is no kind of the layer | `UNKNOWN`, "unknown claim <name>" (the scheme checker raises here) |
| a claim on a `reconstruction` of another variant | `UNKNOWN`, "bad spec:" and the first field it misses (`'order'`, `'degree'`, `'data'`) |
| order claims: the leading term of an eps + beta_k not positive by its form (see below); every beta zero with eps = 0; `z` with a d_k <= 0, or tau of lower order than an eps + beta_k; `m` unless sum d_k = 1 and 0 < d_k < 4/5; `linear` with sum d_k = 0 | `UNKNOWN`, with the reason |
| cell average: `update` or a hypothesis that is not 1 on constant data; hypotheses that are dependent other than by a non-negative combination of earlier ones | `UNKNOWN`, with the reason |
| ENO: order above 3 for the sign property or with a fixed stencil; order above 8 | `UNKNOWN`, "the branch enumeration is not attempted" |
| ENO ratio, selection `"eno"`, orders 4 to 8 | `REFUTED` when c is below 6, 83/8, 73/4, 523/16, 119/2 (k = 4..8), by a member of one family of data; otherwise `UNKNOWN`. Never `VERIFIED` |
| limiter: degree above 3; `center` a point, for the bounds and the accuracy; a claim the argument does not cover and no candidate datum breaks | `UNKNOWN`, with the reason |
| `hypotheses` an empty list | nothing: the claim reads `VERIFIED` for any range, which is wrong (a fault of the pin) |
| a misspelt optional field (`form`, `point`, `tie`, `center`, `average_in_bounds`) | nothing: the default is used |
| `n_cp` beside `"generic"`; `eps` beside `linear` weights; `beta`, `q`, `tau` of `linear` weights, even unparsable; `tau` of `js` or `m`; `tie` beside a fixed stencil | nothing: not read |
| d_k that do not sum to 1 (`linear`, `js`, `z`) | nothing: the weights are normalised |
| a JSON `true` for an integer; `theta` as the string `"1"` | nothing: read as 1; read as `["1"]` |
| a name in `values` that no formula uses | nothing |

```json spec
{"name": "undecided: p as a string; a claim of another variant; a name that is no kind of the layer",
 "reconstruction": {"data": "point_values", "target": "value", "candidates": ["(v0 + vp1)/2"],
  "weights": {"kind": "linear", "d": ["1"]}},
 "claims": [{"claim": "reconstruction_order_p", "p": "2", "regime": "generic"},
            {"claim": "limiter_accuracy"}, {"claim": "consistent_order_p", "p": 2}]}
```
<!-- verdicts: reconstruction_order_p=UNKNOWN limiter_accuracy=UNKNOWN consistent_order_p=UNKNOWN -->

```json spec
{"name": "undecided: fourth-order ENO, the sign property and a ratio bound at the family's limit; refuted below it",
 "reconstruction": {"order": 4, "selection": "eno"},
 "claims": [{"claim": "eno_sign_property"}, {"claim": "eno_jump_ratio_at_most", "c": "6"},
            {"claim": "eno_jump_ratio_at_most", "c": "5"}]}
```
<!-- verdicts: eno_sign_property=UNKNOWN eno_jump_ratio_at_most=UNKNOWN eno_jump_ratio_at_most=REFUTED -->

"Positive by its form": each eps + beta_k is expanded in powers of dx, and its first non-zero coefficient, a
polynomial in the derivatives of f at x_i, has to be visibly > 0 in the regime: positive coefficients, even
powers only, and one term that is a constant or a power of the first non-zero derivative alone. A sum of
squares of differences has that form, and so has every beta under a fixed eps (m = 0), whose leading term is
the constant `c`. A beta that is linear in the values has not: with eps = 0 its leading term is f'(x_i) dx, of
either sign.

```json spec
{"name": "undecided: betas that are no sums of squares, with eps = 0 (decided with a fixed eps); the limiter at degree 4",
 "reconstruction": {"data": "cell_averages", "target": "value", "candidates": ["(-vm1 + 3*v0)/2", "(v0 + vp1)/2"],
  "weights": {"kind": "js", "d": ["1/3", "2/3"], "beta": ["v0 - vm1", "vp1 - v0"], "q": 2},
  "degree": 4, "theta": ["1", "upper", "lower"], "extrema_over": "cell"},
 "claims": [{"claim": "reconstruction_order_p", "p": 3, "regime": "generic", "eps": "0"},
            {"claim": "reconstruction_order_p", "p": 3, "regime": "generic", "eps": {"c": "1e-6", "m": 0}},
            {"claim": "limiter_bounds", "on": "cell"}]}
```
<!-- verdicts: reconstruction_order_p=UNKNOWN reconstruction_order_p=VERIFIED limiter_bounds=UNKNOWN -->

## 5. What a spec fixes that a sentence may leave open

A spec is one set of formulas with one set of numbers, and the verdict is about the spec:

- the stencil: every candidate and every indicator written out; "a (2r - 1)-th order WENO scheme" becomes
  r = 3 with its three candidates; no general r, no general k;
- the linear weights d_k and the indicators beta_k, as numbers and polynomials; "smoothness indicators of
  Jiang and Shu" becomes their formulas;
- the weight formula, one of four (`linear`, `js`, `z`, `m`), the power q, and for `z` the pair behind tau;
  other weight designs have no spelling;
- eps, as 0 or `c`*dx^`m` with explicit numbers; "a small eps" has no spelling. eps = 0 states the idealised
  weights. A fixed eps (`m` 0, such as 1e-6) states weights that tend to the linear ones as dx -> 0, since
  every beta_k tends to 0 and eps does not. eps = dx^2 is a third claim. They differ at critical points: order
  3 for eps = 0 against 5 for the other two, for the flux difference in the first block of 1.1;
- the data and the target: point values with the primitive (finite difference), or cell averages with the
  value (finite volume); the point s of the reconstruction;
- one reconstruction (`point`) or the conservative difference (`flux_difference`): "fifth-order accurate"
  may mean either, and they differ at critical points (the same block);
- the regime: `generic` excludes critical points (f'(x_i) != 0), and a critical point needs its order n_cp.
  "In smooth regions" is several claims: one `generic` claim, and one `critical` claim for each n_cp that is
  meant (n_cp 1 for simple critical points), each with its own p. "Near a discontinuity" has no spelling;
- the order p as an integer, read as "at least p" (5.1);
- the grid: uniform, one space dimension, no boundary; the error at one point as dx -> 0, no norm and no
  time stepping;
- for a cell-average step: the degree k, the flux inside `update` (with its wave speed and sign as numbers),
  one forward-Euler step, the points whose values are assumed in [m, M] and a closed range of lam = dt/dx
  starting at lo >= 0; the update is linear, so a nonlinear flux has no spelling;
- for ENO: interpolation of point values at the cell interface (not reconstruction from cell averages), the
  order k, the tie rule, and the sign property in its weak form (J D >= 0, and J = 0 where D = 0);
- for the limiter: the degree k, the terms of theta, the set over which the extrema are taken (the cell or
  listed points; "the Gauss-Lobatto points" become numbers), the centre, the set where the bounds are claimed,
  and whether the average is assumed in [m, M]; accuracy means max abs(p~ - p) <= C times the overshoot of p,
  for some C, not a stated order.

### 5.1 "Exactly p", and denials

The format has no key for "exactly" and no negation. "Of order exactly p" is two claims: p, and p + 1 carrying
`"expect": "REFUTED"`. "Not of order p" is one claim of p carrying `"expect": "REFUTED"`. `check` returns the
verdict of each claim by itself; `expect` is read by the command lines only.

## 6. Example specs

The repository has no reconstruction spec among its example specs (`schemes/`, `claims/`, `theories/` hold
other formats). The tagged blocks of this document are the examples:

| Variant | Block |
|---|---|
| WENO, Jiang-Shu weights, both forms, both regimes, three eps, claims with `expect` | 1.1, first block |
| WENO-Z weights (`tau`); WENO-M weights | 1.1, second and third block |
| linear weights, one candidate | 1.1, fourth block; the first row of the table of section 3 |
| cell-average step, several hypotheses, a refuted range | 1.2 |
| first-order upwind as a cell-average step | section 3, second row |
| ENO selection with a tie rule; a fixed stencil | 1.3 |
| ENO above order 3 | section 4, second `json spec` block |
| the scaling limiter, points and cell, without the assumption on the average | 1.4 |
| one `reconstruction` object read by claims of two variants | section 4, third `json spec` block |

## 7. True of commit dbcf669

This document is true of commit dbcf669 of main (the pin). The files of that commit that define the format:

`physverify/reconstruction.py` (`check`: the top-level fields, the dispatch by claim kind, the unknown claim;
`parse_reconstruction`: 1.1; `parse_claim`: `p`, `form`, `regime`, `n_cp`, `eps`; `to_series`, `stencil_index`:
2.2; `decide`: the eps rule, what is `UNKNOWN`; `main`); `physverify/cellaverage.py` (`parse_spec`: `degree`,
`values`, `update`, `hypotheses`; `linear_form`: 2.3; `check_claim`: `lam`; `decide`); `physverify/eno.py`
(`parse_spec`: `order`, `selection`, `tie`; `check_claim`: `c`, the orders decided); `physverify/limiter.py`
(`parse_spec`: `degree`, `theta`, `extrema_over`, `center`; `check_claim`, `bounds`, `accuracy`,
`keeps_average`: `on`, `average_in_bounds`, what verifies, the degrees decided); `physverify/expr.py` (the
syntax of formulas, `parse`); `physverify/claimkinds.py` (the claim kinds of the layer).

`tests/test_reconstruction_spec_format_doc.py` extracts `physverify/` of that commit and runs every tagged
block of this document against it, and against the working tree.
