"""s13.5 soundness set: assemble (i), (ii), (ii') and (iii) into soundness_report.json and soundness_report.md.
Usage: uv run python run_soundness.py
Inputs (made by the commands in soundness_report.md): out/pygimli.json (run_maps.py in the pyGIMLi venv, then
judge.py), out/moose.json (run_maps.py), mutants/results.json (mutants/run_mutants.py). (ii) and (ii') run here."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import fixtures  # noqa: E402

SSPRK33 = {"A": [["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]], "b": ["1/6", "1/6", "2/3"]}


def control_i(pyg):
    r = pyg["pyGIMLi RungeKutta.step order=3"]
    na = r.get("rk_round2", {}).get("nonautonomous_exact_order")
    checks = {"RK-FORM": r["verdict"] == "RK-FORM", "c = (0,0,0)": r.get("c") == ["0", "0", "0"],
              "A, b = SSPRK(3,3)": r.get("A") == SSPRK33["A"] and r.get("b") == SSPRK33["b"],
              "non-autonomous order 1 (rk_round2 extended conditions, exact)": na == 1}
    return {"map": "pyGIMLi RungeKutta.step order=3", "layer1": checks, "layer1_pass": all(checks.values()),
            "layer2": "pending (the 13.4 suite is the next task; not passed)", "read": {
                k: r.get(k) for k in ("A", "b", "c", "gamma", "gamma_out", "rk_round2")}}


def main():
    pyg = json.load(open(os.path.join(HERE, "out", "pygimli.json")))
    moose = json.load(open(os.path.join(HERE, "out", "moose.json")))
    mres = json.load(open(os.path.join(HERE, "mutants", "results.json")))
    fa = fixtures.run_false_accept()
    eq = fixtures.run_equivalent()
    i = control_i(pyg)
    ms = mres["summary"]
    stop = {"false_accept_ii": [r["fixture"] for r in fa if r["false_accept"]],
            "wrong_or_rejected_tableau_ii_prime": [r["fixture"] for r in eq if not r["pass"]],
            "readback_mismatch_iii": ms["stop_rule_rows"]}
    stop["fired"] = any(stop[k] for k in ("false_accept_ii", "wrong_or_rejected_tableau_ii_prime",
                                          "readback_mismatch_iii"))
    rep = {"i_positive_control": i, "ii_false_accept": fa, "ii_prime_equivalent": eq, "iii_mutants": ms,
           "other_reads": {"pyGIMLi": {k: {f: v.get(f) for f in ("verdict", "A", "b", "c", "c_note", "gamma_out",
                                                                  "rk_round2")} for k, v in pyg.items()},
                           "moose": {k: {f: v.get(f) for f in ("verdict", "A", "b", "c", "gamma_out", "problems",
                                                               "y_coefficient_note", "rk_round2")}
                                     for k, v in moose.items()}},
           "stop_rule": stop, "julia": "not run (the Julia probe is not built in this task)"}
    with open(os.path.join(HERE, "soundness_report.json"), "w") as fh:
        json.dump(rep, fh, indent=1, default=str)
        fh.write("\n")
    return rep


if __name__ == "__main__":
    r = main()
    print(json.dumps({"i": r["i_positive_control"]["layer1_pass"],
                      "ii": [x["pass"] for x in r["ii_false_accept"]],
                      "ii'": [x["pass"] for x in r["ii_prime_equivalent"]], "stop": r["stop_rule"]}))
