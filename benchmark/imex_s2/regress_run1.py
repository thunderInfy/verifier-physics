"""Re-run readings (a) and (b) on every key of out/INPUTS.json and compare with the recorded out/run_1.json.

    uv run python benchmark/imex_s2/regress_run1.py [--keys N]

A check after a change to the readers' code (first: the shared entry-language parser, physverify/literal_expr.py):
the verdict dicts of imex_box.imex_order_box_lit and identify.decide_imex_b, and the variable lists of both readers,
must equal run 1's record, every certificate included, timing fields excluded ("seconds" at any depth, and the
witness search's wall-time counters if any). Nothing is written; run_1.json is read only. Exit 1 on a difference.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from physverify import identify, imex_box  # noqa: E402

import run_s2  # noqa: E402

TIMING = {"seconds", "elapsed", "wall_seconds", "time"}
# top-level keys of reading (a) added after run 1, not in its record, so not compared: "steps" (2026-12-17, the
# search steps used; outside the certificate)
ADDED_A = {"steps"}


def _clean(x):
    """JSON round trip (as the run file was written), timing keys dropped."""
    x = json.loads(json.dumps(x, ensure_ascii=False, default=str))

    def walk(v):
        if isinstance(v, dict):
            return {k: walk(w) for k, w in v.items() if k not in TIMING}
        if isinstance(v, list):
            return [walk(w) for w in v]
        return v
    return walk(x)


def _diff(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{path}.{k}: only in {'recorded' if k in a else 'now'}")
            else:
                out += _diff(a[k], b[k], f"{path}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in _diff(x, y, f"{path}[{i}]")]
    return [] if a == b else [f"{path}: recorded {a!r} now {b!r}"[:400]]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", type=int, default=None)
    a = ap.parse_args(argv)
    inputs = json.loads((HERE / "out" / "INPUTS.json").read_text(encoding="utf-8"))["keys"]
    rec = {k["key"]: k for k in json.loads((HERE / "out" / "run_1.json").read_text(encoding="utf-8"))["keys"]}
    n_keys = n_a = n_b = n_v = 0
    bad = []
    for k in inputs[:a.keys]:
        lit, r = k.get("literal"), rec[k["key"]]
        n_keys += 1
        if k["class"] == "X":
            continue
        if lit is not None:
            va, how = run_s2.variables_a(lit, k["p"])
            vb = run_s2.variables_b(lit)
            now = {"a": va, "a_read_by": how, "b": vb}
            was = {x: r["variables"][x] for x in ("a", "a_read_by", "b")}
            n_v += 1
            bad += [f"{k['key']} variables{d}" for d in _diff(was, now)]
        if "a" in k["runs"]:
            v = imex_box.imex_order_box_lit(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], k["p"])
            n_a += 1
            v = {x: w for x, w in v.items() if x not in ADDED_A}
            bad += [f"{k['key']} (a){d}" for d in _diff(_clean(r["a"]["raw"]), _clean(v))]
        if "b" in k["runs"]:
            v = identify.decide_imex_b(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], k["p"])
            n_b += 1
            bad += [f"{k['key']} (b){d}" for d in _diff(_clean(r["b"]["raw"]), _clean(v))]
        print(f"{k['key']:40} {'ok' if not bad else 'DIFF'}", flush=True)
    print(f"keys {n_keys}; variable lists {n_v}; reading (a) {n_a}; reading (b) {n_b}; differences {len(bad)}")
    for d in bad:
        print("  " + d)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
