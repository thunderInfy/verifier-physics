# Minimal periodic tests for sparse linear TVD

Given only the allowed offsets, how small can the test grids be? Two minima
can differ. For $S=\{0,1,2,5\}$, blocks on grids of at most **6** cells
suffice together, while the first sufficient grid on its own has **8** cells.

## Statement and scope

Let $S\subset\mathbb Z$ have $k\ge2$ distinct elements. Allow **every** real
weight vector $w$ on $S$ with $\sum_s w_s=1$, including zeros and several
negative entries. Use the same weights on every positive period $N$.
All indices below are cyclic modulo $N$.

$$
(Tu)_j=\sum_{s\in S}w_s u_{j+s},\qquad
(Du)_j=u_{j+1}-u_j,\qquad
\mathrm{TV}(u)=\|Du\|_1.
$$

TVD means $\mathrm{TV}(Tu)\le\mathrm{TV}(u)$ for every period and real input.
This takes the scalar TV and TVD conventions in
[`Scheme.lean`](../../lean/PhysVerify/Scheme.lean) to arbitrary linear stencils.
The width bound below uses the block from
[`_box_data`](../../physverify/schemes/linear.py). In that file
`tvd_linear` checks coefficients of a specified scheme over a parameter
range. Here the coefficients vary freely subject to their sum. Constraining
them to a particular family could change the minima. We draw no conclusion
about a specific PDE, admissible time steps, or other notions of stability.

A block test $(N,d)$ uses $u=1$ on cells $1,\ldots,d$ and zero elsewhere,
$1\le d<N$. Passing means output TV at most 2. A period test comprises all
its blocks. Period 1 is vacuous. A collection is **decisive** if for every
allowed $w$, passing the collection implies TVD. We seek

* $H$, the least possible largest period of a decisive collection,
* $J$, the least period whose own test is decisive.

These objectives permit any number of blocks. For $H$ one may equivalently
test all periods through a cutoff, since adding tests preserves decisiveness.

**Detection theorem.** Write $R_s=S\setminus\{s\}$. Block $(N,d)$ detects
$s$ exactly when

1. $s$ is alone in its residue class among $S$, and
2. $d\notin R_s-R_s\pmod N$, using all ordered differences.

A collection is decisive **if and only if** every offset is detected by
at least one of its blocks. In fact each detecting block forces $w_s\ge0$
upon passing, and for each $s$ one fixed unit-sum stencil fails exactly
the blocks detecting $s$.

Define $P_s$ as the set of periods admitting some detecting length for $s$.
Then the offset-only rule is

$$
H=\max_{s\in S}\min P_s,\qquad J=\min\bigcap_{s\in S} P_s,\qquad
2\le H\le J\le 2W,\quad W=\max S-\min S+1.
$$

Indeed, select the first witness for each offset for $H$, or require them
all at the same period for $J$. The proof below gives a common witness at
$2W$. No upward closure of $P_s$ is needed.

## Proof

### Why the blocks suffice at a fixed period

Let $e_i$ denote a unit impulse and $(L_i v)_j=v_{j-i}$. The operators $D$,
$T$ and shifts commute. For a block, $Du=e_0-e_d$, so

$$
D(Tu)=b-L_d b,\qquad b=Te_0=\sum_{s\in S} w_s e_{-s}.
$$

Thus $b$ includes all residue collisions. For any input, $z=Du$ has sum
zero. Write $z=p-q$ with $p_i=\max(z_i,0)$ and $q_i=\max(-z_i,0)$,
each of mass $m=\|z\|_1/2$. If $m=0$ there is nothing to check. Otherwise

$$
z=\sum_{i,j}\frac{p_i q_j}{m}(e_i-e_j).
$$

The coefficients have sum $m$, and each contributing pair is a translate
of a block difference (take $d=j-i\bmod N$, nonzero by disjointness).
Passing every block therefore gives
$\|Tz\|_1\le 2m$ by the triangle inequality. The converse follows by
testing the blocks themselves.

This fixed-period step also follows from [Marsli & Hall, arXiv:1911.06139v1,
Theorem 2.1, equation (6)](https://arxiv.org/abs/1911.06139v1) applied to
$T^{\mathsf T}$, whose row sums are 1. Half the maximum row distance in
$\ell^1$ there is half the maximum column distance for $T$. The period
minimization here uses the additional offset argument below.

### A block can force a single sign

Suppose $(N,d)$ detects $s$. Put $A=\{-x\bmod N:x\in R_s\}$, **a set**
even if several other offsets coincide. Isolation gives $-s\notin A$.
An intersection of $A$ and $d+A$ would give $-x=d-y$ for
$x,y\in R_s$, a forbidden difference. Consequently

$$
\sum_{j\in A}(b-L_d b)_j
=1-w_s-\mathbf 1_{\{d-s\in A\}}w_s .
$$

Indeed, all other weights enter the first sum once each, and only the
shifted $s$ term can enter the subtracted sum. Every subset sum of a
zero-sum vector is at most its positive mass, half its $\ell^1$ norm.
Passing bounds this display by 1, hence $w_s\ge0$ regardless of all the
other signs. Detecting every offset forces nonnegativity. Conversely,
nonnegative unit-sum weights are a convex combination of shifts, so
$\|T Du\|_1\le\|Du\|_1$ on every grid.

The block $(2W,W)$ detects all offsets. Distinct offsets differ by at
most $W-1$ in magnitude and no such difference is $W$ modulo $2W$.
Equivalently the two impulse supports are disjoint, giving output TV
$2\sum_s |w_s|$. Thus global TVD is equivalent to nonnegativity.

### One counterexample works for every block missing an offset

Fix $s$. Give it numerator $-1$ and every other offset numerator $2$.
Their sum is $Q=2(k-1)-1=2k-3\ge1$. Divide by $Q$. By the sign argument
this stencil fails every block detecting $s$, including $(2W,W)$.

If another offset collides with $s$, its $+2$ makes the folded coefficient
nonnegative. All folded weights are then nonnegative with sum 1, so every
block of that period passes. Otherwise write
$Qb=P-e_{-s}$ with $P=2\sum_{x\in R_s}e_{-x}$. If detection fails,
$d\in R_s-R_s\pmod N$, so $P$ and $L_dP$ overlap at some cell with at least
2 units each. Since $\lvert a-b\rvert=a+b-2\min(a,b)$ for $a,b\ge0$,

$$
\|P-L_dP\|_1\le 4(k-1)-4,\qquad
Q\|b-L_d b\|_1\le 4(k-1)-4+2=2Q.
$$

The added 2 bounds the difference of the two negative impulses.
Thus every missed block passes, even across many periods at once. An
uncovered offset defeats the entire collection. This proves necessity
and completes the theorem.

## Examples by hand

For $S=\{0,1,2,5\}$ the following entries are **sets of detected offsets**.
Only $d\le N/2$ is shown since ordered differences are symmetric. To fill a
row, consider each isolated $s$. Cross off the circular distances between
all residues of $R_s$, retaining one copy of each folded residue. Enter
$s$ in the columns left over.

| $N$ | $d=1$ | $d=2$ | $d=3$ | $d=4$ |
|---:|:---:|:---:|:---:|:---:|
| 2 | ∅ | | | |
| 3 | ∅ | | | |
| 4 | ∅ | 0,2 | | |
| 5 | 1 | 2 | | |
| 6 | ∅ | ∅ | 2,5 | |
| 7 | 1 | 0 | 5 | |
| 8 | 1 | 0,2 | 5 | 1,5 |

For instance, at 4 the offsets 1 and 5 coincide. Removing 0 leaves
residues 1 and 2, so length 2 detects 0. At 7, removing 2 leaves
$0,1,5$ with circular distances $1,2,3$, ruling out every length for 2.
The first three nonempty rows together cover $S$. Offset 5 first appears
at 6, and the first complete row is 8. This gives $H=6$, $J=8$.

One can check the lower bounds directly too. Use $-1$ at the indicated
offset and $2$ elsewhere, with $Q=5$. Each list gives output TV **before division by 5**, in order
from $d=1$ to $\lfloor N/2\rfloor$. Complementing and shifting a block
preserves output TV for the other lengths.

| Negative at | Period | Scaled output TVs (pass bound 10) |
|---:|---:|:---|
| 5 | 2 | 6 |
| 5 | 3 | 2 |
| 5 | 4 | 6, 2 |
| 5 | 5 | 4, 8 |
| 0 | 6 | 10, 10, 6 |
| 2 | 7 | 10, 10, 10 |

For example, at $(4,2)$ the first stencil folds to $(2,1,2,0)$ before
division. Updating $(0,1,1,0)$ gives $(3,3,2,2)$ with cyclic TV
$0+1+0+1=2$. Thus the first stencil covers all periods below 6 for the
lower bound on $H$. Together the three stencils rule out every single
period below 8 for $J$.

### Further checks

* **Consecutive offsets.** Translate to $0,\ldots,k-1$. For $k=2$,
  $(2,1)$ detects both. For $k=3$ an endpoint leaves a difference of 1,
  excluding all lengths at 2 and 3. At 4, length 2 detects the endpoints
  and length 1 detects the middle. For $k\ge4$, removing 1 leaves every
  distance $1,\ldots,k-1$ (use 2 and 3 for distance 1, and 0 for the
  rest). Every $N<2k$ has $\min(d,N-d)\le k-1$, so 1 cannot be detected
  earlier than $2k$. Thus $H=J$ equals 2, 4, or $2k$, respectively.
* **A larger period can lose information.** For $0,1,2,3,9$, length 5
  at 10 detects everyone. At 11, removing 0 leaves $1,2,3,9$, realizing
  circular distances $1,2,3,4,5$. Thus $(-1,2,2,2,2)/7$ passes 11 and
  fails 10.
* **Folding and translations.** For $0,2$ at 2 the update is the identity
  for every allowed vector. At 3 each offset is isolated and length 1
  detects both, so $H=J=3$. Adding any common integer to the offsets
  shifts the output without changing TV. Negative offsets work unchanged.

## Offline reproduction

From the repository root with a local Python 3.11+ and `uv`, run the
following commands. The scripts use only the standard library and also
work with `python3` in place of `uv run --offline --no-project python`.

```sh
uv run --offline --no-project python -B research/tvd-periods/discover.py '[0,1,2,5]' |
  uv run --offline --no-project python -B -O research/tvd-periods/replay.py '[0,1,2,5]'
uv run --offline --no-project python -B research/tvd-periods/test_periods.py
uv run --offline --no-project python -B -O research/tvd-periods/test_periods.py
```

The first command prints `verified H=6 J=8`. Run just the producer to
inspect the JSON. The expected offsets are supplied independently to
the checker. A rejection or search limit exits nonzero.

### What is certified

[`discover.py`](discover.py) scans periods from 2, computing forbidden
differences separately for each isolated offset. It retains the first
length available at the first successful period for each offset. The
first period with all offsets detected ends the search. It imports only
limits and input helpers from [`replay.py`](replay.py), which runs on its
own without the producer.

The certificate has exactly seven fields. Arrays indexed by offsets
follow strictly increasing offset order.

| Field | Meaning |
|---|---|
| `offsets` | Sorted copy of the requested set |
| `H`, `J` | Claimed minima with $2\le H\le J$ |
| `H_blocks` | One $[N,d]$ per offset with $2\le N\le H$ |
| `J_lengths` | One $d$ per offset at $N=J$ |
| `H_miss` | Offset of the negative weight $s\in S$ for the entire range $2\le N<H$ |
| `J_misses` | One such $s$ per period $2,\ldots,J-1$ in order |

For each upper witness the checker constructs the binary input and sums
each shifted input's forward differences on $A$. The coefficient must be
1 for every offset other than $s$ and at most 0 for $s$. The subset-sum
argument therefore forces the sign even for arbitrary real weights.
Witnesses need not be unique or lexicographically first.

For each lower witness the checker reconstructs the integer numerators
and forms **every output cell** on **every block** of the indicated
periods. It checks the sum of absolute cyclic differences against $2Q$.
It also requires a strict increase on the supplied $J$ block for $s$.
Thus every counterexample is checked to fail globally without allocating
a grid of width $2W$. Period 1 needs no replay. The checker uses neither
the difference-set search nor an assumption about larger periods.
It relies on the mathematical reduction above for arbitrary inputs and
weights. The proof is on paper, with exact integer checks for each instance.

### Cost and limits

* With unit-cost integer operations and expected constant-time hash table
  access, scanning through $L$ costs $O(Lk^3+L^2 k)$ time and
  $O(k+L)$ space including witnesses. The temporary sets are residues
  modulo one period. Without a cap, $2W$ bounds $L$ but may be enormous
  in the bit length of the offsets.
* Upper replay costs $O(k^3+kJ)$ time. Direct lower replay costs
  $O(k(H^3+J^3))$ time, including the additional failure checks, with
  $O(k+J)$ total working space. Each period has $N-1$ blocks and each
  update takes $O(kN)$ operations. Python integers are exact. Offset
  arithmetic, hashing and parsing also depend on digit length. Lower
  replay uses no floating point or rational rounding.
* The scripts accept a JSON array in any order with 2 to 64 distinct
  integers of at most 128 decimal digits each, excluding sign. Each input
  is limited to 65,536 UTF-8 bytes. Booleans, floats, duplicate keys and
  missing or extra fields are rejected. Checks remain active with `-O`.
  Both scripts cap periods at 128. Search emits no partial certificate
  if it runs out of periods. These are implementation limits.
* Large gaps can be easy or exceed the cap. Two offsets with odd gap
  suffice at 2. For $S=\{0,\mathrm{lcm}(1,\ldots,M)\}$ every period
  through $M$ folds the pair, forcing $H=J>M$. Even fixed sparsity
  therefore gives no uniform finite period cap.

[`test_periods.py`](test_periods.py) checks all nontrivial subsets of
$\{0,\ldots,5\}$ up to translation through the width bound. It compares
detection and the upper checks with direct counterweight failures and
recovers both minima from those failures. Further cases cover a signed
integer grid, consecutive offsets, the examples, wide gaps, malformed
inputs and forged certificates. These finite checks supplement the proof.
