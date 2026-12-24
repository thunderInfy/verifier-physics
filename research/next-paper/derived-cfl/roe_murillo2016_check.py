"""Calculations behind section 7 of ROE_PRIOR_ART.md (g = 1). They are ours, not the paper's.

Run: uv run --no-project --with sympy==1.13.3 python research/next-paper/derived-cfl/roe_murillo2016_check.py
"""
from fractions import Fraction as Q

import sympy as sp

t, c = sp.symbols("t c")

# Restriction (214), dt <= h_R dx / d(hu), as a state CFL number: S h_R / d(hu). Take h_R = 1, a = sqrt(h_L) and
# r = sqrt((a^2 + 1)/2), the Roe sound speed. On the edge of the supercritical wet data (first Roe speed 0, v_R - v_L =
# 2(a + 1)) one gets v_L = r - 2, v_R = 2a + r, and, for v_L < 0, S = v_R + 1.
a = (2*t**2 - 4*t + 1)/(2*t**2 - 1)          # all rational points of 2r^2 = a^2 + 1 but one
r = sp.cancel(1 + t*(a - 1))
vL, vR = r - 2, 2*a + r
assert sp.cancel(2*r**2 - a**2 - 1) == 0
assert sp.cancel((a*vL + vR)/(a + 1) - r) == 0       # first Roe speed is 0
f = sp.cancel((vR + 1)/(vR - a**2*vL))
num, den = sp.fraction(f)

# A stationary value c of f makes num - c den have a double root in t.
cubic = 864*c**3 - 1161*c**2 + 738*c - 343
disc = sp.Poly(sp.discriminant(sp.expand(num - c*den), t), c)
assert not disc.is_zero and sp.rem(disc, sp.Poly(cubic, c)).is_zero
print("discriminant:", sp.factor(disc.as_expr()))
for z in sp.Poly(sp.numer(sp.together(sp.diff(f, t))), t).nroots(30):
    vals = [sp.N(q.subs(t, z), 15) for q in (a, r, vL, vR, f)] if z.is_real and abs(2*z**2 - 1) > 1e-9 else None
    if vals:
        print("stationary a, r, v_L, v_R, c:", vals)
        aa, rr, lo, hi, _ = vals
        print("  Roe middle depth:", (aa**2 + 1)/2 - aa*(hi - lo)/(2*rr))
print("root of the cubic:", [z for z in sp.Poly(cubic, c).nroots(20) if z.is_real])

# Unmodified Roe, equal depths 1, velocities -1, 5/2, -1: both faces wet and subcritical, step at wave CFL 1.
def flux(vl, vr):
    u, d = (vl + vr)/2, (vr - vl)/2
    return u - (abs(u + 1) - abs(u - 1))*d/2, abs(u) + 1, 1 - d      # depth flux, largest wave speed, middle depth


v = (Q(-1), Q(5, 2), Q(-1))
(F1, s1, m1), (F2, s2, m2) = flux(v[0], v[1]), flux(v[1], v[2])
dt = 1/max(s1, s2)
h = 1 - dt*(F2 - F1)
assert h < 0 and v[1] - v[0] < 4
print("middle depths", m1, m2, "| dt/dx", dt, "| state CFL", dt*(max(map(abs, v)) + 1), "| new depth", h)
