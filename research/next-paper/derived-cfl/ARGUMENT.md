# Why a passed check is a proof

This is the soundness argument for `check` in `derive_bound_repaired.py`. We rewrote it when we repaired the
program, after the original run and after seeing false certificates that the original `check` accepted. It is
a written argument. No proof assistant has checked it.

**The general checker is known to be unsound:** at exit codes 5 and 6 it can print an upper number for a failing case
where the formulas are not defined. `reports/referee-2-repaired.md` gives an example. We have not repaired it. The
result for `problem.json` is not affected.

What this argument supports, by exit code:

- **0:** both numbers. No false certificate is known.
- **4:** the lower number.
- **5:** nothing. The upper number, if one is printed, can be false.
- **6:** the lower number, under a condition that the program prints and does not test. The upper number, if one is
  printed, can be false.

"Checked" means the program tests it in exact integer or rational arithmetic. "Argued" means it is shown
only here.

## The claim

There are three cells with data U1, U2, U3, and parameters. K_i is the kept component of cell i, F the
kept entry of the numerical flux, and s the speed.

- F12 = F(U1, U2), F23 = F(U2, U3), D = F23 − F12, and S = max(s(U1), s(U2), s(U3)).
- One step gives K2' = K2 − λD.
- Data are *admissible* if every variable declared positive is positive, every formula is defined, and the
  hypotheses hold for both pairs (U1, U2) and (U2, U3).

**Lower number.** For all admissible data and all λ > 0: if λS ≤ `lower`, then K2' > 0. For
`lower` = infinity, K2' > 0 for every λ > 0.

**Upper number.** There are admissible data and a λ > 0 with λS ≤ `upper` and K2' ≤ 0.

Call a number c *safe* if K2' > 0 for all admissible data and all λ > 0 with λS ≤ c. If both statements hold, the
supremum of the safe numbers lies from `lower` to `upper`. We say supremum because a largest safe number need not exist. Take
speed 1 and flux hL·min(1, abs(vL)), with h positive and v free. Then D ≤ h2, with equality for v1 = 0 and
v2 = 1, so exactly the numbers below 1 are safe. Nothing here says that either number is sharp.

## Step 0. What is read, and when the domain is regular

*Functions: `check`, `no_duplicates`, `check_form`, `exact`, `parse`, `Problem`, `irregular`, `positive`,
`guarded`, `show`.*

**Reading (checked).** `parse` reads numbers in formulas as exact fractions. Both files may hold only
integers, strings, lists and objects; the one boolean allowed is `chart.x0`. A JSON float is refused, because it
has been rounded before the program sees it. Also refused: a key given twice, an unknown entry in the
problem, a number of state components other than two, a name declared differently in `domain` and
`parameters`, and a domain entry for an undeclared name.

K2' and S use only the kept entry of `numerical_flux` and the speed. The physical `flux` and the other entry of
`numerical_flux` do not appear in them. But they still matter for the claim, because data are admissible only if *every*
formula is defined.

- *Lower number:* it is about all admissible data. At such data the formulas the proof uses are defined, and the proof needs
  no value of the others. `irregular` looks at the others too. That can only make the verdict weaker.
- *Upper number:* the failing case must itself be admissible, so the other formulas must be defined there. The program does not
  test this. An earlier version of this text said that the other formulas do not enter the claim and "can only make the
  verdict weaker". That is false for the upper number. See "The upper number" below.

**The regularity test (checked).** `guarded` lists every divisor (including the base of a negative power) and
every radicand in all formulas. `positive` accepts an expression only if it is built from positive numbers and
variables declared positive by `+`, `*`, `/`, powers and roots. A constant exponent is computed exactly before
this test, so a divisor inside one, as in hL^((−1)/(−1)), is not listed. Such a divisor is a nonzero number.

**Lemma 0 (argued).** If every divisor and radicand passes, then on the whole declared domain every formula
is defined and continuous, and the admissible set is open.

*Proof.* By induction, an accepted expression is defined, continuous and positive on the declared domain:
positive numbers and positive variables are, and sums, products, quotients, powers and roots of such
expressions are again. So no divisor is 0 and no radicand is negative. All other operations (`+`, `-`,
`*`, `abs`, `min`, `max`) are continuous everywhere, so every formula is defined and continuous. The declared
domain is open, since it is given by strict inequalities on single variables. Each hypothesis has the form
a < b with a and b continuous, so it cuts out an open set. A finite intersection of open sets is open. ∎

**If the test fails,** the program does not print CHECK PASSED. It prints `conditional: domain regularity not
shown`, the expressions that failed, and the condition under which the lower number holds:

> (R) every admissible point is a limit of interior points of the admissible set, and at admissible data the
> listed divisors are nonzero and the listed radicands nonnegative.

The second half of (R) is part of what we call "defined" above. The first half can really fail: in
`fixtures/false_D.json` the hypothesis contains sqrt(−xL²·hL), which is real only for xL = 0. The admissible
set is then thin, and the lower number is false. The test is only sufficient. It fails for many harmless
formulas, for example sqrt(x²), and we did not widen it.

## Step 1. From a non-strict inequality to strict positivity

*Functions: `check_lower`, `c1_pair`.*

Write C1 for `proved_for`. The program checks 0 ≤ `lower` < C1. Suppose we know, for all admissible data,

> (1) K2·max(S, 0)/C1 − D ≥ 0.

Let λ > 0 and λS ≤ `lower`. If D ≤ 0, then K2' ≥ K2 > 0. If D > 0, then (1) gives S > 0 and
D ≤ K2·S/C1, so K2' ≥ K2(1 − λS/C1) ≥ K2(1 − `lower`/C1) > 0. ∎

For C1 = infinity, 1/C1 is 0, (1) says D ≤ 0, and every λ > 0 is safe. An infinite `lower` is accepted only with an
infinite `proved_for`.

The original accepted a second kind of lower proof, `"kind": "zero"`, for `lower` = 0. It needed the speed to be
positive, and its test for that was wrong: sqrt((x+1)²) passed although it vanishes at x = −1. The
repaired check refuses every kind except `cells`. A cell proof can still give `lower` = 0.

## Step 2. An auxiliary speed

*Functions: `maxlist`, `enum_cases`.*

Replace S by a free symbol T. We prove

> (2) K2·T/C1 − D ≥ 0 for all admissible data and all T > max(S, 0).

For fixed data, let T decrease to max(S, 0). The left side is continuous in T, so (1) follows. Using max(S, 0) covers a
speed formula that takes negative values. If S ≤ 0, we get D ≤ 0, which is all that step 1 needs.

`maxlist` writes the speed as the maximum of finitely many expressions f_i, by distributing `abs`, `max` and `min`
over sums and constant factors with their signs. An expression it cannot expand stays as it is. So T > s
is the same as T − f_i > 0 for all i. A hypothesis a < b becomes −f_i > 0 for the expansion of a − b.
We call these strict inequalities the *necessary constraints*.

## Step 3. Splitting the two faces

*Functions: `check_outer_leaf`, `make_P`.*

For any number φ, the left side of (2) is the sum of

> (right) K2·φ − F(U2, U3) and (left) K2·(T/C1 − φ) + F(U1, U2).

(right) does not contain U1, and (left) does not contain U3. If φ depends only on the shared data (U2, T, parameters)
and both are ≥ 0, then (2) holds. The certificate gives φ on each outer cell as a linear form with integer
coefficients over a positive integer. `make_P` uses the same form for both faces. It multiplies (right) and (left)
by positive numbers only. A bad φ makes a leaf fail; it cannot make a false statement pass. φ may jump from one
outer cell to the next (see step 10).

## Step 4. The chart

*Functions: `Chart.__init__`, `Chart.env`, `build_all`.*

With new symbols that are all positive:

- the kept component is a^e with e = 1 or 2,
- the other component is σ·a^k·u, with a sign σ if it may be negative and k from 0 to 8,
- a parameter is c·b or c·b² with c > 0; it carries a sign if it may be negative, and then only c·b is allowed.

The program checks these ranges, and exponents must be integers. For each choice of signs this is a
homeomorphism from the open positive orthant to the data with those signs and no free variable equal to 0. The
inverse takes positive roots and divides by a positive power. `build_all` goes through every sign of every free shared
symbol, both faces, and every sign of a free neighbour symbol. Points where a free variable is 0 are left
out here and recovered in step 10.

The chart has exactly one "other" component. The original did not say so. The repaired check refuses a
problem with a different number of components.

## Step 5. Scaling

*Functions: `Chart.__init__`, `check_scaling`, `wdeg`.*

The certificate may name some positive shared symbols p1, p2, … (never T) and set them to 1. For each it gives a rational
weight vector. The program checks:

- the weight vectors form the unit matrix on p1, p2, …;
- each vector has the same entries for the neighbour as for cell 2;
- in every sign case, every constraint, N and KD (step 6) are homogeneous for each vector, where a root has half
  the degree of its radicand;
- deg N = deg KD + deg T, unless N = 0.

**Why this allows p1 = p2 = … = 1 (argued).** Take a triple of cells and T, all symbols positive, with values y.
Multiply symbol i by the product over j of (value of p_j)^(−w_j[i]). These are positive real powers. The
result has p1 = p2 = … = 1. Because the weights of the two neighbours and of cell 2 agree, this is one
rescaling of the whole triple: both faces see the same new U2, T and parameters. Homogeneity keeps the
sign of every constraint, so the rescaled point lies in the same sign cases.

At the original point F/K2 = N/KD on each face. At the rescaled point N/KD is μ times as large, with the same positive
number μ as for T. So T/C1 − D/K2, with N/KD in place of F/K2, is also multiplied by μ.

**This is about the case polynomials** (the constraints, the radicands, N and KD), not about the original formulas. The original
formulas need not be defined at the rescaled point. For example, a divisor hL − 1 that was cancelled can be 0 there. We never
evaluate a formula there, so nothing is lost. KD stays positive, because it is homogeneous.

**φ is not scale invariant.** The original argument said that (right) and (left) keep their truth under rescaling. For a fixed
φ that is wrong, since φ is just a linear form in the normalised coordinates. The right order is:
normalise the triple; split there and prove (right) and (left) there; add them; and only then scale the sum back. The
sum T/C1 − D/K2 does not contain φ, and its sign is preserved.

**The float.** For a radicand without symbols, the original computed the weight of the root as `0/2`, a float.
Adding it rounded a large rational degree, and two different degrees compared equal
(`fixtures/false_C.json`). It is now `Fr(…)/2`. The other float we found in `check` was in the
printed gap, which decided nothing. It is now exact too.

## Step 6. Rational functions and sign cases

*Functions: `Ctx` (`ev`, `add`, `rmul`, `inv`, `cancel`, `sgn`, `rsgn`), `primitive`, `strip`, `pdiv`, `enum_cases`.*

Each formula becomes N0/D0, where D0 is a product of stored factors and all arithmetic is exact.
Common factors are cancelled only by exact division, so N0/D0 equals the formula wherever the original
divisors are nonzero.

**Cases.** When the program needs the sign of a polynomial, it takes the sign from the coefficients if they all agree.
Otherwise it divides out a number and a monomial, and runs both branches: p ≥ 0 and p ≤ 0, with p the
remaining primitive polynomial. Each branch keeps its inequality as a constraint. At a given point, follow at each
request a branch that is true there. This ends in a case whose inequalities all hold at the point. So the cases
together cover every point.

**Ties.** Suppose the whole polynomial (number · monomial · p) is 0 at the point. There are two ways:

- p = 0. Then both branches are true.
- p ≠ 0, and the monomial is 0 because it contains a root that is 0. Then only *one* branch is true. An earlier version of this
  text said "both", which was too strong.

The rule is the same in both: follow the sign of p. A true branch always exists, since p ≥ 0 or p ≤ 0. It also
gives the right value. For `min`, `max` and `abs` the whole polynomial is the numerator of the difference of the two candidates (for
`abs`, of the argument), and the denominator is not 0. Where it is 0, the candidates are equal, so either choice is right. Where it is not 0, the monomial
is > 0, so p has the sign of the whole polynomial up to the sign of the number, which the program takes into account.

**Denominators.** For a denominator with an odd power, the sign of the factor is needed. It multiplies N and
the denominator together. So with KD = ±K2·D0 the sign is chosen to make KD > 0. This is strict, because
divisors are nonzero and K2 > 0.

**Which divisions keep the sign of a constraint.** `strip` divides a constraint by a positive number and a
monomial in the symbols.

- *Necessary constraints* are strict. The cleared numerator is > 0 at the point, so each factor of it is nonzero.
  The monomial is a product of positive symbols and roots ≥ 0, hence > 0, and the rest is > 0 as well.
- *Sign choices* are weak, but the polynomial was already made primitive before the choice. `strip` then divides by a
  positive number only.

A weak constraint in general could not be divided this way: at a zero of the monomial it says nothing
about the rest. The program never does that.

**A branch with a zero divisor.** If a divisor becomes the zero polynomial in some branch, the branch is
dropped. At every point where the branch's inequalities hold that divisor is 0, so no admissible point lies
there. For a regular problem this never happens: a divisor accepted by `positive` contains no `min`, `max`,
`abs` or minus sign, so it is evaluated without any sign choice and is positive.

## Step 7. Roots

*Functions: `Ctx.sqrt`, `Ctx.red`, `rad_bounds`, `corner_polys`.*

**Extraction.** For N/∏f^e the program takes the root of N·∏(odd f) and divides it by |∏f^⌈e/2⌉|, using
the sign cases for the absolute value. It then takes out square numbers and squares of symbols, which are
positive. What remains is R, and a new symbol q stands for its nonnegative root. Nested roots are refused.
Products are reduced with q² = R, so every polynomial has degree at most 1 in each q.

The taken-out factor is positive at the points we use (all symbols positive). So R ≥ 0 there exactly when the original radicand
is ≥ 0. At a point with a zero coordinate this fails: sqrt(−x²h) is defined at x = 0, but
R = −h is negative. This is example D, and it is why step 10 uses only points with all symbols positive.

**Bounds.** On each cell `rad_bounds` makes polynomials lo and hi with nonnegative coefficients and a common
denominator 2^k. How it finds them does not matter. At the end it checks that every coefficient of R − lo² is ≥ 0 and every
coefficient of hi² − R is ≥ 0, after scaling by 2^(2k). If the first comparison fails, lo is replaced by 0. That is valid
wherever R ≥ 0; the original text left it out. If the second fails, the certificate is refused. For a constant R the
bounds come from an integer square root. So 0 ≤ lo ≤ q ≤ hi at every point used.

**Corners.** A polynomial of degree at most 1 in each q is a weighted mean, with weights ≥ 0 and sum 1, of its values with
each q replaced by lo or hi. If all these corner polynomials have coefficients ≥ 0, it is ≥ 0. This needs no
independence between the roots, and lo = hi is allowed.

## Step 8. Cones

*Functions: `densify`, `transform`, `split_cell`, `split_outer`, `edge_vertex`, `tr_scaled`.*

`densify` sets the normalised symbols to 1 and pads each polynomial with powers of a coordinate x0 to a common degree.
Without x0, a polynomial that needs padding is refused. The points we want have x0 = 1, so no box and no
cut-off is used. A polynomial inequality over the whole cone y ≥ 0 covers them.

A split replaces one of the generators v_i, v_j by r·v_i + s·v_j with integers r, s > 0. A point with
coordinates y_i, y_j on the two generators has coordinates ≥ 0 in the first child if y_i/r ≥ y_j/s, and in the second
if y_i/r ≤ y_j/s. So the two children cover the parent. Both sets of generators stay linearly independent.
The program computes the new generators and all new coefficients itself, exactly. P may be multiplied by a
positive number on the way (`tr_scaled`), which does not change its sign.

Outer splits touch only the shared generators and act on all cases together. So the neighbour coordinates
are not mixed into the shared ones, and φ stays a function of the shared data.

## Step 9. Leaves and dropped cells

*Functions: `replay`, `test_P`, `status`, `verify_mult`, `qmul`, `walk_outer`, `excluded_by`, `outer_only`,
`check_outer_leaf`.*

Fix an ordinary outer cell. For every face, sign choice and sign case there must be one tree; a missing or extra
tree is refused. In a tree, P is KD·φ − N or KD·(T/C1 − φ) + N times a positive number, and we need P ≥ 0 at
points inside the cell where the constraints hold. A leaf is one of these:

- **`p`**: all corner polynomials of P have coefficients ≥ 0. Then P ≥ 0.
- **an integer t**: at every corner constraint t has only coefficients ≤ 0, and at least one < 0. Then the constraint
  is < 0 wherever all coordinates are positive, and no point of this case lies there. This works for the
  weak form of the constraint.
- **`m`**: den·P = rest + Σ μ_t·(constraint t), with den a positive integer and with every μ_t and the rest having
  corner coefficients ≥ 0. Then P ≥ 0 where the constraints hold. The certificate gives only den and μ. The program
  computes the rest with q² = R, and checks indices, degrees and repeated entries.

Trees that end early or late are refused.

**Dropping an outer cell.** An integer in the outer tree drops a cell for both faces and all cases at once. Every
point of the cell lies in some case, but we do not know which. So each case needs its own reason. The repaired
rule is:

- constraint t of the first case, and in every other case at least one constraint, must exclude the cell;
- each of these must be a necessary constraint without roots, contain only shared symbols, and have only
  coefficients ≤ 0 with at least one < 0.

Then every case is empty inside the cell. The original tested the first case only. In `fixtures/false_A.json` the first
case is the one where the neighbour has the wrong sign, so its constraint is −1 and it "excluded" everything.

The new rule asks for more than is needed. A point needs one true case on *each* face, so it would be enough to
empty all cases of one face. We kept the simpler rule: a cell that only one face excludes can still be
handled inside the trees.

**Result of steps 5 to 9.** At every normalised point whose coordinates are all positive in its outer cell and,
on each face, in its inner cell, (right) and (left) hold, with N/KD in place of
F/K2 (step 5). Such an outer cell cannot be a dropped one.

## Step 10. The points that were left out

*Argued only. The program contributes the regularity test of step 0.*

Let Ω be the interior of the admissible set, and let W be the set of (U1, U2, U3, parameters, T) with data in Ω and
T > max(S, 0). S is continuous on Ω, so W is open. Call a point of W *generic* if

- (a) no free variable is 0, and
- (b) after normalising, its outer coordinates are positive in some outer leaf cell, and for each of the two faces
  its coordinates are positive in some inner leaf cell of every tree that belongs to that outer cell, that
  face and the signs of the point.

**Lemma 10 (argued).** Generic points are dense in W.

*Proof.* The set where a free variable is 0 is closed and has no interior. Outside it, fix the signs. The chart is a
homeomorphism onto an open orthant (step 4). The map from there to (pivot values, normalised point) is a
homeomorphism, because the weights form a unit matrix on the pivots. Forgetting the pivots and then forgetting U1 or
U3 are projections, so they are open. Hence the map π_R from the triple to the normalised data of the
right face is continuous and open, and so is π_L for the left face.

There are finitely many outer cells, trees and inner cells. A point of the normalised cone that is in no cell's
interior lies on a facet of some cell. A facet lies in the zero set of a nonzero linear form ℓ in the cone
coordinates. On the slice x0 = 1, ℓ does not vanish identically, since the slice spans the space.
(Without x0 there is no slice.) So its zero set on the slice is empty or a hyperplane, which is closed and has no
interior. The preimage of a closed set without interior under a continuous open map is again closed and has no
interior.

The points that fail (a) or (b) therefore lie in a finite union of closed sets without interior. The facets for *both*
faces are in this one union, so one triple avoids all of them at the same time. A finite union of closed
sets without interior has no interior. ∎

**End of the proof.** At a generic point (right) and (left) hold after normalising, with the same φ. Add them and scale
back (step 5): K2·T/C1 − D ≥ 0. Only now take limits. The function K2·T/C1 − D does not contain φ and is
continuous on the admissible set, because every formula there is composed of continuous operations with nonzero divisors and
nonnegative radicands. So it is ≥ 0 on W by density.

- *Regular problem:* the admissible set is open (Lemma 0), so W contains all admissible data with T > max(S, 0).
  This is (2).
- *Otherwise:* condition (R) of step 0 says each admissible point is a limit of points of Ω. For T > max(S, 0) at the
  point, T > max(S, 0) also holds nearby on the admissible set, by continuity of S there. So the limit gives (2).

Then T decreases to max(S, 0) (step 2). ∎

The order matters. Taking limits in (right) and (left) separately would be wrong, since φ may jump between
cells. Arguing case by case would also be wrong, since a single case can be a thin set.

## The upper number

*Functions: `check_upper`, `ieval`, `isq`.*

**This part is not sound at exit codes 5 and 6.**

The certificate gives rational data and a rational λ. The program evaluates the kept entry of `numerical_flux`, the
speed and the hypotheses in interval arithmetic with
rational end points. Roots are bracketed with integer square roots, and all rounding is outward. It checks that λ > 0,
that the variables declared positive are positive, that the hypotheses hold strictly (upper end of the left side below
lower end of the right side), that λ·s ≤ `upper` in all three cells, and that K2' ≤ 0 with the unfavourable
ends. An interval divisor containing 0 or a radicand interval reaching below 0 is refused. It repeats with 80, 200
and 600 bits and accepts the first success.

**What is missing.** The program does not evaluate the physical `flux` or the other entry of `numerical_flux`. So it does not show
that the data are admissible. An earlier version of this text said that it does, and that this part does not need step 0's
test. That was wrong.

- *Exit 0:* step 0's test passed. By Lemma 0 every formula is defined on the whole declared domain, so the data are admissible
  and the upper number is proved.
- *Exits 5 and 6:* there is no such guarantee, and the upper number can be false. At exit 6 the program lists the expressions
  that failed step 0's test. At exit 5 it does not even do that.

**Example F** (`fixtures/false_F.json`, from `reports/referee-2-repaired.md`). The depth flux is hL, the other entry is
sqrt(hL − hR), and the speed is 1. The failing case has h = 1, 2, 1 and λ = 2. The program finds K2' = 2 − 2(2 − 1) = 0 and
prints "upper = 2 certified by the failing case". But on the face (1, 2) the other entry is sqrt(−1). Data are
admissible only if h1 ≥ h2 ≥ h3 > 0, and then K2' = h2 + λ(h1 − h2) > 0 for every λ > 0. So no failing case exists.

The second reader finds this part sound at exits 5 and 6 too under a weaker claim, where only the kept entry, the
speed and the hypotheses must be defined. That is not the claim made above.

If both numbers are given, the program also checks `lower` < `upper`.

## Verdicts

*Function: `check_data`.*

| exit code | output | what is shown |
|---|---|---|
| 0 | `CHECK PASSED` | both numbers, and that the problem is regular |
| 1 | `CHECK FAILED: …` | nothing |
| 4 | `CHECK INCOMPLETE: no upper number…` | the lower number |
| 5 | `CHECK INCOMPLETE: no lower number…` | nothing; **an upper number, if one is printed, can be false** |
| 6 | `conditional: domain regularity not shown` | the lower number under condition (R) of step 0; **an upper number, if one is printed, can be false** |

Code 2 is a wrong command line, and 3 is an unfinished slice of `derive`; `check` returns neither. If several
apply, the first in the order 1, 5, 6, 4 is returned.

At exits 5 and 6 the program still prints "certified by the failing case", and its file header says that the upper
number is certified at both. That is wrong. We have not changed the program.

## What is assumed and not checked

1. **This argument.** It is written by hand. The lemmas of steps 0 and 10 and the reasoning in the steps marked
   "argued" have no machine proof.
2. **The program follows the argument.** We read the checking path line by line, and tests cover the known faults, mutants and
   attacks. For fault F the test records the wrong verdict. The code itself is not verified.
3. **Python.** Integers, `Fraction`, `json`, `re` and tuple ordering behave as documented, on correct hardware.
4. **The problem file says what is meant.** The program does not compare `numerical_flux` with `flux`, and it does not know
   whether the formulas are those of a published scheme.
5. **Real arithmetic.** The claim is about exact real numbers, one step and three cells. It says nothing about
   floating-point runs, boundaries, several dimensions or source terms.
6. **Condition (R)** whenever the verdict is `conditional`. The program does not test it, and it can be false.
7. **Sharpness is not claimed.** The supremum of the safe numbers lies somewhere from `lower` to `upper`.

## What is known now

- The upper number at exits 5 and 6 is unsound (example F). We have not repaired it.
- A second reader went through every step above and the checking code. They found no false certificate at exit 0 and no false
  certified lower number. They did not read the search or the self-tests. This is one careful reading, not a proof.
- They also found the errors in steps 0, 5 and 6 and in the word "largest" that are corrected here. They have not read the corrections.
