# Sharp viscosity for the Burgers interface

For each even integer $p\ge2$, let $r_p$ be the least real constant for which
the [prescribed inequality](entropy-family.txt) holds for every real $L,R$.
Write $\Delta g=g(R)-g(L)$ and $M=\max(|L|,|R|)$. The condition is exactly

$$
J_p(L,R;r)=\Delta\psi-\Delta v
\left(\frac{L^2+R^2}{4}-\frac r2 M(R-L)\right)\ge0,
\qquad
v(u)=u^{p-1},\quad \psi(u)=v(u)\frac{u^2}{2}-\frac{u^{p+1}}{p+1}.
$$

**Result.** The admissible set is $[r_p,\infty)$. For $p=2,4$ the constants
are $1/3,1/5$ respectively, both attained by $(-1,1)$. For every even
$p\ge6$ the worst jump is between two positive states $(1,t_p)$, up to
the symmetries below. Here $t_p\in(0,1)$ is the unique positive root of
the derivative polynomial below and $r_p=h_p(t_p)$. These latter constants
increase strictly to 1. The least single parameter for **all** even powers is 1.

## Reduction with orientation

Differentiating $u^p/p$ gives $v$, and $\psi(u)=(p-1)u^{p+1}/[2(p+1)]$.
Expand $J_p=A+rB$ with

$$
A=\Delta\psi-\Delta v\,\frac{L^2+R^2}{4},
\qquad B=\frac{M}{2}(R-L)\Delta v.
$$

Both vanish on the diagonal, including the origin. Otherwise $M>0$ and $B>0$
by strict increase of the odd power, even across zero. This requires no
division by the entropy Hessian, which vanishes at zero for $p>2$.

Positive scaling by $s$ multiplies both terms by $s^{p+1}$. Exchange of
states and simultaneous sign reflection each negate $A$ and preserve $B$.
Their composition $(L,R)\mapsto(-R,-L)$ preserves the jump residual.
Divide by $M$, move a state of largest modulus to the left and make it
positive. This gives $(1,t)$ with $-1\le t<1$. A tie off the diagonal
gives $t=-1$, and one zero gives $t=0$.

Use the signed threshold $h_p(t)=-A(1,t)/B(1,t)$. With $c=(p-1)/(p+1)$,

$$
h_p(t)=\frac{c(1-t^{p+1})/(1-t^{p-1})-(1+t^2)/2}{1-t},
\qquad B_t=\frac{(1-t)(1-t^{p-1})}{2},
$$

$$
J_p(1,t;r)=B_t(r-h_p(t)),\qquad
J_p(t,1;r)=B_t(r+h_p(t)).
$$

The discovery program's $h$ is the threshold on $(t,1)$, hence $-h_p$.
Reversing the jump changes the sign of the threshold while keeping $t$
fixed. Both orders occur, so the exact requirement is $r\ge |h_p(t)|$
for all such $t$. The formulas below extend $h_p$ continuously by zero
at 1. Also $h_p(-1)=-1/(p+1)$, so that added point cannot win.

## The two endpoint winners

At $p=2$, $A(1,t)=(1-t)^3/12$ and $h_2=-(1-t)/6$.
At $p=4$, $A(1,t)=-(1-t)^3(1+3t+t^2)/20$. Write
$S=1+t+t^2>0$ and $C=(1-t)(1+3t+t^2)$, so $h_4=C/(10S)$.
On $[-1,1]$,

$$
2S+C=(1+t)(3+t-t^2)\ge0,\qquad
2S-C=1+t^2(4+t)>0.
$$

The first expression vanishes only at $-1$ since $3+t-t^2\ge1$.
Thus the maximum modulus in each case occurs only at $-1$, with negative
sign. The adverse order is $(-1,1)$, where $J_p=2(r-1/(p+1))$.
This also gives a strict violation for every smaller real parameter.

## The interior winner for every even power from six on

Fix even $p\ge6$. For $t=-x$, $0\le x\le1$, the ratio
$Q=(1+x^{p+1})/(1+x^{p-1})$ is at most 1 and
$2Q-1-x^2=(1-x^2)(1-x^{p-1})/(1+x^{p-1})\ge0$. Hence

$$
-\frac1{p+1}\le-\frac{1+x^2}{(p+1)(1+x)}
\le h_p(-x)\le\frac{h_p(0)-x^2/2}{1+x}\le h_p(0),
\qquad h_p(0)=\frac{p-3}{2(p+1)}>\frac1{p+1}.
$$

It remains to beat $h_p(0)$ on the positive side. Put
$S=\sum_{j=0}^{p-2}t^j$ (positive on $[-1,1]$ by the geometric sum)
and $N=2(p+1)S h_p$. Clearing factors gives

$$
(1-t)^2N=(p-3)-(p+1)t^2+(p+1)t^{p-1}-(p-3)t^{p+1}.
$$

The right side and its derivative vanish at 1. Using the coefficients
$k+1$ of $(1-t)^{-2}$ gives $N=\sum_{i=0}^{p-1} n_i t^i$ with

$$
n_0=p-3,\qquad n_i=2p-2-4i\quad(1\le i\le p-2),\qquad n_{p-1}=3-p.
$$

Each lower index $i<(p-1)/2$ pairs with $p-1-i$ to give
$n_i(t^i-t^{p-1-i})$ with $n_i>0$. Thus $N>0$ on $[0,1)$
(the constant pair suffices), $N(1)=0$ and $N'(1)<0$.

Let $P=N'S-NS'$, so $h_p'=P/[2(p+1)S^2]$. The coefficient of
$t^{s-1}$ in $P$ is $\sum_{i+j=s}(i-j)n_i$ for
$0\le i\le p-1$, $0\le j\le p-2$.

* For $1\le s\le p-2$, extend the linear formula to $i=0$ then correct
  $n_0$ by $-(p+1)$. The constant part of the linear formula cancels,
  leaving
  $s(p+1)-4\sum_{i=0}^s(2i-s)i=s[p+1-2(s+1)(s+2)/3]$.
  The bracket starts at $p-3>0$ and strictly decreases.
* For $p-1\le s\le2p-3$, terms with both indices at most $p-2$ have
  both indices at least 1. Pairing exchanged indices contributes
  $-4(i-j)^2$ per distinct pair, with zero on the diagonal.
  The remaining $i=p-1$ term is $(2p-2-s)(3-p)<0$.

Ignoring zeros there is one sign change. If $d$ is the last positive
coefficient's degree, $P(t)/t^d$ strictly decreases for $t>0$.
Positive terms have nonpositive exponents and the negative terms have
strictly positive exponents. Since $P(0)=p-3$ and $P(1)=N'(1)S(1)<0$,
there is exactly one positive root $t_p$, in $(0,1)$. It is the unique
stationary point there. The rise then fall gives
$r_p=h_p(t_p)>h_p(0)$, strictly beating both orientations on $[-1,0]$.

At $(1,t_p)$ the original jump equals $B_{t_p}(r-r_p)$, strictly
negative for every real $r<r_p$. At $r_p$ the reverse jump is
$2B_{t_p}r_p>0$. In all cases the listed adverse pairs, their positive
multiples and their images under $(L,R)\mapsto(-R,-L)$ exhaust
off-diagonal equality at threshold.

For rational $r$ promised strictly below $r_p$, use the endpoint above
for the small powers. Otherwise bisect $[0,1]$ at rational midpoints $m$,
testing $J_p(1,m;r)$ directly until negative. Keep the right half for
$P(m)>0$ and the left for $P(m)<0$. A root passes the jump test immediately.
The midpoints converge to $t_p$, where strict failure persists on an open
neighborhood by continuity. This termination argument needs the strict promise.

## Exact example at six

We have $h_6=a/(14b)$ with $a=3-7t^2+7t^5-3t^7$, $b=(1-t)(1-t^5)$.
Even $h_6(1/4)=4677/19096>3/14=h_6(0)$.
Here $a'b-ab'=(1-t)^4P$ with

$$
3-2t-19t^2-52t^3-55t^4-28t^5-13t^6-6t^7-3t^8.
$$

After 60 bisections starting at $[0,1]$, the endpoints $l,u$ have
$P(l)>0>P(u)$. Bounding the positive numerator term by term and using
decreasing $b$ gives

$$
\frac{3-7u^2+7l^5-3u^7}{14b(l)}
\le r_6\le
\frac{3-7l^2+7u^5-3l^7}{14b(u)}.
$$

The [rational tests](test_replay.py) verify the resulting strict bounds

$$
0.259721745275253<t_6<0.259721745275254,\qquad
0.244970250757065<r_6<0.244970250757066.
$$

## Dependence on the power

For fixed $0\le t<1$, normalize $u^{p-2}\,du$ on $[t,1]$ to a probability
measure. Then $\mathbb E_p[u^2]=c(1-t^{p+1})/(1-t^{p-1})$. Increasing
$p$ by two reweights by $u^2$, so the mean increases by
$\operatorname{Var}_p(u^2)/\mathbb E_p[u^2]>0$. Evaluating at $t_p$
gives $r_{p+2}\ge h_{p+2}(t_p)>r_p$ for even $p\ge6$.

The mean is strictly below 1, giving $h_p(t)<(1+t)/2$ and hence $r_p<1$
at the interior peak. For each fixed such $t$ the mean tends to 1.
Thus $\liminf r_p\ge(1+t)/2$ for every $t<1$ in this range. Letting
$t\uparrow1$ proves convergence to 1 and the simultaneous claim, without
using the extension at 1 in the limit. See the [large-power lemma](rate.md)
for the approach of both the state and the threshold to 1.
