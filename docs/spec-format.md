# The spec format of the scheme checker

A spec is one JSON object in one file. `python -m physverify.schemes <spec.json>` reads it with `json.loads`
(`load`) and hands it to `check`, which returns an object with two keys: `checks`, one row per check that ran,
and `claims`, one verdict per name of `named_claims`, in order ([3.4](#34-verdicts)). There is no schema and no
separate validation step: a field is read when a check needs it, so a mistake is found (or not) at that moment
([section 4](#4-invalid-specs-and-undecided-ones)). The statement of each claim kind is in
[claim-kinds.md](claim-kinds.md), layer `schemes`. Reconstruction specs (`python -m physverify.reconstruction`)
have another format: [reconstruction-spec-format.md](reconstruction-spec-format.md).

Everything here is true of commit dbcf669 of main, called the pin below (section 7). Where the pin answers wrongly,
the answer is described as it is and marked "a fault of the pin". Except: the amendment of 2026-12-01 (section 4)
describes the answers to ill-posed input as the checker gives them after it, with the pin's answer beside them; and
the seven class kinds added after dbcf669 (1.4) are not in the pin's code: their keys and rows are true of the
checker the pin file of outside set 4 names (its `checker_commit`), as is everything else here (section 7).
Sentences marked "main only" (the amendment of 2026-12-16, section 4) are true of main after dbcf669 only.

Tagged blocks are tested (`tests/test_spec_format_doc.py`): `json spec` parses and gives the verdicts in the
comment under it (and, where the comment goes on with "at dbcf669", the pin's answer at the pin), `json
invalid-spec` raises what its comment says, `expr valid` / `expr invalid` go through the
expression parser. A block whose comment starts with "main only:" is run on the working tree only.

## 1. Top-level fields

<!-- top-level:begin -->
| Field | Type | Required | Meaning | Read by |
|---|---|---|---|---|
| `name` | string | by the command line only | a title | the report (`check` does not read it). Without it the command line runs the checks and then ends with `KeyError: 'name'`, printing no report |
| `pde` | object | yes, unless every named claim is a class claim (1.4) | the conservation law u_t + f(u)_x = 0 | every scheme check |
| `scheme` | object | as `pde` | the discretisation | every scheme check |
| `params` | object, name to number (a string such as `"1"`, `"1/3"`, `"0.25"`; 2.4) | no (default `{}`) | constants substituted into the expressions | every expression read through the spec |
| `named_claims` | list of claim names | no (default `[]`) | the claims to judge; names from [claim-kinds.md](claim-kinds.md), layer `schemes` | `check` |
| `claims` | object | no (default `{}`) | the parameters of the claims and the data of the studies ([section 3](#3-the-claims-block-and-the-verdicts)) | see section 3 |
| `test` | object | no | the smooth test problem of the order studies (1.5) | `order/*`, `order_l1/*`, `order_linf/*`, `lax_richtmyer_scope` |
<!-- top-level:end -->

No other top-level field is read. An unknown key, here or in any block, is ignored: a misspelt key is an absent key.
Main only: `python -m physverify SPEC.json` prints a warning that names the ignored keys. They change no verdict, except under `pde` and `scheme`: a key there that no check reads (`pde.source`, a misspelt key, `scheme.update` beside a `numerical_flux`) makes every named claim about the pde and the scheme `UNKNOWN`, one that would be `REFUTED` included, and the reason names the key. `MALFORMED` stays, the raw rows stay, and a class claim (1.4) keeps its verdict.

With `named_claims` empty the report has raw check rows and no claim verdicts.

### 1.1 Scalar schemes

- `pde.flux` (string, required): f as an expression in `u`.
- `scheme.numerical_flux` (string): F_{i+1/2} as an expression in `uL`, `uR` (and `uLL`, `uRR` for a four-point
  flux), `lam` and the params. The update is then u0 - lam*(F_{i+1/2} - F_{i-1/2}).
- `scheme.update` (string): u_i^{n+1} as an expression in `um1`, `u0`, `up1` (and `um2`, `up2`), `lam` and the
  params. Read only when `numerical_flux` is absent; one of the two is required. A non-conservative scheme can
  only be written this way.
- `pde.state`, `pde.parameters`, `pde.domain` are not read for a scalar spec. Main only: they make its claims `UNKNOWN` (section 1).

```json spec
{"name": "Lax-Friedrichs, linear advection a = 1", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"},
 "named_claims": ["consistent", "conservative", "positive_under_cfl"], "claims": {"positive_cfl": ["0", "1"]}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED positive_under_cfl=VERIFIED -->

```json spec
{"name": "Lax-Wendroff, linear advection, written as an update", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"update": "u0 - a*lam*(up1 - um1)/2 + (a*lam)^2*(up1 - 2*u0 + um1)/2"},
 "named_claims": ["consistent", "conservative", "consistent_order_p", "von_neumann_stable_under_cfl", "positive_under_cfl"],
 "claims": {"consistent_order": 2, "von_neumann_cfl": ["0", "1"], "positive_cfl": ["0", "1"]}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED consistent_order_p=VERIFIED von_neumann_stable_under_cfl=VERIFIED positive_under_cfl=REFUTED -->

```json spec
{"name": "Rusanov, Burgers", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2"},
 "named_claims": ["consistent", "conservative", "entropy_stable_tadmor", "monotone_under_cfl"], "claims": {"entropy_stability": {}, "monotone_cfl": "1/3"}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED entropy_stable_tadmor=VERIFIED monotone_under_cfl=VERIFIED -->

A limiter spec is a scalar spec whose flux uses `uLL` or `uRR` (or whose update uses `um2`, `up2`), usually with
`minmod`, `min`, `max`. The form switches nothing on: the named claims and the keys fix which checks run, and
each check reads the wider stencil where it can ([3.5](#35-the-scope-of-each-check)). For f = a*u that gives
exact checks for TVD, the local maximum principle, monotonicity, the pointwise truncation order and SSP time
stepping; for a nonlinear flux, consistency, conservation, the searches for a steady or stationary wrong step
and the float studies, the rest being `UNKNOWN` (second block below). An SSP spec has a `claims.ssp` block and
a scheme that is a forward-Euler step: a numerical flux free of `lam`, or an update u0 + lam*G with G free of
`lam`. A stated-identity spec has a `claims.stated_identity` block.

```json spec
{"name": "minmod flux limiter, linear advection", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)"}, "named_claims": ["tvd_under_cfl"], "claims": {"tvd_cfl": ["0", "1"]}}
```
<!-- verdicts: tvd_under_cfl=VERIFIED -->

```json spec
{"name": "MUSCL with minmod slopes and the Rusanov flux, Burgers: what a limiter spec with a nonlinear flux gets", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "((uL + minmod(uR - uL, uL - uLL)/2)^2 + (uR - minmod(uRR - uR, uR - uL)/2)^2)/4 - max(abs(uL + minmod(uR - uL, uL - uLL)/2), abs(uR - minmod(uRR - uR, uR - uL)/2))/2*((uR - minmod(uRR - uR, uR - uL)/2) - (uL + minmod(uR - uL, uL - uLL)/2))"},
 "named_claims": ["consistent", "conservative", "tvd_under_cfl", "monotone_under_cfl", "entropy_stable_tadmor", "truncation_order_smooth_data"],
 "claims": {"tvd_cfl": ["0", "1/2"], "monotone_cfl": "1/2", "smooth_truncation": {"order": 2}}}
```
<!-- verdicts: consistent=VERIFIED conservative=VERIFIED tvd_under_cfl=UNKNOWN monotone_under_cfl=UNKNOWN entropy_stable_tadmor=UNKNOWN truncation_order_smooth_data=UNKNOWN -->

```json spec
{"name": "upwind with SSPRK(3,3): positivity up to nu = 1", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"},
 "named_claims": ["ssp_preserves"], "claims": {"ssp": {"method": "ssprk33", "property": "positivity", "cfl": "1"}}}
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
  [systems.md](systems.md) describes the checks of a system.

The checks of a system are `hyperbolicity`, `consistency`, `conservation`, the Riemann studies when
`claims.riemann` is present, `depth_positivity_exact` when `positive_depth_under_cfl` is named and, main only, `euler_positivity` and `maxwell_energy` (3.2). The Riemann
studies and the depth check are for shallow water only: state `["h", "m"]`, flux `["m", "m^2/h + g*h^2/2"]`,
parameter `g`.

```json spec
{"name": "Lax-Friedrichs, shallow water", "pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"], "parameters": {"g": "positive"}, "domain": {"h": "positive"}},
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
`tvd_limiter_class` or one of the seven class kinds added after dbcf669 (`local_max_principle_monotone_class`,
the four `_exists` kinds, `godunov_order_barrier`, `conservation_class`; their rows in 3.3) or
`tvd_incremental_form`, `max_principle_incremental_form` (added 2026-12-02), the spec is
about a class of methods or schemes: `pde` and `scheme` are not read and may be left out. A class claim may also
stand in a spec that has a scheme.

```json spec
{"name": "three classes and one coefficient: monotone flux bounds, Sweby's region, two-stage Shu-Osher methods, C(SSPRK(3,3)) = 1",
 "named_claims": ["tvd_monotone_class", "tvd_limiter_class", "ssp_class_preserves", "ssp_coefficient"],
 "claims": {"tvd_monotone_class": {"conditions": ["lam >= 0", "a_lo >= 0", "b_hi <= 0", "lam*(a_hi - b_lo) <= 1"]},
  "tvd_limiter_class": {"nu_max": "1", "zero_for_nonpositive_r": true, "pieces": [{"on": "(0, 1]", "lo": "0", "hi": "2*r"}, {"on": "[1, inf)", "lo": "0", "hi": "2"}]},
  "ssp_class": {"stages": 2, "c": "1", "families": ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1", "ratio_c"]},
  "ssp_coefficient": {"method": "ssprk33", "relation": "=", "value": "1"}}}
```
<!-- verdicts: tvd_monotone_class=VERIFIED tvd_limiter_class=VERIFIED ssp_class_preserves=VERIFIED ssp_coefficient=VERIFIED -->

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
a*u +              =>  expected None, got None
uL <= uR           =>  cannot parse ' <= uR'
```

In these messages `None` is the end of the input. `expected None, got None` is that of an expression that ends
where an operand is expected (`a*u +`, `u^`, `-`).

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

Division has consequences of its own even inside the fragment. A denominator in `lam` (the `2*lam` of
Lax-Friedrichs), in a param, or in a variable a system declares positive adds one line to every exact verdict it
touches, "assumes: every denominator the spec writes is non-zero: 2 * lam"; the verdict word is unchanged. A
denominator that involves a state variable (`1/uR`, `uL/uL`) makes every claim about all states `MALFORMED`
when it is exactly 0 at a rational state (the spec is then undefined at a state the claim quantifies over; the
witness is that state, e.g. uR = 0), and `UNKNOWN` when no such state is found (`1/(uR^2 + 1)`; the detail
is the reason a check that reads the denominator gives, "division by a sum is outside the polynomial fragment",
or, from a check that would be `VERIFIED` without reading it, what holds where the denominator is non-zero:
section 4); a denominator that is identically zero (`1/(uL - uL)`)
makes the whole spec not judged (`MALFORMED`). Since the amendment of 2026-12-01; at the pin (section 7) both
were `UNKNOWN`.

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

`params` maps a name to a number. Write every value as a string (`"1"`, `"1/3"`, `"0.25"`): it is then the
exact rational. A JSON integer is the same number; a JSON `0.1` is taken as the binary float next to 1/10, so a
verdict can differ from that of `"0.1"`. Each param replaces its name, as an exact rational, in
`pde.flux`, `scheme.*`, and the expressions of `claims.entropy_stability` and `claims.stated_identity`. It is
not substituted in `claims.smooth_truncation.data`, in class conditions or in limiter bounds.

Every symbol of a scalar scheme other than the stencil names and `lam` has to be a param: an undeclared
symbol in the update makes `check` raise `KeyError` with the name (section 4). A value that is not a number
makes the spec not judged (one `MALFORMED` row, `defined`; `UNKNOWN` at the pin).

## 3. The `claims` block and the verdicts

One key per parameter or study, not one per claim. "Number" is a string such as `"1/2"` (preferred) or a JSON
number; "range" is a list `[lo, hi]` of two numbers. Strings are read as exact rationals.

### 3.1 CFL keys and the sign of `lam`

The keys that end in `cfl` bound four different quantities:

| Key | Type | The quantity bounded |
|---|---|---|
| `positive_cfl`, `von_neumann_cfl`, `tvd_cfl` | range `[lo, hi]` | nu = a*dt/dx with the sign of a: the claim is for every real nu with lo <= nu <= hi; lam > 0 is not assumed |
| `monotone_cfl` | number c > 0 | lam*abs(f'(u)) <= c at each state of the stencil, with lam > 0 (a five-point update of f = a*u: abs(nu) <= c) |
| `entropy_stability.cfl` | number c > 0 | lam*abs(uL) <= c and lam*abs(uR) <= c, with lam > 0: the states of the inequality, for a flux that contains `lam` |
| `ssp.cfl` | number c >= 0 | the upper end of the range 0 <= nu <= c, whatever the sign of a |
| `riemann.cfl` | number c | lam*(abs(u) + sqrt(g h)) <= c at every stencil state (shallow water); a float run above c is left out |

For the three range keys the checks put lam = nu/a into the update and decide the statement at every nu of the
range. So, for a > 0:

- The negative part of a range is tested, and it is a statement about dt/dx < 0: upwind (`a*uL`) is verified on
  `["0", "1"]` and refuted on `["-1", "1"]`, Lax-Friedrichs is verified on both (first two blocks below).
- "CFL number at most 1" is `["0", "1"]` for each of the three keys; for a < 0 it is `["-1", "0"]`. The blocks
  of this document use a > 0 and a range that starts at `"0"`, except those of this subsection.
- nu = 0 belongs to a range that contains it and is tested (dt = 0). A refutation whose witness is at nu = 0 is
  not counted for a spec that divides by `lam`: the row is `UNKNOWN`.
- For a limiter scheme the two searches for a counterexample (`tv_increase`, `max_principle_violation`) try only
  nu with dt/dx > 0: the negative part of its range can be verified or left `UNKNOWN`, not refuted.
- lo > hi is answered `MALFORMED` ("ill-posed: empty CFL range") for every range key (section 4; at the pin it
  was not rejected, and the keys did not treat it alike).

The other keys assume lam > 0 where the table says so (the verdict lists "lam = dt/dx > 0") and say nothing
about the sign of nu. `ssp.cfl` does not: for a < 0 its range is dt/dx <= 0, so an SSP spec needs a > 0 (third
block). `claims.tvd_limiter_class.nu_max` is the range 0 <= nu <= nu_max. In
`claims.tvd_monotone_class.conditions`, `lam` is a symbol without a sign: `"lam >= 0"` has to be one of the
conditions. `stable_for_small_cfl` has no key: it is about dt > 0 and 0 < abs(nu) <= nu0, for either sign of a.

```json spec
{"name": "upwind, a = 1, on a range of nu with a negative part", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"},
 "named_claims": ["positive_under_cfl", "von_neumann_stable_under_cfl", "tvd_under_cfl"],
 "claims": {"positive_cfl": ["-1", "1"], "von_neumann_cfl": ["-1", "1"], "tvd_cfl": ["-1", "1"]}}
```
<!-- verdicts: positive_under_cfl=REFUTED von_neumann_stable_under_cfl=REFUTED tvd_under_cfl=REFUTED -->

```json spec
{"name": "Lax-Friedrichs, a = 1, on the same range", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"}, "named_claims": ["positive_under_cfl", "von_neumann_stable_under_cfl", "tvd_under_cfl"],
 "claims": {"positive_cfl": ["-1", "1"], "von_neumann_cfl": ["-1", "1"], "tvd_cfl": ["-1", "1"]}}
```
<!-- verdicts: positive_under_cfl=VERIFIED von_neumann_stable_under_cfl=VERIFIED tvd_under_cfl=VERIFIED -->

```json spec
{"name": "upwind for a = -1: the range is [-1, 0]; ssp.cfl is 0 <= nu <= 1, the wrong side", "pde": {"flux": "a*u"}, "params": {"a": "-1"},
 "scheme": {"numerical_flux": "a*uR"}, "named_claims": ["positive_under_cfl", "ssp_preserves"],
 "claims": {"positive_cfl": ["-1", "0"], "ssp": {"method": "ssprk33", "property": "positivity", "cfl": "1"}}}
```
<!-- verdicts: positive_under_cfl=VERIFIED ssp_preserves=REFUTED -->

### 3.2 The keys

<!-- claims-keys:begin -->
| Key | Type | Meaning, default |
|---|---|---|
| `claims.positive_cfl` | range | the nu-range of `positivity`. Absent: the check is `NOT_APPLICABLE` |
| `claims.monotone_cfl` | number c | `monotonicity` on the states with lam*abs(f'(u)) <= c. Absent: `NOT_APPLICABLE` |
| `claims.consistent_order` | integer p >= 0 | the order of `truncation_order` (3.6). Absent: `NOT_APPLICABLE` |
| `claims.von_neumann_cfl` | range | the nu-range of `von_neumann`. Absent: `NOT_APPLICABLE` |
| `claims.tvd_cfl` | range | the nu-range of the TVD and local-maximum-principle checks. Absent: `NOT_APPLICABLE` |
| `claims.order.combined`, `claims.order.space`, `claims.order.time` | number p | the order claimed for each refinement study (3.6); `claims.order` is an object with any of the three, e.g. `{"combined": 1}`. Needs `test` |
| `claims.order_l1.combined`, `claims.order_linf.combined` | number p | the order of the combined study in the L1 / max norm. Needs `test` |
| `claims.smooth_truncation.order` | integer p | the pointwise truncation order claimed. The value of `claims.smooth_truncation` is an object |
| `claims.smooth_truncation.nu`, `claims.smooth_truncation.data`, `claims.smooth_truncation.placements` | lists | optional search data of the refutation: values of nu (default `["1/2", "1/3", "3/4"]`), profiles U(x) as expressions in `x` (default `["1 - x^2/2", "x^2/2 - 1", "x", "x^3"]`), grid offsets theta with x_i = theta*dx (default `["0", "1/2", "1/3"]`) |
| `claims.entropy_stability` | object | may be `{}`; absent and needed by a named claim, it is taken as `{}` |
| `claims.entropy_stability.eta`, `claims.entropy_stability.q` | expressions in `u` | the entropy pair; give both or neither (half a pair is `MALFORMED`, section 4). Default u^2/2, u^3/3 when the flux is u^2/2; otherwise `UNKNOWN` without a pair |
| `claims.entropy_stability.cfl` | number c | restricts the inequality to states with lam*abs(uL), lam*abs(uR) <= c. Default: all states |
| `claims.shock_speed.cases` | list, required in the block | Riemann problems with a shock: each `{"uL", "uR", "T", "lam"}` (numbers; lam = dt/dx of the run) |
| `claims.shock_speed.x0` | number | position of the jump on [0, 1]; default `"1/4"` |
| `claims.entropy_rarefaction.cases` | list, required in the block | Riemann problems with uL < uR: each `{"uL", "uR", "T"}`. Burgers' flux only |
| `claims.entropy_rarefaction.x0`, `claims.entropy_rarefaction.lams` | number; list | jump position, default `"1/2"`; the dt/dx values, default `["2/5", "37/100"]` |
| `claims.riemann.g`, `claims.riemann.cfl`, `claims.riemann.cases` | number; number; list | shallow water: all three required in the block. g: gravity in the runs. cfl: the claimed CFL number c, lam*(abs(u) + sqrt(g h)) <= c. cases: each `{"hL", "uL", "hR", "uR", "T"}` (depth and velocity), with optional `"name"` and `"lams"`. Main only, a scalar spec (Burgers' flux u^2/2 only): g is not read; cases is required, each `{"uL", "uR", "T"}` with optional `"name"` and `"lams"`; cfl absent makes the row `UNKNOWN`; T > 0 and 0 < lam*max(abs(uL), abs(uR)) <= c are checked exactly for each case and lam |
| `claims.riemann.x0`, `claims.riemann.lams` | number; list | defaults `"1/2"`, `["2/5", "37/100"]` |
| `claims.stated_identity.form` | string | `"entropy_balance"`, `"entropy_pair"`, `"viscosity_form"` or `"amplification"`; main only, also `"flux_equality"` |
| `claims.stated_identity.eta` | expression in `u` | required by `entropy_balance` and `entropy_pair` |
| `claims.stated_identity.q` | expression in `u` | required by `entropy_pair`: q' = eta' f' |
| `claims.stated_identity.entropy_flux` | expression in `uL`, `uR` | required by `entropy_balance`: the printed numerical entropy flux |
| `claims.stated_identity.dissipation` | expression in `um1`, `u0`, `up1` | `entropy_balance`: the printed right side times dx; default 0 |
| `claims.stated_identity.Q` | expression in `uL`, `uR`, `lam`, `nu` | required by `viscosity_form`: F = (f(uL) + f(uR))/2 - Q (uR - uL)/2 |
| `claims.stated_identity.g` | expression in `nu`, `z` only | required by `amplification`: the printed symbol of a linear update |
| `claims.stated_identity.let` | object, name to expression | names substituted, in order, into later entries and into the stated expressions. Main only, in `flux_equality`: also into `lhs`, the targets and the conditions of `branches`; a let named like `u`, `uL`, `uR`, `lam`, `nu` or a param makes the row `UNKNOWN` |
| `claims.stated_identity.domain` | list of strings | conditions `"p > q"` or `"p >= q"`; a refuting point satisfies them. Main only, in `flux_equality`: each condition (and each condition of `branches`) affine in the variables, or the row is `UNKNOWN`; the claim is about the states of the domain where every denominator the block writes (in LHS, the targets and the conditions) is non-zero |
| `claims.ssp.method`, `claims.ssp.property`, `claims.ssp.cfl` | method (1.3); string; number | all required. property: `"positivity"`, `"tvd"` or `"max_principle"` (the global one: between the smallest and the largest value of the data). The claim is for nu in [0, cfl] |
| `claims.ssp_class.stages`, `claims.ssp_class.c` | integer >= 1; number > 0 | the stage count s; the step ratio, dt <= c dt_FE |
| `claims.ssp_class.families` | list of strings | named sets of conditions: `"alpha_nonneg"`, `"beta_nonneg"`, `"alpha_row_sums_1"`, `"ratio_c"` (c beta_ik <= alpha_ik), `"abs_ratio_c"` (c abs(beta_ik) <= alpha_ik) |
| `claims.ssp_class.conditions` | list of strings | `"lhs REL rhs"`, REL one of `<=`, `>=`, `<`, `>`, `=`, linear in the coefficients, e.g. `"beta_10 <= alpha_10"` |
| `claims.tvd_monotone_class.conditions` | list of strings | `"lhs REL rhs"`, polynomial in `lam`, `a_lo`, `a_hi`, `b_lo`, `b_hi` |
| `claims.tvd_limiter_class.nu_max` | number > 0 | the claim is for 0 <= nu <= nu_max |
| `claims.tvd_limiter_class.pieces` | list of objects | `{"on": interval, "lo": bound, "hi": bound}`, lo and hi optional: lo(r) <= phi(r) <= hi(r) on the interval. An interval is `"(a, b]"`, `"[a, inf)"`, `"(-inf, 0]"`. A bound is a polynomial in `r` or one quotient of two with a denominator positive on the piece |
| `claims.tvd_limiter_class.zero_for_nonpositive_r` | boolean | `true` adds phi(r) = 0 for r <= 0; default false |
| `claims.local_max_principle_monotone_class.conditions` | list of strings | as `claims.tvd_monotone_class.conditions`; the property is the local maximum principle |
| `claims.tvd_monotone_class_exists.conditions`, `claims.local_max_principle_monotone_class_exists.conditions` | list of strings | as `claims.tvd_monotone_class.conditions`; the claim is that SOME flux of the class has the property |
| `claims.tvd_incremental_form.C`, `claims.tvd_incremental_form.D` | strings | polynomials in named per-interface quantities (and global ones): the coefficients C_{j+1/2}, D_{j+1/2} of v_j = u_j + C_{j+1/2} (u_j+1 - u_j) - D_{j-1/2} (u_j - u_j-1); give these or Q and nu |
| `claims.tvd_incremental_form.Q`, `claims.tvd_incremental_form.nu` | strings | the viscosity form instead: Q_{j+1/2} and nu_{j+1/2} = lam (f_j+1 - f_j)/(u_j+1 - u_j), polynomials as above; read as C = (Q - nu)/2, D = (Q + nu)/2 |
| `claims.tvd_incremental_form.conditions` | non-empty list of strings, optional | `"lhs REL rhs"`, polynomial in the quantities: the class is every choice of a point of these conditions at each interface |
| `claims.tvd_incremental_form.global` | non-empty list of strings, optional | names that take one value at every interface (lam, a fixed CFL number); left out: none |
| `claims.max_principle_incremental_form.C`, `claims.max_principle_incremental_form.D`, `claims.max_principle_incremental_form.Q`, `claims.max_principle_incremental_form.nu` | strings | as for `tvd_incremental_form`; the property is the local maximum principle |
| `claims.max_principle_incremental_form.conditions`, `claims.max_principle_incremental_form.global` | non-empty list of strings, optional | as for `tvd_incremental_form`; `global` matters here: the two coefficients acting on cell j come from two interfaces, which share only the global names |
| `claims.tvd_limiter_class_exists.nu_max` | number > 0 | as `claims.tvd_limiter_class.nu_max` |
| `claims.tvd_limiter_class_exists.pieces` | list of objects | as `claims.tvd_limiter_class.pieces`; the claim is that SOME limiter within the pieces is TVD for 0 <= nu <= nu_max |
| `claims.tvd_limiter_class_exists.zero_for_nonpositive_r` | boolean | as `claims.tvd_limiter_class.zero_for_nonpositive_r` |
| `claims.ssp_class_preserves_exists.stages`, `claims.ssp_class_preserves_exists.c` | integer >= 1; number > 0 | as `claims.ssp_class.stages`, `claims.ssp_class.c`; the claim is that SOME method of the class keeps every convex property under dt <= c dt_FE |
| `claims.ssp_class_preserves_exists.families` | list of strings | as `claims.ssp_class.families` |
| `claims.ssp_class_preserves_exists.conditions` | list of strings | as `claims.ssp_class.conditions` |
| `claims.godunov_order_barrier.stencil`, `claims.godunov_order_barrier.nu_range` | `[jmin, jmax]`, two integers with jmin <= jmax; range | optional: the offsets j of v_i = sum_j c_j u_{i+j} (any finite stencil when absent) and the nu-range (every nu when absent). The claim is "monotone linear schemes are at most first order"; "they are second order" is this kind negated. A range or class with no member is `MALFORMED` |
| `claims.conservation_class.stencil` | `[jmin, jmax]`, two integers with jmin <= jmax | optional: the stencil of the numerical flux (any stencil when absent); the claim is conservation of sum_i u_i on periodic grids for every flux in conservation form |
| `claims.ssp_coefficient.method` | method (1.3) | required |
| `claims.ssp_coefficient.relation` | string | `=`, `<=`, `>=`, `<`, `>`; default `=` |
| `claims.ssp_coefficient.value`, `claims.ssp_coefficient.other` | number; method | the right side: a value, or the C of another method. One of them; `other` wins |
<!-- claims-keys:end -->

"Absent: `NOT_APPLICABLE`" means: `positivity` runs for every scalar spec and gives that row without its key.
The other checks run when their key is present or their claim is named, so a named claim without its key gets a
`NOT_APPLICABLE` row and is `UNKNOWN`; with neither there is no row.

Main only, the form `flux_equality` reads three more keys of `stated_identity`, the TVD checks read
`claims.courant_speed`, the SSP checks read `claims.ssp.state_range` and `claims.ssp.cells`, the check of the 1D Euler
equations reads `claims.positivity`, and the check of the 1D Maxwell equations reads `claims.em_energy`. They are kept out of the table above, which lists the keys the pinned checker reads:

<!-- main-only-keys:begin -->
| Key | Type | Meaning, default |
|---|---|---|
| `claims.stated_identity.lhs` | expression in `uL`, `uR`, `lam` and the params | the left side; default `scheme.numerical_flux` (with neither, the row is `UNKNOWN`) |
| `claims.stated_identity.target` | expression as `lhs`, or `"godunov"` | the right side. `"godunov"`: the exact Godunov flux of `pde.flux`, generated as five branches, for a quadratic flux a*u^2 + b*u + c with rational a != 0 written without a denominator or sqrt only (any other flux: `UNKNOWN`). Exactly one of `target` and `branches` (both or neither: `UNKNOWN`) |
| `claims.stated_identity.branches` | non-empty list of objects | instead of `target`: each `{"when": [conditions], "target": expression}`, conditions as in `domain`. LHS equals the target of each branch on the states of the domain where its conditions hold; a state of the domain that no branch covers (and where LHS has a value) makes the row `MALFORMED`, a gap, not a counterexample |
| `claims.courant_speed` | expression in `uL`, `uR` only | a scalar spec, for a flux that is not linear: `tvd_cfl` then bounds lam times the largest abs(s(u_j, u_j+1)) of this speed s over the interfaces, instead of a*lam. Read only with `tvd_cfl` or a named claim that needs it. Absent: `tvd_cfl` needs a linear flux |
| `claims.ssp.state_range` | `[lo, hi]`, two numbers | a scalar spec: the SSP claim is then about data with every value in [lo, hi], and says that the new values are in [lo, hi], for every lam >= 0 with lam*max(abs(lo), abs(hi)) <= `cfl`. Read whenever it is there, in place of the checks of `ssp` without it. Needs the property `"max_principle"` and the flux u^2/2 (else `UNKNOWN`); lo > hi is `MALFORMED`. Absent: the claim is about all data |
| `claims.ssp.cells` | integer >= 1 | read only with `claims.ssp.state_range`: the claim is about the periodic grid of that many cells. Absent: every periodic grid |
| `claims.positivity.cfl` | number C | a system, the 1D Euler equations with state `["rho", "m", "E"]` and a number gamma > 1 in `params`: one forward Euler step keeps density and pressure positive for all data with rho > 0, p > 0 and lam*(abs(u) + sqrt(gamma*p/rho)) <= C in every cell, on every periodic grid; see [schemes.md](schemes.md) (not part of the writer's files). C <= 0 is `MALFORMED`. Any other key of the block but `method` makes the row `UNKNOWN` |
| `claims.positivity.method` | method (1.3) | the time stepper. Absent: forward Euler. Any other method, here or in `ssp.method` (read for a system only beside this claim or the next one), makes the row `UNKNOWN` |
| `claims.em_energy.cfl` | number C | a system, the 1D vacuum Maxwell equations with state `["E", "B"]` in this order, flux `["c^2*B", "E"]` and a number c > 0 in `params`: one time step does not increase H = sum_i (E_i^2 + c^2*B_i^2)/2, for all data and every lam > 0 with c*lam <= C, on every periodic grid; see [schemes.md](schemes.md) (not part of the writer's files). The claim fixes H; for another state or flux the row is `UNKNOWN`. C <= 0 is `MALFORMED`. Any other key of the block but `method` makes the row `UNKNOWN` |
| `claims.em_energy.method` | method (1.3) | the time stepper: forward Euler, SSP-RK2 or SSP-RK3 (any other: `UNKNOWN`). It can be stated here or in `ssp.method`; stated in one place it counts for the whole claim, and two different ones make the row `UNKNOWN`. Stated in neither: forward Euler |
<!-- main-only-keys:end -->

### 3.3 The keys of each claim kind

The table lists every claim kind of the layer; the statement of each is in [claim-kinds.md](claim-kinds.md).
"Also reads" lists keys that page does not show in its Params column: study data, and the parameters of the
sufficient rows that can verify the claim.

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
| `converges_order_p` | `order`, with `test`; also reads `consistent_order` and `von_neumann_cfl` (the Lax-Richtmyer row verifies only when `order` is `{"combined": p}` with p = `consistent_order` and a*`test.lam` lies in `von_neumann_cfl`) | `{"order": {"combined": 1}, "consistent_order": 1, "von_neumann_cfl": ["0", "1"]}` |
| `correct_shock_speed` | none; also reads `shock_speed` (study), `monotone_cfl`, `tvd_cfl` (the rows that can verify) | `{"monotone_cfl": "1", "shock_speed": {"cases": [{"uL": "1", "uR": "0", "T": "1", "lam": "4/5"}]}}` |
| `limit_is_weak_solution` | none; also reads `shock_speed.cases` as candidates of the refutation | `{}` |
| `tvd_under_cfl`, `local_max_principle_under_cfl` | `tvd_cfl` | `{"tvd_cfl": ["0", "1"]}` |
| `truncation_order_smooth_data` | `smooth_truncation.order`; also reads `.nu`, `.data`, `.placements` | `{"smooth_truncation": {"order": 2}}` |
| `converges_order_p_l1`, `converges_order_p_linf` | `order_l1.combined`, `order_linf.combined`, with `test` | `{"order_l1": {"combined": 2}}` |
| `hyperbolic` | none (`pde.state`, `pde.parameters`, `pde.domain`) | `{}` |
| `positive_density_pressure_under_cfl` | main only (added after dbcf669), the number C of the block positivity; also reads the time stepper there or in the block ssp (3.2), and gamma in `params` | `{"positivity": {"cfl": "1"}}` |
| `em_energy_nonincreasing_under_cfl` | main only (added after dbcf669), the number C of the block em_energy; also reads the time stepper there or in the block ssp (3.2), and c in `params` | `{"em_energy": {"cfl": "1"}}` |
| `positive_depth_under_cfl` | `riemann.cfl`; a `riemann` block also needs `g` and `cases` | `{"riemann": {"g": "1", "cfl": "1", "cases": [{"hL": "2", "uL": "0", "hR": "1", "uR": "0", "T": "1/5"}]}}` |
| `converges_to_riemann_solution` | none; also reads the whole `riemann` block (study) | `{"riemann": {"g": "1", "cfl": "9/10", "cases": [{"hL": "2", "uL": "0", "hR": "1", "uR": "0", "T": "1/5"}]}}` |
| `stated_identity` | `stated_identity.form` and the expressions its form requires | `{"stated_identity": {"form": "amplification", "g": "1 - nu*(1 - z^-1)"}}` |
| `ssp_preserves` | `ssp.method`, `ssp.property`, `ssp.cfl` | `{"ssp": {"method": "ssprk33", "property": "tvd", "cfl": "1"}}` |
| `ssp_class_preserves` | `ssp_class.stages`, `.c`, `.families`, `.conditions` | `{"ssp_class": {"stages": 1, "c": "1", "conditions": ["alpha_10 = 1", "beta_10 >= 0", "beta_10 <= alpha_10"]}}` |
| `tvd_monotone_class` | `tvd_monotone_class.conditions` | `{"tvd_monotone_class": {"conditions": ["lam >= 0", "a_lo >= 0", "b_hi <= 0", "lam*(a_hi - b_lo) <= 1"]}}` |
| `tvd_limiter_class` | `tvd_limiter_class.pieces`, `.nu_max`, `.zero_for_nonpositive_r` | `{"tvd_limiter_class": {"nu_max": "1", "zero_for_nonpositive_r": true, "pieces": [{"on": "(0, inf)", "lo": "0", "hi": "2*r/(1 + r)"}]}}` |
| `ssp_coefficient` | `ssp_coefficient.method`, `.relation`, `.value`, `.other` | `{"ssp_coefficient": {"method": "ssprk33", "relation": ">", "other": "rk4"}}` |
| `local_max_principle_monotone_class` | `local_max_principle_monotone_class.conditions` | `{"local_max_principle_monotone_class": {"conditions": ["lam >= 0", "a_lo >= 0", "b_hi <= 0", "lam*(a_hi - b_lo) <= 1"]}}` |
| `tvd_monotone_class_exists` | `tvd_monotone_class_exists.conditions` | `{"tvd_monotone_class_exists": {"conditions": ["lam = 1/2", "a_lo >= 0", "b_hi <= 0", "a_hi <= 1", "b_lo >= -1"]}}` |
| `local_max_principle_monotone_class_exists` | `local_max_principle_monotone_class_exists.conditions` | `{"local_max_principle_monotone_class_exists": {"conditions": ["lam = 1/2", "a_lo >= 0", "b_hi <= 0", "a_hi <= 1", "b_lo >= -1"]}}` |
| `tvd_limiter_class_exists` | `tvd_limiter_class_exists.pieces`, `.nu_max`, `.zero_for_nonpositive_r` | `{"tvd_limiter_class_exists": {"nu_max": "1", "pieces": [{"on": "(0, inf)", "lo": "0", "hi": "2"}]}}` |
| `ssp_class_preserves_exists` | `ssp_class_preserves_exists.stages`, `.c`, `.families`, `.conditions` | `{"ssp_class_preserves_exists": {"stages": 1, "c": "1", "conditions": ["alpha_10 = 1", "beta_10 >= 0"]}}` |
| `godunov_order_barrier` | `godunov_order_barrier.stencil`, `.nu_range`, both optional | `{"godunov_order_barrier": {"stencil": [-1, 1], "nu_range": ["0", "1"]}}` |
| `conservation_class` | `conservation_class.stencil`, optional | `{"conservation_class": {}}` |
| `tvd_incremental_form` | `tvd_incremental_form.C`, `.D` (or `.Q`, `.nu`), `.conditions`, `.global` | `{"tvd_incremental_form": {"C": "0", "D": "nu", "conditions": ["0 <= nu", "nu <= 1"]}}` |
| `max_principle_incremental_form` | `max_principle_incremental_form.C`, `.D` (or `.Q`, `.nu`), `.conditions`, `.global` | `{"max_principle_incremental_form": {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1/2"]}}` |
<!-- claim-kinds:end -->

A study block (`shock_speed`, `entropy_rarefaction`, `riemann`) runs whenever it is present, named claim or
not; it is a float run on several grids and is slow next to the exact checks.

Main only: the form `flux_equality` states that an expression equals a target, for a scalar spec: `lhs` (an
expression in `uL`, `uR`, `lam` and the params; default `scheme.numerical_flux`) minus the target vanishes at
every state of `domain` at which every denominator the block writes is non-zero (3.2). The target is an
expression, the string `"godunov"` (the exact Godunov flux of `pde.flux`, generated as five branches, for a
quadratic flux only), or `branches` instead of `target`, each a target under its own conditions. The decision is
exact, in rational arithmetic; a `REFUTED` row names the state, the branch, the two values and their difference.
The Godunov flux of Burgers' equation written with `max` and `min`:

```json spec
{"name": "the Godunov flux of Burgers written with max and min", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "max(max(uL, 0)^2/2, min(uR, 0)^2/2)"}, "named_claims": ["stated_identity"],
 "claims": {"stated_identity": {"form": "flux_equality", "target": "godunov"}}}
```
<!-- main only: verdicts: stated_identity=VERIFIED -->

Murman-Roe's flux is not Godunov's at a transonic rarefaction; the row's witness is uL = -2, uR = 1, where the
flux is 1/2 and Godunov's is f(0) = 0:

```json spec
{"name": "Murman-Roe against Godunov on transonic rarefactions", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2"}, "named_claims": ["stated_identity"],
 "claims": {"stated_identity": {"form": "flux_equality", "target": "godunov", "domain": ["0 > uL", "uR > 0"]}}}
```
<!-- main only: verdicts: stated_identity=REFUTED -->

A denominator that vanishes somewhere leaves those states out of the claim: (uR - uL)/(uR - uL) = 1 is
`VERIFIED`, with the assumption line "every denominator of the stated expressions is non-zero: uR - uL != 0",
and the same left side against the target `uL` is `REFUTED` at uL = 0, uR = 1/4, a state where uR - uL is not 0.

```json spec
{"name": "a denominator 0 at uL = uR: the states where it is 0 are not in the claim", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "(uL^2 + uR^2)/4"}, "named_claims": ["stated_identity"],
 "claims": {"stated_identity": {"form": "flux_equality", "lhs": "(uR - uL)/(uR - uL)", "target": "1"}}}
```
<!-- main only: verdicts: stated_identity=VERIFIED -->

Main only: a scalar spec with a `claims.riemann` block runs the float study `riemann_l1` for Burgers' flux u^2/2
(3.2, 3.5). It bears on `converges_to_riemann_solution` as a necessary row, so the claim is at best
`NOT_REFUTED`, never `VERIFIED`. On the transonic rarefaction from uL = -1/2 to uR = 1 the L1 error of
Murman-Roe's flux settles at a non-zero value, so the row reads its limit as not the entropy solution:

```json spec
{"name": "Murman-Roe, Burgers: a transonic rarefaction", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2"}, "named_claims": ["converges_to_riemann_solution"],
 "claims": {"riemann": {"cfl": "1", "cases": [{"name": "transonic", "uL": "-1/2", "uR": "1", "T": "1/7"}]}}}
```
<!-- main only: verdicts: converges_to_riemann_solution=REFUTED_EMPIRICALLY -->

### 3.4 Verdicts

A check row carries one of these words:

| Word of a row | Meaning |
|---|---|
| `VERIFIED` | an exact check proved its statement (rational arithmetic, a certificate in the row) |
| `REFUTED` | an exact check holds a counterexample in exact rational arithmetic |
| `UNKNOWN` | the check ran and decided nothing: outside the exact fragment, no certificate and no counterexample, a failed search |
| `NOT_APPLICABLE` | the check does not cover this spec (3.5), or its key is absent |
| `NOT_REFUTED`, `REFUTED_EMPIRICALLY`, `SUSPICIOUS` | float studies only: the study agrees with the claim, contradicts it, or shows a higher order than claimed (3.6) |

A row bears on a claim through one of three relations ([3.5](#35-the-scope-of-each-check)). An equivalent row
verifies the claim when it passes and refutes it when it fails. A sufficient row verifies when it passes and
says nothing when it fails. A necessary row refutes when it fails; when it passes the claim is only not refuted.

A row that is `UNKNOWN`, `NOT_APPLICABLE` or absent says nothing. A sufficient row marked "needs" counts only
when every row it needs is `VERIFIED`. A float study never verifies, whatever its relation. A claim carries:

| Word of a claim | When |
|---|---|
| `INCONSISTENT` | one row verifies and another refutes: a bug of a checker or of the spec, never a result |
| `REFUTED` | an exact row refutes |
| `REFUTED_EMPIRICALLY` | only float studies refute |
| `VERIFIED` | an exact row verifies and none refutes (a study that is `SUSPICIOUS` beside it changes nothing) |
| `SUSPICIOUS` | nothing above, and a study is `SUSPICIOUS` |
| `NOT_REFUTED` | nothing above, and a necessary row passed |
| `UNKNOWN` | no row says anything |

The command line exits with status 1 when a named claim is `REFUTED`, `REFUTED_EMPIRICALLY`, `SUSPICIOUS` or
`INCONSISTENT` (3 for the last), else 0.

### 3.5 The scope of each check

E, S, N: the row is equivalent to, sufficient for, necessary for the claim. "Linear" means f = a*u with a != 0
and an update that is linear in the stencil values with coefficients in nu alone. Stencils are up to five
points (`um2`..`up2`, a flux in `uLL`..`uRR`) unless a row says otherwise. Form: F = the spec needs
`scheme.numerical_flux`; "any" = a flux or an update. Outside its scope a check answers `NOT_APPLICABLE` or
`UNKNOWN`; either way the claim gets nothing from it.

| Check | Bears on | Flux f | Stencil and form |
|---|---|---|---|
| `consistency` | `consistent` E | any | F, or an update that is in flux form |
| `conservation` | `conservative` E; `limit_is_weak_solution` S (needs `consistency`, `flux_lipschitz`) | any | any |
| `positivity` | `positive_under_cfl` E | linear | any |
| `monotonicity` | `monotone_under_cfl` E; `selects_entropy_solution` S (needs `conservation`, `consistency`, `flux_lipschitz`); `correct_shock_speed` S (needs those three, `shock_scope_monotone`) | three points: f' affine in u (a*u, u^2/2); five points: a*u only | any |
| `entropy_stability` | `entropy_stable_tadmor` E; `selects_entropy_solution_semidiscrete` S | any with an entropy pair (the default pair exists for u^2/2 only) | F, two-point (`uL`, `uR`) |
| `steady_nonentropy_step` | `selects_entropy_solution` N | nonlinear, f'' >= 0 by its form | any |
| `steady_nonentropy_step_semidiscrete` | `selects_entropy_solution_semidiscrete` N | the same | F |
| `stationary_rh_violation` | `selects_entropy_solution` N; `limit_is_weak_solution` N | any | any |
| `stationary_shock_rh_violation` | `correct_shock_speed` N | any | any |
| `truncation_order` | `consistent_order_p` E; `converges_order_p` S (needs `von_neumann`, `lax_richtmyer_scope`) | linear | any |
| `von_neumann`, `von_neumann_small_cfl` | `von_neumann_stable_under_cfl` E; `stable_for_small_cfl` E | linear | any |
| `lax_richtmyer_scope` | needed by the S row of `converges_order_p` | linear | any; conditions in 3.6 |
| `tvd_linear`, `max_principle_linear` | `tvd_under_cfl` E; `local_max_principle_under_cfl` E | linear, coefficients with sum 1 | any |
| `tvd_harten` | `tvd_under_cfl` S; `local_max_principle_under_cfl` S; `correct_shock_speed` S (needs `conservation`, `consistency`, `flux_lipschitz`, `shock_scope_tvd`) | a*u | any, limiter schemes included; one of its two certificates needs F in `uLL`, `uL`, `uR` and a > 0 |
| `tv_increase`, `max_principle_violation` | `tvd_under_cfl` N; `local_max_principle_under_cfl` N | a*u | any; a search over a fixed list of periodic states at eight nu of the range |
| `truncation_branches`, `truncation_smooth_data` | `truncation_order_smooth_data` S; N | a*u | any, limiter schemes included |
| `ssp`, `ssp_linear`, `ssp_violation` | `ssp_preserves` S; E; N | a*u (`ssp_linear`: linear) | a forward-Euler step (1.1) |
| `stated_identity` | `stated_identity` E | `entropy_pair`: any, the scheme is not read; `amplification`: linear; main only, `flux_equality`: any scalar flux (a system gets no row), and a quadratic one for the target `"godunov"` | `viscosity_form`, `entropy_balance`: F, two-point; main only, `flux_equality`: `lhs`, or F; any name in them that is no param or let is a variable of the identity (`lam` > 0) |
| `flux_lipschitz` | needed by the rows above that name it | any | F, or a three-point update |
| `shock_scope_monotone`, `shock_scope_tvd` | needed by the S rows of `correct_shock_speed`: every dt/dx of `shock_speed.cases` inside the verified `monotone_cfl` bound, or `tvd_cfl` range | as `monotonicity`; a*u | any |
| `order/combined`, `order/space`, `order/time` | `converges_order_p` N | any (the test problems are for a*u and u^2/2) | any; float. `space` and `time` need an update that is linear in `lam` (else `UNKNOWN`) |
| `order_l1/combined`, `order_linf/combined` | `converges_order_p_l1` N; `converges_order_p_linf` N | the same | any; float |
| `shock_speed` | `correct_shock_speed` N | any | any; float |
| `entropy_rarefaction` | `selects_entropy_solution` N | u^2/2 only | any; float |
| `hyperbolicity` | `hyperbolic` E | a system of two components | reads the PDE only |
| `depth_positivity_exact`, `depth_positivity` | `positive_depth_under_cfl` E; N (float) | shallow water | three points |
| `euler_positivity` | `positive_density_pressure_under_cfl` E; main only | 1D Euler equations, ideal gas | verified for the Rusanov flux with face speed max(abs(uL) + cL, abs(uR) + cR) only; refuted for any two-point flux that a replay breaks |
| `maxwell_energy` | `em_energy_nonincreasing_under_cfl` E; main only | 1D vacuum Maxwell equations | verified for the Rusanov flux with viscosity speed c only, with forward Euler, SSP-RK2 or SSP-RK3; refuted, for forward Euler only, for any numerical flux that a replay breaks |
| `riemann_l1` | `converges_to_riemann_solution` N | shallow water; main only, also a scalar spec with Burgers' flux u^2/2 (any other flux: `UNKNOWN`) | shallow water: three points; main only, scalar: any form, up to five points; float |
| `ssp_class`, `ssp_coefficient`, `monotone_class`, `limiter_class` | `ssp_class_preserves`, `ssp_coefficient`, `tvd_monotone_class`, `tvd_limiter_class`, each E | none | no scheme is read (1.4) |

So `tvd_under_cfl` of a limiter flux is judged by `tvd_harten` and `tv_increase`. `tvd_harten` certifies
Harten's lemma for every state and every nu of the range: the update is u_i - C (u_i - u_{i-1}) + D (u_{i+1} -
u_i) with C, D >= 0 and C + D <= 1, either on the sign cells of the update with the upwind split (D = 0 for
a > 0), or with C, D read off the numerical flux. Harten's form is not unique, so a failure is `UNKNOWN`; the
claim is refuted only when `tv_increase` finds a state whose total variation grows in one step.

### 3.6 Kinds that one sentence could be mapped to

"Second-order accurate" can be three kinds, five with the norms. At the pin:

| Kind | States | Exists for | Decided by | Verdicts |
|---|---|---|---|---|
| `consistent_order_p` | the truncation error is O(dx^p) at fixed dt/dx, as an identity in nu: its coefficients e_0..e_p vanish | linear schemes only | `truncation_order`, both ways | `VERIFIED`, `REFUTED`; `UNKNOWN` for a limiter scheme or a nonlinear flux |
| `truncation_order_smooth_data` | the truncation error is O(dx^p) at every grid point of every smooth solution, extrema included | f = a*u: limiter schemes, and linear schemes as the case of one branch | verified when every sign branch of the update is a linear scheme of order >= p; refuted by a polynomial solution and a grid placement whose stencil stays in a branch of lower order | `VERIFIED`, `REFUTED`, `UNKNOWN` (a branch of lower order that the tried data do not reach) |
| `converges_order_p` | the global error at time `test.T` is O(dx^p) on the test problem, in the L1 and the max norm | any scalar scheme with a `test` block | the float studies, which can only refute; verified exactly by the Lax-Richtmyer row, for linear schemes | `VERIFIED` (that row only), `REFUTED_EMPIRICALLY`, `SUSPICIOUS`, `NOT_REFUTED`; `UNKNOWN` without `test` |
| `converges_order_p_l1`, `converges_order_p_linf` | the same in one norm, for the combined study | the same | one float study each | `REFUTED_EMPIRICALLY`, `SUSPICIOUS`, `NOT_REFUTED`, `UNKNOWN`; never `VERIFIED` |

- The truncation error is per unit time, tau = (u(x_i, t + dt) - H(the exact solution on the stencil))/dt, and
  order p means tau = O(dx^p). `consistent_order` and `smooth_truncation.order` are integers and mean "at least
  p"; `consistent_order` 0 is accepted.
- A float study compares the observed orders between its last three grids with p, tolerance 0.2: one below
  p - 0.2 gives `REFUTED_EMPIRICALLY`, one above p + 0.2 gives `SUSPICIOUS`, else `NOT_REFUTED`. A study so
  reads p as "p, within the tolerance", not as "at least p"; p may be a number such as 1.5.
- The Lax-Richtmyer row verifies `converges_order_p` when `truncation_order` and `von_neumann` are `VERIFIED`,
  `claims.order` is exactly `{"combined": p}` with p equal to `consistent_order`, a*`test.lam` lies in
  `von_neumann_cfl`, `test.problem.kind` is `"advection-sine"` and the boundary is periodic.

```json spec
{"name": "the minmod limiter scheme, second order claimed five ways", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)"},
 "named_claims": ["consistent_order_p", "truncation_order_smooth_data", "converges_order_p", "converges_order_p_l1", "converges_order_p_linf"],
 "claims": {"consistent_order": 2, "smooth_truncation": {"order": 2}, "order": {"combined": 2}, "order_l1": {"combined": 2}, "order_linf": {"combined": 2}},
 "test": {"problem": {"kind": "advection-sine", "speed": 1}, "T": 0.25, "lam": 0.5, "grids": [50, 100, 200]}}
```
<!-- verdicts: consistent_order_p=UNKNOWN truncation_order_smooth_data=REFUTED converges_order_p=REFUTED_EMPIRICALLY converges_order_p_l1=NOT_REFUTED converges_order_p_linf=REFUTED_EMPIRICALLY -->

This scheme is second order by neither exact kind (its pointwise truncation error is of lower order at an
extremum of the data), is not refuted in L1, and is refuted in the max norm and by `converges_order_p`, whose
study asks for both norms. Lax-Wendroff with first order claimed shows "at least p" against "p within the
tolerance":

```json spec
{"name": "Lax-Wendroff, first order claimed", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*(uL + uR)/2 - a^2*lam*(uR - uL)/2"},
 "named_claims": ["consistent_order_p", "truncation_order_smooth_data", "converges_order_p", "converges_order_p_l1"],
 "claims": {"consistent_order": 1, "smooth_truncation": {"order": 1}, "von_neumann_cfl": ["0", "1"], "order": {"combined": 1}, "order_l1": {"combined": 1}},
 "test": {"problem": {"kind": "advection-sine", "speed": 1}, "T": 0.25, "lam": 0.5, "grids": [50, 100, 200]}}
```
<!-- verdicts: consistent_order_p=VERIFIED truncation_order_smooth_data=VERIFIED converges_order_p=VERIFIED converges_order_p_l1=SUSPICIOUS -->

The other groups of kinds that share a word:

| Word | Kinds | How they differ at the pin |
|---|---|---|
| stable | `von_neumann_stable_under_cfl`, `stable_for_small_cfl` | the first: abs(g(theta)) <= 1 for every theta and every nu of the closed range `von_neumann_cfl`. The second: some nu0 > 0 exists with abs(g) <= 1 for 0 < abs(nu) <= nu0; no key, no number. Both for linear schemes only, both decided both ways. No kind states stability of a nonlinear scheme, or in a norm other than l2 |
| TVD, maximum principle | `tvd_under_cfl`, `local_max_principle_under_cfl`, `tvd_monotone_class`, `tvd_limiter_class` | the first two are about the one scheme of the spec, f = a*u, on the range `tvd_cfl`: the total variation does not grow in one step; u_i^{n+1} lies between the smallest and the largest value of its own stencil. The class kinds read no `scheme`: every three-point conservative scheme whose flux has difference quotients within the stated bounds (any f); every flux-limited scheme of linear advection whose limiter lies within the stated pieces. "Any scheme with ...", "any limiter with ..." is a class kind, a named scheme a scheme kind. The maximum principle of a Runge-Kutta method is `ssp_preserves` with property `"max_principle"` |
| positive, monotone | `positive_under_cfl`, `monotone_under_cfl` | the first: the update is linear and each coefficient c_k(nu) is >= 0 on the range `positive_cfl`; linear schemes only. The second: the update H is non-decreasing in each argument at the states within the bound `monotone_cfl`; also for a nonlinear flux with affine f'. For a linear scheme they say the same (dH/du_k = c_k), the CFL condition spelt as a range or as a bound. No kind states that a nonlinear scalar scheme keeps u >= 0; `positive_depth_under_cfl` is the depth of shallow water, `positive_density_pressure_under_cfl` (main only) the density and pressure of the 1D Euler equations |
| entropy | `entropy_stable_tadmor`, `selects_entropy_solution_semidiscrete`, `selects_entropy_solution` | the first: Tadmor's semi-discrete inequality for a two-point numerical flux, at every pair of states (or those within `entropy_stability.cfl`). The second: the limit of the method of lines; verified through Tadmor's row, refuted by a steady non-entropy step of the flux. The third: the limit of the fully discrete scheme; verified through `monotonicity` (it needs `monotone_cfl`), refuted by a steady or stationary wrong step or by the rarefaction study. The forms `entropy_pair`, `entropy_balance` of `stated_identity` are printed identities, not stability statements |

```json spec
{"name": "upwind: not stable on the stated range, stable for small CFL numbers", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["von_neumann_stable_under_cfl", "stable_for_small_cfl"], "claims": {"von_neumann_cfl": ["0", "2"]}}
```
<!-- verdicts: von_neumann_stable_under_cfl=REFUTED stable_for_small_cfl=VERIFIED -->

```json spec
{"name": "Lax-Friedrichs, Burgers: positivity, monotonicity, TVD and the three entropy kinds", "pde": {"flux": "u^2/2"},
 "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)"},
 "named_claims": ["positive_under_cfl", "monotone_under_cfl", "tvd_under_cfl", "entropy_stable_tadmor", "selects_entropy_solution_semidiscrete", "selects_entropy_solution"],
 "claims": {"positive_cfl": ["0", "1"], "monotone_cfl": "1", "tvd_cfl": ["0", "1"]}}
```
<!-- verdicts: positive_under_cfl=UNKNOWN monotone_under_cfl=VERIFIED tvd_under_cfl=UNKNOWN entropy_stable_tadmor=REFUTED selects_entropy_solution_semidiscrete=UNKNOWN selects_entropy_solution=VERIFIED -->

Tadmor's inequality is refuted here at a state with lam*abs(u) > 1; with `"entropy_stability": {"cfl": "1"}` it
is `VERIFIED`, and `selects_entropy_solution_semidiscrete` with it.

## 4. Invalid specs and undecided ones

A spec is invalid when `load` or `check` raises; the command line then ends with a Python traceback and prints
no report. Everything else is a report, in which a mistake shows as `MALFORMED` (ill-posed input: the claim is
about an empty set, or about states where the spec has no value; the row names a witness), `UNKNOWN` or
`NOT_APPLICABLE`, or does not show at all.

**Amendment of 2026-12-01.** Three behaviours this section documented changed in the checker after the pin:
inputs that are ill-posed (a reversed interval, a negative bound, a parameter that is not a number, a formula
undefined at some state the claim quantifies over) are now answered `MALFORMED` with a witness, where the
pin answered `VERIFIED`, `UNKNOWN` or raised. The rows and blocks below give the answer now; each block
whose answer changed gives the pin's answer after "at dbcf669", and `tests/test_spec_format_doc.py` checks
both.

**Amendment of 2026-12-16.** Two things this document did not describe exist on main after dbcf669, and at
neither the pin nor the checker of the pin of outside set 4: the Riemann study of a scalar spec, `riemann_l1` for
Burgers' flux u^2/2 (`physverify/schemes/scalar_riemann.py`; 3.2, 3.3, 3.5), and the form `flux_equality` of
`stated_identity` (`physverify/schemes/flux_equality.py`; 3.2, 3.3, 3.5). Every sentence about them says "main
only", and so does the comment under each of their blocks, which `tests/test_spec_format_doc.py` runs on the
working tree only; the message of a main-only row below is the exception's text on main.

Raises (the message is the exception's text at the pin):

| Mistake | Exception |
|---|---|
| the file is not JSON | `json.JSONDecodeError` |
| a name in `named_claims` that is no claim kind of the layer | `ValueError: unknown named claims ['...']; known: [...]` |
| an expression of `pde` or `scheme` that does not parse; main only, an expression of a `flux_equality` block (`lhs`, a target, a `let`) that does not parse | `ValueError` with a message of 2.1 |
| no `pde`, or no `scheme`, in a spec with a scheme claim; a `scheme` with neither field | `KeyError: 'pde'`, `KeyError: 'scheme'`, `KeyError: 'update'` |
| a symbol in a scalar update that is no stencil name, `lam` or param | `KeyError: '<the symbol>'` |
| a range that is not a list of two | `ValueError: not enough values to unpack (expected 2, got 1)` |
| a number that is none (in a range, a case) | `ValueError: Invalid literal for Fraction: '...'` |
| `consistent_order` that is no integer | `ValueError: invalid literal for int() with base 10: '...'` |
| a required key missing inside a block that is present (`stated_identity`: the expressions of its form; `ssp`; `shock_speed`, `entropy_rarefaction`: `cases`; `riemann` of a system: `g`, `cfl`, `cases`; main only, `riemann` of a scalar spec: `cases`, and `uL`, `uR`, `T` in each case; `smooth_truncation`: `order`) | `KeyError: '<the key>'` |
| `smooth_truncation` given as a number | `TypeError: 'int' object is not subscriptable` |
| an entry of `stated_identity.domain` without `>` or `>=` | `ValueError: not enough values to unpack (expected 2, got 1)`; at the pin only when the identity does not hold: there the domain was not read when it holds, and the claim was `VERIFIED`. Main only, the same in `flux_equality`, whether the identity holds or not |
| main only, an entry of a `flux_equality` domain that is no string | `TypeError` (Python's own message for a number, which differs between Python versions) |
| a system: a constraint other than `"positive"`; lists of different lengths; a list flux without `pde.state` | `ValueError: unsupported domain constraints {...}; only "positive" (> 0) is supported`; `ValueError: state, flux and numerical flux must have the same number of components`; `KeyError: 'state'` |

```json invalid-spec
{"name": "a claim name that does not exist", "pde": {"flux": "u"}, "scheme": {"numerical_flux": "uL"}, "named_claims": ["positive"]}
```
<!-- raises: ValueError: unknown named claims ['positive']; known: -->

```json invalid-spec
{"name": "the speed a is not declared in params", "pde": {"flux": "a*u"}, "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["consistent"]}
```
<!-- raises: KeyError: 'a' -->

```json invalid-spec
{"name": "a range that is not a list of two", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["positive_under_cfl"],
 "claims": {"positive_cfl": ["1"]}}
```
<!-- raises: ValueError: not enough values to unpack (expected 2, got 1) -->

Does not raise:

| Mistake | What the report shows |
|---|---|
| a value in `params` that is no number; an expression that divides by something identically zero | the spec is not judged: one row `defined`, `MALFORMED` ("ill-posed: ...", naming the field), and every named claim `MALFORMED` (at the pin: `UNKNOWN` and `UNKNOWN`) |
| an expression outside the exact fragment (2.2) | the exact rows that meet it are `UNKNOWN`, with the reason |
| a denominator that involves a state variable | every claim about all states is `MALFORMED` when the denominator is exactly 0 at a rational state (the witness: that state); `UNKNOWN` when no such state is found (`uR^2 + 1`): a check that reads the denominator says "division by a sum is outside the polynomial fragment" ("division by a square root" for one), and a check that would be `VERIFIED` without reading it (hyperbolicity, with the sum in the numerical flux; consistency and conservation, with it in a stated identity) says that the claim as stated is not decided and what holds where the denominator is non-zero (at the pin: `UNKNOWN` in both cases). Main only, in a `flux_equality` block: the claim is about the states of its domain where every denominator it writes is non-zero, so a denominator that is 0 somewhere is decided there (the third block of `flux_equality` in 3.3); a domain with no such state makes the `stated_identity` row `MALFORMED`, "ill-posed: empty domain", naming the denominator |
| a named claim without its key under `claims`; a misspelt key | the check is `NOT_APPLICABLE`, the claim `UNKNOWN` (main only: the warning of section 1 names the misspelt key) |
| an unknown `form`, `method`, `property`, family or `relation`; a class condition or piece that does not parse; `stages` or `c` missing | an `UNKNOWN` row with the reason |
| main only, in a `flux_equality` block: both or neither of `target` and `branches`; `branches` empty, or a branch that is not `{"when": [...], "target": ...}`; a condition of a branch that is no string or has no `>`; an expression that is no string; a `let` named like a variable or a param; no `lhs` and no `scheme.numerical_flux`; the target `"godunov"` for a flux that is not quadratic; a condition that is not affine | the `stated_identity` row `UNKNOWN` with the reason, the claim `UNKNOWN` |
| main only, `branches` of `flux_equality` that leave a state of the domain uncovered | the `stated_identity` row `MALFORMED`, "ill-posed: the branches do not cover the stated domain", with the state and the value of LHS there as the witness (`gap`); the claim `MALFORMED`, never `REFUTED` |
| main only, a scalar `riemann` block for a flux other than u^2/2, without `cfl`, or with a case and lam where lam*max(abs(uL), abs(uR)) is above `cfl` | the `riemann_l1` row `UNKNOWN` with the reason, the claim `UNKNOWN` |
| a check outside its scope (3.5): positivity for a nonlinear flux, Tadmor's check for an update or a four-point flux | `NOT_APPLICABLE` or `UNKNOWN`, the claim `UNKNOWN` |
| lo > hi in `positive_cfl`, `tvd_cfl` or `von_neumann_cfl` | `MALFORMED`, "ill-posed: empty CFL range", with the range as the witness, for a flux and for an `update`. At the pin: `positive_cfl` was not tested (`VERIFIED` when the coefficients are >= 0 at both ends, else `UNKNOWN`), `von_neumann_cfl` gave `UNKNOWN`, and `tvd_cfl` raised `ValueError: empty interval` for a numerical flux that the second certificate of `tvd_harten` reads (f = a*u, a > 0: upwind, Lax-Friedrichs, the minmod flux of 1.1) and could read `VERIFIED` for an `update` |
| c < 0 in `monotone_cfl` or `entropy_stability.cfl`; `ssp.cfl` < 0; `nu_max` <= 0 | `MALFORMED` for the first two, "ill-posed: empty set of states", with the bound as the witness (at the pin: no message, and upwind with `monotone_cfl` `"-1"` read `VERIFIED`). c = 0 leaves one point and is not refused. `UNKNOWN` for the others ("negative CFL bound", "nu_max must be > 0") |
| half an entropy pair: `entropy_stability` with `eta` and no `q`, or with `q` and no `eta` | the `entropy_stability` row `MALFORMED`, "ill-posed: claims.entropy_stability gives eta without q: ...", naming the missing key (the witness: the missing key and the one given); Tadmor's check does not run, and a claim that reads the row is `MALFORMED`. At the pin: `eta` without `q` raised `KeyError: 'q'`, and `q` without `eta` was passed over (the default pair when the flux is u^2/2, else `UNKNOWN`) |
| main only, C <= 0 in `claims.positivity.cfl` | the `euler_positivity` row and its claim `MALFORMED`: the sound speed is positive, so no state meets the condition |
| main only, C <= 0 in `claims.em_energy.cfl` | the `maxwell_energy` row and its claim `MALFORMED`: c*lam is positive, so no dt/dx meets the condition |
| `monotone_cfl` that is no number | the `monotonicity` row `UNKNOWN`, "claims.monotone_cfl = '...' is no number", and the claim `UNKNOWN` (at the pin: `ValueError: Invalid literal for Fraction: '...'`) |
| main only, a key under `pde` or `scheme` that no check reads, `scheme.update` beside a `numerical_flux` included | every named claim about the pde and the scheme `UNKNOWN`, "no check reads pde.source: ...", then the verdict for the step as read; the check rows are those of the spec without the key. `MALFORMED` stays, and a class claim keeps its verdict |
| a stencil name inside a numerical flux; an unknown top-level field | nothing: the name is one more symbol, the field is ignored (main only: the warning of section 1 names the field) |

```json spec
{"name": "ill-posed: lo > hi in positive_cfl, and a negative monotone_cfl", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["positive_under_cfl", "monotone_under_cfl"], "claims": {"positive_cfl": ["1", "0"], "monotone_cfl": "-1"}}
```
<!-- verdicts: positive_under_cfl=MALFORMED monotone_under_cfl=MALFORMED; at dbcf669 verdicts: positive_under_cfl=VERIFIED monotone_under_cfl=VERIFIED -->

```json spec
{"name": "ill-posed: tvd_cfl with lo > hi", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["tvd_under_cfl"],
 "claims": {"tvd_cfl": ["1", "0"]}}
```
<!-- verdicts: tvd_under_cfl=MALFORMED; at dbcf669 raises: ValueError: empty interval -->

```json spec
{"name": "not judged: a param that is no number", "pde": {"flux": "a*u"}, "params": {"a": "one"}, "scheme": {"numerical_flux": "a*uL"}, "named_claims": ["consistent"]}
```
<!-- verdicts: consistent=MALFORMED; at dbcf669 verdicts: consistent=UNKNOWN -->

```json spec
{"name": "ill-posed: a denominator in a state variable, 0 at uR = 0", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL*(uR/uR)"}, "named_claims": ["consistent", "positive_under_cfl"], "claims": {"positive_cfl": ["0", "1"]}}
```
<!-- verdicts: consistent=MALFORMED positive_under_cfl=MALFORMED; at dbcf669 verdicts: consistent=UNKNOWN positive_under_cfl=UNKNOWN -->

```json spec
{"name": "undecided: sin is outside the exact fragment; the positivity range is missing", "pde": {"flux": "a*u"}, "params": {"a": "1"},
 "scheme": {"numerical_flux": "a*uL + sin(uL) - sin(uL)"}, "named_claims": ["consistent", "positive_under_cfl"]}
```
<!-- verdicts: consistent=UNKNOWN positive_under_cfl=UNKNOWN -->

## 5. What a spec fixes that a sentence may leave open

A spec is one scheme with one set of numbers. Where the sentence is more general, the spec narrows it, and the
verdict is about the spec:

- the flux f: "a scalar conservation law" becomes `a*u` or `u^2/2`; the limiter checks, positivity, von Neumann,
  truncation order and the linear TVD checks exist for f = a*u only, the rarefaction study for u^2/2 only
  (main only: so does the Riemann study of a scalar spec);
- the value and the sign of every constant: a speed `a`, an entropy-fix `delta`; "for a > 0" becomes `a = 1`;
- the numerical flux itself: "a monotone flux", "any limiter in Sweby's region" become one flux, unless the
  claim is a class claim (1.4);
- the stencil: three points for Tadmor's check and for systems, at most five elsewhere;
- the CFL range, as a closed range of nu = a*dt/dx with explicit ends, or the bound c of lam*abs(f'(u)) <= c;
  "under a suitable CFL condition" has no spelling for positivity, monotonicity or TVD (only
  `stable_for_small_cfl` states an existence). A range (0, c] is written as the closed range `["0", "c"]`
  (a > 0): its lower end is spelt `"0"`, and nu = 0 then belongs to the range (3.1);
- dt/dx fixed as dx -> 0 in every statement about a limit or an order; schemes with dt = O(dx^2) have no
  spelling;
- the grid: uniform, periodic for conservation, TVD, the linear checks and the order studies; the Riemann
  studies run on [0, 1] with transmissive boundaries; no boundary condition can be stated;
- the time stepping: the update as written is one forward-Euler-type step, or the Runge-Kutta method of
  `claims.ssp`;
- the entropy pair (default u^2/2, u^3/3 for Burgers) and the sense of entropy stability (Tadmor's
  semi-discrete inequality);
- the order p, and which of the kinds of 3.6 carries it; the norm (l2 behind the Lax-Richtmyer row, L1 or max
  only as float studies);
- the data of every float study: the test problem, T, dt/dx, the grids, the Riemann states;
- for a system: the domain (`h > 0`) and the positive parameters; one space dimension always.

## 6. Example specs

Every file is a numerical-flux spec except the two marked "update".

| Variant | Files under `schemes/`, or generated from `specs/burgers.json` (full path) |
|---|---|
| scalar, linear, three-point flux | `advection-upwind.json`, `advection-lax-friedrichs.json`, `advection-lax-wendroff.json` (Lax-Wendroff as a flux that contains `lam`; the block of 1.1 writes the same scheme as an update) |
| scalar, nonlinear, flux with `abs`-type terms, with studies | `specs/generated/burgers/rusanov.json`, `specs/generated/burgers/engquist-osher.json`, `specs/generated/burgers/lax-friedrichs.json` |
| a param other than the speed | `specs/generated/burgers/roe-harten-fix.json` |
| scalar, update (non-conservative) | `specs/generated/burgers/broken-nonconservative.json` |
| refuted claims | `broken-advection-ftcs.json`, `broken-advection-lax-friedrichs-wide-cfl.json`, `specs/generated/burgers/broken-roe-no-entropy-fix.json` |
| limiter, four-point flux, f = a*u | `limiters/advection-minmod.json`, `limiters/advection-superbee.json` |
| limiter, four-point flux, f = u^2/2 (consistency and conservation verified, the two entropy claims `UNKNOWN`) | `limiters/burgers-muscl-minmod-rusanov.json` |
| pointwise truncation order | `limiters/broken-advection-minmod-second-order.json` |
| SSP time stepping | `ssp/advection-upwind-ssprk33.json`, `ssp/advection-muscl-minmod-ssprk33.json`, `ssp/advection-upwind-rk4.json` |
| stated identity, one per form | `identity/entropy-balance-burgers-corrected.json`, `identity/entropy-pair-burgers.json`, `identity/viscosity-lax-friedrichs.json`, `identity/amplification-upwind.json` |
| stated identity outside the fragment | `identity/entropy-pair-burgers-log.json` |
| system, flux | `systems/shallow-water-lax-friedrichs.json`, `systems/shallow-water-rusanov.json` |
| system, update | `systems/broken-shallow-water-nonconservative.json` |
| class claims | none under `schemes/`; the block of 1.4 |

## 7. True of commit dbcf669

This document is true of commit dbcf669 of main (the pin). The files of that commit that define the format:

`physverify/expr.py` (the syntax of expressions, the functions, `substitute`); `physverify/schemes/__init__.py`
(`load`, `check`, which checks a spec asks for, specs that are not defined, the class-only route);
`physverify/schemes/claims.py` (the claim names, the relation of each check to each claim, how rows combine:
3.4, 3.5); `physverify/schemes/checks.py` (`pde.flux`, `scheme.*`, `params`, `positive_cfl`, `monotone_cfl`,
`entropy_stability`); `physverify/schemes/poly.py`, `physverify/defined.py` (the exact fragment, the
denominators); `physverify/schemes/linear.py` (`consistent_order`, `von_neumann_cfl`, `tvd_cfl`);
`physverify/schemes/limiters.py`, `physverify/schemes/harten.py` (`tvd_cfl`, `smooth_truncation`);
`physverify/schemes/convergence.py` (`test`, `order`, `order_l1`, `order_linf`); `physverify/schemes/shock.py`
(`shock_speed`); `physverify/schemes/entropy.py` (`entropy_rarefaction`); `physverify/schemes/identity.py`
(`stated_identity`); `physverify/schemes/systems.py` (`pde.state`, `pde.parameters`, `pde.domain`, `riemann`);
`physverify/schemes/ssp.py` (`ssp`, the methods); `physverify/schemes/ssp_class.py` (`ssp_class`,
`ssp_coefficient`); `physverify/schemes/harten_class.py` (`tvd_monotone_class`, `tvd_limiter_class`).

`tests/test_spec_format_doc.py` extracts `physverify/` of that commit and runs every tagged block of this
document against it, and against the working tree. Since the amendment of 2026-12-01 (section 4) the two can
differ on ill-posed input: a block whose comment goes on with "at dbcf669" is checked against that answer at
the pin and against the first answer on the working tree. At the pin the keys of the seven class kinds it does
not have are not asked (a kind of the table that the pin's `claims` does not list). The same test runs the
document against the checker the pin file of outside set 4 names (its `checker_commit`), with the first answers and every key.
A block whose comment starts with "main only:" (the amendment of 2026-12-16) is run on the working tree only,
and the keys of the main-only table of 3.2 (such as `claims.stated_identity.lhs`, `.target`, `.branches`) are asked of
the working tree only, not of the pin or that checker.
