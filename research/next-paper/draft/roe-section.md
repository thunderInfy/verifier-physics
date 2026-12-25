# When does Roe's scheme keep the water depth positive?

Setting: the 1D shallow water equations over a flat bottom, Roe's scheme at first order with no entropy fix, real
arithmetic. The state CFL number of a step is λS, with λ = Δt/Δx and S the maximum of |v| + √(gh) over the step's input
cells. A pair of neighbouring states is *wet* when both depths are positive and v_R − v_L < 2(√(g h_L) + √(g h_R)); the
exact solution between them then has no dry region.

**One step.** Take three cells whose two pairs are both wet. The new depth of the middle cell is positive for all such
data at state CFL c > 0 if and only if 864c³ − 1161c² + 738c − 343 ≤ 0. The cubic has one real root, c* ≈ 0.885433. The
root itself is safe, and for every c above it some wet data gives a depth that is not positive. We proved this by hand
and then in Lean. A blind test of an automatic method did not find this limit and missed both targets we had set
beforehand: its program returned the weaker number 0.8325 and a failing case at 0.885706, and its own checker turned out
to be unsound. We proved both numbers in Lean afterwards.

Positivity arguments for approximate Riemann solvers often ask that every state of the approximate Riemann solution be
positive. Roe's linearisation can violate this [Einfeldt et al. 1991], and Bouchut [2004, p. 24] sets Roe's scheme aside
because “it is not possible to analyze its positivity”. Positive intermediate states are sufficient but not necessary
for positive cell averages [Gallice 2003, pp. 695, 700]. Pelanti et al. [2011] give the Roe middle depth, eq. (48), and
a positivity lemma (Lemma 4.2) that covers wave CFL up to 1/2 when all middle depths are nonnegative. A few routine
lines from (48) already give some positive limit on wet data (1/5). We bound the new cell average directly, for one step
on wet data. Murillo and Navas-Montilla [2016, (214) and (224) of the author copy; journal version unseen] restrict the time
step by the data at one supercritical face when the Roe middle depth is negative there; minimised over wet data (our
calculation), their restriction gives the same constant. For a negative middle depth at a subcritical face they ask for a
smaller step but give no formula (Murillo and García-Navarro [2010] do, (76) and (77)). A cell has two faces, and we saw no
argument that the two face conditions together are enough. What we add is one CFL number for all wet data, with a proof. We found
no earlier statement of the constant as a CFL number in the sources we read; three papers likely to contain a time-step
condition for this scheme (Murillo et al., one of 2007 and two of 2009) we have not read.

**A whole run.** The bound covers one step from wet data, and a step can return data that is no longer wet. After that
it says nothing, and no CFL limit, however small, protects every run. Take g = Δx = 1 and two cells with
(h, hv) = (1/4, −7/10) and (1, 1/10), with outflow boundaries that copy the end cells. This start is wet. Then:

1. For every C > 0 there are finitely many steps, each at state CFL at most C on its own input, after which the depth of
   the first cell is negative. Every step's input has positive depths.
2. If every step has state CFL at most 1/2, and from some step on at least some fixed δ > 0, the run always reaches a
   depth that is zero or negative.
3. Both statements also hold on longer rows with the same jump: extra copies of the left state on the left and of the
   right state on the right. The cell that empties is then the last one left of the jump, and the CFL number is the
   maximum over the whole row.

All three are proved in Lean, for g = Δx = 1 and the state CFL. The step limit does not bound the water a cell loses, as
a fraction of its depth, when its neighbour moves away. At constant state CFL 1/2, 1/10 and 1/50 the first step that
starts from data that is not wet is step 2, 2 and 5, and the first negative depth comes at step 6, 52 and 349 (computed
with outward-rounded intervals, not in Lean). By hand only, we extended the two-cell result to PyClaw's rule for
choosing steps: at order 1, with 0 < cfl_desired ≤ cfl_max ≤ 1/2, a last output time of at least 3, and max_steps and
dt_max too large to matter, the depth becomes zero or negative before time 2.7. This assumes that PyClaw's rounding of
output times never lengthens a step, and it does not cover the longer rows of statement 3. PyClaw's defaults (order 2,
0.9 and 1.0) are outside it. This is one special start: it does not show that typical runs fail. Failures at small CFL
numbers have been seen before: Pelanti, Bouchut and Mangeney report a crash of Roe's scheme at CFL 0.1, for data whose
exact solution has a dry region from the start, so not wet in our sense; the evidence there is numerical.

**Entropy fixes.** Clawpack's Fortran solver has an entropy fix, but at this start it changes nothing: its test takes the
square root of the negative middle depth, gets NaN, and both comparisons are false (measured, v5.15.0, one compiler).
Other fixes behave differently: both fixes of Harten and Hyman kept this start positive at the three CFL limits we ran,
up to time 40 (measured), though from some other starts the second never gets past a finite time, at any CFL limit below
1 (by hand).

**HLL.** The HLL scheme with Einfeldt's wave speeds has no such problem. For any g > 0, any number of cells, any positive
starting depths and any momenta, if every step has state CFL at most 1, every depth stays positive for the whole run.
This includes the start above. Results of this kind are classical: LeVeque [2002, p. 329] reports one for the Euler
equations. What we add is a Lean proof for shallow water. It holds for order 1, the same outflow boundaries and real
arithmetic. In binary64 a depth can still round to zero: our example is one step on two periodic cells that PyClaw's
kernel accepts. That our formulas match PyClaw's HLL solver is tested, not proved.

*Note, 2026-12-25:* the sentences on the Murillo papers above are out of date. The three papers are read; the current text is
in `papers/exact-step-limits/roe.tex`.

## Sources, one per claim (not for the paper text)

| claim | status | source |
|---|---|---|
| exact one-step limit, root safe, failing case above it | hand, then Lean | `research/milestone-sw/ROE_WET.md`: the limit by hand, as 1/B between 0.885 and 0.886; `research/next-paper/roe-limit-lean/RESULTS.md`: the cubic, 0.885433 and the Lean proof |
| blind run: 0.8325, 0.885706, unsound checker | run result | `research/next-paper/derived-cfl/RUN_REPORT.md` |
| both blind-run numbers in Lean afterwards | Lean | `research/next-paper/roe-lean/RESULTS.md` |
| prior art: Einfeldt, Bouchut, Gallice; Murillo and Navas-Montilla 2016, (214); Murillo and García-Navarro 2010, (76) and (77); three Murillo papers unread | literature, seven sources, most read in part, the 2016 one from extracted text, its equations checked on the author copy's pages | `research/next-paper/derived-cfl/ROE_PRIOR_ART.md` sections 6 to 8 |
| prior art: Pelanti et al., eq. (48), Lemma 4.2, limit 1/5 | literature; 1/5 by hand | `research/milestone-sw/ROE_PRIOR_WORK.md` |
| run statements 1 to 3 | Lean, g = Δx = 1 | `research/next-paper/roe-run-lean/RESULTS.md` |
| step counts, mechanism, PyClaw's step rule | certified runs; hand | `research/milestone-sw/ROE_RUN.md` |
| Roe crash at CFL 0.1 | literature | `research/milestone-sw/ROE_PRIOR_WORK.md` |
| entropy fixes | measured; one failure by hand | `research/milestone-sw/ROE_EFIX.md` |
| HLL, whole run | Lean | `research/next-paper/hll-run-lean/RESULTS.md` |
| our HLL formulas match PyClaw's solver | tested on 6000 random faces | `research/next-paper/hll-run-lean/RESULTS.md` |
| HLL is classical | hand proof, literature | `research/milestone-sw/SCOPE.md`: hand proof in section b; literature in section e (LeVeque p. 329, stated for the Euler equations; Einfeldt et al. 1991 is marked UNVERIFIED there) |
| HLL rounding to zero | exact example | `research/milestone-sw/HLL_FLOAT.md` |
