"""Write the reader-facing views of outside benchmarks v3 and v4 for the later readings
(benchmark/READING_POLICY_PREREG.md, section 11).

view_v3.jsonl and view_v4.jsonl, in this directory, have one line per item of the set's items.jsonl, in the same
order, with exactly the five fields the reading policy names as its input, in the shape of the view the policy
was measured with (benchmark/policy_dev/stripped_all.jsonl):

    id, sentence, scheme, hypotheses, location
    each entry of hypotheses: {"hypothesis": <the entry's `text`>, "location": <the entry's `location`>}

Everything else is dropped: source_id, quantifier, quantifier_kind, quantified_over, expected_alone,
expected_with_hypotheses, justification, counterexample_degenerate, property, and the `standing` flag of a
hypothesis. The text of no field is changed. No known_false.jsonl is part of a view.

The view of the first reading of v3, benchmark/outside_v3/stripped.jsonl (written by strip_v3.py there), is not
edited and not used. It carries two things more: the collector's `quantifier_kind` of each item and the
`standing` flag of each hypothesis; and it names the text of a hypothesis `text`.

The views are written here and not into the sets' directories: nothing is added to a set's directory before it
is read.

Run: python3 -I benchmark/later_readings/strip_views.py. Prints only counts.
"""

import json
from pathlib import Path

D = Path(__file__).resolve().parent
BENCH = D.parent
SETS = {"v3": BENCH / "outside_v3" / "items.jsonl", "v4": BENCH / "outside_v4" / "items.jsonl"}
ALLOWED = ("id", "sentence", "scheme", "hypotheses", "location")
HYPOTHESIS_KEYS = ("hypothesis", "location")


def stripped_rows(items_path):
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


def main(out_dir=D, sets=None):
    for name, items_path in (sets or SETS).items():
        rows = stripped_rows(items_path)
        (Path(out_dir) / f"view_{name}.jsonl").write_text(dump(rows))
        print(f"{name}: items: {len(rows)}; hypothesis entries: {sum(len(r['hypotheses']) for r in rows)}")


if __name__ == "__main__":
    main()
