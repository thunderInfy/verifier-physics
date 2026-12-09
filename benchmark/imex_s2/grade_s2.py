"""Grade an IMEX stage 2 run file (benchmark/imex_s2/out/run_<n>.json) against the predictions entry and write
GRADES_run<n>.json / .md beside it.

    uv run python benchmark/imex_s2/grade_s2.py --run 1            # grades out/run_1.json
    uv run python benchmark/imex_s2/grade_s2.py --run 1 --stdout   # prints the markdown, writes nothing

Deterministic: the grades depend on the run file, the predictions entry and the INPUTS file the run names (no clock,
no reader call). Re-grading rewrites the GRADES files (derived; the run file is the record).

GOVERNING TEXT. benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md (rows (g), how a row reads (b), the
(a) convention (c)); benchmark/prereg/20261209T170555Z-imex-s2-addendum-c.md (4) (grading unchanged; ARS343, SSP332
and mberto79/XCALibre.jl #0 are misses of the case letter); benchmark/prereg/20261209T160644Z-imex-s2-addendum-b.md (6)
((b) verdicts in their own column, conditional, never pooled with (a)); the stage 2 entry 20261209T105719Z-imex-
stage2.md (f) (report rules). Nothing here edits a prediction.

WHAT IS GRADED PER KEY (59 rows of (g); one claim each):
  case     the row's 'entry type expected' read as a letter ('exact rational' R, 'decimal' D, 'irrational' S) against
           the class the run read (INPUTS class; X = no table). A different letter is a miss (addendum (c)(4)).
  then ONLY the representation case the source has (entry (j): "Only the representation case that the shipped source
  turns out to have is graded"):
  R        the 'exact reading (case R)' cell against the exact path's verdict.
  S        the rule of (b) HOW A ROW READS: read exactly as an algebraic number of degree <= 4, VERIFIED is predicted for
           every row whose literature verdict is 'holds' (every row here) -> the exact path's verdict must be VERIFIED.
  D        the 'reading (a) (case D)' cell against reading (a); the 'reading (b) (case D)' cell against reading (b),
           CONDITIONAL, in its own column, never counted with (a).
  X        nothing beyond the case letter (no table, route "refused").
  A key is a HIT when every graded prediction of it hits; the per-prediction counts are given too.

THE FORMS (every distinct cell text of (g), matched by its opening words; a cell matching none stops the grader):
  exact  'VERIFIED (exact)'  -> exact verdict VERIFIED.
         'n/a...'            -> no prediction.
  (a)    'PASS (a1), witness = the literature table' -> VERIFIED with route exact_witness (a1).
         '..., if every printed literal has >= 4 places ...' -> the same when every literal variable of the input has
                              >= 4 digits after the point; otherwise no prediction (condition not met, reported).
         'PASS by (a1) or (a2) (route not predicted)...' -> VERIFIED, route exact_witness, krawczyk or exact (our
                              choice: "exact" with n > 0 is m = 0, every condition holding identically over the whole
                              box, a PASS stronger than either; the route is reported).
         'PASS by (a1) or (a2) if [the certificate's] n >= m[ = 6], else UNKNOWN (no square system)...' -> with the
                              certificate's n and m (the brief and (c)(4): "graded as written"): n >= m -> VERIFIED
                              by (a1) or (a2); n < m -> UNKNOWN with n < m. A row's stated m (= 6) that differs from
                              the certificate's m is reported beside the grade, not graded.
         'UNKNOWN (no square system...' -> UNKNOWN with no square system: the certificate's n < m, or its
                              n_in_conditions < m (the reader's "fewer literal variables in the conditions" UNKNOWN,
                              also no square system). An UNKNOWN for another reason (rank, a Krawczyk failure, a
                              limit) or a refusal is a miss (predictions (c): "No row predicts an UNKNOWN for a built
                              limit").
         'no prediction...'  -> no prediction.
  (b)    'PASS (conditional), literals read as rationals' -> (b) VERIFIED with every assumed literal of degree 1.
         'PASS (conditional), every literal in Q(sqrt k)' -> (b) VERIFIED with the field Q(sqrt k) or Q (every
                              identified number of degree <= 2 with discriminant k times a square).
         'no prediction...'  -> no prediction.
  Any route "refused" (a refusal, or no input) misses every PASS / VERIFIED / UNKNOWN prediction of that reading.

REPORT (stage 2 entry (f)): both denominators (89 frozen keys; 63 in-scope keys after triage, 59 graded), every rate
as k of n, keys and claims (here one claim per key), per repository beside every pool. Counts asked for by the
brief: keys whose (a) refused an entry as a rational function; keys whose (b) is UNKNOWN('limit: field'); short /
zero literals per key (INPUTS); addendum (b)(6): keys with a decided (b) and keys whose reported verdict rests on (b)
alone; Julia Float64 `/` in R entries, as two numbers (the `/` written in the source, each once, and the table entries
that evaluate one; make_inputs.py docstring); per key and in total, the rows that grading clarifications (8)
(benchmark/prereg/20261209T200504Z-imex-s2-grading-clarify.md) makes no prediction (a literal with fewer than 4
places). Grader extras (route, n, m, reasons, rank diagnostics) per key for a hand check. FINDINGS (report only, never
read by a grade) are printed beside their keys: ARK2GKC's docstring cites [GKC2013] while the shipped default table
differs from the paper's. NOT APPLICABLE (report only, field "not_applicable", never read by a grade): per key and in
total, the cells of a row that do not apply to the case the source has ((a) and (b) on R; all three on S and X; the
exact cell on D), by column and by the cell's form. For a run already graded,
    uv run python benchmark/imex_s2/grade_s2.py --run 1 --not-applicable-only
writes NOT_APPLICABLE_run1.json / .md and leaves GRADES_run1.* as committed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT_DIR = HERE / "out"
PREDICTIONS = "benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md"
FROZEN = 89
IN_SCOPE = 63
LETTER = (("exact rational", "R"), ("decimal", "D"), ("irrational", "S"))
COLS = ("key", "scheme", "claim", "source", "literature", "confidence", "type", "exact", "a", "b", "reason")
PASS_ROUTES = ("exact_witness", "krawczyk", "exact")      # "exact": n > 0, m = 0, every condition holds identically
IMPL_NOTES = "benchmark/prereg/20261209T182328Z-imex-s2-impl-notes.md"
TRUST_B = ("identify.py has no independent re-check module; its uniqueness claim rests on exact Sturm counts after a "
           "float screen proved (docstring) never to drop a candidate with a root in the box, and on tests against "
           "brute-force enumeration at small heights (impl notes (6))")
# FINDINGS: reported beside the scheme's keys; never read by any grade.
FINDINGS = {
    "ARK2GKC": (
        "FINDING (report only, not a grade): the docstring of ARK2GKC(; paper_version = false) opens \"An IMEX ARK "
        "algorithm from [GKC2013] ... and 2nd order accuracy\", while the shipped default paper_version = false uses "
        "a32 = 1 / 2, not the paper's a32 = 1 / 2 + sqrt(2) / 3 (src/solvers/imex_tableaus.jl at the record commit, "
        "lines 870-881); the docstring's last sentences say the default uses other, \"more stable but less "
        "accurate\" coefficients. The table read here (addendum (c)(2)) is the default, not the cited paper's.",),
}


class GradeError(ValueError):
    pass


# ---------------------------------------------------------------- the predictions table

def read_predictions(text: str) -> dict:
    """{key: row dict} from the (g) table of the predictions entry (rows start with '| <owner>/<repo>#')."""
    rows = {}
    in_g = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("(g) PREDICTIONS"):
            in_g = True
            continue
        if in_g and re.match(r"\(h\)", s):
            break
        if in_g and re.match(r"\| [\w.-]+/[\w.-]+#\d+ \|", s):
            cells = [c.strip() for c in s.strip("|").split(" | ")]
            if len(cells) != len(COLS):
                raise GradeError(f"row with {len(cells)} cells: {s[:80]}")
            rows[cells[0]] = dict(zip(COLS, cells))
    return rows


def letter(type_cell: str) -> str:
    for head, L in LETTER:
        if type_cell.startswith(head):
            return L
    raise GradeError(f"entry type {type_cell!r}")


def form_exact(cell: str) -> str:
    if cell.startswith("VERIFIED (exact)"):
        return "VERIFIED"
    if cell.startswith("n/a"):
        return "none"
    raise GradeError(f"exact cell {cell!r}")


def form_a(cell: str) -> str:
    if cell.startswith("PASS (a1), witness = the literature table, if every printed literal has >= 4 places"):
        return "a1_if_4_places"
    if cell.startswith("PASS (a1), witness = the literature table"):
        return "a1"
    if cell.startswith("PASS by (a1) or (a2) (route not predicted)"):
        return "pass_any"
    if re.match(r"PASS by \(a1\) or \(a2\) if (the certificate's )?n >= m", cell):
        return "pass_if_n_ge_m"
    if cell.startswith("UNKNOWN (no square system"):
        return "unknown_no_square"
    if cell.startswith("no prediction"):
        return "none"
    raise GradeError(f"(a) cell {cell!r}")


def stated_m(cell: str) -> int | None:
    m = re.search(r"n >= m = (\d+)", cell)
    return int(m.group(1)) if m else None


def form_b(cell: str) -> tuple[str, int | None]:
    if cell.startswith("PASS (conditional), literals read as rationals"):
        return "pass_rational", None
    m = re.match(r"PASS \(conditional\), every literal in Q\(sqrt (\d+)\)", cell)
    if m:
        return "pass_surd", int(m.group(1))
    if cell.startswith("no prediction"):
        return "none", None
    raise GradeError(f"(b) cell {cell!r}")


# ---------------------------------------------------------------- one key

def _decimals_places(text: str) -> int:
    s = re.split(r"[eE]", text)[0]
    return len(s.split(".")[1]) if "." in s else 0


def _quadratic_in(coeffs, k: int) -> bool:
    """A degree <= 2 polynomial (low -> high) whose roots lie in Q(sqrt k)."""
    c = [Fraction(x) for x in coeffs]
    if len(c) <= 2:
        return True
    if len(c) != 3:
        return False
    disc = c[1] * c[1] - 4 * c[2] * c[0]
    if disc < 0:
        return False
    q = disc * k                       # Q(sqrt disc) = Q(sqrt k) iff disc * k is a rational square
    n, d = q.numerator, q.denominator
    return n >= 0 and isqrt(n) ** 2 == n and isqrt(d) ** 2 == d


def grade_a(form: str, cell: str, a: dict | None, inp: dict) -> dict:
    out = {"form": form, "cell": cell, "graded": form != "none", "result": None, "why": None, "note": None}
    if form == "none":
        return out
    v = (a or {}).get("verdict")
    route = (a or {}).get("route")
    n, m = (a or {}).get("n"), (a or {}).get("m")
    if form == "a1_if_4_places":
        lits = ((inp or {}).get("literal") or {}).get("variables") or []
        short = [x.get("name", x["text"]) for x in lits if _decimals_places(x["text"]) < 4]
        if short:
            out.update(graded=False, condition_not_met=True,
                       note=f"condition not met (literals with fewer than 4 places: {', '.join(short)}): no "
                            "prediction (grading clarifications (8))")
            return out
        form = "a1"
    if a is None or route == "refused":
        out.update(result="MISS", why=f"reading (a) refused: {(a or {}).get('reason')}")
        return out
    if form == "a1":
        ok = v == "VERIFIED" and route == "exact_witness"
        want = "VERIFIED by (a1) (route exact_witness)"
    elif form == "pass_any":
        ok = v == "VERIFIED" and route in PASS_ROUTES
        want = "VERIFIED by (a1) or (a2)"
    elif form == "pass_if_n_ge_m":
        if not isinstance(n, int) or not isinstance(m, int):
            out.update(result="MISS", why=f"certificate has no n, m (n = {n!r}, m = {m!r})")
            return out
        sm = stated_m(cell)
        if sm is not None and sm != m:
            out["note"] = f"the row states m = {sm}; the certificate's m = {m} (graded with the certificate's)"
        if n >= m:
            ok, want = v == "VERIFIED" and route in PASS_ROUTES, f"VERIFIED by (a1) or (a2) (n = {n} >= m = {m})"
        else:
            ok, want = v == "UNKNOWN", f"UNKNOWN, no square system (n = {n} < m = {m})"
    elif form == "unknown_no_square":
        k = (a or {}).get("n_in_conditions")
        ok = v == "UNKNOWN" and isinstance(m, int) and (
            (isinstance(n, int) and n < m) or (isinstance(k, int) and k < m))
        want = "UNKNOWN with no square system (the certificate's n < m, or n_in_conditions < m)"
    else:
        raise GradeError(form)
    out["result"] = "HIT" if ok else "MISS"
    if not ok:
        out["why"] = f"expected {want}; got {v} route {route} n = {n} m = {m}" + (
            f" ({(a or {}).get('reason')})" if v == "UNKNOWN" else "")
    return out


def grade_b(form: str, k: int | None, cell: str, b: dict | None) -> dict:
    out = {"form": form, "cell": cell, "graded": form != "none", "result": None, "why": None,
           "conditional": True, "verdict": (b or {}).get("verdict"), "trust": TRUST_B}
    if form == "none":
        return out
    if b is None or b.get("route") == "refused":
        out.update(result="MISS", why="reading (b) not run or refused")
        return out
    degrees = b.get("assumed_degrees") or []
    polys = b.get("assumed_coeffs") or []
    if b.get("verdict") != "VERIFIED":
        out.update(result="MISS", why=f"(b) {b.get('verdict')}: {b.get('reason')}")
        return out
    if form == "pass_rational" and any(d != 1 for d in degrees):
        out.update(result="MISS", why=f"(b) VERIFIED, but literals identified at degrees {degrees}, not as rationals")
        return out
    if form == "pass_surd" and not all(_quadratic_in(c, k) for c in polys):
        out.update(result="MISS", why=f"(b) VERIFIED, but not every literal lies in Q(sqrt {k})")
        return out
    out["result"] = "HIT"
    return out


# ---------------------------------------------------------------- cells that do not apply (REPORT ONLY)
# Which representation case a key has is fixed by the source (predictions (b) HOW A ROW READS; grading
# clarifications (2)), so of the three cells of a row only some apply: on R the exact cell; on S none of the three
# (the S rule of (b) is graded in their place); on D the (a) and (b) cells; on X none (only the case letter). The
# cells that do not apply are COUNTED here, never graded: nothing below is read by grade_key or totals_of.

NA_COLUMNS = ("exact", "a", "b")
APPLIES = {"R": ("exact",), "S": (), "D": ("a", "b"), "X": ()}
FORM_LABEL = {
    "exact": {"VERIFIED": "VERIFIED (exact)", "none": "n/a (no prediction)"},
    "a": {"a1": "PASS (a1), witness = the literature table",
          "a1_if_4_places": "PASS (a1), witness = the literature table, if every printed literal has >= 4 places",
          "pass_any": "PASS by (a1) or (a2) (route not predicted)",
          "pass_if_n_ge_m": "PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system)",
          "unknown_no_square": "UNKNOWN (no square system)",
          "none": "no prediction"},
    "b": {"pass_rational": "PASS (conditional), literals read as rationals",
          "pass_surd": "PASS (conditional), every literal in Q(sqrt k)",
          "none": "no prediction"},
}


def _form_of(col: str, cell: str) -> str:
    return {"exact": form_exact, "a": form_a, "b": lambda c: form_b(c)[0]}[col](cell)


def not_applicable_key(row: dict, rec: dict | None, inp: dict | None) -> dict:
    """The cells of one row that do not apply, given the case the run read (the class grade_key reads)."""
    case = (inp or {}).get("class", "X") if rec is not None else None
    applies = APPLIES.get(case, ())
    why = f"not applicable: case {case}" if case else "not applicable: key missing from the run file"
    cells = []
    for col in NA_COLUMNS:
        if col in applies:
            continue
        f = _form_of(col, row[col])
        cells.append({"column": col, "form": f, "label": FORM_LABEL[col][f], "cell": row[col], "why": why})
    return {"key": row["key"], "case": case, "predicted_case": letter(row["type"]), "cells": cells}


def not_applicable_totals(per_key: list[dict]) -> dict:
    by_col = {c: {"total": 0, "by_form": {}, "by_case": {}} for c in NA_COLUMNS}
    by_case_form: dict[str, dict[str, dict[str, int]]] = {}
    for k in per_key:
        case = k["case"] or "missing"
        for c in k["cells"]:
            col = by_col[c["column"]]
            col["total"] += 1
            col["by_form"][c["label"]] = col["by_form"].get(c["label"], 0) + 1
            col["by_case"][case] = col["by_case"].get(case, 0) + 1
            d = by_case_form.setdefault(case, {}).setdefault(c["column"], {})
            d[c["label"]] = d.get(c["label"], 0) + 1
    for col in by_col.values():
        col["by_form"] = dict(sorted(col["by_form"].items()))
        col["by_case"] = dict(sorted(col["by_case"].items()))
    return {"total": sum(c["total"] for c in by_col.values()),
            "keys_with_any": sum(1 for k in per_key if k["cells"]),
            "by_column": by_col,
            "by_case_column_form": {c: by_case_form[c] for c in sorted(by_case_form)}}


def not_applicable(run: dict, rows: dict, inputs: dict) -> dict:
    """REPORT ONLY: the prediction cells that do not apply, per key and in total (never read by a grade)."""
    recs = {r["key"]: r for r in run.get("keys", [])}
    inp = {k["key"]: k for k in inputs["keys"]}
    per_key = [not_applicable_key(row, recs.get(k), inp.get(k)) for k, row in rows.items()]
    return {"report_only": "counted, never graded: no grade reads this field", "totals":
            not_applicable_totals(per_key), "keys": [k for k in per_key if k["cells"]]}


def render_na_md(na: dict) -> list[str]:
    t = na["totals"]
    L = [f"Prediction cells that do not apply (REPORT ONLY, never graded): {t['total']} in total, on "
         f"{t['keys_with_any']} keys. On a key read as case R the (a) and (b) cells do not apply; on case S none of "
         "the three (the S rule of predictions (b) is graded instead of the exact cell); on case D the exact cell; on "
         "case X none (predictions (b); grading clarifications (2)).", ""]
    for col, c in t["by_column"].items():
        L.append(f"- column {col}: {c['total']} (by case: "
                 + (", ".join(f"{k} {v}" for k, v in c["by_case"].items()) or "none") + ")")
        for lab, n in c["by_form"].items():
            L.append(f"  - {n} x '{lab}'")
    L += ["", "By case, column and form:", ""]
    for case, cols in t["by_case_column_form"].items():
        L.append(f"- case {case}: " + "; ".join(
            f"{col}: " + ", ".join(f"{n} x '{lab}'" for lab, n in forms.items()) for col, forms in cols.items()))
    L += ["", "| key | case read (predicted) | column | cell form | cell text |", "|---|---|---|---|---|"]
    for k in na["keys"]:
        for c in k["cells"]:
            L.append("| " + " | ".join(_cell(x) for x in [k["key"], f"{k['case'] or '-'} ({k['predicted_case']})",
                                                           c["column"], c["label"], c["cell"]]) + " |")
    return L


def grade_key(row: dict, rec: dict | None, inp: dict | None) -> dict:
    preds = []
    want = letter(row["type"])
    got = (inp or {}).get("class", "X") if rec is not None else None
    case = {"what": "case letter", "predicted": want, "read": got, "graded": True,
            "result": "HIT" if got == want else "MISS",
            "why": None if got == want else f"predicted case {want}, the source is case {got} (addendum (c)(4))"}
    preds.append(case)
    exact = a_g = b_g = None
    if rec is None:
        case.update(result="MISS", why="key missing from the run file")
    elif got == "R":
        f = form_exact(row["exact"])
        ex = rec.get("exact") or {}
        exact = {"what": "exact (R)", "form": f, "cell": row["exact"], "graded": f != "none", "result": None,
                 "why": None}
        if f == "VERIFIED":
            ok = ex.get("verdict") == "VERIFIED"
            exact.update(result="HIT" if ok else "MISS",
                         why=None if ok else f"exact path {ex.get('verdict')}: {ex.get('reason')}")
    elif got == "S":
        ex = rec.get("exact") or {}
        holds = row["literature"].startswith("holds")
        exact = {"what": "exact (S rule of (b))", "form": "S_VERIFIED" if holds else "none",
                 "cell": "symbolic case S read exactly: VERIFIED (predictions (b))", "graded": holds,
                 "result": None, "why": None}
        if holds:
            ok = ex.get("verdict") == "VERIFIED"
            exact.update(result="HIT" if ok else "MISS",
                         why=None if ok else f"exact path {ex.get('verdict')}: {ex.get('reason')}")
    elif got == "D":
        a_g = {"what": "reading (a) (D)", **grade_a(form_a(row["a"]), row["a"], rec.get("a"), inp)}
        fb, k = form_b(row["b"])
        b_g = {"what": "reading (b) (D), conditional", **grade_b(fb, k, row["b"], rec.get("b"))}
    for x in (exact, a_g):
        if x is not None:
            preds.append(x)
    unconditional = [x for x in preds if x["graded"]]
    key_hit = all(x["result"] == "HIT" for x in unconditional)
    no_pred_8 = sum(1 for x in preds + [b_g] if x and x.get("condition_not_met"))
    return {"key": row["key"], "repo": row["key"].split("#")[0], "scheme": row["scheme"], "claim": row["claim"],
            "class": got, "predictions": preds, "b": b_g,
            "result": "HIT" if key_hit else "MISS",
            "b_result": (b_g or {}).get("result") if (b_g or {}).get("graded") else None,
            "no_prediction_places": no_pred_8,
            "findings": list(FINDINGS.get(row["scheme"], ()))}


# ---------------------------------------------------------------- a run

def _kofn(k, n):
    return f"{k} of {n}"


def grade_run(run: dict, predictions_text: str, inputs: dict) -> dict:
    rows = read_predictions(predictions_text)
    if len(rows) != 59:
        raise GradeError(f"{len(rows)} prediction rows, expected 59")
    return grade_rows(run, rows, inputs)


def grade_rows(run: dict, rows: dict, inputs: dict) -> dict:
    recs = {r["key"]: r for r in run.get("keys", [])}
    inp = {k["key"]: k for k in inputs["keys"]}
    notes = []
    if run.get("stopped"):
        notes.append(f"the run STOPPED: {run['stopped']}")
    missing = [k for k in rows if k not in recs]
    if missing:
        notes.append(f"{len(missing)} graded keys missing from the run file (graded as misses)")
    grades = [grade_key(row, recs.get(k), inp.get(k)) for k, row in rows.items()]
    for g in grades:
        r = recs.get(g["key"]) or {}
        g["extras"] = extras_of(r, inp.get(g["key"]))
    totals = totals_of(grades, recs, inp)
    return {"predictions": PREDICTIONS, "run": run.get("run"), "inputs_sha256": run.get("inputs_sha256"),
            "main_sha": run.get("main_sha"), "notes": notes, "totals": totals, "keys": grades,
            # REPORT ONLY (computed after every grade, read by none)
            "not_applicable": not_applicable(run, rows, inputs)}


def extras_of(r: dict, inp: dict | None) -> list[str]:
    out = []
    for part in ("exact", "a", "b"):
        x = r.get(part)
        if not x:
            continue
        s = f"{part}: {x.get('verdict')}"
        if part == "a":
            s += f", route {x.get('route')}, n = {x.get('n')}, m = {x.get('m')}"
            if x.get("recheck") is not None:
                s += f", recheck {'ok' if x['recheck'].get('ok') else 'FAILED'}"
        if x.get("reason"):
            s += f" ({x['reason']})"
        if x.get("seconds") is not None:
            s += f" [{x['seconds']} s]"
        out.append(s)
    if r.get("rank_diagnostic"):
        d = r["rank_diagnostic"]
        out.append(f"rank diagnostic (float, no verdict depends on it): rank {d.get('rank')} of m = {d.get('m')}; "
                   f"independent {d.get('independent')}; dependent {d.get('dependent')}")
    cn = (inp or {}).get("counts") or {}
    if cn.get("short_literals") or cn.get("zero_literals"):
        out.append(f"short literals {cn.get('short_literals')}, zero literals {cn.get('zero_literals')}")
    return out


def _by_repo(grades, pred):
    repos = {}
    for g in grades:
        k, n = repos.get(g["repo"], (0, 0))
        repos[g["repo"]] = (k + bool(pred(g)), n + 1)
    return {r: _kofn(k, n) for r, (k, n) in sorted(repos.items())}


def totals_of(grades, recs, inp) -> dict:
    n = len(grades)
    hit = [g for g in grades if g["result"] == "HIT"]
    preds = [p for g in grades for p in g["predictions"] if p["graded"]]
    by_what: dict[str, list[int]] = {}
    for p in preds:
        k = by_what.setdefault(p["what"], [0, 0])
        k[0] += p["result"] == "HIT"
        k[1] += 1
    bg = [g for g in grades if g["b_result"] is not None]
    b_hit = [g for g in bg if g["b_result"] == "HIT"]
    # counts the brief asks for
    a_rf = sorted(k for k, r in recs.items() if r.get("a") and r["a"].get("route") == "refused"
                  and re.search(r"division by a decimal literal|an exponent with a decimal literal",
                                r["a"].get("reason") or ""))
    b_field = sorted(k for k, r in recs.items() if r.get("b") and "limit: field" in (r["b"].get("reason") or ""))
    b_decided = sorted(k for k, r in recs.items() if r.get("b") and r["b"].get("verdict") in ("VERIFIED", "REFUTED"))

    def decided(x):
        return bool(x) and x.get("verdict") in ("VERIFIED", "REFUTED")
    b_alone = sorted(k for k in b_decided if not decided(recs[k].get("a")) and not decided(recs[k].get("exact")))
    short = {k: (v.get("counts") or {}).get("short_literals") for k, v in inp.items()
             if (v.get("counts") or {}).get("short_literals")}
    zero = {k: (v.get("counts") or {}).get("zero_literals") for k, v in inp.items()
            if (v.get("counts") or {}).get("zero_literals")}
    per_source = {v["source"]: v for v in inp.values()}.values()
    fd = sum((v.get("counts") or {}).get("r_float_division_written", 0) for v in per_source)
    fd_slashes = sum((v.get("counts") or {}).get("r_float_division_source_slashes", 0) for v in per_source)
    no_pred = {g["key"]: g["no_prediction_places"] for g in grades if g["no_prediction_places"]}
    return {
        "graded_keys": n, "claims": n,
        "keys_hit": _kofn(len(hit), n),
        "keys_hit_of_in_scope": _kofn(len(hit), IN_SCOPE),
        "keys_hit_of_frozen": _kofn(len(hit), FROZEN),
        "keys_hit_by_repo": _by_repo(grades, lambda g: g["result"] == "HIT"),
        "predictions_hit": _kofn(sum(p["result"] == "HIT" for p in preds), len(preds)),
        "predictions_by_kind": {w: _kofn(k, t) for w, (k, t) in by_what.items()},
        "b_conditional_hit": _kofn(len(b_hit), len(bg)),
        "b_conditional_by_repo": _by_repo(bg, lambda g: g["b_result"] == "HIT") if bg else {},
        "keys_a_refused_rational_function": a_rf,
        "keys_b_limit_field": b_field,
        "keys_b_decided": b_decided,
        "keys_verdict_on_b_alone": b_alone,
        "short_literals_per_key": short, "zero_literals_per_key": zero,
        "r_float_division_entries_written": fd,
        "r_float_division_source_slashes": fd_slashes,
        "no_prediction_places_per_key": no_pred,
        "no_prediction_places_total": sum(no_pred.values()),
        "keys_with_findings": sorted(g["key"] for g in grades if g["findings"]),
        "routes": _routes(recs),
    }


def _routes(recs):
    out = {}
    for r in recs.values():
        a = r.get("a")
        key = "a:" + str((a or {}).get("route")) if a else ("exact" if r.get("exact") else "none")
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


# ---------------------------------------------------------------- markdown

def _cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def render_md(g: dict) -> str:
    t = g["totals"]
    L = [f"# IMEX stage 2, run {g['run']}: grades", "",
         f"Predictions: {g['predictions']}; grading rules: benchmark/imex_s2/grade_s2.py (docstring). Run on main "
         f"{g['main_sha']}; INPUTS sha256 {g['inputs_sha256']}.", "",
         f"**Keys: {t['keys_hit']} hit** (every graded prediction of the key a hit; {t['claims']} claims, one per "
         f"key). Of the {IN_SCOPE} in-scope keys: {t['keys_hit_of_in_scope']}; of the {FROZEN} frozen keys: "
         f"{t['keys_hit_of_frozen']}.", "",
         "Per repository: " + "; ".join(f"{r} {v}" for r, v in t["keys_hit_by_repo"].items()) + ".", "",
         f"Predictions: {t['predictions_hit']} hit; by kind: "
         + "; ".join(f"{w} {v}" for w, v in t["predictions_by_kind"].items()) + ".", "",
         f"Reading (b), CONDITIONAL on its identification assumption (own column, never pooled with (a)): "
         f"{t['b_conditional_hit']} graded (b) predictions hit"
         + ("; per repository: " + "; ".join(f"{r} {v}" for r, v in t["b_conditional_by_repo"].items())
            if t["b_conditional_by_repo"] else "") + ". Trust: physverify/identify.py's identification is a "
         "heuristic-bounded search (addendum (b)(3), not a theorem); a (b) verdict holds only under its stated "
         "assumption.", ""]
    if g["notes"]:
        L += ["Notes:", ""] + [f"- {x}" for x in g["notes"]] + [""]
    L += ["## Counts", "",
          f"- keys whose (a) refused a rational-function entry: {len(t['keys_a_refused_rational_function'])} "
          f"{t['keys_a_refused_rational_function']}",
          f"- keys whose (b) is UNKNOWN('limit: field'): {len(t['keys_b_limit_field'])} {t['keys_b_limit_field']}",
          f"- addendum (b)(6): keys with a decided (b) verdict: {len(t['keys_b_decided'])}; keys whose reported "
          f"verdict rests on (b) alone: {len(t['keys_verdict_on_b_alone'])} {t['keys_verdict_on_b_alone']}",
          f"- short (<= 4 significant digits) literals per key: {t['short_literals_per_key'] or 'none'}; zero "
          f"literals per key: {t['zero_literals_per_key'] or 'none'}",
          f"- rows that are no prediction under grading clarifications (8) (a literal with fewer than 4 places): "
          f"{t['no_prediction_places_total']} in total; per key: {t['no_prediction_places_per_key'] or 'none'}",
          f"- Julia Float64 `/` in R entries (addendum (c)(1) reads each as exact division): "
          f"{t['r_float_division_source_slashes']} `/` written in the source (each once); "
          f"{t['r_float_division_entries_written']} table entries that evaluate one (each source once, defaults "
          f"not counted again; a written `/` used by two entries counts twice)",
          f"- routes: {t['routes']}", ""]
    if g.get("not_applicable"):
        L += ["## Cells that do not apply (report only)", ""] + render_na_md(g["not_applicable"]) + [""]
    L += ["## Per key", "",
          f"[T] beside every (b) verdict: CONDITIONAL on its identification assumption; {TRUST_B}.", "",
          "| key | scheme | case | graded predictions | result | (b), conditional | why |",
          "|---|---|---|---|---|---|---|"]
    for k in g["keys"]:
        preds = "; ".join(f"{p['what']}: {p['result']}" for p in k["predictions"] if p["graded"])
        why = "; ".join([f"{p['what']}: {p['why']}" for p in k["predictions"] if p.get("why")] + k["findings"])
        b = k["b"]
        bcol = "-" if not b else (f"{b['verdict']} (conditional) [T]; prediction: "
                                  + (b["result"] if b["graded"] else "none")
                                  + (f" ({b['why']})" if b.get("why") else ""))
        L.append("| " + " | ".join(_cell(x) for x in [k["key"], k["scheme"], k["class"], preds, k["result"], bcol,
                                                       why or ""]) + " |")
    notes = [(k["key"], p["note"]) for k in g["keys"] for p in k["predictions"] if p.get("note")]
    if notes:
        L += ["", "## Notes beside grades", ""] + [f"- {k}: {_cell(n)}" for k, n in notes]
    found = [(k["key"], f) for k in g["keys"] for f in k["findings"]]
    if found:
        L += ["", "## Findings beside keys (reported, never a grade)", ""] + [f"- {k}: {_cell(f)}" for k, f in found]
    L += ["", "## Extras (for a hand check; not graded)", ""]
    for k in g["keys"]:
        for x in k["extras"]:
            L.append(f"- {k['key']}: {_cell(x)}")
    return "\n".join(L) + "\n"


def grade_file(n: int, out_dir: Path = OUT_DIR, write: bool = True) -> dict:
    run = json.loads((Path(out_dir) / f"run_{n}.json").read_text(encoding="utf-8"))
    inputs = json.loads((ROOT / run["inputs"]).read_text(encoding="utf-8"))
    g = grade_run(run, (ROOT / PREDICTIONS).read_text(encoding="utf-8"), inputs)
    if write:
        (Path(out_dir) / f"GRADES_run{n}.json").write_text(json.dumps(g, indent=1, ensure_ascii=False) + "\n",
                                                           encoding="utf-8")
        (Path(out_dir) / f"GRADES_run{n}.md").write_text(render_md(g), encoding="utf-8")
    return g


def not_applicable_file(n: int, out_dir: Path = OUT_DIR, write: bool = True) -> dict:
    """NOT_APPLICABLE_run<n>.json / .md from the predictions entry, the INPUTS file the run names and run_<n>.json
    only (no reader call, no grade; GRADES_run<n>.* and run_<n>.json are not touched)."""
    run = json.loads((Path(out_dir) / f"run_{n}.json").read_text(encoding="utf-8"))
    inputs = json.loads((ROOT / run["inputs"]).read_text(encoding="utf-8"))
    rows = read_predictions((ROOT / PREDICTIONS).read_text(encoding="utf-8"))
    na = {"predictions": PREDICTIONS, "run": run.get("run"), "inputs": run["inputs"],
          "inputs_sha256": run.get("inputs_sha256"), **not_applicable(run, rows, inputs)}
    if write:
        (Path(out_dir) / f"NOT_APPLICABLE_run{n}.json").write_text(
            json.dumps(na, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        md = [f"# IMEX stage 2, run {na['run']}: prediction cells that do not apply (report only)", "",
              f"From {PREDICTIONS}, {na['inputs']} (sha256 {na['inputs_sha256']}) and run_{n}.json only; no reader "
              f"call, no grade. GRADES_run{n}.* are unchanged (benchmark/imex_s2/grade_s2.py, not_applicable).", ""]
        (Path(out_dir) / f"NOT_APPLICABLE_run{n}.md").write_text("\n".join(md + render_na_md(na)) + "\n",
                                                                encoding="utf-8")
    return na


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--stdout", action="store_true")
    ap.add_argument("--not-applicable-only", action="store_true",
                    help="write only NOT_APPLICABLE_run<n>.json/.md (the GRADES files are not touched)")
    a = ap.parse_args(argv)
    if a.not_applicable_only:
        na = not_applicable_file(a.run, a.out, write=not a.stdout)
        print(f"cells that do not apply: {na['totals']['total']} on {na['totals']['keys_with_any']} keys")
        return
    g = grade_file(a.run, a.out, write=not a.stdout)
    if a.stdout:
        print(render_md(g), end="")
    else:
        print(f"keys {g['totals']['keys_hit']} hit; (b) conditional {g['totals']['b_conditional_hit']}")


if __name__ == "__main__":
    sys.exit(main())
