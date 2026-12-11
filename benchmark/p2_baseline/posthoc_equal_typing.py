"""Paper 2 non-model baseline, STEP 6, POST HOC (not preregistered): set 4's reading (b) count with both arms typed by
the same frozen layer B.

The plan (R4a) types the set 4 primary reader r1 by `benchmark/later_readings/layer_b_v4_r1.json`, while R1a types the
baseline by the frozen `benchmark/reading_layer_b.py` (cff9d2fd...). The preregistered count (eval/report.txt) compares
outputs typed by two different layer-B versions. This script re-types r1's set 4 readings
(`benchmark/later_readings/readings_v4_r1.json`) with the same `reading_layer_b.apply(readings)` call (no sentence
argument) that typed the baseline, scores both arms with score.py's `outcome_layer_a`, and counts again. It reads the
committed eval outputs only; it does not run the translator. Every input is checked by sha256 first (eval_score.PINS).

    uv run python -I benchmark/p2_baseline/posthoc_equal_typing.py           # write eval/posthoc_equal_typing.txt
    uv run python -I benchmark/p2_baseline/posthoc_equal_typing.py --check   # exit 1 if the file differs
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = ROOT / "benchmark"
OUT = HERE / "eval" / "posthoc_equal_typing.txt"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _kinds(item: dict) -> list[str]:
    return [c["layer_b"]["kind"] for c in item.get("claims") or []]


def build() -> str:
    es = _load("p2_eval_score_ph", HERE / "eval_score.py")
    errs = es.pin_errors()
    if errs:
        raise SystemExit("pinned input changed:\n  " + "\n  ".join(errs))
    sc = _load("p2_score_ph", HERE / "score.py")
    lb = _load("p2_reading_layer_b_ph", B / "reading_layer_b.py")
    dv = _load("p2_make_dev_view_ph", HERE / "make_dev_view.py")

    exposed = set(dv.POLICY_QUOTED)
    set4 = [i for i in dv.eval_ids()["4"] if i not in exposed]

    base_typed = {it["id"]: it for it in lb.apply(_json(HERE / "eval" / "readings.json"))["items"]}
    r1_file = {it["id"]: it for it in _json(B / "later_readings" / "layer_b_v4_r1.json")["items"]}
    r1_now = {it["id"]: it for it in lb.apply(_json(B / "later_readings" / "readings_v4_r1.json"))["items"]}

    base = {i: sc.outcome_layer_a(base_typed[i]) for i in set4}
    r1_old = {i: sc.outcome_layer_a(r1_file[i]) for i in set4}
    r1_new = {i: sc.outcome_layer_a(r1_now[i]) for i in set4}

    line1 = [i for i in set4 if base[i] != sc.NONE and r1_old[i] == sc.NONE]
    line2 = [i for i in set4 if base[i] != sc.NONE and r1_new[i] == sc.NONE]

    rep = ["POST HOC (not preregistered): set 4 reading (b) count with both arms typed by the same frozen layer B",
           "", "inputs: every eval_score.PINS sha256 holds; layer B benchmark/reading_layer_b.py "
           f"{es.PINS['benchmark/reading_layer_b.py']}; r1's preregistered typed file "
           f"benchmark/later_readings/layer_b_v4_r1.json {es._sha('benchmark/later_readings/layer_b_v4_r1.json')}",
           f"set 4, exposed excluded: {len(set4)} sentences", ""]
    for label, r1 in (("r1 typed by layer_b_v4_r1.json (R4a, preregistered)", r1_old),
                      ("r1 typed by the frozen layer B that typed the baseline (post hoc)", r1_new)):
        cb, cp = Counter(base.values()), Counter(r1.values())
        rep.append(f"[{label}] baseline in full {cb[sc.FULL]}, in part {cb[sc.PART]}, none {cb[sc.NONE]} | r1 in full "
                   f"{cp[sc.FULL]}, in part {cp[sc.PART]}, none {cp[sc.NONE]}")
    rep.append("")
    rep.append(f"LINE 1 (preregistered, R4a typing): set 4 reading (b) candidates {len(line1)}"
               + (" (" + ", ".join(line1) + ")" if line1 else ""))
    rep.append(f"LINE 2 (POST HOC, both arms typed by the same frozen layer B): set 4 reading (b) candidates "
               f"{len(line2)}" + (" (" + ", ".join(line2) + ")" if line2 else ""))
    rep.append("")
    moved = [i for i in set4 if _kinds(r1_file[i]) != _kinds(r1_now[i]) or r1_old[i] != r1_new[i]]
    rep.append(f"r1 items whose kinds or outcome move under equal typing: {len(moved)}")
    for i in moved:
        rep.append(f"  {i}: kinds {_kinds(r1_file[i])} -> {_kinds(r1_now[i])}; r1 outcome {r1_old[i]} -> {r1_new[i]}; "
                   f"baseline outcome {base[i]}" + ("; a line-1 candidate" if i in line1 else ""))
    return "\n".join(rep) + "\n"


def main(argv: list[str]) -> int:
    text = build()
    if "--check" in argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("eval/posthoc_equal_typing.txt is up to date" if same else "eval/posthoc_equal_typing.txt differs")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
