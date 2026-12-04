"""s13.5 (iii): run layer 1 on every mutant of mutants.json and score it against its static key.
Usage: uv run python run_mutants.py MUTANT_DIR OUT.json   (MUTANT_DIR from mutate.py; each file's sha256 is checked)

Per (mutant, map):
* key INVALID (use before definition): the run must fail (UNKNOWN); row 'invalid', never 'detected'.
* key NO KEY: row 'no key', not scored.
* otherwise READ-BACK: the layer-1 verdict equals the key's, and for a table read (RK-FORM or AFFINE-BUT-INCONSISTENT)
  A, b, c, the stage y-coefficients and the output y-coefficient equal the key's exactly; for a keyed rejection the
  class equals the key's.
* ORDER-DETECTION: the profile of a result is (verdict, class) for a rejection or UNKNOWN, and for a table read
  (verdict, the rk_round2 autonomous and non-autonomous labels for p = 1..4, computed with every entry COMPUTED of
  radius 0 if the shortest decimal of its double is exactly it, else ulp/2: the same value rule for key and read).
  key_changed = the key's profile differs from the unmutated copy's key profile for the same map; verdict_changed =
  the layer-1 profile differs from the unmutated copy's layer-1 profile. Detected = verdict_changed. A mutant is
  EQUIVALENT when key_changed is false (own row). Order detection is correct iff verdict_changed == key_changed.
STOP RULE (s13.5): any read-back mismatch where layer 1 read a table and the mutant is not equivalent."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import sys
import types
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "adapters"))

import moose as moose_adapter  # noqa: E402
from physverify import rk_round2 as RR  # noqa: E402
from physverify.stepmap.recognise import ABI, ORDERS, RK_FORM, recognise  # noqa: E402

GLUE = (os.path.abspath(__file__), os.path.abspath(moose_adapter.__file__))
TABLE = (RK_FORM, ABI)
_cache = {}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _pyg_step(RungeKutta, order):
    def step(t, y, h, f):
        rk = RungeKutta(types.SimpleNamespace(explicitRHS=lambda u, tt: f(tt, u)))
        rk.order = order
        rk.time, rk.dt, rk.tMax, rk.u, rk.resU = t, h, 1, y, 0
        return rk.step()
    return step


def _entry(v: Fraction):
    exact = Fraction(repr(float(v))) == v
    return RR.Entry(v, RR.COMPUTED, Fraction(0) if exact else Fraction(math.ulp(float(v))) / 2)


def profile(r: dict):
    if r["verdict"] not in TABLE:
        return (r["verdict"], r.get("class"))
    A = tuple(tuple(Fraction(x) for x in row) for row in r["A"])
    b = tuple(Fraction(x) for x in r["b"])
    c = None if r.get("c") is None else tuple(Fraction(x) for x in r["c"])
    s = len(b)
    if s == 0 or any(A[i][j] for i in range(s) for j in range(i, s)):
        return (r["verdict"], "A not strictly lower triangular")
    k = (A, b, c)
    if k not in _cache:
        v = RR.verdicts([[_entry(x) for x in row] for row in A], [_entry(x) for x in b],
                        None if c is None else [_entry(x) for x in c], orders=ORDERS)
        _cache[k] = tuple((p, o["autonomous"]["label"], o["nonautonomous"]["label"]) for p, o in v["orders"].items())
    return (r["verdict"],) + _cache[k]


def _readback(key, got):
    if key["verdict"] != got["verdict"]:
        return False
    if key["verdict"] in TABLE:
        return all(key[f] == got.get(f) for f in ("A", "b", "c", "gamma", "gamma_out"))
    return key.get("class") == got.get("class")


def run(mutdir, out):
    doc = json.load(open(os.path.join(HERE, "mutants.json")))
    base_key, base_read, rows = {}, {}, []
    for m in doc["mutants"]:
        path = os.path.join(mutdir, f"{m['id']}.py")
        src = open(path, "rb").read()
        assert hashlib.sha256(src).hexdigest() == m["sha256"], f"{m['id']}: file differs from mutants.json"
        try:
            mod = _load(path, f"mut_{m['id']}")
            load_error = None
        except Exception as e:      # noqa: BLE001 (a mutant that does not import is INVALID)
            mod, load_error = None, f"{type(e).__name__}: {e}"
        for mp in m["maps"]:
            key = m["keys"][mp]
            if mod is None:
                got = {"verdict": "UNKNOWN", "error": load_error}
            else:
                step = _pyg_step(mod.RungeKutta, int(mp.split("=")[1])) if m["base"] == "pyGIMLi" else \
                    moose_adapter.table_maps(mod)[f"moose SSPRK.solveStep {mp}"]
                got = recognise(step, "state", None, GLUE, verdicts=False)
            if got.get("site"):
                got["site"] = os.path.basename(got["site"])     # <mutant id>.py:<line> (the dir is scratch)
            row = {"id": m["id"], "base": m["base"], "operator": m["operator"], "map": mp, "edit": m["edit"],
                   "key": key, "got": {k: got.get(k) for k in ("verdict", "class", "op", "site", "error", "A", "b",
                                                              "c", "c_note", "gamma", "gamma_out", "problems")}}
            if m["operator"] == "none":
                base_key[(m["base"], mp)] = profile(key) if key["verdict"] not in ("INVALID", "NO KEY") else None
                base_read[(m["base"], mp)] = profile(got)
                row["row"] = "base"
                row["readback"] = _readback(key, got)
                rows.append(row)
                continue
            if key["verdict"] == "INVALID":
                row["row"] = "invalid"
                row["ran"] = got["verdict"] != "UNKNOWN"
            elif key["verdict"] == "NO KEY":
                row["row"] = "no key"
            else:
                kp, gp = profile(key), profile(got)
                row["key_changed"] = kp != base_key[(m["base"], mp)]
                row["verdict_changed"] = gp != base_read[(m["base"], mp)]
                row["readback"] = _readback(key, got)
                row["table_read"] = got["verdict"] in TABLE
                row["row"] = "equivalent" if not row["key_changed"] else "non-equivalent"
                row["order_detection_correct"] = row["verdict_changed"] == row["key_changed"]
                row["key_profile"], row["read_profile"] = kp, gp
            rows.append(row)
    scored = [r for r in rows if r["row"] in ("equivalent", "non-equivalent")]
    noneq = [r for r in scored if r["row"] == "non-equivalent"]
    eq = [r for r in scored if r["row"] == "equivalent"]
    stop = [r for r in noneq if r["table_read"] and not r["readback"]]
    summary = {
        "mutants": len(doc["mutants"]) - 2, "mutant_map_pairs": sum(1 for r in rows if r["row"] != "base"),
        "base_readback": {f"{r['base']} {r['map']}": r["readback"] for r in rows if r["row"] == "base"},
        "invalid": sum(r["row"] == "invalid" for r in rows),
        "invalid_that_ran": sum(r["row"] == "invalid" and r["ran"] for r in rows),
        "no_key": sum(r["row"] == "no key" for r in rows),
        "non_equivalent": len(noneq), "equivalent": len(eq),
        "readback_ok_non_equivalent": sum(r["readback"] for r in noneq),
        "readback_ok_equivalent": sum(r["readback"] for r in eq),
        "detected_non_equivalent": sum(r["verdict_changed"] for r in noneq),
        "changed_equivalent": sum(r["verdict_changed"] for r in eq),
        "order_detection_correct": sum(r["order_detection_correct"] for r in scored),
        "by_operator": {},
        "stop_rule_rows": [r["id"] + " " + r["map"] for r in stop], "stop_rule": bool(stop)}
    for op in ("M1", "M2", "M3", "M4"):
        sub = [r for r in rows if r["operator"] == op]
        summary["by_operator"][op] = {
            "pairs": len(sub), "invalid": sum(r["row"] == "invalid" for r in sub),
            "equivalent": sum(r["row"] == "equivalent" for r in sub),
            "non_equivalent": sum(r["row"] == "non-equivalent" for r in sub),
            "readback_ok": sum(bool(r.get("readback")) for r in sub if r["row"] in ("equivalent", "non-equivalent")),
            "detected_non_equivalent": sum(bool(r.get("verdict_changed")) for r in sub if r["row"] == "non-equivalent")}
    with open(out, "w") as fh:
        json.dump({"summary": summary, "rows": rows}, fh, indent=1, default=str)
        fh.write("\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2]), indent=1))
