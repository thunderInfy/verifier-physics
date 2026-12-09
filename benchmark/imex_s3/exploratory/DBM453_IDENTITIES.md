# DBM453 identities: EXPLORATORY (no verdict, grade or preregistered result depends on this)

IMEX stage 3, exploratory. It informs how we preregister a later ladder. Nothing here changes a run 1 verdict or grade.

- input: `benchmark/imex_s2/out/INPUTS.json` sha256 `57964f690a16f4bc46073eae547babbbfc0f3805552b1eb77bc05361d018101a` (keys CliMA/ClimaTimeSteppers.jl#21, CliMA/ClimaTimeSteppers.jl#69, same input)
- run 1 record: `benchmark/imex_s2/out/run_1.json` sha256 `546a6da43a7681e9868683c537b3ffe818fa34b019c9ded2ee29fb85a3eadffd`
- main at run time: `639899c37931cce0ae6716080b1c77064a262ed7`; HEAD `ee2f86c881bfacdc9a32f1707c1af060ffebb251`; tree clean before writing: True
- runtime: 0.4 s

## Method

Each condition's residual r_t = b·Φ_t - 1/γ(t) is a polynomial with rational coefficients in the literal variables (exact, Fractions). The 13 kept and 7 dependent conditions are the float diagnostic's (re-run here; it matches run 1's record). For a dependent g, (a) asks whether the non-constant part of r_g is a Q-linear combination of the non-constant parts of the 13 kept residuals. If it is, the gradients satisfy that relation everywhere. The full residuals satisfy it too exactly when the constants also match ("residual identity"); if they differ, the kept conditions force r_g to a nonzero constant, so the 20 conditions cannot all hold. (b) tests the rounded integer combination from the float diagnostic as an identity.

Jacobian ranks are exact ranks at seeded random rational points (seeds 20261209, 4531). They are lower bounds on the generic rank over Q(vars) and equal to it unless a point happens to lie on a proper subvariety. The rank at the printed decimals, taken as exact rationals, is also given.

## Ranks

| tie set | variables | Jacobian rank at 2 random points | exact rank at printed values | exact rank, printed values moved onto c_E = c_I | linear rank of the 20 residuals (non-constant parts) |
|---|---|---|---|---|---|
| T0 | 25 | 20, 20 | 14 | 13 | 20 |
| T1 | 21 | 10, 10 | 10 | 9 | 10 |
| T2 | 17 | 5, 5 | 5 | 5 | 5 |

## Reading

- **T0 (no ties): no dependence is structural.** The generic Jacobian rank is 20 = m, and none of the 7 dependent conditions is in the Q-span of the kept 13; none of the 5 integer combinations is an identity. The rank deficiency is a property of the point.
- The exact rank at the printed values is 14, not the float diagnostic's 13. The printed point satisfies T1 exactly (identical decimals) and c_E = c_I only to within about 1e-17 per row. Moving A_E_i_1 by that much (-1/100000000000000000, 3/100000000000000000, -3/50000000000000000, -9/1000000000000000000) onto c_E = c_I gives exact rank 13: float64 could not see the difference.
- **T1 (A_I row 5 = b_E, so b_I = b_E):** generic rank 10. With one weight vector b, the residual of I[x] is literally that of E[x] (same interior), so the 20 conditions collapse to 10 distinct polynomials. Identical in T1: I[I], I[E,I], I[E[I]], I[I[E]], I[I[I]]. Not in the span in T1: E[I,I], I[I,I]; these need c_E = c_I as well. (At the printed point moved onto c_E = c_I the T1 rank drops to 9: a point effect, not structural in T1.)
- **T2 (T1 plus c_E = c_I):** generic rank 5. All 7 dependences hold identically, with matching constants (residual identities), and so do the 5 integer combinations from the float diagnostic. The two non-integer float combinations (I[I[E]], I[I[I]]) are artefacts of expressing a gradient in the untied 25 variables at one point; as identities, each is a single coefficient 1 on another kept condition (T1: I[I[E]] = E[I[E]], I[I[I]] = E[I[I]]).
- The source states neither T1 nor T2 (see below). So the dependence in run 1 comes from ties the printed numbers satisfy (T1 exactly, T2 to about 1e-17) but the source does not state.
- Coefficients marked "not unique" are one solution among several: under the ties the kept 13 are no longer linearly independent (several of them become the same polynomial).

Tie sets:

- **T0**: no ties (the run 1 input as is)
- **T1**: A_I_5_j := b_E_j, j = 1..4 (A_I row 5 = b_E; the signs already match)
- **T2**: T1, plus c_E = c_I row by row, imposed by eliminating the first-column entry of A_E in rows 2..5 (row 1 is zero in both): A_E_2_1 := -A_I_2_1 + γ (row 2: c_E = A_E_2_1, c_I = -A_I_2_1 + γ); A_E_3_1 := A_E_3_2 + A_I_3_1 - A_I_3_2 - γ (row 3: c_E = -A_E_3_1 + A_E_3_2, c_I = -A_I_3_1 + A_I_3_2 + γ); A_E_4_1 := A_E_4_2 + A_E_4_3 + A_I_4_1 - A_I_4_2 - A_I_4_3 - γ (row 4: c_E = -A_E_4_1 + A_E_4_2 + A_E_4_3, c_I = -A_I_4_1 + A_I_4_2 + A_I_4_3 + γ); A_E_5_1 := A_E_5_2 + A_E_5_3 + A_E_5_4 - b_E_1 + b_E_2 - b_E_3 + b_E_4 - γ (row 5: c_E = -A_E_5_1 + A_E_5_2 + A_E_5_3 + A_E_5_4, c_I = b_E_1 - b_E_2 + b_E_3 - b_E_4 + γ)

## Dependent conditions

| condition | tie set | (a) in Q-span of kept 13 | residual identity | coefficients | (b) integer combination identical |
|---|---|---|---|---|---|
| I[I] | T0 | no | n/a | n/a | no (30 terms left) |
| I[I] | T1 | yes | yes | E[I]: 1 (not unique) | yes |
| I[I] | T2 | yes | yes | E[E]: 1 (not unique) | yes |
| E[I,I] | T0 | no | n/a | n/a | no (94 terms left) |
| E[I,I] | T1 | no | n/a | n/a | no (91 terms left) |
| E[I,I] | T2 | yes | yes | E[E,E]: 1 (not unique) | yes |
| I[E,I] | T0 | no | n/a | n/a | no (60 terms left) |
| I[E,I] | T1 | yes | yes | E[E,I]: 1 (not unique) | yes |
| I[E,I] | T2 | yes | yes | E[E,E]: 1 (not unique) | yes |
| I[E[I]] | T0 | no | n/a | n/a | no (22 terms left) |
| I[E[I]] | T1 | yes | yes | E[E[I]]: 1 (not unique) | yes |
| I[E[I]] | T2 | yes | yes | E[E[E]]: 1 (not unique) | yes |
| I[I,I] | T0 | no | n/a | n/a | no (101 terms left) |
| I[I,I] | T1 | no | n/a | n/a | no (91 terms left) |
| I[I,I] | T2 | yes | yes | E[E,E]: 1 (not unique) | yes |
| I[I[E]] | T0 | no | n/a | n/a | n/a (non-integer) |
| I[I[E]] | T1 | yes | yes | E[I[E]]: 1 (not unique) | n/a (non-integer) |
| I[I[E]] | T2 | yes | yes | E[I[E]]: 1 (not unique) | n/a (non-integer) |
| I[I[I]] | T0 | no | n/a | n/a | n/a (non-integer) |
| I[I[I]] | T1 | yes | yes | E[I[I]]: 1 (not unique) | n/a (non-integer) |
| I[I[I]] | T2 | yes | yes | E[I[E]]: 1 (not unique) | n/a (non-integer) |

Integer combinations from the float diagnostic (rounded):

- E[I,I] = (-1)·E[E,E] + (2)·E[E,I]
- I[E,I] = (-1)·E[E,E] + (1)·E[E,I] + (1)·I[E,E]
- I[E[I]] = (-1)·E[E[E]] + (1)·E[E[I]] + (1)·I[E[E]]
- I[I,I] = (-2)·E[E,E] + (2)·E[E,I] + (1)·I[E,E]
- I[I] = (-1)·E[E] + (1)·E[I] + (1)·I[E]

## The printed values

- A_I_5_j - b_E_j at the printed decimals: ['0', '0', '0', '0']
- c_E - c_I by row at the printed decimals (exact): ['0', '1/100000000000000000', '3/100000000000000000', '-3/50000000000000000', '-9/1000000000000000000']

## What the source states

- Source: CliMA/ClimaTimeSteppers.jl src/solvers/imex_tableaus.jl, upstream record id 70702b21 (full id and file sha256 in INPUTS.json source_files), as recorded in benchmark/imex_s2/out/HARVEST.json. The file itself is not in our repo; we did not refetch it.
- γ is one binding (line 807) used for b_exp[5] and the 4 diagonal entries of a_imp: already one variable (γ) in T0.
- b_imp is not passed; the constructor default b_imp = a_imp[end, :] makes b_I = A_I row 5: already in T0 (the input's b_I uses the A_I_5_j variables).
- b_exp is passed explicitly as 4 decimals and γ; nothing in the call builds it from a_imp or the other way round. The 4 decimals equal A_I row 5's text (same signs), which T1 ties; the source states no such tie.
- c_exp and c_imp are not passed; the defaults are the row sums of each table separately, and the constructor asserts that c_exp equals the row sums of a_exp. Nothing states c_E = c_I, so T2 is our assumption, not the source's.
- So the source states no tie beyond T0, and there is no T3.
- Limit: HARVEST.json records the struct line (805), the definition (806-835) and the constructor (64-71), not any comment lines above line 805.

## Out of scope

A dependent condition outside the Q-span may still lie in the ideal of the kept conditions with polynomial coefficients. We did not test that (no Groebner bases, no syzygies).
