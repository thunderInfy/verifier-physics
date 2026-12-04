"""Route (b), round 2: the CONTROL and the EXPLORATORY probe row (AMENDMENT route (b) (1)-(3)), against ROUND-1
adjudicated records only (benchmark/artifact_harvest/extracted/); no round-2 record is read.

    uv run python benchmark/artifact_harvest/exec_r2/control.py     # writes control.json, exploratory_probe_r1.json

CONTROL (gating, (1)): SciML/RootedTrees.jl T0015.1 (doctest) and T0019.1 (test), run by statement evaluation
(adapters/SciML__RootedTrees.jl.jl). Each must reproduce EVERY round-1 typed position under the pinned equality rule
(run_route_b.equal: an executed double == the nearest double of the adjudicated literal; exact equality where the
code computes exactly), and yield no extra non-c coefficient. The kind of each executed value is reported (T0019.1's
written 1 / 6 evaluates to Float64: COMPUTED). Positions are compared with run_route_b.compare, the runner's own
function, so the control checks the same chain.
C-CONTROL (gating, (2)): the tagging probe on pyGIMLi's order-3 step (T0002.2, pygimli/solver/solver.py 2775-2781)
must read c = (0, 0, 0) exactly, the value of findings/pygimli_rk3_stage_time.md.
Either failing: route (b) STOPS (control.json 'route_b' = 'STOP').
EXPLORATORY (not gating, (3)): the 6 probe-run step-code artifacts (pyGIMLi T0002.1-3, moose T0030.1-3) against
their round-1 adjudicated positions, by the same compare.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AH = HERE.parent
sys.path.insert(0, str(HERE))

import run_route_b as RB  # noqa: E402

R1 = AH / "extracted"


def r1_artifact(chunk, aid):
    rec = json.loads((R1 / chunk / "adjudicated.json").read_text())
    return RB.EA.artifacts(rec, chunk)[aid]


def out_artifact(repo_file, aid):
    d = json.loads((HERE / "out" / repo_file).read_text())
    for a in d["artifacts"]:
        if a["artifact_id"] == aid:
            return a, d
    raise KeyError(aid)


def row(chunk, aid, repo_file):
    rec = r1_artifact(chunk, aid)
    out, d = out_artifact(repo_file, aid)
    cmp = RB.compare(rec, out)
    kinds = sorted({v["kind"] for v in (out.get("positions") or {}).values()})
    return {"chunk": chunk, "artifact_id": aid, "file": rec["file"], "lines": rec["lines"],
            "adapter": d["adapter"], "adapter_sha256": d["adapter_sha256"], "adapter_status": out["status"],
            "method": out["method"], "record_form": rec.get("form"), "adapter_form": out.get("form"),
            "positions": cmp["positions"], "reproduced": cmp["reproduced"], "extra": cmp["extra"],
            "mismatch": cmp["mismatch"], "not_comparable": cmp["not_comparable"], "missing_c": cmp["missing_c"],
            "problem": cmp["problem"], "executed_kinds": kinds,
            "table_kind": "COMPUTED" if "double" in kinds else "COMPUTED (exact)",
            "c": out.get("c"), "pass": bool(cmp["reproduced"] and not cmp["extra"] and not cmp["problem"])}


def main():
    rt = "SciML__RootedTrees.jl.json"
    control = [row("SciML__RootedTrees.jl__c1of1", a, rt) for a in ("T0015.1", "T0019.1")]
    out, d = out_artifact("gimli-org__pyGIMLi.json", "T0002.2")
    c = {k: v["value"] for k, v in sorted((out.get("c") or {}).items())}
    want = {"c[1]": "0/1", "c[2]": "0/1", "c[3]": "0/1"}
    c_ok = c == want and all(v["kind"] == "exact" for v in out["c"].values())
    cctl = {"artifact_id": "T0002.2", "repository": "gimli-org/pyGIMLi", "where": "pygimli/solver/solver.py:2775-2781",
            "adapter": d["adapter"], "adapter_sha256": d["adapter_sha256"], "probe_sha256": d["probe_sha256"],
            "c_read": c, "c_expected": want, "c_source": out.get("c_source"),
            "reference": "benchmark/artifact_harvest/findings/pygimli_rk3_stage_time.md", "pass": c_ok}
    ok = all(x["pass"] for x in control) and c_ok
    res = {"rule": "ARTIFACT_PREREG.md s12, 2026-12-04 AMENDMENT route (b) (1), (2)", "control": control,
           "c_control": cctl, "route_b": "CONTINUE" if ok else "STOP"}
    (HERE / "control.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    probe = [row("gimli-org__pyGIMLi__c1of1", a, "gimli-org__pyGIMLi.json") for a in ("T0002.1", "T0002.2", "T0002.3")]
    probe += [row("idaholab__moose__c1of1", a, "idaholab__moose.json") for a in ("T0030.1", "T0030.2", "T0030.3")]
    exp = {"rule": "ARTIFACT_PREREG.md s12, 2026-12-04 AMENDMENT route (b) (3): EXPLORATORY, not gating; round-1 "
                   "adjudicated positions only", "artifacts": probe,
           "reproduced": sum(x["pass"] for x in probe), "n": len(probe)}
    (HERE / "exploratory_probe_r1.json").write_text(json.dumps(exp, indent=1, sort_keys=True) + "\n")
    print("control", [(x["artifact_id"], x["pass"]) for x in control], "c-control", c_ok, "->", res["route_b"])
    print("exploratory", [(x["artifact_id"], x["pass"], len(x["mismatch"]), len(x["extra"]), x["problem"])
                          for x in probe])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
