"""v5 S2 command line: the typed-IR translator on exported keys (Julia 1.13.4 IR, ir113/).

    uv run python benchmark/ec_s4/v5/s2.py prove ir113/<set>/<key>.json.gz [--base-log-113] [--json]
    uv run python benchmark/ec_s4/v5/s2.py trixi     # the 13 in-stage keys: translation vs v4's reading (stdout only:
                                                      # a test, not a record; no verdict is written)
    uv run python benchmark/ec_s4/v5/s2.py dev       # dev sets f5, a7, codex1 -> dev113/s2_dev.json, S2_DEV.md

Pure Python (no Julia): the IR was exported by export_ir.py.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare_v4 as CV  # noqa: E402
import export_ir as E  # noqa: E402
import prove as P  # noqa: E402
import translate as T  # noqa: E402

V4OUT = HERE.parent / "v4" / "out"
DEV_JSON = E.DEV113 / "s2_dev.json"
DEV_MD = E.DEV113 / "S2_DEV.md"


def exports(set_name: str) -> list[Path]:
    return sorted(p for p in (E.IR113 / set_name).glob("*.json.gz") if not p.name.endswith(".lines.json.gz"))


def short(res: dict) -> str:
    if res["status"] == "refused":
        r = res["refusal"]
        return f"refused [{r['cat']}] {r['detail']} ({r['where']})"
    if res["status"] == "throw path":
        return f"throw path: {res['throws'][0]['why']}"
    if res["status"] == "prover budget":
        return f"prover budget: {res['limits'][0]}"
    return (f"translated: {res['paths_proved']}/{res['paths']} paths proved"
            + (f"; limits {res['limits']}" if res["limits"] else ""))


def cmd_prove(path: str, base_log_113: bool, as_json: bool) -> int:
    res = P.prove_key(T.load_export(path), base_log_113=base_log_113)
    print(json.dumps(res, indent=1, default=str) if as_json else f"{res['key']}: {short(res)}")
    return 0


def trixi_rows() -> list[dict]:
    rows = []
    for p in exports("trixi"):
        exp = T.load_export(p)
        res = P.prove_key(exp, keep_ctx=True)
        v4 = CV.certificate_for(exp["job"]["id"])
        row = {"key": exp["job"]["id"], "status": res["status"], "refusal": res["refusal"],
               "paths": res["paths"], "paths_proved": res["paths_proved"], "ir_sha256": exp["ir_sha256"],
               "julia": exp["julia"], "preferences": exp.get("preferences")}
        if v4 is not None and res["status"] == "translated":
            row["v4_verdict"] = v4["verdict"]
            row["cmp"] = CV.summary(CV.compare(res, res["_ctx"], v4))
        rows.append(row)
    return rows


def cmd_trixi() -> int:
    print("| key | IR sha256 | status | paths (proved) | v4 (S) | paths = v4 | every reading has a path = v4 | "
          "the log / unbranched path = v4 |")
    print("|---|---|---|---|---|---|---|---|")
    for r in trixi_rows():
        c = r.get("cmp", {})
        print(f"| `{r['key']}` | `{r['ir_sha256'][:12]}` | {r['status']} | {r['paths']} ({r['paths_proved']}) | "
              f"{r.get('v4_verdict')} | {c.get('paths_equal')}/{c.get('paths')} | "
              f"{c.get('every_reading_has_an_equal_path')} | {c.get('unbranched_or_log_path_equal')} |")
    return 0


# ------------------------------------------------------------------------------------------------ dev sets
def julia_labels() -> dict:
    """(set, toy id) -> the Julia label recorded by the v4 harnesses (Julia 1.10.14): f5 / a7 by julia_f5.py's rule,
    codex1 by julia_blind1.py's (J0) counted point set P."""
    out = {}
    for s, p in (("f5", V4OUT / "f5" / "main" / "julia_f5.json"), ("a7", V4OUT / "a7" / "julia_a7.json")):
        for r in json.loads(p.read_text())["rows"]:
            out[(s, r["id"])] = r["got"]["label"]
    for r in json.loads((V4OUT / "blind1" / "julia_blind1.json").read_text())["rows"]:
        out[("codex1", r["id"])] = r["P"]["label"]
    return out


def outcome(res: dict) -> str:
    if res["status"] == "prover budget":
        return "prover budget exhausted"
    if res["status"] != "translated":
        return res["status"]
    return "translated, real proof holds" if res["proof_holds"] else "translated, real proof does not hold"


def dev_rows(only=None) -> list[dict]:
    """One row per dev toy (or per (set, id) in `only`)."""
    inv = {(r["set"], r["id"]): r for r in json.loads((E.DEV113 / "inventory113.json").read_text())["rows"]}
    if only is not None:
        inv = {k: v for k, v in inv.items() if k in only}
    labels = julia_labels()
    rows = []
    for (s, tid), ir in inv.items():
        row = {"set": s, "id": tid, "julia_label_110": labels.get((s, tid)), "ir_113": ir["coverage_113_spellings"]}
        p = E.IR113 / s / f"{s}__{tid.replace('/', '_').replace(':', '_')}.json.gz"
        if ir["walk"] != "ok" or not p.exists():
            row.update(outcome="no IR", detail=(ir.get("error") or ir.get("load") or "")[:200])
            row["outcome_base_log_113"], row["detail_base_log_113"] = row["outcome"], row["detail"]
            rows.append(row)
            continue
        exp = T.load_export(p)
        row["ir_sha256"] = exp["ir_sha256"]
        for suffix, opt in (("", False), ("_base_log_113", True)):
            res = P.prove_key(exp, base_log_113=opt)
            row["outcome" + suffix] = outcome(res)
            row["detail" + suffix] = short(res)
            row["refusal" + suffix] = res["refusal"]
            row["used" + suffix] = res["used"]
            row["pruned" + suffix] = res["pruned_guards"]
        rows.append(row)
    return rows


def refusal_counts(rows: list[dict], suffix: str) -> dict:
    c = Counter()
    for r in rows:
        f = r.get("refusal" + suffix)
        if f:
            d = f["detail"]
            if f["cat"] in ("intrinsic", "builtin", "dynamic call", "global", "invoke", "foreigncall"):
                d = d.split("(")[0] if f["cat"] in ("intrinsic", "builtin") else d
            c[f"[{f['cat']}] {d}"[:140]] += 1
        elif r["outcome" + suffix] == "throw path":
            c["[throw path] " + r["detail" + suffix].split(": ", 1)[1].split(" (")[0][:120]] += 1
        elif r["outcome" + suffix] == "no IR":
            c["[no IR]"] += 1
        elif r["outcome" + suffix] == "prover budget exhausted":
            c["[prover budget] step budget exhausted"] += 1
    return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


def build_dev() -> dict:
    rows = dev_rows()
    return {"what": "v5 S2: the typed-IR translator (Julia 1.13.4 IR) on the dev toys f5, a7, codex1, against the "
                    "Julia label the v4 harnesses recorded (Julia 1.10.14). Translation outcomes, not verdicts (no "
                    "differential was run). Default options = the team's allowlist; base_log_113 = also read "
                    "Base.Math.log(::Float64), the 1.13 spelling of Base's log (not on the team's list). Generated by "
                    "benchmark/ec_s4/v5/s2.py dev; do not edit by hand.",
            "allowlist": T.ALLOW, "rows": rows,
            "refusal_counts": refusal_counts(rows, ""), "refusal_counts_base_log_113": refusal_counts(rows,
                                                                                                    "_base_log_113")}


def cmd_dev() -> int:
    import s2_report as R  # noqa: PLC0415
    d = json.loads(json.dumps(build_dev(), sort_keys=True, default=str))
    DEV_JSON.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
    DEV_MD.write_text(R.render(d))
    print(f"wrote {DEV_JSON.relative_to(E.IRI.ROOT)} and {DEV_MD.relative_to(E.IRI.ROOT)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("prove", "trixi", "dev"))
    ap.add_argument("path", nargs="?")
    ap.add_argument("--base-log-113", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "prove":
        return cmd_prove(a.path, a.base_log_113, a.json)
    return cmd_trixi() if a.cmd == "trixi" else cmd_dev()


if __name__ == "__main__":
    sys.exit(main())
