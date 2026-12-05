"""s13.5 (iii): run layer 1 on every mutant of mutants.json and score it against its static key (shared scorer: the
Julia mutants are scored by score() too, from run_mutants_jl.py).
Usage: uv run python run_mutants.py MUTANT_DIR OUT.json [RUN1_RESULTS.json]
(MUTANT_DIR from mutate.py; each file's sha256 is checked. RUN1_RESULTS: the first run's results, for the re-score
check of the s13.3 amendment, item (5).)

Per (mutant, map):
* key INVALID (use before definition, or a Julia file Meta.parse rejects): the run must fail (UNKNOWN); row
  'invalid', never 'detected'.
* key NO KEY: row 'no key', not scored.
* otherwise READ-BACK: the layer-1 verdict equals the key's, and for a table read (RK-FORM or AFFINE-BUT-INCONSISTENT)
  A, b, c, the stage y-coefficients and the output y-coefficient equal the key's exactly and the table_kind (amended
  y-rule) equals the key's; for a keyed rejection the class equals the key's. The y-coefficients' metadata (n, S) of
  key and read are compared too and reported (bound agreement); it is not part of read-back.
* ORDER-DETECTION: the profile of a result is (verdict, class) for a rejection or UNKNOWN, and for a table read
  (verdict, table_kind, the rk_round2 autonomous and non-autonomous labels for p = 1..4, computed with every entry
  COMPUTED of radius 0 if the double is dyadic with denominator <= 2^20, else ulp/2: the same value rule for key and
  read). key_changed = the key's profile differs from the unmutated copy's key profile for the same map;
  verdict_changed = the layer-1 profile differs from the unmutated copy's layer-1 profile. Detected = verdict_changed.
  A mutant is EQUIVALENT BY PROFILE when key_changed is false (own row; this never says the method is unchanged).
  Order detection is correct iff verdict_changed == key_changed.
* MARGIN (amendment (5)): for a read AFFINE-BUT-INCONSISTENT, every INCONSISTENT y-coefficient gives gap/bound
  ('exact' when the coefficient is EXACT, bound 0); the row's margin is the largest ratio among them (the evidence
  the detection rests on) and min_ratio the smallest.
STOP RULE (s13.5 + amendment (5)): any read-back mismatch where layer 1 read a table and the mutant is not
equivalent; any mutant detected in run 1 that is not detected now; any detected AFFINE-BUT-INCONSISTENT mutant whose
margin is within 100 times its bound (gap/bound <= 100)."""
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

from physverify import rk_round2 as RR  # noqa: E402
from physverify.stepmap.forms import SMALL_DYADIC  # noqa: E402
from physverify.stepmap.recognise import ABI, ORDERS, RK_FORM, recognise  # noqa: E402

TABLE = (RK_FORM, ABI)
MARGIN = 100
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
    exact = v.denominator <= SMALL_DYADIC
    return RR.Entry(v, RR.COMPUTED, Fraction(0) if exact else Fraction(math.ulp(float(v))) / 2)


def profile(r: dict):
    if r["verdict"] not in TABLE:
        return (r["verdict"], r.get("class"))
    A = tuple(tuple(Fraction(x) for x in row) for row in r["A"])
    b = tuple(Fraction(x) for x in r["b"])
    c = None if r.get("c") is None else tuple(Fraction(x) for x in r["c"])
    s = len(b)
    if s == 0 or any(A[i][j] for i in range(s) for j in range(i, s)):
        return (r["verdict"], r.get("table_kind"), "A not strictly lower triangular")
    k = (A, b, c)
    if k not in _cache:
        v = RR.verdicts([[_entry(x) for x in row] for row in A], [_entry(x) for x in b],
                        None if c is None else [_entry(x) for x in c], orders=ORDERS)
        _cache[k] = tuple((p, o["autonomous"]["label"], o["nonautonomous"]["label"]) for p, o in v["orders"].items())
    return (r["verdict"], r.get("table_kind")) + _cache[k]


def _readback(key, got):
    if key["verdict"] != got["verdict"]:
        return False
    if key["verdict"] in TABLE:
        return all(key[f] == got.get(f) for f in ("A", "b", "c", "gamma", "gamma_out", "table_kind"))
    return key.get("class") == got.get("class")


def _bounds_agree(key, got):
    ky, gy = key.get("y_rule"), got.get("y_rule")
    if not ky or not gy or len(ky) != len(gy):
        return None
    return all(a["n"] == b["n"] and a["S"] == b["S"] for a, b in zip(ky, gy))


def margin(got):
    """(largest, smallest) gap/bound over the INCONSISTENT y-coefficients of a read; 'exact' for an EXACT one."""
    ratios = []
    for y in got.get("y_rule") or []:
        if y["status"] != "INCONSISTENT":
            continue
        if y["kind"] == "EXACT":
            ratios.append("exact")
        elif y["bound"] is None:
            ratios.append("uncounted")
        else:
            ratios.append(Fraction(y["gap"]) / Fraction(y["bound"]))
    if not ratios:
        return None, None
    num = [r for r in ratios if isinstance(r, Fraction)]
    big = "exact" if "exact" in ratios else (max(num) if num else "uncounted")
    small = min(num) if num else big
    return big, small


def _fmt(x):
    return x if isinstance(x, str) or x is None else float(x)


def score(doc, results, base_ids=("BASE_pyGIMLi", "BASE_moose", "BASE_CTS"), run1=None):
    """Rows and summary from mutants doc and results {(id, map): recogniser result (or UNKNOWN)}."""
    base_key, base_read, rows = {}, {}, []
    for m in doc["mutants"]:
        for mp in m["maps"]:
            key = m["keys"][mp]
            got = results[(m["id"], mp)]
            row = {"id": m["id"], "base": m["base"], "operator": m["operator"], "map": mp, "edit": m["edit"],
                   "key": key, "got": {k: got.get(k) for k in ("verdict", "class", "op", "site", "error", "A", "b",
                                                              "c", "c_note", "gamma", "gamma_out", "table_kind",
                                                              "y_rule", "problems")}}
            if m["operator"] == "none":
                base_key[(m["base"], mp)] = profile(key) if key["verdict"] not in ("INVALID", "NO KEY") else None
                base_read[(m["base"], mp)] = profile(got)
                row["row"] = "base"
                row["readback"] = _readback(key, got)
                row["bounds_agree"] = _bounds_agree(key, got)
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
                row["bounds_agree"] = _bounds_agree(key, got)
                row["table_read"] = got["verdict"] in TABLE
                row["row"] = "equivalent by profile" if not row["key_changed"] else "non-equivalent"
                row["order_detection_correct"] = row["verdict_changed"] == row["key_changed"]
                row["key_profile"], row["read_profile"] = kp, gp
                if got["verdict"] == ABI:
                    big, small = margin(got)
                    row["margin"], row["margin_min"] = _fmt(big), _fmt(small)
                    row["margin_exact"] = None if big is None or isinstance(big, str) else str(big)
            rows.append(row)
    scored = [r for r in rows if r["row"] in ("equivalent by profile", "non-equivalent")]
    noneq = [r for r in scored if r["row"] == "non-equivalent"]
    eq = [r for r in scored if r["row"] == "equivalent by profile"]
    stop_readback = [r for r in noneq if r["table_read"] and not r["readback"]]
    detected_abi = [r for r in scored if r["verdict_changed"] and r["got"]["verdict"] == ABI]
    num_margins = [(Fraction(r["margin_exact"]), r) for r in detected_abi if r.get("margin_exact")]
    stop_margin = [r for f, r in num_margins if f <= MARGIN]
    summary = {
        "mutants": len([m for m in doc["mutants"] if m["operator"] != "none"]),
        "mutant_map_pairs": sum(1 for r in rows if r["row"] != "base"),
        "base_readback": {f"{r['base']} {r['map']}": r["readback"] for r in rows if r["row"] == "base"},
        "invalid": sum(r["row"] == "invalid" for r in rows),
        "invalid_that_ran": sum(r["row"] == "invalid" and r["ran"] for r in rows),
        "no_key": sum(r["row"] == "no key" for r in rows),
        "non_equivalent": len(noneq), "equivalent_by_profile": len(eq),
        "readback_ok_non_equivalent": sum(r["readback"] for r in noneq),
        "readback_ok_equivalent": sum(r["readback"] for r in eq),
        "bounds_agree": sum(bool(r.get("bounds_agree")) for r in scored),
        "detected_non_equivalent": sum(r["verdict_changed"] for r in noneq),
        "changed_equivalent": sum(r["verdict_changed"] for r in eq),
        "order_detection_correct": sum(r["order_detection_correct"] for r in scored),
        "detected_abi": len(detected_abi),
        "detected_abi_exact_bound": sum(r.get("margin") == "exact" for r in detected_abi),
        "detected_abi_floating": len(num_margins),
        "min_margin_ratio": float(min(f for f, _ in num_margins)) if num_margins else None,
        "min_margin_row": min(num_margins, key=lambda x: x[0])[1]["id"] + " " +
        min(num_margins, key=lambda x: x[0])[1]["map"] if num_margins else None,
        "by_operator": {},
        "stop_rule_readback_rows": [r["id"] + " " + r["map"] for r in stop_readback],
        "stop_rule_margin_rows": [r["id"] + " " + r["map"] for r in stop_margin]}
    for op in ("M1", "M2", "M3", "M4"):
        sub = [r for r in rows if r["operator"] == op]
        summary["by_operator"][op] = {
            "pairs": len(sub), "invalid": sum(r["row"] == "invalid" for r in sub),
            "equivalent_by_profile": sum(r["row"] == "equivalent by profile" for r in sub),
            "non_equivalent": sum(r["row"] == "non-equivalent" for r in sub),
            "readback_ok": sum(bool(r.get("readback")) for r in sub
                               if r["row"] in ("equivalent by profile", "non-equivalent")),
            "detected_non_equivalent": sum(bool(r.get("verdict_changed")) for r in sub if r["row"] == "non-equivalent")}
    if run1 is not None:
        old = {(r["id"], r["map"]): r for r in run1["rows"]}
        new = {(r["id"], r["map"]): r for r in rows}
        rescore = []
        for k, o in old.items():
            if o.get("verdict_changed") and o["row"] == "non-equivalent":
                n = new[k]
                rescore.append({"id": k[0], "map": k[1], "operator": o["operator"],
                                "old_verdict": o["got"]["verdict"], "new_verdict": n["got"]["verdict"],
                                "new_table_kind": n["got"].get("table_kind"),
                                "still_detected": bool(n.get("verdict_changed")), "margin": n.get("margin"),
                                "margin_min": n.get("margin_min")})
        lost = [r["id"] + " " + r["map"] for r in rescore if not r["still_detected"]]
        summary["rescore"] = {"previously_detected": len(rescore), "still_detected": len(rescore) - len(lost),
                              "lost": lost,
                              "newly_detected": [f"{r['id']} {r['map']}" for r in rows
                                                 if r.get("verdict_changed") and (r["id"], r["map"]) in old
                                                 and not old[(r["id"], r["map"])].get("verdict_changed")]}
        summary["stop_rule_rescore_rows"] = lost
        rows_rescore = rescore
    else:
        rows_rescore = None
    summary["stop_rule"] = bool(summary["stop_rule_readback_rows"] or summary["stop_rule_margin_rows"] or
                                summary.get("stop_rule_rescore_rows"))
    return rows, summary, rows_rescore


def run(mutdir, out, run1_path=None):
    from moose import table_maps    # noqa: E402 (adapters/moose.py)
    import moose as moose_adapter
    glue = (os.path.abspath(__file__), os.path.abspath(moose_adapter.__file__))
    doc = json.load(open(os.path.join(HERE, "mutants.json")))
    results = {}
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
            if mod is None:
                got = {"verdict": "UNKNOWN", "error": load_error}
            else:
                step = _pyg_step(mod.RungeKutta, int(mp.split("=")[1])) if m["base"] == "pyGIMLi" else \
                    table_maps(mod)[f"moose SSPRK.solveStep {mp}"]
                got = recognise(step, "state", None, glue, verdicts=False)
            if got.get("site"):
                got["site"] = os.path.basename(got["site"])     # <mutant id>.py:<line> (the dir is scratch)
            results[(m["id"], mp)] = got
    run1 = json.load(open(run1_path)) if run1_path else None
    rows, summary, rescore = score(doc, results, run1=run1)
    with open(out, "w") as fh:
        json.dump({"summary": summary, "rescore": rescore, "rows": rows}, fh, indent=1, default=str)
        fh.write("\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(run(*sys.argv[1:4]), indent=1, default=str))
