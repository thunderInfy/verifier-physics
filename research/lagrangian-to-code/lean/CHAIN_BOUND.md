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
* `ChainBoundS.lean` has the instance below without `Springs` or `ChainNums` in the statements: `chainS32_step`, `chainS32_steps`
  (n <= 32) and `chainS1024_step`, `chainS1024_steps` (n <= 1024). H is written out as a sum, h = 1/8, J = 37.

The kernel evaluates the certificate once for a bond and once for a particle. Its cost does not depend on N.

The proof is about rounding to a nearest binary64 number (any tie rule), for the program `chainProg`. It is not joined to C code.

## The instance

Sextic (1/2, 1/4, 1/8), h = 1/8.

* **E = 1 (H <= 2) does not close, and neither does E = 3/4, not even for n = 1.** The window of one iterate m needs
  |s| <= |r| + 2 h |m| and |m| <= |p| + h |D(r, s)|. With the three terms at their largest at once, the bound of |m| grows
  without limit. This is what the generator finds, not a theorem, and it says nothing about the program: the window is too coarse.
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

At n = 32 the k-step theorem holds for k up to about 2.8 * 10^9 steps, at n = 1024 up to about 1.4 * 10^8.

## Refused

* `chainS32_third`: the same numbers with J = 12, a third of 37. The generator finds no other numbers for J = 12 either (n = 1, 32). That no
  certificate exists for J = 12 is not proved.
* `chainS32_half`: the same numbers with h = 1/2. `half_refused`: at h = 1/2, E = 1/2 every certificate is refused, for every J.

## Against measured and estimated values

Largest |change of H| in one step, sextic, H <= 1, in u. Measured: the largest of the columns J_REF = 30, J needed and searched of
`../coupled_chain.json`, so not at J = 37. Tests, not a proof.

| n | measured | proved | ratio |
|---|---|---|---|
| 2 | 3.975 | 239.4 | 60 |
| 3 | 3.346 | 305.5 | 91 |
| 8 | 4.537 | 575.0 | 127 |
| 32 | 12.94 | 1572.9 | 122 |

The paper estimate of `../COUPLED.md` for H <= 1 is 92.6 u at n = 32, so the proved bound is 17 times larger. The 350 u given there earlier is
for H <= 2, which does not close here. Even against it the bound is 4.5 times larger. The error of y and s seen by the iterate makes
most of the difference (765 u), then the other errors inside one iterate (472 u), then q' (302 u; the paper estimate has 37.8 u).

## What is not sharp

* |q_i| <= sqrt((n+1)/2) |r|_2 uses the shorter side only. With both sides it would be sqrt(n+1)/2 |r|_2.
* The slope K is taken at the corner of the window. It multiplies the error of y and s.
* The residual in the 2-norm is sqrt(n) times its maximum.
* (1 + L)/(1 - L) = 2.21 on every local error.
* J = 37 is what the certificate needs. The tested chain needs 10 to 13 at H <= 1.

**A way to H <= 2 (float estimate, not proved, not in the generator).** One particle and its two bonds share one energy:
p^2/2 + V(r_b) + V(r_(b+1)) <= H. With that instead of three separate maxima, the bound of |m| closes at H = 2: |m| <= 2.06,
|s| <= 1.79, L = 0.55. At H = 1 it gives |m| <= 1.45 (2.37 now) and L = 0.26 (0.38 now). The maximum was taken on a grid, without rounding
errors.

## Files

`check_chain_bound.py` compiles everything below, prints statements and axioms, and checks that `ChainBoundS.lean` is what
`ChainBoundGen.py` writes. `check_chain_bound.json` is its record. One run, shared machine, each file with its Mathlib imports:

| file | seconds | content |
|---|---|---|
| `ChainBoundExact.lean` | 9.6 | matrix B, row and column sums, sizes of r, q from the energy |
| `ChainBoundRound.lean` | 6.0 | certificate, checker, statement parts |
| `ChainBoundSound.lean` | 14.6 | `Stretch` against B q, one `Round` against the exact G |
| `ChainBoundIterate.lean` | 7.6 | all iterates in the window, residual of the last |
| `ChainBoundEnergy.lean` | 25.9 | energy of one step from that residual, rounding of q' and p' |
| `ChainBound.lean` | 8.6 | one step, k steps |
| `ChainBoundS.lean` | 21.6 | instance and refused certificates |

Peak memory 3.07 GB. With the four files they import, 132 s.
