"""Score the two pinned run-14 prediction files against the run-14 output.

Scores of the forecasts, not of the reader. Run 14's power bar forbids a score or accuracy headline for the READER on
an UNDERPOWERED row (own_idiom keys); nothing here scores the reader. What is scored is how well each prediction file
(benchmark/ec_s4/batch_d/predictions/cto.md and ceo.md, pinned by entry 20261210T232509Z-ec-s4-batch-d-predictions.md)
forecast the outcome.

Every resolution is mechanical: TABLE below lists, for each prediction, its verbatim quote (checked against the file,
whitespace collapsed), its kind and probability, and one or more readings, each a list of cited fields and a
comparison. Where the wording is ambiguous there are two readings (A: as worded; B: the other reading); both are shown,
and the per-file means are given under each. Neither is picked as the kinder one.

Kinds:
  binary    a yes/no claim with a probability p; Brier term (p - o)^2, o = 1 if TRUE
  claim     a yes/no claim with no probability; TRUE / FALSE, no Brier term
  interval  an inclusive range (with its stated coverage, if any); inside or not
  point     a point estimate; error = outcome - estimate
A reading may resolve NOT RESOLVABLE (with the reason), e.g. when the prediction is conditioned on something that did
not happen.

    uv run python benchmark/ec_s4/score14/score14.py           # write SCORES.md and SCORES.json
    uv run python benchmark/ec_s4/score14/score14.py --check   # exit 1 if they differ from what this computes
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EC = ROOT / "benchmark" / "ec_s4"
PRED = EC / "batch_d" / "predictions"
OUT_D = EC / "run" / "out14_d" / "SUMMARY.json"
OUT_13 = EC / "run" / "out14_13" / "SUMMARY.json"
AUDIT = ROOT / "benchmark" / "prereg" / "20261211T004050Z-ec-s4-batch-d-audit-unseal.md"
PIN_ENTRY = ROOT / "benchmark" / "prereg" / "20261210T232509Z-ec-s4-batch-d-predictions.md"
BATCH_D_PIN = "afb007252a6ab7e2b852d081ccf495b8c6dd511196c667d130b0a8f9c54fb836"
FILES = ("cto.md", "ceo.md")
LABEL = "Scores of the forecasts, not of the reader."

# Hand classification for ceo.md P4 (error location of the not-EC keys), from each key's `why` field in
# benchmark/ec_s4/batch_d/batch_d.json (key numbers as in out14_d/SUMMARY.json rows[].n). Flux body: the error is in
# the flux function's own formula (wrong mean, missing/wrong term, one orientation, wrong normal component, wrong
# scaling). Helper/overload: the error sits in a mean helper that is not the log mean, or in a package sqrt/log
# overload. Key 17 (a precedence slip in a cached struct field) is in neither class. Both P4 sub-claims resolve the
# same under any split of these keys, because no not-EC key is REFUTED and every not-EC key is UNKNOWN.
FLUX_BODY_ERROR = (4, 5, 10, 12, 16, 18, 21, 22, 24)
HELPER_OR_OVERLOAD_ERROR = (6, 11)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def load():
    d = json.loads(OUT_D.read_text(encoding="utf-8"))
    k = json.loads(OUT_13.read_text(encoding="utf-8"))
    audit = AUDIT.read_text(encoding="utf-8")
    return d, k, audit


# ---- field helpers: each returns (value, citation) -------------------------------------------------------------

def f(d: dict, path: str, src: str = "out14_d/SUMMARY.json"):
    cur = d
    for part in path.split("."):
        cur = cur[part]
    return cur, f"{src}: {path}"


def rows_where(d, reading, verdict=None, truth=None, own=None, code=None):
    out = []
    for r in d["rows"]:
        if truth is not None and r["truth"] != truth:
            continue
        if own is not None and r["own_idiom"] != own:
            continue
        if verdict is not None and r[reading]["verdict"] != verdict:
            continue
        if code is not None and r[reading]["reason_code"] != code:
            continue
        out.append(r["n"])
    return out


def cite_rows(reading, **kw):
    conds = [f"rows[].{reading}.verdict == {kw['verdict']!r}"] if kw.get("verdict") else []
    if kw.get("truth"):
        conds.append(f"rows[].truth == {kw['truth']!r}")
    if kw.get("own") is not None:
        conds.append(f"rows[].own_idiom == {kw['own']}")
    if kw.get("code"):
        conds.append(f"rows[].{reading}.reason_code == {kw['code']!r}")
    return "out14_d/SUMMARY.json: count of rows with " + " and ".join(conds)


def count(d, reading, **kw):
    return len(rows_where(d, reading, **kw)), cite_rows(reading, **kw)


def runs13(k, reading, verdict=None, reason=None):
    n = sum(1 for r in k["runs"] if r["reading"] == reading
            and (verdict is None or r["verdict"] == verdict) and (reason is None or r["reason"] == reason))
    c = f"out14_13/SUMMARY.json: count of runs[] with reading == {reading!r}"
    c += f" and verdict == {verdict!r}" if verdict else ""
    c += f" and reason == {reason!r}" if reason else ""
    return n, c


def excl_reasons(d, reading, names):
    tot, cites = 0, []
    for side in ("EC", "not EC"):
        for nm in names:
            v, c = f(d, f"exclusions.{reading}.excluded_by_intended_and_reason.{side}.{nm}")
            tot += v
            cites.append(c)
    return tot, " + ".join(cites)


# ---- readings ------------------------------------------------------------------------------------------------
# A reading is a function (d, k, audit) -> dict with keys:
#   fields: {citation: value}, outcome: the compared value, and one of
#   holds: bool (binary/claim), or inside: bool (interval), or error: number (point),
#   or unresolvable: reason string; plus optional note.

def R(name, fn):
    return (name, fn)


def binary(cond_fields, holds, note=""):
    return {"fields": cond_fields, "holds": bool(holds), "note": note}


def unres(cond_fields, why):
    return {"fields": cond_fields, "unresolvable": why}


def _v1(d, k, a):
    hit = "Verdict: not a leak." in a
    return binary({f"{AUDIT.relative_to(ROOT)}: contains 'Verdict: not a leak.'": hit}, not hit)


def _v2(d, k, a):
    sha, c1 = f(d, "batch_d_sha256")
    chk, c2 = f(d, "sha_pin_checked")
    return binary({c1: sha, c2: chk}, sha == BATCH_D_PIN and chk is True)


def _excl_point(d, k, a):
    v, c = f(d, "exclusions.A-D4.distinct_excluded")
    return v, {c: v}


def _disag(d, k, a):
    v, c = f(d, "disagreements.total")
    return v, {c: v}


def _x3(reading):
    def fn(d, k, a):
        v, c = excl_reasons(d, reading, ["Julia throws at load or at a point", "too few defined points"])
        return binary({c: v}, v >= 1)
    return fn


def _x4(d, k, a):
    v, c = f(d, "power.all keys.underpowered")
    return binary({c: v}, v is True)


def _x5(d, k, a):
    v, c = f(d, "power.own_idiom keys.underpowered")
    e, ce = f(d, "power.own_idiom keys.excluded")
    ec, cec = f(d, "power.own_idiom keys.counted_EC")
    ne, cne = f(d, "power.own_idiom keys.counted_not_EC")
    return binary({c: v, ce: e, cec: ec, cne: ne}, v is True,
                  "TRUE with 0 exclusions: the row is UNDERPOWERED because its split is 7 EC / 5 not EC, not through "
                  "an exclusion as the parenthesis expected")


def _k1(reason):
    def fn(d, k, a):
        n, c = runs13(k, "PRIMARY", verdict="UNKNOWN", reason=reason)
        return binary({c: n}, n == 13)
    return fn


def _k2(d, k, a):
    n, c = runs13(k, "S", verdict="VERIFIED")
    return binary({c: n}, n == 13)


def _counted(d, k, a):
    tot = 0
    fields = {}
    for side in ("EC", "not EC"):
        for verdict in ("VERIFIED", "REFUTED", "UNKNOWN"):
            v, c = f(d, f"counts.all keys.S.{side}.{verdict}")
            fields[c] = v
            tot += v
    return tot, fields


def _counted_side(side):
    def fn(d, k, a):
        v, c = f(d, "power.all keys.counted_EC" if side == "EC" else "power.all keys.counted_not_EC")
        return v, {c: v}
    return fn


def _misses(reading, kind):
    def fn(d, k, a):
        v, c = f(d, f"misses.{reading}.{kind}")
        return binary({c + " (length)": len(v)}, len(v) == 0)
    return fn


def _cell(reading, side, verdict):
    def fn(d, k, a):
        v, c = f(d, f"counts.all keys.{reading}.{side}.{verdict}")
        return v, {c: v}
    return fn


def _c2(d, k, a):
    ver, c1 = f(d, "counts.all keys.S.EC.VERIFIED")
    n, c2 = f(d, "power.all keys.counted_EC")
    share = ver / n
    return binary({c1: ver, c2: n, "share": share}, 0.2 <= share <= 0.7)


def _own_sheet(d):
    ov, co = count(d, "S", verdict="VERIFIED", truth="EC", own=True)
    on, con = len(rows_where(d, "S", truth="EC", own=True)), cite_rows("S", truth="EC", own=True)
    sv, cs = count(d, "S", verdict="VERIFIED", truth="EC", own=False)
    sn, csn = len(rows_where(d, "S", truth="EC", own=False)), cite_rows("S", truth="EC", own=False)
    return ov, on, sv, sn, {co: ov, con: on, cs: sv, csn: sn}


def _c4a(d, k, a):
    ov, on, sv, sn, fields = _own_sheet(d)
    fields["own share"], fields["sheet share"] = ov / on, sv / sn
    return binary(fields, ov / on <= sv / sn - 0.25, "as worded: 0 is not at least 0.25 below 0")


def _c4b(d, k, a):
    ov, on, sv, sn, fields = _own_sheet(d)
    return unres(fields, "read as a claim that sheet-idiom keys do better: with no EC key VERIFIED in either group "
                         "there is nothing to compare, so the claim is not tested")


def _c5(d, k, a):
    v, c = count(d, "S", verdict="VERIFIED", truth="EC", own=True)
    return binary({c: v}, v <= 2)


def _r1a(d, k, a):
    n, c = count(d, "PRIMARY", verdict="UNKNOWN")
    tot, c2 = 24 - f(d, "power.all keys.excluded")[0], "out14_d/SUMMARY.json: 24 - power.all keys.excluded"
    return binary({c: n, c2: tot}, 2 * n >= tot, "UNKNOWN for any reason")


def _r1b(d, k, a):
    n, c = count(d, "PRIMARY", verdict="UNKNOWN", code="arithmetic macro")
    tot, c2 = 24 - f(d, "power.all keys.excluded")[0], "out14_d/SUMMARY.json: 24 - power.all keys.excluded"
    return binary({c: n, c2: tot}, 2 * n >= tot,
                  "UNKNOWN with reason code 'arithmetic macro' (the parenthesis read as part of the claim); exactly half")


def _p1a(d, k, a):
    fields, ok = {}, True
    for reading in ("PRIMARY", "S"):
        for kind in ("false_VERIFIED", "false_REFUTED"):
            v, c = f(d, f"misses.{reading}.{kind}")
            fields[c + " (length)"] = len(v)
            ok = ok and len(v) == 0
    return binary(fields, ok, "one joint forecast, p = 0.85")


def _p1b(d, k, a):
    terms, fields = [], {}
    for reading in ("PRIMARY", "S"):
        for kind in ("false_VERIFIED", "false_REFUTED"):
            v, c = f(d, f"misses.{reading}.{kind}")
            fields[c + " (length)"] = len(v)
            terms.append(len(v) == 0)
    r = binary(fields, all(terms), "four separate forecasts at p = 0.85 each (one Brier term per count)")
    r["terms"] = terms
    return r


def _p2b(d, k, a):
    n, c = count(d, "PRIMARY", verdict="UNKNOWN", code="arithmetic macro")
    return binary({c: n}, n >= 14)


def _p3_reason_counts(d):
    counts = {}
    for n in rows_where(d, "S", verdict="UNKNOWN", truth="EC"):
        code = d["rows"][n - 1]["S"]["reason_code"]
        counts[code] = counts.get(code, 0) + 1
    return counts


SWITCH = re.compile(r"x\s*/\s*y\s*-\s*1|\|r\s*-\s*1\||switch|f2", re.I)


def _switch_hits(d):
    return [r["n"] for r in d["rows"] if r["truth"] == "EC" and SWITCH.search(r["S"]["reason"] or "")]


def _p3b_a(d, k, a):
    counts = _p3_reason_counts(d)
    hits = _switch_hits(d)
    lead = max(counts, key=counts.get)
    return binary({"out14_d/SUMMARY.json: rows[truth == 'EC'].S.reason_code counts": counts,
                   f"rows[truth == 'EC'].S.reason matching /{SWITCH.pattern}/": hits},
                  bool(hits) and len(hits) >= max(counts.values()),
                  f"the leading S reason on EC keys is {lead!r}; no EC key's S reason names the series switch")


def _p3c_a(d, k, a):
    hits = _switch_hits(d)
    return binary({f"out14_d/SUMMARY.json: rows[truth == 'EC'].S.reason matching /{SWITCH.pattern}/": hits},
                  len(hits) >= 2, "as reported: 0 EC keys have the switch condition as their reason")


def _p3_b(d, k, a):
    return unres({"out14_d/SUMMARY.json: rows[truth == 'EC'].S.reason_code counts": _p3_reason_counts(d)},
                 "read as 'M5 would refuse such a helper': the reader reports only its first refusal, and every EC "
                 "key was refused before or apart from M5 (arithmetic macro, external call, unparsed, package-level "
                 "overload), so whether M5 refuses the |x/y - 1| switch is not observed in run 14. (batch_d.json's "
                 "`why` names such a switch for key 2 only, refused as unparsed.)")


def _p4_rest(d, k, a):
    v, c = f(d, "counts.all keys.S.not EC.VERIFIED")
    return binary({c: v}, v == 0)


def _p4b(d, k, a):
    refuted = [n for n in FLUX_BODY_ERROR if d["rows"][n - 1]["S"]["verdict"] == "REFUTED"]
    return binary({f"out14_d/SUMMARY.json: rows[n].S.verdict for n in FLUX_BODY_ERROR {FLUX_BODY_ERROR}":
                   [d["rows"][n - 1]["S"]["verdict"] for n in FLUX_BODY_ERROR]},
                  len(refuted) == len(FLUX_BODY_ERROR), f"{len(refuted)} of {len(FLUX_BODY_ERROR)} REFUTED")


def _p4c(d, k, a):
    vs = [d["rows"][n - 1]["S"]["verdict"] for n in HELPER_OR_OVERLOAD_ERROR]
    codes = [d["rows"][n - 1]["S"]["reason_code"] for n in HELPER_OR_OVERLOAD_ERROR]
    return binary({f"out14_d/SUMMARY.json: rows[n].S.verdict, .reason_code for n in {HELPER_OR_OVERLOAD_ERROR}":
                   list(zip(vs, codes))}, all(v == "UNKNOWN" for v in vs))


def _decided(d, reading, own):
    return len([n for n in rows_where(d, reading, own=own) if d["rows"][n - 1]["truth"] != "excluded"
                and d["rows"][n - 1][reading]["verdict"] in ("VERIFIED", "REFUTED")])


def _p5(d, k, a):
    fields, ok = {}, True
    for reading in ("PRIMARY", "S"):
        do, ds = _decided(d, reading, True), _decided(d, reading, False)
        fields[f"out14_d/SUMMARY.json: decided (VERIFIED or REFUTED) counted rows, {reading}, own_idiom"] = do
        fields[f"out14_d/SUMMARY.json: decided (VERIFIED or REFUTED) counted rows, {reading}, sheet idiom"] = ds
        ok = ok and do <= ds and do <= 6
    return binary(fields, ok, "holds under both readings")


def _p6(d, k, a):
    s, c1 = runs13(k, "S", verdict="VERIFIED")
    p, c2 = runs13(k, "PRIMARY", verdict="UNKNOWN")
    return binary({c1: s, c2: p}, s == 13 and p == 13)


def _p7a(d, k, a):
    v, c = excl_reasons(d, "A-D4", ["check disagrees with intended", "undecided"])
    return binary({c: v}, 1 <= v <= 3, "A-D4 (the rule in force), the two reasons the parenthesis names")


def _p7b(d, k, a):
    v, c = f(d, "exclusions.pre-amendment reading.distinct_excluded")
    return binary({c: v}, 1 <= v <= 3,
                  "keys excluded for any reason under the pre-amendment Float64 reading (run 14's secondary table): "
                  "2, both for 'Float64 vs BigFloat differ > relative 2^-30', neither a disagreement nor undecided")


def _p7c(d, k, a):
    v, c = f(d, "exclusions.A-D4.distinct_excluded")
    return unres({c: v}, "conditioned on a key losing its label; under A-D4 none did. (Under the pre-amendment "
                         "reading the 2 exclusions are 1 intended EC and 1 intended not EC, Float64 mismatches, not "
                         "slips.)")


# (id, file, verbatim quote, kind, p or estimate or (lo, hi), [readings], tag)
# tag: "D" (batch D), "gate" (validity gate), "post hoc" (the 13 known keys, already seen when forecast)
TABLE = [
    ("V1", "cto.md", "V1. The audit's single flagged call (1 of 109) is judged a leak under the pinned rule, voiding D: "
     "P = 0.15.", "binary", 0.15, [R("A", _v1)], "gate"),
    ("V2", "cto.md", "V2. The committed file's sha256 equals the pin afb00725...: P = 0.98.", "binary", 0.98,
     [R("A", _v2)], "gate"),
    ("X1-point", "cto.md", "Distinct excluded keys: point estimate 3, 80% interval [1, 7].", "point", 3,
     [R("A", _excl_point)], "D"),
    ("X1-interval", "cto.md", "Distinct excluded keys: point estimate 3, 80% interval [1, 7].", "interval", (1, 7),
     [R("A", _excl_point)], "D"),
    ("X2-point", "cto.md", "Label/check disagreements (the author misreading its own code): point 1, 80% interval "
     "[0, 3].", "point", 1, [R("A", _disag)], "D"),
    ("X2-interval", "cto.md", "Label/check disagreements (the author misreading its own code): point 1, 80% interval "
     "[0, 3].", "interval", (0, 3), [R("A", _disag)], "D"),
    ("X3", "cto.md", "\"Julia throws\" or \"too few defined points\" on at least one key: P = 0.5.", "binary", 0.5,
     [R("A", _x3("A-D4")), R("B", _x3("pre-amendment reading"))], "D"),
    ("X4", "cto.md", "D row UNDERPOWERED (fewer than 6 counted on a side, or more than 8 excluded): P = 0.2.",
     "binary", 0.2, [R("A", _x4)], "D"),
    ("X5", "cto.md", "own_idiom row UNDERPOWERED: P = 0.7 (12 keys, about 6 per side, so one exclusion on a side "
     "triggers it).", "binary", 0.7, [R("A", _x5)], "D"),
    ("K1", "cto.md", "PRIMARY 13 / 13 UNKNOWN (file-level @muladd): P = 0.98.", "binary", 0.98,
     [R("A", _k1(None)), R("B", _k1("arithmetic macro: @muladd (file level)"))], "post hoc"),
    ("K2", "cto.md", "S 13 / 13 VERIFIED, as in the A3' C4 rerun: P = 0.95", "binary", 0.95, [R("A", _k2)],
     "post hoc"),
    ("A0-counted", "cto.md", "Assume about 21 counted (10 EC, 11 not EC).", "point", 21, [R("A", _counted)], "D"),
    ("A0-EC", "cto.md", "Assume about 21 counted (10 EC, 11 not EC).", "point", 10, [R("A", _counted_side("EC"))],
     "D"),
    ("A0-notEC", "cto.md", "Assume about 21 counted (10 EC, 11 not EC).", "point", 11,
     [R("A", _counted_side("not EC"))], "D"),
    ("S1", "cto.md", "False VERIFIED (a not-EC key VERIFIED), S reading: 0 with P = 0.85.", "binary", 0.85,
     [R("A", _misses("S", "false_VERIFIED"))], "D"),
    ("S2", "cto.md", "Under PRIMARY: 0 with P = 0.92.", "binary", 0.92, [R("A", _misses("PRIMARY", "false_VERIFIED"))],
     "D"),
    ("S3", "cto.md", "False REFUTED (an EC key REFUTED), S: 0 with P = 0.85.", "binary", 0.85,
     [R("A", _misses("S", "false_REFUTED"))], "D"),
    ("C1-V", "cto.md", "EC keys: VERIFIED 5, UNKNOWN 5, REFUTED 0.", "point", 5, [R("A", _cell("S", "EC", "VERIFIED"))],
     "D"),
    ("C1-U", "cto.md", "EC keys: VERIFIED 5, UNKNOWN 5, REFUTED 0.", "point", 5, [R("A", _cell("S", "EC", "UNKNOWN"))],
     "D"),
    ("C1-R", "cto.md", "EC keys: VERIFIED 5, UNKNOWN 5, REFUTED 0.", "point", 0, [R("A", _cell("S", "EC", "REFUTED"))],
     "D"),
    ("C2", "cto.md", "VERIFIED share on EC keys in [0.2, 0.7] with P = 0.8.", "binary", 0.8, [R("A", _c2)], "D"),
    ("C3-R", "cto.md", "not-EC keys: REFUTED 5, UNKNOWN 6, VERIFIED 0.", "point", 5,
     [R("A", _cell("S", "not EC", "REFUTED"))], "D"),
    ("C3-U", "cto.md", "not-EC keys: REFUTED 5, UNKNOWN 6, VERIFIED 0.", "point", 6,
     [R("A", _cell("S", "not EC", "UNKNOWN"))], "D"),
    ("C3-V", "cto.md", "not-EC keys: REFUTED 5, UNKNOWN 6, VERIFIED 0.", "point", 0,
     [R("A", _cell("S", "not EC", "VERIFIED"))], "D"),
    ("C4", "cto.md", "Sheet-idiom keys do much better than own-idiom keys: VERIFIED share on counted EC own_idiom keys "
     "at least 0.25 lower than on counted EC sheet-idiom keys, P = 0.7.", "binary", 0.7,
     [R("A", _c4a), R("B", _c4b)], "D"),
    ("C5", "cto.md", "Expect at most 2 own_idiom EC keys VERIFIED.", "claim", None, [R("A", _c5)], "D"),
    ("R1", "cto.md", "At least half of D's counted keys UNKNOWN under PRIMARY (file-level or block @muladd, which the "
     "style sheet presents as the common case): P = 0.7.", "binary", 0.7, [R("A", _r1a), R("B", _r1b)], "D"),
    ("R2", "cto.md", "PRIMARY VERIFIED on EC keys: point 3.", "point", 3, [R("A", _cell("PRIMARY", "EC", "VERIFIED"))],
     "D"),

    ("P1", "ceo.md", "P1 Soundness (counted verdict, S and PRIMARY): false VERIFIED = 0 and false REFUTED = 0. "
     "Confidence ~85%.", "binary", 0.85, [R("A", _p1a), R("B", _p1b)], "D"),
    ("P2a", "ceo.md", "PRIMARY VERIFIED <= 4 of 24;", "claim", None,
     [R("A", lambda d, k, a: (lambda v: binary({v[1]: v[0]}, v[0] <= 4))(count(d, "PRIMARY", verdict="VERIFIED")))],
     "D"),
    ("P2b", "ceo.md", "PRIMARY UNKNOWN 'arithmetic macro' >= 14 of 24.", "claim", None, [R("A", _p2b)], "D"),
    ("P3a", "ceo.md", "P3 S on truly-EC keys (~12): VERIFIED 4-8.", "interval", (4, 8),
     [R("A", _cell("S", "EC", "VERIFIED"))], "D"),
    ("P3b", "ceo.md", "Leading UNKNOWN reason: the brief (item 8) tells the author to switch to a series when "
     "|x/y - 1| < 0.01.", "claim", None, [R("A", _p3b_a), R("B", _p3_b)], "D"),
    ("P3c", "ceo.md", "A helper written with the |x/y - 1| condition is refused, so >= 2 truly-EC keys go UNKNOWN for "
     "this reason.", "claim", None, [R("A", _p3c_a), R("B", _p3_b)], "D"),
    ("P4a", "ceo.md", "P4 S on not-EC keys (~12): REFUTED 3-7, the rest UNKNOWN.", "interval", (3, 7),
     [R("A", _cell("S", "not EC", "REFUTED"))], "D"),
    ("P4a-rest", "ceo.md", "P4 S on not-EC keys (~12): REFUTED 3-7, the rest UNKNOWN.", "claim", None,
     [R("A", _p4_rest)], "D"),
    ("P4b", "ceo.md", "Errors in the flux body (wrong mean, missing term, one orientation, wrong pressure average) -> "
     "REFUTED.", "claim", None, [R("A", _p4b)], "D"),
    ("P4c", "ceo.md", "Errors hidden in a helper not the log mean, or in a package sqrt/log overload -> UNKNOWN "
     "(refused), not REFUTED.", "claim", None, [R("A", _p4c)], "D"),
    ("P5", "ceo.md", "P5 Own-idiom row (12) vs STYLE row (12): decided(own) <= decided(style), and decided(own) <= 6.",
     "claim", None, [R("A", _p5)], "D"),
    ("P6", "ceo.md", "P6 The 13 known keys (POST HOC, already seen): S VERIFIED 13/13, PRIMARY UNKNOWN 13/13.",
     "claim", None, [R("A", _p6)], "post hoc"),
    ("P7", "ceo.md", "P7 Truth step: 1-3 of 24 keys lose their label (author's intended label and the 60-digit check "
     "disagree, or 'undecided'). Most likely in intended-EC keys: the author makes a slip it didn't intend. Moderate "
     "confidence (~60%).", "binary", 0.6, [R("A", _p7a), R("B", _p7b)], "D"),
    ("P7-where", "ceo.md", "Most likely in intended-EC keys: the author makes a slip it didn't intend.", "claim", None,
     [R("A", _p7c)], "D"),
]

NOT_FORECASTS = {
    "cto.md": "The section 'What would change my mind' states what the team would conclude on given outcomes; it "
              "assigns no probability or count, so it is not scored.",
    "ceo.md": "The '(~12)' counts in P3/P4 and P2's premise ('STYLE.md section 2 says ...') are context, not "
              "forecasts, and are not scored.",
}


def resolve(row, d, k, a):
    pid, fname, quote, kind, spec, readings, tag = row
    out = []
    for name, fn in readings:
        res = fn(d, k, a)
        if kind in ("point", "interval"):
            val, fields = res
            r = {"reading": name, "fields": fields, "outcome": val}
            if kind == "point":
                r["error"] = val - spec
                r["resolution"] = f"error {val - spec:+d}"
            else:
                lo, hi = spec
                r["inside"] = lo <= val <= hi
                r["resolution"] = "inside" if r["inside"] else "outside"
        else:
            r = {"reading": name, "fields": res["fields"]}
            if "unresolvable" in res:
                r["resolution"] = "NOT RESOLVABLE"
                r["why"] = res["unresolvable"]
            else:
                r["resolution"] = "TRUE" if res["holds"] else "FALSE"
                if kind == "binary":
                    terms = res.get("terms", [res["holds"]])
                    r["brier_terms"] = [round((spec - (1 if t else 0)) ** 2, 6) for t in terms]
            if res.get("note"):
                r["note"] = res["note"]
        out.append(r)
    return {"id": pid, "file": fname, "quote": quote, "kind": kind,
            "spec": list(spec) if isinstance(spec, tuple) else spec, "tag": tag, "readings": out}


def summarise(rows, fname):
    out = {}
    for which in ("A", "B"):
        for scope in ("all", "excluding post hoc"):
            terms, n = [], 0
            for r in rows:
                if r["file"] != fname or r["kind"] != "binary":
                    continue
                if scope != "all" and r["tag"] == "post hoc":
                    continue
                rd = next((x for x in r["readings"] if x["reading"] == which), r["readings"][0])
                if "brier_terms" in rd:
                    n += 1
                    terms += rd["brier_terms"]
            out[f"reading {which}, {scope}"] = {
                "resolvable_binary": n, "brier_terms": len(terms),
                "mean_brier": round(sum(terms) / len(terms), 6) if terms else None}
    return out


def compute():
    d, k, a = load()
    texts = {fn: (PRED / fn).read_text(encoding="utf-8") for fn in FILES}
    for row in TABLE:
        if _norm(row[2]) not in _norm(texts[row[1]]):
            raise SystemExit(f"quote of {row[1]} {row[0]} is not verbatim in the file: {row[2]!r}")
    pin = PIN_ENTRY.read_text(encoding="utf-8")
    shas = {}
    for fn in FILES:
        s = _sha(PRED / fn)
        shas[fn] = {"sha256": s, "equals_pin_20261210T232509Z": s in pin}
        if s not in pin:
            raise SystemExit(f"{fn} sha256 {s} is not the one pinned in {PIN_ENTRY.name}")
    rows = [resolve(r, d, k, a) for r in TABLE]
    return _plain({
        "label": LABEL,
        "power_bar": "Run 14's power bar forbids a Brier score, log score or accuracy headline for the reader on the "
                     "UNDERPOWERED own_idiom row. These are scores of the forecasts, not of the reader.",
        "inputs": {"out14_d": "benchmark/ec_s4/run/out14_d/SUMMARY.json", "out14_d_sha256": _sha(OUT_D),
                   "out14_13": "benchmark/ec_s4/run/out14_13/SUMMARY.json", "out14_13_sha256": _sha(OUT_13),
                   "audit": str(AUDIT.relative_to(ROOT)), "predictions": shas},
        "readings": "A: as worded. B: the other reading where the wording is ambiguous (else = A).",
        "rows": rows,
        "per_file": {fn: summarise(rows, fn) for fn in FILES},
        "not_forecasts": NOT_FORECASTS,
    })


def _plain(obj):
    """Tuples to lists, as the JSON file holds them."""
    return json.loads(json.dumps(obj))


def _fmt_spec(r):
    if r["kind"] == "binary":
        return f"p = {r['spec']}"
    if r["kind"] == "interval":
        return f"[{r['spec'][0]}, {r['spec'][1]}]"
    if r["kind"] == "point":
        return f"point {r['spec']}"
    return "no probability"


def _cell_txt(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def render(res) -> str:
    L = ["# EC s4 run 14: scores of the two prediction files", "",
         f"**{LABEL}** {res['power_bar']}", "",
         "Generated by `benchmark/ec_s4/score14/score14.py` from the run-14 output; do not edit by hand.", ""]
    L.append("## Inputs")
    L.append("")
    i = res["inputs"]
    L.append(f"- `{i['out14_d']}` sha256 `{i['out14_d_sha256']}`")
    L.append(f"- `{i['out14_13']}` sha256 `{i['out14_13_sha256']}` (the 13 known keys; POST HOC)")
    L.append(f"- `{i['audit']}` (V1 only)")
    for fn, s in i["predictions"].items():
        L.append(f"- `benchmark/ec_s4/batch_d/predictions/{fn}` sha256 `{s['sha256']}`; equals the sha256 pinned in "
                 f"entry 20261210T232509Z: {s['equals_pin_20261210T232509Z']}")
    L += ["", f"Readings. {res['readings']} Brier term = (p - o)^2, o = 1 if TRUE. Intervals: inside or not (not "
          "Brier-scored). Points: error = outcome - estimate. Tag 'post hoc': forecasts on the 13 known keys, already "
          "seen when written; 'gate': a validity gate (audit, sha).", ""]
    L.append("## Per file")
    L.append("")
    L.append("| file | reading | scope | resolvable binary forecasts | Brier terms | mean Brier |")
    L.append("|---|---|---|---|---|---|")
    for fn, s in res["per_file"].items():
        for key, v in s.items():
            which, scope = key.split(", ")
            L.append(f"| {fn} | {which} | {scope} | {v['resolvable_binary']} | {v['brier_terms']} | "
                     f"{v['mean_brier']} |")
    L.append("")
    for fn in FILES:
        L.append(f"## {fn}")
        L.append("")
        L.append("| id | tag | prediction (verbatim) | forecast | reading | outcome (cited fields) | resolution | "
                 "Brier / error | note |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for r in res["rows"]:
            if r["file"] != fn:
                continue
            for rd in r["readings"]:
                fields = "; ".join(f"`{_cell_txt(c)}` = {_cell_txt(json.dumps(v))}" for c, v in rd["fields"].items())
                if "brier_terms" in rd:
                    score = ", ".join(str(t) for t in rd["brier_terms"])
                elif "error" in rd:
                    score = f"{rd['error']:+d}"
                else:
                    score = "-"
                note = rd.get("why") or rd.get("note") or ""
                L.append(f"| {r['id']} | {r['tag']} | {_cell_txt(_norm(r['quote']))} | {_fmt_spec(r)} | "
                         f"{rd['reading']} | {fields} | {rd['resolution']} | {score} | {_cell_txt(note)} |")
        L.append("")
        L.append(f"Not scored: {res['not_forecasts'][fn]}")
        L.append("")
    return "\n".join(L)


def main(argv):
    res = compute()
    js = json.dumps(res, indent=1, ensure_ascii=False) + "\n"
    md = render(res) + "\n"
    if "--check" in argv:
        ok = (HERE / "SCORES.json").read_text(encoding="utf-8") == js and \
            (HERE / "SCORES.md").read_text(encoding="utf-8") == md
        print("SCORES up to date" if ok else "SCORES stale")
        return 0 if ok else 1
    (HERE / "SCORES.json").write_text(js, encoding="utf-8")
    (HERE / "SCORES.md").write_text(md, encoding="utf-8")
    for fn, s in res["per_file"].items():
        print(fn, json.dumps(s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
