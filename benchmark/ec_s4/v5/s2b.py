"""v5 S2b command line (prereg 20261212T120849Z): verdicts with VERIFIED-UNDER hypotheses extracted from the IR, and
Base's log on Julia 1.13.4 by default (guard proved unreachable). Dev sets only; nothing here is a result.

    uv run python benchmark/ec_s4/v5/s2b.py v4a4      # v4+A4 on the 13 Trixi keys -> dev113/v4a4_trixi.json (~4 min/key)
    uv run python benchmark/ec_s4/v5/s2b.py trixi     # the 13 Trixi keys -> dev113/s2b_trixi.json (one Julia run)
    uv run python benchmark/ec_s4/v5/s2b.py dev [--cache DIR]   # f5, a7, codex1 -> dev113/s2b_dev.json (resumable)
    uv run python benchmark/ec_s4/v5/s2b.py report    # dev113/S2B.md from the three JSON files
    uv run python benchmark/ec_s4/v5/s2b.py prove ir113/<set>/<key>.json.gz   # one key's verdict, no differential

Julia 1.13.4 (real_vs_slice.env113) runs the differentials; the IR is the committed ir113/, not re-exported.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import differential as D  # noqa: E402
import export_ir as E  # noqa: E402
import export_lines as EL  # noqa: E402
import prove as P  # noqa: E402
import s2 as S2  # noqa: E402
import translate as T  # noqa: E402
import v4a4_trixi as VA  # noqa: E402
import verdict as V  # noqa: E402

V4A4_JSON = E.DEV113 / "v4a4_trixi.json"
TRIXI_JSON = E.DEV113 / "s2b_trixi.json"
DEV_JSON = E.DEV113 / "s2b_dev.json"
REPORT_MD = E.DEV113 / "S2B.md"
CACHE = Path("/tmp/ec_s4_v5_s2b_cache")
OPTS = (("_off", False), ("_on", True))      # base_log_113 off (S2's default) / on (the default now)


def _clean(v: dict) -> dict:
    """A verdict as JSON (the proof's context dropped)."""
    return json.loads(json.dumps(v, sort_keys=True, default=str))


def judge(exp: dict, diff: dict | None, base_log_113: bool = True, lines: dict | None = None) -> tuple[dict, dict]:
    res = P.prove_key(exp, base_log_113=base_log_113, keep_ctx=True)
    witness = None
    if res["status"] == "translated" and not res["proof_holds"] and not res["limits"]:
        witness = P.search_witness(res, res["_ctx"])
    return res, V.verdict(res, diff, witness, lines=lines)


def needs_diff(res: dict) -> bool:
    return res["status"] == "translated" and not res["limits"]


# ------------------------------------------------------------------------------------------------ v4+A4
def cmd_v4a4() -> int:
    have = json.loads(V4A4_JSON.read_text()) if V4A4_JSON.exists() else {}
    why = VA.available()
    if why:
        print(f"skipped: {why}")
        return 0
    for k in VA.in_stage():
        kid = VA.v5_id(k)
        if kid in have and have[kid].get("verdict") not in ("CRASH", "TIMEOUT"):
            continue
        import subprocess  # noqa: PLC0415
        cp = subprocess.run([sys.executable, "-I", str(HERE / "v4a4_trixi.py"), "one", kid], capture_output=True,
                            text=True, timeout=VA.TIMEOUT)
        have[kid] = json.loads(cp.stdout) if cp.returncode == 0 else {"key": kid, "verdict": "CRASH",
                                                                       "reason": cp.stderr[-500:]}
        V4A4_JSON.write_text(json.dumps(have, indent=1, sort_keys=True) + "\n")
        print(f"{kid}: {have[kid]['verdict']} {have[kid].get('reason')}", flush=True)
    return 0


# ------------------------------------------------------------------------------------------------ Trixi
def cmd_trixi() -> int:
    exps = [(p, T.load_export(p)) for p in S2.exports("trixi")]
    with tempfile.TemporaryDirectory() as td:
        diffs = D.trixi_runs([e["job"] for _, e in exps], Path(td))
    v4a4 = json.loads(V4A4_JSON.read_text()) if V4A4_JSON.exists() else {}
    rows = []
    for p, exp in exps:
        kid = exp["job"]["id"]
        res, v = judge(exp, diffs[kid], lines=EL.load_lines(p))
        a4 = v4a4.get(kid)
        rows.append({"key": kid, "verdict": _clean(v), "paths": res["paths"], "paths_proved": res["paths_proved"],
                     "differential_points": diffs[kid]["points"], "v4a4": a4,
                     "agree": None if a4 is None else a4["verdict"] == v["verdict"]})
    TRIXI_JSON.write_text(json.dumps({"what": "v5 S2b on the 13 in-stage Trixi keys (dev; not a result). Generated "
                                              "by benchmark/ec_s4/v5/s2b.py trixi; do not edit by hand.",
                                      "rows": rows}, indent=1, sort_keys=True, default=str) + "\n")
    for r in rows:
        print(f"{r['key']}: {r['verdict']['verdict']} {r['verdict'].get('reason') or ''}  v4+A4: "
              f"{(r['v4a4'] or {}).get('verdict')}")
    return 0


# ------------------------------------------------------------------------------------------------ dev toys
def dev_jobs(raw: Path) -> dict:
    return {(j["set"], j["id"]): j for j in E.jobs(set(E.DEV_SETS), raw)}


def cmd_dev(cache: Path) -> int:
    cache.mkdir(parents=True, exist_ok=True)
    inv = {(r["set"], r["id"]): r for r in json.loads((E.DEV113 / "inventory113.json").read_text())["rows"]}
    labels = S2.julia_labels()
    jobs = dev_jobs(cache / "raw")
    dcache = cache / "diffs.json"
    diffs = json.loads(dcache.read_text()) if dcache.exists() else {}
    plan = []
    for (s, tid), ir in inv.items():
        p = E.IR113 / s / f"{s}__{tid.replace('/', '_').replace(':', '_')}.json.gz"
        plan.append((s, tid, ir, p if ir["walk"] == "ok" and p.exists() else None))
    # phase 1: which toys need a Float64 run (a translation without a prover limit, either option)
    want = []
    for s, tid, ir, p in plan:
        if p is None or f"{s}/{tid}" in diffs:
            continue
        exp = T.load_export(p)
        if any(needs_diff(P.prove_key(exp, base_log_113=o)) for _, o in OPTS):
            want.append((f"{s}/{tid}", Path(jobs[(s, tid)]["path"]), exp["job"]["system"]))
    print(f"{len(want)} toy differentials to run", flush=True)
    for i in range(0, len(want), 8):
        diffs.update(D.toy_runs(want[i:i + 8]))
        dcache.write_text(json.dumps(diffs, sort_keys=True, default=str))
        print(f"  {min(i + 8, len(want))}/{len(want)}", flush=True)
    # phase 2: verdicts
    rows = []
    for s, tid, ir, p in plan:
        row = {"set": s, "id": tid, "julia_label_110": labels.get((s, tid)), "ir_113": ir["coverage_113_spellings"]}
        if p is None:
            for sfx, _ in OPTS:
                row["outcome" + sfx] = "no IR"
                row["verdict" + sfx] = {"verdict": "UNKNOWN", "reason": "[no IR]"}
            rows.append(row)
            continue
        exp = T.load_export(p)
        row["ir_sha256"] = exp["ir_sha256"]
        dif = diffs.get(f"{s}/{tid}")
        lines = EL.load_lines(p)
        for sfx, o in OPTS:
            res, v = judge(exp, dif, base_log_113=o, lines=lines)
            row["outcome" + sfx] = S2.outcome(res)
            row["detail" + sfx] = S2.short(res)
            row["verdict" + sfx] = _clean(v)
        if dif is not None:
            row["differential"] = {k: dif.get(k) for k in ("outcome", "error", "point_set")} | {
                "max_residual": max((r["residual"] for r in dif["points"]), default=None)}
        rows.append(row)
    DEV_JSON.write_text(json.dumps({"what": "v5 S2b on the dev toys f5, a7, codex1 (dev; not a result): S2's "
                                            "translation outcomes and the S2b verdicts, base_log_113 off (S2's "
                                            "default) and on (the default now). Julia label = the v4 harnesses' "
                                            "(Julia 1.10.14). Generated by benchmark/ec_s4/v5/s2b.py dev; do not "
                                            "edit by hand.", "allowlist": T.ALLOW, "rows": rows},
                                   indent=1, sort_keys=True, default=str) + "\n")
    print(f"wrote {DEV_JSON.relative_to(E.IRI.ROOT)}")
    return 0


# ------------------------------------------------------------------------------------------------ report
def cmd_report() -> int:
    import s2b_report as R  # noqa: PLC0415
    t = json.loads(TRIXI_JSON.read_text())
    d = json.loads(DEV_JSON.read_text())
    REPORT_MD.write_text(R.render(t, d))
    print(f"wrote {REPORT_MD.relative_to(E.IRI.ROOT)}")
    return 0


def cmd_prove(path: str) -> int:
    p = Path(path)
    exp = T.load_export(p)
    res, v = judge(exp, None, lines=EL.load_lines(p))
    print(f"{res['key']}: {v['verdict']} {v.get('reason') or ''}")
    if "hypothesis" in v:
        print("\n".join(v["hypothesis"]["text"]))
    elif "extraction" in v:
        print(f"extraction: {v['extraction']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("v4a4", "trixi", "dev", "report", "prove"))
    ap.add_argument("path", nargs="?")
    ap.add_argument("--cache", type=Path, default=CACHE)
    a = ap.parse_args(argv)
    if a.cmd == "prove":
        return cmd_prove(a.path)
    return {"v4a4": cmd_v4a4, "trixi": cmd_trixi, "report": cmd_report}.get(a.cmd, lambda: cmd_dev(a.cache))()


if __name__ == "__main__":
    sys.exit(main())
