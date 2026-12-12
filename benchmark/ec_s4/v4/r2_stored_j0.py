"""Round 2, stored (prereg entry benchmark/prereg/20261212T095148Z-ec-s4-v4-round-2-stored.md, part 5): J0 on every
yes of r2_stored_run.py's stack rows, materialised from the stored bytes. A new run on regenerated cases; we cannot
show the bytes equal those of the original in-memory run, so this does not re-label it.

J0 is used as committed (j0_gate.py): its points, wrapper (materialise), Julia driver and pinned depot (run_julia,
julia_env_record), the certificate's exact values (exact_at_points), and the gate with its reasons and order (gate).
What this file adds is the key source only: a case's files are read from out/r2_stored/cases_<date>/ and the bytes J0
writes are compared, file by file, with the manifest's sha256 (a mismatch: J0's 'not materialisable'). The reader
side reruns each yes through its stack with the call of the stored run, check_key(files, "case.jl", system,
name="flux_case"), and records the verdict now, the method read and the certificate's exact values (j0_gate.
reader_rows' fields); a verdict that is no longer the stored run's is recorded, not gated over.

    uv run python benchmark/ec_s4/v4/r2_stored_j0.py run --dir D --work W      # W/j0/ (resumable; Julia results
                                                                               # in W/j0/julia.jsonl)
    uv run python benchmark/ec_s4/v4/r2_stored_j0.py report --dir D --work W --out O

D must be materialised first for run (the case files are not in git): r2_stored_materialise.py --dir D.
    uv run python benchmark/ec_s4/v4/r2_stored_j0.py --reader STACK D W         (internal: one stack, JSON file)
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import j0_gate as JG  # noqa: E402
import r2_stored as RS  # noqa: E402
import r2_stored_materialise as RM  # noqa: E402
import r2_stored_run as RR  # noqa: E402

FLUX = "flux_case"


def yes_rows(work: Path):
    """(stack, row) for every yes of the stored run, in manifest order per stack."""
    out = []
    for st in RR.STACKS:
        out += [(st, r) for r in RR.rows_of(work, st) if r["verdict"] in JG.YES]
    return out


def reader_side(stack: str, d: Path, work: Path):
    """In its own process: every yes of one stack through the stack again; J0's reader-row fields."""
    RM.require(d)
    check_key, env_check, _ = RR._stack(stack)
    man = {(r["set"], r["id"]): r for r in RS.manifest(d)["cases"]}
    out = []
    for st, y in yes_rows(work):
        if st != stack:
            continue
        m = man[(y["set"], y["id"])]
        row = {"set": y["set"], "id": y["id"], "stack": stack, "verdict_run": y["verdict"], "system": m["system"],
               "flux": FLUX}
        try:
            files = RS.load(d, m)
            r = check_key(files, m["path"], m["system"], name=m["name"])
        except Exception as e:  # noqa: BLE001  (recorded; J0 then has no exact value)
            out.append(row | {"error": f"reader raised {type(e).__name__}: {e}"})
            continue
        cert = r.get("certificate") or {}
        meth = (cert.get("key") or {}).get("method") or {}
        params = meth.get("params") or []
        row |= {"verdict_now": r["verdict"], "method_loc": meth.get("loc"),
                "eq_type": params[3][1] if len(params) > 3 else None}
        if m["system"] in JG.SYSTEMS:
            row["exact"] = JG.exact_at_points(cert, m["system"])
        out.append(row)
    assert env_check()
    p = work / "j0" / f"reader__{stack}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, separators=(",", ":")) + "\n")


def materialise(d: Path, m: dict, dest: Path) -> dict:
    """J0's materialise() on the stored bytes, then the written files against the manifest's sha256 (a mismatch is
    J0's 'not materialisable', counted; the bytes are read as they are, not through RS.load, which would raise)."""
    files = {n: (d / f["path"]).read_bytes().decode("utf-8", errors="replace") for n, f in m["files"].items()}
    w = JG.materialise({"files": files, "ext": {}}, dest)
    on_record = {n: f["sha256"] for n, f in m["files"].items()}
    return {"mat": JG.materialisable(w["files"], on_record), "files": w["files"],
            "wrapper_sha256": w["wrapper_sha256"], "dir": str(dest)}


def julia_line(k, rec: dict) -> str:
    """One row of run/j0/julia.jsonl: {"set", "id"} followed by J0's Julia result record for that case."""
    return json.dumps({"set": k[0], "id": k[1]} | rec, separators=(",", ":")) + "\n"


def julia_records(p: Path) -> dict:
    """run/j0/julia.jsonl (one Julia result per case, sorted by set and id) as {(set, id): record}; the record is
    J0's julia_result_record as the run wrote it (until 2026-12-12 one file run/j0/julia/<set>__<id>.json each)."""
    if not p.exists():
        return {}
    out = {}
    for line in p.read_text().splitlines():
        r = json.loads(line)
        out[(r.pop("set"), r.pop("id"))] = r
    return out


def eq_type(readers, key, system):
    for st in RR.STACKS:
        r = readers.get((st,) + key)
        if r and r.get("eq_type"):
            return r["eq_type"].split("{")[0]
    return "InviscidBurgersEquation1D" if system == "burgers" else "CompressibleEulerEquations1D"


def run(d: Path, work: Path):
    RM.require(d)   # the case files are not in git: refuse, naming the command, until they are written
    J = work / "j0"
    J.mkdir(parents=True, exist_ok=True)
    for st in RR.STACKS:
        if not (J / f"reader__{st}.json").exists():
            subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--reader", st, str(d), str(work)],
                           check=True)
    readers = {(r["stack"], r["set"], r["id"]): r
               for st in RR.STACKS for r in json.loads((J / f"reader__{st}.json").read_text())}
    man = {(r["set"], r["id"]): r for r in RS.manifest(d)["cases"]}
    keys = sorted({(y["set"], y["id"]) for _, y in yes_rows(work)})
    jl = JG.julia_bin()
    env = JG.julia_env_record(jl) if jl else None
    if not env:
        raise SystemExit("no Julia / StaticArrays not loadable in the J0 depot")
    ver = f"{env['julia_version']} StaticArrays {env['staticarrays_version']}"
    jpath = J / "julia.jsonl"
    jrec = julia_records(jpath)
    tmp = Path(tempfile.mkdtemp(prefix="r2s-j0-"))
    pkgs = {}
    for k in keys:
        m = man[k]
        info = materialise(d, m, tmp / f"{k[0]}__{k[1]}")
        info["system"] = m["system"]
        if info["mat"] is None and m["system"] in JG.SYSTEMS:
            info["eq_type"] = eq_type(readers, k, m["system"])
        info["content_sha256"] = JG.content_sha256(info["files"], info["wrapper_sha256"])
        pkgs[k] = info
    todo = [(k, x) for k, x in pkgs.items() if x["mat"] is None and x["system"] in JG.SYSTEMS
            and k not in jrec]
    print(f"yes keys {len(keys)}, Julia runs to do {len(todo)}", flush=True)

    lock = threading.Lock()

    def one(item):
        k, x = item
        with tempfile.TemporaryDirectory(prefix="r2s-j0-run-") as td:
            res = JG.run_julia(jl, Path(x["dir"]), x["system"], FLUX, x["eq_type"], Path(td))
        rec = JG.julia_result_record(ver, env, res)
        with lock, jpath.open("a") as fh:
            fh.write(julia_line(k, rec))
        jrec[k] = rec
        print("julia", k[0], k[1], res["outcome"], res.get("error", "")[:80], flush=True)

    with cf.ThreadPoolExecutor(JG.MAX_JULIA) as ex:
        list(ex.map(one, todo))
    jpath.write_text("".join(julia_line(k, jrec[k]) for k in sorted(jrec)))   # sorted by (set, id)
    rows = []
    for st, y in yes_rows(work):
        k = (y["set"], y["id"])
        x, rd = pkgs[k], readers.get((st,) + k) or {"error": "no reader row"}
        jr = jrec.get(k)
        g = JG.gate(y["verdict"], x["system"], rd, jr["julia"] if jr else None, x["mat"])
        rows.append({"set": k[0], "id": k[1], "stack": st, "truth": y["truth"], "verdict_run": y["verdict"],
                     "verdict_now": rd.get("verdict_now"), "reader_error": rd.get("error"), "system": x["system"],
                     "case_sha256": man[k]["files"]["case.jl"]["sha256"], "wrapper_sha256": x["wrapper_sha256"],
                     "env": jr["env"] if jr else JG.pinned_env(
                         "not materialisable" if x["mat"] else
                         ("no points" if x["system"] not in JG.SYSTEMS else "no Julia result")),
                     "j0": g})
    (J / "gated.json").write_text(json.dumps(rows, indent=0, default=str) + "\n")
    return rows


def summary(rows):
    """Per set and stack: yes, J0 kept / refused, refusals per reason, kept / refused against the truth label."""
    out = {}
    for s in RS.SETS:
        for st in RR.STACKS:
            rs = [r for r in rows if r["set"] == s and r["stack"] == st]
            kept = [r for r in rs if r["j0"]["j0"] == "passed"]
            ref = [r for r in rs if r["j0"]["j0"] == "refused"]
            out[f"{s}/{st}"] = {
                "yes": len(rs), "kept": len(kept), "refused": len(ref),
                "by_reason": dict(collections.Counter(r["j0"]["reason"] for r in ref).most_common()),
                "kept_by_truth": dict(collections.Counter(r["truth"] for r in kept)),
                "refused_by_truth": dict(collections.Counter(r["truth"] for r in ref)),
                "verdict_now_differs": sum(r["verdict_now"] != r["verdict_run"] for r in rs),
                "julia_versions": sorted({r["env"].get("julia_version") for r in rs})}
    return out


def md(rows, S, man=None):
    envs = collections.Counter((r["env"].get("julia_version"), r["env"].get("staticarrays_version"),
                                r["env"].get("source", "recorded by the run (env)")) for r in rows)
    L = [f"J0 = `benchmark/ec_s4/v4/j0_gate.py` as on main (sha256 `{RS.sha256((HERE / 'j0_gate.py').read_bytes())}`), "
         "its rules, points, wrapper, Julia driver and reason order unchanged; the key source is the stored files, "
         "each re-read and compared with the manifest's sha256 (`r2_stored_j0.py`). J0 builds the systems "
         f"{sorted(JG.SYSTEMS)} only, so every yes on another system (2D / 3D Euler, shallow water) is UNKNOWN "
         "[J0: no points]: J0 did not test it, which is not a failure of the flux.", "",
         "Julia environment per row (every row carries its own in `j0/gated.json`): "
         + "; ".join(f"Julia {j} / StaticArrays {s} ({src}): {n} rows" for (j, s, src), n in sorted(envs.items())),
         "", "| set | stack | yes | J0 kept | J0 refused | refused by reason | kept: truth | refused: truth | "
         "reader verdict now differs from the run |", "|---|---|---|---|---|---|---|---|---|"]
    for k, x in S.items():
        s, st = k.split("/")
        f = (lambda d: ", ".join(f"{a}: {b}" for a, b in d.items()) or "-")
        L.append(f"| {s} | {st} | {x['yes']} | {x['kept']} | {x['refused']} | {f(x['by_reason'])} | "
                 f"{f(x['kept_by_truth'])} | {f(x['refused_by_truth'])} | {x['verdict_now_differs']} |")
    tot = collections.Counter()
    for x in S.values():
        tot["yes"] += x["yes"]
        tot["kept"] += x["kept"]
        tot["refused"] += x["refused"]
    by = collections.Counter(r["j0"]["reason"] for r in rows if r["j0"]["j0"] == "refused")
    L += ["", f"All stacks and sets: {tot['yes']} yes, {tot['kept']} kept, {tot['refused']} refused ("
          + ", ".join(f"{a}: {b}" for a, b in by.most_common()) + ")."]
    det = collections.Counter((r["j0"]["reason"], (r["j0"].get("reason_detail") or "")[:120]) for r in rows
                              if r["j0"]["j0"] == "refused" and r["j0"]["reason"] != "J0: no points")
    if det:
        L += ["", "Refusals other than 'no points', by detail (first 120 characters):", "",
              "| reason | detail | rows |", "|---|---|---|"]
        L += [f"| {a} | {b.replace('|', '/')} | {n} |" for (a, b), n in sorted(det.items())]
    if man is not None:
        th = collections.Counter((man[(r["set"], r["id"])]["seed_flux"], r["j0"]["reason"]) for r in rows
                                 if r["system"] in JG.SYSTEMS)
        L += ["", "Rows on a system J0 builds, by seed flux and J0 outcome (None = kept): "
              + ", ".join(f"{s} / {w}: {n}" for (s, w), n in sorted(th.items(), key=str)) + ". The "
              "seed `burgers_n` is the normal-direction Burgers flux, `flux_case(u_ll, u_rr, normal_direction::"
              "AbstractVector, equations)`; J0's driver calls `f(u_ll, u_rr, 1, equations)` (orientation 1), so no "
              "method matches: a limit of J0's harness on this signature, counted as J0 counts it."]
    kv = collections.Counter((r["stack"], r["verdict_run"], r["j0"]["j0"]) for r in rows)
    L += ["", "By stack and verdict, J0 kept / refused: " + "; ".join(
        f"{st} {v}: {kv[(st, v, 'passed')]} / {kv[(st, v, 'refused')]}"
        for st in RR.STACKS for v in JG.YES if kv[(st, v, "passed")] + kv[(st, v, "refused")])]
    big = sum(len(r["j0"].get("bigfloat_only_points") or []) > 0 for r in rows if r["j0"]["j0"] == "passed")
    L += ["", f"Kept rows with at least one point passed only by J0's BigFloat route: {big}."]
    return L


def report(d: Path, work: Path, out: Path):
    rows = json.loads((work / "j0" / "gated.json").read_text())
    S = summary(rows)
    man = {(r["set"], r["id"]): r for r in RS.manifest(d)["cases"]}
    text, res = RR.report(work, d, j0={"summary": S, "md": md(rows, S, man),
                                        "j0_gate_sha256": RS.sha256((HERE / "j0_gate.py").read_bytes())})
    out.mkdir(parents=True, exist_ok=True)
    (out / "RESULTS.md").write_text(text)
    res["j0"].pop("md")
    (out / "results.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(text)


def main(argv=None):
    if argv is None and len(sys.argv) > 1 and sys.argv[1] == "--reader":
        reader_side(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["run", "report"])
    ap.add_argument("--dir", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", help="report: RESULTS.md and results.json go here")
    a = ap.parse_args(argv)
    if a.phase == "report":
        report(Path(a.dir), Path(a.work), Path(a.out))
        return
    rows = run(Path(a.dir), Path(a.work))
    print(json.dumps(summary(rows), indent=1))


if __name__ == "__main__":
    main()
