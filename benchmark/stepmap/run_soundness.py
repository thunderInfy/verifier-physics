"""s13.5 soundness set, run 2 (both languages, under the 2026-12-04 floating-point amendment): assemble (i), (ii),
(ii') and (iii) into RUN_DIR/soundness_report.json. Usage: python run_soundness.py RUN_DIR
Inputs in RUN_DIR (made by run_round3.sh, every step under bwrap): pygimli.json, moose.json (layer 1, judged),
layer2_pygimli.json, layer2_moose.json (layer 2), results_run2.json (Python mutants, re-scored against run 1's
mutants/results.json), results_jl.json (Julia mutants), jl_fixtures.jsonl (Julia (ii)/(ii') traces). The Python
(ii)/(ii') fixtures run here. The first run's report (the committed soundness_report.json as it was on 2026-12-04)
is kept verbatim under 'run1'."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import fixtures  # noqa: E402

SSPRK33 = {"A": [["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]], "b": ["1/6", "1/6", "2/3"]}
PYG3 = "pyGIMLi RungeKutta.step order=3"


def control_i(pyg, l2):
    r = pyg[PYG3]
    na = r.get("rk_round2", {}).get("nonautonomous_exact_order")
    forced = l2[PYG3]["suite"]["forced"]
    checks = {"RK-FORM": r["verdict"] == "RK-FORM", "c = (0,0,0)": r.get("c") == ["0", "0", "0"],
              "A, b = SSPRK(3,3)": r.get("A") == SSPRK33["A"] and r.get("b") == SSPRK33["b"],
              "every y-coefficient EXACT (table_kind COMPUTED)": r.get("table_kind") == "COMPUTED",
              "non-autonomous order 1 (rk_round2 extended conditions, exact)": na == 1}
    l2check = forced["verdict_by_p"]["1"] == "CONSISTENT"
    return {"map": PYG3, "layer1": checks, "layer1_pass": all(checks.values()),
            "layer2": {"problem": "forced (y' = y + t)", "p": 1, "verdict": forced["verdict_by_p"]["1"],
                       "order": forced["order"], "spread": forced["spread"], "used": forced["used"]},
            "layer2_pass": l2check, "pass": all(checks.values()) and l2check,
            "read": {k: r.get(k) for k in ("A", "b", "c", "gamma", "gamma_out", "table_kind", "rk_round2")}}


def _l2_summary(l2):
    return {m: {p: {"order": v["order"], "spread": v["spread"], "verdict_by_p": v["verdict_by_p"]}
                for p, v in d["suite"].items()} for m, d in l2.items()}


def main(run_dir):
    J = lambda n: json.load(open(os.path.join(run_dir, n)))  # noqa: E731
    pyg, moose = J("pygimli.json"), J("moose.json")
    l2p, l2m = J("layer2_pygimli.json"), J("layer2_moose.json")
    mpy, mjl = J("results_run2.json"), J("results_jl.json")
    fa, eq = fixtures.run_false_accept(), fixtures.run_equivalent()
    jfa, jeq = fixtures.run_julia(os.path.join(run_dir, "jl_fixtures.jsonl"))
    i = control_i(pyg, l2p)
    stop = {"control_i_failed": not i["pass"],
            "false_accept_ii": [r["fixture"] for r in fa + jfa if r["false_accept"]],
            "ii_not_passed": [r["fixture"] for r in fa + jfa if not r["pass"]],
            "wrong_or_rejected_tableau_ii_prime": [r["fixture"] for r in eq + jeq if not r["pass"]],
            "readback_mismatch_iii": mpy["summary"]["stop_rule_readback_rows"] +
            mjl["summary"]["stop_rule_readback_rows"],
            "margin_within_100x_iii": mpy["summary"]["stop_rule_margin_rows"] + mjl["summary"]["stop_rule_margin_rows"],
            "previously_detected_lost_iii": mpy["summary"].get("stop_rule_rescore_rows", [])}
    stop["fired"] = any(bool(v) for k, v in stop.items() if k != "control_i_failed")
    old = json.load(open(os.path.join(HERE, "soundness_report.json")))
    run1 = old.get("run1", old)
    run2 = {"date": "2026-12-05", "rule": "s13.3 with the 2026-12-04 floating-point amendment",
            "sandbox": "every step under bwrap (benchmark/stepmap/sb.sh): no network, sources read-only",
            "i_positive_control": i,
            "ii_false_accept": {"python": fa, "julia": jfa}, "ii_prime_equivalent": {"python": eq, "julia": jeq},
            "iii_mutants": {"python": mpy["summary"], "julia": mjl["summary"]},
            "rescore_run1": mpy.get("rescore"),
            "layer2": {"pyGIMLi": _l2_summary(l2p), "moose": _l2_summary(l2m)},
            "other_reads": {"pyGIMLi": {k: {f: v.get(f) for f in ("verdict", "A", "b", "c", "c_note", "gamma_out",
                                                                   "table_kind", "y_rule", "rk_round2")}
                                        for k, v in pyg.items()},
                            "moose": {k: {f: v.get(f) for f in ("verdict", "A", "b", "c", "gamma_out", "table_kind",
                                                                "y_rule", "problems", "rk_round2")}
                                      for k, v in moose.items()}},
            "stop_rule": stop}
    rep = {"run1": run1, "run2": run2}
    with open(os.path.join(run_dir, "soundness_report.json"), "w") as fh:
        json.dump(rep, fh, indent=1, default=str)
        fh.write("\n")
    return rep


if __name__ == "__main__":
    r = main(sys.argv[1])["run2"]
    print(json.dumps({"i": r["i_positive_control"]["pass"],
                      "ii": {k: [x["pass"] for x in v] for k, v in r["ii_false_accept"].items()},
                      "ii'": {k: [x["pass"] for x in v] for k, v in r["ii_prime_equivalent"].items()},
                      "stop": r["stop_rule"]}, indent=1))
