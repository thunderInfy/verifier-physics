"""Round-2 TEXT route (a) runner: v2 adjudicated records -> loader_v2 -> rk_round2 verdicts -> report directory.
benchmark/ARTIFACT_PREREG.md section 12, 2026-12-04 DESIGN round 2 (route (a), TABLE KIND, STAGE TIMES, CANDIDATE
DEFECTS) and PIN round 2.

    uv run python benchmark/artifact_harvest/run_round2_text.py --out DIR [--records DIR] [--clones DIR]
        [--round1 DIR] [--agree-dir DIR | --pq-seed FORMAT] [--S 6] [--any-chunks] [--rules blind|r56|both]

RULES. `--rules blind` (default): loader_v2.py, pinned as 'loader_v2 blind'; its typed count is the PRIMARY number.
`--rules r56`: loader_v2_r56.py (loader_v2 unchanged plus R5, absent step-code terms under full coverage, and R6,
repeated step-code terms); its count is the SECONDARY number, labelled with the provenance of R5/R6 (designed after
seeing round-2 outputs) in every report. `--rules both`: the blind run in --out, the r56 run in --out/r56 (each with
its own loader jsonl, verdicts, matching, report, summary; the agreement is computed once), and COMPARE:
--out/rules_compare.md / .json with the two typed counts of the 74 side by side (PRIMARY read against the pre-stated
threshold of 20 of 74 for routes (a) and (b) together, which is not evaluated here; SECONDARY labelled as such) and
the per-artifact delta: every round-1 type-T artifact typed under one rule set only, with both rows and causes and,
for r56, the rule(s) that typed it (R5 with its absent_zero positions, R6 with its summed positions).

INPUTS. `--records` (default benchmark/artifact_harvest/extracted_v2/): one directory per chunk holding
adjudicated.json (and, for the agreement, the extractor records and readj.json; see AGREEMENT). The set of chunk
directories must be exactly the round-1 chunks whose adjudicated record has counts.artifacts >= 1 (13 chunks, read
from benchmark/artifact_harvest/extracted/), else the run refuses (exit 2); `--any-chunks` lifts this for tests on
synthetic records. `--clones DIR` (default /tmp/harvest/clones): DIR/<owner>__<name>; source is read only by
`git show <commit>:<path>` (loader.GitSource) and the run refuses (exit 2) before loading anything if a commit is
missing. `--round1` (default benchmark/artifact_harvest/round1/): loader_S6.jsonl, the round-1 loader output whose
74 rows other than not_type_T are the round-1 type-T artifacts.

LOADING. Every artifact goes through loader_v2.load_record (all round-1 guards by loader.py, the v2 guards, typing
by typed_entry_v2), or loader_v2_r56.load_record under --rules r56; all results go to DIR/loader_v2.jsonl
(DIR/loader_v2_r56.jsonl).

VERDICTS. For every typed item, physverify/rk_round2.py (pinned, imported): `verdicts(A, b, c, orders=[p],
extended=False)` for p = 1..5 (the v2 schema records no claimed order, and attached text is not interpreted, so
every p of rk_box.MAX_ORDER is asked), one call per p so that one p's Unsupported (a written-precision box with no
plain decimal text, see loader_v2 ITEMS) does not hide the others; it is recorded as UNSUPPORTED with its message.
With c observed: stage_times(A, c) and nonautonomous_order(A, b, c) once. DIR/verdicts.jsonl, one line per item.

MATCHING TO ROUND 1. Per chunk, the v2 artifacts are matched to the round-1 type-T artifacts by
extraction_agreement.mechanical_matching (pinned, imported: same file, overlapping lines, one to one, identical lines
first, then larger overlap, then ids). The typed count is the number of the 74 round-1 type-T artifacts whose matched
v2 artifact is typed. v2 artifacts with no round-1 partner are listed apart and never counted in the 74.

REPORT (DIR/report.md, DIR/summary.json):
  - typed count per repository and in total out of the 74, beside round 1's typed count;
  - refusal causes, round 1 (loader_S6.jsonl `cause`) and v2 (loader_v2 `cause`) side by side per artifact and
    as a cause x count table; relaxed round-1 guards that changed an outcome, counted per relaxation;
  - typed_entry_v2 refusals by Refused.reason, one row per reason (entries, factors; divisors and time-argument
    literals are counted where their own guard or the stage-time parser reports them);
  - verdicts per p and per table_kind, autonomous and non-autonomous, stage-time rows, the extended conditions;
  - the order profile of every item (highest p certified at every p' <= p, autonomous and non-autonomous);
  - CANDIDATES. A negative verdict (REFUTED, NOT-WITHIN-WRITTEN-PRECISION, COMPUTED-OUTSIDE-BOUND, non-autonomous
    NOT-CERTIFIED with inconsistent observed c) is listed as a CANDIDATE defect with file:line, never called a
    defect, when it is at p = 1, or at p <= the claimed order where one is supplied (`--claims FILE`, JSON
    {"<chunk>:<artifact or item id>": p}; the v2 schema records no claim and attached text is not interpreted), or,
    for NOT-CERTIFIED, when the autonomous verdict at the same p is certified (the stage times lose an order the
    table has: the pyGIMLi case). Every p = 1..5 is asked of every item, so without a claim the negative verdicts
    above an item's order are what any method of that order gives: they are counted in their own table, not
    listed as candidates (listing them would make every RK4 a "candidate" at p = 5);
  - the text-route count of the 74, printed only: the PRE-STATED INTERPRETATION (routes (a) and (b) together) is
    not evaluated here, because route (b) is separate.

AGREEMENT. extraction_agreement.py (pinned) unchanged, on a staged directory: `--agree-dir` if given (laid out as
that script expects), else staged here from each chunk directory: record_P.json / record_Q.json if present, else
e1.json and e2.json labelled by random.Random(FORMAT.format(chunk=<chunk>)).choice(["P", "Q"]) for e1 (`--pq-seed`;
without it and without P/Q files the agreement is skipped, and the report says so), adjudicated.json, readj.json if
present, record_L.json from benchmark/artifact_harvest/collected/<chunk>.json if present. The pinned script reads
v2 records unchanged: it compares text, file, line and factors only, so the v2 fields (divisor, factor_source,
implicit_unit, scope, rhs_calls) are dropped from its figures; they are compared apart here (v2 field agreement,
per field: entries/artifacts where both sides hold the position and the field is equal, different, or set on one
side only), using the pinned script's matching functions.
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import extraction_agreement as EA                         # noqa: E402
import loader as LO                                       # noqa: E402
import loader_v2 as L2                                    # noqa: E402
import loader_v2_r56 as R56                               # noqa: E402
from physverify import rk_box as RB                      # noqa: E402
from physverify import rk_round2 as RR                    # noqa: E402
from physverify.schemes.checks import REFUTED             # noqa: E402

ORDERS = tuple(range(1, RB.MAX_ORDER + 1))
NEGATIVE = (REFUTED, RR.NOT_WITHIN_WRITTEN, RR.OUTSIDE_BOUND)
V2_ENTRY_FIELDS = ("divisor", "factor_source", "implicit_unit", "scope")


# ---------------------------------------------------------------- inputs

def round1_chunks_with_artifacts(extracted: Path) -> list:
    out = []
    for d in sorted(extracted.iterdir()):
        f = d / "adjudicated.json"
        if f.exists() and (json.loads(f.read_text()).get("counts") or {}).get("artifacts", 0) >= 1:
            out.append(d.name)
    return out


def chunk_dirs(records: Path) -> list:
    return sorted(d for d in records.iterdir() if d.is_dir() and (d / "adjudicated.json").exists())


def round1_rows(round1: Path) -> list:
    return [json.loads(x) for x in (round1 / "loader_S6.jsonl").read_text().splitlines() if x.strip()]


# ---------------------------------------------------------------- verdicts

def _short(x, n=400):
    return x if not isinstance(x, str) or len(x) <= n else x[:n] + "..."


def verdicts_of(item) -> dict:
    A, b, c = item["A"], item["b"], item["c"]
    out = {"id": item["id"], "table_kind": item["table_kind"], "table_kind_with_c": item["table_kind_with_c"],
           "c_status": item["c_status"], "orders": {}, "stage_times": None, "nonautonomous_order": None}
    if c is not None:
        out["stage_times"] = RR.stage_times(A, c)
        try:
            na = RR.nonautonomous_order(A, b, c)
            out["nonautonomous_order"] = {k: na[k] for k in ("exact_order", "exact_first_failing_condition",
                                                             "within_bound_order", "table_kind", "text")}
        except RB.Unsupported as x:
            out["nonautonomous_order"] = {"error": f"Unsupported: {x}"}
    for p in ORDERS:
        t0 = time.monotonic()
        try:
            v = RR.verdicts(A, b, c, orders=[p], extended=False)["orders"][p]
            row = {k: {"label": v[k]["label"], "text": _short(v[k]["text"]),
                       "table_kind": v[k].get("table_kind")} for k in ("autonomous", "nonautonomous")}
        except RB.Unsupported as x:
            row = {"error": f"UNSUPPORTED: {x}",
                   "autonomous": {"label": "UNSUPPORTED", "text": _short(str(x))},
                   "nonautonomous": {"label": "UNSUPPORTED", "text": _short(str(x))}}
        row["seconds"] = round(time.monotonic() - t0, 3)
        out["orders"][p] = row
    return out


def negatives(res, ver, where, claim=None) -> tuple:
    """(CANDIDATE defects, other negative verdicts) of one item (see CANDIDATES in the module docstring)."""
    cand, other = [], []
    bad_rows = [r["row"] for r in ver["stage_times"] or [] if r["label"] == RR.INCONSISTENT]
    for p, row in ver["orders"].items():
        auto = row["autonomous"]["label"]
        claimed = claim is not None and p <= claim
        for which, lab in (("autonomous", auto), ("non-autonomous", row["nonautonomous"]["label"])):
            key = "autonomous" if which == "autonomous" else "nonautonomous"
            x = {"p": p, "which": which, "label": lab, "text": row[key]["text"]}
            if lab in NEGATIVE:
                (cand if (p == 1 or claimed) else other).append(x)
            elif lab == RR.NOT_CERTIFIED and bad_rows:
                x["inconsistent_rows"] = bad_rows
                (cand if (auto in RR.CERTIFIED or claimed) else other).append(x)
    tag = {"repository": res.get("repository"), "chunk": res.get("chunk"), "artifact_id": res.get("artifact_id"),
           "item": ver["id"], "where": where, "claimed_order": claim}
    return [{**c, **tag} for c in cand], [{**c, **tag} for c in other]


def certified_order(ver, which="autonomous") -> int:
    """The highest p such that every p' <= p has a certified verdict (0 if order 1 is not certified)."""
    best = 0
    for p in ORDERS:
        if ver["orders"][p][which]["label"] in RR.CERTIFIED:
            best = p
        else:
            break
    return best


# ---------------------------------------------------------------- matching to round 1

def match_round1(r1_rows, v2_results) -> dict:
    """{'pairs': {r1 key: v2 key or None}, 'unmatched_v2': [v2 keys]} by the pinned mechanical matching per chunk."""
    r1 = defaultdict(dict)
    for r in r1_rows:
        if r["row"] != "not_type_T":
            r1[r["chunk"]][f"{r['chunk']}:{r['artifact_id']}"] = {"file": r["file"], "lines": r["lines"]}
    v2 = defaultdict(dict)
    for r in v2_results:
        if isinstance(r.get("file"), str) and isinstance(r.get("lines"), list) and len(r["lines"]) == 2:
            v2[r["chunk"]][f"{r['chunk']}:{r['artifact_id']}"] = {"file": r["file"], "lines": r["lines"]}
    pairs, used = {}, set()
    for chunk in sorted(set(r1) | set(v2)):
        m = EA.mechanical_matching(r1.get(chunk, {}), v2.get(chunk, {}))
        pairs.update(m)
        used.update(x for x in m.values() if x)
    unmatched = sorted(k for ch in v2.values() for k in ch if k not in used)
    return {"pairs": pairs, "unmatched_v2": unmatched}


# ---------------------------------------------------------------- agreement

def stage_agreement(records: Path, out: Path, pq_seed, collected: Path) -> tuple:
    """(staged dir or None, notes)."""
    notes, dest = [], out / "agree_input"
    if dest.exists():
        shutil.rmtree(dest)
    for d in chunk_dirs(records):
        files = {"adjudicated.json": d / "adjudicated.json"}
        if (d / "record_P.json").exists() and (d / "record_Q.json").exists():
            files["record_P.json"], files["record_Q.json"] = d / "record_P.json", d / "record_Q.json"
        elif (d / "e1.json").exists() and (d / "e2.json").exists() and pq_seed:
            lab = random.Random(pq_seed.format(chunk=d.name)).choice(["P", "Q"])
            other = "Q" if lab == "P" else "P"
            files[f"record_{lab}.json"], files[f"record_{other}.json"] = d / "e1.json", d / "e2.json"
            notes.append(f"{d.name}: e1 -> {lab}")
        else:
            return None, [f"{d.name}: no record_P/Q.json, and no e1/e2.json with --pq-seed: agreement skipped"]
        if (d / "readj.json").exists():
            files["readj.json"] = d / "readj.json"
        if (collected / f"{d.name}.json").exists():
            files["record_L.json"] = collected / f"{d.name}.json"
        (dest / d.name).mkdir(parents=True)
        for name, src in files.items():
            shutil.copyfile(src, dest / d.name / name)
    if not dest.exists():
        return None, notes + ["no chunk directory to stage"]
    return dest, notes


def _field_cmp(x, y, cnt, key):
    if x is None and y is None:
        return
    if x is None or y is None:
        cnt[key]["one_side"] += 1
    elif x == y:
        cnt[key]["equal"] += 1
    else:
        cnt[key]["different"] += 1


def v2_field_agreement(agree_dir: Path) -> dict:
    """Per label (P, Q, R) and v2 field: equal / different / one_side over the entries (and, for rhs_calls, the
    artifacts) both the adjudicated and the matched artifact hold."""
    res = {}
    for d in sorted(x for x in agree_dir.iterdir() if x.is_dir()):
        adj = json.loads((d / "adjudicated.json").read_text())
        adj_arts = EA.artifacts(adj, "adjudicated")
        recs = {lab: json.loads((d / f"record_{lab}.json").read_text()) for lab in ("P", "Q")}
        match = EA.check_matching(adj, recs)
        if (d / "readj.json").exists():
            recs["R"] = json.loads((d / "readj.json").read_text())
            match["R"] = EA.mechanical_matching(adj_arts, EA.artifacts(recs["R"], "R"))
        for lab, rec in recs.items():
            arts = EA.artifacts(rec, lab)
            cnt = res.setdefault(lab, defaultdict(Counter))
            for aid, a in adj_arts.items():
                xid = match[lab].get(aid)
                if xid is None or xid not in arts or not a.get("type_T"):
                    continue
                x = arts[xid]
                _field_cmp(a.get("rhs_calls"), x.get("rhs_calls"), cnt, "rhs_calls (artifact)")
                xe = {e.get("pos"): e for e in x.get("entries") or []}
                for e in a.get("entries") or []:
                    if e.get("pos") not in xe:
                        continue
                    for f in V2_ENTRY_FIELDS:
                        _field_cmp(e.get(f), xe[e["pos"]].get(f), cnt, f)
    return {lab: {k: dict(v) for k, v in c.items()} for lab, c in res.items()}


# ---------------------------------------------------------------- report

def _table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


RULE_LABEL = {"blind": "PRIMARY: loader_v2 blind (rules R1-R4, pinned)",
              "r56": "SECONDARY: loader_v2_r56 (R1-R4 + R5/R6; " + R56.DESIGNED_AFTER + ")"}


def report(results, vers, r1_rows, match, cands, others, agreement, field_agree, agree_notes, rules="blind") -> tuple:
    by_key = {f"{r['chunk']}:{r['artifact_id']}": r for r in results}
    r1T = [r for r in r1_rows if r["row"] != "not_type_T"]
    r1_by_key = {f"{r['chunk']}:{r['artifact_id']}": r for r in r1T}
    typed_r1 = Counter(r["repository"] for r in r1T if r["row"] == "typed")
    tot_r1 = Counter(r["repository"] for r in r1T)
    typed_v2 = Counter()
    side = []
    for k, r in sorted(r1_by_key.items()):
        vk = match["pairs"].get(k)
        v = by_key.get(vk) if vk else None
        if v is not None and v["row"] == "typed":
            typed_v2[r["repository"]] += 1
        side.append((k, r["file"], f"{r['lines'][0]}-{r['lines'][1]}", r["row"], r.get("cause") or "",
                     vk or "(no v2 artifact)", v["row"] if v else "", (v or {}).get("cause") or ""))
    n_text = sum(typed_v2.values())
    md = ["# Round 2, route (a) TEXT: schema-v2 loader and rk_round2 verdicts", "",
          "Generated by benchmark/artifact_harvest/run_round2_text.py. Counts only; nothing here is called a defect.",
          "", f"Loader rules: {RULE_LABEL[rules]}.", "", "## Typed out of the 74 round-1 type-T artifacts", "",
          _table(["repository", "round-1 type-T", "typed round 1", "typed route (a)"],
                 [(rep, tot_r1[rep], typed_r1[rep], typed_v2[rep]) for rep in sorted(tot_r1)] +
                 [("total", sum(tot_r1.values()), sum(typed_r1.values()), n_text)]), "",
          f"Text route (a): {n_text} of {len(r1T)} typed. The PRE-STATED INTERPRETATION (fewer than 20 of 74 by routes "
          "(a) and (b) together) is not evaluated here: route (b) is reported separately.", ""]
    um = [by_key[k] for k in match["unmatched_v2"] if k in by_key and by_key[k]["type_T"] is not False]
    um_not_T = sum(1 for k in match["unmatched_v2"] if k in by_key and by_key[k]["type_T"] is False)
    md += ["## v2 type-T artifacts with no round-1 partner (not counted in the 74)", ""]
    md += [_table(["v2 artifact", "file", "lines", "row", "cause"],
                  [(f"{r['chunk']}:{r['artifact_id']}", r["file"], r["lines"], r["row"], r["cause"])
                   for r in um])] if um else ["None."]
    md += ["", f"v2 artifacts with type_T false and no round-1 type-T partner (counted only): {um_not_T}"]
    md += ["", "## Refusal causes, round 1 and v2, per round-1 type-T artifact", "",
           _table(["round-1 artifact", "file", "lines", "round-1 row", "round-1 cause", "v2 artifact", "v2 row",
                   "v2 cause"], side), ""]
    c1 = Counter(r.get("cause") or r["row"] for r in r1T)
    c2 = Counter((by_key[match["pairs"][k]]["cause"] or by_key[match["pairs"][k]]["row"])
                 if match["pairs"].get(k) in by_key else "(no v2 artifact)" for k in r1_by_key)
    md += ["Cause counts over the 74 (the row name where there is no cause):", "",
           _table(["cause", "round 1", "v2"], [(c, c1[c], c2[c]) for c in sorted(set(c1) | set(c2))]), ""]
    allc = Counter(c for r in results if r["row"] not in ("typed", "not_type_T") for c in r["all_causes"])
    md += ["Every cause that applies to a refused v2 artifact (all v2 artifacts, a refused artifact counts once per "
           "cause):", "", _table(["cause", "artifacts"], sorted(allc.items())), ""]
    rel = Counter()
    for r in results:
        for x in r.get("relaxed") or []:
            if x["id"] == "R1":
                for k, ok in x["pass"].items():
                    if ok and not x["pass_unblanked"][k]:
                        rel[f"R1 {k} passes only with the divisor / time arguments blanked"] += 1
            elif x["id"] == "R2" and x["positions"]:
                rel["R2 G8 implicit-unit alpha positions not missing"] += 1
            elif x["id"] == "R3":
                rel["R3 round-1 literal-form mapping refusal superseded by typed_entry_v2"] += 1
            elif x["id"] == "R4":
                rel["R4 G2 text '1' of an implicit-unit beta not checked verbatim"] += 1
            elif x["id"] == "R5":
                rel["R5 G8 absent step-code terms = 0 under full coverage (r56)"] += 1
            elif x["id"] == "R6":
                rel["R6 G1 repeated step-code terms summed (r56)"] += 1
    md += [f"Relaxed round-1 guards (loader_v2 R1-R4{', loader_v2_r56 R5-R6' if rules == 'r56' else ''}) that "
           "applied, artifacts:", "",
           _table(["relaxation", "artifacts"], sorted(rel.items())) if rel else "None applied.", ""]
    reasons = Counter((x["reason"]) for r in results for x in r.get("typing_refusals") or [])
    md += ["## typed_entry_v2 refusals by Refused.reason (entries and factors)", "",
           _table(["reason", "literals"], sorted(reasons.items())) if reasons else "None.", ""]
    # verdicts
    auto, non = Counter(), Counter()
    for v in vers:
        for p, row in v["orders"].items():
            auto[(p, v["table_kind"], row["autonomous"]["label"])] += 1
            non[(p, v["table_kind_with_c"] or "-", row["nonautonomous"]["label"])] += 1
    md += ["## Verdicts per p and per table_kind", "", "Autonomous (A, b):", "",
           _table(["p", "table_kind", "label", "items"], [(*k, n) for k, n in sorted(auto.items(), key=str)])
           if auto else "No typed item.", "", "Non-autonomous (A, b, c):", "",
           _table(["p", "table_kind with c", "label", "items"], [(*k, n) for k, n in sorted(non.items(), key=str)])
           if non else "No typed item.", ""]
    st = Counter(x["label"] for v in vers for x in v["stage_times"] or [])
    cst = Counter((v["c_status"]["status"], v["c_status"].get("cause")) for v in vers)
    md += ["Stage times: c status per item and stage-time rows:", "",
           _table(["c status", "cause", "items"], [(a, b or "", n) for (a, b), n in sorted(cst.items(), key=str)])
           if cst else "No typed item.", "",
           _table(["row label", "rows"], sorted(st.items())) if st else "No observed c.", ""]
    ext = [(v["id"], v["nonautonomous_order"].get("exact_order"), v["nonautonomous_order"].get("within_bound_order"),
            v["nonautonomous_order"].get("error", "")) for v in vers if v["nonautonomous_order"]]
    md += ["Extended non-autonomous conditions (items with observed c):", "",
           _table(["item", "exact_order", "within_bound_order", "error"], ext) if ext else "None.", ""]
    md += ["Order profile per item: the highest p with a certified verdict at every p' <= p (VERIFIED or "
           "WITHIN-WRITTEN-PRECISION; 0 if order 1 is not certified):", "",
           _table(["repository", "item", "table_kind", "autonomous", "non-autonomous", "c"],
                  [(v["repository"], f"{v['chunk']}:{v['id']}", v["table_kind"], v["certified_order"]["autonomous"],
                    v["certified_order"]["nonautonomous"], v["c_status"]["status"]) for v in vers])
           if vers else "No typed item.", ""]
    md += ["## CANDIDATE defects (an extraction error is not excluded; none is called a defect)", "",
           "A negative verdict (REFUTED, NOT-WITHIN-WRITTEN-PRECISION, COMPUTED-OUTSIDE-BOUND, or non-autonomous "
           "NOT-CERTIFIED with inconsistent observed c) is a CANDIDATE when it is at p = 1, or at p <= the claimed "
           "order where a claim was supplied (--claims; the v2 schema records none), or, for NOT-CERTIFIED, where "
           "the autonomous verdict at the same p is certified (the stage times lose an order the table has).", "",
           _table(["repository", "artifact", "item", "where", "p", "which", "label", "text"],
                  [(c["repository"], c["artifact_id"], c["item"], c["where"], c["p"], c["which"], c["label"],
                    c["text"]) for c in cands]) if cands else "None.", "",
           "Other negative verdicts (above the item's certified order with no claim: what any method of that order "
           "gives; not candidates), counted:", "",
           _table(["p", "which", "label", "items"],
                  [(*k, n) for k, n in sorted(Counter((o["p"], o["which"], o["label"]) for o in others).items(),
                                              key=str)]) if others else "None.", ""]
    md += ["## Extraction agreement (extraction_agreement.py, pinned, unchanged)", ""]
    if agreement is None:
        md += ["Not computed: " + "; ".join(agree_notes), ""]
    else:
        md += ["v2 fields are NOT in these figures (the pinned script compares text, file, line and factors only): "
               "divisor, factor_source, implicit_unit, scope, rhs_calls. They are compared apart below.", "",
               EA.markdown(agreement), "", "### v2 field agreement (not part of the pinned figures)", ""]
        rows = [(lab, f, c.get("equal", 0), c.get("different", 0), c.get("one_side", 0))
                for lab, fs in sorted(field_agree.items()) for f, c in sorted(fs.items())]
        md += [_table(["vs adjudicated", "field", "equal", "different", "set on one side only"], rows)
               if rows else "No v2 field set on either side.", ""]
        if agree_notes:
            md += ["Staging: " + "; ".join(agree_notes), ""]
    notes = sum(r.get("passover_notes") or 0 for r in {r["chunk"]: r for r in results}.values())
    md += [f"passover_notes items in the adjudicated records (counted, never typed): {notes}", ""]
    if rules == "r56":
        az = sum(len(r.get("absent_zero") or []) for r in results)
        md += [f"absent_zero positions in typed items (R5): {az}; positions summed (R6): "
               f"{sum(len(r.get('summed') or []) for r in results)}", ""]
    summary = {"rules": rules, "rules_label": RULE_LABEL[rules],
               "typed_route_a": n_text, "round1_type_T": len(r1T), "typed_round1": sum(typed_r1.values()),
               "typed_by_repository": dict(typed_v2),
               "unmatched_v2_type_T": [f"{r['chunk']}:{r['artifact_id']}" for r in um],
               "unmatched_v2_not_type_T": um_not_T,
               "v2_rows": dict(Counter(r["row"] for r in results)), "candidates": len(cands),
               "typing_refusal_reasons": dict(reasons)}
    return "\n".join(md), summary


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--records", default=str(HERE / "extracted_v2"))
    ap.add_argument("--clones", default="/tmp/harvest/clones")
    ap.add_argument("--round1", default=str(HERE / "round1"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--agree-dir")
    ap.add_argument("--pq-seed")
    ap.add_argument("--S", type=int, default=6)
    ap.add_argument("--any-chunks", action="store_true")
    ap.add_argument("--claims", help="JSON {\"<chunk>:<artifact or item id>\": claimed order}")
    ap.add_argument("--rules", choices=("blind", "r56", "both"), default="blind",
                    help="blind: loader_v2 (PRIMARY); r56: loader_v2_r56 (SECONDARY); both: blind in --out, r56 in "
                         "--out/r56, and the two counts side by side in --out/rules_compare.md")
    a = ap.parse_args(argv)
    records, out = Path(a.records), Path(a.out)
    dirs = chunk_dirs(records)
    want = round1_chunks_with_artifacts(HERE / "extracted")
    if not a.any_chunks and [d.name for d in dirs] != want:
        print(f"refusing to start: chunk directories {[d.name for d in dirs]} are not the {len(want)} round-1 chunks "
              f"with artifacts {want}", file=sys.stderr)
        return 2
    recs = []
    for d in dirs:
        rec = json.loads((d / "adjudicated.json").read_text())
        clone = Path(a.clones) / str(rec.get("repository", "")).replace("/", "__")
        src = LO.GitSource(clone, rec.get("commit", ""))
        if not clone.is_dir() or not src.has_commit():
            print(f"refusing to start: commit {rec.get('commit')} of {rec.get('repository')} not in {clone}",
                  file=sys.stderr)
            return 2
        recs.append((d.name, rec, src))
    out.mkdir(parents=True, exist_ok=True)
    claims = json.loads(Path(a.claims).read_text()) if a.claims else {}
    r1 = round1_rows(Path(a.round1))
    agreement, field_agree, notes = None, None, []
    agree_dir = Path(a.agree_dir) if a.agree_dir else None
    if agree_dir is None:
        agree_dir, notes = stage_agreement(records, out, a.pq_seed, HERE / "collected")
    if agree_dir is not None:
        try:
            agreement = EA.analyse(agree_dir)
            field_agree = v2_field_agreement(agree_dir)
            (out / "agreement.json").write_text(json.dumps(agreement, indent=1, sort_keys=True))
        except EA.RecordError as x:
            agreement, notes = None, notes + [f"extraction_agreement.py refused: {x}"]
    agree = (agreement, field_agree, notes)
    if a.rules == "both":
        blind = run_rules("blind", recs, out, a.S, claims, r1, agree)
        r56 = run_rules("r56", recs, out / "r56", a.S, claims, r1, agree)
        md, cmp = compare_rules(blind, r56)
        (out / "rules_compare.md").write_text(md)
        (out / "rules_compare.json").write_text(json.dumps(cmp, indent=1, sort_keys=True))
        print(f"PRIMARY (loader_v2 blind): {cmp['primary']['typed']} of {cmp['round1_type_T']}; SECONDARY "
              f"(loader_v2_r56): {cmp['secondary']['typed']} of {cmp['round1_type_T']} (threshold not evaluated here)")
        return 0
    res = run_rules(a.rules, recs, out, a.S, claims, r1, agree)
    print(f"{len(res['results'])} artifacts loaded, {len(res['vers'])} typed items; text route (a), "
          f"{RULE_LABEL[a.rules]}: {res['summary']['typed_route_a']} of {res['summary']['round1_type_T']} round-1 "
          f"type-T artifacts typed (threshold not evaluated here)")
    return 0


THRESHOLD = 20


def run_rules(rules, recs, out, S, claims, r1, agree) -> dict:
    """Load every record with the loader of `rules`, run the verdicts, match to round 1, write the report to out."""
    mod, jsonl = (L2, "loader_v2.jsonl") if rules == "blind" else (R56, "loader_v2_r56.jsonl")
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for chunk, rec, src in recs:
        results += mod.load_record(rec, src, chunk, S)
    with open(out / jsonl, "w") as fh:
        for r in results:
            fh.write(json.dumps(mod.result_json(r), sort_keys=True, default=str) + "\n")
    vers, cands, others = [], [], []
    for r in results:
        for it in r.get("items") or []:
            v = {**verdicts_of(it), "repository": r.get("repository"), "chunk": r.get("chunk"),
                 "artifact_id": r.get("artifact_id")}
            v["certified_order"] = {w: certified_order(v, w) for w in ("autonomous", "nonautonomous")}
            vers.append(v)
            claim = claims.get(f"{r.get('chunk')}:{it['id']}", claims.get(f"{r.get('chunk')}:{r.get('artifact_id')}"))
            c, o = negatives(r, v, f"{r['file']}:{r['lines'][0]}-{r['lines'][1]}", claim)
            cands += c
            others += o
    with open(out / "verdicts.jsonl", "w") as fh:
        for v in vers:
            fh.write(json.dumps(v, sort_keys=True, default=str) + "\n")
    match = match_round1(r1, results)
    (out / "matching.json").write_text(json.dumps(match, indent=1, sort_keys=True))
    md, summary = report(results, vers, r1, match, cands, others, *agree, rules=rules)
    (out / "report.md").write_text(md)
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    return {"rules": rules, "results": results, "vers": vers, "match": match, "summary": summary, "r1": r1}


def _typed_keys(run) -> dict:
    """{round-1 key: v2 result} of the round-1 type-T artifacts whose matched v2 artifact is typed."""
    by_key = {f"{r['chunk']}:{r['artifact_id']}": r for r in run["results"]}
    out = {}
    for r in run["r1"]:
        if r["row"] == "not_type_T":
            continue
        k = f"{r['chunk']}:{r['artifact_id']}"
        v = by_key.get(run["match"]["pairs"].get(k))
        if v is not None and v["row"] == "typed":
            out[k] = v
    return out


def compare_rules(blind, r56) -> tuple:
    """(markdown, json) of the two typed counts side by side and the per-artifact delta (COMPARE in the docstring)."""
    n74 = blind["summary"]["round1_type_T"]
    tb, tr = _typed_keys(blind), _typed_keys(r56)
    rows = []
    for k in sorted(set(tb) | set(tr)):
        if k in tb and k in tr:
            continue
        v = tr.get(k) or tb.get(k)
        rule = []
        if k in tr:
            if tr[k].get("absent_zero"):
                rule.append(f"R5 ({len(tr[k]['absent_zero'])} absent_zero: {', '.join(tr[k]['absent_zero'])})")
            if tr[k].get("summed"):
                rule.append(f"R6 (summed: {', '.join(tr[k]['summed'])})")
        b = {f"{x['chunk']}:{x['artifact_id']}": x for x in blind["results"]}.get(blind["match"]["pairs"].get(k))
        x = {f"{x['chunk']}:{x['artifact_id']}": x for x in r56["results"]}.get(r56["match"]["pairs"].get(k))
        rows.append({"round1_artifact": k, "v2_artifact": blind["match"]["pairs"].get(k), "file": v.get("file"),
                     "typed_under": "r56 only" if k in tr else "blind only",
                     "blind_row": b["row"] if b else None, "blind_cause": b["cause"] if b else None,
                     "r56_row": x["row"] if x else None, "r56_cause": x["cause"] if x else None,
                     "rules": rule})
    cmp = {"round1_type_T": n74, "threshold": f"fewer than {THRESHOLD} of {n74} (routes (a) and (b) together)",
           "primary": {"label": RULE_LABEL["blind"], "typed": len(tb)},
           "secondary": {"label": RULE_LABEL["r56"], "typed": len(tr)}, "delta": rows}
    md = ["# Round 2, route (a) TEXT: PRIMARY (blind) and SECONDARY (r56) typed counts", "",
          _table(["number", "loader", f"typed of the {n74}"],
                 [("PRIMARY", RULE_LABEL["blind"], len(tb)), ("SECONDARY", RULE_LABEL["r56"], len(tr))]), "",
          f"The PRIMARY number is the one read against the pre-stated threshold (fewer than {THRESHOLD} of {n74} "
          "by routes (a) and (b) together; route (b) is separate, so the threshold is not evaluated here). The "
          f"SECONDARY number uses rules R5/R6, which are not blind: {R56.DESIGNED_AFTER}.", "",
          "## Per-artifact delta (typed under one rule set only)", ""]
    md += [_table(["round-1 artifact", "file", "typed under", "blind row / cause", "r56 row / cause", "rule(s)"],
                  [(d["round1_artifact"], d["file"], d["typed_under"], f"{d['blind_row']} / {d['blind_cause']}",
                    f"{d['r56_row']} / {d['r56_cause']}", "; ".join(d["rules"]) or "-") for d in rows])
           if rows else "None: both rule sets type the same artifacts."]
    return "\n".join(md) + "\n", cmp


if __name__ == "__main__":
    sys.exit(main())
