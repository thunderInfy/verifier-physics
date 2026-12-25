# Why the energy of the chain drifts: the last rounds of the iteration

Everything here is **MEASURED**, over some starts. No number is a bound and nothing is proved. Numbers: `chain_iterates.json`. Unit:
u = 2^-53. The runs, starts and levels (H_0 just below 2 or 1) are those of `CHAIN_DRIFT.md`, where H drifts like j, up for J = 20 and
down for J = 35. **J = 20 at H = 2 is outside what is proved** (`lean/CHAIN_BOUND.md`). Nothing is proved about the other rules below.

That round-off can make H drift like j in an implicit Runge-Kutta method, and that the way the iteration is stopped is one cause, is
known: Hairer, McLachlan and Razakarivony, "Achieving Brouwer's law with implicit Runge-Kutta methods", BIT 48 (2008). We only
measure which part of this happens in our program.

## Answer

**Nearly all of the drift comes from the steps in which the iteration ends by alternating between two vectors of doubles, so that J even or odd
picks one.** In most steps the iteration settles on one vector. It alternates in 2 to 4 % of the steps for n = 1 and 2, 3 to 5 % for n = 3
and 21 to 24 % for n = 32. Those few steps carry 96 to 105 % of the drift.

We do not know why the even choice raises H on average and the odd one lowers it.

Mean change of H per step, in u, over 2^22 steps (n = 32: 2^20). "±" is the standard error over the starts. In brackets: the median
exponent, 1/2 for a random walk and 1 for a steady drift.

| n | H | starts | J even (20, 36) | J odd (21, 35) | 20 or 21, random | 35 or 36, random | rule of 2008 |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 14 | +0.0839 ± 0.0004 (0.98) | -0.0827 ± 0.0005 (0.98) | -0.0008 ± 0.0004 (0.52) | -0.0002 ± 0.0003 (0.51) | -0.0032 ± 0.0004 (0.56) |
| 1 | 1 | 14 | +0.0195 ± 0.0002 (0.93) | -0.0195 ± 0.0001 (0.93) | -0.0001 ± 0.0002 (0.47) | +0.0000 ± 0.0002 (0.50) | +0.0054 ± 0.0001 (0.72) |
| 2 | 2 | 15 | +0.0720 ± 0.0076 (0.98) | -0.0695 ± 0.0063 (0.98) | -0.0001 ± 0.0002 (0.50) | +0.0001 ± 0.0004 (0.51) | -0.0070 ± 0.0064 (0.84) |
| 2 | 1 | 15 | +0.0126 ± 0.0014 (0.89) | -0.0127 ± 0.0015 (0.89) | -0.0002 ± 0.0001 (0.48) | -0.0000 ± 0.0001 (0.52) | +0.0032 ± 0.0009 (0.64) |
| 3 | 2 | 16 | +0.0433 ± 0.0026 (0.96) | -0.0434 ± 0.0027 (0.96) | +0.0001 ± 0.0002 (0.49) | +0.0002 ± 0.0002 (0.48) | +0.0040 ± 0.0013 (0.55) |
| 3 | 1 | 16 | +0.0112 ± 0.0011 (0.90) | -0.0110 ± 0.0011 (0.89) | +0.0000 ± 0.0001 (0.48) | -0.0001 ± 0.0001 (0.50) | -0.0006 ± 0.0003 (0.52) |
| 32 | 2 | 10 | +0.0216 ± 0.0011 (0.92) | -0.0205 ± 0.0012 (0.91) | +0.0001 ± 0.0003 (0.48) | +0.0001 ± 0.0002 (0.48) | -0.0059 ± 0.0006 (0.72) |
| 32 | 1 | 10 | +0.0099 ± 0.0008 (0.90) | -0.0099 ± 0.0011 (0.89) | +0.0000 ± 0.0002 (0.49) | +0.0000 ± 0.0002 (0.46) | +0.0040 ± 0.0013 (0.75) |

- **Fixed J.** Every even run went up and every odd run down. J = 36 gave the same recorded changes of H as J = 20, and J = 35 the
  same as J = 21, in every run.
- **Random parity.** The growth looks like a random walk: "sqrt(j)" in 15 of 16 cases and "not clear" in one, where the exponents are
  low (0.33 to 0.57), not high.
- **Rule of 2008.** The drift is smaller but **not gone**. The growth is "not clear" in all 8 cases and "sqrt(j)" in none. For n = 1 all 14
  starts went down at H = 2 and all 14 up at H = 1. For n = 2, H = 2 single starts still drift by up to 0.051 u per step, against
  0.134 u for J = 20. **We do not know the cause of the drift that is left.** The paper names a second cause of drift: Runge-Kutta
  coefficients that are not exact doubles. With only the stopping changed, its runs still drifted; with both changed, the error grew like
  sqrt(t). Inexact coefficients cannot be the cause here: every constant in our C text (1/2, 1/4, 1/8 and 2) and h = 1/8 is an exact double.
  We know two differences from the paper: we do not use compensated summation, and we read its update in our own way (see "Method"). We
  have not tested whether either one matters.

## Verdicts

The predictions and rules were fixed in the docstring of `chain_iterates.py` before the full run, and did not change.

**P1, random parity mostly removes the linear part: holds in all 16 cases.** The mean random rate is at most 1.6 % of the smaller fixed
rate (allowed: 20 %), and no exponent is above 0.85. This alone is weak: if even gives +a and odd gives -a for whatever reason, a mix gives about 0.
Random parity agrees with the plain average of the two fixed rates in 15 of 16 cases. In the other one (n = 1, H = 2, 20 or 21) it is lower by
0.0014 u, 2.9 standard errors. So P1 says little more than that the two parities cancel.

**P2, the drift is in the steps where J and J + 1 differ: holds in 13 of 16 cases, not clear in 3, fails in none.** Every step was taken with
J and with J + 1 from the same doubles:

| n | H | J | steps that differ | mean, all steps | mean where they agree | mean where they differ, for J / J + 1 | share of the drift in steps that differ | P2 |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 20 | 3.0 % | +0.0838 | +0.0007 ± 0.0009 | +2.76 / -2.76 | 99 % | holds |
| 1 | 2 | 35 | 3.0 % | -0.0833 | -0.0008 ± 0.0009 | -2.75 / +2.75 | 99 % | holds |
| 1 | 1 | 20 | 2.0 % | +0.0200 | +0.0004 ± 0.0005 | +0.99 / -0.99 | 98 % | holds |
| 1 | 1 | 35 | 2.0 % | -0.0196 | -0.0001 ± 0.0005 | -0.99 / +0.99 | 99 % | holds |
| 2 | 2 | 20 | 3.7 % | +0.0733 | +0.0024 ± 0.0009 | +1.91 / -1.91 | 97 % | not clear |
| 2 | 2 | 35 | 3.8 % | -0.0695 | -0.0023 ± 0.0009 | -1.79 / +1.77 | 97 % | not clear |
| 2 | 1 | 20 | 2.5 % | +0.0121 | -0.0006 ± 0.0004 | +0.50 / -0.51 | 105 % | holds |
| 2 | 1 | 35 | 2.4 % | -0.0129 | -0.0004 ± 0.0004 | -0.52 / +0.52 | 97 % | holds |
| 3 | 2 | 20 | 5.0 % | +0.0425 | +0.0004 ± 0.0007 | +0.83 / -0.84 | 99 % | holds |
| 3 | 2 | 35 | 5.0 % | -0.0435 | -0.0017 ± 0.0007 | -0.83 / +0.84 | 96 % | not clear |
| 3 | 1 | 20 | 3.5 % | +0.0113 | +0.0003 ± 0.0003 | +0.31 / -0.31 | 97 % | holds |
| 3 | 1 | 35 | 3.4 % | -0.0110 | +0.0001 ± 0.0003 | -0.32 / +0.32 | 101 % | holds |
| 32 | 2 | 20 | 23.2 % | +0.0226 | +0.0011 ± 0.0009 | +0.09 / -0.09 | 96 % | holds |
| 32 | 2 | 35 | 23.2 % | -0.0211 | -0.0001 ± 0.0010 | -0.09 / +0.09 | 100 % | holds |
| 32 | 1 | 20 | 21.6 % | +0.0091 | -0.0004 ± 0.0005 | +0.04 / -0.04 | 103 % | holds |
| 32 | 1 | 35 | 21.5 % | -0.0097 | -0.0003 ± 0.0004 | -0.04 / +0.04 | 98 % | holds |

In the three "not clear" cases the mean where J and J + 1 agree is 2.4 to 2.6 standard errors from 0, in the direction of the drift. Chance alone
should give about one such case in 16, so there may be a small second effect. It would be 3 to 4 % of the drift in these cases.

**P3, the rule of 2008.** There was no prediction. It never reached the cap of 80 rounds. It took 10.2 to 12.1 rounds on average
and 41 at most (n = 32). The final D was 0 in 95 to 98 % of the steps for n <= 3 and in 76 to 78 % for n = 32. The largest final D was 4 u.

## The last rounds

At sampled steps of the orbits of J = 20 and J = 35 the iteration ran on to round 80. "Alternates" means that the whole vector `t_m`
has period 2. We saw no longer period.

| n | H | vectors looked at | alternates, J = 20 / J = 35 | settled or alternating from round: median / latest |
|---|---|---|---|---|
| 1 | 2 | 7168 | 2.8 % / 2.9 % | 10 / 15 |
| 1 | 1 | 7168 | 2.1 % / 2.1 % | 9 / 13 |
| 2 | 2 | 7680 | 3.6 % / 3.9 % | 10 / 18 |
| 2 | 1 | 7680 | 2.3 % / 2.7 % | 9 / 15 |
| 3 | 2 | 8192 | 5.3 % / 5.2 % | 11 / 18 |
| 3 | 1 | 8192 | 3.3 % / 3.8 % | 10 / 14 |
| 32 | 2 | 2560 | 23.6 % / 23.5 % | 10 / 40 |
| 32 | 1 | 2560 | 21.3 % / 21.9 % | 10 / 33 |
| 1024 | 2 | 160 | 88 % / 86 % | 10 / 73 |
| 1024 | 1 | 160 | 84 % / 86 % | 10 / 73 |

- **Before round 20**: always for n <= 3. For n = 32, 2 of 2560 vectors in each case took longer than 20 rounds. For n = 1024 it was 20 to
  22 of 160, and 2 of 160 had not settled by round 80. Those 2 are starts with one moving particle.
- **One particle**: `t_m` of a single particle alternates in 1.5 to 2.9 % of cases for n <= 3, 1.2 to 1.3 % for n = 32 and 1.2 to 1.7 % for n = 1024.
  A longer chain alternates more often because it has more particles.
- **The gap** is at most 2.5 u; the median is 0.5 to 2 u for n <= 3, 0.125 to 0.25 u for n = 32 and 0.016 to 0.031 u for n = 1024. The two values are
  neighbouring doubles in 70 to 84 % of the alternating particles for n <= 32 and in 30 to 43 % for n = 1024. The rest are further apart. When `t_m` is
  close to 0, doubles are very dense and a gap of a fraction of u can be many doubles.
- The share of vectors that alternate is close to the share of steps in which J and J + 1 give different doubles.

## Method

- **Programs**: the text of `physverify/chain_c.py` with small replacements, made in the script. That file is not changed.
- **Same bits, checked first**: with J = 20, 21, 35 and 36 fixed, each of the three changed programs gave the same doubles as the unchanged text
  after every step, from every start: 10^4 steps for n <= 3, 10^3 for n = 32 and 50 for n = 1024.
- **Starts**: those of `chain_drift.py`, 4 of each of 5 kinds for n <= 3, 2 for n = 32 and 1 for n = 1024. Mirror images of an earlier start
  are left out, because they repeat the same run. That leaves the counts in the first table.
- **The rule of 2008 here**: D(k) is the largest change of `t_m` over the particles in round k. Stop at the first k with D(k) = 0, or with D(k) >= D(k-1).
  Then `t_m` of round k-1 is used for both q and p. The paper uses f(Y(k-1)) in the update; read literally, that would be round k-1 for q and round k for p.
  The two readings are the same when D(k) = 0. The paper also uses compensated summation, and we do not.
- **Split by step**: 2^19 steps for each start (n = 32: 2^17). Energies have 113 bits, and their changes add up to the exact rational change within
  1e-11 u. Standard errors come from blocks of 1024 steps. With blocks of 4096 those of the steps that agree change by at most 5 %, so that P2 does not
  depend on this. Those of the steps that differ grow by up to 1.7 times for n > 1, so the errors for that column in the record are too small.
- **Again**: `chain_iterates.py` takes about a minute for a small plan. The full plan took 35 minutes with 2 processes:
  `chain_iterates.py --full --state DIR --write`, and it can be resumed.

**Seen before the script was committed.** One complete run of the small plan (2^12 to 2^14 steps, one start of each kind, n <= 32), with
all its tables and verdicts. It was too short to decide much: P2 was "not clear" in 14 of 16 cases. The predictions, rules and the full plan were already
written and were not changed after it. Before that, a first small run stopped because a histogram had no place for very small D, which we fixed.
Two helper scripts printed values of D for some steps and running times.

## What is not measured

- Why the even choice raises H and the odd one lowers it.
- Where the drift left by the rule of 2008 comes from.
- Long runs and the split by step for n = 1024. There only the last rounds were looked at.
- More than 2^22 steps (n = 32: 2^20), other h, other potentials, H above 2, other compilers or machines.
- The literal reading of the 2008 update, compensated summation, and the mean of the two last rounds.
