# How the energy of the chain changes over long runs

Everything here is **MEASURED**, by running the compiled C from chosen starts. A measurement over some starts is not a bound. What is
proved is in `lean/CHAIN_BOUND.md`. Numbers: `chain_drift.json`, `chain_parity.json`. Unit: u = 2^-53. V(r) = r^2/2 + r^4/4 + r^6/8, h = 1/8.

## Results

H_0 is just below 2 or 1. **J = 20 at H = 2 is outside what is proved**; the theorem there needs J = 35.
There are 20 starts for each n up to 32, and 5 for n = 1024.

| n | H | J | largest change in one step | proved, one step | largest abs(H_j - H_0) | steps | exponent, least / median / largest | growth |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 35 | 8.3 u | 317 u | 357,355 u | 2^22 | 0.98 / 0.98 / 0.98 | j |
| 1 | 2 | 20 | 8.5 u | none | 364,108 u | 2^22 | 0.98 / 0.98 / 0.99 | j |
| 1 | 1 | 35 | 4.0 u | 317 u | 85,552 u | 2^22 | 0.92 / 0.93 / 0.94 | j |
| 1 | 1 | 20 | 4.5 u | 67.4 u | 86,796 u | 2^22 | 0.92 / 0.93 / 0.94 | j |
| 2 | 2 | 35 | 8.5 u | 474 u | 569,343 u | 2^22 | 0.94 / 0.98 / 0.99 | j |
| 2 | 2 | 20 | 9.8 u | none | 563,285 u | 2^22 | 0.93 / 0.98 / 0.99 | j |
| 2 | 1 | 35 | 3.8 u | 474 u | 111,669 u | 2^22 | 0.69 / 0.90 / 0.97 | j |
| 2 | 1 | 20 | 3.6 u | 100 u | 107,056 u | 2^22 | 0.71 / 0.90 / 0.97 | j |
| 3 | 2 | 35 | 7.7 u | 606 u | 270,853 u | 2^22 | 0.92 / 0.96 / 0.99 | j |
| 3 | 2 | 20 | 7.6 u | none | 269,944 u | 2^22 | 0.93 / 0.96 / 0.99 | j |
| 3 | 1 | 35 | 3.8 u | 606 u | 74,591 u | 2^22 | 0.72 / 0.90 / 0.95 | not clear |
| 3 | 1 | 20 | 3.9 u | 129 u | 76,362 u | 2^22 | 0.74 / 0.91 / 0.96 | not clear |
| 32 | 2 | 35 | 8.6 u | 3217 u | 28,369 u | 2^20 | 0.88 / 0.91 / 0.93 | j |
| 32 | 2 | 20 | 8.4 u | none | 30,259 u | 2^20 | 0.88 / 0.92 / 0.94 | j |
| 32 | 1 | 35 | 3.8 u | 3217 u | 17,546 u | 2^20 | 0.86 / 0.89 / 0.93 | j |
| 32 | 1 | 20 | 3.7 u | 697 u | 15,089 u | 2^20 | 0.84 / 0.88 / 0.92 | j |
| 1024 | 2 | 35 | 14.2 u | 67,621 u | 20,689 u | 2^16 | 0.57 / 0.96 / 0.98 | not clear |
| 1024 | 2 | 20 | 19.2 u | none | 21,653 u | 2^16 | 0.42 / 0.93 / 0.98 | not clear |
| 1024 | 1 | 35 | 8.4 u | 67,621 u | 11,210 u | 2^16 | 0.69 / 0.95 / 0.98 | not clear |
| 1024 | 1 | 20 | 10.2 u | 15,099 u | 11,220 u | 2^16 | 0.65 / 0.96 / 0.98 | not clear |

"Exponent" is 1/2 for a random walk and 1 for a steady drift. The rule for the last column was fixed before the full run.

**The error does not grow like sqrt(j). In long runs it is close to a steady drift, like j.** The rule says "j" in 14 of 20 cases,
"not clear" in 6 and "sqrt(j)" in none. In each "not clear" case at least 4 of 5 starts are above 0.85. The low ones at n = 1024 are
the start in one mode, which had moved by at most 46 u after 2^16 steps. In the first few hundred steps the change goes both ways and
looks like noise; in most runs the drift shows after a few thousand steps.

**The drift goes up for J = 20 and down for J = 35.** For n = 1, 2, 3 and 32, H ended higher in all 160 runs with J = 20 and lower in all
160 with J = 35. At n = 1024 this is so for 4 of 5 starts at each H; the exception is again the one mode. The average rate over a run
was at most 0.14 u per step for n <= 32 and 0.33 u for n = 1024. The largest drift, 569,343 u, is 6.3e-11.

**The reason seems to be whether J is even or odd, not how large it is.** `chain_parity.py` runs J = 20, 21, 35, 36, 50 and 51 from
the same starts, over 2^15 steps for n <= 3, 2^14 for n = 32 and 2^9 for n = 1024. For n <= 3, J = 36 and 50 give the same doubles as J = 20
at every step we looked at, and J = 35 and 51 the same as J = 21. For n = 32 and 1024 this holds for 4 of 5 starts; for the fifth (one
particle) the numbers that differ are below 1e-17. J = 20 and J = 21 round about 3 to 6 % of single steps differently for n <= 3, 21 to
23 % for n = 32 and 85 % for n = 1024. This fits an iteration that ends by jumping between two neighbouring values, so that J decides
at which one it stops. We have not looked at the iterates themselves, and we have not proved any of this. A later measurement does look at
them, and at the cause of the drift: `CHAIN_ITERATES.md`.

**No measured change is above a proved bound.** The largest ratio for one step is 0.067 (n = 1, H = 1, J = 20), and for j steps, against
j times the bound, 0.035 (same case). At n = 32 they are 0.0054 and 0.0017 for H = 1, J = 20, and 0.0027 and 0.0012 for H = 2, J = 35.
The ratio for j steps is largest for small j. At the end of the runs it was at most 0.00031.

## Stopping after J rounds, and rounding

Largest change of H in one step from stopping alone, over all starts and a search for worse ones:

| | J = 8 | J = 12 | J = 16 | J = 20 | J = 35 |
|---|---|---|---|---|---|
| H = 2, n = 32 | 9.9e7 u | 1.5e4 u | 2.6 u | **0.00045 u** | **4.1e-18 u** |
| H = 1, n = 32 | 4.8e5 u | 8.7 u | 0.00017 u | 3.3e-9 u | 8.8e-27 u |

The J = 12 and 16 columns come from the same starts, not from a search of their own. For n = 1, 2, 3 and 1024 stopping was at most
0.0004 u at J = 20, H = 2, and 2.0e-18 u at J = 35.

We had guessed that at J = 20 near H = 2 stopping could dominate for bad starts. **In these starts it did not**: it is more than 10,000 times
smaller than the largest rounding error. The proof only gives a contraction of 0.349 per round, and the iteration was faster than that
here. This does not show that no bad start exists. Near H = 2 stopping and rounding have a similar size at J = 16.

## Checks that the measurement can see an error

- J = 8: the largest change in one step was 894 to 11 million times that of J = 35. For n <= 3 the energy rose in every run.
- Wrong force, `t_d[i + 1]` changed to `t_d[i]`: at least 2.6e12 u in one step. Wrong slope, `1.0 / 8.0` changed to `1.0 / 9.0`: at least
  1.4e9 u. Starts in one bond are left out here: they are at rest, and without a force nothing moves.

## Method

- **Program**: the text of `physverify/chain_c.py`, unchanged, with the compiler flags of the pipeline. We add only a `main` that reads
  starts and writes states.
- **Energy**: computed from the doubles in exact rationals. It has no error of its own.
- **Starts**, seeded, H_0 below the level by 2^-40 of it: random; energy in one bond; one particle moving; one normal mode; uniform.
  4 of each for n <= 32, 1 of each for n = 1024. For n <= 32 also 200 of each for a single step, and two searches: change low bits to make the
  change of H larger, and move the start to make stopping worse. The rules are in the docstring of `chain_drift.py`.
- **Which steps**: the state is read at the start of the run, around powers of 2 and at 1024 (n = 1024: 256) places spread evenly. The
  largest change in one step is over these steps, not over all steps of the run.
- **Exponent**: slope of the root mean square change of H against the time between two readings, one number for each start. "sqrt(j)" needs
  9 of 10 starts in the range that simulated random walks give (0.39 to 0.58; n = 1024: 0.36 to 0.62), "j" needs 9 of 10 above 0.85.
- **Stopping**: the same step from the same doubles with 256 bits after the point. Rounding is the measured change minus that.
- **Again**: `chain_drift.py` takes about a minute for a small plan. The full plan took 34 minutes with 2 processes:
  `chain_drift.py --full --state DIR --write`, and it can be resumed. `chain_parity.py --write` takes about a minute.

## What is not measured

- Other h, other potentials, H above 2, other compilers, flags or machines.
- More than 2^22 steps (2^20 for n = 32, 2^16 for n = 1024). We do not know whether the drift goes on at the same rate.
- The worst start. The searches are short, and there is none for n = 1024.
- The drift for J = 21 and 36 over the full lengths. Even against odd was compared over shorter runs only.
- Whether stopping when the iteration no longer changes, or taking the mean of two rounds, removes the drift. That is worth a try.
