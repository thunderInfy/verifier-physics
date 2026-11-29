"""Write the readers' input for the reading-policy measurement (benchmark/READING_POLICY_PREREG.md, section 1).

Two files, both in this directory:

  v1_dev_stripped.jsonl   the dev half of v1 (benchmark/outside/items.jsonl, half = sha256(source_id) % 2 == 0,
                          the rule of FROZEN.md, run_dev.py and strip_heldout.py), in the order of items.jsonl
  stripped_all.jsonl      all 271 items, in this fixed order:
                            1. v1 dev       (v1_dev_stripped.jsonl, 99 items)
                            2. v1 held-out  (benchmark/outside/heldout_stripped.jsonl, 77 items, file order)
                            3. v2           (benchmark/outside_v2/stripped.jsonl, 95 items, file order)

Every row has exactly the five fields a reader may see: id, sentence, scheme, hypotheses, location. Every
expected_*, justification, property, source_id and text_note field is dropped. heldout_stripped.jsonl names its
id field `item_id`; it is renamed to `id` here, and nothing else in a row is changed. The two existing stripped
files are copied row by row, not rebuilt, so the readers get what the earlier blind readers got. The 4 known-false
entries of v1 (benchmark/outside/known_false.jsonl) are in none of the three sources and are not included.

Run: python3 -I benchmark/policy_dev/strip_all.py. Prints only counts.
"""

import hashlib
import json
from pathlib import Path

D = Path(__file__).resolve().parent
BENCH = D.parent
ALLOWED = ("id", "sentence", "scheme", "hypotheses", "location")


def half(source_id):
    # Same rule as benchmark/outside/FROZEN.md, run_dev.py and strip_heldout.py.
    return "dev" if int(hashlib.sha256(source_id.encode()).hexdigest(), 16) % 2 == 0 else "heldout"


def _rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def v1_dev_rows(items_path=BENCH / "outside" / "items.jsonl"):
    return [{k: o[k] for k in ALLOWED} for o in _rows(items_path) if half(o["source_id"]) == "dev"]


def v1_heldout_rows(path=BENCH / "outside" / "heldout_stripped.jsonl"):
    return [{"id": o["item_id"], "sentence": o["sentence"], "scheme": o["scheme"],
             "hypotheses": o["hypotheses"], "location": o["location"]} for o in _rows(path)]


def v2_rows(path=BENCH / "outside_v2" / "stripped.jsonl"):
    return [{k: o[k] for k in ALLOWED} for o in _rows(path)]


def all_rows():
    return v1_dev_rows() + v1_heldout_rows() + v2_rows()


def dump(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def main():
    dev, held, v2 = v1_dev_rows(), v1_heldout_rows(), v2_rows()
    (D / "v1_dev_stripped.jsonl").write_text(dump(dev))
    (D / "stripped_all.jsonl").write_text(dump(dev + held + v2))
    print(f"v1 dev: {len(dev)}; v1 held-out: {len(held)}; v2: {len(v2)}; all: {len(dev) + len(held) + len(v2)}")


if __name__ == "__main__":
    main()
