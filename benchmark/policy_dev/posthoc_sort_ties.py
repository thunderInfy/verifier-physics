"""POST HOC, not part of any preregistered score. Counts what the canonical-order tie does to round 1.

Usage: python3 -I benchmark/policy_dev/posthoc_sort_ties.py R1.json R2.json [--json]

Round 1 was scored with the order `item_form_v1` of benchmark/reading_schema.py: claims sorted by
(`property`, `class_family`, `polarity`) and, where these are equal, left in the order the reader wrote them. Two
readers who write two such claims in opposite order then disagree on the item. This script counts, for two
readings files,

  - the items in which a reader has two claims with an equal sort key;
  - the items that disagree under the round-1 order and agree under the total order of `item_form` (tie broken
    by the canonical JSON of the claim's form), and the other way round;
  - full-form agreement on the round-1 bar subset under both orders.

It reads the two files and writes nothing. It does not replace the round-1 result.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent


def _compare():
    spec = importlib.util.spec_from_file_location("policy_dev_compare", D / "compare.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def has_equal_key(item: dict, schema) -> bool:
    if "reason" in item:
        return False
    keys = [schema.sort_key_v1(schema.form(c)) for c in item["claims"]]
    return len(keys) != len(set(keys))


def analyse(r1_path, r2_path) -> dict:
    cmp_ = _compare()
    schema = cmp_.schema
    ids = cmp_.item_ids()
    r1, r2 = (json.loads(Path(p).read_text()) for p in (r1_path, r2_path))
    excluded = set(cmp_.EXCLUDED_18)
    out = {"n_items": len(ids), "equal_key_r1": [], "equal_key_r2": [], "disagree_v1_agree_total": [],
           "agree_v1_disagree_total": [], "bar": {"n": 0, "agree_v1": 0, "agree_total": 0}}
    for i, x, y in zip(ids, r1["items"], r2["items"]):
        if has_equal_key(x, schema):
            out["equal_key_r1"].append(i)
        if has_equal_key(y, schema):
            out["equal_key_r2"].append(i)
        v1 = schema.item_form_v1(x) == schema.item_form_v1(y)
        total = schema.item_form(x) == schema.item_form(y)
        if total and not v1:
            out["disagree_v1_agree_total"].append(i)
        if v1 and not total:
            out["agree_v1_disagree_total"].append(i)
        if ("claims" in x or "claims" in y) and i not in excluded:
            out["bar"]["n"] += 1
            out["bar"]["agree_v1"] += v1
            out["bar"]["agree_total"] += total
    out["equal_key_either"] = sorted(set(out["equal_key_r1"]) | set(out["equal_key_r2"]))
    return out


def main(argv: list) -> int:
    args = [a for a in argv if a != "--json"]
    if len(args) != 2:
        print(__doc__)
        return 2
    out = analyse(*args)
    if "--json" in argv:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    b = out["bar"]
    print(f"items with two claims of equal sort key: reader 1 {len(out['equal_key_r1'])}, "
          f"reader 2 {len(out['equal_key_r2'])}, either {len(out['equal_key_either'])}")
    print(f"disagree under the round-1 order, agree under the total order: {len(out['disagree_v1_agree_total'])} "
          f"{out['disagree_v1_agree_total']}")
    print(f"agree under the round-1 order, disagree under the total order: {len(out['agree_v1_disagree_total'])}")
    print(f"round-1 bar subset ({b['n']} items): {b['agree_v1']} agree under the round-1 order, "
          f"{b['agree_total']} under the total order")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
