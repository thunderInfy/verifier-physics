"""Paper 2 non-model baseline: the dev file for the clean-room rule author (plan entry
benchmark/prereg/20261211T032608Z-paper2-nonmodel-baseline-plan.md, R2 and R2a).

Writes benchmark/p2_baseline/dev_sentences.json: the 138 sentences of the dev split, in the stripped view the
policy readers had (benchmark/policy_dev/stripped_all.jsonl: id, sentence, scheme, hypotheses, location; nothing
else). The dev split (R2) is the part of outside sets v1 and v2 that is not eval:
  (i)   set 1's development half, the ids of benchmark/outside/dev_readings.json (99);
  (ii)  set 1's contaminated held-out ids, `contaminated_items` of benchmark/outside/heldout_verdicts.json (35);
  (iii) set 2's contaminated ids, source_id borges_costa_don_2006_wenoz (CONTAMINATED in outside_v2/run_v2.py) (4).

`eval_ids()` gives the 286 eval ids of R4, used by the test to check the file holds none of them.

    uv run python -I benchmark/p2_baseline/make_dev_view.py           # write the file
    uv run python -I benchmark/p2_baseline/make_dev_view.py --check   # exit 1 if the file differs
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "benchmark"
OUT = Path(__file__).resolve().parent / "dev_sentences.json"
STRIPPED = B / "policy_dev" / "stripped_all.jsonl"
FIELDS = ("id", "sentence", "scheme", "hypotheses", "location")
V2_CONTAMINATED_SOURCE = "borges_costa_don_2006_wenoz"
# R2b: the exposed eval ids, left out of R6, R7 (a), R7 (b) and the class count. The plan entry listed 9; the
# freeze entry's repeat of the check (`r2b_exposed`) found a 10th, triangles:10, a near-duplicate of the
# policy-quoted dev sentence zhang_shu_2010_maxprinciple:13, confirmed by the team in the freeze relabel entry
# (benchmark/prereg/*-paper2-nonmodel-baseline-freeze-relabel.md) and treated like triangles:12.
POLICY_QUOTED = ("barsukow_uzh_notes:01", "barsukow_uzh_notes:13", "barsukow_uzh_notes:14",
                 "gottlieb_shu_1998_tvdrk:04", "gottlieb_shu_1998_tvdrk:09", "gottlieb_shu_tadmor_2001_ssp:12",
                 "kurganov_tadmor_2000_central:07", "zhang_shu_2010_euler_positivity:01",
                 "zhang_xia_shu_2012_triangles:10", "zhang_xia_shu_2012_triangles:12")
POLICY = B / "READING_POLICY.md"
R2B_PREFIX = 40


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def _json(p: Path):
    return json.loads(p.read_text())


def items(set_dir: str) -> dict[str, dict]:
    return {r["id"]: r for r in _jsonl(B / set_dir / "items.jsonl")}


def set1_contaminated() -> list[str]:
    return list(_json(B / "outside" / "heldout_verdicts.json")["contaminated_items"])


def dev_ids() -> list[str]:
    """The 138 ids of R2, in the order (i), (ii), (iii)."""
    dev = [e["id"] for e in _json(B / "outside" / "dev_readings.json")["items"]]
    v2 = [i for i, r in items("outside_v2").items() if r["source_id"] == V2_CONTAMINATED_SOURCE]
    return dev + set1_contaminated() + v2


def eval_ids() -> dict[str, list[str]]:
    """The 286 eval ids of R4, per set."""
    contaminated = set(set1_contaminated())
    s1 = [e["id"] for e in _json(B / "outside" / "heldout_readings.json")["items"] if e["id"] not in contaminated]
    s2 = [i for i, r in items("outside_v2").items() if r["source_id"] != V2_CONTAMINATED_SOURCE]
    return {"1": s1, "2": s2, "3": list(items("outside_v3")), "4": list(items("outside_v4"))}


def eval_sentences() -> dict[str, str]:
    its = {**items("outside"), **items("outside_v2"), **items("outside_v3"), **items("outside_v4")}
    return {i: its[i]["sentence"] for ids in eval_ids().values() for i in ids}


def r2b_exposed() -> list[str]:
    """The R2b check as the freeze entry repeated it: an eval id is exposed if the id string occurs in the policy,
    or the first R2B_PREFIX characters of its sentence (whitespace collapsed) occur in the whitespace-collapsed
    policy. Sorted ids."""
    pol = POLICY.read_text(encoding="utf-8")
    flat = " ".join(pol.split())
    return sorted(i for i, s in eval_sentences().items() if i in pol or " ".join(s.split())[:R2B_PREFIX] in flat)


def build() -> str:
    view = {r["id"]: r for r in _jsonl(STRIPPED)}
    rows = []
    for i in dev_ids():
        r = view[i]
        assert set(r) == set(FIELDS), (i, sorted(r))
        rows.append({k: r[k] for k in FIELDS})
    return json.dumps(rows, indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    text = build()
    if "--check" in argv:
        same = OUT.exists() and OUT.read_text() == text
        print("dev_sentences.json is up to date" if same else "dev_sentences.json differs from the generator")
        return 0 if same else 1
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(json.loads(text))} sentences")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
