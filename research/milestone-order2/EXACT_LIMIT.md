# The exact step limit of PyClaw's order-2 Burgers step

2026-12-24, sections "The whole class", "The limit as a formula" and "Limiters that are not cut" added 2026-12-27.
Scripts: `exact_limit.py`, `limit_formula.py` and `uncut_limiters.py` in this directory. Tests:
`tests/test_order2_exact_limit.py`, `tests/test_order2_limit_formula.py`, `tests/test_order2_uncut_limiters.py`.

## Result

Take one step of PyClaw classic, order 2, on Burgers' equation, with dt/dx = nu and lam = nu max|u|. Let P be the
largest value of phi(r)/r for the limiter phi: P = 1 for minmod, P = 2 for MC, van Leer and superbee. Put

    L = 1 - P/8        (7/8 for minmod, 3/4 for the others).

If lam <= L, then with the entropy fix on or off:

- **(R)** each new cell lies between the smallest and largest of its three old cells i-1, i, i+1;
- **(T)** the total variation does not rise, on periodic cells or on the line with finite total variation.

For every nu in (L, 1] there are data with max|u| = 1, so lam = nu, for which both (R) and (T) fail, with the fix on
or off. So L cannot be raised in any of the four statements. PROVED BY HAND below; the script checks each line on
exact rational data (EXACT CHECK). For one step on periodic cells also proved in Lean, both directions, fix off and on,
for the five limiters below and for every limiter of the class under "Limiters covered" whose phi(r)/r comes arbitrarily
close to P near 0+: [exact-limit-lean/RESULTS.md](exact-limit-lean/RESULTS.md).

For the other limiters of the class the exact limit is given by one inequality in r and c, see "The whole class". It gives
7/8 for van Albada's formula set to 0 for r <= 0. PROVED BY HAND and IN LEAN.

That inequality can be solved for lam, which leaves a formula in phi alone: see "The limit as a formula". It shows that for
a limiter of the class with phi(1) = 1 both (R) and (T) fail on some data at every lam > 47/48, and that min(r^2, 1) keeps
both up to 47/48. In our measurements min(r^2, 1) was less accurate than minmod. PROVED BY HAND and IN LEAN, except the accuracy, which is TESTED.

The class asks for phi(r) = 0 at r <= 0. Entries 7 and 8 of PyClaw's Python limiter table do not do that. With the entropy
fix off, a limiter with phi(r0) > 0 at one r0 < -1 has no safe Courant number: see "Limiters that are not cut". PROVED BY
HAND and IN LEAN.

**What the Lean proof is about.** For PyClaw's four limiters the theorems are about a transcription of the Python step, made
by hand. That the Python file means that transcription is tested on 6312 cells, not proved. For textbook superbee, which is not
in the Python table of PyClaw 5.15.0, and for the class they are about the formula under "Setting" with that phi, not
about any other code. All of it is exact arithmetic, periodic cells, one step.
CI checks file hashes and the Python side; it does not run Lean on this proof.

**Independent derivation.** One clean-room AI session (gpt-6.3-astra, effort high) that had not seen this note was given the
step with minmod, textbook superbee, van Leer and MC. It reached the same limits, with a proof of both directions. One of
us, an AI session on our team, read that proof in full and found no gap; it is not machine-checked. See
[blind/README.md](blind/README.md).

**Prior art.** In the sources we could read we found sufficient conditions, for this step under extra assumptions and
for different schemes, and no exact threshold and no bound 7/8, 3/4 or 1 - P/8. One relevant source could not be
obtained, and some were read only in part. See "Prior art" for what was and was not read.

## Setting

Burgers' equation u_t + (u^2/2)_x = 0, cells u_i, one step with fixed nu = dt/dx. Interface j lies between cells j and
j+1. Write

    Delta_j = u_{j+1} - u_j,   s_j = (u_j + u_{j+1})/2,   c_j = nu |s_j|,   k_j = c_j (1 - c_j)/2.

s_j is the wave speed. The step is

    v_i = u_i - nu (A+_{i-1} + A-_i) - nu (F_i - F_{i-1}),
    A+_j = max(s_j, 0) Delta_j,   A-_j = min(s_j, 0) Delta_j,   F_j = |s_j| (1 - c_j) phi_j Delta_j / 2,

with phi_j = phi(r_j) and r_j = Delta_{j-1}/Delta_j if s_j > 0, Delta_{j+1}/Delta_j otherwise (phi_j = 0 if Delta_j = 0).
The entropy fix ("efix") acts where u_j < 0 < u_{j+1}, a *transonic* interface: there A-_j = -u_j^2/2 and
A+_j = u_{j+1}^2/2, and F_j is unchanged. The script compares this step with the vendored PyClaw 5.15.0 code, cell by
cell in fractions, for PyClaw's limiters 1 to 4 (EXACT CHECK).

**Limiters covered.** phi(r) = 0 for r <= 0, and for r > 0: 0 <= phi(r) <= 2 and phi(r)/r <= P, where 0 < P <= 2.
No symmetry is assumed.

| limiter | phi(r), r > 0 | why phi <= 2 | phi(r)/r | P |
|---|---|---|---|---|
| minmod | min(1, r) | <= 1 | min(1/r, 1) | 1 |
| MC | min((1+r)/2, 2, 2r) | 2 is one of the terms | <= 2, equal to 2 for r <= 1/3 | 2 |
| van Leer | 2r/(1+r) | r/(1+r) < 1 | 2/(1+r) < 2, tends to 2 as r -> 0+ | 2 |
| textbook superbee | max(min(1, 2r), min(2, r)) | both terms <= 2 | <= 2, equal to 2 for r <= 1/2 | 2 |
| PyClaw 5.15.0's Python superbee | min(1, 2r) | <= 1 | <= 2, equal to 2 for r <= 1/2 | 2 |

The last line is what the Python kernel of PyClaw 5.15.0 computes for its limiter 2; it is not superbee. It has since been
fixed upstream (see `SUPERBEE.md`). Below, "PyClaw's Python superbee" always means the 5.15.0 code.
The sufficient half holds for the whole class. The sharp half also uses phi(r)/r -> P as r -> 0+, which all five satisfy.
It is enough that phi(r)/r comes arbitrarily close to P at arbitrarily small r > 0. If it comes arbitrarily close to Q
there, both (R) and (T) fail for every nu in (1 - Q/8, 1], so for Q = P the limit L is exact. PROVED IN LEAN
(`class_not_above`, `class_range_iff`, `class_tv_iff`). Koren's limiter, max(0, min(2r, (1 + 2r)/3, 2)), is a sixth example,
with P = 2 and limit 3/4 (Lean: `koren_inClass`, `koren_slopeNearZero`).

**Van Albada.** We take his formula **set to 0 for r <= 0**: phi(r) = (r^2 + r)/(1 + r^2) for r > 0. It is in the class,
but phi(r)/r = (1 + r)/(1 + r^2) is largest at r = sqrt 2 - 1 and tends only to 1 at 0. So 1 - P/8 with the best P,
(1 + sqrt 2)/2, is about 0.849 and is not the exact limit. The exact limit is 7/8: see "The whole class". As usually printed,
the formula has no cut and is positive for r < -1, which puts it outside the class. Entry 7 of PyClaw 5.15.0's Python limiter
table computes that printed formula at every r, so the limit 7/8 is not about entry 7, nor about any other code. What we
know about entry 7 is under "Limiters that are not cut".

**Two Courant numbers.** lam = nu max|u| uses the cell values. The *wave Courant number* nu max|s_j| uses the averages
of neighbours, so it is at most lam. PyClaw measures and controls the wave Courant number. Unless stated otherwise the
results here are about lam. The section "The wave Courant number" covers the other.

## Proof that lam <= L is enough

Let p_j = phi_j / r_j where r_j > 0, and p_j = 0 otherwise. Then 0 <= p_j <= P, and phi_j Delta_j = p_j times the jump on
the upwind side. Hence, with [ ] equal to 1 if the condition holds and 0 if not,

    v_i = u_i + C_i Delta_i - D_{i-1} Delta_{i-1},
    C_j = [s_j <= 0] (c_j - k_j phi_j) + [s_{j-1} <= 0] k_{j-1} p_{j-1},
    D_j = [s_j > 0]  (c_j - k_j phi_j) + [s_{j+1} > 0]  k_{j+1} p_{j+1}.

With the fix on, at a transonic interface write a = nu |u_j| and b = nu u_{j+1}. The term c_j is then replaced by
a^2/(2(a+b)) in C_j and by b^2/(2(a+b)) in D_j, both present whatever the sign of s_j; the terms with k are unchanged.

Throughout, c_j <= lam <= L < 1, so 0 <= k_j <= 1/8, and k_j p_j <= P/8. The terms -k_j phi_j are <= 0 and are dropped
from upper bounds. Four numbers bound everything, and at lam = L each is at most 1:

    lam + P/8 <= 1,    lam <= 1,    P/4 <= 1/2,    lam/2 + P/4 <= 1/2 + 3P/16 <= 7/8.

### 1. C_j >= 0 and D_j >= 0

- Ordinary interface: k_j phi_j <= 2 k_j = c_j (1 - c_j) <= c_j.
- Transonic with the fix, s_j <= 0: then a >= b and c_j = (a - b)/2 = (a^2 - b^2)/(2(a+b)) <= a^2/(2(a+b)). The
  correction k_j phi_j <= c_j sits in C_j, so C_j >= 0; D_j has only nonnegative terms. s_j > 0 is the mirror image.

### 2. The range: C_i + D_{i-1} <= 1

This suffices, since v_i = (1 - C_i - D_{i-1}) u_i + C_i u_{i+1} + D_{i-1} u_{i-1} is then a weighted average of the
three old cells. The interfaces involved are i-1 and i. First, neither is a transonic interface with the fix on:

- s_{i-1}, s_i <= 0: C_i + D_{i-1} <= c_i + P/8 <= lam + P/8. Both > 0: <= c_{i-1} + P/8 <= lam + P/8.
- s_{i-1} > 0 >= s_i: neither k p term is present, and c_{i-1} + c_i = nu (u_{i-1} - u_{i+1})/2 <= lam.
- s_{i-1} <= 0 < s_i: only the two k p terms are present, so at most P/4.

Fix on, interface i transonic. Then u_i < 0, so interface i-1 is not transonic. C_i contains a^2/(2(a+b)) <= a/2.

- s_{i-1} <= 0: at most a/2 + P/4 <= lam/2 + P/4.
- s_{i-1} > 0: c_{i-1} = (nu u_{i-1} - a)/2 <= (lam - a)/2, and the k p term of interface i-1 is absent. So at most
  a/2 + (lam - a)/2 + P/8 = lam/2 + P/8.

Interface i-1 transonic is the mirror image. This proves (R).

### 3. The total variation: C_j + D_j <= 1

Subtracting the forms of v_{j+1} and v_j gives
v_{j+1} - v_j = (1 - C_j - D_j) Delta_j + C_{j+1} Delta_{j+1} + D_{j-1} Delta_{j-1}. With all coefficients nonnegative,
taking absolute values and summing over j gives TV(v) <= TV(u) (Harten's lemma). The interface j itself contributes at
most one term c_j to C_j + D_j; the neighbours j-1 and j+1 contribute the k p terms. Take s_j > 0.

- At most one neighbour contributes: c_j + P/8 <= lam + P/8.
- Both contribute, so s_{j-1} <= 0 < s_{j+1}, and u_j >= 0. Put a = nu u_j. Then c_j <= (a + lam)/2. From s_{j-1} <= 0,
  u_{j-1} <= -u_j and c_{j-1} = nu(|u_{j-1}| - u_j)/2 <= (lam - a)/2. As P <= 2, k_{j-1} P <= c_{j-1} P/2 <= (lam - a)/2.
  The sum is at most (a + lam)/2 + (lam - a)/2 + P/8 = lam + P/8.
- Both contribute and u_j < 0. As s_j > 0, u_{j+1} > 0 and the interface is transonic. With the fix off,
  c_j = nu (u_{j+1} - |u_j|)/2 <= lam/2, so the sum is at most lam/2 + P/4.
- Fix on and transonic (either sign of s_j): (a^2 + b^2)/(2(a+b)) <= max(a, b)/2 <= lam/2, so at most lam/2 + P/4.

s_j < 0 is the mirror image, and for s_j = 0 without the fix only the k p terms remain. This proves (T).

**Many steps.** By (R), max|u| does not grow. So if lam <= L at the start and nu is kept fixed, both statements hold at
every later step.

## Proof that L cannot be raised

Let L < nu <= 1, B = 1/nu - 1 and 0 < e < 1 - B, and take the periodic data

    1, ..., 1,  1 - e,  B, ..., B      (at least two cells 1 and at least three cells B).

Here 0 <= B < 1 since 1/2 < nu <= 1. (At nu = 1, B = 0 and the B-B interfaces have speed 0; they carry no jump.) All
speeds are >= 0, no interface is transonic, so the fix makes no difference, and max|u| = 1, so lam = nu.

**The cell 1 - e.** On its left c = nu (1 - e/2), and that interface has phi = 0, because the jump upwind of it is 0. On its
right c = nu (1 - e + B)/2 = 1/2 - nu e/2, so k = 1/8 - nu^2 e^2/8, and r = e/(1 - B - e). Hence the new value is

    1 - e + e (c + k phi(r)/r) = 1 + e [ nu - nu e/2 + (1/8 - nu^2 e^2/8) phi(r)/r - 1 ].

As e -> 0+, r -> 0+ and phi(r)/r -> P, so the bracket tends to nu + P/8 - 1 = nu - L > 0. For small e the cell ends
above 1, the largest old value. (R) fails.

**The total variation.** A cell B with another B on its left has no jump on its left, and the correction at its right has
an upwind jump of 0, so it keeps the value B. The new data therefore contain B and a value above 1, and the periodic
total variation exceeds 2(1 - B), its old value. (T) fails. On the line, with 1 and B continued to the two sides, the old
value is 1 - B and the same argument gives failure.

**An explicit e.** e = nu - L works for all five limiters and every nu in (L, 1]. Write g = nu - L, so g <= P/8.

- phi(r) = P r at this r: for minmod and both superbees and MC it is enough that r <= 1/3, i.e. e <= (1 - B)/4 = (2 - 1/nu)/4.
  This holds: for P = 2, nu - 3/4 <= (2 - 1/nu)/4 means 4 nu^2 - 5 nu + 1 <= 0, true on [1/4, 1]; for P = 1, nu - 7/8 is
  smaller still. The bracket is then g - nu g/2 - P nu^2 g^2/8 >= g (1 - 1/2 - 1/16) > 0, since
  P g/8 <= P^2/64 <= 1/16.
- van Leer: phi(r)/r = 2/(1+r) = 2 - 2e/(1 - B), and nu/(4(2 nu - 1)) <= 3/8 for nu >= 3/4, so the bracket is at least
  g - g/2 - g^2/4 - 3g/8 >= g (1 - 1/2 - 1/16 - 3/8) = g/16 > 0.

At nu = L + 1/100, so e = 1/100, the script gives (EXACT CHECK; rounded for print):

| limiter | nu | cell above 1 by | TV rises by |
|---|---|---|---|
| minmod | 177/200 | 5.57e-5 | 1.11e-4 |
| MC, both superbees | 19/25 | 6.19e-5 | 1.24e-4 |
| van Leer | 19/25 | 2.53e-5 | 5.06e-5 |

## The whole class: one condition

Here phi is any limiter of the class; phi(r)/r need not come close to P near 0. Write p(r) = phi(r)/r and
q(r) = r/(1 + 2r). For a number lam, consider the condition

    (*)   p(r) c (1 - c)/2  <=  1 - lam + q(r) (lam - c)      for all r > 0 and 0 < c < lam.

**Theorem.** One step, periodic cells, entropy fix off or on. "All data" means all nu > 0 and u with nu |u_j| <= lam.

- (R) holds for all data exactly when (*) holds. This is for every lam (`full_range_iff`).
- (T) holds for all data exactly when (*) holds. This too is for every lam (`full_tv_iff_all`).
- So for each limiter of the class and each lam, (R) holds for all data exactly when (T) does (`full_range_iff_tv`).
- If (*) fails, there are six cells on which (R) and (T) both fail, with the fix off and on (`full_fails`).
- If (*) holds at lam, it holds at every smaller lam (`StepCondition.mono`).

PROVED BY HAND below and PROVED IN LEAN (`exact-limit-lean/ClassLimitFull.lean`, and `exact-limit-lean/ClassLimitTV.lean`
for the two statements about (T)).

Earlier we had (T) only for lam <= 7/8 (`full_tv_iff`), or for limiters whose phi(r)/r comes close to some Q >= 1 near 0+
(`full_tv_iff_of_slope`). The comments in `exact-limit-lean/ClassLimitFull.lean` and `exact-limit-lean/LimitFormula.lean`
that call the rest open are out of date. The tool in [limit-tool](limit-tool/README.md) still reports only "kept up to 7/8"
when the limit is larger: that is true, but weaker than `full_tv_iff_all`.

**What (*) says.** Take an interface with Courant number c and jump ratio r. The left side is the most that its correction
can add to the coefficient. The right side is what the first-order part leaves of 1. A large phi(r)/r at a ratio r away
from 0 costs less than the same value near 0: the jump upwind is then r times the jump at the interface, and this lowers
the first-order part by q(r) (lam - c). As r -> 0 that gain disappears, and c = 1/2 gives 1 - Q/8 again.

### (*) is enough for (R)

(*) implies lam <= 1: for lam > 1 take c = 1/2 and r -> 0. The left side is >= 0 and the right side tends to 1 - lam < 0. For
lam <= 1 and P <= 2, step 1 above and every case of step 2 except "two speeds of one sign" still hold. In that case take
both speeds > 0; the other sign is the mirror image. If phi_i = 0 the coefficient is at most c_{i-1} <= lam. Otherwise
r = r_i > 0, and with c = c_i and x_j = nu u_j the definitions of r and c give, for increasing and decreasing data alike,

    c_{i-1} = (1 - q) x_{i-1} + q c  <=  (1 - q) lam + q c  =  lam - q (lam - c).

(Put d = x_{i+1} - x_i. Then x_{i-1} = x_i - r d and c = x_i + d/2, and both sides are x_i - r d/2.) Here c < lam, since
the two cells differ. So the coefficient is at most lam - q (lam - c) + p c (1 - c)/2, which is at most 1 by (*).

### If (*) fails, both properties fail

Let (*) fail at (r, c). Put t = (lam - c)/(1 + 2r), x = lam - 2 r t, B = x - 2 t, nu = 1, and take the cells

    lam, lam, x, B, B, B.

The mean of x and B is c > 0. So x > 0, and B = 2c - x > -lam; B may be negative. The interface left of x has phi = 0, as
the jump upwind of it is 0, and its Courant number is lam - r t = lam - q (lam - c). The interface right of x has Courant
number c and ratio r. So the new value of the cell x is

    x + 2 r t [ lam - q (lam - c) + p c (1 - c)/2 ],      with [ ] > 1 because (*) fails,

which is above x + 2 r t = lam. (R) fails. The middle one of the three cells B has no jump on either side and keeps its
value. The new data contain B and a value above lam, so their total variation exceeds 2 (lam - B), the old one. (T) fails.
The entropy fix can act only at the wrap from B to lam, which touches neither of these two cells.

### (*) is enough for (T)

As before, (*) gives lam <= 1. Use step 3 and take s_j > 0; s_j < 0 is the mirror image. Put a = nu u_j, x = nu u_{j+1}, so
c_j = (a + x)/2, and let c = c_{j+1}, r = r_{j+1}, p = p(r), q = q(r). All scaled cells lie in [-lam, lam]. The two
neighbours share what the first-order part leaves of 1.

**The interface ahead, j+1.** Let A be its term: c (1 - c) p/2 if it contributes, else 0. Then

    c_j + A  <=  1 - (lam - a)/2.

- It contributes, r > 0 and 0 < c < lam. As for (R), c_j = (1 - q) a + q c = lam - q (lam - c) - (1 - q)(lam - a). By (*),
  c_j + A <= 1 - (1 - q)(lam - a). Since q < 1/2 and a <= lam, this is at most 1 - (lam - a)/2.
- A = 0: c_j = (a + x)/2 <= (a + lam)/2 = lam - (lam - a)/2 <= 1 - (lam - a)/2.
- c = lam. Then the cells j+1 and j+2 are both equal to lam. There is no jump at the interface j+1, and A = 0.

**The interface behind, j-1.** It contributes only if s_{j-1} <= 0. Then its Courant number is c' = -(w + a)/2, where
w = nu u_{j-1} >= -lam, so c' <= (lam - a)/2. As p <= 2, its term is at most c' (1 - c') <= c' <= (lam - a)/2.

**Sum.** C_j + D_j <= 1 - (lam - a)/2 + (lam - a)/2 = 1. The sign of a plays no role. If s_{j-1} > 0 the term behind is 0,
which is also at most (lam - a)/2.

**Fix on and transonic.** The first-order part is at most lam/2, and the neighbours add at most P/4 <= 1/2. So the sum is at
most 1, as lam <= 1. **s_j = 0 without the fix.** Only the terms of the neighbours remain, at most P/4.

This proves (T) at every lam at which (*) holds. The converse is the section above. ∎

The bound 7/8 in `full_tv_iff` came from our earlier proof, which bounded the term ahead without (*), and not from the scheme.

### Examples

Each limit is exact for (R) and for (T), at every lam, with the fix off and on. PROVED BY HAND here and IN LEAN.

| phi(r), r > 0 (0 for r <= 0) | least P | limit near 0+, Q | 1 - P/8 | 1 - Q/8 | exact limit |
|---|---|---|---|---|---|
| van Albada, (r^2 + r)/(1 + r^2) | (1 + sqrt 2)/2 | 1 | about 0.849 | 7/8 | 7/8 |
| "steep", min(r + 8 r^2, 2r, 2) | 2 | 1 | 3/4 | 7/8 | 31/40 |
| minmod, min(1, r) | 1 | 1 | 7/8 | 7/8 | 7/8 |
| van Leer, 2r/(1 + r) | 2 | 2 | 3/4 | 3/4 | 3/4 |

If Q = P, (*) is the same as lam <= 1 - P/8 (`stepCondition_iff`). That gives the last two rows. We made up "steep" to have a
case that neither older bound decides.

**Van Albada at 7/8.** As a function of c, the right side of (*) minus the left side is

    (p/2) c^2 - (p/2 + q) c + 1/8 + (7/8) q.

- r <= 2: it is >= 0 for every c if (p/2 + q)^2 <= 2 p (1/8 + 7q/8). The difference of the two sides of this is a positive
  factor times r (2 + r + 6 r^2 + 5 r^3 + 10 r^4 - 4 r^5), and 4 r^5 <= 8 r^4.
- r > 2: then p <= 3/5 and q >= 2/5, so for c <= 7/8 it is at least 19/40 - 7c/10 + 3c^2/10. This falls on [0, 7/8] and is
  positive at 7/8.

Above 7/8, (*) fails with c = 1/2 and r -> 0, since Q = 1. In Lean, `vanAlbada_876` gives the data at lam = 0.876 from
r = 1/1000 and c = 1/2: a cell ends above the largest old value by about 5.6e-7.

**"Steep" at 31/40.** Here 1 - lam = 9/40.

- r >= 1/8: p <= 2 and 1/10 <= q < 1/2. With p = 2 the least value over c of the right side minus the left side is
  9/40 + 31q/40 - (1 + q)^2/4 = (q - 1/10)(1 - q)/4 >= 0.
- r < 1/8: p = 1 + 8r, and 2 p (9/40 + 31q/40) - (p/2 + q)^2 equals
  (1 - 8r)(4 + 51 r + 162 r^2 + 160 r^3)/(20 (1 + 2r)^2) > 0.
- Above 31/40, (*) fails at r = 1/8, c = 11/20, where it reads 99/400 <= 189/200 - 9 lam/10.

`tests/test_order2_exact_limit.py` runs the step in fractions. TESTED: the six cells above, for van Albada and "steep" from
1e-9 to 1/100 above the limit, break (R) and (T), fix off and on. SEARCHED: at the limit, 3000 seeded data sets of 4 to 6
cells for each of the two, fix off and on, gave no failure.

## The limit as a formula

One step, Burgers, periodic cells, exact arithmetic, this step; phi is any limiter of the class. As before p = phi(r)/r
and q = r/(1 + 2r). For one r, condition (*) must hold for every c in (0, lam). The worst c can be computed, and c drops out.

**Theorem.** (*) holds at lam exactly when lam <= 1 and

    lam  <=  1 - (p - 2q)^2 / (8 p (1 - q))      for every r > 0 with p > 2q.

Lean: `stepCondition_iff_formula`. By `full_range_iff` this is the exact condition for (R), and by `full_tv_iff_all` it is
also the exact condition for (T). A ratio r with p <= 2q sets no limit below 1.

**Consequences.** All are PROVED BY HAND below and PROVED IN LEAN (`exact-limit-lean/LimitFormula.lean`).

- **If phi(1) = 1, then (*) gives lam <= 47/48** (`StepCondition.le_of_one`). For every lam > 47/48 there are six cells with
  nu |u_j| <= lam on which (R) and (T) both fail, with the fix off and on (`one_fails`).
- **The limiter min(r^2, 1), set to 0 for r <= 0, is in the class with P = 1** (`quad_inClass`), and phi(1) = 1. (R) holds for
  all data exactly when lam <= 47/48, with the fix off or on (`quad_range_iff`). The same is true for (T) (`quad_tv_iff`, in
  `exact-limit-lean/ClassLimitTV.lean`). So 47/48 cannot be lowered for (R) or for (T).
- **If phi(r) >= r for all small enough r > 0, where r is the ratio of jumps as in this step, then (*) gives lam <= 7/8**
  (`StepCondition.le_of_ge_near_zero`). Minmod meets this and reaches 7/8. min(r^2, 1) lies below the line phi = r for r < 1.
  That line is familiar as an edge of the region in Sweby's diagram. We say nothing about his scheme, whose r is a different
  ratio: see "Why Sweby's condition is not ours".
- **A larger limiter cannot have a larger limit.** If phi <= psi for r > 0 and psi is in the class, then (*) for psi gives
  (*) for phi at the same lam (`StepCondition.anti`).

The bound 47/48, for limiters of the class with phi(1) = 1, holds for (R) and for (T): `one_fails` breaks both at every
lam > 47/48. The limiter min(r^2, 1) reaches it for both.

### Proof of the formula

Fix r > 0 and put

    f(c) = p c (1 - c)/2 - (1 - lam) - q (lam - c),      so (*) at this r says f(c) <= 0 for 0 < c < lam.

(*) implies lam <= 1, as shown above, so let lam <= 1. If p = 0, f(c) <= 0 is clear. Let p > 0. Then f is a concave
quadratic, largest at c* = 1/2 + q/p. Write B for the right side of the formula. Two facts:

- f(c*) = (p + 2q)^2/(8p) - 1 + lam (1 - q). Since (p + 2q)^2 - 8pq = (p - 2q)^2, f(c*) <= 0 is the same as lam <= B.
- For 0 <= lam <= 1, f(lam) = (1 - lam)(p lam/2 - 1) <= 0, as p <= 2.

*The formula gives (*).* If lam <= B, then f <= f(c*) <= 0 everywhere. If p <= 2q, then c* >= 1 >= lam, so f is increasing
on (0, lam) and f(c) <= f(lam) <= 0.

*(*) gives the formula.* Let p > 2q. If 0 < c* < lam, then (*) at c = c* gives f(c*) <= 0, so lam <= B. If lam <= c*, use
p - 2q <= 4(1 - q), which holds because p <= 2 and q < 1/2. It gives (p - 2q)^2/(8 p (1 - q)) <= (p - 2q)/(2p) = 1/2 - q/p, so
B >= 1/2 + q/p = c* >= lam. This includes lam <= 0, where (*) is empty. QED

### Proof of the consequences

**phi(1) = 1.** At r = 1, p = 1 and q = 1/3, so the loss (p - 2q)^2/(8 p (1 - q)) is (1/9)/(16/3) = 1/48. The worst Courant
number is c* = 5/6. If lam > 47/48, (*) fails, and `full_fails` gives the six cells.

**min(r^2, 1).** The loss is at most 1/48 at every r:

- r <= 1/2: p = r <= 2q, no constraint.
- 1/2 < r <= 1: p = r, and the loss is r (2r - 1)^2/(8 (1 + r)(1 + 2r)). It increases with r and is 1/48 at r = 1.
- r > 1: p = 1/r. While 1 + 2r - 2r^2 > 0 the loss is (1 + 2r - 2r^2)^2/(8 r (1 + r)(1 + 2r)). The numerator is below 1 and the
  denominator above 48. For larger r, p <= 2q.

**phi(r) >= r near 0.** Then p >= 1 for small r > 0, so (*) with c = 1/2 and r -> 0 gives lam <= 1 - 1/8.

**Order.** (*) forces lam <= 1, so c (1 - c) >= 0 for 0 < c < lam, and the left side of (*) does not fall when phi grows.

### The known limits from the formula

Where p > 2q the loss is at most (p - 2q)/8, since p q <= 2q, and at least (p - 4q)/8. So if phi(r)/r comes close to Q near
0+, losses close to Q/8 occur there, and an upper bound on p - 2q gives the other direction. Lean derives all of these
from the formula: `minmod_formula`, `vanAlbada_formula`, `vanLeer_formula`, `steep_formula`, `quad_condition_iff`.

| limiter | bound on p - 2q | least upper bound of the loss | where | limit |
|---|---|---|---|---|
| minmod | <= 1 | 1/8 | r -> 0+ | 7/8 |
| van Albada, 0 for r <= 0 | <= 1 | 1/8 | r -> 0+ | 7/8 |
| van Leer | <= 2 | 1/4 | r -> 0+ | 3/4 |
| "steep" | <= 9/5 | 9/40 | r = 1/8 | 31/40 |
| min(r^2, 1) | not needed | 1/48 | r = 1 | 47/48 |

`limit_formula.py` evaluates the formula in fractions for these five on a grid of r and compares it with (*) on 4000 random
triples (p, r, lam), a third of them exactly on the edge. No disagreement (EXACT CHECK).

### min(r^2, 1) in the vendored PyClaw step

PyClaw has no such limiter. The script adds it to the limiter table in memory and runs the vendored step in fractions. It
takes the six cells of "If (*) fails" with r = 1 and c = 5/6, with the fix off and on, and gets the same numbers for both:

| lam - 47/48 | third cell above the largest old value | TV rises by |
|---|---|---|
| 1e-9 | 6.48e-11 | 1.30e-10 |
| 1e-6 | 6.48e-8 | 1.30e-7 |
| 1/1000 | 6.53e-5 | 1.31e-4 |
| 1/100 | 6.93e-4 | 1.39e-3 |

EXACT CHECK, rounded for print. At lam = 47/48 the third cell ends exactly on the largest old value. SEARCHED: 3000 seeded
data sets of 4 to 7 cells at 47/48, fix off and on, had no cell outside its range and no rise of the total variation. The
same data scaled to lam = 1 leave the range in 412 sets.

**Total variation between 7/8 and 47/48.** (T) holds there, by `quad_tv_iff`. We searched this range before we had the proof,
and the searches stay here as a record. SEARCHED: 600 hill climbs of 1500 moves for each of lam = 9/10, 15/16 and 47/48, each
of 4 to 7 cells, and the fix off and on. No rise was found beyond rounding, and the data where each search ended show no rise
in fractions. As a control, the same search at 47/48 + 1/500 and at 1 finds a rise in all 16 cases, confirmed in fractions. A
second search went for C_j + D_j of step 3 at 47/48. The largest value found in 4000 climbs each for the fix off and on was
0.99999998. The proof shows that it never exceeds 1.

### What the larger limit costs

min(r^2, 1) <= min(r, 1) for r > 0, so it corrects less than minmod. TESTED, in floating point: u0 = 0.6 + 0.4 sin(2 pi x) on
[0, 1], periodic, up to t = 0.2, with the shock forming at t = 0.398. The table has the L1 error of the cell averages against the
exact solution, fix off. "0.7" is lam = 0.7. "own" is the limiter's own limit minus 1/1000. lam is rounded down a little so
that a whole number of steps fits.

| limiter | lam | 64 cells | 128 | 256 | 512 | 1024 | 2048 |
|---|---|---|---|---|---|---|---|
| minmod | 0.7 | 4.734e-4 | 1.296e-4 | 3.522e-5 | 9.294e-6 | 2.434e-6 | 6.315e-7 |
| van Leer | 0.7 | 3.318e-4 | 8.092e-5 | 1.952e-5 | 4.664e-6 | 1.123e-6 | 2.696e-7 |
| min(r^2, 1) | 0.7 | 8.075e-4 | 2.912e-4 | 9.110e-5 | 2.783e-5 | 7.876e-6 | 2.171e-6 |
| minmod | own | 3.483e-4 | 9.558e-5 | 2.535e-5 | 6.685e-6 | 1.737e-6 | 4.472e-7 |
| van Leer | own | 3.248e-4 | 7.976e-5 | 1.930e-5 | 4.635e-6 | 1.130e-6 | 2.715e-7 |
| min(r^2, 1) | own | 4.553e-4 | 1.215e-4 | 4.328e-5 | 2.308e-5 | 9.895e-6 | 4.066e-6 |

On these data min(r^2, 1) has the largest error on every grid, in both settings. At lam = 0.7 its error is 1.7 times that of
minmod on 64 cells and 3.4 times on 2048. Near the limits the factor goes from 1.3 to 9.1. In exchange it needs 419 steps
where minmod needs 469 and van Leer 547, on 2048 cells. Its observed order between the last two grids is 1.86 at 0.7 and
1.28 near its limit. For minmod these are 1.95 and 1.96, for van Leer 2.06 and 2.06. From 1024 cells on, its error near the
limit is larger than at 0.7. We have not analysed why. This is one smooth example, so it does not rank the limiters in general.

## Limiters that are not cut

Everything above asks for phi(r) = 0 at r <= 0. PyClaw's Python limiter table (in `tvd.py`) also has formulas
without that cut. Entry 7 is van Albada's formula at every r, phi_7(r) = (r^2 + r)/(1 + r^2), and entry 8 is
phi_8(r) = (1 + r)(1 - |1 - r|^3/(1 + |r|^3))/2. Both are positive at every r < -1.

**Claim.** Entropy fix off. Let phi be any function with phi(r0) > 0 at one r0 < -1; nothing is assumed about its other
values. Then for every nu > 0 and every lam in (0, 1] there are five periodic cells with nu max|u| = lam on which (R) and
(T) both fail. So no Courant number is safe. PROVED BY HAND and IN LEAN (`uncut_fails`, `uncut_no_range_limit`,
`uncut_no_tv_limit`). EXACT CHECK: 3000 random cases with phi random away from r0.

This says nothing about PyClaw with the entropy fix on; see below for that case and for what PyClaw's Burgers examples set.

### Proof

Dividing the data by nu reduces the claim to nu = 1. Write a = -r0 > 1 and take the cells

    [-lam, -lam, lam, b, b],   b = lam - 2 lam/a,   so -lam < b < lam.

1. *The second cell stays -lam.* Its left interface has no jump. Its right interface, -lam -> lam, has speed 0. With the
   fix off neither carries a wave or a correction, whatever phi is.
2. *The third cell rises.* Nothing comes from its left interface. At lam -> b the speed is s = lam(1 - 1/a), between 0
   and 1, so the first-order wave goes right and does not touch the third cell. The jump is b - lam = -2 lam/a and the
   upwind jump is 2 lam, so r = -a = r0. The correction flux is s(1 - s)/2 phi(r0)(b - lam), and it raises the cell by

       e = lam^2 (1 - 1/a)(1 - lam(1 - 1/a)) phi(r0)/a > 0.

3. The largest old cell is lam, so (R) fails at the third cell. The new data have a cell at least lam + e and one at most
   -lam. On a periodic row the total variation is at least twice the difference, so it is at least 4 lam + 2e. The old
   total variation is 4 lam, so (T) fails. ∎

### Three cells

If phi(-2) > 0, three cells are enough. For any phi, any nu and any m > 0, one step with the fix off takes

    [-m, m, 0]   to   [-m - e, m + e, 0],   e = nu m^2 (2 - nu m) phi(-2)/8.

With nu = 1 and m = lam this is e = lam^2 (2 - lam) phi(-2)/8. For phi(-2) > 0 and 0 < nu m < 2 the range fails and the
total variation rises by exactly 4e. PROVED BY HAND and IN LEAN (`uncut_three`, `uncut_three_fails`).

Proof with nu = 1. The interface -lam -> lam has speed 0 and carries nothing. At lam -> 0 the speed is lam/2, the jump -lam and the
upwind jump 2 lam, so r = -2 and the correction flux is (lam/2)(1 - lam/2)/2 phi(-2)(-lam) = -e. At 0 -> -lam the speed is
-lam/2 and, by symmetry, r = -2 and the flux is -e again. The second cell gains e and the first loses e. In the third cell
the two first-order waves cancel, and so do the two fluxes. ∎

| entry | phi(-2) | e at nu = 1 | lam = 1/2 | lam = 7/8 | lam = 1 |
|---|---|---|---|---|---|
| 7 | 2/5 | lam^2 (2 - lam)/20 | 3/160 | 441/10240 | 1/20 |
| 8 | 1 | lam^2 (2 - lam)/8 | 3/64 | 441/4096 | 1/8 |

IN LEAN: `entry7_three`, `entry8_three`, and `entry7_no_limit`, `entry8_no_limit` for "no Courant number is safe". The Lean
theorems are about the step under "Setting" with these two formulas. EXACT CHECK that the vendored step does the same: for
both entries at lam = 1e-6, 1/100, 1/20, 3/10, 1/2, 7/8, 1 and nu = 1, 3/7 it gives the row above in fractions. On 60
random data sets, fix off and on, our step without the cut equals the vendored one for both entries.

### Why it happens

Without the fix, the first-order step leaves the jump -lam -> lam standing: its speed is 0, so no wave leaves it. It is the
known entropy-violating stationary state. The first-order step therefore takes nothing away from the cell lam. At the next
interface r < -1, and a positive phi there gives a correction that pushes the cell up. A smaller Courant number makes the
push smaller but does not change its sign. The stationary jump is not new. What the limiter adds is that the extremes grow.

With the fix on, the jump -lam -> lam opens. In the three-cell example the second cell becomes lam - lam^2/2 + e. For
entries 7 and 8 that is below lam, since e <= lam^2 (2 - lam)/8.

### Which entries of the table

We ran the five cells through the vendored step in fractions, fix off, for r0 = -2, -3/2, -6/5 and lam = 1/100, 1/2, 7/8,
1. EXACT CHECK:

| entries | phi(-2) | on these 12 data sets |
|---|---|---|
| 7 | 2/5 | (R) and (T) fail in all 12 |
| 8 | 1 | (R) and (T) fail in all 12 |
| 6 | -1/2 | (R) fails in all 12, (T) in 6, because phi(0) = 1/2 |
| 10 | depends on the Courant number, < 0 | (R) fails in all 12, (T) in 11; phi(0) > 0, and so is phi(-6/5) |
| 1, 2, 3, 4, 9, 15, 16, 17, 18, 23 | 0 | no failure |
| 5 | -2 | no failure |
| 12, 13, 14 | depends on the Courant number, < 0 | no failure |

- NOT CHECKED: entries 11, 19, 20, 21, 22. They do not run in fractions on these data: 19 calls numpy.choose, the others
  divide by zero.
- "No failure" is about these 12 data sets only. It does not show that an entry is safe.
- Entries 0 and 24 are not in the table, so PyClaw does not limit at all there (phi = 1). They fail too, which is no
  surprise.

**Entries 6 and 10 fail with the fix on as well.** They are linear formulas with phi(0) > 0. On [lam, lam, 0] with nu = 1 no cell is
negative, so the fix never acts. The first interface has no jump, and at lam -> 0 the ratio is 0. The second cell becomes
lam + lam^2 (2 - lam) phi(0)/8, which is above lam for every lam in (0, 2). PROVED BY HAND, and EXACT CHECK for entries 0,
6, 10 and 24, fix off and on, at the seven lam above. Entries 7 and 8 have phi(0) = 0.

### With the entropy fix on

For entry 7 the picture is different, and we do not know the exact limit.

- **It is below 87/100, so it is lower than the 7/8 of the cut formula.** At nu = 1 and lam = 87/100 the data
  [3604, 8636, 8700, 8563, 1561]/10000 leave the range by about 3.6e-5, and [8688, 8700, 8668, 0, 0]/10000 raise the total
  variation by about 2.2e-5. No cell is negative, so the fix does not matter. The cut formula keeps both properties on these data.
  EXACT CHECK in the vendored step.
- Smaller lam: SEARCHED. At lam = 1/100, 1/20, 1/4, 3/10, 1/2, 3/5, 4/5, 43/50 and 173/200 a seeded search found no
  failure of (R) or (T). At 87/100, 7/8, 9/10 and 1 it found failures of both, confirmed in the vendored step in fractions. Each lam
  had 30000 random rows each of 5, 6 and 7 cells and 400 hill climbs, in floats. This is not a proof that any lam is safe.
- We did not search entry 8 with the fix on.

### How a user meets this

- **Which entries.** 7 and 8 of the Python table, in the way described here. Entries 6 and 10 also leave the range, for the
  other reason above.
- **What it needs.** For entries 7 and 8 at small Courant numbers our data need `problem_data['efix'] = False`. The vendored
  Burgers solver reads that key. Its docstring says a missing key means false; the Python code indexes the dictionary, so a
  missing key raises an error.
- **What PyClaw's own Burgers examples set.** Read on 2026-12-27, branch master:
  [`examples/burgers_1d/burgers_1d.py`](https://raw.githubusercontent.com/clawpack/pyclaw/master/examples/burgers_1d/burgers_1d.py)
  sets efix to True and uses the van Leer limiter.
  [`fvmbook/chap11/burgers/burgers1D.py`](https://raw.githubusercontent.com/clawpack/pyclaw/master/fvmbook/chap11/burgers/burgers1D.py)
  sets it to True and uses MC. Neither meets this. We found these two by file name and did not search the contents of the other examples.
- **Upstream today.** In
  [`src/pyclaw/limiters/tvd.py`](https://raw.githubusercontent.com/clawpack/pyclaw/master/src/pyclaw/limiters/tvd.py)
  on master at `44d7b931`, read on 2026-12-27, entries 7 and 8 are the same as in our copy. The only difference between the two
  files is one line in superbee.

We do not call this a bug in PyClaw: a user has to turn the fix off and choose one of these entries.

`uncut_limiters.py` runs all checks and the search of this section in about a minute.

## How large is the violation?

**Measured by lam it is small: at lam = 9/10 at most 1/2880 of max|u| (0.035%) with minmod, and at most 1/80 (1.25%) with
the P = 2 limiters.** For L < lam <= 1, for the whole class and with the fix on or off, a new cell leaves the range of its
three old cells by at most

    (lam - L)^2 / (2 nu) = max|u| (lam - L)^2 / (2 lam).        PROVED BY HAND

On periodic cells this bound is also proved in Lean, for the whole class, fix off and on (`excess`, `excess_fix` in
[exact-limit-lean/RESULTS.md](exact-limit-lean/RESULTS.md)).

Proof. For lam <= 1 and P <= 2 every bound of step 2 other than lam + P/8 is still <= 1, so only the case of two speeds
of one sign can fail. Take both > 0 (the other is the mirror image). There C_i = 0: interface i is not transonic
with the fix on, by the bound for that case. So v_i = u_i + D (u_{i-1} - u_i), D = D_{i-1}, and if D > 1 it passes u_{i-1}
by (D - 1) d with d = |u_{i-1} - u_i|. The larger of the two cells is at most max|u|, so c_{i-1} <= lam - nu d/2 and
(D - 1) d <= (lam - L) d - nu d^2/2 <= (lam - L)^2/(2 nu). QED

For limiters with phi(r) = P r near 0 the bound is attained at small lam - L, by the family above with e = (lam - L)/nu
and B = 1/nu - 1 + e (EXACT CHECK at lam = L + 1/40). In Lean this is proved only for minmod at nu = lam = 9/10
(`excess_attained`).

**At 0.9 with the P = 2 limiters.** At lam = 9/10 the bound is (9/10 - 3/4)^2/(2 * 9/10) = 1/80 of max|u| (upper bound: Lean,
`excess` and `excess_fix`). MC and both superbees reach it (EXACT CHECK, not a Lean theorem): on the periodic data
1, 1, 5/6, 5/18, 5/18, 5/18 at nu = 9/10 the third cell ends at 1 + 1/80, with the fix off and on. Van Leer gives 1 + 3/1040
on the same data (EXACT CHECK). The largest value for van Leer is not known; the upper bound 1/80 holds for it too.

**At 0.9 with minmod, PyClaw's defaults.** PyClaw classic takes minmod, order 2 and `cfl_desired` = 0.9 unless told
otherwise, which is above 7/8. The size of the effect in one step with minmod, as a fraction of max|u|, fix off:

| minmod: what is held at 0.9 | range excess | rise of TV |
|---|---|---|
| lam = nu max\|u\| | 1/2880 = 0.035% (PROVED, attained; both also in Lean) | 1/1440 = 0.069%, largest found (SEARCHED) |
| wave Courant number, which PyClaw controls | 0.95%, largest found, data of one sign (SEARCHED) | 1.9%, largest found (SEARCHED) |

So for minmod, with speeds measured by lam, the overshoot is at most 0.035% of max|u|. With the wave Courant number it is
larger, about one percent, on data with a one-cell peak (0.813, 1.352, 0.816, 0.280, 0.14, 0.14), where max|u| is well above
every |s_j|. For data of both signs the range excess at a given wave Courant number can be far larger; see the 5/2 example
in the next section. Each search is 12 hill climbs of 2500 moves on 5 to 8 cells, two of them started near the best data known; a longer search
could find more. PyClaw controls the wave Courant number and not lam, and does not claim either property at 0.9, so this
is not a bug report.

## The wave Courant number

**It cannot replace lam in (R)** (EXACT CHECK):

- Periodic [-1, 2, -1, 0], minmod, fix off, wave Courant number 7/8 (nu = 7/4, lam = 7/2): the result is
  [-1, -5/8, 5/2, -7/8]. A cell reaches 5/2, above every old cell, while the total variation falls from 8 to 7.
  That a wave Courant number of at most L is not enough for (R), fix off, is also proved in Lean, with these data
  (`changed_speed` in [exact-limit-lean/RESULTS.md](exact-limit-lean/RESULTS.md)).
- Periodic [1, -1], fix on: both wave speeds are 0, so the wave Courant number is 0 at every step size. At nu = 10 the
  result is [-4, 4]. Both (R) and (T) fail, so with the fix on no bound on the wave Courant number is enough.

**Both are first-order effects.** In these two examples the limited correction is zero at every interface, so the first-order step
gives the same values, for limiters 1 to 4, fix off and on (EXACT CHECK). The cause is how the speed is measured, not the
limiter and not the first-order scheme. (l + r)/2 is the true speed of a shock between l and r, but the edges of a rarefaction
move at l and r. In [-1, 2, -1, 0] the jumps -1 to 2 and -1 to 0 are rarefactions with largest edge speeds 2 and 1, and both are
reported as 1/2. [1, -1] has one rarefaction, with edges at -1 and 1, reported as 0. If rarefactions are measured by their edge
speeds, the wave Courant number of periodic non-constant data equals nu max|u|: no speed exceeds max|u|, and it is reached
where |u| is largest, since a positive maximum has a jump up to it and a negative minimum a jump up from it (PROVED BY HAND).

The size at wave Courant number 9/10, on one example, not a maximum: nu = 9/5 on [-1, 2, -1, 0] gives a cell 13/5, against an
old maximum of 2, with the fix off or on. With the fix on the total variation goes from 8 to 10 (EXACT CHECK).

**Total variation with the fix off**, the setting of `SCOPE.md`. The family above has two neighbouring cells equal to 1,
so its wave Courant number is nu as well. Hence (T) can fail just above L for each of the five limiters. PROVED BY HAND.
That (T) fails on this family is also proved in Lean (`not_above` in [exact-limit-lean/RESULTS.md](exact-limit-lean/RESULTS.md));
that its wave Courant number is nu is not.

At L itself, `SCOPE.md` section 2 proves (T) for limiters with phi(r)/r = phi(1/r). This holds for minmod, MC, van Leer and
textbook superbee. So for these four the exact limit in the wave Courant number is again L: 7/8 for minmod, 3/4 for the
other three. PROVED BY HAND (that proof plus the family). There is no Lean theorem for this exact limit. Lean has the
sufficient half for limiters with that symmetry (`lean/PhysVerify/BurgersOrder2.lean`, applied there to minmod and MC only),
and the failure of (T) on the family as above.

PyClaw 5.15.0's Python superbee has no such symmetry, and the coefficient bound does fail for it. On the periodic data
[0, 305, 195, -1695, 695, 705, 795, 705, 300]/1000 at wave Courant number 3/4, max(C_j + D_j) = 413/400 > 1 (textbook
superbee: 159999/160000). The total variation still falls, from 5.59 to 4.445. The script's 4000 seeded data sets at 3/4,
340 of them with a coefficient sum above 1, show no rise. So for this limiter: (T) can fail just above 3/4 (PROVED BY
HAND, in Lean only as far as said above); at 3/4 it is SEARCHED, not proved.

## Prior art

SEARCHED: 14 web searches (exact or sharp CFL limits of flux-limited Lax-Wendroff and wave-propagation schemes for
nonlinear equations; 7/8 and 3/4 as bounds; work citing Sweby or Goodman and LeVeque), and the reading below. This is not
proof that no such result is published.

| source | read | condition it gives |
|---|---|---|
| J. B. Goodman, R. J. LeVeque, SIAM J. Numer. Anal. 25 (1988) 268-284 | in full | a different scheme, with a piecewise linear flux. p.273: "We require, of course, that the Courant number be less than one"; the Courant number is (k/h) max\|f'(u)\| (p.270). p.275: "It is possible to show that the method remains TVD even near sonic points ... We omit the details." Sufficient; nothing on sharpness |
| P. K. Sweby, SIAM J. Numer. Anal. 21 (1984) 995-1011 | in part (parts of pp.1006-1009 unreadable in our copy) | (3.24), p.1003: "sup(λ\|f′(ξ)\|) ≤ (2/(2+Φ)) μ ≤ 2/3 in order to guarantee that it is TVD"; away from sonic points "the scheme is TVD for Φ up to 2 under the original CFL condition" (μ ≤ 1). Sufficient |
| R. J. LeVeque, *Finite Volume Methods for Hyperbolic Problems* (2002), section 12.8 | pp.235-237 | PyClaw's step, TVD for monotone data and f' of one sign when "(Δt/Δx) max\|f′(q)\| < 1/2 (12.23)", which "can also be relaxed to the usual CFL limit of 1 with some modification of the method" (p.236). Sufficient, restricted |
| A. Harten, J. Comput. Phys. 49 (1983) | 1982 report version only, in part (searched) | Lemma 3.1: first-order scheme, λ max\|a\| ≤ μ ≤ 1; Lemma 3.4: his second-order scheme "is TVNI under the same CFL restriction". A different scheme; sufficient |
| S. Osher, S. Chakravarthy, SIAM J. Numer. Anal. 21 (1984) | preprint NASA CR-172218, in part (searched) | semi-discrete, so no step limit |
| Tang, arXiv 2606.24186v2 (2026) | in full | Lemma 4.1 restates Sweby's 2/3; nothing on sharpness |
| Dubey, EJDE Conf. 20 (2013); Dubey and Biswas, arXiv 1503.03239 | in part (searched) | unlimited Lax-Wendroff and Beam-Warming on restricted ratios r. No limit for a limited scheme |
| R. J. LeVeque, J. Comput. Phys. 131 (1997) 327-353 | in full (*) | PyClaw's step: sections 2.4-2.5, (18), (19), (22), pp.331-333. After (11), p.329, first-order Godunov "is typically stable for Courant numbers up to 1". No TVD or range condition for the limited step |
| N. Jiang, Methods Appl. Anal. 16 (2009) 403-422, van Leer's limiter, fully discrete | in full (*) | a different scheme: its ratio (2.6) compares weighted flux differences. Local CFL numbers at most 1 are assumed throughout (p.406). Corollary 2.4, (2.18), p.411: ν⁺ - ν⁻ ≤ 2/(2+Φ), together with (2.19) and (2.20) at extrema, is sufficient for "extremum traceable". Theorem 3.8, p.415: convergence for van Leer's limiter and convex f if the CFL number is "sufficiently small", no value |
| Chen, Liu, Math. Comp. 66 (1997), convergence of high-resolution difference schemes | in full (*) | Lax-Wendroff with added viscosity, no limiter of our kind. p.1028: "Such a scheme does not have a TVD property". Theorem 3.1, p.1031: convergence for "suitably small" CFL number, no value |
| F. Kemm, Int. J. Numer. Meth. Fluids 67 (2011) 404-440, comparison of TVD limiters | in full (*) | linear advection: a CFL-dependent sufficient TVD condition, (17), pp.410-411. p.427 says the results cannot answer the question for genuinely nonlinear waves |
| D. Zhang et al., J. Comput. Phys. 302 (2015) 114-154, review of TVD schemes | in full (*), accepted manuscript | linear advection: the coefficient and a sufficient TVD condition, (15)-(20); CFL at most 2/3 for each Runge-Kutta stage if the limiter is 1 at ratio 1, (62) |
| Morton, reference [332] of LeVeque (2002), pointed to on p.237 | **not obtained** | - |

(*) Update of 2026-12-27: read in full by a language-model reader; the statements used were checked on the page images. None of
these five gives an exact limit for a nonlinear equation, and none contradicts ours.

Credit: the incremental form and its lemma are Harten's. LeVeque's section 12.8 gives the TVD property of this step up
to 1/2 for monotone data and f' of one sign.

**Why Sweby's condition is not ours.** Sweby's ratio r compares limited flux differences, which carry the wave speeds, so his
correction at an interface scales with that interface's own speed. PyClaw's r compares the jumps alone. The correction
coming from a neighbour then scales with the neighbour's k, which reaches 1/8 when the neighbour's Courant number is 1/2,
whatever the speed at the interface itself. That is the P/8 in L.

## Not covered

- Other equations, systems, source terms, non-uniform grids, other PyClaw limiters, and the Fortran kernel (we ran only
  the Python one).
- Floating-point rounding. All checks and Lean theorems are in exact arithmetic.
- Why min(r^2, 1) converges more slowly near its limit, and its accuracy on other data.
- The exact limit of limiters that are not cut at r <= 0, with the entropy fix on. For entry 7 of PyClaw's Python table we
  know only that it is below 87/100; that it is above 0 is searched, not proved.
- In Lean: the line with finite total variation, many steps, the bound
  attained by limiters other than minmod, the exact limit in the wave Courant number, the other examples of that
  section and the rarefaction argument. These rest on the hand proofs and exact checks here. (`SCOPE.md`'s sufficient
  bound, fix off, is in `lean/PhysVerify/BurgersOrder2.lean`.)
- The exact size of the TV rise above L, and the exact range excess at a given wave Courant number.
- PyClaw 5.15.0's Python superbee at wave Courant number exactly 3/4 (searched only).
- Convergence to the entropy solution: (R) and (T) do not give it.
