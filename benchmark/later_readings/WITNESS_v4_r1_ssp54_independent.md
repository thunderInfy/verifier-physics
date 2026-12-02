# Set 4: an independent computation of C for r1, ssp54-printed-coefficient

Date: 2026-12-02.

`benchmark/later_readings/PRINTED_ROUNDING_v4.md` records, for reader `r1`, spec `ssp54-printed-coefficient` (printed
value 1.508, verdict `REFUTED`), the pinned checker's enclosure of C, computed by its Shu-Osher-form method:
`lo <= C < hi` with C ~ 1.508180. This file recomputes C by a different method (the radius of absolute monotonicity of
the Butcher form), with a script written from the definition in the literature, Python `fractions` only, no numpy, no
sympy and no `physverify` import. It is a diagnostic: it decides no label and changes no record.

## Inputs

- `benchmark/later_readings/specs_v4_r1.json` on main (commit `9741556`): sha256
  `d324b187c44050591f54f563deca4633bd0810a331b032b3c90703776dc6ee9d`, the hash in `PRINTED_ROUNDING_v4.md`.
- The pinned enclosure `[lo, hi)` is typed into the script by hand from `PRINTED_ROUNDING_v4.md`.
- The script below, sha256 `6e1bd2fbb4b0615bb733e18c0b7e124dc6e6770b1fa5d35735b18967cc8aae0f` (run as
  `python3 -I /tmp/w0444/ssp54_independent.py benchmark/later_readings/specs_v4_r1.json`, Python 3.12.3).

## Method and citation

The spec gives the method only in Shu-Osher form (`alpha`, `beta`, five stages). The script reads the decimal strings
exactly as `Fraction`s and converts to Butcher form exactly: with `u_0 = u_n`,
`u_i = sum_{k<i} (alpha_ik u_k + dt beta_ik F(u_k))` and `u_{n+1} = u_5`, write
`u_k = u_n + dt sum_j Khat[k][j] F(u_j)`; since each row of `alpha` sums to 1 (asserted exactly; it holds for all five
printed rows), `Khat[i] = sum_k alpha_ik Khat[k] + beta_ik e_k`. Then `A` is the top-left 5 x 5 block of `Khat`, `b` is
its last row, and `Khat` is the matrix `K = [[A, 0], [b^T, 0]]`. The conversion is tested on SSPRK(3,3).

The radius of absolute monotonicity (Kraaijevanger, "Contractivity of Runge-Kutta methods", BIT 31 (1991) 482-528;
also Ferracina and Spijker, SIAM J. Numer. Anal. 42 (2004) 1073-1093):

    R(A, b) = sup{ r : for every t in [0, r], (I + tK) is invertible, t K (I + tK)^{-1} >= 0
                   and t K (I + tK)^{-1} e <= e }   (entrywise, e = (1, ..., 1)^T).

This is the form stated as the definition in Loczi and Ketcheson, "Rational functions with maximal radius of absolute
monotonicity", LMS J. Comput. Math. 17 (2014), arXiv:1303.6651, section 1. We did not check an equation number in
Kraaijevanger's paper itself, so we cite the definition from that later statement. For r > 0 the first condition is the
brief's `K (I + rK)^{-1} >= 0`; the e-condition is the same as in the brief. Kraaijevanger shows the set of r satisfying
the conditions is an interval [0, R], so the script tests the conditions at single points and bisects. For an explicit
method K is strictly lower triangular, so `I + rK` is invertible for all r and `(I + rK)^{-1} = sum_{m=0}^{5} (-rK)^m`
exactly. Bisection over dyadic rationals from [0, 16) stops at width < 10^-13; at the end `r_lo` satisfies every
condition exactly and `r_hi` fails one, both re-checked.

This differs from the pinned routine, which (per its output) searches for an admissible Shu-Osher form with ratio C
and a class witness above C; here no Shu-Osher form is optimised, only the Butcher matrix is tested.

## The script

```python
"""Radius of absolute monotonicity R(K) of an explicit Runge-Kutta method, exact (fractions only).

Definition used (Kraaijevanger, "Contractivity of Runge-Kutta methods", BIT 31 (1991) 482-528; in the form of
Ferracina and Spijker, "Stepsize restrictions for the total-variation-diminishing property in general Runge-Kutta
methods", SIAM J. Numer. Anal. 42 (2004) 1073-1093, and Gottlieb, Ketcheson and Shu, "Strong Stability Preserving
Runge-Kutta and Multistep Time Discretizations", World Scientific 2011, ch. 3):

    K = [[A, 0], [b^T, 0]]   ((s+1) x (s+1)),  e = (1, ..., 1)^T,
    R(K) = sup{ r >= 0 : (I + rK) invertible, K (I + rK)^{-1} >= 0, r K (I + rK)^{-1} e <= e }  (entrywise).

The feasible set of r is the interval [0, R] (Kraaijevanger 1991), so bisection is valid. For an explicit method K is
strictly lower triangular, hence nilpotent, I + rK is invertible for every r and (I + rK)^{-1} = sum_m (-rK)^m exactly.

Usage: python3 -I ssp54_independent.py <specs_v4_r1.json>
"""
import json
import sys
from fractions import Fraction as Fr


def matmul(X, Y):
    n, m, p = len(X), len(Y), len(Y[0])
    return [[sum((X[i][k] * Y[k][j] for k in range(m)), Fr(0)) for j in range(p)] for i in range(n)]


def eye(n):
    return [[Fr(int(i == j)) for j in range(n)] for i in range(n)]


def butcher_K(A, b):
    s = len(b)
    K = [[Fr(0)] * (s + 1) for _ in range(s + 1)]
    for i in range(s):
        for j in range(s):
            K[i][j] = Fr(A[i][j])
    for j in range(s):
        K[s][j] = Fr(b[j])
    return K


def feasible(K, r):
    """True iff r satisfies all three conditions exactly; also returns the first failing condition."""
    n = len(K)
    for i in range(n):
        for j in range(i, n):
            assert K[i][j] == 0, "not explicit"
    # (I + rK)^{-1} = sum_{m=0}^{n-1} (-rK)^m (K nilpotent of index <= n)
    inv, P = eye(n), eye(n)
    mrK = [[-r * x for x in row] for row in K]
    for _ in range(n - 1):
        P = matmul(P, mrK)
        inv = [[inv[i][j] + P[i][j] for j in range(n)] for i in range(n)]
    M = matmul(K, inv)
    for i in range(n):
        for j in range(n):
            if M[i][j] < 0:
                return False, f"K(I+rK)^-1 [{i}][{j}] = {float(M[i][j]):.3e} < 0"
    for i in range(n):
        if r * sum(M[i], Fr(0)) > 1:
            return False, f"r (K(I+rK)^-1 e)[{i}] = {float(r * sum(M[i], Fr(0))):.6f} > 1"
    return True, "ok"


def radius(K, hi=Fr(16), width=Fr(1, 10**13)):
    lo = Fr(0)
    ok, _ = feasible(K, lo)
    assert ok, "r = 0 must be feasible"
    ok, why = feasible(K, hi)
    assert not ok, "start hi is feasible"
    while hi - lo >= width:
        mid = (lo + hi) / 2
        if feasible(K, mid)[0]:
            lo = mid
        else:
            hi = mid
    assert feasible(K, lo)[0] and not feasible(K, hi)[0]
    return lo, hi, feasible(K, hi)[1]


def shu_osher_to_butcher(alpha, beta):
    """u_0 = u_n; u_i = sum_{k<i} (alpha_ik u_k + dt beta_ik F(u_k)), i = 1..s; u_{n+1} = u_s.
    Writing u_k = u_n + dt sum_j Khat[k][j] F(u_j) and using sum_k alpha_ik = 1:
    Khat[i] = sum_k alpha_ik Khat[k] + beta_ik e_k. Then A = Khat[0..s-1][0..s-1], b = Khat[s][0..s-1]."""
    s = len(alpha)
    Kh = [[Fr(0)] * (s + 1) for _ in range(s + 1)]
    for i in range(1, s + 1):
        ra, rb = [Fr(x) for x in alpha[i - 1]], [Fr(x) for x in beta[i - 1]]
        assert len(ra) == i and len(rb) == i
        assert sum(ra) == 1, f"row {i} of alpha sums to {sum(ra)}"
        for k in range(i):
            for j in range(s + 1):
                Kh[i][j] += ra[k] * Kh[k][j]
            Kh[i][k] += rb[k]
    A = [row[:s] for row in Kh[:s]]
    b = Kh[s][:s]
    return A, b


def sanity():
    h, t, z = Fr(1, 2), Fr(1, 4), Fr(0)
    cases = {
        "forward Euler": ([[z]], [Fr(1)], 1),
        "SSPRK(2,2)": ([[z, z], [Fr(1), z]], [h, h], 1),
        "SSPRK(3,3)": ([[z, z, z], [Fr(1), z, z], [t, t, z]], [Fr(1, 6), Fr(1, 6), Fr(2, 3)], 1),
        "classical RK4": ([[z] * 4, [h, z, z, z], [z, h, z, z], [z, z, Fr(1), z]],
                          [Fr(1, 6), Fr(1, 3), Fr(1, 3), Fr(1, 6)], 0),
    }
    good = True
    for name, (A, b, want) in cases.items():
        lo, hi, why = radius(butcher_K(A, b))
        ok = lo <= want < hi if want > 0 else (lo == 0 and hi < Fr(1, 10**12))
        good &= ok
        print(f"sanity {name}: R in [{float(lo):.15f}, {float(hi):.15f}), expected {want}: {'PASS' if ok else 'FAIL'}"
              f"  (at r_hi: {why})")
    # SSPRK(3,3) also via its Shu-Osher form, to test the conversion
    A, b = shu_osher_to_butcher([["1"], ["3/4", "1/4"], ["1/3", "0", "2/3"]],
                                [["1"], ["0", "1/4"], ["0", "0", "2/3"]])
    ok = A == [[z, z, z], [Fr(1), z, z], [t, t, z]] and b == [Fr(1, 6), Fr(1, 6), Fr(2, 3)]
    good &= ok
    print(f"sanity SSPRK(3,3) Shu-Osher -> Butcher conversion: {'PASS' if ok else 'FAIL'}")
    assert good, "sanity failed"


def main():
    sanity()
    spec = json.load(open(sys.argv[1]))["specs"]["ssp54-printed-coefficient"]
    so = spec["claims"]["ssp_coefficient"]["method"]["shu_osher"]
    A, b = shu_osher_to_butcher(so["alpha"], so["beta"])
    print("Butcher form (exact):")
    for i, row in enumerate(A):
        print(f"  A[{i}] =", [str(x) for x in row[:i]])
    print("  b    =", [str(x) for x in b])
    print("  b decimals:", [f"{float(x):.15f}" for x in b])
    print("  sum b =", sum(b), "; c =", [f"{float(sum(r)):.15f}" for r in A])
    lo, hi, why = radius(butcher_K(A, b))
    print("r_lo =", lo)
    print("r_hi =", hi)
    print(f"r_lo ~ {float(lo):.15f}, r_hi ~ {float(hi):.15f}, width = {hi - lo} ~ {float(hi - lo):.3e}")
    print("first failing condition at r_hi:", why)
    pin_lo = Fr(15276479155009490048931719458470601141791155039571,
                10129081844847217518661850253203703983563222286336)
    pin_hi = Fr(30552958310018980098414783370904308497403864916145,
                20258163689694435037323700506407407967126444572672)
    print("overlap with pinned [lo, hi):", max(lo, pin_lo) < min(hi, pin_hi))
    print("pinned enclosure inside [r_lo, r_hi):", lo <= pin_lo and pin_hi <= hi)
    print(f"max distance between the two enclosures: {float(max(abs(hi - pin_lo), abs(pin_hi - lo))):.3e}")
    p, bound = Fr(1508, 1000), Fr(1, 2000)
    for name, x in (("r_lo", lo), ("r_hi", hi)):
        d = abs(x - p)
        print(f"|{name} - 1.508| = {float(d):.10e} <= 5e-4: {d <= bound}")


if __name__ == "__main__":
    main()
```

## Full output

```
sanity forward Euler: R in [1.000000000000000, 1.000000000000057), expected 1: PASS  (at r_hi: r (K(I+rK)^-1 e)[1] = 1.000000 > 1)
sanity SSPRK(2,2): R in [1.000000000000000, 1.000000000000057), expected 1: PASS  (at r_hi: K(I+rK)^-1 [2][0] = -2.842e-14 < 0)
sanity SSPRK(3,3): R in [1.000000000000000, 1.000000000000057), expected 1: PASS  (at r_hi: K(I+rK)^-1 [2][0] = -1.421e-14 < 0)
sanity classical RK4: R in [0.000000000000000, 0.000000000000057), expected 0: PASS  (at r_hi: K(I+rK)^-1 [2][0] = -1.421e-14 < 0)
sanity SSPRK(3,3) Shu-Osher -> Butcher conversion: PASS
Butcher form (exact):
  A[0] = []
  A[1] = ['39175222657189/100000000000000']
  A[2] = ['4353381925223375589733704317/20000000000000000000000000000', '368410593050371/1000000000000000']
  A[3] = ['1653841733156212005646745364788898843464249/20000000000000000000000000000000000000000000', '139958502191895367785698652487/1000000000000000000000000000000', '125945887135847/500000000000000']
  A[4] = ['339831418185573847156939317943415554739823239326666715533/5000000000000000000000000000000000000000000000000000000000', '28758674626157893908476036216481442938120179/250000000000000000000000000000000000000000000', '25879362324673203996868049299/125000000000000000000000000000', '544974750228521/1000000000000000']
  b    = ['183514845105983158536173599000449704965964231908067553360975438113465461/1250000000000000000000000000000000000000000000000000000000000000000000000', '15530181840311005108954934862026716529845112768866077311243/62500000000000000000000000000000000000000000000000000000000', '3258088447874398909702493145562474729402283/31250000000000000000000000000000000000000000', '68609725225337535615866076657/250000000000000000000000000000', '113003741618453/500000000000000']
  b decimals: ['0.146811876084787', '0.248482909444976', '0.104258830331981', '0.274438900901350', '0.226007483236906']
  sum b = 1249999999999999395182702405348483024738957807285389099585835438113465461/1250000000000000000000000000000000000000000000000000000000000000000000000 ; c = ['0.000000000000000', '0.391752226571890', '0.586079689311540', '0.474542363121400', '0.935010630967653']
r_lo = 26532184013823/17592186044416
r_hi = 25910335951/17179869184
r_lo ~ 1.508180049189775, r_hi ~ 1.508180049189832, width = 1/17592186044416 ~ 5.684e-14
first failing condition at r_hi: K(I+rK)^-1 [3][0] = -2.628e-31 < 0
overlap with pinned [lo, hi): True
pinned enclosure inside [r_lo, r_hi): True
max distance between the two enclosures: 5.474e-14
|r_lo - 1.508| = 1.8004918978e-04 <= 5e-4: True
|r_hi - 1.508| = 1.8004918983e-04 <= 5e-4: True
```

## Results

- Sanity tests (run first, all PASS): forward Euler R in [1, 1 + 5.7e-14), SSPRK(2,2) and SSPRK(3,3) the same,
  classical RK4 R in [0, 5.7e-14) (r = 0 feasible, every tested r > 0 fails), SSPRK(3,3) Shu-Osher to Butcher
  conversion exact.
- Butcher form of the printed method: b ~ (0.146811876084787, 0.248482909444976, 0.104258830331981,
  0.274438900901350, 0.226007483236906). Because the coefficients are printed to 15 digits, sum b is not exactly 1
  (it is 1 - 6.05 x 10^-16); the radius is computed for the method exactly as printed, as the pinned routine does.
- r_lo = 26532184013823/17592186044416 ~ 1.508180049189775 (satisfies all conditions exactly)
- r_hi = 25910335951/17179869184 ~ 1.508180049189832 (fails: entry [3][0] of K(I + r_hi K)^{-1} is ~ -2.6 x 10^-31)
- width 1/17592186044416 ~ 5.7 x 10^-14.

## Comparison with the pinned enclosure

- The pinned enclosure [lo, hi) (width ~ 2.7 x 10^-20) lies inside [r_lo, r_hi): the two overlap, and every point of
  one is within 5.5 x 10^-14 of every point of the other, far below the 10^-10 mismatch threshold.
- The binding condition at r_hi is entry [3][0] (row of stage 3, column of stage 0); the pinned routine lists P_30,
  P_31, P_40, P_41 as binding entries, consistent with this.
- |r_lo - 1.508| ~ 1.8004918978 x 10^-4 and |r_hi - 1.508| ~ 1.8004918983 x 10^-4, both <= 5 x 10^-4 (exact
  `Fraction` comparisons in the script), matching the 1.800492 x 10^-4 of `PRINTED_ROUNDING_v4.md`.

## Decision

The verdict `REFUTED` and the label `printed_rounding` stand as recorded; this file adds an independent computation
only.
