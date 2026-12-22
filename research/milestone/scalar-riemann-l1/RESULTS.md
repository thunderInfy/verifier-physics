# Scalar Burgers L1 Riemann study: results

The preregistration is `PREREG.md` in this folder, committed before any run on these cases. The tables below are
written by `results.py` (same folder; `--check` says whether they are current). Each table is one case at one
dt/dx: L1 error at T = 1/7 against the exact cell averages of the entropy solution, the observed order between
successive grids, and the largest CFL number lam*max|u| seen in the run. N = 1600 and 3200 are information only;
the bands and the check's verdict use N = 400 -> 800.

## Summary

Written 2026-12-16, after the tables were generated. PREREG.md was committed on its own, before every run here
(`git log --follow research/milestone/scalar-riemann-l1/PREREG.md`: it is the first commit of this study).

| case (Godunov flux) | band | order 400 -> 800 at dt/dx 2/5 | at 37/100 | result |
|---|---|---|---|---|
| shock (2, 1) | [0.85, 1.15] | 1.327 | 1.280 | **miss** (above the band at both dt/dx) |
| one-sided rarefaction (1, 2) | [0.70, 1.10] | 0.755 | 0.757 | hit |
| transonic rarefaction (-1, 2) | [0.70, 1.10] | 0.773 | 0.775 | hit |

Verdicts from `physverify.schemes.check` on the standard grids: Godunov `riemann_l1` NOT_REFUTED, so
`converges_to_riemann_solution` is NOT_REFUTED (empirical, never VERIFIED). Roe without an entropy fix on (-1, 2):
REFUTED_EMPIRICALLY, as preregistered. Its L1 error at N = 400 and 800 is 0.1482 / 0.1460 (dt/dx 2/5) and
0.1487 / 0.1463 (37/100): within 1.5-1.6% of each other (threshold 10%) and above the floor 0.05. It keeps falling
slowly towards the expected level T = 1/7 = 0.1429 (0.1439 and 0.1440 at N = 3200, information only).

**The shock miss.** The order between successive grids alternates: 0.39, 1.29, 1.33, 0.40, 1.27 (dt/dx 2/5), with
the same pattern at 37/100. The PREREG named this risk: the shock sits at 5/7, and its sub-cell position 5N/7 mod 1
is 0.43, 0.86, 0.71, 0.43, 0.86, 0.71 for N = 100, ..., 3200. That repeats every three doublings, because
8 = 1 mod 7. The L1 error of a discrete shock depends on that phase, so a two-grid order mixes the dx-dependence with
a phase change. What follows is a diagnostic, chosen after seeing the data, and it does not turn the miss into a hit:
over a whole phase period (N to 8N: the same shock phase at T, the effective dt/dx differing by at most about 1%),
the order is log2(e(N)/e(8N))/3 = 1.002, 1.006, 1.001 (dt/dx 2/5; N = 100, 200,
400) and 0.999, 1.007, 1.003 (37/100). So the error behaves like C(phase)·dx, as the band's reason expected, but
the two-grid statistic we preregistered is not robust to the phase. A follow-up study should preregister the order
over grids with the same shock phase (or pick T and the grids so the phase is fixed), and say so before running.

**The rarefactions.** Both are in band, near its lower end, and the order is still rising at the information grids
(0.81 to 0.82 at 1600 -> 3200). That is slower than a pure dx·log(1/dx) error would give at these N (about 0.88), so
the asymptotic rate is not settled here. docs/schemes.md already reported "observed order about 0.8, still rising at
N = 1600" for the older rarefaction study (cell-centre values, other schemes). We had not read that before writing
the PREREG, and it does not change anything above.

None of these rates is a theorem. Kuznetsov's dx^(1/2) is an upper bound for all BV data, and every rate here is
consistent with it. A rate in band is TESTED on these data and grids, and that is all it is.

**Note, 22 December 2026: the source of the dx^(1/2) rate.** The paragraph above credits the bound to Kuznetsov. We
have since read Kuznetsov's 1976 paper on page images: its Theorem 4 gives the rate for the Lax scheme only, and it
states no theorem for general monotone schemes or for Godunov's. Kuznetsov and Voloshin (1976) state one for monotone
schemes, but assume a twice continuously differentiable scheme function, which Godunov's flux does not give. For
monotone schemes with a Lipschitz flux we rest the rate on Şabac (1997), Theorem 2.1, a secondary statement that
attributes it to Kuznetsov. References and quotations: `research/milestone-burgers/CONVERGENCE_SCOPE.md`, section 2.
The observed orders in this file do not change.

## Tables

<!-- tables:begin -->
### `specs/burgers-godunov-riemann.json`

riemann_l1: **NOT_REFUTED**; claim `converges_to_riemann_solution`: **NOT_REFUTED** (guarantee: empirical (float64 refinement study; not a proof)).

#### shock (uL, uR) = (2, 1), T = 1/7, dt/dx = 2/5

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 36 | 25/63 = 0.396825 | 4.449480e-03 |  | 0.7937 |
| 200 | 72 | 25/63 = 0.396825 | 3.395611e-03 | 0.390 | 0.7937 |
| 400 | 143 | 400/1001 = 0.399600 | 1.390229e-03 | 1.288 | 0.7992 |
| 800 | 286 | 400/1001 = 0.399600 | 5.541978e-04 | 1.327 | 0.7992 |
| 1600 (information) | 572 | 400/1001 = 0.399600 | 4.191657e-04 | 0.403 | 0.7992 |
| 3200 (information) | 1143 | 3200/8001 = 0.399950 | 1.734510e-04 | 1.273 | 0.7999 |

Order 400 -> 800: 1.327; preregistered band [0.85, 1.15]: **MISS**.

#### shock (uL, uR) = (2, 1), T = 1/7, dt/dx = 37/100

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 39 | 100/273 = 0.366300 | 5.340840e-03 |  | 0.7326 |
| 200 | 78 | 100/273 = 0.366300 | 3.873807e-03 | 0.463 | 0.7326 |
| 400 | 155 | 80/217 = 0.368664 | 1.623402e-03 | 1.255 | 0.7373 |
| 800 | 309 | 800/2163 = 0.369857 | 6.687279e-04 | 1.280 | 0.7397 |
| 1600 (information) | 618 | 800/2163 = 0.369857 | 4.776123e-04 | 0.486 | 0.7397 |
| 3200 (information) | 1236 | 800/2163 = 0.369857 | 2.017971e-04 | 1.243 | 0.7397 |

Order 400 -> 800: 1.280; preregistered band [0.85, 1.15]: **MISS**.

#### one-sided rarefaction (uL, uR) = (1, 2), T = 1/7, dt/dx = 2/5

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 36 | 25/63 = 0.396825 | 1.427033e-02 |  | 0.7937 |
| 200 | 72 | 25/63 = 0.396825 | 8.903979e-03 | 0.680 | 0.7937 |
| 400 | 143 | 400/1001 = 0.399600 | 5.364649e-03 | 0.731 | 0.7992 |
| 800 | 286 | 400/1001 = 0.399600 | 3.178980e-03 | 0.755 | 0.7992 |
| 1600 (information) | 572 | 400/1001 = 0.399600 | 1.845266e-03 | 0.785 | 0.7992 |
| 3200 (information) | 1143 | 3200/8001 = 0.399950 | 1.051703e-03 | 0.811 | 0.7999 |

Order 400 -> 800: 0.755; preregistered band [0.70, 1.10]: **in band**.

#### one-sided rarefaction (uL, uR) = (1, 2), T = 1/7, dt/dx = 37/100

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 39 | 100/273 = 0.366300 | 1.545636e-02 |  | 0.7326 |
| 200 | 78 | 100/273 = 0.366300 | 9.663729e-03 | 0.678 | 0.7326 |
| 400 | 155 | 80/217 = 0.368664 | 5.842934e-03 | 0.726 | 0.7373 |
| 800 | 309 | 800/2163 = 0.369857 | 3.456859e-03 | 0.757 | 0.7397 |
| 1600 (information) | 618 | 800/2163 = 0.369857 | 2.008835e-03 | 0.783 | 0.7397 |
| 3200 (information) | 1236 | 800/2163 = 0.369857 | 1.147041e-03 | 0.808 | 0.7397 |

Order 400 -> 800: 0.757; preregistered band [0.70, 1.10]: **in band**.

#### transonic rarefaction (uL, uR) = (-1, 2), T = 1/7, dt/dx = 2/5

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 36 | 25/63 = 0.396825 | 2.967211e-02 |  | 0.7937 |
| 200 | 72 | 25/63 = 0.396825 | 1.821402e-02 | 0.704 | 0.7937 |
| 400 | 143 | 400/1001 = 0.399600 | 1.084004e-02 | 0.749 | 0.7992 |
| 800 | 286 | 400/1001 = 0.399600 | 6.342364e-03 | 0.773 | 0.7992 |
| 1600 (information) | 572 | 400/1001 = 0.399600 | 3.645312e-03 | 0.799 | 0.7992 |
| 3200 (information) | 1143 | 3200/8001 = 0.399950 | 2.062931e-03 | 0.821 | 0.7999 |

Order 400 -> 800: 0.773; preregistered band [0.70, 1.10]: **in band**.

#### transonic rarefaction (uL, uR) = (-1, 2), T = 1/7, dt/dx = 37/100

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 39 | 100/273 = 0.366300 | 3.106833e-02 |  | 0.7326 |
| 200 | 78 | 100/273 = 0.366300 | 1.908447e-02 | 0.703 | 0.7326 |
| 400 | 155 | 80/217 = 0.368664 | 1.137793e-02 | 0.746 | 0.7373 |
| 800 | 309 | 800/2163 = 0.369857 | 6.651168e-03 | 0.775 | 0.7397 |
| 1600 (information) | 618 | 800/2163 = 0.369857 | 3.826004e-03 | 0.798 | 0.7397 |
| 3200 (information) | 1236 | 800/2163 = 0.369857 | 2.168155e-03 | 0.819 | 0.7397 |

Order 400 -> 800: 0.775; preregistered band [0.70, 1.10]: **in band**.

### `specs/broken-burgers-roe-no-entropy-fix-riemann.json`

riemann_l1: **REFUTED_EMPIRICALLY**; claim `converges_to_riemann_solution`: **REFUTED_EMPIRICALLY** (guarantee: empirical (float64 refinement study; not a proof)).

#### transonic rarefaction (uL, uR) = (-1, 2), T = 1/7, dt/dx = 2/5

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 36 | 25/63 = 0.396825 | 1.571275e-01 |  | 0.7937 |
| 200 | 72 | 25/63 = 0.396825 | 1.517611e-01 | 0.050 | 0.7937 |
| 400 | 143 | 400/1001 = 0.399600 | 1.482218e-01 | 0.034 | 0.7992 |
| 800 | 286 | 400/1001 = 0.399600 | 1.460361e-01 | 0.021 | 0.7992 |
| 1600 (information) | 572 | 400/1001 = 0.399600 | 1.447024e-01 | 0.013 | 0.7992 |
| 3200 (information) | 1143 | 3200/8001 = 0.399950 | 1.439088e-01 | 0.008 | 0.7999 |

L1(400) = 0.1482, L1(800) = 0.1460: |difference| / L1(800) = 0.015 (threshold < 0.1): **met**; both above the floor 0.05: **met**. Expected level T = 1/7 = 0.1429.

#### transonic rarefaction (uL, uR) = (-1, 2), T = 1/7, dt/dx = 37/100

| N | steps | dt/dx used | L1 error | observed order | max CFL |
|---|---|---|---|---|---|
| 100 | 39 | 100/273 = 0.366300 | 1.583135e-01 |  | 0.7326 |
| 200 | 78 | 100/273 = 0.366300 | 1.525209e-01 | 0.054 | 0.7326 |
| 400 | 155 | 80/217 = 0.368664 | 1.487001e-01 | 0.037 | 0.7373 |
| 800 | 309 | 800/2163 = 0.369857 | 1.463140e-01 | 0.023 | 0.7397 |
| 1600 (information) | 618 | 800/2163 = 0.369857 | 1.448660e-01 | 0.014 | 0.7397 |
| 3200 (information) | 1236 | 800/2163 = 0.369857 | 1.440042e-01 | 0.009 | 0.7397 |

L1(400) = 0.1487, L1(800) = 0.1463: |difference| / L1(800) = 0.016 (threshold < 0.1): **met**; both above the floor 0.05: **met**. Expected level T = 1/7 = 0.1429.
<!-- tables:end -->
