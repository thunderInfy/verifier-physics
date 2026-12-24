# Does an entropy fix save a Roe run?

`ROE_RUN.md` shows that Roe's scheme without an entropy fix, order 1, reaches a negative depth from
(h, m) = (1/4, −7/10), (1, 1/10) at every CFL limit (g = dx = 1, two cells, ghost cells that copy them). Here we ask
what happens with a fix, first in Clawpack's Fortran solver, then for the two fixes of Harten and Hyman.

**Answer.** It depends on the fix.
- *Clawpack's Fortran fix* does not act at this start: the test for it takes the square root of a negative depth. The
  run is the run without a fix. With floating-point traps on, the program stops in the first step.
- *Harten and Hyman's first fix* saved every run we tried, at every CFL limit, 1/2 included.
- *Harten and Hyman's second fix* saves this start but not others: of 1000 random wet pairs at 1/2, 36 collapse by time
  40. No depth becomes negative there; the time steps shrink to nothing, so the run never reaches its final time. All 36
  still collapse at 1/50. For equal depths moving apart faster than √h, no CFL limit helps: proved in Lean (section 2).
- That neither fix empties a cell at 1/2 was an observation here. It is now proved: [ROE_EFIX_BOUND.md](ROE_EFIX_BOUND.md).

## 1. The Fortran solver

`src/rp1_shallow_roe_with_efix.f90` of `github.com/clawpack/riemann`, tag v5.15.0: 5897 bytes, git blob
`c8ddcbdc01e3659888daa34d12990c4056f209cc`, sha256 `dbeec2caaf87ae1ab2d230f74a00cd5d99499ad7ed58675074a9ec0d8e9895f7`.
We do not keep a copy here. What it does, with its line numbers (`qr(:,i-1)` is the left state of face i, `ql(:,i)` the
right one):

    37   data efix /.true./                                      the fix is on; it is not an argument
    118  s0 = qr(2,i-1)/qr(1,i-1) - dsqrt(grav*qr(1,i-1))        speed u − c in the left cell
    121  if (s0 >= 0.d0 .and. s(1,i) > 0.d0) then                 all speeds positive: skip both tests
    130  hr1  = qr(1,i-1) + wave(1,1,i)                           middle depth h*, no check of its sign
    132  s1 =  uhr1/hr1 - dsqrt(grav*hr1)                         speed u − c in the middle state
    134  if (s0 < 0.d0 .and. s1 > 0.d0) then                      1-wave transonic?
    136  sfract = s0 * (s1-s(1,i)) / (s1-s0)                      if so, split it; if not, sfract as without the fix
    158  s2 = uhl2/hl2 + dsqrt(grav*hl2)                          the same for the 2-wave (hl2 = h* in exact arithmetic)
    160  if (s2 < 0.d0 .and. s3 > 0.d0) then                      s3 = u + c in the right cell

This compares the middle state with one cell, a different fix from the two in section 2. The middle depth is
h* = (hL + hR)/2 − √(hL hR) (uR − uL) / (2√((hL + hR)/2)) for g = 1. For any g > 0, with hats for Roe averages:
- h* < 0 exactly when uR − uL > √(g/2) (hL + hR)^(3/2) / √(hL hR). For equal depths h this is uR − uL > 2√(gh), while
  the pair is wet up to 4√(gh). Wet pairs with h* < 0 exist exactly when hR/hL is between 0.0959 and 10.43 (rounded).
- Line 132 is reached unless uL ≥ √(g hL) and û > ĉ. If it is reached with h* < 0, `s1` and `s2` are NaN, both tests are
  false, and the face gets the fluctuations of Roe without a fix. If h* = 0, lines 132 and 158 divide by zero.

At our start h* = 5/8 − 29√10/100 = −0.292061 (exact by hand, then rounded). What `rp1` returns there:

| face | wave 1 | wave 2 | speeds | `amdq` | `apdq` |
|---|---|---|---|---|---|
| ghost, cell 1 | 0, 0 | 0, 0 | −3.3, −2.3 | 0, 0 | 0, 0 |
| cell 1, cell 2 | −0.5420605, 0.8983223 | 1.2920605, −0.0983223 | −1.6572361, −0.0760973 | 0.8, −1.48125 | 0, 0 |
| cell 2, ghost | 0, 0 | 0, 0 | −0.9, 1.1 | 0, 0 | 0, 0 |

| CFL | first negative depth after step | its value | time | with `-ffpe-trap=invalid` |
|---|---|---|---|---|
| 1/2 | 6 | −1.054e-4 | 0.4381 | SIGFPE at line 132, step 1 |
| 1/10 | 52 | −1.027e-11 | 0.5106 | the same |
| 1/50 | 333 | −3.5e-21 | 0.5235 | the same |

The rows are the same with `efix` set to false, and with -O0 and -O2. (At 1/50 rounding decides the step: `ROE_RUN.md`
certifies 349.) Nothing reports the negative depth; the next call of `rp1` returns NaN.

*How we ran it.* gfortran 13.3.0, `-O0` and `-O2`, each with and without `-ffpe-trap=invalid -g`. Our driver sets
`common /cparam/ grav` to 1, fills the ghost cells with copies, calls `rp1(2,2,2,1,2,2,q,q,aux,aux,w,s,am,ap)` and
subtracts dt·(`ap(:,i) + am(:,i+1)`), with dt = CFL / max(|u| + √h). Check on 5000 random wet faces: with `efix` false
the output equals that of `shallow_roe_1D` in PyClaw's Python to the last digit. With `efix` true, 428 faces
differ. 323 faces have h* < 0, and on none of these does the fix change more than rounding (1.3e-16).

## 2. The two fixes of Harten and Hyman, on two cells

Both take δ = max(0, a − aL, aR − a), where a is a Roe speed and aL, aR the same speed in the left and right cell. Where
|a| < δ, the first fix ("hh1") replaces |a| by δ, the second ("hh2") by (a²/δ + δ)/2. Names and formulas follow
[Pelanti, Quartapelle and Vigevano's review](https://perso.ensta.fr/~pelanti/ef_PQV.pdf), (4.1) and (4.13).
`uv run python -B research/milestone-sw/roe_efix.py` prints every number of this section in about 40 s.

A run ends at its final time, or when a depth is ≤ 0 ("empty"), or when a speed passes 10⁴ with both depths positive
("collapse": depth goes to 0, speed grows without bound, and the time steps shrink so fast that time stops moving). We
stop there because the later sign of the depth depends on the number of digits. All runs are compared at equal time.

The start of `ROE_RUN.md`, to time 40 (with no fix it fails, as above):

| fix | CFL | steps | smaller depth at 40 |
|---|---|---|---|
| hh1 | 1/2 | 65 | 1.432e-01 |
| hh1 | 1/10 | 332 | 1.481e-01 |
| hh1 | 1/50 | 1662 | 1.480e-01 |
| hh2 | 1/2 | 67 | 1.245e-01 |
| hh2 | 1/10 | 327 | 1.146e-01 |
| hh2 | 1/50 | 1627 | 1.128e-01 |

Failures among 1000 random wet pairs (seed 2640, h in [1/100, 1], |u| ≤ 3), empty + collapse, by time 10 and by time 40:

| CFL | no fix, 10 | no fix, 40 | hh1, 10 and 40 | hh2, 10 | hh2, 40 |
|---|---|---|---|---|---|
| 1/2 | 41 + 0 | 44 + 0 | 0 | 0 + 28 | 0 + 36 |
| 1/4 | 41 + 2 | 43 + 2 | 0 | 0 + 30 | 0 + 37 |
| 1/10, 1/20, 1/50 | 0 + 43 | 0 + 45 | 0 | 0 + 31 | 0 + 39 |

Lowering the limit saves none of the 36 hh2 failures and adds up to 3. In 50 digits all 36 end the same way at the same
step at all five limits; the script prints each start, step, time and depth. One of them, (0.3228, −0.1074),
(0.8192, 1.9731) rounded, collapses near time 2.94 at 1/2 and 3.15 at 1/50. hh1 also had no failure on 100000 harder
pairs (depth ratio down to 1e-6, uR − uL from half the wet limit up to it) to time 3 at 1/2 and 1/10.

**Why hh2 fails from equal depths (exact arithmetic).** Take equal depths h and velocities −V, V with c = √h < V; for
V < 2c this is a wet pair. The start stays of this form. With λ = C/(V + c) and 0 < C ≤ 1, one step of either fix gives
h⁺ = h(1 − λV) > 0.
- hh1: V⁺ = V. The speed is constant, the depth stays positive and drains by a bounded factor per step.
- hh2: V⁺ = V + λ(V² − c²)/(2(1 − λV)). So V⁺ − c⁺ ≥ (1 + C/2)(V − c): V grows geometrically, the steps λ ≤ C/V have a
  finite sum, and the run never passes a finite time. C may also change from step to step. Let d = V − c. From c⁺ ≤ c,
  V² − c² ≥ d² and V ≥ d/2, d⁺ ≥ d + λd²/(2(1 − λd/2)) = d/(1 − λd/2), so λ ≤ 2(1/d − 1/d⁺). Summed over the steps, the
  total time is less than 2/d₀, with d₀ the value of d at the start. This holds at every C ≤ 1, fixed or varying, so no
  CFL limit helps. We do not claim that 2 is the best constant.

Both items are proved in Lean for every g > 0, and there the same run keeps every depth positive:
[hh2-run-lean](../next-paper/hh2-run-lean/RESULTS.md). (The geometric growth is by hand only.) The theorem is about equal
depths with opposite velocities and nothing else. It does not explain the random pairs that collapse: that they end near
this pattern is a measurement. In the run of `ROE_RUN.md` only one cell empties, and hh2 stops that.

## What stands on what

- *Exact, by hand, not in Lean:* the formula and sign condition for h*, and that V − c grows geometrically with hh2.
- *Proved in Lean* ([hh2-run-lean](../next-paper/hh2-run-lean/RESULTS.md)): from equal depths with velocities −V, V and
  √(gh) < V, the total time with hh2 is less than 2/d₀ at every C ≤ 1; with hh1 a constant step works for ever.
- *Measured:* the Fortran runs (one compiler, one machine), the tables, the 50-digit repeats.
- *Proved since, by hand, in `ROE_EFIX_BOUND.md`* (it was a conjecture here): hh1 keeps every depth positive at C ≤ 1/2. The
  proof covers any number of cells and any positive data, up to C = 2/3, and hh2 up to C = 0.88856. It does not say that
  the run reaches a given time.
- *Conjectured:* a pair that collapses under hh2 at some C ≤ 1/2 collapses at every smaller one.
- *Not covered:* order 2 (PyClaw's default), PyClaw's step rule, whole Clawpack runs, periodic grids, more than two
  cells, dry cells, other fixes and other compilers. The Fortran runs are not repeated by the test.
