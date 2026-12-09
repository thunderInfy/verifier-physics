"""Grade an ikraw ladder run file (benchmark/ikraw/out/run_<n>.json) by the miss rule of the entry
(benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md, (j)), as clarified before any run by
benchmark/prereg/20261209T145402Z-prereg-ikraw-ladder-clarify.md, and write GRADES_run<n>.json / .md beside it.

    uv run python benchmark/ikraw/grade_ladder.py --run 1             # grades out/run_1.json
    uv run python benchmark/ikraw/grade_ladder.py --run 1 --stdout    # prints the markdown, writes nothing

Deterministic: the grades depend on the run file and benchmark/ikraw/ladder.py only (no clock, no verifier call).
Re-grading rewrites the GRADES files (they are derived; the run file is the record).

WHAT IS GRADED (clarification items 3-9). Graded = the list of (j) plus the values the row states, read from the
fields of FIELD_MAP below (the real layout of rk_box.order and rk_box.stable, read from their code and tests). A
graded field that is missing is a miss, never a silent pass. Anything else is reported as an extra (never a miss),
except an extra that contradicts a value the row states, which is a miss (EXTRA CONTRADICTIONS below). Miss types:
  verdict         a different verdict; an UNKNOWN where VERIFIED / REFUTED is expected; a verdict where a refusal
                  is expected; a call that raised anything but Unsupported (a crash)
  condition       the expected REFUTED naming a condition outside the listed set
  route           (i) where (ii) is expected or the reverse (graded on a VERIFIED only)
  refusal_reason  a refusal (or an expected UNKNOWN) whose reason lacks what the row names
  witness_order   points_tried, or the witness search record, differs ("diagnose before anything else")
  certificate     a certificate detail or value the row states differs (or is missing), or an extra contradicts one
  text            a printed text the row (or the test it names) pins exactly differs
  same_as         M2b: verdict, certificate and text differ from P2's order-3 ones (seconds aside)
REFUSAL (item 3): a raised Unsupported, or an UNKNOWN verdict whose reason names what the row names; the form
returned is reported per claim ("refusal_form"). REASONS (item 4): N7c needs '4' (as a token) and 'stage', N7d
'order', P4.A4's reason is not checked; the full reason (or raised message) of every claim is printed.
EXTRA CONTRADICTIONS: (1) a stability REFUTED whose failed_first is not the condition the row states; (2) an
undecided_before naming a condition the row states as PASS; (3) a box label that is not the one of the route
(BOX_OF_ROUTE; departures (a), (b) of the clarification); (4) a box-wide statement a row makes only to say why no
box-wide refutation applies (N7d, P4.A4, C1.L2: "box_wide" in the claim), checked when the certificate carries
the box-wide verdict and not required when it does not (a refusal by a raised Unsupported carries none).
ALL-EXACT INPUTS (departure (c)): a stability failure on an all-exact input is REFUTED; where a row expects UNKNOWN
there, the miss stands and names that ruling. No registered row is such a case (the clarification lists none).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ladder  # noqa: E402

OUT_DIR = HERE / "out"
CLARIFY = "benchmark/prereg/20261209T145402Z-prereg-ikraw-ladder-clarify.md"
REFUSALS = ("Unsupported",)                      # item 3: the only raised refusal
STAB_CODES = {"pole": "POLE", "axis": "AXIS", "r_inf": "R_INF"}
ROUTE_OF_METHOD = {"exact witness": "i", "Krawczyk": "ii"}             # rk_box.order certificate "method"
ROUTE_OF_STABLE = {"exact_witness": "i", "krawczyk": "ii"}              # rk_box.stable verdict "route"
BOX_OF_ROUTE = {"box_wide": "printed", "order": "printed", "exact_table": "printed", "exact_witness": "witness",
                "krawczyk": "krawczyk_X"}
# item 7: N3's [[t],t] residual is printed with N3_DIGITS places; graded against its half-ulp interval (overlap)
N3_RESIDUAL = "0.0897791891"
N3_DIGITS = 10
N3_HALF_WIDTH = Fraction(5, 10 ** (N3_DIGITS + 1))          # 5e-11; the full width is 1e-10

# Where each graded thing is read (item 2). v = the verdict dict the call returned; oc = the order certificate;
# st = the stability verdict (irk_box: box_wide, krawczyk routes; irk: exact_witness, exact_table routes).
FIELD_MAP = {
    "verdict": "v.verdict",
    "reason": "v.reason (a raised Unsupported: its message)",
    "text": "v.text",
    "witness_search": "v.witness_search",
    "order certificate (order call)": "oc = v.certificate",
    "order certificate (stable call)": "oc = v.certificate.order",
    "route (order call)": "oc.method: 'exact witness' -> (i), 'Krawczyk' -> (ii)",
    "route (stable call)": "v.route: 'exact_witness' -> (i), 'krawczyk' -> (ii); 'box_wide', 'order', "
                           "'exact_table' -> neither",
    "box label (stable call)": "v.certificate.box",
    "witness": "oc.witness",
    "points_tried": "oc.points_tried (route (i)); else v.witness_search.points_tried",
    "n": "len(oc.box)",
    "half-widths": "oc.box[entry] = [lo, hi], half-width (hi - lo) / 2",
    "m": "len(oc.conditions)",
    "certified rows": "oc.conditions",
    "free / fixed": "len(oc.free), len(oc.fixed); the fixed set: sorted(oc.fixed)",
    "order REFUTED": "oc.kind, oc.condition, oc.required, oc.enclosure, oc.interval_form",
    "stability verdict": "st = v.certificate.stability",
    "stability REFUTED condition": "st.code (route box_wide / exact_table); route order: 'order ' + oc.condition",
    "condition status": "st.certificate.conditions.<pole|axis|r_inf>.status",
    "axis method / why": "st.certificate.conditions.axis.method / .why",
    "failed_first / undecided_before": "st.certificate.failed_first / .undecided_before",
    "box-wide enclosures": "st.certificate.conditions.axis.lead, .r_inf.p_s, .r_inf.q_s ([lo, hi])",
    "box-wide verdict (always)": "v.certificate.box_wide (an irk_box verdict; its certificate as st's)",
    "exact stability (route (i))": "st.certificate.P, .Q (coefficients from z^0, each [value]), "
                                   ".conditions.pole.routh[k][0] (Routh first column), .conditions.axis.F (E in "
                                   "t = y^2, from t^0), .deg_P, .deg_Q",
    "kept E' (route (ii))": "st.certificate.conditions.axis.g",
}


# ---------------------------------------------------------------- exact values


def gamma(label: str) -> int:
    """The density of a tree written t, [u,v], ...: |t| times the product of the children's densities."""
    size, g = _density(label)
    return size * g


def _density(s):
    """(order of the tree, product of its children's densities)."""
    if s == "t":
        return 1, 1
    kids, depth, cur = [], 0, ""
    for ch in s[1:-1]:
        if ch == "," and depth == 0:
            kids.append(cur)
            cur = ""
            continue
        depth += ch == "["
        depth -= ch == "]"
        cur += ch
    kids.append(cur)
    size, g = 1, 1
    for k in kids:
        ks, kg = _density(k.strip())
        size, g = size + ks, g * ks * kg
    return size, g


def half_ulp(decimal: str) -> Fraction:
    """Half a unit of the last printed place of a decimal: 5 * 10^-(d+1) for d places after the point."""
    d = len(decimal.split(".")[1]) if "." in decimal else 0
    return Fraction(5, 10 ** (d + 1))


def _sign(x):
    return (x > 0) - (x < 0)


def cmp_value(v, c: Fraction) -> int:
    """Sign of (a + b sqrt d) - c, exactly."""
    a, b, d = v
    x, y = a - c, (b if d else Fraction(0))
    if y == 0 or x == 0 or _sign(x) == _sign(y):
        return _sign(x) if x else _sign(y)
    lhs, rhs = x * x, y * y * d
    return _sign(x) if lhs > rhs else (_sign(y) if lhs < rhs else 0)


def contains(enc, value, label=None) -> tuple[bool, str]:
    """Does the enclosure [lo, hi] hold the value? An exact value (a, b, d) = a + b sqrt d: containment, exactly.
    ("decimal", x): the half-ulp interval of the printed decimal x must overlap the enclosure (item 7); with a tree
    label, x is the condition's printed residual and the expression is x + 1/gamma."""
    lo, hi = Fraction(enc[0]), Fraction(enc[1])
    if value[0] == "decimal":
        h = half_ulp(value[1])
        r = Fraction(value[1]) + (Fraction(1, gamma(label)) if label else 0)
        what = f"{value[1]}" + (f" + 1/{gamma(label)}" if label else "")
        return lo <= r + h and r - h <= hi, f"to overlap {what} +- {h} (half-ulp of the printed digits)"
    ok = cmp_value(value, lo) >= 0 and cmp_value(value, hi) <= 0
    a, b, d = value
    return ok, "to contain " + f"{a}" + (f" + ({b}) sqrt {d}" if d else "")


def _sign_ok(enc, want):
    lo, hi = Fraction(enc[0]), Fraction(enc[1])
    return {"<0": hi < 0, ">0": lo > 0, "has0": lo <= 0 <= hi}[want]


def _get(d, path):
    """d[a][b]... for a dotted path; None if any step is missing."""
    for k in path.split("."):
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def _interval(x):
    return isinstance(x, list) and len(x) == 2 and all(isinstance(y, (str, int)) for y in x)


def _q(x):
    """An exact irk value written [value] (over Q)."""
    return Fraction(x[0]) if isinstance(x, list) and len(x) == 1 else None


# ---------------------------------------------------------------- one claim


def actual_of(rec):
    """(verdict, refusal form or None, reason, verdict dict) of a run record."""
    if rec is None:
        return "NOT_RUN", None, None, {}
    if rec.get("raised"):
        t = rec["raised"]["type"]
        if t in REFUSALS:
            return "UNKNOWN", f"raised {t}", rec["raised"]["message"], {}
        return "CRASH", None, f"{t}: {rec['raised']['message']}", {}
    v = rec["verdict"] or {}
    return v.get("verdict"), ("UNKNOWN verdict" if v.get("verdict") == "UNKNOWN" else None), v.get("reason"), v


def _strip_seconds(v):
    return {k: x for k, x in (v or {}).items() if k != "seconds"}


def parts(c, v):
    """(order certificate, stability verdict, route) of a verdict dict, by FIELD_MAP."""
    cert = v.get("certificate") if isinstance(v.get("certificate"), dict) else {}
    if c["call"] == "order":
        oc = cert or None
        return oc, None, ROUTE_OF_METHOD.get((oc or {}).get("method"))
    oc = cert.get("order") if isinstance(cert.get("order"), dict) else None
    st = cert.get("stability") if isinstance(cert.get("stability"), dict) else None
    return oc, st, ROUTE_OF_STABLE.get(v.get("route"))


def named_condition(c, v, oc, st):
    if v.get("verdict") != "REFUTED":
        return None
    if c["call"] == "order":
        return (oc or {}).get("condition")
    if v.get("route") == "order":
        return f"order {(oc or {}).get('condition')}"
    return (st or {}).get("code")


def grade_claim(c: dict, rec: dict | None, records: dict) -> dict:
    verdict, form, reason, v = actual_of(rec)
    oc, st, route = parts(c, v)
    d = c["detail"]
    misses, extras = [], []

    def miss(kind, text):
        misses.append({"type": kind, "detail": text})

    exp = c["expect"]
    want = "UNKNOWN" if exp == "REFUSED" else exp
    named = named_condition(c, v, oc, st)

    if verdict != want:
        why = {"NOT_RUN": "claim missing from the run file", "CRASH": f"the call raised: {reason}"}.get(
            verdict, f"expected {exp}, got {verdict}" + (f" ({reason})" if verdict == "UNKNOWN" else ""))
        if c["call"] == "stable" and v.get("route") == "exact_table" and verdict == "REFUTED" and exp == "UNKNOWN":
            why += ("; cause: departure (c) of the clarification (an all-exact input is decided as itself, so a "
                    "stability failure there is REFUTED); the registered expectation holds, not re-graded")
        miss("verdict", why)
    else:
        if exp == "REFUTED" and c["conditions"] is not None and named not in c["conditions"]:
            miss("condition", f"named {named!r}, expected one of {c['conditions']}")
        for s in d.get("reason_has", []):
            if s not in (reason or ""):
                miss("refusal_reason", f"reason lacks {s!r}: {reason!r}")
        for rx in d.get("reason_regex", []):
            if not re.search(rx, reason or ""):
                miss("refusal_reason", f"reason does not match {rx!r}: {reason!r}")
        if exp == "VERIFIED" and c["route"] is not None and route != c["route"]:
            miss("route", f"expected route ({c['route']}), got {('(' + route + ')') if route else 'none stated'}")
        _graded(c, v, oc, st, named, miss)
        _contradictions(c, v, oc, st, miss)
    if "same_as" in d:
        other = records.get(d["same_as"])
        if other is None or _strip_seconds(rec and rec.get("verdict")) != _strip_seconds(other.get("verdict")) \
                or (rec or {}).get("raised") != other.get("raised"):
            miss("same_as", f"verdict, certificate or text differ from {d['same_as']} (seconds aside)")
    if v:
        _extras(c, v, oc, st, extras)
    return {"id": c["id"], "row": c["row"], "call": c["call"], "input": c["input"], "p": c["p"], "kind": c["kind"],
            "witness": c["witness"], "expected": exp, "expected_conditions": c["conditions"],
            "expected_route": c["route"], "actual": verdict, "named": named, "route": route,
            "refusal_form": form if exp == "REFUSED" else None, "reason": reason, "text": v.get("text"),
            "seconds": (rec or {}).get("seconds"), "result": "MISS" if misses else "HIT", "misses": misses,
            "extras": extras}


def _graded(c, v, oc, st, named, miss):
    """The (j) list and the values the row states (claim detail); a missing field is a miss."""
    d = c["detail"]
    oc_ = oc or {}
    sc = _get(st, "certificate.conditions") or {}
    if "witness_search" in d and v.get("witness_search") != d["witness_search"]:
        miss("witness_order", f"witness_search {v.get('witness_search')}, expected {d['witness_search']}")
    if "points_tried" in d:
        pt = oc_.get("points_tried")
        if pt is None:
            pt = (v.get("witness_search") or {}).get("points_tried")
        if pt != d["points_tried"]:
            miss("witness_order", f"points_tried {pt}, expected {d['points_tried']}")
    if "witness_point" in d and oc_.get("witness") != d["witness_point"]:
        miss("certificate", f"witness {oc_.get('witness')}, expected {d['witness_point']}")
    box = oc_.get("box")
    if "n" in d and (len(box) if isinstance(box, dict) else None) != d["n"]:
        miss("certificate", f"n = {len(box) if isinstance(box, dict) else None} box entries, expected {d['n']}")
    for name, h in d.get("half_widths", {}).items():
        names = list(box) if name == "*" and isinstance(box, dict) else [name]
        for n in names or [name]:
            iv = (box or {}).get(n) if isinstance(box, dict) else None
            got = (Fraction(iv[1]) - Fraction(iv[0])) / 2 if _interval(iv) else None
            if got != h:
                miss("certificate", f"half-width of {n}: {got}, expected {h}")
    conds = oc_.get("conditions")
    m = len(conds) if isinstance(conds, list) else None
    if "m" in d and m != d["m"]:
        miss("certificate", f"m = {m} rows, expected {d['m']}")
    if "condition_count" in d and m != d["condition_count"]:
        miss("certificate", f"{m} certified conditions, expected {d['condition_count']}")
    if "condition_list" in d and conds != d["condition_list"]:
        miss("certificate", f"conditions {conds}, expected {d['condition_list']}")
    for s in d.get("condition_includes", []):
        if not isinstance(conds, list) or s not in conds:
            miss("certificate", f"certified rows {conds} lack {s!r}")
    for key in ("free", "fixed"):
        if key in d:
            got = oc_.get(key)
            k = len(got) if isinstance(got, (list, dict)) else None
            if k != d[key]:
                miss("certificate", f"{k} {key} entries, expected {d[key]}")
    for name, want in d.get("status", {}).items():
        got = (sc.get(name) or {}).get("status")
        if got != want:
            miss("certificate", f"{name} status {got}, expected {want}")
    if "axis_method" in d and (sc.get("axis") or {}).get("method") != d["axis_method"]:
        miss("certificate", f"axis method {(sc.get('axis') or {}).get('method')}, expected {d['axis_method']}")
    if d.get("axis_why") and not (sc.get("axis") or {}).get("why"):
        miss("certificate", "the axis PASS does not state why (Q2: nothing kept)")
    for key in ("undecided_before", "failed_first"):
        if key in d:
            got = _get(st, f"certificate.{key}")
            if got != d[key]:
                miss("certificate", f"{key} {got!r}, expected {d[key]!r}")
    for path, want in d.get("signs", {}).items():
        enc = _get(sc, path)
        if not _interval(enc) or not _sign_ok(enc, want):
            miss("certificate", f"{path} enclosure {enc}, expected {want} over the box")
    for path, val in d.get("enclosure_values", {}).items():
        enc = _get(sc, path)
        ok, what = contains(enc, val) if _interval(enc) else (False, "to be an interval")
        if not ok:
            miss("certificate", f"{path} enclosure {enc}: expected it {what}")
    _exact_stability(d.get("exact_stability"), st, miss)
    if c["call"] == "order" and v.get("verdict") == "REFUTED" and named is not None:
        _order_refuted(d, oc_, named, miss)
    if "text" in d and v.get("text") != d["text"]:
        miss("text", f"text {v.get('text')!r}, expected {d['text']!r}")
    if "text_endswith" in d and not (v.get("text") or "").endswith(d["text_endswith"]):
        miss("text", f"text {v.get('text')!r} does not end with {d['text_endswith']!r}")
    if d.get("text_krawczyk"):
        free = oc_.get("free") or []
        want = (f"VERIFIED: a method in the box has order {c['p']} (witness: a unique exact root in the "
                "certificate's Krawczyk sub-box of " + ", ".join(free)
                + ", the other box entries at the certificate's 'fixed' values)")
        if v.get("text") != want:
            miss("text", f"text {v.get('text')!r}, expected {want!r}")


def _order_refuted(d, oc, named, miss):
    """An order REFUTED certificate as (f) states it: kind, required = 1/gamma, interval_form, the enclosure."""
    if oc.get("kind") != "refuted":
        miss("certificate", f"certificate kind {oc.get('kind')!r}, expected 'refuted'")
    try:
        if Fraction(oc.get("required")) != Fraction(1, gamma(named)):
            miss("certificate", f"required {oc.get('required')}, expected 1/{gamma(named)}")
    except (TypeError, ValueError):
        miss("certificate", f"required {oc.get('required')!r} is not a number")
    form = oc.get("interval_form")
    if form != d.get("interval_form", form) or form not in ("natural", "mean_value"):
        miss("certificate", f"interval_form {form!r}, expected {d.get('interval_form', 'natural or mean_value')}")
    val = d.get("values", {}).get(named)
    if val is not None:
        enc = oc.get("enclosure")
        ok, what = contains(enc, val, named) if _interval(enc) else (False, "to be an interval")
        if not ok:
            miss("certificate", f"enclosure {enc} of {named}: expected it {what}")


def _exact_stability(want, st, miss):
    """Values a row states at the witness of a route (i) PASS: P, Q, the Routh first column, E (in t), deg P / Q."""
    if not want:
        return
    sc = _get(st, "certificate") or {}

    def poly(x):
        return [_q(t) for t in x] if isinstance(x, list) else None
    got = {"P": poly(sc.get("P")), "Q": poly(sc.get("Q")), "E": poly(_get(sc, "conditions.axis.F")),
           "routh": ([_q(r[0]) if isinstance(r, list) and r else None for r in _get(sc, "conditions.pole.routh")]
                     if isinstance(_get(sc, "conditions.pole.routh"), list) else None),
           "deg_P": sc.get("deg_P"), "deg_Q": sc.get("deg_Q")}
    for key, w in want.items():
        if got[key] != w:
            shown = [str(x) for x in got[key]] if isinstance(got[key], list) else got[key]
            miss("certificate", f"{key} at the witness {shown}, expected "
                                f"{[str(x) for x in w] if isinstance(w, list) else w}")


def _contradictions(c, v, oc, st, miss):
    """Extras that contradict a value the row states (module docstring, EXTRA CONTRADICTIONS)."""
    d = c["detail"]
    if c["call"] != "stable" or not v:
        return
    cert = v.get("certificate") if isinstance(v.get("certificate"), dict) else {}
    r = v.get("route")
    if r in BOX_OF_ROUTE and cert.get("box") != BOX_OF_ROUTE[r]:
        miss("certificate", f"box label {cert.get('box')!r} for route {r!r}, which rests on the "
                            f"{BOX_OF_ROUTE[r]!r} box (extra contradicting the stated route)")
    if v.get("verdict") == "REFUTED" and c["conditions"] and r != "order":
        ff = _get(st, "certificate.failed_first")
        if STAB_CODES.get(ff) not in c["conditions"]:
            miss("certificate", f"failed_first {ff!r} contradicts the stated condition {c['conditions']}")
    ub = _get(st, "certificate.undecided_before") or []
    for name, s in d.get("status", {}).items():
        if s == "PASS" and name in ub:
            miss("certificate", f"undecided_before {ub} names {name}, stated PASS")
    bw = _get(cert, "box_wide.certificate.conditions")
    for path, want in d.get("box_wide", {}).items():
        if bw is None:
            continue
        got = _get(bw, path)
        ok = got == want if path.endswith(".status") else (_interval(got) and _sign_ok(got, want))
        if not ok:
            miss("certificate", f"box-wide {path} {got}, stated {want} (why no box-wide refutation applies)")


def _extras(c, v, oc, st, extras):
    """What the run returned beyond the graded set: reported, never a miss."""
    d = c["detail"]
    oc_ = oc or {}
    cert = v.get("certificate") if isinstance(v.get("certificate"), dict) else {}
    if c["call"] == "stable":
        extras.append(f"route {v.get('route')!r}, box label {cert.get('box')!r}")
        ss = _get(st, "certificate.conditions")
        if isinstance(ss, dict):
            extras.append("statuses " + ", ".join(f"{k} {(x or {}).get('status')}" for k, x in ss.items())
                          + f"; failed_first {_get(st, 'certificate.failed_first')!r}, undecided_before "
                            f"{_get(st, 'certificate.undecided_before')!r}")
        bw = _get(cert, "box_wide.certificate.conditions")
        if isinstance(bw, dict) and v.get("route") != "box_wide":
            extras.append("box-wide: " + ", ".join(f"{k} {(x or {}).get('status')}" for k, x in bw.items()))
    if oc_:
        method = oc_.get("method") or oc_.get("kind")
        box, conds = oc_.get("box"), oc_.get("conditions")
        parts_ = [f"order certificate {method!r}"]
        if "n" not in d and isinstance(box, dict):
            parts_.append(f"n = {len(box)}")
        if "m" not in d and "condition_count" not in d and isinstance(conds, list):
            parts_.append(f"m = {len(conds)}")
        if isinstance(oc_.get("fixed"), dict):
            parts_.append(f"free {oc_.get('free')}, fixed set {sorted(oc_['fixed'])}")
        if "witness_point" not in d and isinstance(oc_.get("witness"), dict):
            parts_.append(f"witness {oc_['witness']}")
        extras.append("; ".join(parts_))
        if "report_fixed_contains" in d:
            n = d["report_fixed_contains"]
            fx = oc_.get("fixed") if isinstance(oc_.get("fixed"), dict) else {}
            extras.append(f"{n} {'is' if n in fx else 'is NOT'} in the fixed set (recorded, not graded)")
    if "witness_search" not in d and "points_tried" not in d and v.get("witness_search"):
        extras.append(f"witness_search {v['witness_search']}")
    if c["call"] == "order" and v.get("verdict") == "REFUTED" and oc_.get("condition") \
            and oc_.get("condition") not in d.get("values", {}):
        extras.append(f"no exact value stated for {oc_['condition']}: its enclosure {oc_.get('enclosure')} is "
                      "reported, not graded")
    for path, what in d.get("report", {}).items():
        extras.append(f"{path} = {_get(_get(st, 'certificate') or {}, path)} ({what})")


# ---------------------------------------------------------------- a run


def grade_run(run: dict) -> dict:
    records = {r["id"]: r for r in run.get("claims", [])}
    ids = [r["id"] for r in run.get("claims", [])]
    notes = []
    if ids != [c["id"] for c in ladder.CLAIMS]:
        notes.append("the run file's claims are not the ladder's 41 claims in the registered order "
                     f"({len(ids)} recorded)")
    if run.get("entry") != ladder.ENTRY:
        notes.append(f"the run names entry {run.get('entry')!r}, not {ladder.ENTRY}")
    grades = [grade_claim(c, records.get(c["id"]), records) for c in ladder.CLAIMS]
    by_type: dict[str, int] = {}
    for g in grades:
        for t in sorted({m["type"] for m in g["misses"]}):
            by_type[t] = by_type.get(t, 0) + 1
    totals = {"claims": len(grades), "hits": sum(g["result"] == "HIT" for g in grades),
              "misses": sum(g["result"] == "MISS" for g in grades), "claims_missed_by_type": by_type,
              "rows": len(ladder.ROWS),
              "rows_all_hit": sum(all(g["result"] == "HIT" for g in grades if g["row"] == r) for r in ladder.ROWS)}
    return {"entry": ladder.ENTRY, "clarification": CLARIFY, "run": run.get("run"), "notes": notes,
            "totals": totals, "claims": grades}


def _cell(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def render_md(g: dict) -> str:
    t = g["totals"]
    lines = [f"# ikraw ladder, run {g['run']}: grades", "",
             f"Entry: {g['entry']}; clarification: {g['clarification']}. Miss rule: (j) as clarified, implemented in "
             f"benchmark/ikraw/grade_ladder.py. Generated from out/run_{g['run']}.json by grade_ladder.py "
             "(deterministic).", "",
             f"**{t['hits']} hits, {t['misses']} miss{'' if t['misses'] == 1 else 'es'} in {t['claims']} claims** "
             f"({t['rows_all_hit']} of "
             f"{t['rows']} rows with every claim a hit).", ""]
    if t["claims_missed_by_type"]:
        lines += ["Claims missed, by miss type (a claim can count under several):", ""]
        lines += [f"- {k}: {n}" for k, n in sorted(t["claims_missed_by_type"].items())]
        lines.append("")
    if g["notes"]:
        lines += ["Notes:", ""] + [f"- {n}" for n in g["notes"]] + [""]
    lines += ["## Every claim (run order)", "", "| # | claim | call | expected | actual | result | why |",
              "|---|---|---|---|---|---|---|"]
    for i, c in enumerate(g["claims"], 1):
        call = (f"order({c['input']}, p={c['p']}" if c["call"] == "order"
                else f"stable({c['input']}, p={c['p']}, {c['kind']}") + ("" if c["witness"] else ", witness=False") + ")"
        exp = c["expected"] + (f" ({' or '.join(c['expected_conditions'])})" if c["expected_conditions"] else "") \
            + (f", route ({c['expected_route']})" if c["expected_route"] else "")
        act = f"{c['actual']}" + (f" ({c['named']})" if c["named"] else "") \
            + (f", route ({c['route']})" if c["route"] and c["actual"] == "VERIFIED" else "") \
            + (f", refusal by {c['refusal_form']}" if c["refusal_form"] else "")
        why = "; ".join(f"{m['type']}: {m['detail']}" for m in c["misses"])
        lines.append(f"| {i} | {c['id']} | {_cell(call)} | {_cell(exp)} | {_cell(act)} | {c['result']} | "
                     f"{_cell(why)} |")
    lines += ["", "## Reasons (full text, every claim)", ""]
    lines += [f"- {c['id']}: {_cell(c['reason']) if c['reason'] is not None else '(none)'}" for c in g["claims"]]
    extras = [(c["id"], x) for c in g["claims"] for x in c["extras"]]
    if extras:
        lines += ["", "## Extras (reported, not graded)", ""] + [f"- {i}: {_cell(x)}" for i, x in extras]
    return "\n".join(lines) + "\n"


def grade_file(n: int, out_dir: Path = OUT_DIR, write: bool = True) -> dict:
    path = Path(out_dir) / f"run_{n}.json"
    g = grade_run(json.loads(path.read_text(encoding="utf-8")))
    if write:
        (Path(out_dir) / f"GRADES_run{n}.json").write_text(json.dumps(g, indent=1) + "\n", encoding="utf-8")
        (Path(out_dir) / f"GRADES_run{n}.md").write_text(render_md(g), encoding="utf-8")
    return g


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args(argv)
    g = grade_file(a.run, a.out, write=not a.stdout)
    if a.stdout:
        print(render_md(g), end="")
    else:
        t = g["totals"]
        print(f"{t['hits']} hits, {t['misses']} misses in {t['claims']} claims")


if __name__ == "__main__":
    main()
