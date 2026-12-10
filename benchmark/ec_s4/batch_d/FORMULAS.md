# Batch D formula sheet: entropy pairs and published two-point fluxes

Input sheet for the author of batch D (decision: `benchmark/prereg/20261210T153143Z-ec-s4-batch-d-decision.md`).
The entropy pairs are copied from section M3 of `benchmark/prereg/20261210T024834Z-ec-s4-prereg-m-n.md`; that section
is the definition, this sheet only writes it out in full. Every flux below was checked by us numerically (60 digits,
random admissible states, 1D/2D/3D, non-unit normals): the three EC Euler fluxes and the Burgers
flux satisfy both conditions of section 3 to about 1e-53; the two non-EC references fail Tadmor's condition by
order 1e6 or more.

## 1. Notation

- Two states, left L and right R (in code usually `u_ll`, `u_rr`).
- Arithmetic mean: {{a}} = (a_L + a_R)/2.
- Logarithmic mean of two positive numbers: a^ln = (a_L - a_R) / (ln a_L - ln a_R) for a_L != a_R, extended
  continuously by a^ln = a_L when a_L = a_R. Its reciprocal 1/a^ln = (ln a_L - ln a_R)/(a_L - a_R), extended by
  1/a_L. In code these are usually helpers `ln_mean(x, y)` and `inv_ln_mean(x, y)`; a floating-point implementation
  needs a series (or another formula) near x = y, because the quotient is 0/0 there.
- Direction: either an integer orientation i (the flux in coordinate direction x_i) or a normal vector n
  (d components, NOT assumed to be of unit length). The flux in direction n is linear in n; orientation i is the
  special case n = e_i. Below, for any vector a, a_n = a . n.
- gamma > 1 is the ratio of specific heats, a parameter (in code a field of the equations struct).

## 2. Systems and entropy pairs (section M3)

### Compressible Euler, ideal gas, d = 1, 2, 3

- Primitive variables: density rho > 0, velocity w = (w1, ..., wd) (any real values), pressure p > 0.
- Conserved variables: u = (rho, rho w, E) with E = p/(gamma - 1) + rho |w|^2 / 2. So u has d + 2 components
  (1D: 3, 2D: 4, 3D: 5). cons2prim: w = (rho w)/rho, p = (gamma - 1)(E - |rho w|^2 / (2 rho)).
- Physical flux in direction n: f_n(u) = (rho w_n, rho w w_n + p n, (E + p) w_n).
- Domain: rho > 0, p > 0, gamma > 1.
- Entropy (M3): s = ln p - gamma ln rho; U = -rho s / (gamma - 1).
- Entropy flux: F_n = U w_n.
- Entropy variables v = U'(u):
  v = ( (gamma - s)/(gamma - 1) - rho |w|^2 / (2 p),  rho w / p,  -rho / p ).
- Entropy potential: psi_n = v . f_n(u) - F_n(u) = rho w_n.

### Burgers (inviscid, 1D)

- State u (any real value); physical flux f(u) = u^2/2, in direction n = (n1): f_n = n1 u^2 / 2.
- Entropy (M3): U = u^2/2; entropy flux F = u^3/3 (F_n = n1 u^3/3); entropy variable v = u.
- Entropy potential: psi = u^3/6 (psi_n = n1 u^3/6).

## 3. What "entropy conservative" means (the target)

A two-point flux f*_n(u_L, u_R) is entropy conservative (EC) for the pair above when both hold for every direction it
accepts (every orientation if it takes an integer orientation, every normal n if it takes a normal vector) and for
all u_L, u_R in the domain:

1. Consistency: f*_n(u, u) = f_n(u).
2. Tadmor's condition (the "shuffle" condition): (v_R - v_L) . f*_n(u_L, u_R) = psi_n(u_R) - psi_n(u_L).

Both are statements about the formula in exact real arithmetic, not about floating-point rounding. A log-mean helper
that switches to a truncated series when its two arguments are very close counts as the log mean (see the brief for
how close). Symmetry in L and R is not required. A flux that is EC only for a different entropy, or only for unit
normals, is not EC in this sense. Replacing U by a U + l(u) + c with a > 0 and l linear changes nothing (v shifts by
a constant, psi is unchanged).

## 4. Entropy-conservative fluxes (published)

In what follows f_rho is the mass component of the same flux, f_m the momentum components (a d-vector), f_E the
energy component.

### 4.1 Chandrashekar (2013), Euler

With beta = rho / (2 p) on each side:

- f_rho = rho^ln {{w}}_n
- f_m = f_rho {{w}} + p_hat n, with p_hat = {{rho}} / (2 {{beta}})
- f_E = f_rho ( 1 / (2 (gamma - 1) beta^ln) - (1/2) {{|w|^2}} ) + f_m . {{w}}

Here {{|w|^2}} = (|w_L|^2 + |w_R|^2)/2, the mean of the squares (not the square of the mean).

### 4.2 Ranocha (2018), Euler

- f_rho = rho^ln {{w}}_n
- f_m = f_rho {{w}} + {{p}} n
- f_E = f_rho ( 1 / ((gamma - 1) (rho/p)^ln) + (1/2) w_L . w_R ) + (1/2) (p_L w_{R,n} + p_R w_{L,n})

(rho/p)^ln is the log mean of rho_L/p_L and rho_R/p_R. An equivalent form: 1/(rho/p)^ln = p_L p_R (ln(rho_L p_R) -
ln(rho_R p_L)) / (rho_L p_R - rho_R p_L).

### 4.3 Ismail and Roe (2009), Euler

Parameter vector per side: z1 = sqrt(rho/p), z_w = z1 w, z3 = sqrt(rho p). Then

- rho_hat = {{z1}} z3^ln
- w_hat = {{z_w}} / {{z1}}
- p1_hat = {{z3}} / {{z1}}
- p2_hat = (gamma + 1)/(2 gamma) * z3^ln / z1^ln + (gamma - 1)/(2 gamma) * {{z3}} / {{z1}}
- h_hat = gamma p2_hat / ((gamma - 1) rho_hat) + |w_hat|^2 / 2
- f = ( rho_hat w_hat_n,  rho_hat w_hat_n w_hat + p1_hat n,  rho_hat w_hat_n h_hat )

### 4.4 Burgers (the u^2-type split form)

- f* = (u_L^2 + u_L u_R + u_R^2) / 6, in direction n = (n1): n1 (u_L^2 + u_L u_R + u_R^2) / 6.

## 5. Reference fluxes that are NOT entropy conservative

These are consistent but fail Tadmor's condition. They are listed so the difference is visible.

### 5.1 Central average (any system)

- f* = (f_n(u_L) + f_n(u_R)) / 2. For Burgers: n1 (u_L^2 + u_R^2)/4. NOT EC.

### 5.2 Kennedy and Gruber (2008), Euler

With e = E/rho (total energy per unit mass) on each side:

- f_rho = {{rho}} {{w}}_n
- f_m = f_rho {{w}} + {{p}} n
- f_E = ({{rho}} {{e}} + {{p}}) {{w}}_n

NOT EC (it is kinetic-energy preserving, a different property).
