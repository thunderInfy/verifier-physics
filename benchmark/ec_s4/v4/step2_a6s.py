"""Reader v4, A6 single-method applicability (entry 20261211T223154Z, part 7): STEP 2. v4+A6 is run on every set by
the same harness twice, with LABEL main (the code before the change, run first) and LABEL new (after it), and every
verdict, reason, tag or A6-state difference between the two is listed with the case's truth.

    uv run python benchmark/ec_s4/v4/step2_a6s.py toys --label L            # every toy set, v4+A6 rows
    uv run python benchmark/ec_s4/v4/step2_a6s.py c3 --label L              # C3 (step2_a6.c3: v4+A6 and main's v4)
    uv run python benchmark/ec_s4/v4/step2_a6s.py frozen-toys --label L     # every flux* key of reader/toys/*.jl
    uv run python benchmark/ec_s4/v4/step2_a6s.py r2 --batch A --out W/L/r2_A.jsonl   # round 2 (step2_a6.r2)
    uv run python benchmark/ec_s4/v4/step2_a6s.py compare --work W          # out/a6/s/step2_a6s.json, STEP2_A6S.md

Outputs of a label go to out/a6/s/<label>/ (toys.json, c3.json, frozen_toys.json); the round-2 JSONL files (one
line per case, large) stay in the work directory W and only the comparison is committed. Earlier records in out/a6/
and out/a6/r2/ are read, never written.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTS = HERE / "out" / "a6" / "s"
sys.path.insert(0, str(HERE))
import step2_a6 as S6  # noqa: E402
import run_toys_a6s as RT  # noqa: E402  (every set, a6r2 and a6s included)

LABELS = ("main", "new")
TAG = "dispatch:unique"


def toys(label):
    out = {}
    for w in RT.SETS:
        rows = {x["id"]: x for x in RT.sub("v4a6", w)}
        out[w] = []
        for t in RT.manifest(w):
            g = rows[t["id"]]
            c = RT.checks(t, g)
            out[w].append({"id": t["id"], "crash": g.get("crash"), "counted": g["counted"],
                           "counted_reason": g["counted_reason"], "reader": g["reader"],
                           "reader_reason": g["reader_reason"], "tags": sorted(g["counted_tags"]), "a6": g["a6"],
                           "pass": all(c.values())})
        print(w, len(out[w]), "as expected", sum(x["pass"] for x in out[w]), flush=True)
    d = OUTS / label
    d.mkdir(parents=True, exist_ok=True)
    (d / "toys.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


def _vr(x):
    return {k: x.get(k) for k in ("crash", "counted", "counted_reason", "reader", "reader_reason", "tags", "a6")}


def _diff(a, b):
    return sorted(k for k in a if a[k] != b[k])


def compare(work: Path):
    m, n = OUTS / "main", OUTS / "new"
    res = {}
    # toy sets
    tm, tn = json.loads((m / "toys.json").read_text()), json.loads((n / "toys.json").read_text())
    truth = {}
    for w in RT.SETS:
        for t in RT.manifest(w):
            truth[(w, t["id"])] = t["expected"]["counted"]
    res["toys"] = {}
    for w in RT.SETS:
        a, b = {x["id"]: x for x in tm[w]}, {x["id"]: x for x in tn[w]}
        ch = []
        for k in a:
            fa, fb = _vr(a[k]), _vr(b[k])
            if fa != fb:
                ch.append({"id": k, "expected": truth[(w, k)], "fields": _diff(fa, fb), "main": fa, "new": fb})
        res["toys"][w] = {"toys": len(b), "as_expected_main": sum(x["pass"] for x in a.values()),
                          "as_expected_new": sum(x["pass"] for x in b.values()),
                          "crash_new": sum(1 for x in b.values() if x["crash"]), "changed": ch}
    # C3
    cm = {x["id"]: x for x in json.loads((m / "c3.json").read_text())}
    cn = json.loads((n / "c3.json").read_text())
    ch = []
    for x in cn:
        fa = {k: cm[x["id"]]["v4a6"].get(k) for k in ("crash", "counted", "counted_reason", "reader",
                                                       "reader_reason", "tags", "a6")}
        fb = {k: x["v4a6"].get(k) for k in fa}
        fa["tags"], fb["tags"] = sorted(fa["tags"] or []), sorted(fb["tags"] or [])
        if fa != fb:
            ch.append({"id": x["id"], "truth": x["truth"], "property_reader_alone": x["property_reader_alone"],
                       "fields": _diff(fa, fb), "main": fa, "new": fb})
    res["c3"] = {"cases": len(cn), "summary_new": S6.c3_summary(cn)["counts"],
                 "summary_main": S6.c3_summary(list(cm.values()))["counts"], "changed": ch}
    # frozen toy files
    fm = {(x["file"], x["key"], x["reading"]): x for x in json.loads((m / "frozen_toys.json").read_text())["rows"]}
    fnew = json.loads((n / "frozen_toys.json").read_text())
    ch = []
    for x in fnew["rows"]:
        k = (x["file"], x["key"], x["reading"])
        fa = {f: fm[k]["v4a6"].get(f) for f in ("verdict", "reason", "tags", "a6", "crash")}
        fb = {f: x["v4a6"].get(f) for f in fa}
        if fa != fb:
            ch.append({"row": list(k), "fields": _diff(fa, fb), "main": fa, "new": fb,
                       "a6_decisions": x["v4a6"].get("a6_decisions")})
    res["frozen_toys"] = {"rows": len(fnew["rows"]), "crash_new": fnew["crash"], "changed": ch}
    # round 2
    sys.path.insert(0, str(S6.EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    res["r2"] = {}
    for b in ("A", "B", "C"):
        rows = {}
        for lab in LABELS:
            rows[lab] = {c["id"]: c for c in (json.loads(x) for x in
                                               (work / lab / f"r2_{b}.jsonl").read_text().splitlines())}
        assert rows["main"].keys() == rows["new"].keys(), "case lists differ"
        ch = []
        for cid, c in rows["new"].items():
            o = rows["main"][cid]
            fa = (o["reader"]["verdict"], o["reader"].get("reason"), sorted(o["reader"].get("tags") or []))
            fb = (c["reader"]["verdict"], c["reader"].get("reason"), sorted(c["reader"].get("tags") or []))
            if fa != fb:
                ch.append({"id": cid, "truth": c["truth"]["label"], "main": list(fa), "new": list(fb),
                           "outcome_main": r2_run.classify(o), "outcome_new": r2_run.classify(c)})
        res["r2"][b] = {lab: {"cases": len(rows[lab]),
                              "outcomes": dict(collections.Counter(r2_run.classify(c) for c in rows[lab].values())),
                              "tag": sum(TAG in (c["reader"].get("tags") or []) for c in rows[lab].values())}
                        for lab in LABELS} | {"changed": ch}
    OUTS.mkdir(parents=True, exist_ok=True)
    (OUTS / "step2_a6s.json").write_text(json.dumps(res, indent=1) + "\n")
    report(res)
    return 0


def _short(r, n=220):
    r = "" if r is None else str(r)
    return (r[:n] + " ...") if len(r) > n else r


def _cell(f):
    return f"{f.get('counted', f.get('verdict'))} ({_short(f.get('counted_reason', f.get('reason')))})" \
           + (f" [{', '.join(f['tags'])}]" if f.get("tags") else "") + f" a6 {f.get('a6')}"


NOTES: list[str] = []      # written after the runs, from the lists above


def report(res):
    L = ["# STEP 2, A6 single-method applicability (entry 20261211T223154Z)", "",
         "v4+A6 run on every set by the same harness at the code before the change (main, out/a6/s/main/) and after "
         "it (new, out/a6/s/new/); every difference in verdict, reason, tags or A6 state is listed with the case's "
         "truth (toys: the manifest's expected counted verdict). Regenerate: the phases of "
         "`benchmark/ec_s4/v4/step2_a6s.py`.", "", "## Toy sets", "",
         "| set | toys | as expected (main) | as expected (new) | crash (new) | changed |", "|---|---|---|---|---|---|"]
    for w, x in res["toys"].items():
        L.append(f"| {w} | {x['toys']} | {x['as_expected_main']} | {x['as_expected_new']} | {x['crash_new']} | "
                 f"{len(x['changed'])} |")
    L += [""]
    for w, x in res["toys"].items():
        for c in x["changed"]:
            L.append(f"- {w}:{c['id']} (expected {c['expected']}): {_cell(c['main'])} -> {_cell(c['new'])}")
    c3 = res["c3"]
    L += ["", "## C3", "", f"{c3['cases']} cases. New: " + ", ".join(f"{k} {v}" for k, v in c3["summary_new"].items())
          + ".", f"Main: " + ", ".join(f"{k} {v}" for k, v in c3["summary_main"].items()) + ".", "",
          f"Changed (main -> new): {len(c3['changed'])}.", ""]
    for c in c3["changed"]:
        L.append(f"- {c['id']} (truth {c['truth']}): {_cell(c['main'])} -> {_cell(c['new'])}")
    ft = res["frozen_toys"]
    L += ["", "## Frozen toy files", "", f"{ft['rows']} rows, crash (new) {ft['crash_new']}, changed: "
          f"{len(ft['changed'])}.", ""]
    for c in ft["changed"]:
        L.append(f"- {' / '.join(c['row'])}: {_cell(c['main'])} -> {_cell(c['new'])}")
    L += ["", "## Mutation round 2 batches A, B, C", "",
          "| batch | cases | outcomes (main) | outcomes (new) | [dispatch:unique] main / new | changed |",
          "|---|---|---|---|---|---|"]
    for b, x in res["r2"].items():
        L.append(f"| {b} | {x['new']['cases']} | {x['main']['outcomes']} | {x['new']['outcomes']} | "
                 f"{x['main']['tag']} / {x['new']['tag']} | {len(x['changed'])} |")
    for b, x in res["r2"].items():
        by = collections.Counter((c["truth"], c["main"][0], c["new"][0], c["outcome_main"], c["outcome_new"])
                                 for c in x["changed"])
        for (t, v0, v1, o0, o1), k in sorted(by.items()):
            L.append(f"- {b}: {k} case(s) truth {t}: {v0} -> {v1} ({o0} -> {o1})")
        reasons = collections.Counter(_short(c["new"][1], 90) for c in x["changed"])
        for r, k in reasons.most_common(12):
            L.append(f"  - {b} new reason ({k}): {r}")
    L += ["", "## Notes (written after the runs)", ""] + (NOTES or ["- (none yet)"]) + [""]
    (OUTS / "STEP2_A6S.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["toys", "c3", "frozen-toys", "frozen-toys-one", "r2", "compare", "report"])
    ap.add_argument("--label", choices=LABELS)
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.phase in ("toys", "c3", "frozen-toys"):
        S6.OUT6 = OUTS / a.label
    if a.phase == "toys":
        sys.exit(toys(a.label))
    if a.phase == "c3":
        S6.c3()
    elif a.phase == "frozen-toys":
        S6.frozen_toys()
    elif a.phase == "frozen-toys-one":
        S6.frozen_toys_one()
    elif a.phase == "r2":
        S6.r2(a.batch, a.out)
    elif a.phase == "compare":
        sys.exit(compare(Path(a.work)))
    else:
        report(json.loads((OUTS / "step2_a6s.json").read_text()))
