"""Write the reader-facing view of outside benchmark v4 (benchmark/READING_POLICY_PREREG.md, section 11).

view.jsonl has one line per item of items.jsonl, in the same order, with exactly the five fields the reading
policy names as its input, in the shape of the view the policy was measured with
(benchmark/policy_dev/stripped_all.jsonl):

    id, sentence, scheme, hypotheses, location
    each entry of hypotheses: {"hypothesis": <the entry's `text`>, "location": <the entry's `location`>}

Everything else is dropped: source_id, quantifier, quantifier_kind, quantified_over, expected_alone,
expected_with_hypotheses, justification, counterexample_degenerate, property, and the `standing` flag of a
hypothesis. The text of no field is changed. known_false.jsonl is not part of the view.

Run: python3 -I benchmark/outside_v4/strip_v4.py. Prints only counts.
"""

import json
from pathlib import Path

D = Path(__file__).resolve().parent
ALLOWED = ("id", "sentence", "scheme", "hypotheses", "location")
HYPOTHESIS_KEYS = ("hypothesis", "location")


def stripped_rows(items_path=D / "items.jsonl"):
    rows = []
    for line in Path(items_path).read_text().splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        rows.append({
            "id": o["id"],
            "sentence": o["sentence"],
            "scheme": o["scheme"],
            "hypotheses": [{"hypothesis": h["text"], "location": h["location"]} for h in o["hypotheses"]],
            "location": o["location"],
        })
    return rows


def dump(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def main():
    rows = stripped_rows()
    (D / "view.jsonl").write_text(dump(rows))
    print(f"items: {len(rows)}; hypothesis entries: {sum(len(r['hypotheses']) for r in rows)}")


if __name__ == "__main__":
    main()
