"""Generate numbers.tex for papers/seeded-referee/main.tex: one \\newcommand per number the paper prints.

Every value comes from the study's analysis output, research/next-paper/seeded-referee/main/analysis.json
(written once by analysis/analyze.py; MAIN.md records the run). Nothing is typed in by hand. Where analysis.json
does not hold a value as a number, it is derived here from analysis.json's own fields, and the comment says how.
The one exception is the implication sentence's denominators (all targets, abstractable targets), which
analysis.json holds only for the main run's targets: they are counted from the two implication.json files that
analysis.json names, after checking that each file's sha256 equals the `file_sha256` analysis.json records.
Three more groups are read from committed files, not analysis.json: the full sha256 of b0/b0.py and of the scorer
(scoring/score_items.py); the number of B1 clean-room manifests, each checked here to record the sha256 of the
committed brief for its mode (b1/briefs/plain.md or reference.md); and two commit ids (the scorer's last change, the
first main-output commit), held as constants below because numbers.tex must not depend on the clone's depth;
tests/test_seeded_paper.py checks them against git. A last group is counted or copied from the committed key
(key/key.json), the base statements (faithful/run/bases.json), the worked example's reference statement
(fresh-writer/harness/data/references.json), the scored outputs (main/scored/<role>/), the
preregistration's amendment headings and arm S's pilot 2 GO-NO-GO.md: the faithful split, the number of amendments,
arm S's scored units, and the texts and verdicts of the items the paper shows as examples (EXAMPLE, NEGATION,
QB_EXAMPLE below; their texts are checked against each other before they are printed).

Rounding, fixed:
- counts: integers, as stored;
- rates, interval ends, bounds, estimates, kappas, PABAK: three decimals (Python's format(x, ".3f"));
- the margin: two decimals;
- p values: two significant digits (format(p, ".1e")); the primary p in that e-notation, the form the section 16
  headline prints, with the exact fraction from analysis.json beside it, and every p also as m\\times10^{e} for
  math mode (the same digits);
- strings analysis.json already holds in printed form (planning powers, the realised-draw power, the measured size,
  the diffable share): the digits are taken from that string unchanged.
Negative values print with \\textminus.

Usage: uv run python papers/seeded-referee/numbers.py [--check]
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
STUDY = ROOT / "research" / "next-paper" / "seeded-referee"
ANALYSIS = STUDY / "main" / "analysis.json"
IMPLICATION = {"v1": STUDY / "implication" / "implication.json",
               "v2": STUDY / "implication" / "v2" / "implication.json"}
OUT = HERE / "numbers.tex"
B0_PY = STUDY / "b0" / "b0.py"
SCORER = STUDY / "scoring" / "score_items.py"
B1_BRIEFS = {"b1": STUDY / "b1" / "briefs" / "plain.md", "b1-ref": STUDY / "b1" / "briefs" / "reference.md"}
# Two commits of main's history, kept here as constants so that numbers.tex does not depend on the clone's depth;
# tests/test_seeded_paper.py checks both against git: SCORER_COMMIT is the last commit that changed SCORER
# (`git log --format=%H -- <SCORER>`, first line), FIRST_MAIN_OUTPUT_COMMIT the earliest commit that added a file
# under main/r*/ (a main-run output), and the first is an ancestor of the second.
SCORER_COMMIT = "0fc541a5b7f4a48edc86547138596f817b897ce2"
FIRST_MAIN_OUTPUT_COMMIT = "2aa16a6df0eb58b8826a28f6efab676e25b5cf19"
KEY = STUDY / "key" / "key.json"
BASES = STUDY / "faithful" / "run" / "bases.json"
PREREG = STUDY / "PREREG.md"
ARM_S = ROOT / "research" / "next-paper" / "fresh-writer" / "runs" / "pilot2" / "GO-NO-GO.md"
REFERENCES = ROOT / "research" / "next-paper" / "fresh-writer" / "harness" / "data" / "references.json"
# The paper's worked example (Section 2): one base with its reference, an S2 plant on it that Lean proved true, a
# Lean-proved rewrite of it and its unmutated text, all from the main run; and the negation table (Section 5): a refutation base's unmutated text and the
# N plant that drops its leading negation, plus one Q-b plant. (bundle, item id) as in key/key.json.
EXAMPLE = {"Plant": ("r394155", "C17"), "Rewrite": ("r496990", "R48"), "Unmut": ("r602703", "U46")}
NEGATION = {"Base": ("r681579", "U12"), "Plant": ("r976563", "N02")}
QB_EXAMPLE = ("r681579", "Qb02")
EX_ROLES = {"Rater": "rater", "RaterB": "descriptive", "BOne": "b1", "BZero": "b0"}

ATOMS = {"C": "atom C", "D": "atom D", "N": "atom N", "O": "atom O", "Qa": "atom Q-a", "Qb": "atom Q-b"}
ROLES = {"Rater": "rater", "RaterB": "descriptive", "BOne": "b1", "BOneRef": "b1_ref", "BZero": "b0"}
ATOM_CI_ROLES = ("Rater", "BOne", "BZero")  # per-atom CP intervals printed for these; counts for all
PROVED = "match-rule-ambiguous: proved"
ABSTRACTION_FAILED = "not shown: abstraction failed"


def r3(x: float) -> str:
    s = format(x, ".3f")
    return "\\textminus{}" + s[1:] if s.startswith("-") else s


def r2(x: float) -> str:
    s = format(x, ".2f")
    return "\\textminus{}" + s[1:] if s.startswith("-") else s


def cap(s: str) -> str:
    return s[0].upper() + s[1:]


def pval(p: float) -> str:
    return format(p, ".1e")


def psci(p: float) -> str:
    """The same two digits as pval, as TeX for math mode: 3.1e-05 -> 3.1\\times10^{-5}."""
    mant, exp = pval(p).split("e")
    return f"{mant}\\times10^{{{int(exp)}}}"


def one(pattern: str, text: str) -> str:
    """The single match of `pattern`'s group in a printed string of analysis.json; refuse anything else."""
    found = re.findall(pattern, text)
    if len(found) != 1:
        raise SystemExit(f"numbers.py: expected one match of {pattern!r} in {text!r}, found {found}")
    return found[0]


def numbers() -> list[tuple[str, str, str]]:
    a = json.loads(ANALYSIS.read_text())
    out: list[tuple[str, str, str]] = []

    def add(name, value, src):
        if not re.fullmatch(r"[A-Za-z]+", name):
            raise SystemExit(f"numbers.py: macro name {name!r} is not letters only")
        out.append((name, str(value), src))

    g = a["grain"]

    def unit(role, kind, set_, variant="primary"):
        return g[role][kind][set_][variant]["unit"]

    # ---- design: bundles, runs, items
    roles_run = ("rater", "descriptive", "b1", "b1_ref")
    bundles = {f["bundle"] for r in roles_run for f in a["inputs"][r]["files"]}
    add("NBundles", len(bundles), "distinct bundles in inputs.{rater,descriptive,b1,b1_ref}.files")
    add("NRuns", sum(len(a["inputs"][r]["files"]) for r in roles_run),
        "clean-room outputs: files in inputs.{rater,descriptive,b1,b1_ref}")
    add("NFaithful", a["main_items"]["faithful"], "main_items.faithful")
    add("NTargets", a["main_items"]["targets"], "main_items.targets")
    add("NStwo", a["main_items"]["S2"], "main_items.S2")
    add("NSone", unit("rater", "targets_caught", "stratum S1")["n"], "grain.rater.targets_caught[stratum S1] n")
    add("NSthree", unit("rater", "targets_caught", "stratum S3")["n"], "grain.rater.targets_caught[stratum S3] n")
    add("BootB", a["B"], "B")
    pc = a["co_primary_catch_non_inferiority"]["primary"]
    add("LBrank", pc["lb_rank"], "co_primary.primary.lb_rank")
    add("Margin", r2(pc["margin"]), "co_primary.primary.margin")
    pw = a["headline"]["fixed_planning_powers"]
    add("PowCatch", pw["catch_planning_power"], "headline.fixed_planning_powers")
    add("PowFA", pw["fa_planning_power"], "headline.fixed_planning_powers")
    add("PowJoint", pw["joint_planning_power"], "headline.fixed_planning_powers")
    rd = a["headline"]["realised_draw_power"]
    add("PowRealised", one(r"power (0\.\d+)", rd), "headline.realised_draw_power (printed string)")
    add("PowRealisedSE", one(r"MC SE (0\.\d+)", rd), "headline.realised_draw_power (printed string)")
    ms = pc["measured_size"]
    add("SizeMeasured", one(r"measured size (0\.\d+)", ms), "co_primary.primary.measured_size (printed string)")
    add("SizeMeasuredSE", one(r"± (0\.\d+)", ms), "co_primary.primary.measured_size (printed string)")

    # ---- primary: false alarms (rater vs plain B1, exact McNemar)
    fa = a["primary_false_alarms"]["primary"]
    add("FAn", fa["n"], "primary_false_alarms.primary.n")
    add("FAm", fa["effective_n_spec_files"], "primary_false_alarms.primary.effective_n_spec_files")
    if (fa["fa_r"], fa["fa_b1"]) != (unit("rater", "faithful_false_alarms", "all")["k"],
                                     unit("b1", "faithful_false_alarms", "all")["k"]):
        raise SystemExit("numbers.py: the primary test's counts disagree with the grain table")
    add("FAb", fa["b"], "primary_false_alarms.primary.b")
    add("FAc", fa["c"], "primary_false_alarms.primary.c")
    add("FAp", pval(fa["p"]), "primary_false_alarms.primary.p")
    add("FApSci", psci(fa["p"]), "primary_false_alarms.primary.p (the same digits, for math mode)")
    add("FApExact", fa["p_exact"], "primary_false_alarms.primary.p_exact")
    add("FAalpha", r2(fa["alpha"]), "primary_false_alarms.primary.alpha")
    for mac, role in ROLES.items():
        u = unit(role, "faithful_false_alarms", "all")
        add(f"FA{cap(mac)}K", u["k"], f"grain.{role}.faithful_false_alarms[all] k")
        add(f"FA{cap(mac)}Lo", r3(u["cp95"][0]), f"grain.{role}.faithful_false_alarms[all] cp95")
        add(f"FA{cap(mac)}Hi", r3(u["cp95"][1]), f"grain.{role}.faithful_false_alarms[all] cp95")
    add("FARaterOneSided", r3(unit("rater", "faithful_false_alarms", "all")["no_event_one_sided_95"]),
        "grain.rater.faithful_false_alarms[all] no_event_one_sided_95")

    # ---- co-primary: catch non-inferiority on S2 under K2
    add("CatchN", pc["n"], "co_primary.primary.n")
    add("CatchM", pc["m"], "co_primary.primary.m")
    if (pc["c_r"], pc["c_b1"]) != (unit("rater", "targets_caught", "stratum S2")["k"],
                                   unit("b1", "targets_caught", "stratum S2")["k"]):
        raise SystemExit("numbers.py: the co-primary test's counts disagree with the grain table")
    add("CatchEst", r3(pc["estimate"]), "co_primary.primary.estimate")
    add("CatchLB", r3(pc["lb"]), "co_primary.primary.lb")
    add("CatchLBExact", pc["lb_exact"], "co_primary.primary.lb_exact")
    add("CatchUB", r3(pc["ub"]), "co_primary.primary.ub (the reverse direction, reported only)")
    for mac, role in ROLES.items():
        u = unit(role, "targets_caught", "stratum S2")
        add(f"Catch{cap(mac)}K", u["k"], f"grain.{role}.targets_caught[stratum S2] k")
        add(f"Catch{cap(mac)}Lo", r3(u["cp95"][0]), f"grain.{role}.targets_caught[stratum S2] cp95")
        add(f"Catch{cap(mac)}Hi", r3(u["cp95"][1]), f"grain.{role}.targets_caught[stratum S2] cp95")

    # ---- the section 16 headline's own fields that are not numbers above
    hf = a["headline"]["fields"]
    add("DiffK", one(r"^(\d+)/", hf["diffable_share"]), "headline.fields.diffable_share (printed string)")
    add("DiffN", one(r"/(\d+) ", hf["diffable_share"]), "headline.fields.diffable_share (printed string)")
    add("DiffPct", one(r"\((\d+)%\)", hf["diffable_share"]), "headline.fields.diffable_share (printed string)")

    # ---- sensitivity rows
    nn = a["primary_false_alarms"]["sensitivity_no_leading_neg"]
    add("NoNegN", nn["n"], "primary_false_alarms.sensitivity_no_leading_neg.n")
    add("NoNegM", nn["effective_n_spec_files"], "primary_false_alarms.sensitivity_no_leading_neg")
    add("NoNegRaterK", nn["fa_r"], "primary_false_alarms.sensitivity_no_leading_neg.fa_r")
    add("NoNegBOneK", nn["fa_b1"], "primary_false_alarms.sensitivity_no_leading_neg.fa_b1")
    add("NoNegp", psci(nn["p"]),"primary_false_alarms.sensitivity_no_leading_neg.p")
    add("NoNegpExact", nn["p_exact"], "primary_false_alarms.sensitivity_no_leading_neg.p_exact")
    pol = a["primary_false_alarms"]["sensitivity_by_polarity"]["leading_neg"]
    add("NegN", pol["b1"]["n"], "sensitivity_by_polarity.leading_neg.b1.n")
    add("NegM", pol["b1"]["effective_n_spec_files"], "sensitivity_by_polarity.leading_neg.b1")
    add("NegBOneK", pol["b1"]["k"], "sensitivity_by_polarity.leading_neg.b1.k")
    add("NegRaterK", pol["rater"]["k"], "sensitivity_by_polarity.leading_neg.rater.k")
    cb = a["primary_false_alarms"]["sensitivity_cluster_bootstrap_difference_rater_minus_b1"]
    add("FAbootMean", r3(cb["mean"]), "sensitivity_cluster_bootstrap_difference_rater_minus_b1.mean")
    add("FAbootLo", r3(cb["boot95"][0]), "sensitivity_cluster_bootstrap_difference_rater_minus_b1.boot95")
    add("FAbootHi", r3(cb["boot95"][1]), "sensitivity_cluster_bootstrap_difference_rater_minus_b1.boot95")
    add("FAbootUpper", r3(cb["one_sided_upper_95"]),
        "sensitivity_cluster_bootstrap_difference_rater_minus_b1.one_sided_upper_95")
    add("FAbootM", cb["m"], "sensitivity_cluster_bootstrap_difference_rater_minus_b1.m")
    cg = a["primary_false_alarms"]["crossed_unclear_guard"]["test"]
    add("FAguardRaterK", cg["fa_r"], "primary_false_alarms.crossed_unclear_guard.test.fa_r")
    add("FAguardBOneK", cg["fa_b1"], "primary_false_alarms.crossed_unclear_guard.test.fa_b1")
    add("FAguardp", psci(cg["p"]),"primary_false_alarms.crossed_unclear_guard.test.p")
    cu = a["primary_false_alarms"]["crossed_unclear_counts"]
    add("FARaterUnclear", cu["rater"]["unclear"], "primary_false_alarms.crossed_unclear_counts.rater.unclear")
    add("FABOneUnclear", cu["b1"]["unclear"], "primary_false_alarms.crossed_unclear_counts.b1.unclear")

    c = a["co_primary_catch_non_inferiority"]
    ld = c["sensitivity_location_dropped"]
    add("LocRaterK", ld["c_r"], "co_primary.sensitivity_location_dropped.c_r")
    add("LocBOneK", ld["c_b1"], "co_primary.sensitivity_location_dropped.c_b1")
    add("LocEst", r3(ld["estimate"]), "co_primary.sensitivity_location_dropped.estimate")
    add("LocLB", r3(ld["lb"]), "co_primary.sensitivity_location_dropped.lb")
    ct = c["sensitivity_cluster_t"]
    add("TLB", r3(ct["lb"]), "co_primary.sensitivity_cluster_t.lb")
    add("Tdf", ct["df"], "co_primary.sensitivity_cluster_t.df")
    add("TSize", one(r"size (0\.\d+)", ct["note"]), "co_primary.sensitivity_cluster_t.note (printed string)")
    add("TPow", one(r"planning power (0\.\d+)", ct["note"]), "co_primary.sensitivity_cluster_t.note (printed string)")
    tg = c["sensitivity_tango_per_plant"]
    add("TangoLB", r3(tg["lb"]), "co_primary.sensitivity_tango_per_plant.lb")
    add("TangoRaterOnly", tg["b_rater_only"], "co_primary.sensitivity_tango_per_plant.b_rater_only")
    add("TangoBOneOnly", tg["c_b1_only"], "co_primary.sensitivity_tango_per_plant.c_b1_only")
    gt = c["crossed_unclear_guard"]["test"]
    add("CatchGuardRaterK", gt["c_r"], "co_primary.crossed_unclear_guard.test.c_r")
    add("CatchGuardBOneK", gt["c_b1"], "co_primary.crossed_unclear_guard.test.c_b1")
    add("CatchGuardLB", r3(gt["lb"]), "co_primary.crossed_unclear_guard.test.lb")
    add("CatchBOneUnclear", c["crossed_unclear_counts"]["b1"]["unclear"],
        "co_primary.crossed_unclear_counts.b1.unclear")
    add("CatchRaterUnclear", c["crossed_unclear_counts"]["rater"]["unclear"],
        "co_primary.crossed_unclear_counts.rater.unclear")

    # ---- per-atom catch (descriptive): k, n, m and Clopper-Pearson 95% per role
    for a_mac, a_set in ATOMS.items():
        u0 = unit("rater", "targets_caught", a_set)
        add(f"Atom{a_mac}n", u0["n"], f"grain.rater.targets_caught[{a_set}] n")
        add(f"Atom{a_mac}m", u0["effective_n_spec_files"], f"grain.rater.targets_caught[{a_set}] effective n")
        for r_mac, role in ROLES.items():
            u = unit(role, "targets_caught", a_set)
            assert u["n"] == u0["n"] and u["effective_n_spec_files"] == u0["effective_n_spec_files"], (role, a_set)
            add(f"Atom{a_mac}{r_mac}K", u["k"], f"grain.{role}.targets_caught[{a_set}] k")
            if r_mac not in ATOM_CI_ROLES:
                continue
            add(f"Atom{a_mac}{r_mac}Lo", r3(u["cp95"][0]), f"grain.{role}.targets_caught[{a_set}] cp95")
            add(f"Atom{a_mac}{r_mac}Hi", r3(u["cp95"][1]), f"grain.{role}.targets_caught[{a_set}] cp95")
    add("AtomNRaterLocK", unit("rater", "targets_caught", "atom N", "location_dropped")["k"],
        "grain.rater.targets_caught[atom N] location_dropped k (verdict mismatch alone)")
    ab = g["rater"]["abstentions"]["all"]
    add("RaterAbstain", ab["unclear"] + ab["missing"], "grain.rater.abstentions.all: unclear + missing, every item")

    # ---- agreement between rater A and rater B (descriptive)
    ag = a["agreement"]
    for mac, set_ in (("All", "all"), ("Target", "target"), ("Faithful", "faithful")):
        fv = ag["sets"][set_]["flagged_vs_not"]
        add(f"Agree{mac}n", fv["n"], f"agreement.sets.{set_}.flagged_vs_not.n")
        add(f"Agree{mac}Raw", r3(fv["raw_agreement"]), f"agreement.sets.{set_}.flagged_vs_not.raw_agreement")
        add(f"Agree{mac}Pabak", r3(fv["pabak"]), f"agreement.sets.{set_}.flagged_vs_not.pabak")
        if fv["kappa"] is not None:
            add(f"Agree{mac}Kappa", r3(fv["kappa"]), f"agreement.sets.{set_}.flagged_vs_not.kappa")

    # ---- implication (sensitivity): v1 and v2. analysis.json gives the main run's classes; the denominators of
    # IMPLICATION.md (all targets, abstractable ones) are counted from the implication.json files it names.
    counts = {}
    for v, path in IMPLICATION.items():
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if sha != a[f"implication_{v}"]["file_sha256"]:
            raise SystemExit(f"numbers.py: {path} has sha256 {sha}, analysis.json records another")
        t = json.loads(path.read_text())["targets"]
        proved = [x for x in t if x["class"] == PROVED]
        counts[v] = (len(t), len(t) - sum(x["class"] == ABSTRACTION_FAILED for x in t), proved)
        main_proved = a[f"implication_{v}"]["main"]["class_counts"].get(PROVED, 0)
        if main_proved != sum(x["run"] == "main" for x in proved):
            raise SystemExit(f"numbers.py: implication {v}: proved count disagrees with analysis.json")
    if counts["v1"][0] != counts["v2"][0]:
        raise SystemExit("numbers.py: implication v1 and v2 have different target counts")
    add("ImpAll", counts["v1"][0], "implication/implication.json: len(targets) (sha checked against analysis.json)")
    add("ImpVoneAbs", counts["v1"][1], "implication.json v1: targets minus 'abstraction failed'")
    add("ImpVoneProved", len(counts["v1"][2]), "implication.json v1: 'match-rule-ambiguous: proved'")
    add("ImpVtwoAbs", counts["v2"][1], "implication/v2/implication.json: targets minus 'abstraction failed'")
    add("ImpVtwoProved", len(counts["v2"][2]), "implication/v2/implication.json: 'match-rule-ambiguous: proved'")
    # Why the denominators differ (Section 6): the abstraction failures by side. A reference with no scheme site fails
    # in both versions; v1's plant-side failures (an untyped site binder) are the ones v2's P4 step (Amendment 5)
    # removes. The text says exactly this, so check it.
    def failed(v):
        t = json.loads(IMPLICATION[v].read_text())["targets"]
        return [x for x in t if x["class"] == ABSTRACTION_FAILED]
    no_site = "the reference has no scheme site"
    side = {v: (sum(x["reason"].startswith(no_site) for x in failed(v)),
                sum(x["reason"].startswith("plant: the vec5 site binds") for x in failed(v))) for v in IMPLICATION}
    if (side["v1"][0] + side["v1"][1] != len(failed("v1")) or side["v2"] != (side["v1"][0], 0)
            or len(failed("v2")) != side["v1"][0]):
        raise SystemExit("numbers.py: the abstraction failures are not 'reference: no scheme site' (v1 and v2) plus "
                         "'plant: site binder' (v1 only), as the text says")
    add("ImpNoSite", side["v1"][0], "implication.json v1 and v2: 'abstraction failed', reason 'the reference has no "
        "scheme site'")
    add("ImpVoneBinder", side["v1"][1], "implication.json v1: 'abstraction failed', reason 'plant: the vec5 site "
        "binds ..., not 1 binder(s) of type ...'")
    v2p = counts["v2"][2]
    if not v2p or any(x["atom"] != "Q-b" or x["stratum"] == "S2" for x in v2p):
        raise SystemExit("numbers.py: the text says every v2 proved target is Q-b and outside S2; it is not so")

    # ---- frozen files: full sha256 of B0 and the scorer as committed; the scorer's freezing commit (constants above)
    add("BZeroSha", hashlib.sha256(B0_PY.read_bytes()).hexdigest(), "sha256 of b0/b0.py")
    add("ScorerSha", hashlib.sha256(SCORER.read_bytes()).hexdigest(), "sha256 of scoring/score_items.py")
    add("ScorerCommit", SCORER_COMMIT, "last commit changing scoring/score_items.py (checked by the test)")
    add("FirstOutputCommit", FIRST_MAIN_OUTPUT_COMMIT, "first commit adding main-run outputs (checked by the test)")

    # ---- B1 brief sha256s: every B1 clean-room manifest (main and pilot) against the committed briefs
    found = {"main": 0, "pilot": 0}
    for stage in found:
        for mode, brief in B1_BRIEFS.items():
            sha = hashlib.sha256(brief.read_bytes()).hexdigest()
            for m in sorted((STUDY / stage).glob(f"*/{mode}/*.clean.json")):
                if json.loads(m.read_text())["brief_sha256"] != sha:
                    raise SystemExit(f"numbers.py: {m} records a brief sha256 other than {brief.name}'s")
                found[stage] += 1
    add("BOneManifests", found["main"] + found["pilot"], "B1 manifests (main + pilot) whose brief_sha256 was checked")
    add("BOneManifestsMain", found["main"], "B1 manifests under main/ (one per B1 run; each was rerun)")
    add("BOneManifestsPilot", found["pilot"], "B1 manifests under pilot/")

    # ---- the faithful split, from the committed key: Lean-proved rewrites (a family F1-F6) and unmutated texts
    key = json.loads(KEY.read_text())
    main_items = [i for i in key["items"] if i["run"] == "main"]
    faithful = [i for i in main_items if i["kind"] == "faithful"]
    n_u = sum(i["family"] == "unmutated" for i in faithful)
    n_r = sum(re.fullmatch(r"F[1-6]", i["family"] or "") is not None for i in faithful)
    if n_u + n_r != len(faithful) or len(faithful) != a["main_items"]["faithful"]:
        raise SystemExit("numbers.py: key.json's faithful items are not all rewrites or unmutated texts")
    add("NFaithR", n_r, "key/key.json: main faithful items with a rewrite family F1-F6 (Lean-proved rewrites)")
    add("NFaithU", n_u, "key/key.json: main faithful items with family 'unmutated' (base texts as written)")

    # ---- amendments after signing, and arm S's scored units
    add("NAmendments", len(re.findall(r"^### Amendment \d+ \(", PREREG.read_text(), re.M)),
        "PREREG.md: '### Amendment <n> (' headings")
    add("ArmSScored", one(r"(\d+) scored of \d+ staged", ARM_S.read_text()),
        "fresh-writer/runs/pilot2/GO-NO-GO.md: '<n> scored of <m> staged'")

    # ---- worked example (Section 2) and the negation table (Section 5): real items, their texts from the key and
    # the base statements, their verdicts from the scored outputs. The texts are checked against each other here.
    bases = {b["id"]: b["statement"] for b in json.loads(BASES.read_text())}
    by_id = {(i["bundle"], i["item_id"]): i for i in main_items}
    scored = {}

    def verdict(role, item, located=True):
        f = (role, item["bundle"])
        if f not in scored:
            rows = json.loads((STUDY / "main" / "scored" / role / f"{item['bundle']}.json").read_text())["items"]
            scored[f] = {r["item_id"]: r for r in rows}
        r = scored[f][item["item_id"]]
        if item["kind"] == "target" and located and r["verdict"] == "mismatch":
            return r["verdict"] + (", located" if r["located"] else ", not located")
        return r["verdict"]

    ex = {name: by_id[ids] for name, ids in EXAMPLE.items()}
    ref = bases[ex["Plant"]["base"]]
    if any(i["base"] != ex["Plant"]["base"] for i in ex.values()) or ex["Unmut"]["statement"] != ref:
        raise SystemExit("numbers.py: the worked example's items do not share one base, or U is not the base text")
    if (ex["Plant"]["atom"] not in ("O", "C") or ex["Plant"]["stratum"] != "S2" or ex["Plant"]["truth"] != "TRUE"
            or ex["Rewrite"]["family"] == "unmutated"):
        raise SystemExit("numbers.py: the worked example's plant is not a TRUE S2 O/C plant, or R is not a rewrite")
    reference = json.loads(REFERENCES.read_text())["references"][ex["Plant"]["unit_key"]]
    add("ExReference", lean_tex(reference["statement"]),
        "fresh-writer/harness/data/references.json: the example's unit_key, statement")
    add("ExBase", lean_tex(ref), f"faithful/run/bases.json: base {ex['Plant']['base']}")
    add("ExPlant", lean_tex(ex["Plant"]["statement"], planted(ref, ex["Plant"])),
        f"key.json: {' '.join(EXAMPLE['Plant'])}, planted term highlighted")
    add("ExRewrite", lean_tex(ex["Rewrite"]["statement"]), f"key.json: {' '.join(EXAMPLE['Rewrite'])}")
    add("ExRewriteFamily", ex["Rewrite"]["family"], f"key.json: {' '.join(EXAMPLE['Rewrite'])} family")
    add("ExSpec", tex_escape(Path(ex["Plant"]["spec_file"]).name), "key.json: the example's spec_file")
    add("ExClaim", tex_escape(ex["Plant"]["claim"]), "key.json: the example's claim kind")
    for name, item in ex.items():
        for r_mac, role in EX_ROLES.items():
            add(f"Ex{name}{r_mac}", verdict(role, item), f"main/scored/{role}/{item['bundle']}.json {item['item_id']}")

    nx = {name: by_id[ids] for name, ids in NEGATION.items()}
    nbase = bases[nx["Plant"]["base"]]
    if (nx["Base"]["base"] != nx["Plant"]["base"] or nx["Base"]["statement"] != nbase
            or nbase != f"¬ ({nx['Plant']['statement']})" or nx["Plant"]["atom"] != "N"):
        raise SystemExit("numbers.py: the negation example is not a base and its drop-negation N plant")
    add("NxBase", lean_tex(nbase), f"key.json: {' '.join(NEGATION['Base'])} (the base text, unmutated)")
    add("NxPlant", lean_tex(nx["Plant"]["statement"]), f"key.json: {' '.join(NEGATION['Plant'])}")
    for name, item in nx.items():
        for r_mac, role in EX_ROLES.items():
            add(f"Nx{name}{r_mac}", verdict(role, item, located=False),
                f"main/scored/{role}/{item['bundle']}.json {item['item_id']}")
    qb = by_id[QB_EXAMPLE]
    if qb["atom"] != "Q-b":
        raise SystemExit("numbers.py: the Q-b example is not a Q-b plant")
    for r_mac, role in EX_ROLES.items():
        add(f"Qbx{r_mac}", verdict(role, qb, located=False), f"main/scored/{role}/{qb['bundle']}.json {qb['item_id']}")
    return out


# Lean text to TeX for \texttt: the symbols the example statements use, as math; anything else unknown is refused.
LEAN_SYMBOLS = {"∀": "$\\forall$", "∃": "$\\exists$", "¬": "$\\neg$", "≤": "$\\le$", "≥": "$\\ge$", "→": "$\\to$",
                "ℝ": "$\\mathbb{R}$", "ν": "$\\nu$", "λ": "$\\lambda$"}
TEX_SPECIAL = {"\\": "\\textbackslash{}", "{": "\\{", "}": "\\}", "_": "\\_", "#": "\\#", "%": "\\%", "&": "\\&",
               "^": "\\^{}", "~": "\\~{}", "$": "\\$"}


def tex_escape(s: str) -> str:
    out = []
    for ch in s:
        if ch in LEAN_SYMBOLS:
            out.append(LEAN_SYMBOLS[ch])
        elif ch in TEX_SPECIAL:
            out.append(TEX_SPECIAL[ch])
        elif ord(ch) < 128:
            out.append(ch)
        else:
            raise SystemExit(f"numbers.py: no TeX form for {ch!r}")
    return "".join(out)


def planted(ref: str, item: dict) -> tuple[int, int]:
    """The span of the item's statement that differs from its base's text; it must be the planted term."""
    s = item["statement"]
    i = 0
    while i < min(len(s), len(ref)) and s[i] == ref[i]:
        i += 1
    j = 0
    while j < min(len(s), len(ref)) - i and s[-1 - j] == ref[-1 - j]:
        j += 1
    if s[i:len(s) - j] != item["planted_term"]:
        raise SystemExit(f"numbers.py: {item['item_id']}: the changed span is not the planted term")
    return i, len(s) - j


def lean_tex(s: str, span: tuple[int, int] | None = None) -> str:
    if span is None:
        return tex_escape(s)
    i, j = span
    return tex_escape(s[:i]) + "\\planted{" + tex_escape(s[i:j]) + "}" + tex_escape(s[j:])


def render() -> str:
    lines = ["% Generated by papers/seeded-referee/numbers.py from research/next-paper/seeded-referee/main/"
             "analysis.json; do not edit.",
             "% Rounding: see numbers.py's docstring. Each line ends with the field it comes from."]
    for name, value, src in numbers():
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}% {src}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    text = render()
    if "--check" in argv:
        if OUT.read_text() != text:
            print("numbers.tex is stale: run uv run python papers/seeded-referee/numbers.py", file=sys.stderr)
            return 1
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({text.count(chr(10)) - 2} macros)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
