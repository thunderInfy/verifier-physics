# Large-power shifts

With the [interior maximizer](proof.md) $t_p$ and $r_p=h_p(t_p)$, set
$n=p+1$, $x=\sqrt n$, $b=1-2/x$ and $E=e^{-2x-2}$.
As $p$ tends to infinity through even integers,

$$
\begin{aligned}
t_p &= b+4xE\left(1+\frac7{3x}+O(x^{-2})\right),\\
r_p &= b+2E\left(1+\frac1{3x}+O(x^{-2})\right),\\
r_p-h_p(b)&=4x^3 E^2\left(1+O(x^{-1})\right).
\end{aligned}
$$

**Proof.** Set $w=1-t$, $w_0=2/x$, $w_*=1-t_p$, $k=n-2$,
$c=k/n$ and $z=(1-w)^k$. Splitting $1-t^n=1-z+z(1-t^2)$ in the
threshold for $(1,t)$ gives, on $0<w<1$,

$$
H(w)=h_p(1-w)=1-F(w)+C(w),\quad
F(w)=w/2+2/(nw),\quad C(w)=c(2-w)z/(1-z),
$$

$$
C'(w)=-c\left[\frac z{1-z}+
\frac{(2-w)kz}{(1-w)(1-z)^2}\right]<0.
$$

On $I=[1/x,2/x]$, $z\le e^{-x+2/x}$, so $C'=O(x^2e^{-x})$ uniformly
since both denominator factors stay bounded away from zero for large $x$.
At the endpoints $F'$ equals $-3/2$ and 0 respectively. Thus $H'$ has
signs $+,-$ for large $x$. By uniqueness of the **stationary point**
proved for $0<t<1$, $w_*$ lies strictly inside $I$.

Since $F'(w_*)=C'(w_*)$ and $F''=4/(nw^3)\ge x/2$ on $I$,
the mean value theorem gives $\delta=w_*-w_0=C'(w_*)/F''(\xi)<0$
and $|\delta|=O(xe^{-x})$, with
$\xi\in J=[w_*,w_0]$. On $J$, integrating $(\log z)'=-k/(1-w)$ gives
$\log(z/z(w_0))=O(x^3e^{-x})$, and
$F''=(x/2)(w_0/w)^3=(x/2)(1+O(x^2e^{-x}))$ uniformly.

Taylor expansion through fourth order with remainder $O(x^{-5})$ for
$\log(1-2/x)$ gives
$\log z(w_0)=(x^2-2)\log(1-2/x)=-2x-2+4/(3x)+O(x^{-3})$.
Hence $z=E(1+4/(3x)+O(x^{-2}))$ uniformly on $J$. Using $2-w_0=2(1-1/x)$
and $(2-w)/(1-w)=2(1+1/x+O(x^{-2}))$ there yields

$$
C(w_0)=2E(1+1/(3x)+O(x^{-2})),\qquad
C'(w)=-2x^2 E(1+7/(3x)+O(x^{-2})).
$$

Indeed $ck=x^2(1+O(x^{-2}))$ and the first term in brackets in $C'$
is relatively $O(x^{-2})$. Substitution in $\delta$ gives the state
expansion via $t_p=b-\delta$. Finally for some $\eta\in J$,

$$
F(w_*)-F(w_0)=\delta^2/(2w_*)=4x^3E^2(1+O(x^{-1})),\qquad
C(w_*)-C(w_0)=\delta C'(\eta)=8x^3E^2(1+O(x^{-1})).
$$

Subtracting the loss from the gain proves the third formula.
Since $H(w_0)=b+C(w_0)$ and $x^3E^2=o(E/x^2)$, the threshold expansion follows.
