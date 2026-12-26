# Design note: n particles joined by nonlinear springs

H = sum_i p_i^2/2 + sum_b V(r_b), r = B q, V even of degree 6. The step solves m = G(m) = p - (h/2) B^T D(r, r + h B m), then
q' = q + h m, p' = 2m - p. Chain with fixed ends: n+1 bonds, r_b = q_b - q_(b-1).

**Proved**, exact arithmetic, any finite n, any real B (`lean/CoupledExact.lean`): the change of H is sum_i 2 m_i (m_i - G_i(m)); it
is 0 for a solved step; G contracts in the maximum norm with factor 2 h^2 K for a chain. **Proved**, binary64 rounding, every n up to
the N of a certificate: the energy bound of one step and of k steps (`lean/ChainBound.lean`, section "What is proved" below).
**Proved**, links 1 to 6 from the Lagrangian to `chainProg n D J`, for the n <= 128, the potential, h and H_max of an input file, if our
search finds a certificate that Lean accepts ([CHAIN_LINKS.md](CHAIN_LINKS.md)). For the sextic at h = 1/8, with J = 20 for H <= 1
and J = 35 for H <= 2, links 4 to 6 are proved for every n <= 1024. The command also writes the C, with loops, and Lean reads it back as `chainProg n D J` (7a, given the reader in [C_LOOP_READER.md](C_LOOP_READER.md)).
**Tested**: that C, compiled, bit for bit (7b).
**Tested**: `coupled_chain.py`. **Estimated**: the columns "lined up" and "paper" of the next table.

## How the rounding error grows with n

|Change of H| in one step in u E, h = 1/8, E = 1, sextic of `sextic.json` (quartic: `coupled_chain.json`), random / mixed starts, 2000 each.
Searched: low bits of one start changed to make it worse. Lined up: estimate at the starts, all signs adding. Paper: first
order in u, every state with H <= E.

| n | J needed | measured | searched | lined up | paper | its q' term |
|---|---|---|---|---|---|---|
| 2 | 13 / 13 | 3.97 / 3.02 | 3.05 / 2.64 | 8.1 / 7.9 | 40.5 | 7.4 |
| 3 | 13 / 13 | 3.10 / 3.35 | 2.61 / 2.92 | 8.2 / 8.6 | 43.5 | 8.7 |
| 8 | 13 / 11 | 2.83 / 3.83 | 2.66 / 4.54 | 7.4 / 9.6 | 54.6 | 14.6 |
| 32 | 11 / 10 | 1.43 / 5.90 | 2.65 / 12.94 | 6.7 / 22.1 | 92.6 | 37.8 |

Paper terms, with V(R) = 1, K = V''(R)/2, G = V'(R), N = G - 2 a1 R, s = 2 sin(pi/(2(n+1))) the least singular value of B, L = 2 h^2 K:

- **q'**: sum |F_i||q_i| <= 2/sin(pi/(n+1)) + 2N sqrt((n+1)/2), about 2n/pi for large n. The first part is Kantorovich's
  inequality, reached by a mix of the longest and the most alternating mode.
- **y = q + h m, seen by m**: min(8hK/s, 8h a1/s + 8h(K - a1) sqrt((n+1)/2)). Also grows like n, more slowly.
- **No growth**: p' 2; last subtraction in m 4; D_i - D_(i+1) 2 sqrt(2) h G; inside D 9 times that (quartic 5); r and s 8hK.
  All but q' and p' get the factor (1+L)/(1-L).

Relative errors give sum |p_i| u |p_i| <= 2uE, without n; sqrt(n) appears only with one absolute error per particle. The largest
term at mixed starts is q' from n = 3 (sextic) or 8 (quartic), before that the last subtraction in m.

## What is proved

`lean/ChainBound.lean`, details and numbers in `lean/CHAIN_BOUND.md`. For the program `chainProg n D J`, any V = a1 r^2 + a2 r^4 + a3 r^6
with a1 > 0, a2, a3 >= 0, and a certificate c for (N, E, J, h) that the kernel checks once, for all n <= N:

```lean
theorem chain_step (S : Springs) {J : ℕ} {c : ChainNums ℚ} (hc : c.check S J = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    {env env' : ℕ → ℝ} {t : List Check} (run : RExec (chainProg n S.D J) env env' t) (hh : |env (2 * n)| ≤ c.h)
    (hH : S.H n env ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    AllOk t ∧ |S.H n env' - S.H n env| ≤ c.cn n * u * c.E ∧ env' (2 * n) = env (2 * n)
```

`chain_steps`: from H <= 2E, |H_k - H_0| <= k c(n) u E as long as k c(n) u <= 2^-10.

For the sextic, h = 1/8, and n <= 32 or n <= 1024:

    H <= 1 (E = 1/2), J = 20:  |H' - H| <= (65/32 + 745/16 sqrt(n) + 425/32 sqrt(n (n + 1))) u      697 u at n = 32
    H <= 2 (E = 1),   J = 35:  |H' - H| <= (65/16 + 1841/8 sqrt(n) + 941/16 sqrt(n (n + 1))) u     3217 u at n = 32

At H <= 1 this is 7.5 times the paper estimate of the table above (92.6 u) and 25 to 54 times the largest change found by measuring.
The measured starts have H = 1, so the second bound covers them too, at 119 to 254 times.
Measured near H = 2 with J = 35 at n = 32 (`CHAIN_DRIFT.md`): at most 8.7 u in one step. Over 2^20 steps the change grows about like j,
not sqrt(j), to at most 28,369 u; its sign seems to depend on J being even or odd. A measurement over some starts is not a bound.
The proof lets one particle and its two bonds share H, but takes sqrt(n) times the maximum for every 2-norm; the paper estimate does not.

An earlier version of this note aimed at H <= 2 with J = 18 and 350 u at n = 32. H <= 2 is now proved, with J = 35 and 3217 u. **The 350 u and
J = 18 are not proved**, and we do not know whether they can be.

## Route A or route B

**A: the evaluator walks the program for a fixed n.** Measured with `lean/time_chain.py` (kernel and elaboration, one run on a
shared machine; a second run agreed within a factor 1.5 for the cases above 7 s):

| n, J | 3, 1 | 3, 13 | 3, 18 | 8, 13 | 32, 1 |
|---|---|---|---|---|---|
| operations | 114 | 1314 | 1814 | 3094 | 1042 |
| seconds, small windows | 1.0 | 7.2 | 11.7 | 13.2 | 3.9 |

At 4 to 9 ms per operation, n = 32 with J = 18 (16,053 operations) would take 1 to 3 minutes. Time is not the obstacle. The windows are:

- With the windows that H <= 2E gives, there is no answer for n = 3, J = 13. One iteration plus a contraction by hand stays necessary.
- One iteration from windows on q gives D an error of 15,905 u at n = 3 and 1,633,483 u at n = 8, because the evaluator does not
  know that q_b - q_(b-1) is small. From windows on r it is 141 u for both.
- One absolute error per variable, summed over i, brings at least sqrt(n) into terms that do not need it.

**B: one checked calculation for a bond, one for a particle, and a sum over n by hand.** All bonds have the same window, so the kernel
time does not depend on n. The cost is Lean by hand: ball, contraction and energy step for vectors, the loops of `chainProg` for every n,
and the sums. The bond calculation takes the error of s as an input, since the error of y grows with n.

**B is what was done.** To work at all, A needs the same facts by hand, and then holds for one n.

## The state: q or r

**q (our default).** r = B q holds by definition. We give up a constant that is uniform in n: c grows like n, and the theorem says so.

**r, with r' = r + h B m.** The q' term becomes u sum |r_b V'(r_b)| <= 6uE. Measured on mixed starts: 2.95, 3.17, 1.82, 1.00 for the four n.
We give up r = B q: |r - B q| reached 98.9 u after 1000 steps at n = 32. The sum of the r_b then leaves 0, so the energy we
bound is that of a slightly different system, and positions need separate variables.

## What the program needs

- q, p, m, y per particle, r, s, D per bond; 2n state variables instead of 2.
- Order: all y, then all s and D, then all m. If m_i changes before y_(i+1) is computed, it is another iteration, and `chainG_sub` does
  not cover it. The last q_i and p_i read only their own particle, so they may be done in place.

## What changes in links 1 to 7

Status: links 1 to 7 are done, 7b as a test ([CHAIN_LINKS.md](CHAIN_LINKS.md) has the statements and the limits).

- **1, 2**: done, `physverify/pipeline_chain.py`. The input is n, the potential of one spring with its numbers, h and H_max; a list of springs may be given and
  must be the chain. `pipeline.py` and `pipeline_family.py` still demand one coordinate.
- **3 to 6**: done, `lean/LinksChain.lean` (statements) and `LinksChainExec.lean`, `LinksChainStep.lean`, `LinksChainS.lean` (proofs). `Link4`
  has partial derivatives, and a defect and a residual per particle. `Link5` and `Link6` keep the form of `LinksFamily.lean`.
- **Rounding**: done for the chain, in `lean/ChainBound*.lean` and `lean/ChainBoundGen.py`. `StepBoundEval.lean` is used unchanged. Joined
  to the Lagrangian by `links_of_check`. The command makes one certificate for the numbers of the file.
- **7**: done, `physverify/pipeline_chain.py`, with the printer `physverify/chain_c.py` and the reader of
  [C_LOOP_READER.md](C_LOOP_READER.md). For one particle: C printer `physverify/kernel_c.py`; C reader `lean/CReader.lean`, `CReaderProof.lean`. `readStep` takes any number of variables but no
  loops. Unrolled, n = 3 is about 4 times today's text, near the 20,586 characters that took 24 s and 1.5 GB. n = 32 is about 35
  times (estimate: many minutes, over 10 GB), so it needs loops in the reader, which is trusted.
- **Tests**: `test_pipeline_chain.py`; for link 7 also `test_pipeline_family.py`, `test_step_bound.py`, `test_c_reader.py`.

## What we give up

Symplecticity; any statement on the phase; a bound relative to a small H (c u E refers to the E of the window, shared by all n particles).

## Prior work

A short search. It found no machine-checked energy bound for a rounded coupled chain, which says little about what exists.

- [1] proves a C program for the 1D wave equation with fixed ends, a linear chain: rounding error at a point at most 78 * 2^-53 (k+1)(k+2)
  at step k, for any grid. Its energy is that of the exact scheme. (Read: sections 1 to 5; appendices in summary.)
- [2] bounds the error of the state for one harmonic oscillator (read in full). [3] bounds Jacobi iteration by a bound per component and a
  geometric sum in the maximum norm, close to our route (skimmed).
- [4] keeps a modified energy, also on a Fermi-Pasta-Ulam chain, and sees the energy error vary with the size of the state; no proved
  rounding bound in what we read (sections 1, 2, 4.1, parts of 3 and 4.2).
- [5] uses our difference quotient for one degree of freedom and sees a slow drift from round-off (main text read). [6] is an early
  energy-keeping method (abstract only).

[1] Sylvie Boldo, François Clément, Jean-Christophe Filliâtre, Micaela Mayero, Guillaume Melquiond, Pierre Weis. Wave Equation Numerical
Resolution: a Comprehensive Mechanized Proof of a C Program. J. Automated Reasoning 50(4), 2013. arXiv:1112.1795.
[2] Ariel E. Kellison, Andrew W. Appel. Verified Numerical Methods for Ordinary Differential Equations. NSV 2022.
[3] Ariel Kellison, Mohit Tekriwal, Jean-Baptiste Jeannin, Geoffrey Hulette. Towards Verified Rounding Error Analysis for Stationary
Iterative Methods. 2022.
[4] Stefan Bilbao, Michele Ducceschi, Fabiana Zama. Explicit Exactly Energy-conserving Methods for Hamiltonian Systems. arXiv:2206.12391.
[5] Jan L. Cieśliński, Bogusław Ratkiewicz. Energy-preserving numerical schemes of high accuracy for one-dimensional Hamiltonian systems.
J. Phys. A 44, 155206, 2011. arXiv:1009.2738.
[6] Robert A. LaBudde, Donald Greenspan. Energy and Momentum Conserving Methods of Arbitrary Order for the Numerical Integration of
Equations of Motion. I. Motion of a Single Particle. Univ. Wisconsin CS Technical Report 208, 1974.
