# Two sharp bounds for Burgers LF

Fix $\lambda>0$, constant $q>0$ and $c\ge0$. Use the same numerical flux
in both questions, with $f(u)=u^2/2$ and input box $|\lambda u|\le c$.

$$
F(L,R)=\frac{L^2+R^2}{4}-\frac{q}{2\lambda}(R-L).
$$

## Two-state Tadmor inequality

For even integers $p\ge2$ take $\eta_p=u^p/p$, entropy flux
$Q_p=u^{p+1}/(p+1)$, $v=\eta_p'$ and $\psi=vf-Q_p$.
Write $\Delta g=g(R)-g(L)$ and $M=\max(|L|,|R|)$. Then

$$
\Delta\psi-\Delta v\,F(L,R)\ge0
\quad\text{for every pair with }\lambda M\le c
\quad\Longleftrightarrow\quad c\le q/r_p,
$$

where $r_p$ is the [sharp viscosity constant](proof.md). In particular
the limits are $3q$ for $p=2$ and $5q$ for $p=4$.

The residual vanishes on the diagonal, which covers the whole box at
$c=0$. Off the diagonal substitute $r=q/(\lambda M)$ into the linked residual
$J_p$. For $c\le q/r_p$ we have $r\ge r_p$, even if one state is zero.
For sharpness multiply the adverse ordered pair $(-1,1)$ for $p=2,4$,
or $(1,t_p)$ for $p\ge6$ as defined in the proof, by $c/\lambda$ for
$c>0$. The residual is then

$$
(c/\lambda)^{p+1} B_{*}(q/c-r_p),
$$

where $B_{*}=(R-L)\Delta v/2>0$ on the unscaled pair. This gives
off-diagonal equality at the limit and strict failure above it.
Within the bound, off-diagonal equality requires $r=r_p$ by the
positive coefficient of $r$. Thus $\lambda M=c=q/r_p$, and the pair
above and its image under $(L,R)\mapsto(-R,-L)$ exhaust these cases
by the linked proof.
Since $\sup_p r_p=1$ and each $r_p<1$, the simultaneous bound is
$c\le q$, with strict off-diagonal inequalities even at $c=q$.

## One fully discrete step at $q=1$

For **any fixed strictly convex** $\eta:\mathbb R\to\mathbb R$,
$\sum_i\eta(u_i^+)\le\sum_i\eta(u_i)$ for every input row in the box
and every finite period if and only if **$c\le1$**. Indices are cyclic
and all cells update simultaneously from the old row.

$$
u_i^+=u_i-\lambda\big(F(u_i,u_{i+1})-F(u_{i-1},u_i)\big).
$$

Set $z=\lambda u$ and $H(x)=\eta(x/\lambda)$. Substitution gives

$$
z_i^+=T_i(z)=\frac{z_{i-1}+z_{i+1}}2+
              \frac{z_{i-1}^2-z_{i+1}^2}4.
$$

For $c\le1$ the two neighbor derivatives $(1+z_{i-1})/2$ and
$(1-z_{i+1})/2$ are nonnegative. Thus $T$ preserves order, also when
neighbors coincide. It fixes constants, hence preserves the box, and
conserves the sum by telescoping. For $k\in[-c,c]$, componentwise
maximum gives $T(z)\vee k\le T(z\vee k)$. Subtract $k$ and sum to get

$$
\sum_i(T_i(z)-k)_+\le\sum_i(z_i-k)_+.
$$

Interpolate $H$ linearly at the distinct input and output values.
Successive slopes are nondecreasing, so the interpolant is affine plus
a sum of $(x-k)_+$ weighted by the nonnegative slope jumps at interior
knots. Conservation handles the affine part, and the comparison handles
each jump. A single distinct value gives equality.

For $c>1$ put $a=(1+c)/2>1$, $d=(c-1)/2>0$. In period four,

$$
(a+d,a+d,a-d,a-d)=(c,c,1,1)
\ \longmapsto\ (a-ad,a+ad,a+ad,a-ad).
$$

Both $a\pm d$ lie strictly between $a-ad$ and $a+ad$. Their strict
chord inequalities for $H$ add to
$H(a-d)+H(a+d)<H(a-ad)+H(a+ad)$ by symmetry. Thus the sum strictly
increases. Only the input is constrained. This proves sharpness over
all periods together (period two, for instance, just swaps cells).
It gives neither a cellwise entropy flux criterion nor a fully discrete
optimum for other $q$.

## Quartic witnesses

Both historical Tadmor verdicts remain `holds`. Both boxes satisfy
$c\le5q$, yet for $\lambda=1$ and input $(3/2,3/2,1,1)$ the periodic
step increases $\sum_i u_i^4/4$.

| Case | $q$ | $c$ | Updated row | Increase |
|---|---|---|---|---|
| g441 | $1/2$ | $3/2$ | $(17,27,23,13)/16$ | $32185/65536$ |
| g450 | $3/4$ | $909/400$ | $(8,13,12,7)/8$ | $3065/8192$ |

From the repository root, verify the historical bytes and run the
[exact replay](lf.py).

```sh
git show d95dd93238ca7dce9dbd975f4f0ad31a95df5534:benchmark/differential/results_full.json | sha256sum
python3 -B -S research/entropy-viscosity/lf.py
```

The script checks the working file against the same SHA256
`b479b6d0bde0ad4cae40934d86c523a3c89ecab901e523e9e1ea2fb201fcf0e3`
and tests rejection of an appended newline in memory. It checks both
records (the claim's `q` denotes $Q_4$), then uses rational flux differences
to check the input boxes, conservation, all four interface residuals per
row and strict growth. It also checks $q=1$ equality and growth examples.
These finite checks illustrate the analytic arguments above.
