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

Exact rationals, every maximum an upper bound over the cells, no rounding errors of the program (h = 1/8, J least with L^J <= 1e-15):

| H <= | cells | R | lam | W | L | J |
|---|---|---|---|---|---|---|
| 1 | 64 | 1.4502 | 23/16 | 0.0178 | 0.2569 | 26 |
| 1 | 4096 | 1.4473 | 23/16 | 0.0164 | 0.2566 | 26 |
| 2 | 64 | 2.0645 | 2 | 0.0322 | 0.5531 | 59 |
| 2 | 4096 | 2.0586 | 2 | 0.0290 | 0.5518 | 59 |
| 3 | 64 | 2.6680 | 17/8 | 0.0968 | 0.9075 | 356 |
| 3 | 4096 | 2.5977 | 17/8 | 0.0613 | 0.8861 | 286 |

## The instances

Sextic (1/2, 1/4, 1/8), h = 1/8. The numbers of the window, J and L are the same for N = 32 and 1024.

* **E = 1 (H <= 2)**: J = 60, L = 0.5537. |r_b| <= 1.2735, |s_b| <= 1.7899, |p_i| <= 2.0010, |m_i| <= 2.0654.
* **E = 1/2 (H <= 1)**: J = 27, L = 0.2573. |r_b| <= 1.0431, |s_b| <= 1.4059, |p_i| <= 1.4149, |m_i| <= 1.4512.

An earlier certificate gave p and the two bonds all of H each. It found |m_i| <= 2.3672, J = 37 at E = 1/2 and nothing at E = 1. That was
our window, not the program.

    E = 1:    c(n) = 4.0625 + 424.8125 sqrt(n) + 113.375 sqrt(n (n + 1))
    E = 1/2:  c(n) = 4.0625 + 123.1875 sqrt(n) +  36.625 sqrt(n (n + 1))

| c(n) E, so \|H' - H\| in u | n = 1 | n = 32 | n = 1024 |
|---|---|---|---|
| E = 1/2, earlier window | 161.2 | 1572.9 | 31901.7 |
| E = 1/2 | 89.5 | 945.5 | 20734.2 |
| E = 1 | 589.2 | 6091.4 | 129750.7 |

## Refused

* `chainS32_third`, `chainS32E1_third`: the same numbers with a third of J. That no certificate exists for this J is not proved.
* `chainS32_half`, `chainS32E1_half`: the same numbers with h = 1/2. `half_refused`: at h = 1/2 and E >= 1/2 every certificate is
  refused, for every J.

## Against measured values

Largest |change of H| in one step, sextic, in u. Measured: the largest of the columns J_REF = 30, J needed (10 to 13) and searched of
`../coupled_chain.json`, so not at the J proved. All starts have H = 1, so both theorems cover them; no start is near H = 2. Tests, not a proof.

| n | measured | proved, H <= 1 | ratio | proved, H <= 2 | ratio |
|---|---|---|---|---|---|
| 2 | 3.975 | 134.0 | 34 | 882.5 | 222 |
| 3 | 3.346 | 172.2 | 52 | 1132.6 | 338 |
| 8 | 4.537 | 331.6 | 73 | 2167.6 | 478 |
| 32 | 12.94 | 945.5 | 73 | 6091.4 | 471 |

The 350 u at n = 32 for H <= 2 that `../COUPLED.md` once aimed at is **not proved**: the bound here is 6091 u.

## What is not sharp

* |q_i| <= sqrt((n+1)/2) |r|_2 uses the shorter side only. With both sides it would be sqrt(n+1)/2 |r|_2.
* The slope K is taken at the corner of the window. It multiplies the error of y and s.
* The residual in the 2-norm is sqrt(n) times its maximum.
* (1 + L)/(1 - L) on every local error: 3.5 at E = 1.
* J is what the certificate needs. The tested chain needs 10 to 13 at H <= 1.

## Files

`check_chain_bound.py` compiles everything below, prints statements and axioms, and checks that both instance files are what
`ChainBoundGen.py` writes. `check_chain_bound.json` is its record. One run, shared machine, each file with its Mathlib imports:

| file | seconds | content |
|---|---|---|
| `ChainBoundExact.lean` | 7.7 | matrix B, row and column sums, sizes of r, q from the energy |
| `ChainBoundWindow.lean` | 4.9 | one particle and its two bonds share one energy |
| `ChainBoundRound.lean` | 5.7 | certificate, checker, statement parts |
| `ChainBoundSound.lean` | 15.3 | `Stretch` against B q, one `Round` against the exact G |
| `ChainBoundIterate.lean` | 6.9 | all iterates in the window, residual of the last |
| `ChainBoundEnergy.lean` | 24.7 | energy of one step from that residual, rounding of q' and p' |
| `ChainBound.lean` | 7.6 | one step, k steps |
| `ChainBoundS.lean`, `ChainBoundS1.lean` | 18.8, 9.1 | instances and refused certificates |

Peak memory 3.01 GB. With the four files they import, 137 s.
