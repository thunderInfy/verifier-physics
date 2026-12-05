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
# Findings already established elsewhere: a candidate whose configuration is listed here is still a CANDIDATE and
# still traced; the report prints the pointer so that it is not counted as new.
KNOWN = {"pyGIMLi RungeKutta.step order=3": "benchmark/artifact_harvest/findings/pygimli_rk3_stage_time.md "
                                            "(round 2; the 13.5 positive control)"}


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
        j0 = H.J0_REDUCTION.get(c["config"])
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
               "caveat": H.CAVEATS.get(c["config"]), "known": KNOWN.get(c["config"]),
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
                          "constants": H.CONSTANTS.get(cf.rsplit(" ", 1)[0], H.CONSTANTS.get(cf, "see the adapter")),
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


if __name__ == "__main__":
    report(sys.argv[1], sys.argv[2])
