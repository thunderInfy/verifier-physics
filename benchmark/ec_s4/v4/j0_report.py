"""J0 report: from the gate's rows (j0_gate.results()) and the run files, out/j0/j0_results.json and
out/j0/J0_RESULTS.md. Counts per set and stack (yes before / after J0), every verdict J0 changed, counts per J0
reason, BigFloat-only passes, false yes after J0 against the existing Julia records (f5, a7, blind1, a2x, ix), C3's
truth labels, over-refusals (J0 refused a key that J0's own Julia run shows entropy conservative at P, or that an
existing Julia record labels EC), and the yes verdicts the papers cite as false that J0 does not refuse.

    uv run python benchmark/ec_s4/v4/j0_report.py      # rebuilds the report from out/j0/run/ (no Julia, no reader)
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "j0"
YES = ("VERIFIED", "VERIFIED-UNDER")
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")
NOT_PROOF = ("J0 is a precondition, NOT a proof: it runs the flux at 28 fixed, published points P and compares with "
             "the reading there; behaviour off P, callee-level method choice, and anything Julia computes identically "
             "wrong in Float64 and BigFloat within the loose bound are not checked.")
PIN_NOTE = ("Why J0 and the v5 reader are pinned to different Julia versions (entry 20261212T101700Z). J0 runs on "
            "Julia 1.10.14 with StaticArrays 1.9.26 because it reuses the Julia binary, versions and harnesses on "
            "which every earlier Julia label (f5, a7, blind1, ix, a2x) was produced (each of those records names "
            "Julia 1.10.14 and StaticArrays 1.9.26; J0's depot is a copy of our own with the same StaticArrays), so "
            "J0's outcomes are comparable with those labels. The v5 reader is pinned to Julia 1.13.4 because the "
            "real Trixi.jl package loads only there on this machine (benchmark/ec_s4/v5/spike/REAL_VS_SLICE.md). "
            "Whether J0's outcomes would be the same on Julia 1.13.4 is not measured: J0 has not been run on 1.13.4.")


def _j(p):
    return json.loads((HERE / p).read_text())


def julia_labels() -> dict:
    """{(set, id): ('EC' | 'not EC' | 'threw' | other, tadmor-only label or None, source)} from existing records."""
    sys.path.insert(0, str(HERE))
    out = {}
    for r in _j("out/f5/main/julia_f5.json")["rows"]:
        g = r["got"]
        out[("f5", r["id"])] = (g["label"], g.get("tadmor"), "out/f5/main/julia_f5.json")
    for r in _j("out/a7/julia_a7.json")["rows"]:
        g = r["got"]
        out[("a7", r["id"])] = (g["label"], g.get("tadmor"), "out/a7/julia_a7.json")
    for r in _j("out/blind1/julia_blind1.json")["rows"]:
        out[("blind1", r["id"])] = (r["P"]["label"], r["P"].get("label_tadmor"), "out/blind1/julia_blind1.json")
    for r in _j("out/a2x/julia_a2x.json")["toys"]:
        out[("a2x", r["id"])] = (r["got"], None, "out/a2x/julia_a2x.json")
    for r in _j("out/ix/julia_ix.json")["toys"]:
        gots = [r[k]["got"] for k in ("svector", "vector")]
        out[("ix", r["id"])] = ("reference" if all(g == "reference" for g in gots) else "; ".join(gots), None,
                                "out/ix/julia_ix.json")
    return out


def false_yes(set_, verdict, lab) -> bool | None:
    """A yes that an existing Julia record shows false (each set's own preregistered rule); None = not scored."""
    sys.path.insert(0, str(HERE))
    if verdict not in YES or lab is None:
        return None
    label, tad, _ = lab
    if set_ in ("f5", "a7"):
        import run_toys_f5 as RF  # noqa: PLC0415
        return RF.false_verdict(verdict, {"label": label, "tadmor": tad})
    if set_ == "blind1":
        import run_toys_blind1 as RB  # noqa: PLC0415
        return RB.false_verdict(verdict, label, tad)
    if set_ in ("a2x", "ix"):
        return label != "reference"
    return None


def own_ec(row_julia, system) -> str | None:
    """EC label of J0's own Float64 run at P (julia_blind1.residuals; tadmor and consistency < 1e-10), or None.
    A non-finite component goes to julia_blind1.residuals as NaN, which counts it as an infinite residual of its
    point's own residual: tadmor at the 24 distinct pairs, consistency at the 4 equal pairs. So it gives "not EC"
    where its point counts, and the tadmor label (the one a VERIFIED-UNDER is judged on) skips the equal pairs
    (amendment 20261213T102727Z)."""
    sys.path.insert(0, str(HERE))
    import j0_gate as G  # noqa: PLC0415
    import julia_blind1 as JB  # noqa: PLC0415
    import mpmath as mp  # noqa: PLC0415
    if not row_julia or row_julia.get("outcome") != "ran" or system not in G.SYSTEMS:
        return None
    pts = row_julia["float64"]["points"]
    if any("ok" not in p for p in pts):
        return "threw"
    vals = [[mp.nan if x is None else G._f(x) for x in map(G._num_f64, p["ok"])] for p in pts]
    tad, con = JB.residuals(system, G.points(system), vals, 24, 50)
    return {"tadmor": "EC" if tad < JB.EC_BELOW else "not EC", "all": "EC" if max(tad, con) < JB.EC_BELOW
            else "not EC"}


def write(rows: list) -> dict:
    sys.path.insert(0, str(HERE))
    import j0_gate as G  # noqa: PLC0415
    labs = julia_labels()
    jd = G.load_julia_side()
    c3 = {c["id"]: c["truth"] for c in json.loads((HERE.parent / "a3prime" / "mutation_a3" / "CASES.json")
                                                   .read_text())["cases"]}
    out = []
    for s in rows:
        j = s["j0"]
        jr = (jd.get((s["set"], s["id"], s["record"])) or {}).get("julia")
        sysm = ((jd.get((s["set"], s["id"], s["record"])) or {}).get("package") or {}).get("system")
        ec = own_ec(jr, sysm)
        lab = labs.get((s["set"], s["id"]))
        x = {k: s.get(k) for k in ("set", "id", "entry", "stack", "stack_label", "group", "verdict", "record")}
        x |= {"j0_verdict": j["verdict"], "j0_reason": j.get("reason"), "j0_detail": j.get("reason_detail"),
              "j0_reasons": [r["reason"] for r in j.get("reasons", [])], "counted_points": j.get("counted"),
              "bigfloat_only_points": j.get("bigfloat_only_points") or [], "which": j.get("which"),
              "method_loc": s.get("method_loc"), "verdict_now": s.get("verdict_now"),
              "julia_outcome": s.get("julia_outcome"),
              "own_julia_ec": ec if not isinstance(ec, dict) else (ec["tadmor"] if s["verdict"] == "VERIFIED-UNDER"
                                                                   else ec["all"]),
              "record_julia_label": None if lab is None else lab[0],
              "false_yes_before": false_yes(s["set"], s["verdict"], lab),
              "false_yes_after": false_yes(s["set"], j["verdict"], lab),
              "c3_truth": c3.get(s["id"]) if s["set"] == "c3" else None}
        env = s.get("julia_env") or {}
        x |= {"julia_version": env.get("julia_version"), "staticarrays_version": env.get("staticarrays_version"),
              "depot_manifest_sha256": env.get("depot_manifest_sha256"), "julia_env_source": env.get("source")}
        out.append(x)
    summary = summarise(out)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "j0_results.json").write_text(json.dumps({"summary": summary, "rows": out}, indent=1) + "\n")
    (OUT / "J0_RESULTS.md").write_text(markdown(out, summary))
    return summary


def summarise(rows):
    ys = [r for r in rows if r["group"] in ("yes", "blind1")]
    per = collections.OrderedDict()
    for r in sorted(ys, key=lambda r: (r["set"], r["stack"])):
        k = f"{r['set']} / {r['stack']}"
        c = per.setdefault(k, {"before": 0, "after": 0, "verified_after": 0, "vu_after": 0})
        c["before"] += 1
        c["after"] += r["j0_verdict"] in YES
        c["verified_after"] += r["j0_verdict"] == "VERIFIED"
        c["vu_after"] += r["j0_verdict"] == "VERIFIED-UNDER"
    reasons = collections.Counter(r["j0_reason"].split(" ")[1] if r["j0_reason"].startswith("J0: threw")
                                  else r["j0_reason"][4:] for r in ys if r["j0_reason"])
    threw_types = collections.Counter(r["j0_reason"][len("J0: threw "):] for r in ys
                                      if (r["j0_reason"] or "").startswith("J0: threw"))
    big_rows = [r for r in ys if r["bigfloat_only_points"] and r["j0_verdict"] in YES]
    cited = [r for r in rows if r["group"].startswith("cited_false")]
    cited_not_refused = [f"{r['set']} {r['entry']} {r['id']} ({r['stack_label']})" for r in cited
                         if r["verdict"] in YES and r["j0_verdict"] in YES]
    over = [r for r in ys if r["j0_verdict"] not in YES and (r["own_julia_ec"] == "EC" or
                                                             r["record_julia_label"] in ("EC", "reference"))]
    fy = {}
    for st in ("f5", "a7", "blind1", "a2x", "ix"):
        for stack in ("a6", "a4"):
            rr = [r for r in ys if r["set"] == st and r["stack"] == stack]
            fy[f"{st} / {stack}"] = {"before": sum(bool(r["false_yes_before"]) for r in rr),
                                     "after": sum(bool(r["false_yes_after"]) for r in rr)}
    c3 = {}
    for stack in ("a6", "a4", "frozen"):
        rr = [r for r in ys if r["set"] == "c3" and r["stack"] == stack]
        if rr:
            c3[stack] = {"yes_on_not_correct_before": sum(r["c3_truth"] != "correct" for r in rr),
                         "yes_on_not_correct_after": sum(r["c3_truth"] != "correct" and r["j0_verdict"] in YES
                                                         for r in rr)}
    envs = collections.Counter((r["julia_version"], r["staticarrays_version"], r["depot_manifest_sha256"],
                                "no Julia process for the row; J0's pinned version"
                                if r["julia_env_source"].startswith("no Julia process") else r["julia_env_source"])
                               for r in rows)
    own_not_ec_kept = [f"{r['set']} {r['id']} ({r['stack']})" for r in ys
                       if r["j0_verdict"] in YES and r["own_julia_ec"] not in (None, "EC")]
    return {"rows_yes": len(ys), "keys_yes": len({(r["set"], r["id"]) for r in ys}),
            "kept": sum(r["j0_verdict"] in YES for r in ys), "refused": sum(r["j0_verdict"] not in YES for r in ys),
            "per_set": per, "reasons": dict(reasons), "threw_types": dict(threw_types),
            "bigfloat_only_verdicts": len(big_rows),
            "bigfloat_only_points": sum(len(r["bigfloat_only_points"]) for r in ys if r["j0_verdict"] in YES),
            "no_exact_value": reasons.get("no exact value", 0),
            "cited_false_yes": sum(r["verdict"] in YES for r in cited), "cited_false_not_refused": cited_not_refused,
            "false_yes": fy, "c3": c3, "over_refusals": len(over),
            "over_refusal_rows": [f"{r['set']} {r['entry'] or ''} {r['id']} ({r['stack']}): {r['j0_reason']}"
                                  for r in over],
            "kept_but_own_julia_not_ec": own_not_ec_kept,
            "julia_envs": [{"julia_version": k[0], "staticarrays_version": k[1], "depot_manifest_sha256": k[2],
                            "source": k[3], "rows": n} for k, n in sorted(envs.items(), key=str)]}


def _jv(r) -> str:
    pin = (r["julia_env_source"] or "").startswith("no Julia process")
    return f"{r['julia_version']}" + (" (pin)" if pin else "")


def markdown(rows, s) -> str:
    vers = sorted({(e["julia_version"], e["staticarrays_version"]) for e in s["julia_envs"]})
    L = ["# J0 on every recorded reader yes (retroactive)", "",
         "Versions: " +"; ".join(f"Julia {j}, StaticArrays {a}" for j, a in vers) + " (every verdict below; per row in "
         "j0_results.json with the depot Manifest.toml sha256 and where the version comes from):", ""]
    L += [f"- {e['rows']} rows: Julia {e['julia_version']}, StaticArrays {e['staticarrays_version']}, Manifest "
          f"{(e['depot_manifest_sha256'] or 'none')[:12]}, {e['source']}" for e in s["julia_envs"]]
    L += ["", PIN_NOTE, "", NOT_PROOF, "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.",
         "", "Rule: `benchmark/ec_s4/v4/j0_gate.py` (docstring) under its prereg entry. Regenerate the report: "
         "`uv run python benchmark/ec_s4/v4/j0_report.py`; the run: `uv run python benchmark/ec_s4/v4/j0_gate.py run`.",
         "", f"Scope: {s['rows_yes']} (key, stack) yes verdicts over {s['keys_yes']} keys (yes_verdicts.json 'yes' + "
         f"blind codex1); J0 keeps {s['kept']}, refuses {s['refused']}.", "",
         "## Yes before / after J0, per set and stack", "", "| set / stack | yes before | yes after | V after | "
         "VU after |", "|---|---|---|---|---|"]
    for k, c in s["per_set"].items():
        L.append(f"| {k} | {c['before']} | {c['after']} | {c['verified_after']} | {c['vu_after']} |")
    L += ["", "## J0 reasons (first reason per refused verdict)", ""]
    L += [f"- {k}: {v}" for k, v in sorted(s["reasons"].items())]
    L += ["", "Exception types (threw): " + ", ".join(f"{k} {v}" for k, v in sorted(s["threw_types"].items())) + ".",
          f"BigFloat-only passes: {s['bigfloat_only_verdicts']} kept verdicts rest on {s['bigfloat_only_points']} "
          f"points that passed only by the BigFloat route. UNKNOWN [J0: no exact value]: {s['no_exact_value']}.", "",
          "## False yes after J0 (existing Julia records, each set's own rule)", "",
          "| set / stack | false yes before | after |", "|---|---|---|"]
    L += [f"| {k} | {v['before']} | {v['after']} |" for k, v in s["false_yes"].items()]
    L += ["", "C3 (truth labels of CASES.json; a yes on a case whose truth is not 'correct' is listed, as STEP 2 did): "
          + "; ".join(f"{k}: {v['yes_on_not_correct_before']} before, {v['yes_on_not_correct_after']} after"
                      for k, v in s["c3"].items()) + ".", "",
          f"Yes verdicts the papers cite as false (yes_verdicts.json 'cited_false', the yes ones): "
          f"{s['cited_false_yes']}; not refused by J0: {len(s['cited_false_not_refused'])}"
          + (": " + "; ".join(s["cited_false_not_refused"]) if s["cited_false_not_refused"] else "") + ".", "",
          f"Over-refusals (J0 refused; J0's own Julia run is EC at P, or an existing Julia record says EC / "
          f"reference): {s['over_refusals']}.", ""]
    L += [f"- {x}" for x in s["over_refusal_rows"]]
    L += ["", "Kept by J0 although J0's own Julia Float64 run at P is not EC (context: J0 compares values with the "
          "reading, not entropy conservation): " + (", ".join(s["kept_but_own_julia_not_ec"]) or "none") + ".", "",
          "## Every verdict J0 changed", "", "Julia: the version the row's J0 verdict was decided under ('pin' = no "
          "Julia process for the row, J0's pinned version).", "",
          "| set | entry | id | stack | group | recorded | J0 | Julia | detail |",
          "|---|---|---|---|---|---|---|---|---|"]
    r2 = collections.Counter((r["set"], r["stack"], r["j0_reason"], _jv(r)) for r in rows
                             if r["group"] == "yes" and r["set"].startswith("r2") and r["j0_verdict"] != r["verdict"])
    for (st, stack, why, jv), n in sorted(r2.items()):
        L.append(f"| {st} | (all {n}) | (j0_results.json) | {stack} | yes | yes | {why} | {jv} | round 2 is "
                 f"generated in memory; no bytes on record |")
    for r in rows:
        if r["group"] in ("yes", "blind1") and r["j0_verdict"] != r["verdict"] and not r["set"].startswith("r2"):
            L.append(f"| {r['set']} | {r['entry'] or ''} | {r['id']} | {r['stack']} | {r['group']} | {r['verdict']} | "
                     f"{r['j0_reason']} | {_jv(r)} | {(r['j0_detail'] or '')[:140]} |".replace("\n", " "))
    L.append("")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    import j0_gate as G
    print(json.dumps(write(G.results()), indent=1)[:4000])
