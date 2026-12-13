"""Intersect the pinned run's specs with the empty-set (vacuity) sweep.

Usage: uv run python research/next-paper/p1-rejudge/sweep_scan.py   -> out/sweep_scan.json

The sweep (benchmark/later_readings/empty_set_sweep.json) puts, at every (claim kind, key) of its `pairs` whose
value is a range, a bound or a list, a value that empties the set the claim quantifies over: a reversed range
(lo > hi), a bound 0 or negative, an empty list. Its 255 inputs are specs it generated, not committed ones, so the
question for the pin is whether any spec the pinned run judged carries such a value at a swept key. For every
pinned unit of the scheme layer (schemes/, benchmark/scheme-claims readings, outside dev readings) this reads the
spec file as it was at the pinned commit (git show 1d73a80:<path>) with the unit's override applied, and looks up
every swept key. The variational and kernel files are not of the sweep's layers; their `domain` lists are
reported if empty.
"""
from __future__ import annotations

import json
import os
import subprocess
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN_COMMIT = "1d73a80e0d344eefb250d34cc0ba3649686009d1"
STORE = ROOT / "papers" / "scheme-claims" / "lean_measured_b2cafbe.json"
SWEEP = ROOT / "benchmark" / "later_readings" / "empty_set_sweep.json"


def show(rev: str, path: str) -> dict | None:
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def lookup(obj, path: str) -> list:
    """Values at a dotted key; `name[]` iterates a list."""
    vals = [obj]
    for part in path.split("."):
        nxt = []
        for v in vals:
            if part.endswith("[]"):
                lst = v.get(part[:-2]) if isinstance(v, dict) else None
                nxt += lst if isinstance(lst, list) else []
            elif isinstance(v, dict) and part in v:
                nxt.append(v[part])
        vals = nxt
    return vals


def num(x):
    try:
        return Fraction(str(x))
    except (ValueError, ZeroDivisionError):
        return None


def emptying(v, typ: str) -> str | None:
    """The sweep's own input forms, by the key's type: range -> lo > hi; bound -> negative (0 is reported too, but
    the paper counts a bound 0 as one point, not empty); list -> empty."""
    if typ == "list":
        return "empty list" if isinstance(v, list) and not v else None
    if typ == "range":
        if isinstance(v, list) and len(v) == 2 and all(num(x) is not None for x in v) and num(v[0]) > num(v[1]):
            return "reversed range"
        return None
    if typ == "bound" and not isinstance(v, (list, dict)) and num(v) is not None:
        return "negative bound" if num(v) < 0 else "zero bound (one point)" if num(v) == 0 else None
    return None


def spec_of(uid: str, kind: str) -> tuple[str, dict | None]:
    if kind in ("schemes", "variational", "kernels"):
        return uid, show(PIN_COMMIT, uid)
    base = {"bench": "benchmark/scheme-claims", "outside": "benchmark/outside/specs"}[kind]
    rel, override = json.loads(uid.split(" ", 1)[1])
    path = os.path.normpath(f"{base}/{rel}")
    s = show(PIN_COMMIT, path)
    if s is None:
        return path, None
    for k, v in override.items():      # as bench._spec applies an override: one level deep
        s[k] = {**s[k], **v} if isinstance(v, dict) and isinstance(s.get(k), dict) else v
    return path, s


def main() -> None:
    store, sweep = json.loads(STORE.read_text()), json.loads(SWEEP.read_text())
    keys = sorted({k for _, k in sweep["pairs"]})
    types = {i["key"]: i["type"] for i in sweep["inputs"]}
    for k in keys:
        types.setdefault(k, "list" if k in sweep["list_keys"] else "untyped")
    rows, missing = [], []
    for uid, rec in store["specs"].items():
        path, spec = spec_of(uid, rec["kind"])
        if spec is None:
            missing.append({"uid": uid, "path": path})
            continue
        hits = []
        if rec["kind"] in ("variational", "kernels"):
            if "domain" in spec and spec["domain"] == []:
                hits.append({"key": "domain", "value": [], "why": "empty list"})
        else:
            for k in keys:
                for v in lookup(spec, k):
                    why = emptying(v, types[k])
                    if why:
                        hits.append({"key": k, "value": v, "why": why})
        nver = sum(c["verdict"] == "VERIFIED" for c in rec["claims"])
        rows.append({"uid": uid, "kind": rec["kind"], "path": path, "pinned_verified": nver, "hits": hits})
    out = {"pin_commit": PIN_COMMIT, "swept_keys": types, "units": len(store["specs"]),
           "units_read": len(rows), "unreadable": missing,
           "units_with_hit": [r for r in rows if r["hits"]], "rows": rows}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "sweep_scan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(f"{len(rows)} of {len(store['specs'])} pinned units read at {PIN_COMMIT[:8]}; unreadable {len(missing)}; "
          f"with a swept key holding an emptying value: {len(out['units_with_hit'])}")
    for r in out["units_with_hit"]:
        print("  ", r["uid"], r["pinned_verified"], r["hits"])


if __name__ == "__main__":
    main()
