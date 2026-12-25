# HLL / HLLC wave speeds and the minimum entropy principle

Question: for which cheap speeds does the HLL middle state U* of the 1-D Euler equations (ideal gas) keep
`s(U*) >= min(s(UL), s(UR))`, `s = p/rho^gamma`, for all data? Estimates: OWN (each side its own u ∓ a), DAVIS (min / max
over both sides), EINFELDT (own side combined with the Roe speed), PVRS (Toro's pressure-based speeds), PVRS+MIN (both).

## Outcome: STOP RULE 3 fired. This is a remark, not a paper.

| Rule | Fired? | Why |
|---|---|---|
| 1, already published | no | No proof for DAVIS found, and no sharp condition. One source asserts DAVIS without proof |
| 2, DAVIS violated | no, on the listed gammas 1.05, 1.4, 5/3, 3, 5 | But DAVIS is false for large gamma: exact violation at gamma = 11 |
| 3, PVRS harmless in runs | **yes** | PVRS is GONE for HLL and HLLC on all five data sets |

## A. Reading (`READING.md`)
- Closest assertion: Bouchut 2005, Sec. 3.7, gives the DAVIS speeds, eq. (3.25), as the best choice, without proof.
- Closest theorem: Bouchut, Klingenberg and Waagan, Prop. 3.2 with the explicit speeds (3.13): positivity and entropy
  inequalities for all data, for an HLLC-type solver, so for HLL with the same speeds. DAVIS speeds can be smaller.
- Bouchut (2004), the book behind that assertion, read in part: p. 33 gets the DAVIS choice (2.113) from the subcharacteristic
  condition (2.112) and gives no theorem for it. We found no proof in the parts we read; one may exist elsewhere, for
  example in the works cited there. Prop. 2.21, p. 44, is the known positive result for HLLC, with its own speeds, not DAVIS.
- Four older sources (Einfeldt 1988 among them) were seen only through secondary notes.

## B. Search and exact examples (`search_hll`, `search_large_gamma`, `exact_examples`: script and/or log)
States are (rho, u, p). All values are rational except those marked, whose roots are enclosed.

| Solver, speeds | gamma | UL | UR | s*/min s |
|---|---|---|---|---|
| HLLC DAVIS | 7/5 | (1, 61/140, 5/7) | (5, 117/140, 7) | 0.976340 (left star) |
| HLLC DAVIS | 5/3 | (1, 12/55, 3/5) | (3, 79/110, 81/20) | 0.994553 (left star) |
| HLL PVRS | 7/5 | (1, 26/25, 5/7) | (1, -313/300, 5/7) | 0.984310 |
| HLL PVRS | 5/3 | (1, 26/25, 3/5) | (1, -3154/3025, 3/5) | 0.972198 |
| HLL PVRS | 7/5 | (1, 49/20, 5/7) | (5/2, -31/20, 18/7) | 0.776994 (enclosed) |
| HLL DAVIS | 11 | (1, 1/10, 1/11) | (1, -1/10, 1/11) | 0.998388 |
| HLL EINFELDT | 7 | (1, 8/47, 1/7) | (1, -8/47, 1/7) | 0.988978 |

The search found no violation for DAVIS or EINFELDT at the listed gammas, at 50 digits. It is not evidence
near a threshold: it missed the weak EINFELDT violations at gamma 5.1 and 5.5 that the hand expansion proves.

## C. By hand (`PROOF.md`, `check_proof.py`)
- PROVEN BY HAND: if `uR >= uL`, HLL with DAVIS or larger speeds is positive and keeps the bound, for every gamma > 1.
- PROVEN BY HAND: for gamma <= 3 and equal sound speeds, the same holds for all data. For other colliding data, two
  sufficient conditions (Theorem 2).
- PROVEN BY HAND: EINFELDT fails for every gamma > 5 and DAVIS for every gamma > 11. CHECKED NUMERICALLY: in symmetric
  collisions DAVIS already fails from gamma = 10.689.
- CONJECTURE: DAVIS holds for all data up to gamma = 10, EINFELDT up to 5. For gamma <= 3 two colliding regions are open
  (R1, R2 in `PROOF.md`); for 3 < gamma <= 10 most collisions are.
- The half given to us was re-derived with no gap. No sharp condition as a separate bound on each speed exists, because
  the exact condition couples the two sides.
- Codex (gpt-6.3-astra, medium effort) refereed the proofs: no failing step, some gaps in the write-up, since filled.
- A second reader on our side went through the hand proofs line by line and found no gap. They are not machine-checked.

## D. Does it matter in a run? (`run_fv.py`)
First-order finite volume, forward Euler, one jump, 200 cells, gamma 1.4, CFL 1, 0.9, 0.5 from the largest speed used.
q = min over cells of s_new / min(three old cells). The rule was fixed before the run: MATTERS if q < 0.99 after step 1 at CFL 0.9
or 0.5; GONE if q >= 1 - 1e-10 at both, at every step.
A = the HLLC DAVIS example, B = A in the frame |sL| = sR, C and D = the two gamma 7/5 HLL PVRS examples, E = u = ±2.

| Speeds | A | B | C | D | E |
|---|---|---|---|---|---|
| OWN, HLL | UNDECIDED | GONE | MATTERS | MATTERS | MATTERS |
| OWN, HLLC | GONE | GONE | MATTERS | MATTERS | MATTERS |
| DAVIS, EINFELDT, PVRS, PVRS+MIN, both solvers | GONE | GONE | GONE | GONE | GONE |

Smallest later q for OWN at CFL 1 / 0.9 / 0.5, the same for both solvers on C, D, E: C 0.918 / 0.928 / 0.957,
D 0.955 / 0.957 / 0.976, E 0.944 / 0.945 / 0.968; HLL on A 0.99914 / 0.99977 / 1. On C, D and E, OWN has `sR <= sL` at some
faces, where the solver formula itself breaks down. Density and pressure never went negative.

The CFL in exact Riemann speeds is in `run_fv.log`. At nominal CFL 1 it reaches 1.41 (OWN and DAVIS on B) and 1.31 (OWN on C),
and falls to 0.87 to 0.94 for PVRS+MIN on C, D, E.

Frame check (`run_fv_frames.py`), **added after seeing the result, not part of the rule**: adding any of 21 common velocities
in [-2.5, 2.5] to A, C, D, E leaves the four other estimates at q >= 1 - 1e-10. OWN gets worse: q = 0.988 (HLL) and 0.986
(HLLC) on A at CFL 1, 0.923 on D.

Wider one-step search (`one_step_search.py`), **added after seeing the result, not part of the rule**. NUMERICAL, HLL ONLY: one step
from one jump, gamma 1.05 to 3, CFL 1, 0.9, 0.5, 24 million PVRS draws less 6,826,093 with `sR <= sL`. U* falls to 0.0011 of the
bound at gamma 5/3, lower at gamma 3. No updated cell falls below it: the smallest s/bound - 1 is 0 (cells the step leaves
alone), and +6.0e-7 over the cells it changes. Likely reason, NOT PROVED: the deepest cases have `sR - sL` near 0 (below 3e-5 of
the largest speed), and the CFL number also counts each cell's own |u| + a, so U* gets a small weight in the cell. Milder
cases reach 0.78 of that speed, so this does not explain them all.

Limits of the runs in the table: five data sets, one jump, one gamma, one grid. The middle state does violate the bound;
the runs say only that the cell averages did not show it here.

## Where the brief was inaccurate
- "All gamma > 1" is false for DAVIS and for EINFELDT (part C).
- EINFELDT is described as containing the DAVIS speeds; its formula does not. We used the formula.
- At CFL 1 a cell was expected to become exactly U* after one step. It does not on these data: the faces inside the
  constant states have larger |u| + a and set the time step. So q at step 1 is 1 in all the runs of the rule.

## Running
`uv run --with mpmath python <script>` from this folder; `run_fv_frames.py 0` and `1` are the two halves of that log.

Reference: F. Bouchut, *Nonlinear Stability of Finite Volume Methods for Hyperbolic Conservation Laws and Well-Balanced
Schemes for Sources*, Birkhäuser, 2004.
