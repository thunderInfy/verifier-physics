# The exact step limits when the flux is any function

[EXACT_LIMIT.md](EXACT_LIMIT.md) is about Burgers' equation. This note is about `u_t + f(u)_x = 0` with any function f, for
the same order-2 step with the entropy fix off. We ask only one thing of f, a number C with

    nu |f(x) - f(y)| <= C |x - y|   for all x and y,   where nu = dt/dx.

So C bounds the Courant number at every interface. The question is how large C may be. Two properties are studied, for one
step, on periodic cells, in exact arithmetic:

- (R) every new cell lies between the smallest and the largest of its three old cells;
- (T) the total variation does not rise.

"The limit" is the largest C for which the property holds for every number of cells, every nu > 0, every f with the bound C
and all data. One fixed flux can have a larger limit.

## The statements

The limiter phi is in the class of EXACT_LIMIT.md: phi(r) = 0 for r <= 0, and 0 <= phi(r) <= min(2, P r) for r > 0, with
0 < P <= 2. Write p(r) = phi(r)/r and k(c) = c (1 - c)/2.

1. (R) holds for all fluxes exactly when C + p(rho)/8 <= 1 for all rho > 0. Call this the range condition.
2. (T) holds for all fluxes exactly when the range condition holds and, for all r > 0 and rho > 0,
   C + p(1/r)/8 + p(rho)/8 - 2 k(C) phi(r) <= 1.
3. If only convex fluxes are allowed, the condition for (R) is the same. For (T) the second part becomes
   C + p(1/r)/8 + k(C) (p(rho) - 2 phi(r)) <= 1.
4. If phi(r)/r = phi(1/r) for r > 0, the range condition implies the condition in 3. Then convex fluxes have one limit for
   both properties. Minmod, MC, van Leer and superbee are symmetric in this way.
5. Statement 4 is false for the whole class. Take phi(r) = r on (0, 1] and 0 elsewhere, and C = 7/8. Then (R) holds for
   every flux, and (T) fails for some convex flux.

The bound on f is asked for all x and y, and f(x) = x^2/2 does not satisfy it on the whole line. But the step reads f only at
the cell values, and the proof uses the bound only there. So statements 1 to 3 stay true if the bound is asked only between
any two cell values of the data. For Burgers a bound nu |u_j| <= C on the data gives this. This is proved in Lean.

## The limits

| limiter | (R), all fluxes or convex ones | (T), all fluxes | (T), convex fluxes |
|---|---|---|---|
| minmod | 7/8 | sqrt(3)/2 = 0.866025... | 7/8 |
| van Leer | 3/4 | 3/4 | 3/4 |
| MC, superbee | 3/4 | 3/4 | 3/4 |
| Koren | 3/4 | 3/4 | 3/4 |
| min(1, 2r), "superbee" in PyClaw's Python table | 3/4 | sqrt(2)/2 = 0.707107 (rounded) | 3/4 |
| min(r^2, 1) | 7/8 | 0.845152..., where (7/8 - C) C (1 - C) = 1/256 | 7/8 |
| min(r/2, 1) | 15/16 | (sqrt(23) - 3)/2 = 0.897916... | 15/16 |
| r on (0, 1], else 0 | 7/8 | 3/4 | (3 - sqrt(2))/2 = 0.792893... |

So for minmod, between 0.866... and 7/8, one step keeps the range on all data and can still raise the total variation. With a
convex flux this cannot happen.

## Why it is true

**Range, enough.** Look at one cell and its two jumps, A on the left and B on the right.
If both waves go the same way, the new value is the old one moved towards the upwind neighbour by a fraction of that jump.
The fraction is at most C + p/8.
If both waves go into the cell and the cell is a local extremum, the two moves add up. Then the flux bound between the two
outer cells limits the sum. The two interface speeds alone would not be enough.
If both waves leave the cell, only the corrections act, and they are small.

**Range, not above.** Take falling data with a jump rho at speed C and then a jump 1 at speed 1/2. If C + p(rho)/8 > 1, the
cell between them passes its left neighbour. The smallest value survives, so (T) fails too.

**Total variation, enough.** We use Harten's incremental form. For each jump, the coefficients that act on it must be at
least 0 and add up to at most 1.
The usual coefficients give a limit that is too small, 0.8229 for minmod.
The reason is a cell with a wave leaving on each side. Two corrections act there, with opposite signs, and the usual form
counts them separately. We count only their difference, once per cell.

**Total variation, not above.** Take jumps r, 1 and 1/rho with speeds -1/2, C and 1/2, and equal cells on both sides. If the
second condition fails, the middle jump changes sign while both extreme values survive.

**Convex fluxes.** The speeds are now ordered like the values. Next to a jump with a wave leaving on its left, the wave ahead
is at least as fast. For c >= 1/2, k falls, so the correction ahead has the factor k(C) and not 1/8. The data for "not above"
use speeds -1/2, C and C.

## What is proved and what is tested

In Lean, in [AnyFlux.lean](exact-limit-lean/AnyFlux.lean), over any linearly ordered field: statements 1 to 5; that the step
with f(x) = x^2/2 is the Burgers step of the other modules; the (T) limits over all fluxes for minmod, MC, van Leer, superbee,
Koren and min(1, 2r); and the limit 7/8 for minmod with convex fluxes. Also in Lean: statements 1 to 3 with the bound on f
only between cell values, and Burgers with a bound on nu |u_j| as a case. For Burgers this gives only "enough"; the exact
limits are in EXACT_LIMIT.md. [RESULTS.md](exact-limit-lean/RESULTS.md) quotes the theorems and describes the run.

By hand: every other number in the table. Each is the solution of the inequality above for one limiter.

Tested: [any_flux.py](any_flux.py) has its own step in fractions. For every row except MC and superbee, the data of the
proof fail 1/1000 above each limit. 1/1000 below, the data of the proof and random data all pass. With f(x) = x^2/2 its
step agrees with the vendored PyClaw code.

## Not covered

- The entropy fix on.
- One fixed flux, where the limit can be larger. For Burgers with minmod and a bound on nu |u_j|, (T) holds up to 7/8.
- Limiters that are not 0 for r <= 0.
- Systems, several steps with a changing dt, other boundary conditions, and floating-point arithmetic.

## Prior work

We did not find these limits in the works we read. The three closest are:

- Jameson and Lax (1986), "Conditions for the construction of multi-point total variation diminishing difference schemes",
  Appl. Numer. Math. 2, 335-345, Theorem E. The "enough" half of (T) uses this kind of condition: write the new differences in
  terms of the old ones and ask for non-negative coefficients. The method is not ours. The theorem as printed says "if". The
  Corrigendum (Appl. Numer. Math. 3, 1987, p. 289) says that the conditions in Theorems A and C of that paper are necessary
  only in the linear case, not in the nonlinear case. The Corrigendum does not mention Theorem E. In our reading, Theorem E
  follows from the "enough" half of Theorem A. Our result depends on neither: its "enough" half has its own Lean proof, and
  its "not above" half comes from data on which the step fails.
- Tadmor (1984), "The large-time behavior of the scalar, genuinely nonlinear Lax-Friedrichs scheme", Math. Comp. 43, 353-368,
  Lemma 2.2 and Corollary 2.3. This is the closest of the works we read. It has an exact condition for three-point conservative
  schemes: keeping monotone data monotone, not raising the total variation, and lam |df/dv| <= Q <= 1 are equivalent (in
  the notation of that paper). The necessity part uses data with one nonzero jump. On such data our limiter is 0 and the step
  is first order, so one gets only C <= 1.
- Osher and Tadmor (1988), "On the convergence of difference approximations to scalar conservation laws", Math. Comp. 50,
  19-51, sections 3 and 4. It has five-point second-order schemes for any scalar flux, with a sufficient Courant limit of 2/3
  for the Engquist-Osher, Godunov and Roe-Murman schemes. The authors say that it can be improved (Remarks 4.4 and 4.8), and
  (4.12) gives a better one. We read only the part on total variation (sections 1 to 4), not the part on entropy.
