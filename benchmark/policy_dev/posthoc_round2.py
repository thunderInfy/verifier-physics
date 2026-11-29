"""POST HOC, not part of the preregistered score. Where the two round-2 readings differ, field by field.

Usage: python3 -I benchmark/policy_dev/posthoc_round2.py R1.json R2.json [--json]

Written after round 2 was scored and its record committed. It reads the two readings files and the committed
`round2.json` (for the item ids of the three subsets and for a cross-check), prints, and writes nothing. It
changes no number of the score: `score_round2.py` is not imported and not run.

Each item falls into one kind: the forms are equal; one reader gave a form and the other a reason code; both gave
different reason codes; both gave forms with a different number of claims; or both gave forms with the same number
of claims ("aligned"). Only aligned items are looked at field by field, with the claims paired by position in the
order round 2 was scored in (`item_form` of benchmark/reading_schema.py, the total order of prereg 9.5). A pattern
is (field, value of reader 1, value of reader 2) for one such pair of claims; for `hypotheses`, `alternative` and
`sub_checks` it is one entry that only one reader has. A pattern is counted once per item.

Pairing by position can pair the wrong claims when two readers' claims sort differently; the patterns say where
the forms differ, not which reader followed the policy.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
RECORD = D / "round2.json"
ABSENT = "<absent>"
SUBSETS = ("bar", "S_minus_18_only", "round1_bar_in_S")


def _compare():
    spec = importlib.util.spec_from_file_location("policy_dev_compare", D / "compare.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _j(v) -> str:
    return json.dumps(v, sort_keys=True, ensure_ascii=False)


def claim_patterns(a: dict, b: dict) -> list:
    """The patterns in which two paired claim forms differ."""
    out = []
    for f in ("scope", "class_family", "instance_name", "property", "polarity", "direction"):
        if a[f] != b[f]:
            out.append((f, _j(a[f]), _j(b[f])))
    for f in ("class_params", "property_params", "quantifier"):
        for k in sorted(set(a[f]) | set(b[f])):
            va, vb = a[f].get(k, ABSENT), b[f].get(k, ABSENT)
            if va != vb:
                out.append((f + "." + k, _j(va), _j(vb)))
    for f in ("hypotheses", "alternative", "sub_checks"):
        sa, sb = [_j(x) for x in a[f]], [_j(x) for x in b[f]]
        out += [(f, x, ABSENT) for x in sa if x not in sb]
        out += [(f, ABSENT, x) for x in sb if x not in sa]
    return out


def analyse(r1_path, r2_path, record_path=RECORD) -> list:
    """One row per item: its kind, its patterns and the subsets of the record it is in."""
    cmp_ = _compare()
    schema = cmp_.schema
    ids = cmp_.item_ids()
    r1, r2 = (json.loads(Path(p).read_text()) for p in (r1_path, r2_path))
    record = json.loads(Path(record_path).read_text())
    member = {k: set(record["subsets"][k]["ids"]) for k in SUBSETS}
    rows = []
    for i, x, y in zip(ids, r1["items"], r2["items"]):
        a, b = schema.item_form(x), schema.item_form(y)          # the round-2 total order
        row = {"id": i, "all": True, "agree": a == b, "kind": "equal", "patterns": []}
        row.update({k: i in member[k] for k in SUBSETS})
        if a == b:
            pass
        elif ("reason" in a) != ("reason" in b):
            row["kind"] = "form against reason code"
            ra = "reason:" + a["reason"] if "reason" in a else "form"
            rb = "reason:" + b["reason"] if "reason" in b else "form"
            row["patterns"] = [("form or reason code", ra, rb)]
        elif "reason" in a:
            row["kind"] = "two different reason codes"
            row["patterns"] = [("reason code", a["reason"], b["reason"])]
        elif len(a["claims"]) != len(b["claims"]):
            row["kind"] = "different number of claims"
            row["patterns"] = [("number of claims", str(len(a["claims"])), str(len(b["claims"])))]
            row["properties"] = [_j([c["property"] for c in f["claims"]]) for f in (a, b)]
        else:
            row["kind"] = "aligned"
            for ca, cb in zip(a["claims"], b["claims"]):
                for p in claim_patterns(ca, cb):
                    if p not in row["patterns"]:
                        row["patterns"].append(p)
        rows.append(row)
    return rows


def tables(rows: list, key: str) -> dict:
    sub = [r for r in rows if r[key]]
    fields, top, pats, example = Counter(), Counter(), Counter(), {}
    for r in sub:
        for f in sorted({p[0] for p in r["patterns"]}):
            fields[f] += 1
        for f in sorted({p[0].split(".")[0] for p in r["patterns"]}):
            top[f] += 1
        for p in r["patterns"]:
            pats[p] += 1
            example.setdefault(p, r["id"])
    return {
        "n": len(sub),
        "n_disagree": sum(not r["agree"] for r in sub),
        "kinds": dict(sorted(Counter(r["kind"] for r in sub).items())),
        "fields": dict(sorted(fields.items(), key=lambda kv: (-kv[1], kv[0]))),
        "top_level_fields": dict(sorted(top.items(), key=lambda kv: (-kv[1], kv[0]))),
        "patterns": [{"field": p[0], "r1": p[1], "r2": p[2], "items": n, "example": example[p]}
                     for p, n in sorted(pats.items(), key=lambda kv: (-kv[1], kv[0]))],
    }


def cross_check(rows: list, record_path=RECORD) -> list:
    """Lines saying where this script and the committed record differ (none expected)."""
    record = json.loads(Path(record_path).read_text())
    scored = {it["id"]: it["agree_full"] for it in record["items"]}
    return [f"{r['id']}: this script {r['agree']}, record {scored[r['id']]}"
            for r in rows if scored[r["id"]] != r["agree"]]


def main(argv: list) -> int:
    args = [a for a in argv if a != "--json"]
    if len(args) != 2:
        print(__doc__)
        return 2
    rows = analyse(*args)
    out = {k: tables(rows, k) for k in SUBSETS + ("all",)}
    out["differs_from_record"] = cross_check(rows)
    if "--json" in argv:
        out["items"] = [r for r in rows if not r["agree"]]
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    print("POST HOC. Not part of the score of round 2.")
    print(f"items whose agreement differs from round2.json: {len(out['differs_from_record'])}")
    for k in SUBSETS + ("all",):
        t = out[k]
        print(f"== {k}: {t['n']} items, {t['n_disagree']} disagree; by kind {t['kinds']}")
        for f, n in t["fields"].items():
            print(f"  {n:4d}  {f}")
        print("  -- patterns: items, field, reader 1 | reader 2, [first item]")
        for p in t["patterns"][:30]:
            print(f"  {p['items']:4d}  {p['field']}: {p['r1']} | {p['r2']}  [{p['example']}]")
    print("== disagreeing items of the bar subset")
    for r in rows:
        if r["bar"] and not r["agree"]:
            print(f"  {r['id']}  [{r['kind']}]  " + "; ".join(f"{p[0]}: {p[1]} | {p[2]}" for p in r["patterns"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
