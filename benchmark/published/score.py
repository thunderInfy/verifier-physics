"""Published claims, stage 2: score the one preregistered run of each stage.

Pure: reads the frozen claims files (claims.json, claims_1b_FV.json, claims_1b_SSP.json), the candidate files and the
raw checker outputs under run/ (one per preregistered command: PREREG.md section 5, ADDENDUM_1B_FV.md section 6,
ADDENDUM_1B_SSP.md section 9), and writes run/results.json and run/RESULTS.md. It runs no checker and edits no frozen
file. Each reading is mapped to the verdict of its kind in its spec's report from the run of its own stage.

    uv run python benchmark/published/score.py           # write run/results.json, run/RESULTS.md
    uv run python benchmark/published/score.py --tex     # also write papers/workshop-exact-checker/published_numbers.tex
    uv run python benchmark/published/score.py --check   # exit 1 if any of the three written files differs

What is ours and written after the run (and labelled so in RESULTS.md): INTENDED (our transcription of each claim's
frozen `intended` text into reading ids), TRIVIAL (which kinds are identities with no inequality) and NOTES (the
classification of each mismatch). Everything else is read from the frozen files and the raw outputs.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RUN = HERE / "run"
TEX = ROOT / "papers" / "workshop-exact-checker" / "published_numbers.tex"

START_COMMIT = "43ce83c78446959a16076234b19b12ce5ca9b9b6"   # main, where stage 2 started (RUN.md)
CHECKER_TREE = "7d0ca010d00995b7cae51bd5c0b604b3b289248a"   # git rev-parse <start>:physverify (RUN.md)

DECIDED = ("VERIFIED", "REFUTED")
VERDICTS = ("VERIFIED", "REFUTED", "UNKNOWN", "MALFORMED")


def _stage1_order(claims):
    return sorted("specs/" + p.name for p in (HERE / "specs").glob("*.json"))


def _fv_order(claims):
    return sorted({r["spec"] for c in claims for r in c["readings"]})


def _ssp_order(claims):
    return sorted("specs/1b_ssp/" + p.name for p in (HERE / "specs" / "1b_ssp").glob("*.json")) + [
        "specs/gs98-rk32-coefficient.json", "specs/gs98-rk33-coefficient.json", "specs/gs98-rk32-class.json",
        "specs/gs98-rk33-class.json"]


# key, title, claims file, raw output, candidates file, the spec order of the preregistered command line,
# the candidate-file headings that open each source's rows (prefix -> source id; None closes the source part)
STAGES = [
    ("stage1", "Stage 1", "claims.json", "stage1.stdout", "CANDIDATES.md", _stage1_order,
     [("## 1. Mishra", "MFA"), ("## 2. Gottlieb and Shu", "GS98"), ("## 3. Tadmor", "T84"), ("## Read but", None)]),
    ("stage1b_fv", "Stage 1b, share FV", "claims_1b_FV.json", "stage1b_fv.stdout", "CANDIDATES_1B_FV.md", _fv_order,
     [("## LeVeque 1992", "LV92"), ("## LeVeque 2002", "LV02"), ("## Toro 2009", "TORO09"),
      ("## Hesthaven 2018", "HES18")]),
    ("stage1b_ssp", "Stage 1b, share SSP", "claims_1b_SSP.json", "stage1b_ssp.stdout", "CANDIDATES_1B_SSP.md",
     _ssp_order, [("### GKS11", "GKS11"), ("### GKS09", "GKS09"), ("### GST01", "GST01"), ("### KGM11", "KGM11"),
                  ("## 2. Sources", None)]),
]
# sources reported per stage, in order (FV: GR21 had no section; SSP: HNW87, AM225 had none, GKS09 and KGM11 only
# duplicates)
SOURCES = {"stage1": ["MFA", "GS98", "T84"], "stage1b_fv": ["LV92", "LV02", "TORO09", "HES18", "GR21"],
           "stage1b_ssp": ["GKS11", "GKS09", "GST01", "KGM11", "HNW87", "AM225"]}

# Kinds whose check is an identity with no inequality: reported apart from the substantive readings.
TRIVIAL = {
    "consistent": "F(u, u) = f(u), a polynomial identity",
    "conservative": "the update telescopes, an identity",
    "conservation_class": "every flux-form update telescopes, an identity",
}

# Our transcription of each claim's frozen `intended` field (claims*.json) into reading ids (suffix after the claim
# id). None: the field names no reading as intended (GKS-10). Written after the run; the field itself is frozen.
INTENDED = {
    "MFA-01": ["R2"], "MFA-02": ["R1"], "MFA-03": ["R1"], "MFA-04": ["R1"],
    "MFA-05": ["central", "one-sided", "roe", "lax-friedrichs", "rusanov", "engquist-osher", "godunov"],
    "MFA-06": ["c1", "c2", "c3"], "MFA-07": ["c1", "c2", "c3"],
    "MFA-08": ["central", "one-sided", "roe", "lax-friedrichs", "rusanov", "engquist-osher", "godunov"],
    "MFA-09": ["R1"], "MFA-10": ["R1"], "MFA-11": ["R1"], "MFA-12": ["R1"], "MFA-13": ["central", "one-sided", "roe"],
    "GS-01": ["R1"], "GS-02": ["R1"], "GS-03": ["R1"], "GS-04": ["R1"], "GS-05": ["R2"], "GS-06": ["R2"],
    "T84-01": ["R1"], "T84-02": ["R1"], "T84-03": ["R1"],
    "LV92-01": ["c1", "c2"], "LV92-05": ["R1"], "LV92-06": ["R1"], "LV92-08": ["R1"], "LV92-10": ["R1"],
    "LV02-01": ["R1", "R2"], "LV02-03": ["R1"], "LV02-05": ["c1", "c2"], "LV02-08": ["R1"], "LV02-15": ["c1", "c2"],
    "TORO-01": ["R1"], "TORO-07": ["R1", "R2"], "TORO-09": ["R1"], "TORO-12": ["R1"], "TORO-17": ["R1"],
    "HES-01": ["R1"], "HES-04": ["c1", "c2"], "HES-16": ["R1"], "HES-19": ["R1"], "HES-23": ["R1"],
    "GKS-01": ["R1"], "GKS-02": ["R1"], "GKS-03": ["R1"], "GKS-04": ["c1", "c2"], "GKS-05": ["R1"],
    "GKS-06": ["ssprk22", "ssprk33"], "GKS-07": ["T2.lo", "T2.hi", "T2.cmp"], "GKS-08": ["R1"],
    "GKS-09": ["lo", "hi", "cmp"], "GKS-10": None, "GKS-11": ["R1"], "GKS-12": ["R1"], "GKS-13": ["R1"],
    "GKS-14": ["A-exists", "b-exists"], "GKS-15": ["exists"], "GKS-16": ["lo", "hi"], "GKS-17": ["m3", "m10"],
    "GKS-18": ["R1"], "GKS-19": ["R1"], "GKS-20": ["n3", "n4"], "GST-01": ["lo", "hi"], "GST-02": ["R1"],
}

# Post-run classification of every mismatch (PREREG.md 4.3: the source is wrong / our reading is wrong / the checker
# is wrong / undecided, or, for the SSP share, the convention class ADDENDUM_1B_SSP.md section 6 names), with the
# section that predicted or argued it. Neither 8cb0129a nor 5b56ae03 produced a MALFORMED in any run (there is none),
# so neither caused a verdict below. A reading id missing here fails the build.
NOTES = {
    "MFA-05.godunov": (
        "undecided (a checker incompleteness, not a fault): consistency of the Godunov flux (4.16) for Burgers leaves "
        "the residual 1/2*sqrt(1/4*u^4) - 1/4*u^2, which is 0 for every real u (sqrt(u^4/4) = u^2/2) but which the "
        "normaliser does not reduce; PREREG.md 4.2 listed Godunov's nested max/min of squares as an UNKNOWN risk "
        "(for monotonicity; the monotonicity readings of the same flux were decided). Not caused by 8cb0129a or "
        "5b56ae03 (no MALFORMED). The spec is the frozen transcription of (4.16); we see nothing wrong in it."),
    "MFA-10.R1": (
        "PREREG.md 4.3 class 'the source is wrong' (the sentence as written, for every differentiable f under "
        "(4.10), is false for the Burgers instance), predicted in PREREG.md 4.1: the witness was recomputed in exact "
        "arithmetic with our own transcription of (4.32) (hand_checks in results.json): the Rusanov update H for "
        "Burgers decreases in u0 at a state with lam*max|u| <= 1/2. PREREG.md 4.1's account: 'the proof follows as "
        "above' copies the Lax-Friedrichs computation, where the viscosity coefficient is constant; in (4.32) it is "
        "the local speed, whose derivative enters dF/da. The intended reading is R1. We did not re-read the source "
        "after the run. Not caused by 8cb0129a or 5b56ae03."),
    "MFA-10.R2": (
        "as R1 with the footnote's CFL bound 1 (PREREG.md 4.1); witness recomputed by hand (hand_checks). R2 is not "
        "the intended reading; it is the bound the workshop paper attributes to the scheme."),
    "GKS-02.R2": (
        "our reading drops a condition the source states, predicted in ADDENDUM_1B_SSP.md section 6: GKS09 lists "
        "alpha, beta >= 0 as Theorem 1.1's hypotheses and states the row sums in the sentence before it; without "
        "them the class contains alpha = beta = 0, which maps u = 1 to 0 under F = 0 (the checker's counterexample). "
        "The intended reading R1 (row sums included) is VERIFIED. Not an error of the source."),
    "GKS-07.T1.lo": (
        "the formula as printed is a different method, predicted in ADDENDUM_1B_SSP.md section 6 (and section 7: "
        "the printed last term on F(u^(1)) satisfies only the first order condition): checker C ~ 0.973 < 2.625. "
        "The intended reading T2 (last term on F(u^(4))) is VERIFIED in all three conjuncts. A misprint in the "
        "displayed formula, read literally; the source's C_eff ~ 0.53 is about T2."),
    "GKS-07.T1.cmp": "as GKS-07.T1.lo: C ~ 0.973 is not > 5/3 (ADDENDUM_1B_SSP.md section 6).",
    "GKS-10.R1": (
        "the literal word, predicted in ADDENDUM_1B_SSP.md section 6: 'twice as large a value of C_eff' read as at "
        "least twice needs C(SSPRK(10,4)) >= 6.032; the checker's C = 6 exactly (6/10 = 0.6 against 2 x 0.302 = "
        "0.604 by the book's own numbers). The sentence means 'about twice'; no tolerance is stated, so neither "
        "reading is the intended one. Not an error of the source."),
    "GKS-13.R1": (
        "a difference of conventions, predicted in ADDENDUM_1B_SSP.md section 6: the book gives the reducible "
        "method (3.5) the C of the forward Euler method it reduces to (its definition is for irreducible methods); "
        "the checker computes the tableau's radius of absolute monotonicity, C = 0 (binding entry P_10: the first "
        "stage is a backward step). R2 (forward Euler itself) is VERIFIED. Not an error of either side."),
    "GKS-16.lo": (
        "PREREG.md 4.3 class 'the source is wrong' for this table entry, predicted in ADDENDUM_1B_SSP.md section 6: "
        "Table 6.1 gives C_eff = 0.377 for the 5-stage SSPRK(5,4); the checker's C ~ 1.5082 (an exact enclosure), so "
        "C/5 ~ 0.3016 and C/4 ~ 0.3770: the entry equals C divided by 4, not by the 5 stages (the same book's p. 23 "
        "gives C = 1.508 and C_eff = 0.302, and GKS09 Table 3.3 prints 0.30, ADDENDUM_1B_SSP.md section 6). hi "
        "(C < 1.8875) is VERIFIED; the book's text on p. 23 (GKS-09) agrees with the checker."),
    "GKS-09.printed": (
        "undecided, and a wrong guess about the checker's word, not about mathematics: we predicted MALFORMED for "
        "the method as printed (last row of alpha sums to 1 + 1e-15); the checker says UNKNOWN ('row 5 of alpha "
        "sums to 1000000000000001/1000000000000000, not 1 (the form needs consistency)'). ADDENDUM_1B_SSP.md 6.1 "
        "allowed for this ('the checker might call it UNKNOWN or ill-posed; either way it is undecided'). 8cb0129a "
        "(ill-posed input -> MALFORMED) does not cover this case: the ssp_coefficient check reports the row-sum "
        "violation as UNKNOWN. Whether it should say MALFORMED is a question for the checker, not a result here."),
}

_BIG = re.compile(r"(?<![\w.])(-?\d+)/(\d+)(?![\w.])")


def _short(text: str, limit: int = 260) -> str:
    """Long exact fractions as ~decimals (6 significant digits), the line cut at `limit` characters."""
    def dec(m):
        p, q = int(m.group(1)), int(m.group(2))
        return m.group(0) if len(m.group(1)) <= 20 else f"~{p / q:.6g}"
    s = _BIG.sub(dec, " ".join(str(text).split()))
    return s if len(s) <= limit else s[:limit - 3] + "..."


def stream(path: Path) -> list[dict]:
    """The concatenated indent-1 JSON objects `python -m physverify.schemes --json` prints, in order."""
    s, dec, i, out = path.read_text(), json.JSONDecoder(), 0, []
    while True:
        while i < len(s) and s[i].isspace():
            i += 1
        if i >= len(s):
            return out
        obj, i = dec.raw_decode(s, i)
        out.append(obj)


def reports(key, claims, order, raw) -> dict:
    """spec path (relative to this directory) -> report, by the order of the command line; names must match."""
    paths, reps = order(claims), stream(RUN / raw)
    assert len(paths) == len(reps), (key, len(paths), len(reps))
    out = {}
    for p, r in zip(paths, reps):
        assert json.loads((HERE / p).read_text())["name"] == r["scheme"], (key, p, r["scheme"])
        out[p] = r
    return out


def evidence(report: dict, verdict: dict) -> str:
    by = {c["check"]: c for c in report["checks"]}
    if verdict["decided_by"]:
        c = by[verdict["decided_by"][0]]
        return _short(f"{c['check']}: {c['detail']}")
    rows = [f"{e['check']}: {by[e['check']]['detail']}" for e in verdict["evidence"] if e["check"] in by]
    return _short("; ".join(rows) or verdict["detail"] or "no check bearing on this claim was run")


def candidates(path: Path, heads) -> dict:
    """source -> Counter of candidate-row verdicts (verbatim), from the row tables under each source's headings."""
    out, src = {}, None
    for line in path.read_text().splitlines():
        if line.startswith("#"):
            for prefix, s in heads:
                if line.startswith(prefix):
                    src = s
                    break
            continue
        if src is None or not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if len(cells) < 5 or not re.fullmatch(r"\d+[a-z]?", cells[0]):     # row numbers: 6, 6a, 6b
            continue
        # # | page | sentence | verdict | reason; a quoted norm ||u|| splits the sentence cell, never the last two
        out.setdefault(src, Counter())[cells[-2]] += 1
    return out


def cand_class(v: str) -> str:
    if v in ("IN", "IN, run set"):
        return "IN, run set"
    if v.startswith("IN, not in run set"):
        return "IN, not in run set (out of scope of this run)"
    if v.startswith("IN"):
        return "IN, merged or duplicate"
    if v.startswith("OUT (a)"):
        return "OUT (a)"
    if v.startswith("OUT (b)"):
        return "OUT (b)"
    if v == "none":
        return "none (asserts nothing; not counted)"
    return "other: " + v


def score() -> dict:
    readings, claims_out, cands, runs = [], [], {}, {}
    for key, title, cfile, raw, cand, order, heads in STAGES:
        data = json.loads((HERE / cfile).read_text())
        reps = reports(key, data["claims"], order, raw)
        runs[key] = reps
        cands[key] = {s: dict(sorted(c.items())) for s, c in candidates(HERE / cand, heads).items()}
        for c in data["claims"]:
            rows = []
            for r in c["readings"]:
                rep = reps[r["spec"]]
                v = [x for x in rep["claims"] if x["claim"] == r["kind"]]
                assert len(v) == 1, (r["id"], r["kind"], [x["claim"] for x in rep["claims"]])
                v = v[0]
                word = v["verdict"]
                src = ("yes" if word == r["source_verdict"] else "no") if word in DECIDED else "undecided"
                row = {"stage": key, "claim": c["id"], "reading": r["id"], "source": c["source"],
                       "page": c["page"], "role": r["role"], "kind": r["kind"], "spec": r["spec"],
                       "polarity": c["polarity"], "trivial": r["kind"] in TRIVIAL,
                       "predicted": r["predicted"], "source_agrees_if": r["source_verdict"],
                       "verdict": word, "label": v["guarantee"], "decided_by": v["decided_by"],
                       "evidence": evidence(rep, v), "agrees_with_prediction": "yes" if word == r["predicted"] else "no",
                       "agrees_with_source": src}
                rows.append(row)
            readings += rows
            suffix = {row["reading"].split(".", 1)[1]: row for row in rows}
            intended = INTENDED[c["id"]]
            if intended is None:
                agree, ids = "no intended reading", []
            else:
                assert set(intended) <= set(suffix), (c["id"], intended)
                ids = [f"{c['id']}.{s}" for s in intended]
                vals = [suffix[s]["agrees_with_source"] for s in intended]
                agree = "no" if "no" in vals else "undecided" if "undecided" in vals else "yes"
            claims_out.append({"stage": key, "claim": c["id"], "source": c["source"], "page": c["page"],
                               "polarity": c["polarity"], "intended_text": c["intended"], "intended": ids,
                               "intended_roles": sorted({suffix[s]["role"] for s in (intended or [])}),
                               "intended_agrees_with_source": agree,
                               "duplicates": c.get("duplicates") or []})
    assert set(INTENDED) == {c["claim"] for c in claims_out}
    mism = [r for r in readings if r["agrees_with_prediction"] == "no" or r["agrees_with_source"] == "no"]
    assert set(NOTES) == {r["reading"] for r in mism}, sorted(set(NOTES) ^ {r["reading"] for r in mism})
    mismatches = [{"reading": r["reading"], "stage": r["stage"], "kind": r["kind"], "spec": r["spec"],
                   "predicted": r["predicted"], "source_agrees_if": r["source_agrees_if"], "verdict": r["verdict"],
                   "label": r["label"],
                   "type": ", ".join(t for t, b in (("prediction", r["agrees_with_prediction"] == "no"),
                                                    ("source", r["agrees_with_source"] == "no")) if b),
                   "evidence": r["evidence"], "note": NOTES[r["reading"]]} for r in mism]
    hand = hand_checks(runs["stage1"])
    return {"start_commit": START_COMMIT, "checker_tree": CHECKER_TREE, "trivial_kinds": TRIVIAL,
            "readings": readings, "claims": claims_out, "candidates": cands, "cross_stage": cross_stage(runs),
            "mismatches": mismatches, "hand_checks": hand, "figures": figures(runs, hand),
            "counts": counts(readings, claims_out)}


def cross_stage(runs) -> list[dict]:
    """Stage-1 specs that a stage-1b command ran again: verdict words and whole reports compared byte for byte."""
    out = []
    for key in ("stage1b_fv", "stage1b_ssp"):
        for p, rep in runs[key].items():
            if p.count("/") == 1:          # specs/<name>.json: a stage-1 spec
                a = runs["stage1"][p]
                va = [(x["claim"], x["verdict"], x["guarantee"]) for x in a["claims"]]
                vb = [(x["claim"], x["verdict"], x["guarantee"]) for x in rep["claims"]]
                out.append({"spec": p, "in": key, "verdicts": [list(v) for v in vb],
                            "same_verdicts": json.dumps(va) == json.dumps(vb),
                            "same_report": json.dumps(a, sort_keys=True) == json.dumps(rep, sort_keys=True)})
    return out


def _rusanov_H(um1, u0, up1, lam):
    """Our own transcription of (4.32) for Burgers, f = u^2/2, in exact arithmetic (no physverify)."""
    F = lambda a, b: (a * a + b * b) / 4 - max(abs(a), abs(b)) * (b - a) / 2
    return u0 - lam * (F(u0, up1) - F(um1, u0))


def hand_checks(stage1) -> list[dict]:
    """Recompute the MFA-10 monotonicity witnesses independently (PREREG.md 4.1: 'the witness must be checked by
    hand before it is reported')."""
    out = []
    pat = re.compile(r"H decreases from (\S+) to (\S+) when u0 increases by (\S+) at lam = (\S+), state \[(.*?)\]")
    for spec, cfl in (("specs/mfa-rusanov-burgers-monotone-1_2.json", Fraction(1, 2)),
                      ("specs/mfa-rusanov-burgers-monotone-1.json", Fraction(1))):
        c = next(c for c in stage1[spec]["checks"] if c["check"] == "monotonicity")
        h0, h1, du, lam, state = pat.search(c["detail"]).groups()
        um1, u0, up1 = (Fraction(x.strip(" '")) for x in state.split(","))
        lam, du = Fraction(lam), Fraction(du)
        a, b = _rusanov_H(um1, u0, up1, lam), _rusanov_H(um1, u0 + du, up1, lam)
        states = (um1, u0, up1, u0 + du)
        out.append({"spec": spec, "state": [str(x) for x in (um1, u0, up1)], "lam": str(lam), "du": str(du),
                    "H_before": str(a), "H_after": str(b), "matches_checker": (str(a), str(b)) == (h0, h1),
                    "decreases": b < a, "cfl": str(cfl),
                    "within_cfl": all(lam * abs(x) <= cfl for x in states)})
        assert out[-1]["matches_checker"] and out[-1]["decreases"] and out[-1]["within_cfl"], out[-1]
    return out


def _ssp_C(report) -> Fraction:
    """The lower end of the checker's C for an ssp_coefficient spec ('C = x' or 'C = in [a, b)')."""
    c = next(c for c in report["checks"] if c["check"] == "ssp_coefficient")
    return Fraction(re.search(r"C = (?:in \[)?([0-9/]+)", c["detail"]).group(1))


def figures(runs, hand) -> dict:
    """The few evidence numbers the paper's slot text prints, read from the raw outputs (rounded for print)."""
    ssp = runs["stage1b_ssp"]
    c54 = _ssp_C(ssp["specs/1b_ssp/gks11-ssprk54-ge-1_8825.json"])
    w = hand[0]
    return {"RusState": ", ".join(f"{float(Fraction(x)):g}" for x in w["state"]), "RusLam": w["lam"],
            "RusCfl": w["cfl"], "RusDu": f"{float(Fraction(w['du'])):g}",
            "RusHBefore": f"{float(Fraction(w['H_before'])):.6g}", "RusHAfter": f"{float(Fraction(w['H_after'])):.6g}",
            "SSPfourC": f"{float(c54):.4f}", "SSPfourCfive": f"{float(c54 / 5):.3f}",
            "SSPfourCfour": f"{float(c54 / 4):.3f}",
            "SSPfiveThreeC": f"{float(_ssp_C(ssp['specs/1b_ssp/gks11-ssprk53-t1-ge-2_625.json'])):.3f}",
            "SSPtenC": str(_ssp_C(ssp["specs/1b_ssp/gks11-ssprk104-ge-6_032.json"])),
            "RedC": str(_ssp_C(ssp["specs/1b_ssp/gks11-ex32-eq-1.json"]))}


def _tally(rows) -> dict:
    v = Counter(r["verdict"] for r in rows)
    return {"n": len(rows), **{w: v.get(w, 0) for w in VERDICTS},
            "other": sum(n for w, n in v.items() if w not in VERDICTS),
            "pred_yes": sum(r["agrees_with_prediction"] == "yes" for r in rows),
            "pred_no": sum(r["agrees_with_prediction"] == "no" for r in rows),
            "src_yes": sum(r["agrees_with_source"] == "yes" for r in rows),
            "src_no": sum(r["agrees_with_source"] == "no" for r in rows),
            "src_undecided": sum(r["agrees_with_source"] == "undecided" for r in rows)}


def counts(readings, claims) -> dict:
    out = {}
    for key, *_ in STAGES:
        rs = [r for r in readings if r["stage"] == key]
        cs = [c for c in claims if c["stage"] == key]
        st = {"readings": _tally(rs), "substantive": _tally([r for r in rs if not r["trivial"]]),
              "trivial": _tally([r for r in rs if r["trivial"]]), "by_source": {}, "claims": {}}
        for role in ("alternative", "conjunct", "instance"):
            st["substantive_" + role] = _tally([r for r in rs if not r["trivial"] and r["role"] == role])
        for src in SOURCES[key]:
            sr = [r for r in rs if r["source"] == src]
            st["by_source"][src] = {
                f"{'trivial' if t else 'substantive'} {role}": _tally(g)
                for t in (False, True) for role in ("alternative", "conjunct", "instance")
                if (g := [r for r in sr if r["trivial"] == t and r["role"] == role])}
        for src in SOURCES[key] + ["all"]:
            sc = [c for c in cs if src == "all" or c["source"] == src]
            a = Counter(c["intended_agrees_with_source"] for c in sc)
            st["claims"][src] = {"n": len(sc), "yes": a.get("yes", 0), "no": a.get("no", 0),
                                 "undecided": a.get("undecided", 0), "none": a.get("no intended reading", 0)}
        out[key] = st
    return out


# ------------------------------------------------------------------------------------------------ RESULTS.md

HEAD = ("| Group | Readings | VERIFIED | REFUTED | UNKNOWN | MALFORMED | = predicted | != predicted | "
        "source: agrees | source: disagrees | source: undecided |\n|---|---|---|---|---|---|---|---|---|---|---|")


def _trow(name, t):
    return (f"| {name} | {t['n']} | {t['VERIFIED']} | {t['REFUTED']} | {t['UNKNOWN']} | {t['MALFORMED']} | "
            f"{t['pred_yes']} | {t['pred_no']} | {t['src_yes']} | {t['src_no']} | {t['src_undecided']} |")


def markdown(res) -> str:
    L = []
    w = L.append
    w("# Published claims, stage 2: results")
    w("")
    w("Generated by `uv run python benchmark/published/score.py` from the raw outputs in this directory "
      "(see [RUN.md](RUN.md)); `--check` re-derives this file. One run per preregistered command, from main at "
      f"`{res['start_commit']}`, checker tree `{res['checker_tree']}`, no `--lean`.")
    w("")
    w("How to read the counts. A reading's checker verdict is compared with our frozen prediction and with the verdict "
      "that would mean the source is right (\"source agrees if\"). Source agreement is decided only by VERIFIED or "
      "REFUTED; UNKNOWN and MALFORMED count as undecided (PREREG.md 4.3). Readings of the kinds "
      + ", ".join(f"`{k}`" for k in TRIVIAL) + " are identities with no inequality and are counted apart "
      "(\"trivial\"). Alternatives, conjuncts and instances are counted in separate rows. An instance VERIFIED "
      "does not verify a universal sentence. There is no pooled count across stages or sources, on purpose.")
    w("")
    w("Written after the run, by us (score.py): which reading ids each claim's frozen `intended` text names "
      "(`INTENDED`), which kinds are trivial (`TRIVIAL`) and the classification of each mismatch (`NOTES`).")
    w("")
    for key, title, *_ in STAGES:
        st = res["counts"][key]
        w(f"## {title}")
        w("")
        w("### Readings")
        w("")
        w(HEAD)
        for role in ("alternative", "conjunct", "instance"):
            if st["substantive_" + role]["n"]:
                w(_trow(f"substantive, {role}", st["substantive_" + role]))
        w(_trow("trivial (identities), all roles", st["trivial"]))
        w("")
        w("Per source:")
        w("")
        w(HEAD.replace("| Group |", "| Source, group |"))
        for src, groups in st["by_source"].items():
            for g, t in groups.items():
                w(_trow(f"{src}, {g}", t))
        w("")
        w("### Claims (by the intended reading)")
        w("")
        w("| Source | Claims | intended reading agrees with source | disagrees | undecided | no intended reading |")
        w("|---|---|---|---|---|---|")
        for src, c in st["claims"].items():
            if src != "all":
                w(f"| {src} | {c['n']} | {c['yes']} | {c['no']} | {c['undecided']} | {c['none']} |")
        w("")
        if key == "stage1b_ssp":
            w("GKS09 and KGM11 contributed no claim of their own: every IN row of theirs restates a GKS11 claim "
              "(ADDENDUM_1B_SSP.md section 8). The claims they also state, with the outcome of the GKS11 claim:")
            w("")
            for src in ("GKS09", "KGM11", "GST01"):
                dup = [c for c in res["claims"] if c["stage"] == key and any(d.startswith(src) for d in c["duplicates"])]
                if dup:
                    w(f"- {src} also states: " + ", ".join(
                        f"{c['claim']} ({c['intended_agrees_with_source']})" for c in dup) + ".")
            w("- HNW87 and AM225: no section in scope (no candidate).")
            w("")
        if key == "stage1b_fv":
            w("GR21: no section in scope by the rule of ADDENDUM_1B_FV.md section 2 (no candidate, no claim).")
            w("")
        w("### Candidate rows (out of scope counted)")
        w("")
        w("Rows of the candidate file per source, by verdict (a row may hold more than one sentence). Every row that is "
          "not \"IN, run set\" is outside this run.")
        w("")
        cls = sorted({cand_class(v) for s in res["candidates"][key].values() for v in s})
        w("| Source | " + " | ".join(cls) + " |")
        w("|---|" + "---|" * len(cls))
        for src, cnt in res["candidates"][key].items():
            agg = Counter()
            for v, n in cnt.items():
                agg[cand_class(v)] += n
            w(f"| {src} | " + " | ".join(str(agg.get(c, 0)) for c in cls) + " |")
        w("")
    w("## Stage-1 specs run again in stage 1b")
    w("")
    w("| Spec | Command | Verdicts there | Same verdicts as stage 1 | Same report, byte for byte |")
    w("|---|---|---|---|---|")
    for x in res["cross_stage"]:
        vs = "; ".join(f"{k} {v}" for k, v, _ in x["verdicts"])
        w(f"| `{x['spec']}` | {x['in']} | {vs} | {'yes' if x['same_verdicts'] else '**NO**'} | "
          f"{'yes' if x['same_report'] else 'no'} |")
    w("")
    w("## Mismatches")
    w("")
    w("Every reading whose verdict differs from our prediction or, decided, from the source. Classification and "
      "section by us after the run (PREREG.md 4.3). A refuted reading is not by itself an error in the source.")
    w("")
    for m in res["mismatches"]:
        w(f"### {m['reading']} ({m['type']})")
        w("")
        w(f"- `{m['kind']}` on `{m['spec']}`: predicted {m['predicted']}, source agrees if {m['source_agrees_if']}, "
          f"checker **{m['verdict']}**{' (' + m['label'] + ')' if m['label'] else ''}.")
        w(f"- Evidence: {m['evidence']}")
        w(f"- {m['note']}")
        w("")
    w("## Hand checks of the MFA-10 witnesses")
    w("")
    w("Recomputed with our own transcription of (4.32) in exact arithmetic (`_rusanov_H`, no physverify):")
    w("")
    for h in res["hand_checks"]:
        w(f"- `{h['spec']}`: state (u_-1, u_0, u_+1) = ({', '.join(h['state'])}), lam = {h['lam']}; H = {h['H_before']}"
          f", and {h['H_after']} after u_0 += {h['du']}: decreases {h['decreases']}, every state within lam|u| <= "
          f"{h['cfl']}: {h['within_cfl']}, same numbers as the checker: {h['matches_checker']}.")
    w("")
    w("## Claims")
    w("")
    w("| Claim | Source, page | Intended reading(s) | Intended agrees with source |")
    w("|---|---|---|---|")
    for c in res["claims"]:
        w(f"| {c['claim']} | {c['source']} p. {c['page']} | {', '.join(c['intended']) or '(none)'} | "
          f"{c['intended_agrees_with_source']} |")
    w("")
    w("## Every reading")
    w("")
    w("| Reading | Role | Kind | Trivial | Predicted | Source agrees if | Checker | Label | = predicted | "
      "Source | Evidence |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in res["readings"]:
        ev = r["evidence"].replace("|", "/")
        w(f"| {r['reading']} | {r['role']} | `{r['kind']}` | {'yes' if r['trivial'] else ''} | {r['predicted']} | "
          f"{r['source_agrees_if']} | {r['verdict']} | {r['label'] or '-'} | {r['agrees_with_prediction']} | "
          f"{r['agrees_with_source']} | {ev} |")
    w("")
    return "\n".join(L)


# ------------------------------------------------------------------------------------------------ macros

def table61_ssprk54() -> str:
    """The C_eff that Table 6.1 of GKS11 prints for SSPRK(5,4), as quoted in the frozen claim GKS-16 (a number of the
    source, not of the run)."""
    claims = json.loads((HERE / "claims_1b_SSP.json").read_text())["claims"]
    quote = next(c["quote"] for c in claims if c["id"] == "GKS-16")
    return re.match(r"SSPRK\(5,4\)\s+([0-9.]+)\s", quote).group(1)


def tex(res) -> str:
    c = res["counts"]
    tag = {"stage1": "One", "stage1b_fv": "FV", "stage1b_ssp": "SSP"}
    m = {}
    for key, t in tag.items():
        st = c[key]
        s, tr, cl = st["substantive"], st["trivial"], st["claims"]["all"]
        m.update({f"pub{t}Claims": cl["n"], f"pub{t}Readings": st["readings"]["n"],
                  f"pub{t}Subst": s["n"], f"pub{t}SubstPredAgree": s["pred_yes"], f"pub{t}SubstPredDiff": s["pred_no"],
                  f"pub{t}SubstSrcAgree": s["src_yes"], f"pub{t}SubstSrcDis": s["src_no"],
                  f"pub{t}SubstSrcUnd": s["src_undecided"], f"pub{t}Trivial": tr["n"],
                  f"pub{t}TrivialSrcAgree": tr["src_yes"], f"pub{t}TrivialSrcUnd": tr["src_undecided"],
                  f"pub{t}ClaimsAgree": cl["yes"], f"pub{t}ClaimsDis": cl["no"], f"pub{t}ClaimsUnd": cl["undecided"],
                  f"pub{t}ClaimsNone": cl["none"],
                  f"pub{t}Sources": sum(1 for x in st["claims"].values() if x is not cl and x["n"])})
        cand = Counter()
        for src in res["candidates"][key].values():
            for v, n in src.items():
                cand[cand_class(v)] += n
        m[f"pub{t}CandOut"] = cand["OUT (a)"] + cand["OUT (b)"]
        m[f"pub{t}CandNotRun"] = cand["IN, not in run set (out of scope of this run)"]
    m["pubMismatches"] = len(res["mismatches"])
    m["pubPredMismatches"] = sum("prediction" in x["type"] for x in res["mismatches"])
    m["pubSrcMismatches"] = sum("source" in x["type"] for x in res["mismatches"])
    m["pubAllSourcesSeen"] = 14   # 3 + 5 + 6 sources in PREREG.md section 2 and the two addenda's source tables
    m["pubRunSources"] = sum(m[f"pub{t}Sources"] for t in tag.values())
    m["pubRunClaims"] = sum(m[f"pub{t}Claims"] for t in tag.values())
    m["pubRunReadings"] = sum(m[f"pub{t}Readings"] for t in tag.values())
    m["pubClaimsDis"] = sum(m[f"pub{t}ClaimsDis"] for t in tag.values())   # claims whose intended reading disagrees
    m.update({"pub" + k: v for k, v in res["figures"].items()})
    m["pubSSPfourTable"] = table61_ssprk54()
    lines = ["% Generated by benchmark/published/score.py --tex from benchmark/published/run/; do not edit.",
             f"% Checker tree {res['checker_tree']}; main at {res['start_commit']} when stage 2 started."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in m.items()]
    return "\n".join(lines) + "\n"


def outputs(res, with_tex: bool) -> dict:
    out = {RUN / "results.json": json.dumps(res, indent=1, ensure_ascii=False) + "\n",
           RUN / "RESULTS.md": markdown(res)}
    if with_tex:
        out[TEX] = tex(res)
    return out


def main(argv) -> int:
    res = score()
    files = outputs(res, "--tex" in argv or "--check" in argv)
    if "--check" in argv:
        bad = [str(p.relative_to(ROOT)) for p, s in files.items() if not p.exists() or p.read_text() != s]
        print("ok" if not bad else "differs: " + ", ".join(bad))
        return 1 if bad else 0
    for p, s in files.items():
        p.write_text(s)
    print("wrote " + ", ".join(str(p.relative_to(ROOT)) for p in files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
