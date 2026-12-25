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

`c.cn n = A + B sqrt(n) + C sqrt(n) sqrt(n + 1)`, with A, B, C from the certificate. Status: type-checked, proof open.

## The instance

Sextic (1/2, 1/4, 1/8), h = 1/8.

* **E = 1 (H <= 2) does not close, and neither does E = 3/4, not even for n = 1.** The window of one iterate m needs
  |s| <= |r| + 2 h |m| and |m| <= |p| + h |D(r, s)|. With the three terms at their largest at once, the bound of |m| grows
  without limit. This says nothing about the program: it is the window that is too coarse.
* **E = 1/2 (H <= 1) closes**, for every N that was tried (1, 32, 1024), with J = 37, L = 0.3774, K = 12.08.

|r_b| <= 1.0431, |s_b| <= 1.6349, |p_i| <= 1.4149, |m_i| <= 2.3672, |r|_2 <= 1.4149, |D| <= 7.618, h Dmax = 0.9523.

    c(n) = 4.0625 + 240.875 sqrt(n) + 54.75 sqrt(n (n + 1))

| | n = 1 | n = 32 | n = 1024 |
|---|---|---|---|
| error of a position y | 2.01 u | 6.34 u | 32.63 u |
| error of a bond length s | 5.65 u | 14.32 u | 66.90 u |
| error of one iterate, without y | 13.33 u | 13.33 u | 13.33 u |
| residual of the last iterate, one particle | 50.25 u | 79.20 u | 254.82 u |
| c(n) | 322.4 | 3145.8 | 63803.4 |
| c(n) E, so \|H' - H\| in u | 161.2 | 1572.9 | 31901.7 |
| of it: rounding of p' | 2.00 | 2.00 | 2.00 |
| rounding of q' | 16.90 | 302.04 | 8792.83 |
| iteration stopped after J rounds | 5.35 | 30.28 | 171.27 |
| one iterate, without y and s | 83.44 | 472.00 | 2670.03 |
| error of y and s in the iterate | 53.39 | 765.42 | 20232.34 |

## What is not sharp

* |q_i| <= sqrt((n+1)/2) |r|_2 uses the shorter side only. With both sides it would be sqrt(n+1)/2 |r|_2.
* The slope K is taken at the corner of the window. It multiplies the error of y and s.
* The residual in the 2-norm is sqrt(n) times its maximum.
* (1 + L)/(1 - L) = 2.21 on every local error.
* J = 37 is what the certificate needs. The tested program needs 16 or 17.
