# Which printed shallow-water solver claims match the code?

Roe returns speeds centred on a different velocity from the one printed. HLL's
equations agree when its undefined Roe quantities mean the implemented Roe speeds.
The module advertises Exact, but the function warns that it is missing and always
raises. Both working solvers require `grav`. Roe also requires an explicit `efix`.

This replays the deliberately selected, previously inspected file in
[SCOPE.md §e](SCOPE.md#e-printed-claims). It gives no evidence of representativeness
or verifier accuracy. All line numbers below refer to the vendored
[riemann/shallow_1D_py.py](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py).
[PINS.json](../../physverify/solvers/vendor/clawpack/PINS.json) records Clawpack
5.15.0, tag `v5.15.0`, SHA-256
`e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c`.
Its file entry records a tag check only, with no installed-package comparison.

Run [check_printed.py](check_printed.py) from the repository root.

```sh
UV_OFFLINE=1 uv run python research/milestone-sw/check_printed.py
```

The script fixes the release and digest, checks the bytes through `vendored_source`,
and locates the original docstring blocks by line, including both `s_1` labels.
[The bridge](../../physverify/solvers/pyclaw_step.py) executes the unedited module
twice via `_exec`. The math calls use `Exact`, object arrays, NumPy min/max and
[sw_corpus.sqrt_exact](../../tests/sw_corpus.py), which requires rational squares.
The source's 0.5 is exact. Returned speeds and waves must remain `Exact`. API calls
use ordinary NumPy float64 arrays. No scheme spec serves as a reference.

## Reading and inventory in source order

Use the module's notation (18, 23, 25–26) with `Q = q = (h,m)`, `m = hu`,
`u = m/h` and `f(q) = (m, m²/h + gh²/2)`. Subscripts l and r indicate the two
states. Read `delta_h` and `delta_hu` as the components of `q_r − q_l`.
The algebra below concerns real arithmetic with `h_l,h_r,g > 0` and real velocities.
These are conditions for evaluating the formulas here. The docstrings make no
domain guarantee. The printed velocity additionally requires `u_l,u_r ≥ 0` over
the reals. For successful math calls supply `grav = g` and, for Roe, `efix=False`.

The listing and solver headings identify available methods. Read “solution” there
as the indicated Riemann approximation. Only the Exact listing specifies an exact
solution. A and B below are finite checks. Implementation lines give the separate
basis for general statements by inspection or algebra.

| Row and lines | Printed claim or reading | Result and evidence |
|---|---|---|
| M1 · 6–7 | “Roe - Use Roe averages” | Available with the working settings above. A and B return two families using velocities weighted by √h (68–85, 97). See R1 for the conflicting formula. |
| M2 · 8 | “HLL - Use a HLL solver” | Available. One middle state and two jumps in A and B (125–155, 165). |
| M3 · 9–10 | “Exact - Use a newton iteration” | Contradicted. The callable immediately raises without an iteration or solution (246). See E1. |
| R1 · 37–39 | Roe's `ubar = (sqrt(u_l) + sqrt(u_r)) / (sqrt(h_l) + sqrt(h_r))` | False as printed. A gives 1/2 versus 2 recovered from speeds. B has negative velocities and still returns real speeds (69–70). |
| R2 · 40 | `cbar = sqrt( 0.5 * g * (h_l + h_r))` | Matches (71) with the gravity value supplied under `grav`. Half the returned speed gap is 5 in A and 10 in B. |
| R3 · 42–46 | `W_1 = (1, ubar − cbar)`, `W_2 = (1, ubar + cbar)` with `s_1` assigned both second components | The two labels conflict. As ordered speeds and **directions**, the expressions match with corrected `ubar` and second label `s_2` (79–85). Interpreting the displayed columns as returned waves omits both strength factors. A also rejects both literal speeds even after relabelling. |
| R4 · 48–49 | `a1 = ((ubar+cbar) Δh − Δm)/(2 cbar)`, `a2 = (Δm − (ubar−cbar) Δh)/(2 cbar)` | Both expressions match with corrected `ubar` (74–76). Both fail in A with line 39 substituted. The first row of the returned wave matrix exposes both strengths. |
| R5 · 51–52 | `problem_data` should contain `*g* - (float) Gravitational constant` | Wrong key. With `efix=False`, `g` alone gives `KeyError('grav')`. A float under `grav` works (71). |
| R6 · 53–54 | `*efix* - (bool)` selects an entropy fix, “not present, false is assumed” | False returns the ordinary result. True selects an unimplemented branch and raises `NotImplementedError`. Omission raises `KeyError('efix')` (87–97). No working fix or default. |
| H1 · 101–107 | HLL's linked speed, wave and `Q_hat` equations, reproduced below | Match under the stated interpretation of `c_l,c_r,lambda_roe_1,lambda_roe_2` (125–155). Both wave columns recover both middle-state components in A and B. |
| H2 · 109–110 | `problem_data` should contain `*g* - (float) Gravitational constant` | Same key mismatch as R5. `g` alone gives `KeyError('grav')`. `grav` alone works (128, 130, 132, 149–150). |
| E1 · 240–243 | “Exact shallow water Riemann solver” with “This solver has not been implemented.” | The explicit warning matches the unconditional `NotImplementedError` (246) and qualifies the heading. It contradicts M3. |

## Roe evidence and the two repairs

| Case | `q_l`, `q_r` | `u_l,u_r` | `g` | Returned speeds | Returned first components `a1,a2` | Returned second components |
|---|---|---|---|---|---|---|
| A | (1,9), (49,49) | 9, 1 | 1 | −3, 7 | 148/5, 92/5 | −444/5, 644/5 |
| B | (49,−49), (1,−9) | −1, −9 | 4 | −12, 8 | −106/5, −134/5 | 1272/5, −1072/5 |

For A the depth roots are 1 and 7, the velocity roots 3 and 1, and the mean
depth is 25. Thus the printed velocity is `(3+1)/(1+7) = 1/2`. The returned
speeds give `(−3+7)/2 = 2`. As a negative control, propagating 1/2 gives speeds
`(−9/2,11/2)` and strengths `(112/5,128/5)`. The script requires disagreement
with the actual outputs in both components of each scaled wave. Neither wave
vanishes. In B even the real square roots of the velocities are undefined,
while the speed midpoint is −2.

For general positive depths, lines 69–70 divide each momentum by its depth root.
Since `m/√h = √h u`, the implemented velocity is
`U = (√h_l u_l + √h_r u_r)/(√h_l + √h_r)`. Write `C` for R2. Lines 81 and 85
give `U−C,U+C`, so their midpoint and half-gap recover `U,C` independently of
the printed average. Since `2C > 0`, no single `s_1` can equal both, even with
the correct average. The second speed occupies index 1 (second family).

Substituting `delta = q_r − q_l` in 74–76 gives R4 directly with `U,C`.
Lines 79–84 multiply each direction by its own strength, returning
`a1 (1,U−C)` and `a2 (1,U+C)`. This interpretation also covers zero strengths
without dividing by a wave component. The docstring does not explicitly identify
its displayed columns as normalized directions.

## HLL evidence

Read lines 104–107 together, with `λ1,λ2` standing for the undefined
`lambda_roe_1,lambda_roe_2`.

```text
s1 = min(u_l−c_l, u_l+c_l, λ1, λ2)      W1 = Q_hat − Q_l
s2 = max(u_r−c_r, u_r+c_r, λ1, λ2)      W2 = Q_r − Q_hat
Q_hat = (f(q_r) − f(q_l) − s2 q_r + s1 q_l)/(s1 − s2)
```

Interpret `c_i = √(g h_i)` (129–132) and take `λ1,λ2` from the separate Roe
call. HLL recomputes `U,C` (126–128) and uses both `U±C` in each extremum
(135–143). Hence `s1 ≤ U−C < U+C ≤ s2`, so the denominator is nonzero.
Using the module flux, the two numerator components are
`Δm − s2 h_r + s1 h_l` and `Δ(m²/h + gh²/2) − s2 m_r + s1 m_l`,
as in 147–151. Lines 154–155 subtract the states in the displayed order. The
script also requires the comparison to fail if just the predicted momentum
is increased by one.

| Case | Returned `s1,s2` | Returned `W1` | Returned `W2` | `Q_hat` from flux, `Q_l + W1` and `Q_r − W2` |
|---|---|---|---|---|
| A | −3, 8 | (344/11, −848/11) | (184/11, 1288/11) | (355/11, −749/11) |
| B | −15, 8 | (−424/23, 5088/23) | (−680/23, −4168/23) | (703/23, 3961/23) |

A selects the Roe lower and right upper speeds. B selects the left lower and
Roe upper speeds. Substituting the speeds derived from line 39 for
the Roe pair in A would give `(−9/2,8)`. The HLL docstring never specifies that
substitution.

## Native calls and scope

The API checks use A in single-column arrays, with both auxiliary arguments
`None`. In R5 and H2, adding `g=4.0` alongside `grav=1.0` leaves all four
outputs unchanged. Changing `grav` itself to 4.0 changes speeds. R6 holds
`grav=1.0` fixed, as does the Exact call. These are dictionary lookups and
branch outcomes. A missing key says nothing about the physics. The float and
Boolean examples do not establish strict type validation.

[SCOPE.md §e](SCOPE.md#e-printed-claims) should juxtapose the Exact warning
with the listing, qualify HLL agreement with the definitions above, and
distinguish Roe directions from scaled waves and the literal average from
its downstream use. Its conclusion about the absence of a positivity or CFL
claim stands. This is a function-level replay plus algebra by inspection.
It supplies no grid-step result, Lean proof or production verdict.
