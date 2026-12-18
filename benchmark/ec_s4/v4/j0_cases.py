"""J0's results counted in CASES: a case is (set, key id), the unit the papers count; a (case, reader stack) verdict
row appears in the papers only in brackets. Read-only on two committed records:

- out/j0/j0_results.json: J0 applied retroactively to every recorded yes (groups 'yes' and 'blind1') and to the
  yeses the papers cite as false (groups 'cited_false:*', a view on the same keys).
- out/r2_stored/run/j0/gated.json (with out/r2_stored/run/a4.jsonl): round 2, stored, J0 on every yes of the
  regenerated, stored round-2 cases. Optional: the round-2-stored keys are left out when it is absent.

    uv run python benchmark/ec_s4/v4/j0_cases.py          # prints every count, cases with rows in brackets

papers/scheme-claims/paper_numbers.py::ec_j0 prints its case numbers from counts(); tests/test_ec_s4_v4_j0_cases.py
pins them. Key ids are not unique across sets (the same id names different cases in different sets), so a case is
always the pair; counting by id alone is reported once, as a warning against it.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
J0_RESULTS = OUT / "j0" / "j0_results.json"
R2S = OUT / "r2_stored"
R2S_GATED = R2S / "run" / "j0" / "gated.json"
R2S_A4 = R2S / "run" / "a4.jsonl"
YES = ("VERIFIED", "VERIFIED-UNDER")
# The rows whose fragment does not load as written (labelled so by the J0 prereg entries after the RECORD; the label
# is the team's, the outcome is the run's): 12 `@load_preference` and 2 `@muladd` (the macro rerun), 3 `MyVec`, and
# blind1 B07's 2 `@muladd`. Each is checked here to be a load failure with UndefVarError for that name.
NO_LOAD = (("a3prime", "c2_pref_bool_default", "@load_preference"),
           ("a3prime", "pref_default_selects_true_sqrt", "@load_preference"),
           *(("c3", f"pref_ok_{i}", "@load_preference") for i in range(5)),
           ("frozen-toys", "euler_1d_muladd.jl:flux_ranocha:S", "@muladd"),
           ("a3prime", "lnmean_promote_forward", "MyVec"), ("c3", "lm_ok_11", "MyVec"),
           ("blind1", "B07", "@muladd"))
# the toy sets written to find faults, whose Julia records give a false-yes count before J0
FALSE_SETS = ("f5", "a7", "blind1")
# J0 refusal reasons, grouped as the papers name them
REASON = {"differential": "differential", "no points": "no points", "too few points": "too few points"}
# round 2, stored: the systems J0's driver has no point builder for (J0: 'no points')
NO_POINT_SYSTEMS = ("euler2d", "euler3d", "swe1d", "swe2d")
DEPOT = "20261212T101500Z"      # the depot-correction entry: rows J0 run 1 refused for the environment alone


def _kept(r) -> bool:
    return r["j0_verdict"] in YES


def _reason(r) -> str:
    x = r["j0_reason"].removeprefix("J0: ")
    return "threw" if x.startswith("threw ") else REASON.get(x, x)


def _cases(rows) -> dict:
    c = collections.defaultdict(list)
    for r in rows:
        c[(r["set"], r["id"])].append(r)
    return dict(c)


def _n(rows) -> tuple[int, int]:
    """(cases, rows)"""
    return len(_cases(rows)), len(rows)


def retro(path: Path = J0_RESULTS) -> dict:
    """J0 applied retroactively (out/j0/j0_results.json), in cases with the rows alongside."""
    d = json.loads(path.read_text(encoding="utf-8"))
    rows = d["rows"]
    yes = [r for r in rows if r["group"] in ("yes", "blind1") and r["verdict"] in YES]
    cases = _cases(yes)
    # a case is kept or refused as a whole: no case is kept in one stack and refused in another
    split = [k for k, v in cases.items() if len({_kept(r) for r in v}) > 1]
    assert not split, split
    kept = {k: v for k, v in cases.items() if _kept(v[0])}
    r2 = {k: v for k, v in cases.items() if k[0].startswith("r2")}
    assert all(r["j0_reason"] == "J0: not materialisable" for v in r2.values() for r in v)
    rest = {k: v for k, v in cases.items() if k not in r2}
    rest_kept = {k: v for k, v in rest.items() if k in kept}
    rest_ref = {k: v for k, v in rest.items() if k not in kept}
    # one first reason per refused case (the stacks agree on it)
    reasons = {k: {_reason(r) for r in v} for k, v in rest_ref.items()}
    assert all(len(x) == 1 for x in reasons.values()), [k for k, x in reasons.items() if len(x) > 1]
    by_reason = collections.Counter(next(iter(x)) for x in reasons.values())
    by_reason_rows = collections.Counter(_reason(r) for v in rest_ref.values() for r in v)
    kept_how = collections.Counter(
        "both" if len({r["j0_verdict"] for r in v}) > 1 else v[0]["j0_verdict"] for v in rest_kept.values())
    ids = collections.Counter(k[1] for k in cases)
    # false yes before J0, from each toy's Julia record (none is kept after J0)
    false = {s: [r for r in yes if r["set"] == s and r["false_yes_before"]] for s in FALSE_SETS}
    assert {r["set"] for r in yes if r["false_yes_before"]} == set(FALSE_SETS)
    assert not any(r["false_yes_after"] for r in yes)
    assert all(not _kept(r) for v in false.values() for r in v)
    kept_in = {s: [r for v in rest_kept.values() for r in v if r["set"] == s] for s in FALSE_SETS}
    noload = []
    for st, i, name in NO_LOAD:
        got = [r for r in yes if (r["set"], r["id"]) == (st, i)]
        assert got and all(r["julia_outcome"] == "failed to load" and r["j0_reason"] == "J0: threw UndefVarError"
                           and f"`{name}` not defined" in r["j0_detail"] for r in got), (st, i)
        noload += got
    depot = [r for r in yes if DEPOT in r["julia_env_source"]]
    assert depot and all(_kept(r) for r in depot)
    notec = [r for v in kept.values() for r in v if r["own_julia_ec"] != "EC"]
    assert sorted(f"{r['set']} {r['id']} ({r['stack']})" for r in notec) == sorted(
        d["summary"]["kept_but_own_julia_not_ec"])
    cited_all = [r for r in rows if r["group"].startswith("cited_false")]
    cited = [r for r in cited_all if r["verdict"] in YES]
    cited_kept = [r for r in cited if _kept(r)]
    cited_ref = [r for r in cited if not _kept(r)]
    cited_ec = [r for r in cited_ref if r["j0_verdict"] == "UNKNOWN" and r["own_julia_ec"] == "EC"]
    assert all(r["j0_reason"] == "J0: no exact value" for r in cited_ec)
    # per set, cases with a yes before and after J0 (outside round 2)
    sets = sorted({k[0] for k in rest})
    per_set = {s: (sum(k[0] == s for k in rest), sum(k[0] == s for k in rest_kept)) for s in sets}
    return {
        "yes": _n([r for v in cases.values() for r in v]), "kept": _n([r for v in kept.values() for r in v]),
        "refused": _n([r for k, v in cases.items() if k not in kept for r in v]),
        "r2": _n([r for v in r2.values() for r in v]),
        "rest": _n([r for v in rest.values() for r in v]), "rest kept": _n([r for v in rest_kept.values() for r in v]),
        "rest refused": _n([r for v in rest_ref.values() for r in v]),
        "kept verified only": kept_how["VERIFIED"], "kept under only": kept_how["VERIFIED-UNDER"],
        "kept both": kept_how["both"],
        **{f"reason {x}": (by_reason[x], by_reason_rows[x]) for x in ("threw", "differential", "no points",
                                                                       "too few points")},
        "ids with a yes": len(ids), "ids kept": len({k[1] for k in kept}),
        "ids in several sets": sum(1 for v in ids.values() if v > 1),
        **{f"false {s}": _n(false[s]) for s in FALSE_SETS},
        "false": _n([r for v in false.values() for r in v]),
        "false after": len({(r["set"], r["id"]) for r in yes if r["false_yes_after"]}),
        **{f"kept {s}": _n(kept_in[s]) for s in FALSE_SETS},
        "no load": _n(noload), "depot": _n(depot), "kept not ec": _n(notec),
        "cited cases": len(_cases(cited_all)), "cited": _n(cited), "cited kept": _n(cited_kept),
        "cited kept names": sorted(f"{r['set']} {r['id']} ({r['stack']})" for r in cited_kept),
        "cited refused": _n(cited_ref), "cited ec refused": _n(cited_ec),
        "over refusals": d["summary"]["over_refusals"],
        "per set": per_set,
        "moved": [(s, b, a) for s, (b, a) in per_set.items() if b != a],
        "same sets": sum(1 for b, a in per_set.values() if b == a),
    }


def r2_stored(gated: Path = R2S_GATED, a4: Path = R2S_A4) -> dict | None:
    """Round 2, stored (out/r2_stored/): J0 on every yes of the regenerated, stored cases, in cases. None if the run
    is not on record."""
    if not gated.exists():
        return None
    g = json.loads(gated.read_text(encoding="utf-8"))
    assert all(r["verdict_run"] in YES for r in g)
    cases = _cases(g)
    stacks = collections.Counter(r["stack"] for r in g)
    # the same cases under every reader stack, and J0's outcome is the same on each
    assert len(set(stacks.values())) == 1 and all(len(v) == len(stacks) for v in cases.values())
    # (kept or not, reason): a kept case is VERIFIED in one stack and VERIFIED-UNDER in another on euler1d
    assert all(len({(r["j0"]["verdict"] in YES, r["j0"]["reason"]) for r in v}) == 1 for v in cases.values())
    kept = {k: v for k, v in cases.items() if v[0]["j0"]["verdict"] in YES}
    rest = {k: v for k, v in cases.items() if k not in kept}
    reason = collections.Counter(v[0]["j0"]["reason"] for v in rest.values())
    nopoints = {k for k, v in rest.items() if v[0]["j0"]["reason"] == "J0: no points"}
    assert {cases[k][0]["system"] for k in nopoints} == set(NO_POINT_SYSTEMS)
    normal = {k for k, v in rest.items() if v[0]["j0"]["reason"] == "J0: threw MethodError"}
    assert {cases[k][0]["system"] for k in normal} == {"burgers"}
    assert set(reason) == {"J0: no points", "J0: threw MethodError"}
    # a false yes among those checked: kept by J0 on a case whose generated truth is not EC
    false_checked = [k for k, v in kept.items() if v[0]["truth"] != "EC"]
    # the refutations lost to the series branch (not-EC cases the A4 stack now answers UNKNOWN 'series branch'): J0
    # gates yes verdicts only, so it checks none of them
    a4rows = [json.loads(line) for line in a4.read_text(encoding="utf-8").splitlines() if line.strip()]
    series = {(r["set"], r["id"]) for r in a4rows if r["truth"] != "EC" and r["verdict"] == "UNKNOWN"
              and (r["reason"] or "").startswith("series branch")}
    return {"yes": (len(cases), len(g)), "stacks": len(stacks), "kept": (len(kept), sum(map(len, kept.values()))),
            "untested": (len(rest), sum(map(len, rest.values()))), "no points": len(nopoints),
            "normal direction": len(normal), "false checked": len(false_checked),
            "series": len(series), "series checked": len(series & set(cases))}


# J0 reasons under which J0 ran no Julia on the case: untested, not refused on a check. Round 2, stored adds the
# normal-direction signature its driver does not call (J0: threw MethodError on burgers; harness fault, FAULTS row).
UNTESTED = {"not materialisable": "bytes not on record", "no points": "no point builder"}


def _julia_ec(r) -> bool:
    """Julia says entropy conservative: J0's own Float64 run at the points, or an earlier Julia record (EC or the
    reference flux), as j0_report.py's over-refusal rule reads them."""
    return r["own_julia_ec"] == "EC" or r["record_julia_label"] in ("EC", "reference")


def _split(rows) -> tuple[dict, dict]:
    """(over-refusals, untested) among refused yes rows, each {reason: (cases, rows)}. An over-refusal is a yes J0
    refuses although Julia (its own run, or an earlier record) says entropy conservative; untested (J0 ran no Julia
    on it) is kept apart and is never an over-refusal."""
    over, untested = collections.defaultdict(list), collections.defaultdict(list)
    for r in rows:
        x = _reason(r)
        if x in UNTESTED:
            untested[UNTESTED[x]].append(r)
        elif _julia_ec(r):
            over[x].append(r)
    return {k: _n(v) for k, v in over.items()}, {k: _n(v) for k, v in untested.items()}


def refusals(path: Path = J0_RESULTS, gated: Path = R2S_GATED) -> dict:
    """Over-refusals and untested yeses, per population the papers report and per J0 reason, in (cases, rows):
    'retroactive' (every recorded yes incl. blind1 and round 2's first run), 'cited' (the yeses faults 8 to 12 cite,
    in the stack each was cited in) and 'r2 stored' (round 2, stored)."""
    d = json.loads(path.read_text(encoding="utf-8"))
    ref = [r for r in d["rows"] if r["verdict"] in YES and not _kept(r)]
    pops = {"retroactive": [r for r in ref if r["group"] in ("yes", "blind1")],
            "cited": [r for r in ref if r["group"].startswith("cited_false")]}
    out = {}
    for name, rows in pops.items():
        over, untested = _split(rows)
        out[name] = {"over": over, "untested": untested,
                     "over names": sorted({f"{r['set']} {r['entry'] or r['id']}" for r in rows
                                           if _reason(r) not in UNTESTED and _julia_ec(r)})}
    # J0's over-refusal list in its own summary covers the retroactive population only
    assert sum(v[1] for v in out["retroactive"]["over"].values()) == d["summary"]["over_refusals"]
    if gated.exists():
        g = [r for r in json.loads(gated.read_text(encoding="utf-8")) if r["j0"]["verdict"] not in YES]
        why = {"J0: no points": "no point builder", "J0: threw MethodError": "signature not called"}
        assert {r["j0"]["reason"] for r in g} <= set(why)
        un = collections.defaultdict(list)
        for r in g:
            un[why[r["j0"]["reason"]]].append(r)
        # every refusal of round 2, stored is untested: J0 ran no flux evaluation on it, so none is an over-refusal
        out["r2 stored"] = {"over": {}, "untested": {k: _n(v) for k, v in un.items()}, "over names": [],
                            "untested truth": dict(collections.Counter(r["truth"] for r in g))}
    over = {(n, r["set"], r["id"]) for n, rows in pops.items() for r in rows
            if _reason(r) not in UNTESTED and _julia_ec(r)}
    out["over cases"] = len({k[1:] for k in over})
    out["over rows"] = len([r for rows in pops.values() for r in rows if _reason(r) not in UNTESTED and _julia_ec(r)])
    return out


EXACT_VANISH = 1e-40      # julia_blind1.py: a residual below this in exact / BigFloat arithmetic is zero (rounding only)


def kept_not_ec(path: Path = J0_RESULTS) -> dict:
    """The yeses J0 keeps although its own Float64 run at the points is not EC (j0_report.py: own_julia_ec), each
    re-read from J0's committed Julia run (out/j0/run/julia/: the Float64 AND the BigFloat (256-bit) value of the same
    method at the same points) and the reader's exact value (out/j0/run/reader__*.json). Residuals as julia_blind1.py
    (relative; the tadmor residual on the 24 distinct pairs, consistency on the 4 equal pairs) over the points the
    claim covers: all 28 for VERIFIED, for VERIFIED-UNDER the tadmor residual where its hypothesis holds. Each case is
    'outside the hypothesis' (Float64 EC on the points the claim covers; not EC only where the hypothesis excludes),
    'rounding' (Float64 not EC there, BigFloat and exact below 1e-40) or 'not EC in BigFloat' (a false yes)."""
    sys.path.insert(0, str(HERE))
    import j0_gate as G  # noqa: PLC0415
    import julia_blind1 as JB  # noqa: PLC0415
    import mpmath as mp  # noqa: PLC0415
    d = json.loads(path.read_text(encoding="utf-8"))
    rows = [r for r in d["rows"] if r["group"] in ("yes", "blind1") and _kept(r) and r["own_julia_ec"] != "EC"]
    jd, rd = G.load_julia_side(), G.load_reader_side()
    out = []
    with mp.workprec(300):
        for r in rows:
            j = jd[(r["set"], r["id"], r["record"])]
            system, jr = j["package"]["system"], j["julia"]
            assert jr["bigfloat"].get("which") == jr["float64"].get("which") == r["which"]
            ex = rd[(r["stack"], r["set"], r["id"])]["exact"]
            ex = ex.get(r["verdict"], ex)
            pts = G.points(system)
            n_d = len(pts) - 4
            holds = [q.get("holds") for q in ex["points"]]
            cover = [i for i in range(len(pts)) if r["verdict"] == "VERIFIED" or (holds[i] and i < n_d)]

            def vec(p, num):
                v = [num(s) for s in p["ok"]] if "ok" in p else None
                return None if v is None or any(x is None for x in v) else [G._f(x) for x in v]

            vals = {"float64": [vec(p, G._num_f64) for p in jr["float64"]["points"]],
                    "bigfloat": [vec(p, G._num_big) for p in jr["bigfloat"]["points"]],
                    "exact": [[mp.mpf(x) for x in q["e"]] if "e" in q else None for q in ex["points"]]}

            def res(i, v):
                if v is None:
                    return mp.inf
                t, c = JB.residuals(system, [pts[i]], [v], 1 if i < n_d else 0, 90)
                return t if i < n_d else c

            m = {k: max(float(res(i, v[i])) for i in cover) for k, v in vals.items()}
            outside = max(float(res(i, vals["float64"][i])) for i in range(len(pts)) if i not in cover) \
                if len(cover) < len(pts) else None
            kind = ("not EC in BigFloat" if max(m["bigfloat"], m["exact"]) >= EXACT_VANISH
                    else "outside the hypothesis" if m["float64"] < JB.EC_BELOW else "rounding")
            out.append({"set": r["set"], "id": r["entry"] or r["id"], "stack": r["stack"], "verdict": r["verdict"],
                        "system": system, "truth": r["c3_truth"] or r["record_julia_label"],
                        "points": len(cover), "float64": m["float64"], "bigfloat": m["bigfloat"],
                        "exact": m["exact"], "float64 outside": outside, "kind": kind})
    by = collections.defaultdict(list)
    for x in out:
        by[x["kind"]].append(x)
    s = {k: (len({(x["set"], x["id"]) for x in v}), len(v)) for k, v in by.items()}
    return {"rows": out, "by kind": s, "tolerance": JB.EC_BELOW,
            "names": {k: sorted({f"{x['set']} {x['id']}" for x in v}) for k, v in by.items()},
            "max float64 rounding": max((x["float64"] for x in by["rounding"]), default=None),
            "max float64 outside": max((x["float64"] for x in by["outside the hypothesis"]), default=None),
            "max bigfloat": max(x["bigfloat"] for x in out), "max exact": max(x["exact"] for x in out)}


def kept_truth(path: Path = J0_RESULTS) -> dict:
    """What the committed records say about the truth of each yes J0 keeps outside round 2 (retro()'s 'rest kept'),
    in cases. Nothing is run. Sources, in order:

    - 'julia right' / 'julia wrong': the toy's Julia record scores the yes (false_yes_before is True or False; f5, a7
      and blind1 by their preregistered false_verdict, a2x and ix by label == 'reference': j0_report.false_yes).
    - 'julia unscored': a Julia record exists but its set's rule does not score it (blind1's ROUNDING-ONLY: the
      residual is below 1e-40 in exact and BigFloat arithmetic, so the claim holds exactly and fails in Float64 only).
    - 'no julia record': everything else. Of these, the C3 mutation cases carry construction labels from
      a3prime/mutation_a3/CASES.json ('correct', 'wrong', 'refuse'), which are labels for a plain VERIFIED of the whole
      package, not Julia records; 'c3 not correct' lists the kept yeses on 'wrong' / 'refuse' with stack and verdict."""
    d = json.loads(path.read_text(encoding="utf-8"))
    yes = [r for r in d["rows"] if r["group"] in ("yes", "blind1") and r["verdict"] in YES
           and not r["set"].startswith("r2")]
    kept = {k: v for k, v in _cases(yes).items() if _kept(v[0])}
    by = collections.defaultdict(list)
    for k, v in kept.items():
        fy = {r["false_yes_before"] for r in v}
        assert len(fy) == 1, k          # the stacks agree on the record's score
        fy = fy.pop()
        labels = {r["record_julia_label"] for r in v}
        if fy is not None:
            by["julia wrong" if fy else "julia right"].append(k)
        elif labels != {None}:
            assert labels == {"ROUNDING-ONLY"}, (k, labels)
            by["julia unscored"].append(k)
        else:
            by["no julia record"].append(k)
    c3 = [k for k in by["no julia record"] if k[0] == "c3"]
    truth = {k: {r["c3_truth"] for r in kept[k]} for k in c3}
    assert all(len(t) == 1 for t in truth.values())
    c3_by = collections.Counter(next(iter(truth[k])) for k in c3)
    bad = sorted(k for k in c3 if truth[k] != {"correct"})
    return {"kept": len(kept), **{x: len(by[x]) for x in ("julia right", "julia wrong", "julia unscored",
                                                         "no julia record")},
            "julia scored": len(by["julia right"]) + len(by["julia wrong"]),
            "unscored names": sorted(f"{s} {i}" for s, i in by["julia unscored"]),
            "c3": len(c3), "c3 correct": c3_by["correct"], "c3 wrong": c3_by["wrong"], "c3 refuse": c3_by["refuse"],
            "c3 not correct": len(bad),
            "c3 not correct rows": sorted(f"{i} {r['stack']} {r['verdict']}" for s, i in bad for r in kept[(s, i)]),
            "c3 not correct under": len([k for k in bad if all(r["verdict"] == "VERIFIED-UNDER" and r["stack"] == "a4"
                                                               for r in kept[k])]),
            "c3 not correct ext": len([k for k in bad if k[1].startswith("ext_bad_")])}


def counts() -> dict:
    return {"retro": retro(), "r2 stored": r2_stored(), "refusals": refusals(), "kept not ec": kept_not_ec(),
            "kept truth": kept_truth()}


def main() -> int:
    c = counts()
    for part, d in c.items():
        print(f"== {part}")
        for k, v in (d or {}).items():
            print(f"{k}: {f'{v[0]} ({v[1]} rows)' if isinstance(v, tuple) and len(v) == 2 and isinstance(v[0], int) else v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
