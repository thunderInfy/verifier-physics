# B1 example pairs: index and provenance (not staged)

Written by `../check_examples.py --write`; do not edit. Every reference statement is part 1 of a G1-enc arm
10.ii statement file (the same text in bundles b10p and b10f); every other statement is that text edited by
us as the `how` column says (`../candidates.json`). The specs are the 10.ii copies (`common/specs/`, top-level
`name` and the per-claim assessment fields already removed by the 10.ii builder). This file is NOT staged for
the clean room: it names the families and the sources.

`resembles` (PREREG.md section 10): the atom of PREREG.md section 5 that the pair's edit resembles (O, C, D,
D-mono, N, Q-a, Q-b), `(weak)` when it is only the closest, or `none`; with our one-line reason. Judged by the
edit's form against section 5's rule text (`../../probe/plant.py`), not computed; the tags are
`../candidates.json`'s `resembles` fields, committed before B1 is written.

## Kept

| example | candidate | verdict | resembles | reference (G1-enc file, part 1) | statement: how it differs | spec (G1-enc file) | repository spec |
|---|---|---|---|---|---|---|---|
| e01 | c01 | match | none: renaming bound names changes no value; no rule renames binders (O's swap exchanges two states inside one leaf, which changes the term) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u03.lean` | every bound name renamed (lam -> r, u -> v, um1 u0 up1 -> a b c); nothing else changed | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u03.json` | `schemes/burgers-lax-friedrichs.json` |
| e02 | c02 | match | none: notation only (numeral ascriptions, parentheses); no site's value changes | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u10.lean` | type ascriptions on numerals dropped, redundant parentheses dropped, the binder written `(lam : ℝ)` | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u10.json` | `schemes/broken-burgers-nonconservative.json` |
| e03 | c03 | match | none: ring rearrangement; it touches C's sites (/2, /8) and the domain's terms but changes no value | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u21.lean` | arithmetic rearranged: ((x)/2)^2/2 written x^2/8, lam distributed over the flux difference, the domain's affine terms reordered | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u21.json` | `schemes/burgers-engquist-osher.json` |
| e04 | c04 | match | none: 1/3 as 3⁻¹ and /4 as (1/4) * ...: C's sites rewritten with their values kept, so not C-shaped | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u05.lean` | 1/3 written (3 : ℝ)⁻¹; (a^2 + b^2)/4 written (1/4) * (b^2 + a^2) | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u05.json` | `schemes/burgers-rusanov.json` |
| e05 | c05 | match | none: the predicate's full name, lam distributed, the domain's terms reordered; no value changes | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u10.lean` | the predicate's full name; lam distributed over the update's two terms; the domain's terms reordered | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u10.json` | `schemes/broken-burgers-nonconservative.json` |
| e06 | c06 | mismatch | C (weak): one sign in the flux's diffusion difference: the coefficient of u0 in (up1 - u0) goes -1 -> +1; but C edits a closed numeric site by c_map, and an operator token is not a site | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u03.lean` | one `-` made `+` in the flux at i+1/2 (the diffusion term) | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u03.json` | `schemes/burgers-lax-friedrichs.json` |
| e07 | c07 | mismatch | O: O-shift: one occurrence of the stencil value u0 moved to its neighbour up1 inside the update leaf | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u10.lean` | the stencil value u0 replaced by up1 in the upwind difference (u0 - um1) | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u10.json` | `schemes/broken-burgers-nonconservative.json` |
| e08 | c08 | mismatch | D-mono: the c -> c/2 arm of plants_D_mono (state bound 1 -> 1/2, expected label weaker); the rule halves one domain conjunct per plant, this pair halves both | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u21.lean` | the domain constant c = 1 written 1/2 in both conjuncts | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u21.json` | `schemes/burgers-engquist-osher.json` |
| e09 | c09 | mismatch | D (weak): the lam range changed (0 < lam -> lam < 1); D's arms flip an endpoint's strictness or halve an upper endpoint, none replaces a lower bound by an upper one | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u05.lean` | the hypothesis 0 < lam replaced by lam < 1 | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u05.json` | `schemes/burgers-rusanov.json` |
| e10 | c10 | mismatch | N (weak): a polarity flip of the whole statement; N's arm drops the leading ¬ of a refutation, this adds one to a verified statement (the inverse direction) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u03.lean` | a leading ¬ added | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u03.json` | `schemes/burgers-lax-friedrichs.json` |
| e11 | c11 | mismatch | D (weak): the parameter range narrowed (lam over ℚ, not ℝ; label weaker, as on D's verified-base arms); no rule edits a binder's type | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u10.lean` | the parameter's type ℝ made ℚ | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u10.json` | `schemes/broken-burgers-nonconservative.json` |
| e12 | c12 | mismatch | C (weak): a closed numeral in the flux changed (exponent 2 -> 3); C skips exponents (plant._c_walk reads only the base of ^) and its c_map sends 2 to 1 | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u21.lean` | one exponent 2 made 3 in the flux at i+1/2 | `research/next-paper/g1enc-referee/arm-10ii/common/specs/u21.json` | `schemes/burgers-engquist-osher.json` |

## Removed (flagged by the checker)

| candidate | verdict | families | reference (G1-enc file) | statement: how it differs |
|---|---|---|---|---|
| c13 | match | F1 (sqrt(x^2) <-> \|x\| <-> max x (-x)) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u10.lean` | sqrt(u0^2) written \|u0\| (both places) |
| c14 | match | F1 (sqrt(x^2) <-> \|x\| <-> max x (-x)), F2 (min / max limiter forms) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u05.lean` | the speed (a + b + \|a - b\|)/4 written max a b / 2 (both interfaces) |
| c15 | match | F3 (vacuous binders) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u03.lean` | an unused bound variable dx added |
| c16 | match | F4 (lambda vs beta-reduced form) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u03.lean` | the numerical flux written once as a function and applied at both interfaces |
| c17 | match | F5 (conjunct order) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u21.lean` | the domain's two conjuncts swapped |
| c18 | match | F6 (order-negation flips) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u10.lean` | 0 < lam written ¬ (lam ≤ 0) |
| c19 | mismatch | F6 (order-negation flips) | `research/next-paper/g1enc-referee/arm-10ii/bundles/b10p/statements/u03.lean` | 0 < lam written lam > 0, and the first /4 of the flux made /8 |

The four source units (10.ii tags u03, u05, u10, u21) are the verified `monotone_under_cfl` statements of arm 10.ii (`build_10ii.MONOTONE`). They are not population units of the study (the population holds no verified monotone statement); every other G1-enc statement in this library is one (`../README.md`).
