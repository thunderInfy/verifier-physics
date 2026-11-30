"""Write the reader-facing view of outside benchmark v3 for its re-read under the frozen reading policy
(benchmark/READING_POLICY_PREREG.md, section 11).

view.jsonl has one line per item of items.jsonl, in the same order, with exactly the five fields the
reading policy names as its input, in the shape of the view the policy was measured with
(benchmark/policy_dev/stripped_all.jsonl):

    id, sentence, scheme, hypotheses, location
    each entry of hypotheses: {"hypothesis": <the entry's `text`>, "location": <the entry's `location`>}

The view of the first reading, stripped.jsonl (written by strip_v3.py), is not edited and not used for the
re-read. It carries two things more: the collector's `quantifier_kind` of each item and the `standing` flag of
each hypothesis; and it names the text of a hypothesis `text`. The text of no field is changed here.

Run: python3 -I benchmark/outside_v3/strip_v3_view.py. Prints only counts.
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
