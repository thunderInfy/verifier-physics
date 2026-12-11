"""Paper 2 non-model baseline, STEP 4 input: the eval file for the ONE run of the frozen translator (plan entry
benchmark/prereg/20261211T032608Z-paper2-nonmodel-baseline-plan.md, R4; freeze entry
benchmark/prereg/20261211T045214Z-paper2-nonmodel-baseline-freeze.md, "STEP 4 command").

Writes benchmark/p2_baseline/eval/eval_sentences.json: the 286 eval ids of `make_dev_view.eval_ids()`, in that
order (sets 1, 2, 3, 4), in the same stripped view as dev_sentences.json (same JSON layout, same fields in the same
order, hypotheses as {"hypothesis", "location"} entries):
  sets 1-2  the row of benchmark/policy_dev/stripped_all.jsonl, as make_dev_view.py takes it for the dev file;
  sets 3-4  built from the set's items.jsonl by the convention of benchmark/later_readings/strip_views.py (the
            later readers' view, shaped like stripped_all.jsonl); set 3 rows carry one field more,
            `quantifier_kind` (the every/some marker set 3's primary reader saw in benchmark/outside_v3/
            stripped.jsonl), last. The frozen translator reads only `id`, `sentence` and `scheme`
            (translator.py `translate`, `build_claims`, `scheme_text`), so the extra field and the hypotheses'
            shape cannot change its output; they are kept so the file is the readers' view.

    uv run python -I benchmark/p2_baseline/make_eval_view.py           # write the file
    uv run python -I benchmark/p2_baseline/make_eval_view.py --check   # exit 1 if the file differs
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = ROOT / "benchmark"
OUT = HERE / "eval" / "eval_sentences.json"
FIELDS = ("id", "sentence", "scheme", "hypotheses", "location")
SET3_MARKER = "quantifier_kind"
# The freeze entry's sha256 of the id list (one id per line, sets 1, 2, 3, 4 in generator order, trailing newline).
ID_LIST_SHA256 = "2db73c0d104ac9e017e7e7c0ce88de7929bd024c9c505f8d2eab89cea46fd4a6"


def _dev_view():
    spec = importlib.util.spec_from_file_location("p2_make_dev_view", HERE / "make_dev_view.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def id_list_sha256(ids: dict[str, list[str]]) -> str:
    return hashlib.sha256("".join(i + "\n" for s in "1234" for i in ids[s]).encode("utf-8")).hexdigest()


def _from_items(o: dict) -> dict:
    """strip_views.py's row: the five fields, each hypothesis as {"hypothesis": text, "location": location}."""
    return {"id": o["id"], "sentence": o["sentence"], "scheme": o["scheme"],
            "hypotheses": [{"hypothesis": h["text"], "location": h["location"]} for h in o["hypotheses"]],
            "location": o["location"]}


def rows() -> list[dict]:
    dv = _dev_view()
    ev = dv.eval_ids()
    sha = id_list_sha256(ev)
    assert sha == ID_LIST_SHA256, f"eval id list sha256 {sha} is not the freeze entry's"
    stripped = {r["id"]: r for r in dv._jsonl(dv.STRIPPED)}
    out = []
    for s in ("1", "2"):
        for i in ev[s]:
            r = stripped[i]
            assert set(r) == set(FIELDS), (i, sorted(r))
            out.append({k: r[k] for k in FIELDS})
    for s, d in (("3", "outside_v3"), ("4", "outside_v4")):
        its = dv.items(d)
        for i in ev[s]:
            row = _from_items(its[i])
            if s == "3":
                row[SET3_MARKER] = its[i][SET3_MARKER]
            out.append(row)
    return out


def build() -> str:
    return json.dumps(rows(), indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    text = build()
    if "--check" in argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("eval_sentences.json is up to date" if same else "eval_sentences.json differs from the generator")
        return 0 if same else 1
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(json.loads(text))} sentences; "
          f"sha256 {hashlib.sha256(text.encode('utf-8')).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
