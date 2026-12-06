"""Round 4 report rules (benchmark/ARTIFACT_PREREG.md s14, line R4-(i), clauses (a)-(f)).

Produces the round-4 report of a harvest run directory (RUN_DIR/state.json, the layout harvest.py writes). It
imports harvest.py and does not change it: harvest.py and every round-3 output (run state, report, reasons.json,
manifest, hand check) stay byte-identical, and the round-3 report keeps its counts. These rules produce round-4
reports only.

What differs from harvest.py's report (the round-3 hand check, HANDCHECK_RESULT.md, found all 4 round-3 CANDIDATE
lines to be our report code):

(a)/(b) VALUES ARE TAGGED. Every layer-1 order is a Certified value (an order with `at_least` False when the next
  order is certified to fail, True when the checker decided no further) or an Inconclusive with its reason; a
  layer-2 order is Measured or Inconclusive. Nothing is encoded as 0 or None. A CANDIDATE needs a Certified value
  that contradicts the claim, or a Certified layer-1 value and a Measured layer-2 value that contradict each other,
  or a certified table property (AFFINE-BUT-INCONSISTENT under STATE, inconsistent stage times). A checker refusal
  (round 3's C1), a NOT-CERTIFIED column (C3/C4), a missing profile and a claim above the highest decided order are
  INCONCLUSIVE lines with their reason.
  Reading of (b) 'a claim outside the decided range': if the checker certified that an order <= the highest decided
  one fails (so every higher order fails too), the claim is contradicted by a certified value under (a), whatever
  its size; only when no such failure is certified is a claim above the decided range INCONCLUSIVE.
(c) CLAIMS_R4: claims translated from a stated order only, with path:line; else NoStatedClaim. A standard method
  name from the closed list STANDARD_METHOD_NAMES (s14 R4-(i) DATA line) on the code that runs is a stated order.
(d) step-map bounds from reasons.json (harvest.population_finding), not from run causes.
(e) self-comparison findings (autonomous vs non-autonomous order, layer 1 vs layer 2, stage times) are computed
  without the claim, so they are reported for NoStatedClaim configurations too; the per-repository count of
  configurations that moved to NO STATED CLAIM is in the report.
(f) trace_list.json / trace_list.md: every CANDIDATE, any adapter (R0 included), with the report-code function that
  produced it and the cited constants, to be committed before any trace starts. Every check or confirmation the
  report or trace list mentions is labelled REVIEW_LABEL (s14 R4 REVIEW WORDING line).
Every report line, configuration row and trace item of a Trixi.jl map carries TRIXI_LABEL (s14 PIN R4 Julia probe
line: the probe was extended after its failure sites were seen).

Sides. The claim is checked against the AUTONOMOUS order (as in round 3). The non-autonomous layer-1 order is the
extended (t as a component) order rk_round2 computes up to its MAX_ORDER: within_bound_order w, certified to fail at
w + 1 when w < MAX_ORDER; it is used for 'forced' and 'riccati' (the non-autonomous layer-2 problems) and for the
autonomous-vs-non-autonomous comparison. Without it (no c observed) the non-autonomous profile column is used, with
the same rules as the autonomous one.

Usage: python benchmark/stepmap/report_r4.py RUN_DIR OUT_DIR
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from dataclasses import asdict, dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)


def _load_harvest():
    spec = importlib.util.spec_from_file_location("harvest_for_r4", os.path.join(HERE, "harvest.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


H = _load_harvest()
ME = os.path.abspath(__file__)

ACCEPTED, ABI, INCREMENT_ONLY, UNKNOWN = H.ACCEPTED, H.ABI, H.INCREMENT_ONLY, H.UNKNOWN
POSITIVE = ("VERIFIED", "COMPUTED-WITHIN-BOUND", "WITHIN-WRITTEN-PRECISION")      # certified to hold
NEGATIVE = ("REFUTED", "COMPUTED-OUTSIDE-BOUND", "NOT-WITHIN-WRITTEN-PRECISION")  # certified to fail
EXTENDED_MAX_ORDER = 5          # physverify/rk_box.py MAX_ORDER: rk_round2's extended conditions go up to it
NONAUTONOMOUS_PROBLEMS = H.NONAUTONOMOUS_PROBLEMS

CANDIDATE, INCONCLUSIVE, MET = "CANDIDATE", "INCONCLUSIVE", "MET"
# s14 R4 REVIEW WORDING: every check or confirmation the round-4 report or trace list mentions is done by a reviewing
# model session whose output a founder session (itself a model session) reviews and records, and is labelled so.
REVIEW_LABEL = "model-session review, founder-recorded"
# s14 PIN R4 Julia probe: the R4-(ii) / R4-(ii-b) probe extensions were written after we saw where Trixi.jl's maps
# crash under the round-3 probe, so every round-4 verdict, report line and trace item of a Trixi.jl map carries this.
TRIXI_REPO = "trixi-framework/Trixi.jl"
TRIXI_LABEL = "probe extended after observing this repo's failure sites; no outcome observed"


def label_of(repo, config):
    """TRIXI_LABEL for a Trixi.jl map (by the map's repo, or the configuration's repo in CLAIMS_R4), else None."""
    hit = CLAIMS_R4.get(config)
    return TRIXI_LABEL if TRIXI_REPO in (repo, hit and hit[0]) else None


# ---------------------------------------------------------------- tagged values ((a), (b))

@dataclass(frozen=True)
class Certified:
    """A layer-1 order the checker certified: every order 1..order holds; at_least False = order + 1 is certified to
    fail (the order is exactly this); True = the checker decided nothing above (the order is at least this)."""
    order: int
    at_least: bool
    basis: str


@dataclass(frozen=True)
class Measured:
    """A layer-2 order: the one p the 13.4 fit is CONSISTENT with on one problem (empirical, never VERIFIED)."""
    order: int
    fit: float
    basis: str


@dataclass(frozen=True)
class Inconclusive:
    reason: str


@dataclass(frozen=True)
class StatedClaim:
    order: int
    cite: str          # path:line of the stated order
    text: str          # the words that state it


@dataclass(frozen=True)
class NoStatedClaim:
    note: str          # what the source says at the configuration, with path:line


def tagged(v):
    """JSON form of a tagged value."""
    return {"tag": type(v).__name__, **asdict(v)}


def show(v) -> str:
    if isinstance(v, Certified):
        return f"{'>= ' if v.at_least else ''}{v.order} ({v.basis})"
    if isinstance(v, Measured):
        return f"{v.order} (fit {v.fit:.3g})"
    if isinstance(v, Inconclusive):
        return f"INCONCLUSIVE: {v.reason}"
    if isinstance(v, StatedClaim):
        return f"{v.order} ({v.cite} '{v.text}')"
    if isinstance(v, NoStatedClaim):
        return f"NO STATED CLAIM ({v.note})"
    raise TypeError(v)


# ---------------------------------------------------------------- (c) the round-4 claims table
#
# Re-derived for every configuration of harvest.CLAIMS from the sources whose file sha256 match the adapter pins
# (pyGIMLi solver.py 74eada56...7113, adapters/pygimli.py:4; moose compute_gold_values.py f5e3c207...8fc7d,
# adapters/moose.py:4; ClimaTimeSteppers.jl at its record commit, the round-3 git-archive export). Paths are relative
# to each repository. Trixi.jl: its source tree is not on this machine any more, so its four claims are carried from
# the round-3 table (docstrings quoted there, read before the round-3 run) and were not re-read; all four are
# UNKNOWN in round 3, so no line of the replay depends on them.
#
# Standard method names (s14, the 2026-12-05 R4-(i) DATA line). A name whose order is fixed by its definition is a
# stated order, cited path:line, iff it occurs as a whole token (case-insensitive; '-', '_' and spaces equivalent) in
# a docstring, a comment or an identifier OF THE CODE THAT RUNS for the configuration: the executed function, its
# class, or the branch taken. A name met only in tests, gold-value scripts, examples or documentation elsewhere is not
# a stated order. The list is closed: no name is added after any round-4 result exists.
# Left out as ambiguous (never matched): bare 'Heun' (also names a third-order method), 'Ralston' (second- and
# higher-order variants), 'Euler' alone (explicit or implicit). Stage counts next to a name ('4 step', '5 stages')
# are not orders.
STANDARD_METHOD_NAMES = {
    1: ("forward Euler", "explicit Euler", "SSPRK11"),
    2: ("explicit midpoint", "midpoint method", "Heun's method", "SSPRK22"),
    3: ("SSPRK33",),
    4: ("rk4", "classical Runge-Kutta", "classical RK4", "SSPRK104"),
}
# Where a name may sit: the code that runs for the configuration. Any other role (a test, a gold-value script's own
# driver code, an example, documentation) never yields a stated order.
RUNNING_CODE = ("executed function", "class", "branch taken")
SITE_KINDS = ("docstring", "comment", "identifier")


def _norm(text):
    """Lower case, with every run of '-', '_' and whitespace made one space."""
    return re.sub(r"[-_\s]+", " ", text.lower())


def method_names(text):
    """[(name, order)] of the listed names occurring in text as whole tokens (s14 R4-(i) DATA matching rule)."""
    t = _norm(text)
    return [(n, p) for p, names in sorted(STANDARD_METHOD_NAMES.items()) for n in names
            if re.search(r"(?<![a-z0-9])" + re.escape(_norm(n)) + r"(?![a-z0-9])", t)]


def name_claim(sites):
    """StatedClaim from a listed name on the code that runs, or None.

    sites: [(role, kind, cite, text)], role in RUNNING_CODE or anything else (e.g. 'gold-value script', 'test'),
    kind in SITE_KINDS. Only RUNNING_CODE sites of a SITE_KINDS kind count. Two listed names of different orders on
    the code that runs is not decided by the line: ValueError."""
    hits = [(cite, text, p) for role, kind, cite, text in sites
            if role in RUNNING_CODE and kind in SITE_KINDS for _, p in method_names(text)]
    if not hits:
        return None
    if len({p for *_, p in hits}) > 1:
        raise ValueError(f"listed names of different orders on the code that runs: {hits}")
    cite, text, p = hits[0]
    return StatedClaim(p, cite, text)


PYG = "pygimli/solver/solver.py"
MOOSE = "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py"
# What the code that runs carries, as read from the pinned sources (role, kind, path:line, text). pyGIMLi: the class
# RungeKutta (2709-2814), its docstring (2710), its class attributes rk4a / rk4b / rk4c (2711-2725; not the token
# 'rk4'), the executed function step (2763, docstring 2764) and the branch of the configuration (only its own
# branch: the comments of the other branches are not on the code that runs). moose: the adapter runs
# SSPRK.solveStep (35-45) of class SSPRK (17-45) on one of the tables built at 61-68; the class has no docstring and
# no comment, its identifiers (SSPRK, __init__, solve, solveStep, name, a, b, c, s, and the locals) hold no listed
# name ('SSPRK' alone is not listed), and solveStep has no branch on the method (the table is data). 'SSPRK11/22/33'
# occur only at 61-64: a string argument (not a docstring, comment or identifier) and the module-level names
# ssprk11 / ssprk22 / ssprk33 of the script's gold-value driver (61-77), a gold-value script, not the code that runs.
_PYG_CLASS = [("class", "identifier", f"{PYG}:2709", "RungeKutta"),
              ("class", "docstring", f"{PYG}:2710", "TODO DOCUMENT ME"),
              ("class", "identifier", f"{PYG}:2711", "rk4a"), ("class", "identifier", f"{PYG}:2716", "rk4b"),
              ("class", "identifier", f"{PYG}:2721", "rk4c"),
              ("executed function", "identifier", f"{PYG}:2763", "step"),
              ("executed function", "docstring", f"{PYG}:2764", "TODO DOCUMENT ME")]
_MOOSE_CLASS = [("class", "identifier", f"{MOOSE}:17", "SSPRK"),
                ("class", "identifier", f"{MOOSE}:18", "__init__ name a b c"),
                ("class", "identifier", f"{MOOSE}:23", "s"),
                ("class", "identifier", f"{MOOSE}:25", "solve u0 f dt t_final t u dt_step"),
                ("executed function", "identifier", f"{MOOSE}:35", "solveStep u_old f dt t_old u i k")]
NAME_SITES = {
    "pyGIMLi RungeKutta.step order=1": _PYG_CLASS + [("branch taken", "comment", f"{PYG}:2769", "# explicit Euler")],
    "pyGIMLi RungeKutta.step order=3": _PYG_CLASS + [("branch taken", "identifier", f"{PYG}:2775",
                                                      "k1 k2 k3 u dt time explicitRHS solver")],
    "pyGIMLi RungeKutta.step order=4": _PYG_CLASS + [("branch taken", "comment", f"{PYG}:2786",
                                                      "# classical 4 step Runge-Kutta rk4")],
    "pyGIMLi RungeKutta.step order=5": _PYG_CLASS + [("branch taken", "comment", f"{PYG}:2798",
                                                      "# low storage Version of rk4")],
    **{f"moose SSPRK.solveStep ssprk{s}{s}": _MOOSE_CLASS + [
        ("gold-value script", "identifier", f"{MOOSE}:{line}", f"ssprk{s}{s}")] for s, line in ((1, 61), (2, 62),
                                                                                                (3, 63))},
}
MOOSE_NOTE = ("no listed method name on the code that runs: class SSPRK ({MOOSE}:17-45) has no docstring or comment "
              "and its identifiers hold none ('SSPRK' alone is not listed); solveStep ({MOOSE}:35-45) has no branch "
              "on the method, the table is data; 'SSPRK{s}{p}' occurs only at {MOOSE}:{line}, a string argument and "
              "the module-level name of the script's gold-value driver, which is not the code that runs (s14 R4-(i) "
              "DATA)")
CLAIMS_R4 = {
    "pyGIMLi RungeKutta.step order=1": ("gimli-org/pyGIMLi", StatedClaim(
        1, f"{PYG}:2769", "# explicit Euler")),
    "pyGIMLi RungeKutta.step order=3": ("gimli-org/pyGIMLi", NoStatedClaim(
        f"no comment or docstring on the branch {PYG}:2774-2783 (class docstring 'TODO DOCUMENT ME', {PYG}:2710); "
        f"order == 3 ({PYG}:2774) is a branch selector; no listed method name on the class, step or this branch "
        f"(rk4a/rk4b/rk4c, {PYG}:2711-2725, are not the token 'rk4')")),
    "pyGIMLi RungeKutta.step order=4": ("gimli-org/pyGIMLi", StatedClaim(
        4, f"{PYG}:2786", "# classical 4 step Runge-Kutta rk4")),
    "pyGIMLi RungeKutta.step order=5": ("gimli-org/pyGIMLi", StatedClaim(
        4, f"{PYG}:2798", "# low storage Version of rk4")),
    "moose SSPRK.solveStep ssprk11": ("idaholab/moose", NoStatedClaim(
        MOOSE_NOTE.format(s=1, p=1, MOOSE=MOOSE, line=61))),
    "moose SSPRK.solveStep ssprk22": ("idaholab/moose", NoStatedClaim(
        MOOSE_NOTE.format(s=2, p=2, MOOSE=MOOSE, line=62))),
    "moose SSPRK.solveStep ssprk33": ("idaholab/moose", NoStatedClaim(
        MOOSE_NOTE.format(s=3, p=3, MOOSE=MOOSE, line="63-64"))),
    "ClimaTimeSteppers step_u! LSRKEulerMethod": ("CliMA/ClimaTimeSteppers.jl", StatedClaim(
        1, "src/solvers/lsrk.jl:11", "forward Euler (1 stage, order 1; for debugging)")),
    "ClimaTimeSteppers step_u! LSRK54CarpenterKennedy": ("CliMA/ClimaTimeSteppers.jl", StatedClaim(
        4, "src/solvers/lsrk.jl:12", "5 stages, order 4")),
    "ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch": ("CliMA/ClimaTimeSteppers.jl", StatedClaim(
        4, "src/solvers/lsrk.jl:13", "14 stages, order 4 (wide stability region)")),
    "Trixi step! SimpleIntegrator2N CarpenterKennedy2N54": ("trixi-framework/Trixi.jl", StatedClaim(
        4, "src/time_integration/methods_2N.jl:18", "Fourth-order 2N-storage Runge-Kutta schemes (carried from "
                                                    "round 3, not re-read)")),
    "Trixi step! SimpleIntegrator2N CarpenterKennedy2N43": ("trixi-framework/Trixi.jl", StatedClaim(
        3, "src/time_integration/methods_2N.jl:57", "Third-order 2N-storage Runge-Kutta schemes (carried from "
                                                    "round 3, not re-read)")),
    "Trixi step! SimpleIntegratorSSP SimpleSSPRK33": ("trixi-framework/Trixi.jl", StatedClaim(
        3, "src/time_integration/methods_SSP.jl:15", "The third-order SSP Runge-Kutta method of Shu and Osher "
                                                     "(carried from round 3, not re-read)")),
    "Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2": ("trixi-framework/Trixi.jl", StatedClaim(
        2, "src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:107",
        "the second-order paired explicit Runge-Kutta (carried from round 3, not re-read; 2-stage instance only)")),
    "ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth": ("CliMA/ClimaTimeSteppers.jl", StatedClaim(
        2, "src/solvers/rosenbrock.jl:269", "A 3-stage, 2nd-order Rosenbrock method (a Rosenbrock order; the J = 0 "
                                            "rule of round 3 applies: never a CANDIDATE)")),
}
# ---------------------------------------------------------------- (c) round-4 configurations (the scored run)
#
# Claims of the configurations the round-4 adapters add (adapters/harvest_r4/, harvest_adapters_r4.py), translated
# under (c) BEFORE the round-4 scored run from the sources at the record commits (/tmp/w0708/h3/src, the round-3
# checkouts): the docstring of the algorithm type the configuration runs, whose order sentence is cited path:line.
# ClimaTimeSteppers.jl (its record commit (out/harvest_env/status.json)), step_u!(integrator) at src/integrators.jl:449 with each algorithm
# type: every docstring states 'N-th order accuracy' (imex_tableaus.jl, explicit_tableaus.jl) or the Rosenbrock
# order (rosenbrock.jl:269). For the IMEX types the stated order is that of the IMEX pair, and the adapter runs the
# explicit tableau alone (T_imp! = nothing); an additive Runge-Kutta method of order p has an explicit tableau of
# order p (the additive order conditions contain the explicit tableau's classical ones), so the stated order is a
# claim about the configuration as run; the caveat says so. SSPKnoth keeps the round-3 J = 0 rule (J0_R4): only a
# stated W-method order could make it a CANDIDATE, and the source states none.
# Trixi.jl (its record commit (out/harvest_env/status.json)), step! of SimpleIntegrator3Sstar: HypDiffN3Erk3Sstar52's docstring states
# 'second-order accurate' (methods_3Sstar.jl:13); the two ParsaniKetchesonDeconinck3Sstar docstrings cite a paper
# only, and no convention in the source gives the digits of the name a meaning: NO STATED CLAIM.
CTS_SOLVERS = "src/solvers"
CTS_R4_ORDERS = (       # (algorithm type, stated order, file:line of the order sentence, the sentence)
    ("ARS111", 1, "imex_tableaus.jl:189", "1 explicit stage and 1st order accuracy"),
    ("ARS121", 1, "imex_tableaus.jl:201", "explicit stages, and 1st order accuracy"),
    ("ARS122", 2, "imex_tableaus.jl:217", "explicit stages, and 2nd order accuracy"),
    ("ARS233", 3, "imex_tableaus.jl:233", "3 explicit stages, and 3rd order accuracy"),
    ("ARS232", 2, "imex_tableaus.jl:258", "3 explicit stages, and 2nd order accuracy"),
    ("ARS222", 2, "imex_tableaus.jl:283", "2 explicit stages, and 2nd order accuracy"),
    ("ARS343", 3, "imex_tableaus.jl:307", "4 explicit stages, and 3rd order accuracy"),
    ("ARS443", 3, "imex_tableaus.jl:345", "4 explicit stages, and 3rd order accuracy"),
    ("IMKG232a", 2, "imex_tableaus.jl:413", "3 explicit stages, and 2nd order accuracy"),
    ("IMKG232b", 2, "imex_tableaus.jl:424", "3 explicit stages, and 2nd order accuracy"),
    ("IMKG242a", 2, "imex_tableaus.jl:435", "4 explicit stages, and 2nd order accuracy"),
    ("IMKG242b", 2, "imex_tableaus.jl:450", "4 explicit stages, and 2nd order accuracy"),
    ("IMKG243a", 2, "imex_tableaus.jl:465", "4 explicit stages, and 2nd order accuracy"),
    ("IMKG252a", 2, "imex_tableaus.jl:481", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG252b", 2, "imex_tableaus.jl:496", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG253a", 2, "imex_tableaus.jl:511", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG253b", 2, "imex_tableaus.jl:527", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG254a", 2, "imex_tableaus.jl:543", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG254b", 2, "imex_tableaus.jl:558", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG254c", 2, "imex_tableaus.jl:573", "5 explicit stages, and 2nd order accuracy"),
    ("IMKG342a", 3, "imex_tableaus.jl:588", "4 explicit stages, and 3rd order accuracy"),
    ("IMKG343a", 3, "imex_tableaus.jl:613", "4 explicit stages, and 3rd order accuracy"),
    ("DBM453", 3, "imex_tableaus.jl:803", "stages, 5 explicit stages, and 3rd order accuracy"),
    ("HOMMEM1", 2, "imex_tableaus.jl:841", "stages, 6 explicit stages, and 2nd order accuracy"),
    ("ARK437L2SA1", 4, "imex_tableaus.jl:901", "explicit stages, and 4th order accuracy"),
    ("ARK548L2SA2", 5, "imex_tableaus.jl:988", "explicit stages, and 5th order accuracy"),
    ("SSP222", 2, "imex_tableaus.jl:668", "stages, and 2nd order accuracy"),
    ("SSP322", 2, "imex_tableaus.jl:691", "stages, and 2nd order accuracy"),
    ("SSP332", 2, "imex_tableaus.jl:715", "stages, and 2nd order accuracy"),
    ("SSP433", 3, "imex_tableaus.jl:770", "stages, and 3rd order accuracy"),
    ("RK4", 4, "explicit_tableaus.jl:119", "4 stages and 4th order accuracy"),
    ("SSP22Heuns", 2, "explicit_tableaus.jl:87", "with 2 stages and 2nd order accuracy"),
    ("SSP33ShuOsher", 3, "explicit_tableaus.jl:101", "with 3 stages and 3rd order accuracy"),
    ("SSPKnoth", 2, "rosenbrock.jl:269", "A 3-stage, 2nd-order Rosenbrock method (a Rosenbrock order; the J = 0 "
                                         "rule of round 3 applies: never a CANDIDATE)"),
)
CTS_R4_LABEL = "ClimaTimeSteppers step_u!(integrator)"
CTS_R4_IMEX = {a for a, *_ in CTS_R4_ORDERS[:30]}
TRIXI3S_LABEL = "Trixi step! SimpleIntegrator3Sstar"
TRIXI3S_FILE = "src/time_integration/methods_3Sstar.jl"
CLAIMS_R4.update({f"{CTS_R4_LABEL} {a}": ("CliMA/ClimaTimeSteppers.jl", StatedClaim(p, f"{CTS_SOLVERS}/{f}", t))
                  for a, p, f, t in CTS_R4_ORDERS})
CLAIMS_R4.update({
    f"{TRIXI3S_LABEL} HypDiffN3Erk3Sstar52": ("trixi-framework/Trixi.jl", StatedClaim(
        2, f"{TRIXI3S_FILE}:13", "Five stage, second-order accurate explicit Runge-Kutta scheme")),
    f"{TRIXI3S_LABEL} ParsaniKetchesonDeconinck3Sstar94": ("trixi-framework/Trixi.jl", NoStatedClaim(
        f"the docstring ({TRIXI3S_FILE}:49-56) cites a paper only; no order is stated on the type, its fields or "
        "step!, and no convention in the source gives the digits of the name a meaning")),
    f"{TRIXI3S_LABEL} ParsaniKetchesonDeconinck3Sstar32": ("trixi-framework/Trixi.jl", NoStatedClaim(
        f"the docstring ({TRIXI3S_FILE}:101-108) cites a paper only; no order is stated on the type, its fields or "
        "step!, and no convention in the source gives the digits of the name a meaning")),
})
# The round-3 J = 0 rule (harvest.J0_REDUCTION) applied to the round-4 Rosenbrock configuration too.
J0_R4 = dict(H.J0_REDUCTION)
J0_R4[f"{CTS_R4_LABEL} SSPKnoth"] = dict(H.J0_REDUCTION["ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth"])
IMEX_CAVEAT = ("the stated order is that of the IMEX pair; the adapter runs the explicit tableau alone (T_imp! = "
               "nothing), and an additive RK method of order p has an explicit tableau of order p, so the claim "
               "applies to the configuration as run")
CAVEATS_R4 = dict(H.CAVEATS)
CAVEATS_R4.update({f"{CTS_R4_LABEL} {a}": IMEX_CAVEAT for a in CTS_R4_IMEX})
CAVEATS_R4[f"{CTS_R4_LABEL} SSPKnoth"] = H.CAVEATS["ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth"]
CONSTANTS_R4 = dict(H.CONSTANTS)
CONSTANTS_R4.update({f"{CTS_R4_LABEL} {a}": f"CliMA/ClimaTimeSteppers.jl {CTS_SOLVERS}/{f.split(':')[0]} (the "
                     f"tableau of {a}, defined after its docstring at {f}) and src/integrators.jl:449-451"
                     for a, p, f, t in CTS_R4_ORDERS})
CONSTANTS_R4.update({f"{TRIXI3S_LABEL} {a}": f"trixi-framework/Trixi.jl {TRIXI3S_FILE}:{ln} (the gamma1/gamma2/"
                     "gamma3/beta/delta/c tables of the type) and 175-218 (step!)"
                     for a, ln in (("HypDiffN3Erk3Sstar52", "17-47"), ("ParsaniKetchesonDeconinck3Sstar94", "57-99"),
                                   ("ParsaniKetchesonDeconinck3Sstar32", "109-133"))})


def constants_of(cf):
    return CONSTANTS_R4.get(cf.rsplit(" ", 1)[0], CONSTANTS_R4.get(cf, "see the adapter"))


# Findings already established elsewhere: a candidate whose configuration is listed here is still a CANDIDATE and
# still traced; the report prints the pointer so that it is not counted as new.
KNOWN = {"pyGIMLi RungeKutta.step order=3": "benchmark/artifact_harvest/findings/pygimli_rk3_stage_time.md "
                                            "(round 2; the 13.5 positive control)"}
# s14 PIN R4 population REPORT RULE (iv): the label of the pyGIMLi order-3 stage-time defect in round-4 reports; it is
# excluded from every discovery count.
ALREADY_KNOWN = "already known (findings/pygimli_rk3_stage_time.md), not a round-4 discovery"
KNOWN_R4 = {"pyGIMLi RungeKutta.step order=3": ALREADY_KNOWN}


def claim_of(config):
    """The round-4 claim of a configuration (a configuration outside CLAIMS_R4 has no stated claim)."""
    hit = CLAIMS_R4.get(config)
    return hit[1] if hit else NoStatedClaim("no claim translated for this configuration")


def moved_to_no_stated_claim():
    """(e)/(c): per repository, the configurations that had a round-3 claim (harvest.CLAIMS) and have none now."""
    out = {}
    for cfg, (repo, cl) in CLAIMS_R4.items():
        if isinstance(cl, NoStatedClaim) and cfg in H.CLAIMS:
            out.setdefault(repo, []).append(cfg)
    for cfg in H.CLAIMS:
        assert cfg in CLAIMS_R4, f"round-3 claim without a round-4 decision: {cfg}"
    return out


# ---------------------------------------------------------------- layer-1 and layer-2 values

def profile_value(cfg, side):
    """Certified | Inconclusive for one side of the rk_round2 profile (orders 1..4)."""
    rk = cfg.get("rk_round2")
    if not rk:
        return Inconclusive("missing profile (no rk_round2 result)")
    if "error" in rk:
        return Inconclusive(f"checker refusal: {rk['error']}")
    prof = rk.get("orders")
    if not prof:
        return Inconclusive("missing profile (no orders decided)")
    qs = sorted(prof, key=int)
    if [int(q) for q in qs] != list(range(1, len(qs) + 1)):
        return Inconclusive(f"profile orders not 1..n: {qs}")
    good, labels = 0, []
    for q in qs:
        lab = prof[q][side]
        if lab in POSITIVE:
            good, labels = int(q), labels + [lab]
            continue
        basis = (min(labels, key=POSITIVE.index) if labels else None)
        if lab in NEGATIVE:
            return Certified(good, False, f"{side} profile: 1..{good} {basis}, {q} {lab}" if good else
                             f"{side} profile: order 1 {lab}")
        if good:
            return Certified(good, True, f"{side} profile: 1..{good} {basis}, {q} {lab} (undecided above)")
        return Inconclusive(f"{side} profile: order 1 is {lab}")
    basis = min(labels, key=POSITIVE.index)
    return Certified(good, True, f"{side} profile: 1..{good} {basis}; the checker decides orders 1..{good} only")


def nonautonomous_value(cfg):
    """Certified | Inconclusive: the extended non-autonomous order (within_bound_order, exact_order beside it);
    without it, the non-autonomous profile column."""
    rk = cfg.get("rk_round2") or {}
    if "error" in rk or not rk:
        return profile_value(cfg, "nonautonomous")
    w, e = rk.get("nonautonomous_within_bound_order"), rk.get("nonautonomous_exact_order")
    if w is None:
        return profile_value(cfg, "nonautonomous")
    how = "hold exactly" if e == w else f"hold within bound (exactly on the doubles: up to {e})"
    if w >= EXTENDED_MAX_ORDER:
        return Certified(w, True, f"extended non-autonomous conditions {how} up to {w}, the highest decided")
    return Certified(w, False, f"extended non-autonomous conditions {how} up to {w}, order {w + 1} excluded")


def layer2_value(row):
    """Measured | Inconclusive for one problem's 13.4 result."""
    if not isinstance(row, dict) or "verdict_by_p" not in row:
        return Inconclusive("layer 2 not run on this problem")
    ok = sorted(int(q) for q, v in row["verdict_by_p"].items() if v == "CONSISTENT")
    if len(ok) == 1:
        return Measured(ok[0], row.get("order"), "13.4 fit CONSISTENT with exactly this p")
    if not ok:
        return Inconclusive(f"13.4 fit {row.get('order')!r} (spread {row.get('spread')!r}) CONSISTENT with no p")
    return Inconclusive(f"13.4 fit CONSISTENT with several p: {ok}")


# ---------------------------------------------------------------- the lines of one configuration

def compare_claim(claim, auto):
    """(status, text) of the claim check against the autonomous layer-1 value."""
    if isinstance(claim, NoStatedClaim):
        return None
    if isinstance(auto, Inconclusive):
        return INCONCLUSIVE, f"claim {claim.order} ({claim.cite}): {auto.reason}"
    if not auto.at_least and auto.order < claim.order:
        return CANDIDATE, (f"certified order {auto.order} (order {auto.order + 1} certified to fail; {auto.basis}) "
                           f"< stated claim {claim.order} ({claim.cite} '{claim.text}')")
    if auto.order >= claim.order:
        return MET, f"certified order {show(auto)} meets stated claim {claim.order} ({claim.cite})"
    return INCONCLUSIVE, (f"stated claim {claim.order} ({claim.cite}) is above the highest decided order: "
                          f"certified {show(auto)}")


def compare_layers(l1, l2):
    """(status, text) of layer 1 against layer 2 on one problem."""
    if isinstance(l1, Inconclusive):
        return INCONCLUSIVE, f"layer 1: {l1.reason}"
    if isinstance(l2, Inconclusive):
        return INCONCLUSIVE, f"layer 2: {l2.reason}"
    bad = l2.order < l1.order if l1.at_least else l2.order != l1.order
    if bad:
        return CANDIDATE, f"layer-1 order {show(l1)} vs layer 2 CONSISTENT with p = {l2.order} only (fit {l2.fit:.3g})"
    return MET, f"layer-1 order {show(l1)}, layer 2 CONSISTENT with {l2.order}"


def compare_self(cfg, auto, nonauto):
    """(status, kind, text) of the self-comparison (autonomous vs non-autonomous order, stage times) or None."""
    rows = [i + 1 for i, lab in enumerate((cfg.get("rk_round2") or {}).get("stage_times") or [])
            if lab == "INCONSISTENT"]
    st = f"stage times inconsistent in rows {rows} (c_i != sum_j a_ij; c = {cfg.get('c')})" if rows else None
    if isinstance(auto, Certified) and isinstance(nonauto, Certified) and not nonauto.at_least \
            and nonauto.order < auto.order:
        return (CANDIDATE, "AUTONOMOUS-VS-NONAUTONOMOUS",
                f"non-autonomous order {show(nonauto)} < autonomous order {show(auto)}" + (f"; {st}" if st else ""))
    if st:
        return CANDIDATE, "STAGE-TIME", st
    return None


def lines_of(r):
    """Every line of one map: [{config, kind, status, text}] (statuses CANDIDATE / INCONCLUSIVE / MET / NOTE)."""
    out = []

    def add(cfg, kind, status, text):
        out.append({"config": cfg["config"], "kind": kind, "status": status, "text": text,
                    "label": label_of(r.get("repo"), cfg["config"])})

    for c in r.get("configs", []):
        claim = claim_of(c["config"])
        j0 = J0_R4.get(c["config"])
        if c["verdict"] == ABI and c.get("flag") != INCREMENT_ONLY and j0 is None:
            add(c, "AFFINE-BUT-INCONSISTENT", CANDIDATE,
                "AFFINE-BUT-INCONSISTENT under STATE: " + "; ".join(c.get("problems", [])))
        if c["verdict"] != ACCEPTED:
            if not isinstance(claim, NoStatedClaim):
                add(c, "CLAIM", INCONCLUSIVE, f"claim {claim.order}: no RK-FORM verdict ({c['verdict']}"
                    + (f", {c.get('flag')}" if c.get("flag") else "")
                    + (f", cause {c.get('cause')}" if c.get("cause") else "") + ")")
            continue
        auto, nonauto = profile_value(c, "autonomous"), nonautonomous_value(c)
        if j0 is not None:
            # the round-3 J = 0 rule, unchanged: only a stated W-method order could be a CANDIDATE
            if j0["w_method_order"] is not None:
                res = compare_claim(StatedClaim(j0["w_method_order"], j0["w_method_cite"], "W-method order"), auto)
                add(c, "CLAIM", *res)
            elif isinstance(auto, Certified) and not auto.at_least and auto.order < j0["rosenbrock_order"]:
                add(c, "J0-NOTE", "NOTE", f"{H.J0_SHORTFALL}: {show(auto)}")
        elif not isinstance(claim, NoStatedClaim):
            add(c, "CLAIM", *compare_claim(claim, auto))
        l2 = c.get("layer2") or {}
        if "status" in l2:
            add(c, "LAYERS", INCONCLUSIVE, f"layer 2 {l2['status']}: {l2.get('detail')}")
        else:
            for prob in sorted(l2):
                l1 = nonauto if prob in NONAUTONOMOUS_PROBLEMS else auto
                st, txt = compare_layers(l1, layer2_value(l2[prob]))
                add(c, "LAYERS", st, f"{prob}: {txt}")
        s = compare_self(c, auto, nonauto)
        if s:
            add(c, s[1], s[0], s[2])
    return out


def config_rows(r):
    """Per configuration: the tagged values the lines were computed from."""
    rows = []
    for c in r.get("configs", []):
        row = {"config": c["config"], "verdict": c["verdict"], "flag": c.get("flag"),
               "claim": tagged(claim_of(c["config"])),
               "round3_claim": list(H.CLAIMS[c["config"]]) if c["config"] in H.CLAIMS else None,
               "caveat": CAVEATS_R4.get(c["config"]), "known": KNOWN.get(c["config"]),
               "label": label_of(r.get("repo"), c["config"])}
        if c["verdict"] == ACCEPTED:
            row["autonomous"] = tagged(profile_value(c, "autonomous"))
            row["nonautonomous"] = tagged(nonautonomous_value(c))
            l2 = c.get("layer2") or {}
            row["layer2"] = ({"status": l2["status"]} if "status" in l2 else
                             {p: tagged(layer2_value(v)) for p, v in sorted(l2.items())})
        rows.append(row)
    return rows


# ---------------------------------------------------------------- (d) bounds, (f) trace list, the report

def step_map_bounds(pf):
    """(d) from reasons.json: at least the maps with an adapter, at most the maps not read as 'not a step map'."""
    return {s: {"at_least": pf[s]["adapter"], "at_most": pf[s]["maps"] - pf[s]["not a step map"],
                "not_a_step_map": pf[s]["not a step map"], "maps": pf[s]["maps"]} for s in ("DIRECT", "DELEGATE")}


CODE_PATH = {"CLAIM": "report_r4.compare_claim", "LAYERS": "report_r4.compare_layers",
             "AUTONOMOUS-VS-NONAUTONOMOUS": "report_r4.compare_self", "STAGE-TIME": "report_r4.compare_self",
             "AFFINE-BUT-INCONSISTENT": "report_r4.lines_of (verdict from harvest.decide via state.json)"}


def trace_list(maps):
    """(f): every CANDIDATE of every map, whatever its adapter."""
    items = []
    for r in maps:
        for ln in lines_of(r):
            if ln["status"] != CANDIDATE:
                continue
            cf = ln["config"]
            items.append({"id": r["id"], "stratum": r["stratum"], "repo": r["repo"],
                          "adapter_rule": r.get("adapter_rule"), "adapter_mediated": bool(r.get("adapter_mediated")),
                          "config": cf, "kind": ln["kind"], "reason": ln["text"],
                          "report_code_path": CODE_PATH[ln["kind"]],
                          "claim": show(claim_of(cf)),
                          "constants": constants_of(cf),
                          "known": KNOWN.get(cf), "label": ln["label"],
                          "to_check": f"{REVIEW_LABEL}: report-code path traced; repository source at the cited lines "
                                      "read; constants provenance checked as PIN 13.9 requires (s14 R4-(i) (f))"})
    return items


def report(run, out_dir):
    state = json.load(open(os.path.join(run, "state.json")))
    maps = [state["maps"][k] for k in sorted(state["maps"])]
    pf = H.population_finding({s: [r["id"] for r in maps if r["stratum"] == s] for s in ("DIRECT", "DELEGATE")})
    moved = moved_to_no_stated_claim()
    rep = {"what": "round 4 report rules (benchmark/ARTIFACT_PREREG.md s14 R4-(i)) applied to a harvest run",
           "report_r4_py_sha256": H.sha256(ME), "harvest_py_sha256": H.sha256(os.path.join(HERE, "harvest.py")),
           "run": run, "population_finding": pf, "step_map_bounds": step_map_bounds(pf),
           "moved_to_no_stated_claim": {k: {"count": len(v), "configs": v} for k, v in sorted(moved.items())},
           "claims": {cf: {"repo": repo, "round3": list(H.CLAIMS[cf]) if cf in H.CLAIMS else None,
                           "round4": tagged(cl)} for cf, (repo, cl) in CLAIMS_R4.items()},
           "strata": {}}
    for s in ("DIRECT", "DELEGATE"):
        ms = [r for r in maps if r["stratum"] == s]
        per = [{"id": r["id"], "repo": r["repo"], "adapter_rule": r.get("adapter_rule"),
                "adapter_mediated": bool(r.get("adapter_mediated")), "configs": config_rows(r), "lines": lines_of(r)}
               for r in ms if "configs" in r]
        lines = [dict(ln, id=p["id"]) for p in per for ln in p["lines"]]
        rep["strata"][s] = {"maps": len(ms), "maps_with_adapter": per,
                            "candidates": [ln for ln in lines if ln["status"] == CANDIDATE],
                            "inconclusive": [ln for ln in lines if ln["status"] == INCONCLUSIVE],
                            "notes": [ln for ln in lines if ln["status"] == "NOTE"]}
    rep["trace_list"] = trace_list(maps)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "report_r4.json"), "w") as fh:
        json.dump(rep, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(out_dir, "trace_list.json"), "w") as fh:
        json.dump({"what": "s14 R4-(i) (f): every CANDIDATE to trace, generated before any trace starts",
                   "review": REVIEW_LABEL,
                   "report_r4_py_sha256": rep["report_r4_py_sha256"], "run": run, "items": rep["trace_list"]},
                  fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(out_dir, "report_r4.md"), "w") as fh:
        fh.write(render_md(rep))
    with open(os.path.join(out_dir, "trace_list.md"), "w") as fh:
        fh.write(render_trace_md(rep["trace_list"]))
    return rep


def _label_md(ln):
    return f" (label: '{ln['label']}')" if ln.get("label") else ""


def render_md(rep):
    b = rep["step_map_bounds"]
    L = ["# Round 4 report (s14 R4-(i) report rules)", "",
         f"report_r4.py sha256 `{rep['report_r4_py_sha256']}`; harvest.py sha256 `{rep['harvest_py_sha256']}`.", "",
         "## Step-map bounds (from reasons.json, (d))", ""]
    for s in ("DIRECT", "DELEGATE"):
        L.append(f"- {s}: at least {b[s]['at_least']}, at most {b[s]['at_most']} of {b[s]['maps']} maps "
                 f"({b[s]['not_a_step_map']} read as 'not a step map')")
    L += ["", "## Configurations that moved to NO STATED CLAIM ((c), (e))", ""]
    for repo, v in rep["moved_to_no_stated_claim"].items():
        L.append(f"- {repo}: {v['count']} ({'; '.join(v['configs'])})")
    L += ["", "## Claims (round 3 -> round 4)", "", "| configuration | round 3 | round 4 |", "|---|---|---|"]
    for cf, v in rep["claims"].items():
        r3 = f"{v['round3'][0]} ({v['round3'][1]})" if v["round3"] else "-"
        r4 = v["round4"]
        r4s = (f"{r4['order']} ({r4['cite']} '{r4['text']}')" if r4["tag"] == "StatedClaim"
               else f"NO STATED CLAIM: {r4['note']}")
        L.append(f"| {cf} | {r3} | {r4s} |")
    for s in ("DIRECT", "DELEGATE"):
        st = rep["strata"][s]
        L += ["", f"## {s} ({st['maps']} maps)", "", f"CANDIDATEs: {len(st['candidates'])}", ""]
        for ln in st["candidates"]:
            L.append(f"- {ln['config']} [{ln['kind']}]: {ln['text']}{_label_md(ln)}")
        L += ["", f"INCONCLUSIVE lines: {len(st['inconclusive'])}", ""]
        for ln in st["inconclusive"]:
            L.append(f"- {ln['config']} [{ln['kind']}]: {ln['text']}{_label_md(ln)}")
        if st["notes"]:
            L += ["", "Notes (never CANDIDATEs):", ""] + [f"- {ln['config']}: {ln['text']}{_label_md(ln)}"
                                                         for ln in st["notes"]]
    L += ["", f"Trace list ((f)): {len(rep['trace_list'])} CANDIDATEs, in trace_list.json / trace_list.md; each is "
          f"checked by {REVIEW_LABEL}.", ""]
    return "\n".join(L)


def render_trace_md(items):
    L = ["# Round 4: CANDIDATEs to trace (s14 R4-(i) (f))", "", f"Checks: {REVIEW_LABEL}.", "",
         "Generated by report_r4.py; to be committed before any trace starts. Each item: trace the report-code path, "
         "read the repository source at the cited lines, check the provenance of the constants (PIN 13.9). Done by a "
         "reviewing model session; a founder session (itself a model session) reviews and records the result "
         f"({REVIEW_LABEL}).", ""]
    for i, it in enumerate(items, 1):
        L += [f"## T{i}. {it['config']} [{it['kind']}]", "",
              f"- map: {it['id']} ({it['stratum']}, adapter {it['adapter_rule']}"
              + (", adapter-mediated" if it["adapter_mediated"] else "") + ")",
              f"- reason: {it['reason']}", f"- report code: {it['report_code_path']}", f"- claim: {it['claim']}",
              f"- constants: {it['constants']}"] + ([f"- known: {it['known']}"] if it["known"] else []) \
            + ([f"- label: '{it['label']}'"] if it.get("label") else []) + [""]
    return "\n".join(L)


# ================================================================ ROUND-4 SCORED REPORT (`scored RUN_DIR OUT_DIR`)
#
# Written and committed before the round-4 scored run (s14: R4-(i) (a)-(f), R4 REVIEW WORDING, PIN R4 Julia probe,
# PIN R4 population REPORT RULES (i)-(iv); s13 13.6-13.8 with AMENDMENT C and D). Inputs: RUN_DIR/state.json
# (harvest_r4.py), adapters/harvest_r4/manifest.json (the frozen adapter decisions and choices). Outputs in OUT_DIR:
# harvest_report_r4.json / .md, trace_list_r4.json / .md ((f), before any trace), rejection_sample_r4.json and
# HANDCHECK_R4.md (13.7, before any check). Nothing here is checked or confirmed: every check is a
# REVIEW_LABEL check done after these files are committed.
PYGIMLI = "gimli-org/pyGIMLi"
STRATA = ("DIRECT", "DELEGATE")
STRATUM_N = {"DIRECT": 14, "DELEGATE": 45}
SAMPLE_SEED_R4 = "20261205:rej4"
MANIFEST_R4 = os.path.join(HERE, "adapters", "harvest_r4", "manifest.json")
# s14 PIN R4 population REPORT RULE (iii), the line's numbers copied
LOW_RECALL = ("Recall is low by construction: callee matching is liberal (simple name and arity, no Julia type "
              "resolution) and the population still came out at 59, with 0 kept in sintefmath/Jutul.jl (371 in "
              "scope), code-saturne/code_saturne (134) and GeoscienceAustralia/anuga_core (111), so the miss is the "
              "gate's structure, not its matching; the recall gap goes to round 5 under its own dated line and "
              "predictions.")
# s14 PIN R4 population line, KNOWN RULE ARTEFACT, its wording copied
RULE_ARTEFACT = ("KNOWN RULE ARTEFACT (disclosed, not fixed this round): the frozen own-body rule counts a loop index "
                 "over an RHS buffer (for i in eachindex(integrator.du)) as an RHS result; it is the (c) evidence "
                 "recorded for PERK_k2!.")
AMBIGUOUS_NA = "not applicable under AMENDMENT C"
AMBIGUOUS_NOTE = (f"AMBIGUOUS-CONTRACT: {AMBIGUOUS_NA}. The both-contract rule (b) and AMBIGUOUS-CONTRACT were "
                  "withdrawn by s13 AMENDMENT C, which s14 keeps (the 13.5 gate under C, implemented by harvest.py); "
                  "every verdict is the STATE verdict, and a map that is RK-FORM only when read as an increment is "
                  "reported as INCREMENT-ONLY.")
# Choices made before the first round-4 run and kept unchanged since; each is listed under 'Choices and caveats'.
CHOICES_CAVEATS = (
    "Round-3 'no adapter' readings carried over: every map seen in round 3 without a round-3 adapter keeps its "
    "round-3 'no adapter' reason, cite and evidence (adapters/harvest/reasons.json), unchanged and not re-read in "
    "round 4 (harvest_adapters_r4.py; listed per map below as UNKNOWN 'no adapter').",
    "ClimaTimeSteppers step_u!(integrator) template (cts__TimeStepperIntegrator.jl): the LowStorageRungeKutta2N "
    "family and the Multirate / MultirateInfinitesimalStep / WickerSkamarockRungeKutta families are excluded "
    "(not instantiated); the reasons are in the map's adapter choices below. The 2-argument LSRK step_u! is probed "
    "by its own round-3 R0 adapter.",
    "IMEX claim argument: for the ClimaTimeSteppers IMEX algorithm types the stated order is that of the IMEX pair, "
    "and the adapter runs the explicit tableau alone (T_imp! = nothing). An additive Runge-Kutta method of order p "
    "has an explicit tableau of order p (the additive order conditions contain the explicit tableau's classical "
    "ones), so the stated order is read as a claim about the configuration as run.",
    "COMPUTED vs COMPUTED-WITHIN-BOUND (harvest.py): a map is labelled COMPUTED only if every one of its "
    "configurations is COMPUTED (exact); one COMPUTED-WITHIN-BOUND configuration makes the whole map "
    "COMPUTED-WITHIN-BOUND. The per-map split is below.")
CATS = ("ACCEPTED", "INCREMENT-ONLY", "AFFINE-BUT-INCONSISTENT", "REJECTED", "UNKNOWN")


def category(r):
    if r["verdict"] == ACCEPTED:
        return "ACCEPTED"
    if r.get("flag") == INCREMENT_ONLY:
        return "INCREMENT-ONLY"
    if r["verdict"] == ABI:
        return "AFFINE-BUT-INCONSISTENT"
    return r["verdict"]


def cause_group(cause):
    if cause.startswith("adapter construction failed"):
        return "adapter construction failed"
    return cause


INCONCLUSIVE_REASONS = (("checker refusal", "checker refusal"), ("missing profile", "missing profile"),
                        ("above the highest decided order", "claim above the decided range"),
                        ("no RK-FORM verdict", "no RK-FORM verdict"),
                        ("no pinned Julia layer-2 code", "layer 2 not run (no pinned Julia layer-2 code)"),
                        ("layer 2 not run", "layer 2 not run on this problem"),
                        ("CONSISTENT with no p", "13.4 fit consistent with no p"),
                        ("CONSISTENT with several p", "13.4 fit consistent with several p"),
                        ("layer 2 ", "layer 2 not run (timeout or crash)"),
                        ("profile: order 1 is", "NOT-CERTIFIED at order 1"),
                        ("profile orders not", "profile orders not 1..n"))


def inconclusive_reason(text):
    for key, label in INCONCLUSIVE_REASONS:
        if key in text:
            return label
    return "other"


def wilson_of(k, n):
    return {"k": k, "n": n, "share": (k / n if n else None), "wilson95": H.wilson(k, n)}


def _rate_md(x):
    if not x["n"]:
        return f"{x['k']}/0 (n/a)"
    return f"{x['k']}/{x['n']} = {x['share']:.3f} (Wilson 95% [{x['wilson95'][0]:.3f}, {x['wilson95'][1]:.3f}])"


def _tl(repo):
    return f" ({TRIXI_LABEL})" if repo == TRIXI_REPO else ""


def rejection_sample_r4(maps):
    """13.7 with the round-4 seed: n = min(30, #rejections), stratified by class (largest remainder, at least 1 per
    class, ties by class name), within a class the first by sha256(seed|id); plus min(5, #) ACCEPTED maps whose
    adapter made a non-forced choice (harvest.rejection_sample's rule, seed SAMPLE_SEED_R4)."""
    import hashlib
    from fractions import Fraction

    def rank(key):
        return hashlib.sha256(f"{SAMPLE_SEED_R4}|{key}".encode()).hexdigest()

    rej = [r for r in maps if r["verdict"] == H.REJECTED]
    n = min(30, len(rej))
    by = {}
    for r in rej:
        by.setdefault(r["class"], []).append(r)
    alloc = {k: 1 for k in by} if n else {}
    rest = n - len(alloc)
    if rest > 0:
        quota = {k: Fraction(rest * len(v), len(rej)) for k, v in by.items()}
        base = {k: int(q) for k, q in quota.items()}
        left = rest - sum(base.values())
        for k in by:
            alloc[k] += base[k]
        for k in sorted(by, key=lambda k: (-(quota[k] - base[k]), k))[:left]:
            alloc[k] += 1
    picked = []
    for k in sorted(by):
        picked += sorted(by[k], key=lambda r: rank(r["id"]))[:min(alloc[k], len(by[k]))]
    acc = [r for r in maps if r["verdict"] == ACCEPTED and any(c != "none" for c in r.get("choices", []))]
    acc_pick = sorted(acc, key=lambda r: rank(r["id"]))[:min(5, len(acc))]
    acc_pick.sort(key=lambda r: (r["stratum"] != "DIRECT", r["id"]))
    return {"seed": SAMPLE_SEED_R4, "rejections": len(rej), "n": n, "allocation": alloc,
            "rejection_items": [{"id": r["id"], "stratum": r["stratum"], "repo": r["repo"], "class": r["class"],
                                 "site": r["site"], "config": r.get("from_config"),
                                 "adapter_mediated": bool(r.get("adapter_mediated")),
                                 "label": TRIXI_LABEL if r["repo"] == TRIXI_REPO else None} for r in picked],
            "accepted_adapter_choice_items": [{"id": r["id"], "stratum": r["stratum"], "repo": r["repo"],
                                               "choices": r["choices"], "mark": "accepted, adapter choice",
                                               "label": TRIXI_LABEL if r["repo"] == TRIXI_REPO else None}
                                              for r in acc_pick]}


def _count_block(ms):
    """Counts of one group of maps: categories, accepted split by table_kind, rejections by class, UNKNOWN by cause."""
    out = {"maps": len(ms), **{c: 0 for c in CATS}, "accepted_computed_exact": 0,
           "accepted_computed_within_bound": 0, "ambiguous_contract": AMBIGUOUS_NA, "rejections_by_class": {},
           "unknown_by_cause": {}}
    for r in ms:
        cat = category(r)
        out[cat] += 1
        if cat == "ACCEPTED":
            out["accepted_computed_exact" if r.get("table_kind") == "COMPUTED"
                else "accepted_computed_within_bound"] += 1
        elif cat == "REJECTED":
            out["rejections_by_class"][r["class"]] = out["rejections_by_class"].get(r["class"], 0) + 1
        elif cat == "UNKNOWN":
            g = cause_group(r["cause"])
            out["unknown_by_cause"][g] = out["unknown_by_cause"].get(g, 0) + 1
    return out


def _bounds(ms):
    n = len(ms)
    acc = sum(r["verdict"] == ACCEPTED for r in ms)
    rej = sum(r["verdict"] == H.REJECTED for r in ms)
    lo, hi = acc, acc + rej
    return {"n": n, "if_none_confirm": wilson_of(lo, n), "if_all_sampled_confirm": wilson_of(hi, n),
            "interpretation": ("both bounds are under 50%: the recogniser is the bottleneck (13.8)" if n and hi / n < 0.5
                               else "both bounds are at or above 50%" if n and lo / n >= 0.5 else
                               "the bounds straddle 50%: the 13.7 check decides" if n else "no maps")}


def _r4_bounds_from_manifest(man):
    """(d) from the frozen round-4 adapter decisions (manifest), per stratum: at least the maps with an adapter, at
    most the maps not read as 'not a step map'."""
    out = {}
    for s in STRATA:
        es = [e for e in man["maps"].values() if e["stratum"] == s]
        nsm = sum(1 for e in es if not e["adapter"] and e["reason"] == "not a step map")
        out[s] = {"maps": len(es), "at_least": sum(1 for e in es if e["adapter"]), "at_most": len(es) - nsm,
                  "not_a_step_map": nsm,
                  "no_adapter_by_reason": {x: sum(1 for e in es if not e["adapter"] and e["reason"] == x)
                                           for x in H.NO_ADAPTER_REASONS}}
    return out


def scored(run, out_dir):
    state = json.load(open(os.path.join(run, "state.json")))
    maps = [state["maps"][k] for k in sorted(state["maps"])]
    man = json.load(open(MANIFEST_R4))
    assert len(maps) == 59, f"expected 59 maps, got {len(maps)}"
    sel = {"all": lambda r: True, "excluding gimli-org/pyGIMLi": lambda r: r["repo"] != PYGIMLI}
    rep = {"what": "round 4 scored report (s14; report_r4.scored)", "report_r4_py_sha256": H.sha256(ME),
           "harvest_py_sha256": H.sha256(os.path.join(HERE, "harvest.py")),
           "harvest_r4_py_sha256": H.sha256(os.path.join(HERE, "harvest_r4.py")),
           "manifest_sha256": H.sha256(MANIFEST_R4), "starts": state["starts"],
           "restarts": len(state["starts"]) - 1,
           "notes": {"low_recall": LOW_RECALL, "rule_artefact": RULE_ARTEFACT, "ambiguous_contract": AMBIGUOUS_NOTE,
                     "trixi_label": TRIXI_LABEL, "review": REVIEW_LABEL, "already_known": ALREADY_KNOWN},
           "step_map_bounds_r4": _r4_bounds_from_manifest(man)}
    per_map_lines = {r["id"]: lines_of(r) for r in maps if "configs" in r}
    rep["strata"] = {}
    for s in STRATA:
        ms = [r for r in maps if r["stratum"] == s]
        assert len(ms) == STRATUM_N[s], (s, len(ms))
        st = {}
        for name, f in sel.items():
            sub = [r for r in ms if f(r)]
            blk = _count_block(sub)
            blk["accepted_rate"] = wilson_of(blk["ACCEPTED"], len(sub))
            blk["accepted_exact_rate"] = wilson_of(blk["accepted_computed_exact"], len(sub))
            blk["accepted_within_bound_rate"] = wilson_of(blk["accepted_computed_within_bound"], len(sub))
            blk["x13_8"] = _bounds(sub)
            st[name] = blk
        st["by_entry"] = {k: _count_block([r for r in ms if r["passed_on"] == k]) for k in ("own body", "one level")}
        st["by_round3"] = {"seen in round 3": _count_block([r for r in ms if r["seen_in_round3"]]),
                           "new": _count_block([r for r in ms if not r["seen_in_round3"]])}
        st["by_entry_excluding_pygimli"] = {k: _count_block([r for r in ms if r["passed_on"] == k
                                                             and r["repo"] != PYGIMLI])
                                            for k in ("own body", "one level")}
        st["by_round3_excluding_pygimli"] = {
            "seen in round 3": _count_block([r for r in ms if r["seen_in_round3"] and r["repo"] != PYGIMLI]),
            "new": _count_block([r for r in ms if not r["seen_in_round3"] and r["repo"] != PYGIMLI])}
        rep["strata"][s] = st
    rep["totals_counts_only"] = {name: _count_block([r for r in maps if f(r)]) for name, f in sel.items()}
    rep["totals_by_entry"] = {k: _count_block([r for r in maps if r["passed_on"] == k])
                              for k in ("own body", "one level")}
    rep["totals_by_round3"] = {"seen in round 3": _count_block([r for r in maps if r["seen_in_round3"]]),
                               "new": _count_block([r for r in maps if not r["seen_in_round3"]])}
    repos = {}
    for r in maps:
        d = repos.setdefault(r["repo"], {"maps": 0, "DIRECT": 0, "DELEGATE": 0, "own body": 0, "one level": 0,
                                         "seen": 0, "new": 0, **{c: 0 for c in CATS}, "candidates": 0,
                                         "candidates_already_known": 0, "no_stated_claim_configs": 0,
                                         "label": TRIXI_LABEL if r["repo"] == TRIXI_REPO else None})
        d["maps"] += 1
        d[r["stratum"]] += 1
        d[r["passed_on"]] += 1
        d["seen" if r["seen_in_round3"] else "new"] += 1
        d[category(r)] += 1
        for ln in per_map_lines.get(r["id"], []):
            if ln["status"] == CANDIDATE:
                d["candidates_already_known" if KNOWN_R4.get(ln["config"]) else "candidates"] += 1
        d["no_stated_claim_configs"] += sum(isinstance(claim_of(c["config"]), NoStatedClaim)
                                            for c in r.get("configs", []))
    rep["by_repository"] = dict(sorted(repos.items()))
    rep["maps"] = [{"id": r["id"], "stratum": r["stratum"], "repo": r["repo"], "passed_on": r["passed_on"],
                    "seen_in_round3": r["seen_in_round3"], "category": category(r), "verdict": r["verdict"],
                    "flag": r.get("flag"), "table_kind": r.get("table_kind"), "class": r.get("class"),
                    "site": r.get("site"), "cause": r.get("cause"), "detail": r.get("detail"),
                    "adapter_rule": r.get("adapter_rule"), "adapter_mediated": bool(r.get("adapter_mediated")),
                    "adapter_source": r.get("adapter_source"), "choices": r.get("choices"),
                    "label": TRIXI_LABEL if r["repo"] == TRIXI_REPO else None,
                    "configs": config_rows(r) if "configs" in r else None,
                    "config_results": [{k: c.get(k) for k in ("config", "verdict", "flag", "table_kind", "cause",
                                                              "class", "site", "detail", "stacktrace")}
                                       for c in r.get("configs", [])] or None}
                   for r in maps]
    lines = [dict(ln, id=mid, stratum=state["maps"][mid]["stratum"], repo=state["maps"][mid]["repo"],
                  known=KNOWN_R4.get(ln["config"])) for mid, ls in per_map_lines.items() for ln in ls]
    cands = [ln for ln in lines if ln["status"] == CANDIDATE]
    rep["candidates"] = cands
    rep["candidate_counts"] = {s: {"discoveries": sum(1 for ln in cands if ln["stratum"] == s and not ln["known"]),
                                   "already_known": sum(1 for ln in cands if ln["stratum"] == s and ln["known"])}
                               for s in STRATA}
    rep["inconclusive_by_reason"] = {}
    for ln in lines:
        if ln["status"] == INCONCLUSIVE:
            k = inconclusive_reason(ln["text"])
            rep["inconclusive_by_reason"].setdefault(ln["stratum"], {}).setdefault(k, []).append(
                {"id": ln["id"], "config": ln["config"], "kind": ln["kind"], "text": ln["text"],
                 "label": ln["label"]})
    rep["notes_lines"] = [ln for ln in lines if ln["status"] == "NOTE"]
    rep["no_stated_claim_configs"] = [{"id": r["id"], "stratum": r["stratum"], "repo": r["repo"],
                                       "config": c["config"], "note": claim_of(c["config"]).note}
                                      for r in maps for c in r.get("configs", [])
                                      if isinstance(claim_of(c["config"]), NoStatedClaim)]
    run_cfgs = {c["config"] for r in maps for c in r.get("configs", [])}
    rep["moved_to_no_stated_claim"] = {repo: {"count": len([c for c in v if c in run_cfgs]),
                                              "configs": [c for c in v if c in run_cfgs]}
                                       for repo, v in sorted(moved_to_no_stated_claim().items())}
    rep["layer2"] = {f"{r['id']} | {c['config']}": H.layer2_status(c)[0] for r in maps for c in r.get("configs", [])}
    rep["sample"] = rejection_sample_r4(maps)
    rep["trace_list"] = trace_list(maps)
    for it in rep["trace_list"]:
        it["already_known"] = KNOWN_R4.get(it["config"])
    os.makedirs(out_dir, exist_ok=True)
    _dump(os.path.join(out_dir, "harvest_report_r4.json"), rep)
    _dump(os.path.join(out_dir, "trace_list_r4.json"),
          {"what": "s14 R4-(i) (f): every CANDIDATE of the round-4 scored run, to trace; generated and committed "
                   "before any trace starts", "review": REVIEW_LABEL,
           "report_r4_py_sha256": rep["report_r4_py_sha256"], "run": run, "items": rep["trace_list"]})
    _dump(os.path.join(out_dir, "rejection_sample_r4.json"), rep["sample"])
    with open(os.path.join(out_dir, "harvest_report_r4.md"), "w") as fh:
        fh.write(render_scored_md(rep))
    with open(os.path.join(out_dir, "trace_list_r4.md"), "w") as fh:
        fh.write(render_trace_md(rep["trace_list"]).replace("# Round 4: CANDIDATEs to trace",
                                                            "# Round 4 scored run: CANDIDATEs to trace", 1)
                 + "\n" + _trace_checklist(rep, state))
    with open(os.path.join(out_dir, "HANDCHECK_R4.md"), "w") as fh:
        fh.write(render_handcheck_md(rep, state))
    return rep


def _dump(path, doc):
    with open(path, "w") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False, default=str)
        fh.write("\n")


def _src_line(repo, cite):
    """Text of a repository-relative 'path:line' (first line of a range) in the round-3 checkout."""
    try:
        path, _, line = cite.split("  (")[0].rpartition(":")
        first = int(line.split("-")[0].split(",")[0])
        txt = open(os.path.join(H.H3, "src", H.repo_dir(repo), path), errors="replace").read().splitlines()
        return txt[first - 1].strip()
    except Exception:      # noqa: BLE001
        return None


def _trace_checklist(rep, state):
    L = ["# Checklist for the reviewing session (nothing below has been checked)", "",
         f"Every item is checked by {REVIEW_LABEL}. For each T-item: (1) open the report-code function named and "
         "confirm the CANDIDATE comes from a certified value or a two-layer contradiction, not from an absent value; "
         "(2) read the repository source at the claim's cite and at the constants' lines; (3) check the provenance "
         "of every constant the table is built from (PIN 13.9): written as an exact literal, or computed with more "
         "than one floating-point operation before the probe sees it; (4) for an adapter-mediated map, rule out a "
         "fault of the adapter (template, its choices, the f! wrapper).", ""]
    for i, it in enumerate(rep["trace_list"], 1):
        cite = getattr(claim_of(it["config"]), "cite", None)
        L += [f"## T{i} checklist: {it['config']}" + (f" ({it['label']})" if it.get("label") else ""),
              f"- claim cite: {cite or 'none (NO STATED CLAIM)'}"
              + (f"; line: `{_src_line(it['repo'], cite)}`" if cite else ""),
              f"- constants: {it['constants']}",
              f"- adapter choices: {'; '.join(state['maps'][it['id']].get('choices', [])) or 'none'}"]
        if it.get("already_known"):
            L.append(f"- {it['already_known']}")
        L += ["- [ ] report-code path traced  - [ ] source lines read  - [ ] constants provenance checked"
              + ("  - [ ] adapter fault ruled out" if it["adapter_mediated"] else ""), ""]
    return "\n".join(L) + "\n"


def render_handcheck_md(rep, state):
    smp = rep["sample"]
    L = ["# Round 4 scored run: 13.7 check list", "",
         f"Seed '{smp['seed']}'. Rejections: {smp['rejections']}; sampled n = {smp['n']} (allocation by class "
         f"{smp['allocation']}). ACCEPTED maps whose adapter made a non-forced choice: "
         f"{len(smp['accepted_adapter_choice_items'])} listed, marked 'accepted, adapter choice'.",
         f"Checks: {REVIEW_LABEL}. Generated and committed before any check; nothing below has been checked.", ""]
    if not smp["rejection_items"]:
        L += ["No rejections: the rejection sample is empty.", ""]
    for i, it in enumerate(smp["rejection_items"], 1):
        L += [f"## R{i}. {it['id']} ({it['stratum']}){_tl(it['repo'])}",
              f"- class: {it['class']}; config: {it.get('config')}"
              + (" (adapter-mediated)" if it["adapter_mediated"] else ""),
              f"- raise site: {it['site']}", f"- line: `{H._src_line(it['repo'], it['site'])}`",
              "- [ ] site right  - [ ] class right", ""]
    for i, it in enumerate(smp["accepted_adapter_choice_items"], 1):
        r = state["maps"][it["id"]]
        L += [f"## A{i}. {it['id']} ({it['stratum']}), accepted, adapter choice{_tl(it['repo'])}"]
        L += [f"- choice: {c}" for c in it["choices"]]
        for c in r.get("configs", []):
            L.append(f"- {c['config']}: A = {c.get('A')}, b = {c.get('b')}, c = {c.get('c')}, table_kind "
                     f"{c.get('table_kind')}; constants: {constants_of(c['config'])}")
        L += ["- [ ] the choices do not change what is certified", ""]
    cand_ids = {ln["id"] for ln in rep["candidates"]}
    med = [r for r in rep["maps"] if r["adapter_mediated"]
           and (r["category"] in ("REJECTED", "AFFINE-BUT-INCONSISTENT") or r["id"] in cand_ids)]
    L += ["# Adapter-mediated results (AMENDMENT D (iii))", "",
          f"{len(med)} map(s) with an R2' template adapter have a REJECTED or AFFINE-BUT-INCONSISTENT verdict or a "
          "CANDIDATE line. Each is 'adapter-mediated': a fault of the adapter (our code) is ruled out before "
          "anything is reported as a defect in the repository.", ""]
    for i, r in enumerate(med, 1):
        L += [f"## M{i}. {r['id']} ({r['stratum']}), adapter-mediated{_tl(r['repo'])}",
              f"- verdict: {r['verdict']}{' ' + r['flag'] if r.get('flag') else ''}; class: {r.get('class')}; site: "
              f"{r.get('site')}"]
        if r.get("site"):
            L.append(f"- line: `{H._src_line(r['repo'], r['site'])}`")
        L += [f"- adapter choice: {c}" for c in (r.get("choices") or [])]
        L += ["- [ ] adapter fault ruled out (template, its choices, the f! wrapper)  - [ ] site/class right", ""]
    return "\n".join(L) + "\n"


def _blk_md(b):
    rej = ", ".join(f"{k} {v}" for k, v in sorted(b["rejections_by_class"].items())) or "none"
    unk = ", ".join(f"{k} {v}" for k, v in sorted(b["unknown_by_cause"].items())) or "none"
    return (f"{b['maps']} maps: ACCEPTED {b['ACCEPTED']} (COMPUTED exact {b['accepted_computed_exact']}, "
            f"COMPUTED-WITHIN-BOUND {b['accepted_computed_within_bound']}); AMBIGUOUS-CONTRACT "
            f"{AMBIGUOUS_NA}; INCREMENT-ONLY {b['INCREMENT-ONLY']}; AFFINE-BUT-INCONSISTENT (not flagged) "
            f"{b['AFFINE-BUT-INCONSISTENT']}; REJECTED {b['REJECTED']} ({rej}); UNKNOWN {b['UNKNOWN']} ({unk})")


def render_scored_md(rep):
    L = ["# Round 4 scored run report (s14; 59 maps of the PIN R4 population)", "",
         f"report_r4.py sha256 `{rep['report_r4_py_sha256']}`; harvest_r4.py sha256 `{rep['harvest_r4_py_sha256']}`; "
         f"harvest.py sha256 `{rep['harvest_py_sha256']}`; manifest sha256 `{rep['manifest_sha256']}`. Starts: "
         f"{len(rep['starts'])} (restarts: {rep['restarts']}).", "",
         "Wording: a CANDIDATE is a candidate, never a defect, until it is traced ((f)) and checked "
         f"({REVIEW_LABEL}). Every Trixi.jl line, row and item carries the label '{TRIXI_LABEL}'.", "",
         "## Rules stated before the run", "", f"- {LOW_RECALL}", f"- {RULE_ARTEFACT}", f"- {AMBIGUOUS_NOTE}",
         f"- The pyGIMLi order-3 stage-time defect is reported as '{ALREADY_KNOWN}' and is excluded from every "
         "discovery count.",
         "- Rates are given per stratum only (DIRECT n = 14, DELEGATE n = 45), each also excluding gimli-org/pyGIMLi; "
         "they are never pooled (R4-(iii)(5)). DELEGATE has 45 maps, all taken (no draw), so its counts are exact "
         "counts of the stratum; the Wilson intervals are given as REPORT RULE (ii) asks.", ""]
    carried = [m for m in rep["maps"] if m["category"] == "UNKNOWN" and m["seen_in_round3"]
               and str(m.get("cause", "")).startswith("no adapter")]
    L += ["## Choices and caveats", "", f"- {CHOICES_CAVEATS[0]} Maps: {len(carried)}."]
    L += [f"- {x}" for x in CHOICES_CAVEATS[1:]]
    for m in rep["maps"]:
        kinds = [c.get("table_kind") for c in (m.get("config_results") or []) if c.get("verdict") == ACCEPTED]
        if m["category"] == "ACCEPTED" and kinds:
            wb = sum(k == "COMPUTED-WITHIN-BOUND" for k in kinds)
            L.append(f"  - {m['id']}: {m['table_kind']} ({len(kinds) - wb} configurations COMPUTED exact, {wb} "
                     f"COMPUTED-WITHIN-BOUND){_tl(m['repo'])}")
    L.append("")
    b = rep["step_map_bounds_r4"]
    L += ["## Step-map bounds from the frozen adapter decisions ((d); adapters/harvest_r4/manifest.json)", ""]
    for s in STRATA:
        L.append(f"- {s}: at least {b[s]['at_least']}, at most {b[s]['at_most']} of {b[s]['maps']} maps "
                 f"({b[s]['not_a_step_map']} read as 'not a step map'; no adapter by reason: "
                 + ", ".join(f"{k} {v}" for k, v in b[s]["no_adapter_by_reason"].items()) + ")")
    L += ["", "## Per repository (REPORT RULE (i))", "",
          "| repository | maps | DIRECT | DELEGATE | own body | one level | seen | new | ACCEPTED | INCREMENT-ONLY | "
          "ABI | REJECTED | UNKNOWN | CANDIDATE lines (discoveries) | already known | NO STATED CLAIM configs |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for repo, d in rep["by_repository"].items():
        L.append(f"| {repo}{_tl(repo)} | {d['maps']} | {d['DIRECT']} | {d['DELEGATE']} | {d['own body']} | "
                 f"{d['one level']} | {d['seen']} | {d['new']} | {d['ACCEPTED']} | {d['INCREMENT-ONLY']} | "
                 f"{d['AFFINE-BUT-INCONSISTENT']} | {d['REJECTED']} | {d['UNKNOWN']} | {d['candidates']} | "
                 f"{d['candidates_already_known']} | {d['no_stated_claim_configs']} |")
    L += ["", "## Headline per stratum (accepted RK-FORM and certified, split by table_kind)", ""]
    for s in STRATA:
        st = rep["strata"][s]
        L += [f"### {s}", ""]
        for name in ("all", "excluding gimli-org/pyGIMLi"):
            x = st[name]
            L += [f"- {name}: {_blk_md(x)}",
                  f"  - accepted rate {_rate_md(x['accepted_rate'])}; COMPUTED exact "
                  f"{_rate_md(x['accepted_exact_rate'])}; COMPUTED-WITHIN-BOUND "
                  f"{_rate_md(x['accepted_within_bound_rate'])}",
                  f"  - 13.8: if none of the sampled rejections is confirmed {_rate_md(x['x13_8']['if_none_confirm'])}"
                  f"; if all sampled sites confirm {_rate_md(x['x13_8']['if_all_sampled_confirm'])}; "
                  f"{x['x13_8']['interpretation']}"]
        for k, v in st["by_entry"].items():
            L.append(f"- entered by {k}: {_blk_md(v)}; excluding pyGIMLi: "
                     f"{_blk_md(st['by_entry_excluding_pygimli'][k])}")
        for k, v in st["by_round3"].items():
            L.append(f"- {k}: {_blk_md(v)}; excluding pyGIMLi: {_blk_md(st['by_round3_excluding_pygimli'][k])}")
        c = rep["candidate_counts"][s]
        L += [f"- CANDIDATE lines: {c['discoveries']} counted as discoveries; {c['already_known']} already known "
              "(not counted)", ""]
    L += ["## Totals (counts only; rates are never pooled)", ""]
    for name, x in rep["totals_counts_only"].items():
        L.append(f"- {name}: {_blk_md(x)}")
    for k, v in rep["totals_by_entry"].items():
        L.append(f"- entered by {k}: {_blk_md(v)}")
    for k, v in rep["totals_by_round3"].items():
        L.append(f"- {k}: {_blk_md(v)}")
    L += ["", "## Every map", ""]
    for m in rep["maps"]:
        L.append(f"- {m['id']} [{m['stratum']}, {m['passed_on']}, "
                 f"{'seen in round 3' if m['seen_in_round3'] else 'new'}]: {m['category']}"
                 + (f" ({m['table_kind']})" if m.get("table_kind") else "")
                 + (f", class {m['class']} at {m['site']}" if m.get("class") else "")
                 + (f", cause {m['cause']}" if m.get("cause") else "")
                 + (", adapter-mediated" if m["adapter_mediated"] else "") + _tl(m["repo"]))
        for c in m.get("config_results") or []:
            L.append(f"  - {c['config']}: {c['verdict']}{' ' + c['flag'] if c.get('flag') else ''}"
                     + (f", {c['table_kind']}" if c.get("table_kind") else "")
                     + (f", cause {c['cause']}" if c.get("cause") else "")
                     + (f", class {c['class']} at {c['site']}" if c.get("class") else "")
                     + (f", stack trace {c['stacktrace']}" if c.get("stacktrace") else "") + _tl(m["repo"]))
        if m["category"] == "ACCEPTED" and m.get("choices"):
            L.append("  - adapter choices the source does not force: " + "; ".join(m["choices"]) + _tl(m["repo"]))
    L += ["", "## Rejections by class, with raise site", ""]
    rej = sorted((m for m in rep["maps"] if m["category"] == "REJECTED"), key=lambda m: (m["class"], m["id"]))
    L += [f"- {m['class']}: {m['id']} raised at {m['site']}" + (" (adapter-mediated)" if m["adapter_mediated"] else "")
          + _tl(m["repo"]) for m in rej] or ["- none"]
    L += ["", "## UNKNOWN by cause", ""]
    unk = {}
    for m in rep["maps"]:
        if m["category"] == "UNKNOWN":
            unk.setdefault(cause_group(m["cause"]), []).append(m)
    for k, ms in sorted(unk.items()):
        L.append(f"- {k}: {len(ms)}")
        L += [f"  - {m['id']}{_tl(m['repo'])}" for m in ms]
    L += ["", "## CANDIDATE lines (R4-(i) (a); every one is on the trace list)", ""]
    L += [f"- {ln['id']} | {ln['config']} [{ln['kind']}]: {ln['text']}"
          + (f" -- {ln['known']}" if ln.get("known") else "") + _tl(ln["repo"]) for ln in rep["candidates"]] \
        or ["- none"]
    L += ["", "## INCONCLUSIVE lines by reason (R4-(i) (b))", ""]
    for s in STRATA:
        for k, v in sorted(rep["inconclusive_by_reason"].get(s, {}).items()):
            L.append(f"- {s}, {k}: {len(v)}")
            L += [f"  - {x['id']} | {x['config']} [{x['kind']}]: {x['text']}"
                  + (f" ({x['label']})" if x.get("label") else "") for x in v]
    if rep["notes_lines"]:
        L += ["", "Notes (never CANDIDATEs):", ""]
        L += [f"- {ln['id']} | {ln['config']}: {ln['text']}{_tl(ln['repo'])}" for ln in rep["notes_lines"]]
    L += ["", "## NO STATED CLAIM (R4-(i) (c), (e))", "",
          f"Configurations run with NO STATED CLAIM: {len(rep['no_stated_claim_configs'])}."]
    L += [f"- {x['id']} | {x['config']}: {x['note']}{_tl(x['repo'])}" for x in rep["no_stated_claim_configs"]]
    L += ["", "Configurations that had a round-3 claim and moved to NO STATED CLAIM under (c), per repository "
          "(counted over the configurations run in round 4):"]
    L += [f"- {repo}: {v['count']} ({'; '.join(v['configs'])})" for repo, v in rep["moved_to_no_stated_claim"].items()]
    smp = rep["sample"]
    L += ["", "## 13.7", "",
          f"Rejection sample (seed '{smp['seed']}'): {len(smp['rejection_items'])} of {smp['rejections']} rejections; "
          f"ACCEPTED maps with a non-forced adapter choice: {len(smp['accepted_adapter_choice_items'])}. The list is "
          f"rejection_sample_r4.json and the check list HANDCHECK_R4.md; checks are {REVIEW_LABEL} and have not been "
          "done.", "", f"Trace list ((f)): {len(rep['trace_list'])} CANDIDATE lines in trace_list_r4.json / "
          f"trace_list_r4.md, with a checklist; each is checked by {REVIEW_LABEL}; none is traced here.", "",
          "## Layer 2 (13.4; Python configurations only, no pinned Julia layer-2 code)", ""]
    L += [f"- {k}: {v}" + _tl(k.split(":", 1)[0]) for k, v in sorted(rep["layer2"].items())]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    if sys.argv[1] == "scored":
        scored(sys.argv[2], sys.argv[3])
    else:
        report(sys.argv[1], sys.argv[2])
