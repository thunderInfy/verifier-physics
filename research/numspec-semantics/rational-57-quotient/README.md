# Quotient congruence for steps five and seven

[Range57Quotient.lean](Range57Quotient.lean) proves
`NumSpec.Edge.compactDyadic_57_quotient` over the integers.
For $(k,M)=(5,1)$ or $(7,2)$, let $MP=2^{106}$ and $e=\pm1$.
The theorem assumes

$$
\begin{aligned}
A &= 160M^2hP + 5kZ + 32M^2n,\\
\beta &= 5kj - 16M^2P,\\
W &= A(hP+en)+2nh\beta+10kh^2X = 0,\\
G &\equiv 32(MP)^2hP \pmod{k}.
\end{aligned}
$$

Then **$k$ divides both $h$ and $G$**. The term $Z$ is arbitrary.
No sign or size restrictions on $h$ or $n$ are needed.
The theorem assumes the vanishing of $W$ and the update congruence.
It makes no claim about verdicts, precision or guards.

## Proof

Put $u=hP$ and $q=5u^2+5eun+en^2$. Expansion cancels the two
opposite terms in $32M^2un$ and gives

$$
W-32M^2q=5k\bigl(Z(u+en)+2nhj+2h^2X\bigr).
$$

At five, reduction modulo 5 forces $5\mid n^2$, hence $5\mid n$.
It leaves $u$ free. For instance $u=1$ and $n=0$ give $q=5$.
Writing $n=5t$ leaves $q\equiv5u^2\pmod{25}$.
Since $25\mid32q$, the same square argument gives $5\mid u$.

At seven, $7\mid128q$ forces $7\mid q$. A polynomial identity
reduces $u,n$ to their nonnegative remainders. The kernel checks
all 49 pairs for both signs using `decide +kernel`. Every zero has
$u\equiv0\pmod7$.

In either case $k\mid u$ implies $k\mid Mu$ and $Mu=h\cdot2^{106}$.
The residues of $2^{106}$ modulo 5 and 7 are 4 and 2 respectively,
so $k\mid h$. The update congruence now gives $k\mid G$.

## Controls

[replay.py](replay.py) compares exact Python integers with Lean evaluations.
Eight synthetic tables cover 3848 inputs across both signs. Each table
uses $-d\le h<0$ and $0\le n<d$, which cover all residue pairs.
Both implementations compute $W$ from $A$ and $\beta$, compare it
with $32M^2q$ modulo $5k$ and $d$, and check the zeros modulo $d$.

| Step | Modulus $d$ | Conditions for a zero | Zeros per sign |
| --- | --- | --- | --- |
| 5 | 5 | $5\mid n$ | 5 |
| 5 | 25 | $5\mid h$ and $5\mid n$ | 25 |
| 7 | 7 | $7\mid h$ and $7\mid n$ | 1 |
| 7 | 35 | $7\mid h$ and $35\mid n$ | 5 |

Twelve further synthetic examples use both signs and both meshes.
For each combination, one example has $W=0$ and $G=-k$,
one changes only $G$ to $-1$ to break the update premise,
and one keeps the update with $h=1$ and $W\ne0$.

The other 26 evaluations come from 13 pairs of actual endpoints.
Each runs in both orders to test signed changes. Reversing the pair
negates the gap and does not assume that the reversed states are ordered.
Python evaluates both faces using their maximum absolute speeds.
Lean uses the center formula after Python checks center dominance.
With $B=2^{106}$, center $z$, far field $Y$ and small field $x$
in units of $1/B$, the integer update is

$$
32B^2z-k\bigl(e(x^2-Y^2)+2z(2z-x-Y)\bigr).
$$

Each integer gap represents an update difference in units of $1/(32B^3)$.
For mesh centers $l,j$ and far fields $a,d$, the controls set
$h=j-l$, $m=d-a$ and $Z=2h(a-2(l+j))+m(2j+a+d)$.
Here $e=-1$ places the small field on the left and keeps $m=0$.
Each evaluation checks the integer gap, both intermediate coefficients,
the quotient, its reduction and the divisibility implication.

* Both meshes and both sides have examples with $W\ne0$ for zero
  and unit small-field motion. At zero motion the forward gaps are
  $-8B$ and $-6B$ for five and seven respectively.
* The two exact ties have $W=0$, $n=0$ and $h=k$.
  Their lower small-field numerators are $B/2$ at five and $-B/4$ at seven.
* With $W=0$ and nonzero motion, the signed gaps are $\pm575$ and
  $\pm1225$ at five and $\pm1757$ at seven.

## Replay and trust

Run from the repository root with the pinned Lean toolchain and
prebuilt packages. Set `LEAN_PACKAGES` to their absolute package directory.

```bash
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-quotient/replay.py
```

The full replay calls the [direct parent](../rational-next-verdict/replay.py)
once and appends this suffix. The [stage check](../rational-shared-precision/replay.py)
reconstructs the suffix and checks both concatenations.
The driver checks unique source commands, report and evaluation counts
in both streams, byte sizes and SHA-256 digests. Two parent results
each wrap onto a second line.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.
The private lemmas use `propext` and `Quot.sound`. The public theorem
also uses `Classical.choice`. The kernel checks all four proofs.
The executable controls supply no proof premises.

This independent check runs Lean on the parent's five imports and
the complete suffix. It checks full assembly against the pinned
parent source and stdout. A fresh full Lean run belongs to joint integration.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Quotient | 4 | 46 | 47919 | 633 |
| Full | 1490 | 3539 | 6931564 | 171928 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Quotient | `e6213eea0726c150adb9f39a5ca361d4f17db5f68b883ba90200685dde226d2a` | `875103528e4d48366edb677a236c8e93c95b6fadf766a307df2d62ed4a1586f9` |
| Full | `c5b55ff9567148eb710a6aab8d2a6ba16282ea06dfb673629e9438699b798054` | `a75ea72b2e75ff87acf8c24a80395a90323598e2842724fdf72a43572f55bea9` |
