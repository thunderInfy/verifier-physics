"""POST HOC, not part of the preregistered score. Counts where two readings files differ, field by field.

Usage: python3 -I benchmark/policy_dev/posthoc_disagreements.py R1.json R2.json [--json]

Reads the two readings files and the helpers of compare.py; changes nothing and scores nothing. It was written
after the preregistered comparison had been run and committed.

Each item falls into one kind: the forms are equal; one reader gave a form and the other a reason code; both gave
different reason codes; both gave forms with a different number of claims; or both gave forms with the same number
of claims ("aligned"). Only aligned items are looked at field by field, with the claims paired in the order
round 1 was scored in (`item_form_v1` of benchmark/reading_schema.py). A pattern is (field, value of reader 1, value of reader 2) for one such pair of claims; for
`hypotheses`, `alternative` and `sub_checks` it is one entry that only one reader has. A pattern is counted once
per item.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
ABSENT = "<absent>"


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


def analyse(r1_path, r2_path) -> list:
    """One row per item: its kind and its patterns."""
    cmp_ = _compare()
    schema = cmp_.schema
    ids = cmp_.item_ids()
    r1, r2 = (json.loads(Path(p).read_text()) for p in (r1_path, r2_path))
    excluded = set(cmp_.EXCLUDED_18)
    rows = []
    for i, x, y in zip(ids, r1["items"], r2["items"]):
        # round 1 as it was scored: ties of the sort key keep the order written (prereg section 9, point 5)
        a, b = schema.item_form_v1(x), schema.item_form_v1(y)
        in_s = "claims" in a or "claims" in b
        row = {"id": i, "all": True, "S": in_s, "bar": in_s and i not in excluded, "agree": a == b,
               "kind": "equal", "patterns": []}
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
    fields, pats, example = Counter(), Counter(), {}
    for r in sub:
        for f in sorted({p[0] for p in r["patterns"]}):
            fields[f] += 1
        for p in r["patterns"]:
            pats[p] += 1
            example.setdefault(p, r["id"])
    return {
        "n": len(sub),
        "n_disagree": sum(not r["agree"] for r in sub),
        "kinds": dict(sorted(Counter(r["kind"] for r in sub).items())),
        "fields": dict(sorted(fields.items(), key=lambda kv: (-kv[1], kv[0]))),
        "patterns": [{"field": p[0], "r1": p[1], "r2": p[2], "items": n, "example": example[p]}
                     for p, n in sorted(pats.items(), key=lambda kv: (-kv[1], kv[0]))],
    }


def main(argv: list) -> int:
    args = [a for a in argv if a != "--json"]
    if len(args) != 2:
        print(__doc__)
        return 2
    rows = analyse(*args)
    out = {k: tables(rows, k) for k in ("bar", "S", "all")}
    if "--json" in argv:
        out["items"] = [r for r in rows if not r["agree"]]
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    for k, t in out.items():
        print(f"== {k}: {t['n']} items, {t['n_disagree']} disagree; by kind {t['kinds']}")
        for f, n in t["fields"].items():
            print(f"  {n:4d}  {f}")
        print("  -- patterns: items, field, reader 1 | reader 2, [first item]")
        for p in t["patterns"][:30]:
            print(f"  {p['items']:4d}  {p['field']}: {p['r1']} | {p['r2']}  [{p['example']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
