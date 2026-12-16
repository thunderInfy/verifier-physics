"""Build claims.json and CLAIMS.md for the Burgers milestone claim list (frozen 2026-12-16, before any check).

Usage: python3 -I research/milestone-burgers/build_claims.py <path to a riemann_book checkout> [--check]

The checkout must be at upstream revision RIEMANN_BOOK_REVISION, and each notebook must have the sha256 pinned in
NOTEBOOKS (the script refuses otherwise). Every quote is cut out of the notebook cell by a start and an end marker,
so the files hold the cell's markdown source verbatim (LaTeX included); a marker that is missing or not unique is
an error. With --check the two files are compared with what would be written and nothing is written.

No network, no checker: the readings and kind mappings below are written by hand and record no verdict.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RIEMANN_BOOK_URL = "https://github.com/clawpack/riemann_book"
RIEMANN_BOOK_REVISION = "5b171f11fd7a3e810ee7a74a4d9f2dff01d65a6e"
RIEMANN_BOOK_REVISION_DATE = "2025-11-30 16:46:21 +0300"
NOTEBOOKS = {
    "Burgers_approximate.ipynb": "49138345b5a2c240d3ab648dc1469021b62dedbb14d458b158d75f0cf6098d71",
    "Burgers.ipynb": "a38199ce3e72aacee29782e601124944fe860326f39f5c0b4c5d9154416f7229",
}
BA, BU = "Burgers_approximate.ipynb", "Burgers.ipynb"

SELECTION_RULE = [
    "(a) Every claim about a numerical flux, an approximate Riemann solver, the numerical solution such a solver "
    "produces, or the entropy fix, in Burgers_approximate.ipynb, in notebook order.",
    "(b) Then claims about the exact Riemann solution in Burgers.ipynb, in notebook order, until the list has 12 "
    "claims (the upper end of the 10 to 12 asked for). 'About the exact Riemann solution' means a statement about "
    "the solution of the Riemann problem (piecewise-constant data with one jump) or about the shock and rarefaction "
    "waves it is made of, the shock speed and entropy condition included.",
    "Approximate_solvers.ipynb was allowed for scalar Burgers claims but was not needed.",
    "Claims were picked by position and topic only, never by a guess of how a check would come out; nothing was "
    "checked before this list was committed.",
]
GRANULARITY_RULE = [
    "A claim is one quoted span of at most three consecutive sentences (displayed formulas inside it count as part "
    "of the sentence they belong to) that asserts something checkable about Burgers or a method for it.",
    "Consecutive sentences on the same subject in one paragraph form one claim, with numbered parts; each part gets "
    "its own reading.",
    "A sentence that only defines a choice (a solver, a notation) is context, quoted in the context field of the "
    "claim it serves.",
    "A later passage that restates an earlier claim on the same hypotheses is recorded as a restatement of that "
    "claim, with any difference in wording noted, not as a new claim.",
    "Every flux / solver / entropy-fix statement of Burgers_approximate.ipynb is either in a claim, in a claim's "
    "context or restatements, or listed under not_selected with the reason.",
]
APPLIED = ("Rule (a) gave 12 claims (BA-01 to BA-12), which already fills the list, so rule (b) added none. The "
           "Burgers.ipynb claims rule (b) would take next are listed, in order, under rule_b_queue, so that an "
           "extension (by a dated amendment) is fixed now and not chosen later.")

# Each claim: id, cell, quote (start, end markers), context [(notebook, cell, start, end)], parts, readings,
# ambiguities, subject, checker. Readings are faithful plain-word readings; none is resolved in the checker's favour.
CLAIMS = [
    {
        "id": "BA-01", "cell": 2,
        "quote": ("In this case, the numerical flux is", "it must be that $f(q_\\ell)=f(q_r)$."),
        "context": [(BA, 1, "we use $Q^*$ to denote", "used in a finite volume method."),
                    (BA, 2, "We have a shock if", "traveling at speed $s=(q_r+q_\\ell)/2$")],
        "topic": "numerical flux of the single-wave solver, shock case",
        "parts": ["(1) the flux F* for shock data, by the sign of s", "(2) s = 0 forces f(q_l) = f(q_r)"],
        "readings": [
            "Part 1, reading A (definition): for shock data (q_l > q_r) the solver sets F* = f(q_l) when "
            "s = (q_l + q_r)/2 >= 0 and F* = f(q_r) when s <= 0, with f(q) = q^2/2. The checkable content is then "
            "that the two branches agree at s = 0, so F* is a well-defined function of (q_l, q_r).",
            "Part 1, reading B (property): for shock data this F* equals f evaluated at the exact Riemann solution "
            "on x/t = 0 (the Godunov flux), since the solver uses the exact solution ('we can simply use the exact "
            "solution as our approximation').",
            "Part 2: for q_l > q_r with q_l + q_r = 0, f(q_l) = f(q_r).",
        ],
        "ambiguities": [
            "Whether 'the numerical flux is' defines the solver (reading A) or asserts that the defined flux is the "
            "exact-solution flux (reading B). Both are recorded.",
            "'it must be that' may be read as a consequence of the Rankine-Hugoniot condition (s = 0 gives "
            "f(q_r) - f(q_l) = 0) or as a consistency requirement on the two branches; the statement is the same.",
        ],
        "subject": "scheme (numerical flux), using the exact shock solution",
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "no kind compares a printed numerical flux with another printed formula or with the "
                               "exact (Godunov) flux on a stated region of states (here q_l > q_r, split by the sign "
                               "of s). stated_identity (physverify/schemes/identity.py) has the forms entropy_balance, "
                               "entropy_pair, viscosity_form and amplification only. Needed: a flux-equality form with "
                               "a domain and sign branches; the sign-cell code (checks.sign_cells) already splits |x|."},
    },
    {
        "id": "BA-02", "cell": 3,
        "quote": ("This fictitious shock is not entropy-satisfying", "$F^*=f(q_r)$ if $s \\leq 0$."),
        "context": [(BA, 3, "We will approximate the effect", "Recall that this is indeed a weak solution of the "
                                                                "Riemann problem.")],
        "topic": "fictitious (expansion) shock gives the rarefaction's numerical effect when it is on one side",
        "parts": ["(1) same effect on the numerical solution as the rarefaction while it travels entirely to one "
                  "side", "(2) the reason: both are conservative and the wave is averaged over the single cell it "
                  "affects", "(3) the flux for rarefaction data"],
        "readings": [
            "Part 1, reading A ('it' = the wave being replaced): for q_l < q_r with the whole rarefaction fan on one "
            "side of the interface (q_l >= 0 or q_r <= 0), one step of the finite volume method with the fictitious-"
            "shock solver gives the same cell averages as one step with the exact rarefaction (Godunov), as long as "
            "the wave stays inside the one neighbouring cell during the step (a CFL number at most 1). At the flux "
            "level: F* of part 3 equals f at the exact solution on x/t = 0.",
            "Part 1, reading B ('it' = the fictitious shock): the same equality whenever the fictitious shock moves "
            "left or right (s != 0), transonic data included. Cell 15 (BA-08) treats the transonic case as one where "
            "the effect differs, which supports reading A, but the sentence alone allows B.",
            "Part 2 (the reason given, read as an argument): if both the fictitious shock and the rarefaction are "
            "conservative (weak) solutions and each changes only the one cell it moves into during the step, then "
            "the new average of that cell is the same for both. The premises (both conservative; one cell affected) "
            "are part of the claim.",
            "Part 3: for rarefaction data (q_l < q_r) the solver's flux is F* = f(q_l) if s >= 0 and F* = f(q_r) if "
            "s <= 0, s = (q_l + q_r)/2, with the same branch agreement at s = 0 as in BA-01.",
        ],
        "ambiguities": [
            "The referent of 'it' (readings A and B of part 1).",
            "Edge cases q_l = 0 or q_r = 0 (an edge of the fan on x/t = 0): whether 'entirely to the left or right' "
            "includes them.",
            "Part 3 says 'again' without restating the hypothesis; it may cover all rarefaction data (this is what "
            "the solver without entropy fix does) or only the one-sided case of part 1.",
            "No time step or CFL bound is stated; 'the single cell it affects' presupposes one.",
        ],
        "subject": "scheme (approximate Riemann solver and the resulting update)",
        "restatements": [(15, "For this scalar problem, this \"approximation\" is, in fact,",
                          "identical to that of the entropy-satisfying solution.",
                          "Drops the 'entirely to the left or right' condition and says 'typically'; the next "
                          "paragraph (BA-08) then excludes the transonic case. The first sentence (an exact weak "
                          "solution) is a PDE statement, see not_selected.")],
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "part 1: no kind states that two solvers give the same one-step update (or the same "
                               "interface flux) on a stated region of data (non-transonic rarefactions); part 3: as "
                               "BA-01. Related, not the same: steady_nonentropy_step (checks.py) finds a stationary "
                               "non-entropy jump, which bears on the transonic case only."},
    },
    {
        "id": "BA-03", "cell": 4,
        "quote": ("Because this is a scalar equation with convex flux,", "simplify to what we have already "
                                                                         "described."),
        "context": [],
        "topic": "Roe and HLL reduce to the single-wave solver",
        "parts": [],
        "readings": [
            "Reading A (strong): the Roe solver and the HLL solver, applied to Burgers, give the same interface flux "
            "(so the same scheme) as the single-wave solver of cells 2 and 3, for all states.",
            "Reading B (weak): each of them, with its natural choice for Burgers (the Roe average; HLL with one "
            "wave), reduces to the single-wave solver.",
        ],
        "ambiguities": [
            "Cell 14 later describes a 'full HLL' solver (s1 = min, s2 = max) with two waves each carrying half the "
            "jump (BA-07). Under reading A that solver must give the same flux as the single-wave solver; under "
            "reading B it is outside the claim. Not resolved here.",
        ],
        "subject": "scheme (numerical flux)",
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "flux equivalence of two printed solvers for all states: an equality of two numerical-"
                               "flux expressions (piecewise, with |.|), which the exact polynomial machinery of "
                               "physverify/schemes could decide but no kind states."},
    },
    {
        "id": "BA-04", "cell": 6,
        "quote": ("We can achieve this by choosing", "equivalent to using the approximate solver described already in "
                                                     "the sections above."),
        "context": [(BA, 6, "The solution of the Riemann problem for this equation", "traveling at speed "
                                                                                       "$s = \\hat{q}$."),
                    (BA, 6, "The defining feature of a Roe linearization", "when the solution is a single shock.")],
        "topic": "Roe average for Burgers and its equivalence to the single-wave solver",
        "parts": ["(1) q_hat = (q_r + q_l)/2 satisfies the Rankine-Hugoniot condition",
                  "(2) the resulting Roe solver is equivalent to the single-wave solver"],
        "readings": [
            "Part 1: with s = q_hat = (q_l + q_r)/2, f(q_r) - f(q_l) = s (q_r - q_l) for all q_l, q_r (f = q^2/2); "
            "so the linearized solver is exact when (q_l, q_r) is a single shock.",
            "Part 2: the Roe solver (one wave W = q_r - q_l at speed q_hat) has the same wave and speed as the "
            "single-wave solver of cells 2 and 3, hence the same interface flux F* for all states, transonic "
            "rarefactions included.",
        ],
        "ambiguities": [
            "'equivalent' may mean the same wave and speed, the same interface flux, or the same fluctuations "
            "(PyClaw's wave-propagation form uses fluctuations, not fluxes). These coincide when F* is computed from "
            "the wave, but the sentence does not say which is meant.",
        ],
        "subject": "scheme (numerical flux); part 1 is an algebraic identity",
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "part 1: no kind for a printed Rankine-Hugoniot identity (correct_shock_speed is about "
                               "the limit of a scheme, not this identity); part 2: flux equivalence, as BA-03. Today's "
                               "spec schemes/broken-burgers-roe-no-entropy-fix.json writes this Roe flux, so the "
                               "scheme's own kinds (consistent, conservative, monotone_under_cfl, ...) can be run on "
                               "it, but none of them is this claim."},
    },
    {
        "id": "BA-05", "cell": 12,
        "quote": ("The solutions obtained for the shock wave", "a weak solution that does not satisfy the entropy "
                                                               "condition."),
        "context": [(BA, 7, "Below we show solutions for three examples;", "and the third a transonic rarefaction."),
                    (BA, 7, "in the second row we plot numerical solutions", "combined with the Riemann solver.")],
        "run_configuration": ("Our summary of code cells 10 and 11 (code, BSD-3; not quoted): PyClaw ClawSolver1D with "
                              "riemann.burgers_1D_py.burgers_1D, solver.order = 1, kernel_language 'Python', "
                              "extrapolation boundaries at both ends, x in [-1, 1], N = 200 cells, data q_l for "
                              "x <= 0 and q_r for x > 0, tfinal = 0.5, efix = False; examples (q_l, q_r) = (2, 1), "
                              "(1, 2), (-1, 2). The notebook sets no CFL number or time step, so PyClaw's defaults "
                              "apply (not recorded here)."),
        "topic": "solver without entropy fix: good on shock and one-sided rarefaction, wrong limit at a transonic "
                 "rarefaction",
        "parts": ["(1) the shock and first rarefaction runs are good approximations",
                  "(2) in the transonic run part of the fan is replaced by an entropy-violating shock",
                  "(3) refinement does not help: the method converges to a non-entropy weak solution"],
        "readings": [
            "Part 1, reading A: for (q_l, q_r) = (2, 1) and (1, 2), the N = 200 runs are close to the exact solution "
            "at the plotted times (no measure or threshold is given). Reading B: for these data the method converges "
            "to the exact (entropy) solution as N grows.",
            "Part 2: for (q_l, q_r) = (-1, 2) the computed solution has a jump that violates the entropy condition "
            "(an upward jump, left value below right value, where the exact solution is the fan).",
            "Part 3, reading A: as the grid is refined the numerical solutions converge, and the limit is a weak "
            "solution that is not the entropy solution. Reading B (weaker): whatever happens under refinement, the "
            "numerical solutions do not converge to the entropy solution for these data.",
        ],
        "ambiguities": [
            "Part 1 has no measure of 'good'.",
            "Part 3 does not name the limit, the norm, or whether the CFL number is held fixed during refinement "
            "(PyClaw chooses the time step from a desired CFL number).",
            "'the method' may mean this first-order PyClaw run or any first-order finite volume method with this "
            "solver.",
        ],
        "subject": "scheme (fully discrete method, solver without entropy fix)",
        "checker": {"kinds": ["selects_entropy_solution (part 3, negated)", "limit_is_weak_solution (part 3, "
                              "reading A)", "converges_to_riemann_solution (part 1, reading B)"],
                    "status": "kind exists for parts 1 and 3; no kind for part 2",
                    "missing": "part 3 claims the negation of selects_entropy_solution on these data; today's "
                               "entropy_rarefaction study (physverify/schemes/entropy.py) uses its own data on [0, 1] "
                               "at fixed dt/dx, so a spec with the notebook's data and the solver link to PyClaw are "
                               "missing. converges_to_riemann_solution has its riemann_l1 study only for systems "
                               "(physverify/schemes/systems.py), not for a scalar spec. Part 2 is a property of one "
                               "finite run; no kind."},
    },
    {
        "id": "BA-06", "cell": 14,
        "quote": ("Then the conservation condition discussed in", "this solver is entirely equivalent to that already "
                                                                  "described."),
        "context": [(BA, 14, "For Burgers' equation, the exact Riemann solution consists of a single wave.",
                     "denote the speed of the other wave simply by $s$.")],
        "topic": "one-wave HLL gives the Rankine-Hugoniot speed and the same solver",
        "parts": ["(1) the HLL conservation condition with one wave is the Rankine-Hugoniot condition, giving the "
                  "speed above", "(2) the one wave carries the whole jump, so the solver is the single-wave solver"],
        "readings": [
            "Part 1: with one wave of speed s carrying q_r - q_l, conservation of the approximate solution requires "
            "f(q_r) - f(q_l) = s (q_r - q_l); for q_l != q_r this gives s = (q_l + q_r)/2.",
            "Part 2: the resulting solver has the same wave and speed as the single-wave solver of cells 2 and 3, "
            "hence the same interface flux for all states.",
        ],
        "ambiguities": [
            "q_l = q_r leaves s undetermined; the claim is meaningful for q_l != q_r only.",
            "The conservation condition is the one 'discussed in Approximate_solvers', which this notebook does not "
            "print; the reading assumes the standard integral condition over a cell of the Riemann fan.",
        ],
        "subject": "scheme (approximate Riemann solver)",
        "checker": {"kinds": [], "status": "no kind yet", "missing": "as BA-03 (flux equivalence) and BA-04 part 1 "
                                                                    "(a printed Rankine-Hugoniot identity)."},
    },
    {
        "id": "BA-07", "cell": 14,
        "quote": ("Since $f(q) = q^2/2$, it is easy to verify", "so that each of the two waves carries half of the "
                                                                "jump."),
        "context": [(BA, 14, "It is also possible to follow the full HLL approach", "\\end{align*}")],
        "topic": "full HLL middle state is the average",
        "parts": [],
        "readings": [
            "With s1 = min(q_l, q_r), s2 = max(q_l, q_r) and the HLL middle state q_m fixed by conservation, "
            "(s2 - s1) q_m = s2 q_r - s1 q_l - (f(q_r) - f(q_l)), one gets q_m = (q_l + q_r)/2 for every q_l != q_r, "
            "so W1 = q_m - q_l and W2 = q_r - q_m are both (q_r - q_l)/2.",
        ],
        "ambiguities": [
            "'regardless of the values' must exclude q_l = q_r (then s1 = s2 and the HLL formula is 0/0); read as all "
            "q_l != q_r.",
            "The HLL middle-state formula is not printed in this notebook (Approximate_solvers); the reading uses the "
            "standard one.",
            "'min f'(q)' is over q between q_l and q_r; for f'' > 0 that is the endpoint value, as printed.",
        ],
        "subject": "scheme (approximate Riemann solver); an algebraic identity",
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "closest is stated_identity (a printed formula against the identity that defines it), "
                               "but it has no HLL middle-state form; needed: such a form, decided piecewise by the "
                               "order of q_l and q_r."},
    },
    {
        "id": "BA-08", "cell": 15,
        "quote": ("However, if $q_\\ell < 0 < q_r$,", "as seen in the PyClaw example above."),
        "context": [(BA, 15, "It is therefore necessary to modify the Riemann solver,", "in the transonic case.")],
        "topic": "why the single-wave solver fails at a transonic rarefaction",
        "parts": ["(1) q_l < 0 < q_r gives a transonic rarefaction, part moving left and part right",
                  "(2) the exact solution changes both neighbouring cells, the single-wave solver only one",
                  "(3) this gives a macroscopically wrong numerical solution"],
        "readings": [
            "Part 1 (PDE): for q_l < 0 < q_r the entropy solution is a rarefaction fan whose left edge moves left "
            "(speed q_l < 0) and right edge moves right (speed q_r > 0).",
            "Part 2 (scheme): in one step from Riemann data at one interface, the Godunov update (exact solution, "
            "averaged) changes both adjacent cells, while the single-wave solver changes only the cell on the side "
            "its wave moves to (the sign of s = (q_l + q_r)/2). Read at the flux level: the single-wave flux F* is "
            "not the exact-solution flux at such an interface.",
            "Part 3: the error does not vanish under refinement ('on the macroscopic level'); the same content as "
            "BA-05 part 3.",
        ],
        "ambiguities": [
            "When s = 0 (q_l = -q_r) the single wave does not move and modifies neither cell; 'one or the other' does "
            "not cover this case.",
            "Part 3 does not say what 'incorrect' means (a wrong limit, or a visible error at N = 200).",
        ],
        "subject": "PDE (part 1) and scheme (parts 2 and 3)",
        "checker": {"kinds": ["selects_entropy_solution (part 3, negated)"],
                    "status": "kind exists for part 3; no kind for parts 1 and 2",
                    "missing": "part 1: no kind states the structure of an exact Riemann solution; part 2: no kind "
                               "compares one-step updates of two solvers (or a flux with the Godunov flux) on stated "
                               "data. Related: steady_nonentropy_step (checks.py) finds the stationary expansion jump "
                               "of the s = 0 case. Part 3: as BA-05."},
    },
    {
        "id": "BA-09", "cell": 15,
        "quote": ("Specifically, we use a solution consisting of two waves,", "s_2 = \\frac{q_m + q_r}{2}.\n"
                                                                               "\\end{align}"),
        "context": [],
        "topic": "entropy fix: two waves, each capturing the net effect of its part of the fan",
        "parts": [],
        "readings": [
            "Reading A (definition plus conservation): the fix replaces the single wave by two jumps q_l -> q_m and "
            "q_m -> q_r, each moving at its own Rankine-Hugoniot speed, so the two waves together carry q_r - q_l.",
            "Reading B (property): each wave has the same averaged effect as the part of the exact fan between its "
            "two states (the argument of BA-02 applied to each half), so for transonic data the resulting update "
            "agrees with the exact-solution (Godunov) update.",
        ],
        "ambiguities": [
            "'captures the net effect' is not defined; readings A and B differ in strength. B depends on the choice "
            "of q_m, which is made only in the next paragraph (BA-10).",
        ],
        "subject": "scheme (entropy fix)",
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "reading B needs a comparison of the fixed solver's flux with the Godunov flux on "
                               "transonic data (as BA-02); reading A is a definition with a conservation identity "
                               "(W1 + W2 = q_r - q_l), which no kind states."},
    },
    {
        "id": "BA-10", "cell": 15,
        "quote": ("For Burgers' equation, the value $q_s=0$", "s_2 = q_r / 2 > 0.\n\\end{align}"),
        "context": [(BA, 15, "Specifically, we use a solution consisting of two waves,", "s_2 = \\frac{q_m + q_r}"
                                                                                         "{2}.\n\\end{align}")],
        "topic": "entropy fix with q_m = 0: sonic point and the simplified waves",
        "parts": ["(1) q_s = 0 is the sonic point, f'(q_s) = 0",
                  "(2) a transonic rarefaction takes the value q_s on x/t = 0, so q_m = 0 is chosen",
                  "(3) with q_m = 0: W1 = -q_l, s1 = q_l/2 < 0, W2 = q_r, s2 = q_r/2 > 0"],
        "readings": [
            "Part 1 (PDE): f'(q) = q vanishes exactly at q = 0.",
            "Part 2 (PDE): for q_l < 0 < q_r the entropy solution satisfies q(0, t) = 0 for t > 0 (from q = x/t in "
            "the fan). 'it makes sense to choose' is a motivation, not a claim.",
            "Part 3 (scheme): substituting q_m = 0 in the formulas of BA-09 gives W1 = -q_l, s1 = q_l/2, W2 = q_r, "
            "s2 = q_r/2, and under q_l < 0 < q_r the signs s1 < 0 < s2 hold.",
        ],
        "ambiguities": [
            "The signs in part 3 hold only under the transonic hypothesis q_l < 0 < q_r of the section; the display "
            "prints them without restating it.",
        ],
        "subject": "PDE (parts 1 and 2) and scheme (part 3)",
        "checker": {"kinds": [], "status": "no kind yet",
                    "missing": "parts 1 and 2: no kind for facts of the exact solution; part 3: a substitution identity "
                               "with sign conditions under a stated domain, which stated_identity's domain field could "
                               "carry but none of its forms states."},
    },
    {
        "id": "BA-11", "cell": 15,
        "quote": ("Note that this can also be viewed as an HLL solver,", "by requiring conservation gives $q_m=0$."),
        "context": [],
        "topic": "the entropy fix as an HLL solver with speeds q_l/2, q_r/2",
        "parts": [],
        "readings": [
            "With s1 = q_l/2, s2 = q_r/2 and the HLL conservation condition (s2 - s1) q_m = s2 q_r - s1 q_l - "
            "(f(q_r) - f(q_l)), the middle state is q_m = 0, for every q_l != q_r (in particular for q_l < 0 < q_r).",
        ],
        "ambiguities": [
            "The conservation condition is not printed in this notebook (Approximate_solvers); the reading uses the "
            "standard HLL one. q_l = q_r is excluded (0/0).",
            "'not with the usual choice of wave speeds' is a remark, not part of the claim.",
        ],
        "subject": "scheme (entropy fix / approximate Riemann solver); an algebraic identity",
        "checker": {"kinds": [], "status": "no kind yet", "missing": "as BA-07 (an HLL middle-state identity)."},
    },
    {
        "id": "BA-12", "cell": 18,
        "quote": ("The entropy fix has no effect on the first two solutions,", "converge to the correct weak solution "
                                                                               "as the grid is refined."),
        "context": [(BA, 16, "We now repeat the PyClaw simulation performed above,", "with the entropy fix applied.")],
        "run_configuration": ("Our summary of code cell 17 (code, BSD-3; not quoted): the runs of BA-05 repeated with "
                              "efix = True: (q_l, q_r) = (2, 1), (1, 2), (-1, 2), N = 200 on [-1, 1], tfinal = 0.5, "
                              "order 1, extrapolation boundaries."),
        "topic": "solver with entropy fix: no change off the transonic case, convergence to the entropy solution",
        "parts": ["(1) no effect on the shock and first rarefaction runs, since the fix acts only at a transonic "
                  "rarefaction", "(2) the transonic run is greatly improved",
                  "(3) a small entropy glitch remains at the origin, but the solution converges to the correct weak "
                  "solution under refinement"],
        "readings": [
            "Part 1, reading A: the efix = True runs for (2, 1) and (1, 2) are identical to the efix = False runs, "
            "because the fix's branch is taken only at an interface with q_l < 0 < q_r, which these data never "
            "produce. Reading B: the runs are indistinguishable in the plots.",
            "Part 2: the efix = True transonic run is closer to the exact solution than the efix = False one (no "
            "measure given).",
            "Part 3: for (q_l, q_r) = (-1, 2) with the fix, the numerical solution converges to the entropy solution "
            "(the rarefaction fan) as the grid is refined, while a small local defect near x = 0 is present on each "
            "finite grid.",
        ],
        "ambiguities": [
            "Part 3 names no norm. A glitch of fixed height and shrinking width is compatible with convergence in L1 "
            "but not in the max norm; 'small' does not say whether its height shrinks.",
            "Part 3 does not say whether the CFL number is held fixed under refinement.",
            "'applied only in the case of a transonic rarefaction' (part 1) is also a claim about the solver's code: "
            "that the fix's branch condition is q_l < 0 < q_r at the interface.",
        ],
        "subject": "scheme (fully discrete method, solver with entropy fix)",
        "checker": {"kinds": ["selects_entropy_solution (part 3)", "converges_to_riemann_solution (part 3)"],
                    "status": "kind exists for part 3; no kind for parts 1 and 2",
                    "missing": "part 3: no spec writes PyClaw's entropy-fixed flux (today's "
                               "schemes/burgers-roe-harten-fix.json is a different, Harten-type fix), the notebook's "
                               "data are not in any spec, the scalar riemann_l1 study is missing (systems only), and "
                               "the solver link must certify the run. Part 1 (identical runs) needs the solver link "
                               "and a comparison of two runs; part 2 has no measure."},
    },
]

NOT_SELECTED = [
    (BA, 1, "Motivation (approximate solvers are interesting because a scheme does not use the full Riemann "
            "solution); not checkable. The notation sentence is context of BA-01."),
    (BA, 2, "First paragraph: facts of the exact Riemann solution (a single shock or rarefaction; shock if q_l > q_r; "
            "W and s). PDE statements, not about a flux; quoted as context of BA-01."),
    (BA, 3, "First paragraph: a remark on solvers for systems; not about scalar Burgers."),
    (BA, 3, "'Recall that this is indeed a weak solution of the Riemann problem.' A PDE statement (the expansion "
            "shock is a weak solution), not about a flux or the fix; quoted in the context of BA-02. Rule (b) takes "
            "PDE claims from Burgers.ipynb only (cell 22 there makes the same statement)."),
    (BA, 6, "First paragraph: the construction of the linearized (Roe) solver (linearization, its Riemann solution); "
            "definitions, quoted as context of BA-04."),
    (BA, 7, "Description of the examples and of the code links; quoted as context of BA-05."),
    (BA, 12, "Last sentence: a forward reference to the entropy fix; its content is BA-12."),
    (BA, 15, "First paragraph: restates BA-02 (recorded there as a restatement); its 'exact weak solution' sentence "
             "is a PDE statement, as for cell 3."),
    (BA, 15, "'It is therefore necessary to modify the Riemann solver, ...': a conclusion drawn from BA-08, quoted as "
             "its context."),
]

RULE_B_QUEUE = [
    (BU, 12, "The Rankine-Hugoniot condition s(q_r - q_l) = f(q_r) - f(q_l) and, for Burgers, s = (q_l + q_r)/2.",
     "To determine the location of the shock we can use"),
    (BU, 13, "The Riemann solution of a convex scalar law is a single shock or rarefaction.",
     "For Burgers' equation, (or any scalar hyperbolic conservation law"),
    (BU, 13, "A shock forms when q_l > q_r, and the shock solution formula.",
     "The analysis above already yields the solution to the Riemann problem"),
    (BU, 15, "Each value q propagates a distance x = qt, so the rarefaction is q = x/t.",
     "In the next figure, we consider such a Riemann problem."),
    (BU, 17, "The full rarefaction solution formula and its self-similarity.",
     "The full rarefaction solution for the Burgers' Riemann problem"),
    (BU, 22, "The expansion shock with speed (q_l + q_r)/2 is also a weak solution.",
     "However, for exactly discontinuous initial data"),
    (BU, 25, "Lax entropy condition: a shock only if f'(q_l) > f'(q_r), for Burgers q_l > q_r.",
     "In the context of the Riemann problem, the entropy condition"),
]


# ------------------------------------------------------------------------------------------------ build

def _cells(book: Path) -> dict:
    out = {}
    for name, sha in NOTEBOOKS.items():
        raw = (book / name).read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        if got != sha:
            sys.exit(f"{name}: sha256 {got} is not the pinned {sha}")
        nb = json.loads(raw)
        out[name] = ["".join(c["source"]) if isinstance(c["source"], list) else c["source"] for c in nb["cells"]]
    return out


def _cut(cells: dict, nb: str, cell: int, start: str, end: str) -> str:
    src = cells[nb][cell]
    if src.count(start) != 1:
        sys.exit(f"{nb} cell {cell}: start marker found {src.count(start)} times: {start!r}")
    i = src.index(start)
    j = src.find(end, i)
    if j < 0 or src.count(end, i) != 1:
        sys.exit(f"{nb} cell {cell}: end marker not found exactly once after the start: {end!r}")
    return src[i:j + len(end)]


def build(book: Path) -> tuple[str, str]:
    cells = _cells(book)
    loc = lambda nb, cell: {"notebook": nb, "cell": cell, "riemann_book_revision": RIEMANN_BOOK_REVISION}
    claims = []
    for c in CLAIMS:
        rec = {"id": c["id"], "topic": c["topic"], "locator": loc(BA, c["cell"]),
               "quote": _cut(cells, BA, c["cell"], *c["quote"]),
               "context": [{**loc(nb, cell), "quote": _cut(cells, nb, cell, s, e)} for nb, cell, s, e in c["context"]]}
        if "run_configuration" in c:
            rec["run_configuration"] = c["run_configuration"]
        rec.update(parts=c["parts"], readings=c["readings"], ambiguities=c["ambiguities"], subject=c["subject"],
                   checker=c["checker"])
        rec["restatements"] = [{**loc(BA, cell), "quote": _cut(cells, BA, cell, s, e), "note": note}
                               for cell, s, e, note in c.get("restatements", [])]
        claims.append(rec)
    doc = {
        "schema": "milestone-burgers-claims/1",
        "frozen": "2026-12-16, before any claim was checked",
        "source": {
            "title": "Riemann Problems and Jupyter Solutions (D. I. Ketcheson, R. J. LeVeque, M. J. del Razo)",
            "repository": RIEMANN_BOOK_URL, "riemann_book_revision": RIEMANN_BOOK_REVISION,
            "revision_date": RIEMANN_BOOK_REVISION_DATE,
            "license": "notebook text: CC BY-NC-ND 4.0 (LICENSE-TEXT.md); code: BSD-3-Clause (LICENSE-CODE). Short "
                       "verbatim quotes with attribution; code cells are summarized, not quoted.",
            "notebooks": [{"file": n, "sha256": s} for n, s in NOTEBOOKS.items()],
            "quote_form": "the cell's markdown source, verbatim (LaTeX included), cut by build_claims.py",
        },
        "selection_rule": SELECTION_RULE, "granularity_rule": GRANULARITY_RULE, "selection_applied": APPLIED,
        "claims": claims,
        "not_selected": [{"notebook": nb, "cell": cell, "why": why} for nb, cell, why in NOT_SELECTED],
        "rule_b_queue": [{**loc(nb, cell), "what": what, "starts": _cut(cells, nb, cell, start, start)}
                         for nb, cell, what, start in RULE_B_QUEUE],
    }
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n", markdown(doc)


def _md_quote(s: str) -> str:
    return "\n".join("> " + line if line else ">" for line in s.split("\n"))


def markdown(doc: dict) -> str:
    src = doc["source"]
    out = ["# Burgers milestone: printed claims (frozen list)", "",
           "Frozen on 2026-12-16, before any claim was checked. No verdicts here: each claim has a locator, the "
           "verbatim text, the context it needs, our plain-word readings, the ambiguities we see, and the checker "
           "kind it maps to today. Generated by `build_claims.py` from the notebooks; `claims.json` holds the same "
           "content.", "",
           "## Source", "",
           f"- {src['title']}, {src['repository']}",
           f"- upstream revision `{src['riemann_book_revision']}` ({src['revision_date']})",
           f"- license: {src['license']}"]
    out += [f"- `{n['file']}` sha256 `{n['sha256']}`" for n in src["notebooks"]]
    out += [f"- quotes: {src['quote_form']}", "", "## Selection rule (fixed before selecting)", ""]
    out += [f"- {r}" for r in doc["selection_rule"]]
    out += ["", "Granularity:", ""] + [f"- {r}" for r in doc["granularity_rule"]]
    out += ["", f"As applied: {doc['selection_applied']}", "", "## Summary", "",
            "| id | cell | topic | subject | checker kind today |", "|---|---|---|---|---|"]
    for c in doc["claims"]:
        kinds = ", ".join(c["checker"]["kinds"])
        out.append(f"| {c['id']} | {c['locator']['cell']} | {c['topic']} | {c['subject']} | "
                   f"{c['checker']['status']}{': ' + kinds if kinds else ''} |")
    out += ["", "## Claims", ""]
    for c in doc["claims"]:
        L = c["locator"]
        out += [f"### {c['id']}: {c['topic']}", "",
                f"Locator: `{L['notebook']}`, cell {L['cell']}, upstream revision `{L['riemann_book_revision'][:12]}`.",
                "", "Quote:", "", _md_quote(c["quote"]), ""]
        for k in c["context"]:
            out += [f"Context (`{k['notebook']}`, cell {k['cell']}):", "", _md_quote(k["quote"]), ""]
        if "run_configuration" in c:
            out += [f"Run configuration: {c['run_configuration']}", ""]
        if c["parts"]:
            out += ["Parts:", ""] + [f"- {p}" for p in c["parts"]] + [""]
        out += ["Readings:", ""] + [f"- {r}" for r in c["readings"]] + [""]
        out += ["Ambiguities:", ""] + [f"- {a}" for a in c["ambiguities"]] + [""]
        out += [f"Subject: {c['subject']}.", "",
                f"Checker: {c['checker']['status']}" + (f" ({', '.join(c['checker']['kinds'])})"
                                                        if c["checker"]["kinds"] else "") + ". Missing: "
                + c["checker"]["missing"], ""]
        for r in c["restatements"]:
            out += [f"Restatement (`{r['notebook']}`, cell {r['cell']}):", "", _md_quote(r["quote"]), "",
                    f"Note: {r['note']}", ""]
    out += ["## Considered, not selected (Burgers_approximate.ipynb)", "", "| notebook | cell | why |", "|---|---|---|"]
    out += [f"| {n['notebook']} | {n['cell']} | {n['why']} |" for n in doc["not_selected"]]
    out += ["", "## Rule (b) queue (not selected; next in line, in notebook order)", "",
            "| notebook | cell | what | starts |", "|---|---|---|---|"]
    out += [f"| {q['notebook']} | {q['cell']} | {q['what']} | {q['starts']} |" for q in doc["rule_b_queue"]]
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    js, md = build(Path(argv[0]))
    targets = {HERE / "claims.json": js, HERE / "CLAIMS.md": md}
    if "--check" in argv:
        bad = [p.name for p, text in targets.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        print("up to date" if not bad else f"would change: {bad}")
        return 1 if bad else 0
    for p, text in targets.items():
        p.write_text(text, encoding="utf-8")
    print("wrote", ", ".join(p.name for p in targets))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
