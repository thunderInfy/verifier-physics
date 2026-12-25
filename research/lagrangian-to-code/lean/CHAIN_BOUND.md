# The energy bound of one rounded step of the chain

n particles between two walls, joined by n + 1 springs V(r) = a1 r^2 + a2 r^4 + a3 r^6. The program is `chainProg n D J`
of `ChainProgram.lean`. The numbers below come from `ChainBoundGen.py` (exact rationals and the integer evaluator, all
roundings upward).

## Statement

```lean
theorem chain_step (S : Springs) {J : ℕ} {c : ChainNums ℚ} (hc : c.check S J = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    {env env' : ℕ → ℝ} {t : List Check} (run : RExec (chainProg n S.D J) env env' t) (hh : |env (2 * n)| ≤ c.h)
    (hH : S.H n env ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    AllOk t ∧ |S.H n env' - S.H n env| ≤ c.cn n * u * c.E ∧ env' (2 * n) = env (2 * n)
```

`c.cn n = A + B sqrt(n) + C sqrt(n) sqrt(n + 1)`, with A, B, C from the certificate.

**Proved** (`ChainBound.lean`; axioms propext, Classical.choice, Quot.sound; no `native_decide`). Also:

* `chain_steps`: if H_0 <= 2E and k c(n) u <= 2^-10, every rounded run has |H_j - H_0| <= j c(n) u E for j <= k and passes every check.
* `chain_steps_exist`: such a run exists from every such start.
* `ChainBoundS.lean` (H <= 1) and `ChainBoundS1.lean` (H <= 2) have the instances below without `Springs` or `ChainNums` in the
  statements: `chainS32_step`, `chainS32_steps` (n <= 32), `chainS1024_step`, `chainS1024_steps` (n <= 1024), and the same names with
  `chainS32E1`, `chainS1024E1` for H <= 2. H is written out as a sum, h = 1/8.

The kernel evaluates the certificate once for a bond and once for a particle. Its cost does not depend on N.

The proof is about rounding to a nearest binary64 number (any tie rule), for the program `chainProg`. It is not joined to C code.

## The window: one particle and its two bonds share H

The energy of particle i and its bonds b, b' is p^2/2 + V(r_b) + V(r_b') <= H. For any rational lam > 0, |p| <= lam/2 + p^2/(2 lam), so
every iterate m has

    |m| <= |p| + h/2 (|D_b| + |D_b'|) <= lam/2 + H/lam + 2 max_r [h/2 |D|(r, |r| + 2 h R) - V(r)/lam]

if the iterate before it has |m| <= R. The maximum is over one real r with V(r) <= H. The certificate holds lam, a bound W of the
maximum and R; R is above the right side by the rounding errors of one round, and all iterates stay below R by induction. The checker
tests the inequality of one bond on 64 cells of |r|: D at the right end of a cell, V at the left end. `bond_shared` and
`particle_shared` in `ChainBoundWindow.lean`.

The slope of the iteration map uses the same step. The two bonds of a particle have slopes K_b, K_b' of D(r, s) in s, and for any
rational mu >= 0

    K_b + K_b' <= mu H + 2 max_r [K(r) - mu V(r)],     L = h^2 (K_b + K_b')

(`slope_shared`; mu is `slope` in the certificate, the maximum is `W2`). The K of the certificate is an upper bound of (K_b + K_b')/2.

Exact rationals, every maximum an upper bound over the cells, no rounding errors of the program (h = 1/8, J least with L^J <= 1e-15):

| H <= | cells | R | lam | W | L, shared window only | J | mu | L, both shared | J |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 64 | 1.4502 | 23/16 | 0.0178 | 0.2569 | 26 | 15/2 | 0.1559 | 19 |
| 1 | 4096 | 1.4473 | 23/16 | 0.0164 | 0.2566 | 26 | 119/16 | 0.1489 | 19 |
| 2 | 64 | 2.0645 | 2 | 0.0322 | 0.5531 | 59 | 8 | 0.3489 | 33 |
| 2 | 4096 | 2.0586 | 2 | 0.0290 | 0.5518 | 59 | 127/16 | 0.3324 | 32 |
| 3 | 64 | 2.6680 | 17/8 | 0.0968 | 0.9075 | 356 | 135/16 | 0.5931 | 67 |
| 3 | 4096 | 2.5977 | 17/8 | 0.0613 | 0.8861 | 286 | 33/4 | 0.5517 | 59 |

## The instances

Sextic (1/2, 1/4, 1/8), h = 1/8. The numbers of the window, J and L are the same for N = 32 and 1024.

* **E = 1 (H <= 2)**: J = 35, L = 0.3490. |r_b| <= 1.2735, |s_b| <= 1.7899, |p_i| <= 2.0010, |m_i| <= 2.0654.
* **E = 1/2 (H <= 1)**: J = 20, L = 0.1558. |r_b| <= 1.0431, |s_b| <= 1.4059, |p_i| <= 1.4149, |m_i| <= 1.4512.

An earlier certificate gave p and the two bonds all of H each. It found |m_i| <= 2.3672, J = 37 at E = 1/2 and nothing at E = 1. That was
our window, not the program.

    E = 1:    c(n) = 4.0625 + 230.125 sqrt(n) + 58.8125 sqrt(n (n + 1))
    E = 1/2:  c(n) = 4.0625 +  93.125 sqrt(n) + 26.5625 sqrt(n (n + 1))

| c(n) E, so \|H' - H\| in u | J | n = 1 | n = 32 | n = 1024 |
|---|---|---|---|---|
| E = 1/2, no sharing (earlier) | 37 | 161.2 | 1572.9 | 31901.7 |
| E = 1/2, shared window | 27 | 89.5 | 945.5 | 20734.2 |
| E = 1/2, shared window and slope | 20 | 67.4 | 697.0 | 15098.7 |
| E = 1, shared window | 60 | 589.2 | 6091.4 | 129750.7 |
| E = 1, shared window and slope | 35 | 317.4 | 3217.0 | 67621.5 |

`ChainBoundS.lean` and `ChainBoundS1.lean` have the third and the last row, for n <= 32 and n <= 1024. The parts of c(n) E, and errors, in u
(the column n is the certificate for N = n; the one for N = 1 is output of the generator only):

| | E = 1/2: n = 1 | 32 | 1024 | E = 1: n = 1 | 32 | 1024 |
|---|---|---|---|---|---|---|
| rounding of p' | 2.0 | 2.0 | 2.0 | 4.0 | 4.0 | 4.0 |
| rounding of q' | 15.0 | **291.1** | **8731.1** | 46.3 | 899.3 | 26961.5 |
| iteration stopped after J rounds | 1.2 | 6.8 | 38.3 | 5.5 | 30.9 | 174.8 |
| one iterate, without y and s | **37.2** | 210.2 | 1189.0 | **182.4** | 1032.0 | 5837.7 |
| error of y and s in the iterate | 12.0 | 186.1 | 5113.4 | 79.0 | **1249.3** | **34605.5** |
| error of a position y | 1.8 | 6.1 | 32.4 | 2.5 | 8.6 | 45.8 |
| error of a bond length s | 5.0 | 13.6 | 66.2 | 6.8 | 19.1 | 93.4 |
| residual of the last iterate, one particle | 17.8 | 25.2 | 70.0 | 66.7 | 102.1 | 317.2 |

The k-step theorem holds for k up to about 6.3 * 10^9 (n = 32) and 2.9 * 10^8 (n = 1024) steps at E = 1/2, and 2.7 * 10^9 and 1.3 * 10^8
at E = 1.

Larger E, generator only, not compiled in Lean: E = 5/4, 11/8, 3/2, 13/8 close with J = 46, 55, 67, 87, at N = 32 and 1024. E = 7/4 needs
J = 129, above our cap of 96. At E = 2 the generator finds no window.

## Refused

* `chainS32_third`, `chainS32E1_third`: the same numbers with a third of J (6 and 11). The generator finds no other
  numbers for these J either (N = 32). That none exist is not proved.
* `chainS32_half`, `chainS32E1_half`: the same numbers with h = 1/2. `half_refused`: at h = 1/2 and E >= 1/2 every certificate is
  refused, for every J.

## Against measured values

Largest |change of H| in one step, sextic, in u. Measured: the largest of the columns J_REF = 30, J needed (10 to 13) and searched of
`../coupled_chain.json`, so not at the J proved. All starts have H = 1, so both theorems cover them; no start is near H = 2. Tests, not a proof.

| n | measured | proved, H <= 1 | ratio | proved, H <= 2 | ratio |
|---|---|---|---|---|---|
| 2 | 3.975 | 100.4 | 25 | 473.6 | 119 |
| 3 | 3.346 | 128.7 | 38 | 606.4 | 181 |
| 8 | 4.537 | 246.4 | 54 | 1154.0 | 254 |
| 32 | 12.94 | 697.0 | 54 | 3217.0 | 249 |

The 350 u at n = 32 for H <= 2 that `../COUPLED.md` once aimed at is **not proved**: the bound here is 3217 u,
9 times larger. The paper estimate there for H <= 1 is 92.6 u at n = 32; the proved 697 u is 7.5 times larger.

## What is not sharp

* |q_i| <= sqrt((n+1)/2) |r|_2 uses the shorter side only. With both sides it would be sqrt(n+1)/2 |r|_2.
* The slope of each bond is taken with s anywhere in |s| <= |r| + 2 h R, and on only 64 cells. K multiplies the error of y and s.
* The error of V' and of D inside one iterate is taken at the corner of the window.
* The residual in the 2-norm is sqrt(n) times its maximum.
* (1 + L)/(1 - L) on every local error: 1.37 at E = 1/2, 2.07 at E = 1.
* J is what the certificate needs. The tested chain needs 10 to 13 at H <= 1.

## Files

`check_chain_bound.py` compiles everything below, prints statements and axioms, and checks that both instance files are what
`ChainBoundGen.py` writes. `check_chain_bound.json` is its record. One run, shared machine, each file with its Mathlib imports:

| file | seconds | content |
|---|---|---|
| `ChainBoundExact.lean` | 8.4 | matrix B, row and column sums, sizes of r, q from the energy |
| `ChainBoundWindow.lean` | 5.1 | one particle and its two bonds share one energy |
| `ChainBoundRound.lean` | 6.0 | certificate, checker, statement parts |
| `ChainBoundSound.lean` | 18.1 | `Stretch` against B q, one `Round` against the exact G |
| `ChainBoundIterate.lean` | 7.1 | all iterates in the window, residual of the last |
| `ChainBoundEnergy.lean` | 25.5 | energy of one step from that residual, rounding of q' and p' |
| `ChainBound.lean` | 7.9 | one step, k steps |
| `ChainBoundS.lean`, `ChainBoundS1.lean` | 17.8, 11.9 | instances and refused certificates |

Peak memory 3.09 GB. With the four files they import, 144 s.
