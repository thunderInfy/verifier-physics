# The spec format of the scheme checker

A spec is one JSON object in one file. `python -m physverify.schemes <spec.json>` reads it with `json.loads`
(`load`) and hands it to `check`. There is no schema and no separate validation step: a field is read when a
check needs it, so a mistake is found (or not) at that moment ([section 4](#4-invalid-specs-and-undecided-ones)).
The checks and what their results mean for a claim are in [schemes.md](schemes.md); the reading of each claim
name is in [claim-kinds.md](claim-kinds.md). Reconstruction specs (`python -m physverify.reconstruction`) are a
different format and are not described here.

Tagged blocks are tested (`tests/test_spec_format_doc.py`): `json spec` parses and gives the verdicts in the
comment under it, `json invalid-spec` raises what its comment says, `expr valid` / `expr invalid` go through the
expression parser.

## 1. Top-level fields

<!-- top-level:begin -->
| Field | Type | Required | Meaning | Read by |
|---|---|---|---|---|
| `name` | string | by the command line only | a title | the report (`check` does not read it) |
| `pde` | object | yes, unless every named claim is a class claim (1.4) | the conservation law u_t + f(u)_x = 0 | every scheme check |
| `scheme` | object | as `pde` | the discretisation | every scheme check |
| `params` | object, name to number | no (default `{}`) | constants substituted into the expressions (2.4) | every expression read through the spec |
| `named_claims` | list of claim names | no (default `[]`) | the claims to judge; names from [claim-kinds.md](claim-kinds.md), layer `schemes` | `check` |
| `claims` | object | no (default `{}`) | the parameters of the claims and the data of the studies ([section 3](#3-the-claims-block)) | see section 3 |
| `test` | object | no | the smooth test problem of the order studies (1.5) | `order/*`, `order_l1/*`, `order_linf/*`, `lax_richtmyer_scope` |
<!-- top-level:end -->

No other top-level field is read. An unknown field, and an unknown key under `claims`, is ignored without a
message: a misspelt key is an absent key.

With `named_claims` empty the report has raw check rows and no claim verdicts.

### 1.1 Scalar schemes

- `pde.flux` (string, required): f as an expression in `u`.
- `scheme.numerical_flux` (string): F_{i+1/2} as an expression in `uL`, `uR` (and `uLL`, `uRR` for a four-point
  flux), `lam` and the params. The update is then u0 - lam*(F_{i+1/2} - F_{i-1/2}).
- `scheme.update` (string): u_i^{n+1} as an expression in `um1`, `u0`, `up1` (and `um2`, `up2`), `lam` and the
  params. Read only when `numerical_flux` is absent; one of the two is required. A non-conservative scheme can
  only be written this way.
- `pde.state`, `pde.parameters`, `pde.domain` are not read for a scalar spec.

```json spec
{"name": "Lax-Friedrichs, linear advection a = 1", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"},
 "named_claims": ["consistent", "conservative", "positive_under_cfl"], "claims": {"positive_cfl": ["-1", "1"]}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED positive_under_cfl=VERIFIED -->

```json spec
{"name": "Lax-Wendroff, linear advection, written as an update", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"update": "u0 - a*lam*(up1 - um1)/2 + (a*lam)^2*(up1 - 2*u0 + um1)/2"},
 "named_claims": ["consistent", "conservative", "consistent_order_p", "von_neumann_stable_under_cfl", "positive_under_cfl"],
 "claims": {"consistent_order": 2, "von_neumann_cfl": ["-1", "1"], "positive_cfl": ["0", "1"]}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED consistent_order_p=VERIFIED von_neumann_stable_under_cfl=VERIFIED positive_under_cfl=REFUTED -->

```json spec
{"name": "Rusanov, Burgers", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2"},
 "named_claims": ["consistent", "conservative", "entropy_stable_tadmor", "monotone_under_cfl"],
 "claims": {"entropy_stability": {}, "monotone_cfl": "1/3"}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED entropy_stable_tadmor=VERIFIED monotone_under_cfl=VERIFIED -->

A limiter spec is a scalar spec whose flux uses `uLL` (or whose update uses `um2`, `up2`) and `minmod`, `min`,
`max`; the limiter checks cover the linear flux a*u only. An SSP spec is a scalar spec with a `claims.ssp`
block; its scheme must be a forward-Euler step, that is a numerical flux free of `lam`. A stated-identity spec
is a scalar spec with a `claims.stated_identity` block.

```json spec
{"name": "minmod flux limiter, linear advection", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)"}, "named_claims": ["tvd_under_cfl"],
 "claims": {"tvd_cfl": ["0", "1"]}}
```
<!-- verdicts: tvd_under_cfl=VERIFIED -->

```json spec
{"name": "upwind with SSPRK(3,3): positivity up to nu = 1", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["ssp_preserves"],
 "claims": {"ssp": {"method": "ssprk33", "property": "positivity", "cfl": "1"}}}
```
<!-- verdicts: ssp_preserves=VERIFIED -->

```json spec
{"name": "Lax-Friedrichs: the printed viscosity coefficient Q = 1/lam", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"}, "named_claims": ["stated_identity"],
 "claims": {"stated_identity": {"form": "viscosity_form", "Q": "1/lam"}}}
```
<!-- verdicts: stated_identity=VERIFIED -->

### 1.2 Systems

A spec is a system exactly when `pde.flux` is a list.

- `pde.state` (list of names, required): the components, e.g. `["h", "m"]`.
- `pde.flux` (list of strings, one per component): f_k in the state names and the parameters.
- `pde.parameters` (object, optional): `{"g": "positive"}`. A parameter keeps its symbol in the exact checks
  and is declared > 0. This is not `params` (numbers that are substituted).
- `pde.domain` (object, optional): `{"h": "positive"}`, a component that is > 0 in every cell. The only
  constraint accepted, for both objects, is the string `"positive"`.
- `scheme.numerical_flux` (list, one per component) in `<c>L`, `<c>R` for each component c (`hL`, `mR`), or
  `scheme.update` (list) in `<c>m1`, `<c>0`, `<c>p1` (`hm1`, `m0`). Three-point stencils only.

The checks of a system are `hyperbolicity`, `consistency`, `conservation`, the Riemann studies when
`claims.riemann` is present, and `depth_positivity_exact` when `positive_depth_under_cfl` is named. The Riemann
studies and the depth check are for shallow water only: state `["h", "m"]`, flux `["m", "m^2/h + g*h^2/2"]`,
parameter `g`.

```json spec
{"name": "Lax-Friedrichs, shallow water",
 "pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"], "parameters": {"g": "positive"}, "domain": {"h": "positive"}},
 "scheme": {"numerical_flux": ["(mL + mR)/2 - (hR - hL)/(2*lam)", "(mL^2/hL + g*hL^2/2 + mR^2/hR + g*hR^2/2)/2 - (mR - mL)/(2*lam)"]},
 "named_claims": ["hyperbolic", "conservative", "consistent"]}
```
<!-- verdicts: hyperbolic=VERIFIED conservative=VERIFIED consistent=VERIFIED -->

### 1.3 The time-stepping method of an SSP claim

`claims.ssp.method`, and `method` / `other` of `claims.ssp_coefficient`, is one of:

- a name: `"forward_euler"`, `"ssprk22"`, `"ssprk33"`, `"ssprk54"`, `"rk4"`;
- `{"butcher": {"A": [[...], ...], "b": [...]}}`, A an s x s array, strictly lower triangular (explicit methods
  only), b the s weights;
- `{"shu_osher": {"alpha": [[...], ...], "beta": [[...], ...]}}`: u_i = sum_{k<i} (alpha_ik u_k + dt beta_ik
  F(u_k)), i = 1..s; row i has i entries (the coefficients of u_0..u_{i-1}) and each row of alpha sums to 1.

Entries are numbers or strings (`"1/2"`, `"0.25"`).

### 1.4 Class specs

When every named claim is one of `ssp_class_preserves`, `ssp_coefficient`, `tvd_monotone_class`,
`tvd_limiter_class`, the spec is about a class of methods or schemes: `pde` and `scheme` are not read and may
be left out. A class claim may also stand in a spec that has a scheme.

```json spec
{"name": "three-point schemes with monotone flux bounds are TVD under the CFL condition",
 "named_claims": ["tvd_monotone_class"],
 "claims": {"tvd_monotone_class": {"conditions": ["lam >= 0", "a_lo >= 0", "b_hi <= 0", "lam*(a_hi - b_lo) <= 1"]}}}
```
<!-- verdicts: tvd_monotone_class=VERIFIED -->

```json spec
{"name": "Sweby's region", "named_claims": ["tvd_limiter_class"],
 "claims": {"tvd_limiter_class": {"nu_max": "1", "zero_for_nonpositive_r": true, "pieces": [{"on": "(0, 1]", "lo": "0", "hi": "2*r"}, {"on": "[1, inf)", "lo": "0", "hi": "2"}]}}}
```
<!-- verdicts: tvd_limiter_class=VERIFIED -->

```json spec
{"name": "two-stage Shu-Osher methods with alpha, beta >= 0 and beta <= alpha; C(SSPRK(3,3)) = 1",
 "named_claims": ["ssp_class_preserves", "ssp_coefficient"],
 "claims": {"ssp_class": {"stages": 2, "c": "1", "families": ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1", "ratio_c"]}, "ssp_coefficient": {"method": "ssprk33", "relation": "=", "value": "1"}}}
```
<!-- verdicts: ssp_class_preserves=VERIFIED ssp_coefficient=VERIFIED -->

### 1.5 The `test` block

Read only by the float order studies (`converges_order_p`, `converges_order_p_l1`, `converges_order_p_linf`)
and by the scope check of the Lax-Richtmyer row. The studies run when `test` is present; each row needs its
key under `claims` (`order`, `order_l1`, `order_linf`). The grid is the unit interval.

| Key | Type | Meaning |
|---|---|---|
| `test.problem.kind` | string, required | `"advection-sine"`: amplitude*sin(2 pi (x - speed*t)). `"burgers-sine"`: mean + amplitude*sin(2 pi x) at t = 0, exact until the shock forms (needs 2 pi amplitude T < 1). `"advection-smooth-step"`: a smooth monotone step from 0 to amplitude on [x1, x2], moving at `speed` |
| `test.problem.speed` | number | the advection speed (required by the two advection kinds; it is not taken from `params`) |
| `test.problem.amplitude`, `mean`, `x1`, `x2` | number | defaults 1, 0, 0.2, 0.6 |
| `test.T` | number, required | the final time |
| `test.lam` | number, required | dt/dx of the combined study |
| `test.boundary` | string | default `"periodic"`; any other value runs with transmissive (constant-extrapolation) boundaries |
| `test.grids` | list of integers | cells per grid; default `[25, 50, 100, 200, 400]` |

## 2. The expression language

Every formula is a string. The parser is `physverify.expr.parse`.

### 2.1 Literals, operators, precedence

- Numbers: digits with an optional decimal point and exponent (`3`, `0.5`, `.5`, `1e-3`). They are read as exact
  rationals: `0.1` is 1/10. One third is the quotient `1/3`. `pi` is the constant.
- `+`, `-` (binary, lowest precedence, left to right); `*`, `/` (left to right); unary `-` and `+`; `^` or `**`
  (highest). So `-u^2` is -(u^2), `2*-u` is accepted, `a/b*c` is (a/b)*c.
- A power takes a literal exponent, not an expression: a number with an optional minus (`u^2`, `u^-1`, `u^2.5`),
  or a parenthesised number or quotient of two numbers (`u^(1/2)`, `u^(-3/2)`). `u^1/2` is (u^1)/2. A power of a
  power needs parentheses: `(u^2)^3`. An integer exponent is an integer power (a negative one is a division); any
  other exponent is a rational power, which no exact check decides.
- Parentheses group. There is no implicit multiplication, no `|x|`, no comparison inside an expression.
- A name is a letter or underscore followed by letters, digits, underscores; names are case-sensitive.

```expr valid
a*(uL + uR)/2 - (uR - uL)/(2*lam)
(uL^2 + uR^2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2
u0 - lam*(u0^2/2 - um1^2/2)
1 - nu*(1 - z^-1)
u^(1/2) + u**2 + .5*u - 1e-3
minmod(uR - uL, uL - uLL)
sqrt(g*hL) + sqrt((uL - uR)^2)
-u^2 + 2*-u + (u^2)^3
exp(u) + log(u) + sin(pi*u) + cos(u)
```

```expr invalid
2u                 =>  trailing input in '2u': ['u']
2(uL + uR)         =>  trailing input in '2(uL + uR)': ['(', 'uL', '+', 'uR', ')']
|uR - uL|          =>  cannot parse '|uR - uL|'
u^n                =>  Invalid literal for Fraction: 'n'
u^(p+1)            =>  Invalid literal for Fraction: 'p'
u^(1+1)            =>  expected ')', got '+'
2^3^2              =>  trailing input in '2^3^2': ['^', '2']
tan(u)             =>  trailing input in 'tan(u)': ['(', 'u', ')']
sign(uR - uL)      =>  trailing input in 'sign(uR - uL)': ['(', 'uR', '-', 'uL', ')']
max(uL)            =>  max takes 2 argument(s), got 1
minmod(a, b, c)    =>  minmod takes 2 argument(s), got 3
sqrt               =>  expected '(', got None
(uL + uR           =>  expected ')', got None
uL <= uR           =>  cannot parse ' <= uR'
```

### 2.2 Functions

<!-- functions:begin -->
| Function | Arguments | Read as | In the exact checks |
|---|---|---|---|
| `abs` | 1 | sqrt(x^2) | exact: the state space is split into the cells x >= 0 and x <= 0 |
| `min`, `max` | 2 | (a + b -/+ abs(a - b))/2 | exact, through `abs` |
| `minmod` | 2 | max(0, min(a, b)) + min(0, max(a, b)) | exact, through `abs` |
| `sqrt` | 1 | the square root | exact when the argument is written as an even power, `sqrt((uL - uR)^2)`; some checks also accept a sum of even powers with positive coefficients, and a system accepts a product of variables declared positive (`sqrt(g*hL)`); any other argument gives `UNKNOWN` |
| `sin`, `cos`, `exp`, `log` | 1 | the function | `UNKNOWN` ("app is outside the polynomial fragment"); the float studies evaluate them |
<!-- functions:end -->

No other function exists. A name not in this table followed by `(` does not parse; among them:

<!-- not-accepted:begin -->
`tan`, `tanh`, `sign`, `sgn`, `ln`, `pow`, `mod`, `heaviside`, `max3`
<!-- not-accepted:end -->

`sin`, `cos`, `exp`, `log`, `sqrt` and `pi` cannot be used as variable names. `abs`, `min`, `max`, `minmod`
without `(` are read as variables.

What keeps a claim inside the exact fragment: rational numbers, variables, `+ - *`, integer powers, `abs`, `min`,
`max`, `minmod`, `sqrt` of an even power, and division by a monomial (a product of variables and numbers:
`/(2*lam)`, `/h`, `/delta`). What makes an exact check answer `UNKNOWN`: `sin`, `cos`, `exp`, `log`, `pi`, a
rational power, a square root of anything else, division by a sum (`/(uL + uR)`) or by a square root. Two
exceptions: a stated identity accepts division by a sum (it is decided as a rational function), and a bound of
`claims.tvd_limiter_class.pieces` may be one quotient of polynomials in `r`.

Division has consequences of its own even inside the fragment
([schemes.md, Denominators](schemes.md#denominators)): a denominator in `lam`, in a param, or in a variable a
system declares positive adds an assumption line to the verdict; a denominator that involves a state variable
(`1/uR`, `uL/uL`) makes every claim about all states `UNKNOWN`; a denominator that is identically zero
(`1/(uL - uL)`) makes the whole spec not judged.

### 2.3 Variables with a fixed meaning

<!-- variables:begin -->
| Name | Meaning | Where |
|---|---|---|
| `u` | the state | `pde.flux`; `eta`, `q` of an entropy pair |
| `uL`, `uR` | u_i, u_{i+1}: the two states at the interface i+1/2 | `scheme.numerical_flux`; `entropy_flux`, `Q`, `let` of a stated identity |
| `uLL`, `uRR` | u_{i-1}, u_{i+2} | a four-point `scheme.numerical_flux` |
| `um1`, `u0`, `up1` | u_{i-1}, u_i, u_{i+1} at step n | `scheme.update`; `dissipation` of a stated identity |
| `um2`, `up2` | u_{i-2}, u_{i+2} | a five-point `scheme.update` |
| `lam` | dt/dx | flux, update, `Q`; the first unknown of `tvd_monotone_class.conditions` |
| `nu` | a*dt/dx for the flux f = a*u | `Q` and `g` of a stated identity only |
| `z` | e^{i theta} | `g` of the amplification form only |
| `x` | the space variable | `claims.smooth_truncation.data` |
| `r` | the ratio of consecutive differences | bounds of `claims.tvd_limiter_class.pieces` |
| `a_lo`, `a_hi`, `b_lo`, `b_hi` | bounds of the difference quotients of F in its first and second argument | `claims.tvd_monotone_class.conditions` |
| `alpha_10`, `beta_10`, `alpha_21`, ... | Shu-Osher coefficients alpha_ik, beta_ik, i = 1..stages, k = 0..i-1 | `claims.ssp_class.conditions` |
<!-- variables:end -->

For a system with components c the names are `<c>` in `pde.flux`, `<c>L`, `<c>R` in a numerical flux and
`<c>m1`, `<c>0`, `<c>p1` in an update.

Names are not checked against the place they stand in. `u0` in a numerical flux is not u_i there: it is one
more symbol. `nu` in a flux or an update is an undeclared symbol (write `a*lam`).

### 2.4 Params

`params` maps a name to a number: a string (`"1"`, `"1/3"`, `"0.25"`) or a JSON number. Write fractions as
strings; a JSON `0.1` is taken as the binary float. Each param replaces its name, as an exact rational, in
`pde.flux`, `scheme.*`, and the expressions of `claims.entropy_stability` and `claims.stated_identity`. It is
not substituted in `claims.smooth_truncation.data`, in class conditions or in limiter bounds.

Every symbol of a scalar scheme other than the stencil names and `lam` has to be a param: an undeclared
symbol in the update makes `check` raise `KeyError` with the name (section 4). A value that is not a number
makes the spec not judged (one `UNKNOWN` row, `defined`).

## 3. The `claims` block

One key per parameter or study, not one per claim. "Range" is a list `[lo, hi]` of two numbers (strings such as
`"1/2"`, or JSON numbers) with lo <= hi; "number" is a string or a JSON number; all are read as exact rationals.
A range is a range of nu = a*dt/dx, signed like a, not of dt/dx.

<!-- claims-keys:begin -->
| Key | Type | Meaning, default |
|---|---|---|
| `claims.positive_cfl` | range | the nu-range of `positivity`. Absent: the check is `NOT_APPLICABLE` |
| `claims.monotone_cfl` | number c | `monotonicity` on the states with lam*abs(f'(u)) <= c. Absent: `NOT_APPLICABLE` (when the claim is named) |
| `claims.consistent_order` | integer p | the order of `truncation_order`. Absent: `NOT_APPLICABLE` |
| `claims.von_neumann_cfl` | range | the nu-range of `von_neumann`. Absent: `NOT_APPLICABLE` |
| `claims.tvd_cfl` | range | the nu-range of the TVD and local-maximum-principle checks. Absent: `NOT_APPLICABLE` |
| `claims.order.combined`, `claims.order.space`, `claims.order.time` | number p | the order claimed for each refinement study; `claims.order` is an object with any of the three, e.g. `{"combined": 1}`. Needs `test` |
| `claims.order_l1.combined`, `claims.order_linf.combined` | number p | the order of the combined study in the L1 / max norm. Needs `test` |
| `claims.smooth_truncation.order` | integer p | the pointwise truncation order claimed. The value of `claims.smooth_truncation` is an object |
| `claims.smooth_truncation.nu`, `claims.smooth_truncation.data`, `claims.smooth_truncation.placements` | lists | optional search data of the refutation: values of nu (default `["1/2", "1/3", "3/4"]`), profiles U(x) as expressions in `x` (default `["1 - x^2/2", "x^2/2 - 1", "x", "x^3"]`), grid offsets theta with x_i = theta*dx (default `["0", "1/2", "1/3"]`) |
| `claims.entropy_stability` | object | may be `{}`; absent and needed by a named claim, it is taken as `{}` |
| `claims.entropy_stability.eta`, `claims.entropy_stability.q` | expressions in `u` | the entropy pair; give both or neither. Default u^2/2, u^3/3 when the flux is u^2/2; otherwise `UNKNOWN` without a pair |
| `claims.entropy_stability.cfl` | number c | restricts the inequality to states with lam*abs(uL), lam*abs(uR) <= c. Default: all states |
| `claims.shock_speed.cases` | list, required in the block | Riemann problems with a shock: each `{"uL", "uR", "T", "lam"}` (numbers; lam = dt/dx of the run) |
| `claims.shock_speed.x0` | number | position of the jump on [0, 1]; default `"1/4"` |
| `claims.entropy_rarefaction.cases` | list, required in the block | Riemann problems with uL < uR: each `{"uL", "uR", "T"}`. Burgers' flux only |
| `claims.entropy_rarefaction.x0`, `claims.entropy_rarefaction.lams` | number; list | jump position, default `"1/2"`; the dt/dx values, default `["2/5", "37/100"]` |
| `claims.riemann.g`, `claims.riemann.cfl`, `claims.riemann.cases` | number; number; list | all three required in the block. g: gravity in the runs. cfl: the claimed CFL number c, lam*(abs(u) + sqrt(g h)) <= c. cases: each `{"hL", "uL", "hR", "uR", "T"}` (depth and velocity), with optional `"name"` and `"lams"` |
| `claims.riemann.x0`, `claims.riemann.lams` | number; list | defaults `"1/2"`, `["2/5", "37/100"]` |
| `claims.stated_identity.form` | string | `"entropy_balance"`, `"entropy_pair"`, `"viscosity_form"` or `"amplification"` |
| `claims.stated_identity.eta` | expression in `u` | required by `entropy_balance` and `entropy_pair` |
| `claims.stated_identity.q` | expression in `u` | required by `entropy_pair`: q' = eta' f' |
| `claims.stated_identity.entropy_flux` | expression in `uL`, `uR` | required by `entropy_balance`: the printed numerical entropy flux |
| `claims.stated_identity.dissipation` | expression in `um1`, `u0`, `up1` | `entropy_balance`: the printed right side times dx; default 0 |
| `claims.stated_identity.Q` | expression in `uL`, `uR`, `lam`, `nu` | required by `viscosity_form`: F = (f(uL) + f(uR))/2 - Q (uR - uL)/2 |
| `claims.stated_identity.g` | expression in `nu`, `z` only | required by `amplification`: the printed symbol of a linear update |
| `claims.stated_identity.let` | object, name to expression | names substituted, in order, into later entries and into the stated expressions |
| `claims.stated_identity.domain` | list of strings | conditions `"p > q"` or `"p >= q"`; a refuting point satisfies them |
| `claims.ssp.method`, `claims.ssp.property`, `claims.ssp.cfl` | method (1.3); string; number | all required. property: `"positivity"`, `"tvd"` or `"max_principle"`. The claim is for nu in [0, cfl] |
| `claims.ssp_class.stages`, `claims.ssp_class.c` | integer >= 1; number > 0 | the stage count s; the step ratio, dt <= c dt_FE |
| `claims.ssp_class.families` | list of strings | named sets of conditions: `"alpha_nonneg"`, `"beta_nonneg"`, `"alpha_row_sums_1"`, `"ratio_c"` (c beta_ik <= alpha_ik), `"abs_ratio_c"` (c abs(beta_ik) <= alpha_ik) |
| `claims.ssp_class.conditions` | list of strings | `"lhs REL rhs"`, REL one of `<=`, `>=`, `<`, `>`, `=`, linear in the coefficients, e.g. `"beta_10 <= alpha_10"` |
| `claims.tvd_monotone_class.conditions` | list of strings | `"lhs REL rhs"`, polynomial in `lam`, `a_lo`, `a_hi`, `b_lo`, `b_hi` |
| `claims.tvd_limiter_class.nu_max` | number > 0 | the claim is for 0 <= nu <= nu_max |
| `claims.tvd_limiter_class.pieces` | list of objects | `{"on": interval, "lo": bound, "hi": bound}`, lo and hi optional: lo(r) <= phi(r) <= hi(r) on the interval. An interval is `"(a, b]"`, `"[a, inf)"`, `"(-inf, 0]"`. A bound is a polynomial in `r` or one quotient of two with a denominator positive on the piece |
| `claims.tvd_limiter_class.zero_for_nonpositive_r` | boolean | `true` adds phi(r) = 0 for r <= 0; default false |
| `claims.ssp_coefficient.method` | method (1.3) | required |
| `claims.ssp_coefficient.relation` | string | `=`, `<=`, `>=`, `<`, `>`; default `=` |
| `claims.ssp_coefficient.value`, `claims.ssp_coefficient.other` | number; method | the right side: a value, or the C of another method. One of them; `other` wins |
<!-- claims-keys:end -->

Per claim kind. "Also reads" lists keys that [claim-kinds.md](claim-kinds.md) does not show in its Params
column: study data, and the parameters of the sufficient rows that can verify the claim.

<!-- claim-kinds:begin -->
| Claim kind | Keys | Minimal `claims` |
|---|---|---|
| `consistent`, `conservative` | none (the shock study, when present, also bears on `conservative`) | `{}` |
| `positive_under_cfl` | `positive_cfl` | `{"positive_cfl": ["0", "1"]}` |
| `entropy_stable_tadmor` | `entropy_stability.eta`, `.q` optional; also reads `.cfl` | `{"entropy_stability": {"cfl": "1"}}` |
| `selects_entropy_solution_semidiscrete` | none; also reads `entropy_stability` | `{}` |
| `monotone_under_cfl` | `monotone_cfl` | `{"monotone_cfl": "1"}` |
| `selects_entropy_solution` | none; also reads `monotone_cfl` (the row that can verify) and `entropy_rarefaction` (study) | `{"monotone_cfl": "1"}` |
| `consistent_order_p` | `consistent_order` | `{"consistent_order": 2}` |
| `von_neumann_stable_under_cfl` | `von_neumann_cfl` | `{"von_neumann_cfl": ["0", "1"]}` |
| `stable_for_small_cfl` | none | `{}` |
| `converges_order_p` | `order`, with `test`; also reads `consistent_order` and `von_neumann_cfl` (the Lax-Richtmyer row verifies only when `order` is `{"combined": p}` with p = `consistent_order` and a*`test.lam` lies in `von_neumann_cfl`) | `{"order": {"combined": 1}, "consistent_order": 1, "von_neumann_cfl": ["-1", "1"]}` |
| `correct_shock_speed` | none; also reads `shock_speed` (study), `monotone_cfl`, `tvd_cfl` (the rows that can verify) | `{"monotone_cfl": "1", "shock_speed": {"cases": [{"uL": "1", "uR": "0", "T": "1", "lam": "4/5"}]}}` |
| `limit_is_weak_solution` | none; also reads `shock_speed.cases` as candidates of the refutation | `{}` |
| `tvd_under_cfl`, `local_max_principle_under_cfl` | `tvd_cfl` | `{"tvd_cfl": ["0", "1"]}` |
| `truncation_order_smooth_data` | `smooth_truncation.order`; also reads `.nu`, `.data`, `.placements` | `{"smooth_truncation": {"order": 2}}` |
| `converges_order_p_l1`, `converges_order_p_linf` | `order_l1.combined`, `order_linf.combined`, with `test` | `{"order_l1": {"combined": 2}}` |
| `hyperbolic` | none (`pde.state`, `pde.parameters`, `pde.domain`) | `{}` |
| `positive_depth_under_cfl` | `riemann.cfl`; a `riemann` block also needs `g` and `cases` | `{"riemann": {"g": "1", "cfl": "1", "cases": [{"hL": "2", "uL": "0", "hR": "1", "uR": "0", "T": "1/5"}]}}` |
| `converges_to_riemann_solution` | none; also reads the whole `riemann` block (study) | `{"riemann": {"g": "1", "cfl": "9/10", "cases": [{"hL": "2", "uL": "0", "hR": "1", "uR": "0", "T": "1/5"}]}}` |
| `stated_identity` | `stated_identity.form` and the expressions its form requires | `{"stated_identity": {"form": "amplification", "g": "1 - nu*(1 - z^-1)"}}` |
| `ssp_preserves` | `ssp.method`, `ssp.property`, `ssp.cfl` | `{"ssp": {"method": "ssprk33", "property": "tvd", "cfl": "1"}}` |
| `ssp_class_preserves` | `ssp_class.stages`, `.c`, `.families`, `.conditions` | `{"ssp_class": {"stages": 1, "c": "1", "conditions": ["alpha_10 = 1", "beta_10 >= 0", "beta_10 <= alpha_10"]}}` |
| `tvd_monotone_class` | `tvd_monotone_class.conditions` | `{"tvd_monotone_class": {"conditions": ["lam >= 0", "a_lo >= 0", "b_hi <= 0", "lam*(a_hi - b_lo) <= 1"]}}` |
| `tvd_limiter_class` | `tvd_limiter_class.pieces`, `.nu_max`, `.zero_for_nonpositive_r` | `{"tvd_limiter_class": {"nu_max": "1", "zero_for_nonpositive_r": true, "pieces": [{"on": "(0, inf)", "lo": "0", "hi": "2*r/(1 + r)"}]}}` |
| `ssp_coefficient` | `ssp_coefficient.method`, `.relation`, `.value`, `.other` | `{"ssp_coefficient": {"method": "ssprk33", "relation": ">", "other": "rk4"}}` |
<!-- claim-kinds:end -->

A named claim whose key is absent is not an error: its check answers `NOT_APPLICABLE` and the claim is
`UNKNOWN`. A study block (`shock_speed`, `entropy_rarefaction`, `riemann`) runs whenever it is present, named
claim or not; it is a float run on several grids and is slow next to the exact checks.

## 4. Invalid specs and undecided ones

A spec is invalid when `load` or `check` raises; the command line then ends with a Python traceback and prints
no report. Everything else is a report, in which a mistake shows as `UNKNOWN` or `NOT_APPLICABLE`, or does not
show at all.

Raises (the message is the exception's text at the pin):

| Mistake | Exception |
|---|---|
| the file is not JSON | `json.JSONDecodeError` |
| a name in `named_claims` that is no claim kind of the layer | `ValueError: unknown named claims ['...']; known: [...]` |
| an expression of `pde` or `scheme` that does not parse | `ValueError` with a message of 2.1 |
| no `pde`, or no `scheme`, in a spec with a scheme claim; a `scheme` with neither field | `KeyError: 'pde'`, `KeyError: 'scheme'`, `KeyError: 'update'` |
| a symbol in a scalar update that is no stencil name, `lam` or param | `KeyError: '<the symbol>'` |
| a range that is not a list of two | `ValueError: not enough values to unpack (expected 2, got 1)` |
| a number that is none (in a range, `monotone_cfl`, a case) | `ValueError: Invalid literal for Fraction: '...'` |
| `consistent_order` that is no integer | `ValueError: invalid literal for int() with base 10: '...'` |
| a required key missing inside a block that is present (`stated_identity`: the expressions of its form; `entropy_stability`: `q` beside `eta`; `ssp`; `shock_speed`, `entropy_rarefaction`: `cases`; `riemann`: `g`, `cfl`, `cases`; `smooth_truncation`: `order`) | `KeyError: '<the key>'` |
| `smooth_truncation` given as a number | `TypeError: 'int' object is not subscriptable` |
| an entry of `stated_identity.domain` without `>` or `>=` | `ValueError: not enough values to unpack (expected 2, got 1)` |
| a system: a constraint other than `"positive"`; lists of different lengths; a list flux without `pde.state` | `ValueError: unsupported domain constraints {...}; only "positive" (> 0) is supported`; `ValueError: state, flux and numerical flux must have the same number of components`; `KeyError: 'state'` |

```json invalid-spec
{"name": "a claim name that does not exist", "pde": {"flux": "u"}, "scheme": {"numerical_flux": "uL"},
 "named_claims": ["positive"]}
```
<!-- raises: ValueError: unknown named claims ['positive']; known: -->

```json invalid-spec
{"name": "the speed a is not declared in params", "pde": {"flux": "a*u"}, "scheme": {"numerical_flux": "a*uL"},
 "named_claims": ["consistent"]}
```
<!-- raises: KeyError: 'a' -->

```json invalid-spec
{"name": "a flux that does not parse", "pde": {"flux": "u"}, "scheme": {"numerical_flux": "(uL + uR)/2 - |uR - uL|/2"},
 "named_claims": ["consistent"]}
```
<!-- raises: ValueError: cannot parse ' |uR - uL|/2' -->

```json invalid-spec
{"name": "a range with a bound that is no number", "pde": {"flux": "u"}, "scheme": {"numerical_flux": "uL"},
 "named_claims": ["positive_under_cfl"], "claims": {"positive_cfl": ["0", "one"]}}
```
<!-- raises: ValueError: Invalid literal for Fraction: 'one' -->

Does not raise:

| Mistake | What the report shows |
|---|---|
| a value in `params` that is no number; an expression that divides by something identically zero | the spec is not judged: one row `defined`, `UNKNOWN`, and every named claim `UNKNOWN` |
| an expression outside the exact fragment (2.2) | the exact rows that meet it are `UNKNOWN`, with the reason |
| a denominator that involves a state variable | every claim about all states is `UNKNOWN`; the detail says what holds where it is non-zero |
| a named claim without its key under `claims`; a misspelt key | the check is `NOT_APPLICABLE`, the claim `UNKNOWN` |
| an unknown `form`, `method`, `property`, family or `relation`; a class condition or piece that does not parse; `stages` or `c` missing | an `UNKNOWN` row with the reason |
| a check outside its scope (positivity for a nonlinear flux, Tadmor's check for an update without a numerical flux) | `NOT_APPLICABLE`, the claim `UNKNOWN` |
| lo > hi in `von_neumann_cfl` or `tvd_cfl` | `UNKNOWN`, "empty CFL range" |
| lo > hi in `positive_cfl` | nothing: the range is not tested, and the row can read `VERIFIED` |
| a stencil name inside a numerical flux; an unknown top-level field | nothing: the name is one more symbol, the field is ignored |

```json spec
{"name": "not judged: a param that is no number", "pde": {"flux": "a*u"}, "params": {"a": "one"},
 "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["consistent"]}
```
<!-- verdicts: consistent=UNKNOWN -->

```json spec
{"name": "undecided: sin is outside the exact fragment; the positivity range is missing",
 "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL + sin(uL) - sin(uL)"},
 "named_claims": ["consistent", "positive_under_cfl"]}
```
<!-- verdicts: consistent=UNKNOWN positive_under_cfl=UNKNOWN -->

## 5. What a spec fixes that a sentence may leave open

A spec is one scheme with one set of numbers. Where the sentence is more general, the spec narrows it, and the
verdict is about the spec:

- the flux f: "a scalar conservation law" becomes `a*u` or `u^2/2`; the limiter checks, positivity, von Neumann,
  truncation order and the linear TVD checks exist for f = a*u only, the rarefaction study for u^2/2 only;
- the value and the sign of every constant: a speed `a`, an entropy-fix `delta`; "for a > 0" becomes `a = 1`;
- the numerical flux itself: "a monotone flux", "any limiter in Sweby's region" become one flux, unless the
  claim is a class claim (1.4);
- the stencil: three points for Tadmor's check and for systems, at most five elsewhere;
- the CFL range, as a closed range of nu = a*dt/dx with explicit ends, or the bound c of lam*abs(f'(u)) <= c;
  "under a suitable CFL condition" has no spelling;
- dt/dx fixed as dx -> 0 in every statement about a limit or an order; schemes with dt = O(dx^2) have no
  spelling;
- the grid: uniform, periodic for conservation, TVD, the linear checks and the order studies; the Riemann
  studies run on [0, 1] with transmissive boundaries; no boundary condition can be stated;
- the time stepping: the update as written is one forward-Euler-type step, or the Runge-Kutta method of
  `claims.ssp`;
- the entropy pair (default u^2/2, u^3/3 for Burgers) and the sense of entropy stability (Tadmor's
  semi-discrete inequality);
- the order p as an integer, read as "at least p"; the norm (l2 behind the Lax-Richtmyer row, L1 or max only
  as float studies);
- the data of every float study: the test problem, T, dt/dx, the grids, the Riemann states;
- for a system: the domain (`h > 0`) and the positive parameters; one space dimension always.

## 6. Example specs

| Variant | Files under `schemes/` |
|---|---|
| scalar, numerical flux, linear | `advection-upwind.json`, `advection-lax-friedrichs.json`, `advection-lax-wendroff.json` |
| scalar, numerical flux with `abs`-type terms, nonlinear, with studies | `burgers-rusanov.json`, `burgers-engquist-osher.json`, `burgers-lax-friedrichs.json` |
| a param other than the speed | `burgers-roe-harten-fix.json` |
| scalar, `update` (non-conservative) | `broken-burgers-nonconservative.json` |
| refuted claims | `broken-advection-ftcs.json`, `broken-advection-lax-friedrichs-wide-cfl.json`, `broken-burgers-roe-no-entropy-fix.json` |
| limiter, four-point flux | `limiters/advection-minmod.json`, `limiters/advection-superbee.json`, `limiters/burgers-muscl-minmod-rusanov.json` |
| pointwise truncation order | `limiters/broken-advection-minmod-second-order.json` |
| SSP time stepping | `ssp/advection-upwind-ssprk33.json`, `ssp/advection-muscl-minmod-ssprk33.json`, `ssp/advection-upwind-rk4.json` |
| stated identity, one per form | `identity/entropy-balance-burgers-corrected.json`, `identity/entropy-pair-burgers.json`, `identity/viscosity-lax-friedrichs.json`, `identity/amplification-upwind.json` |
| stated identity outside the fragment | `identity/entropy-pair-burgers-log.json` |
| system | `systems/shallow-water-lax-friedrichs.json`, `systems/shallow-water-rusanov.json`, `systems/broken-shallow-water-nonconservative.json` |
| class claims | none under `schemes/`; the three blocks of 1.4 |

## 7. True of commit dbcf669

This document is true of commit dbcf669 of main. The files of that commit that define the format:

- `physverify/expr.py`: the syntax of expressions (`parse`), the functions, `substitute`;
- `physverify/schemes/__init__.py`: `load`, `check`, which checks a spec asks for, the rule for specs that are
  not defined, the class-only route;
- `physverify/schemes/claims.py`: the claim names accepted in `named_claims`;
- `physverify/schemes/checks.py`: `pde.flux`, `scheme.*`, `params`, `positive_cfl`, `monotone_cfl`,
  `entropy_stability`;
- `physverify/schemes/poly.py`, `physverify/defined.py`: the exact fragment and the denominators;
- `physverify/schemes/linear.py` (`consistent_order`, `von_neumann_cfl`, `tvd_cfl`),
  `physverify/schemes/limiters.py` (`tvd_cfl`, `smooth_truncation`), `physverify/schemes/convergence.py`
  (`test`, `order`, `order_l1`, `order_linf`), `physverify/schemes/shock.py` (`shock_speed`),
  `physverify/schemes/entropy.py` (`entropy_rarefaction`), `physverify/schemes/identity.py`
  (`stated_identity`), `physverify/schemes/systems.py` (`pde.state`, `pde.parameters`, `pde.domain`,
  `riemann`), `physverify/schemes/ssp.py` (`ssp`, the methods), `physverify/schemes/ssp_class.py` (`ssp_class`,
  `ssp_coefficient`), `physverify/schemes/harten_class.py` (`tvd_monotone_class`, `tvd_limiter_class`).

`tests/test_spec_format_doc.py` extracts `physverify/` of that commit and runs every tagged block of this
document against it, and against the working tree.
