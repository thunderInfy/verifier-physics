"""J0b on the stored round 2 (J0b amendment 20261212T124723Z part 8, and the dated entry *-ec-s4-v4-j0b-r2-window.md
that moves its time window): every yes of r2_stored_run.py's three stacks (run/<stack>.jsonl), the case files read from the
materialised out/r2_stored/cases_<date>/ (each file's bytes compared with the manifest's sha256 by
r2_stored_j0.materialise, a mismatch = J0's 'not materialisable'), through j0b_gate unchanged: its reader-row fields
(cert_fields), points, calls, Julia driver (run_julia) and gate. Before = J0 on the same rows (run/j0/gated.json).
A precondition, NOT a proof.

Reader side: each yes again through its stack with the stored run's call, check_key(files, path, system, name=name)
(as r2_stored_j0.py), then j0b_gate.cert_fields. Call form and equations type per row: j0b_gate.form_of /
eq_type_of (the row's own stack's reading first, then a6, a4, frozen; J0b amendment part 5). One Julia run per
distinct (case, form, equations type). Each row also records the call an a6-first choice would have made
(call_a6_first), only to count the rows the per-row choice affects; it is not used by the gate.

    uv run python benchmark/ec_s4/v4/r2_stored_j0b.py run [--dir D]   # out/r2_stored/j0b/ (resumable), then report
    uv run python benchmark/ec_s4/v4/r2_stored_j0b.py report          # rescore from the run files, no Julia, no cases
    uv run python benchmark/ec_s4/v4/r2_stored_j0b.py --reader STACK D OUT    (internal: one stack)

Run files (out/r2_stored/j0b/): reader.jsonl.xz (one reader row per (stack, set, id); ~110 MB of
JSON, 0.3 MB as xz: the exact values repeat across cases and stacks), packages.jsonl (per case:
system, materialisable, wrapper / content sha256), julia.jsonl (one Julia result per (set, id, form, eq_type)).
Results: j0b_r2.json (every row's J0 and J0b outcome, summaries) and J0B_R2.md.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import lzma
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import j0_gate as JG  # noqa: E402
import j0b_gate as B  # noqa: E402
import r2_stored as RS  # noqa: E402
import r2_stored_j0 as RJ  # noqa: E402
import r2_stored_materialise as RM  # noqa: E402
import r2_stored_run as RR  # noqa: E402

R2 = HERE / "out" / "r2_stored"
WORK = R2 / "run"                       # the stored run's files (run/<stack>.jsonl, run/j0/gated.json)
OUT = R2 / "j0b"
CASES = RM.DEFAULT
PREREG = HERE.parents[2] / "benchmark" / "prereg"
WINDOW_SLUG = "ec-s4-v4-j0b-r2-window"   # the dated amendment entry that moves part 8's time window


def window_entry() -> str:
    """The timestamp of the window entry (found by slug, so this file's sha256 does not depend on it)."""
    names = sorted(p.name for p in PREREG.glob(f"*-{WINDOW_SLUG}.md"))
    return names[0].split("-", 1)[0] if len(names) == 1 else f"(no single entry *-{WINDOW_SLUG}.md: {names})"


def _jline(obj) -> str:
    return json.dumps(obj, separators=(",", ":"), sort_keys=False) + "\n"


# ================================================================================================ reader side

def reader_side(stack: str, d: Path, out: Path = OUT):
    """In its own process (the stacks' modules clash): every yes of one stack through the stack again."""
    RM.require(d)
    check_key, env_check, _ = RR._stack(stack)
    man = {(r["set"], r["id"]): r for r in RS.manifest(d)["cases"]}
    rows = []
    for st, y in RJ.yes_rows(WORK):
        if st != stack:
            continue
        m = man[(y["set"], y["id"])]
        row = {"set": y["set"], "id": y["id"], "stack": stack, "verdict_run": y["verdict"]}
        try:
            files = RS.load(d, m)
            r = check_key(files, m["path"], m["system"], name=m["name"])
        except Exception as e:  # noqa: BLE001  (recorded; J0b then has no exact value)
            rows.append(row | {"system": m["system"], "flux": m["name"],
                               "error": f"reader raised {type(e).__name__}: {e}"})
            continue
        rows.append(row | B.cert_fields(r, r["verdict"], m["name"], m["system"]))
    assert env_check()
    out.mkdir(parents=True, exist_ok=True)
    (out / f"reader__{stack}.part.json").write_text(json.dumps(rows, separators=(",", ":")) + "\n")


def load_readers(out: Path = OUT) -> dict:
    with lzma.open(out / "reader.jsonl.xz", "rt") as fh:
        return {(r["stack"], r["set"], r["id"]): r for r in map(json.loads, fh)}


def load_packages(out: Path = OUT) -> dict:
    return {(r["set"], r["id"]): r for r in map(json.loads, (out / "packages.jsonl").read_text().splitlines())}


def load_julia(out: Path = OUT) -> dict:
    p = out / "julia.jsonl"
    if not p.exists():
        return {}
    res = {}
    for line in p.read_text().splitlines():
        r = json.loads(line)
        res[(r.pop("set"), r.pop("id"), r.pop("form"), r.pop("eq_type"))] = r
    return res


def call_of(readers: dict, st: str, k, system: str):
    """(form, eq_type) J0b calls a row with: j0b_gate.form_of / eq_type_of, own stack first."""
    s = {"stack": st, "set": k[0], "id": k[1]}
    return B.form_of(readers, s) or "orientation", B.eq_type_of(readers, s, system)


def call_a6_first(readers: dict, k, system: str):
    """(form, eq_type) an a6-first choice would give (the earlier unrun draft's): for counting only."""
    return call_of(readers, "a6", k, system)


def affected(readers: dict) -> dict:
    """From the reader rows alone: yes rows whose (form, eq_type) by own-stack-first differs from a6-first."""
    yes = RJ.yes_rows(WORK)
    sysof = {(r["set"], r["id"]): r["system"] for r in RS.manifest(CASES)["cases"]}
    diff, forms = [], collections.Counter()
    for st, y in yes:
        k = (y["set"], y["id"])
        own, a6f = call_of(readers, st, k, sysof[k]), call_a6_first(readers, k, sysof[k])
        forms[f"{st} {own[0]}"] += 1
        if own != a6f:
            diff.append((st,) + k + own + a6f)
    return {"yes_rows": len(yes), "rows_differ": len(diff), "cases_differ": len({d[1:3] for d in diff}),
            "by": dict(collections.Counter(f"{d[0]}: own {d[3]} {d[4]} / a6-first {d[5]} {d[6]}" for d in diff)),
            "forms": dict(sorted(forms.items())),
            "reader_errors": sum(1 for r in readers.values() if r.get("error")), "rows": diff}


# ================================================================================================ run

def run(d: Path, out: Path = OUT, reader_only: bool = False):
    RM.require(d)
    out.mkdir(parents=True, exist_ok=True)
    rp = out / "reader.jsonl.xz"
    if not rp.exists():
        for st in RR.STACKS:
            if not (out / f"reader__{st}.part.json").exists():
                t0 = time.monotonic()
                subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--reader", st, str(d),
                                str(out)], check=True)
                print(f"reader {st}: {time.monotonic() - t0:.0f}s", flush=True)
        rows = [r for st in RR.STACKS for r in json.loads((out / f"reader__{st}.part.json").read_text())]
        rp.write_bytes(lzma.compress("".join(_jline(r) for r in rows).encode(), preset=9 | lzma.PRESET_EXTREME))
        for st in RR.STACKS:
            (out / f"reader__{st}.part.json").unlink()
    readers = load_readers(out)
    if reader_only:
        return readers
    man = {(r["set"], r["id"]): r for r in RS.manifest(d)["cases"]}
    yes = RJ.yes_rows(WORK)
    keys = sorted({(y["set"], y["id"]) for _, y in yes})
    jl = JG.julia_bin()
    env = JG.julia_env_record(jl) if jl else None
    if not env:
        raise SystemExit("no Julia / StaticArrays not loadable in the J0 depot")
    ver = f"{env['julia_version']} StaticArrays {env['staticarrays_version']}"
    tmp = Path(tempfile.mkdtemp(prefix="r2s-j0b-"))
    try:
        pkgs, dirs = {}, {}
        for k in keys:
            m = man[k]
            info = RJ.materialise(d, m, tmp / f"{k[0]}__{k[1]}")
            dirs[k] = info["dir"]
            pkgs[k] = {"set": k[0], "id": k[1], "system": m["system"], "flux": m["name"], "mat": info["mat"],
                       "wrapper_sha256": info["wrapper_sha256"],
                       "content_sha256": JG.content_sha256(info["files"], info["wrapper_sha256"])}
        (out / "packages.jsonl").write_text("".join(_jline(pkgs[k]) for k in keys))
        jpath = out / "julia.jsonl"
        jrec = load_julia(out)
        todo = {}
        for st, y in yes:
            k = (y["set"], y["id"])
            x = pkgs[k]
            if x["mat"] is None and x["system"] in B.SYSTEMS:
                jk = k + call_of(readers, st, k, x["system"])
                if jk not in jrec:
                    todo[jk] = x
        print(f"yes rows {len(yes)}, cases {len(keys)}, Julia runs to do {len(todo)}", flush=True)
        lock = threading.Lock()

        def one(item):
            jk, x = item
            with tempfile.TemporaryDirectory(prefix="r2s-j0b-run-") as td:
                res = B.run_julia(jl, Path(dirs[jk[:2]]), x["system"], x["flux"], jk[3], jk[2], Path(td))
            rec = JG.julia_result_record(ver, env, res)
            with lock:
                jrec[jk] = rec
                with jpath.open("a") as fh:
                    fh.write(_jline({"set": jk[0], "id": jk[1], "form": jk[2], "eq_type": jk[3]} | rec))
            print("julia", *jk, res["outcome"], res.get("error", "")[:80], flush=True)

        with cf.ThreadPoolExecutor(JG.MAX_JULIA) as ex:
            list(ex.map(one, sorted(todo.items())))
        jpath.write_text("".join(_jline({"set": a, "id": b, "form": c, "eq_type": e} | jrec[(a, b, c, e)])
                                 for a, b, c, e in sorted(jrec)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ================================================================================================ rescore and report

def _o(g) -> str:
    return "kept" if g["j0"] == "passed" else g["reason"]


def rescore(out: Path = OUT) -> list:
    """J0b on every stored-round-2 yes row from the run files alone (no Julia, no case files)."""
    readers, pkgs, jrec = load_readers(out), load_packages(out), load_julia(out)
    before = {(r["set"], r["id"], r["stack"]): r for r in json.loads((WORK / "j0" / "gated.json").read_text())}
    man = {(r["set"], r["id"]): r for r in RS.manifest(CASES)["cases"]}
    rows = []
    for st, y in RJ.yes_rows(WORK):
        k = (y["set"], y["id"])
        x = pkgs[k]
        rd = readers.get((st,) + k) or {"error": "no reader row"}
        jr, form, eqt, a6f = None, None, None, None
        if x["mat"] is None and x["system"] in B.SYSTEMS:
            form, eqt = call_of(readers, st, k, x["system"])
            a6f = list(call_a6_first(readers, k, x["system"]))
            jr = jrec.get(k + (form, eqt))
        g = B.gate(y["verdict"], x["system"], rd, jr["julia"] if jr else None, x["mat"])
        a = before[k + (st,)]
        rows.append({"set": k[0], "id": k[1], "stack": st, "truth": y["truth"], "verdict_run": y["verdict"],
                     "verdict_now": rd.get("verdict_now"), "reader_error": rd.get("error"), "system": x["system"],
                     "seed_flux": man[k]["seed_flux"], "form": form, "eq_type": eqt, "call_a6_first": a6f,
                     "env": jr["env"] if jr else JG.pinned_env(
                         "not materialisable" if x["mat"] else
                         ("no points" if x["system"] not in B.SYSTEMS else "no Julia result")),
                     "j0": _o(a["j0"]), "j0_detail": a["j0"].get("reason_detail"), "j0b": _o(g),
                     "j0b_detail": g.get("reason_detail"), "j0b_gate": g})
    return rows


def _cr(rows) -> tuple:
    """(distinct cases, rows)."""
    return len({(r["set"], r["id"]) for r in rows}), len(rows)


def tables(rows) -> dict:
    """Per stack, per stack and system, per system over all stacks: yes, J0 / J0b kept and refused by reason, each as
    (cases, rows); a case = (set, id)."""
    def block(rs):
        o = {"yes": _cr(rs)}
        for side in ("j0", "j0b"):
            by = collections.defaultdict(list)
            for r in rs:
                by[r[side]].append(r)
            o[side] = {k: _cr(v) for k, v in sorted(by.items(), key=lambda kv: (kv[0] != "kept", kv[0]))}
        return o
    out = {"all": block(rows), "stack": {}, "stack_system": {}, "system": {}}
    systems = sorted({r["system"] for r in rows})
    for st in RR.STACKS:
        out["stack"][st] = block([r for r in rows if r["stack"] == st])
        for s in systems:
            rs = [r for r in rows if r["stack"] == st and r["system"] == s]
            if rs:
                out["stack_system"][f"{st} / {s}"] = block(rs)
    for s in systems:
        out["system"][s] = block([r for r in rows if r["system"] == s])
    return out


def _f(d: dict) -> str:
    return ", ".join(f"{k.replace('J0: ', '')} {c} ({n})" for k, (c, n) in d.items() if k != "kept") or "-"


def _line(name, b) -> str:
    k0, k1 = b["j0"].get("kept", (0, 0)), b["j0b"].get("kept", (0, 0))
    return (f"| {name} | {b['yes'][0]} ({b['yes'][1]}) | {k0[0]} ({k0[1]}) | {k1[0]} ({k1[1]}) | {_f(b['j0'])} | "
            f"{_f(b['j0b'])} |")


HEAD = ["| | yes | J0 kept | J0b kept | J0 refused by reason | J0b refused by reason |", "|---|---|---|---|---|---|"]


def markdown(rows, T) -> str:
    diff = [r for r in rows if r["j0b"] == "J0: differential"]
    fy = [r for r in rows if r["j0b"] == "kept" and r["truth"] in RR.NOT_EC]
    bn = [r for r in rows if r["seed_flux"] == "burgers_n"]
    changed = [r for r in rows if r["j0"] != r["j0b"]]
    a6d = [r for r in rows if r["form"] is not None and [r["form"], r["eq_type"]] != r["call_a6_first"]]
    envs = collections.Counter((r["env"].get("julia_version"), r["env"].get("staticarrays_version"),
                                r["env"].get("source", "recorded by the run")) for r in rows)
    L = ["# J0b on the stored round 2", "",
         f"J0b (`j0b_gate.py`, amendment 20261212T124723Z; window for this run: amendment {window_entry()}) on every "
         "yes of the three stacks of the stored round 2 (`out/r2_stored/run/<stack>.jsonl`), the case files "
         "materialised and each compared with the manifest's sha256 (`r2_stored_j0b.py`). Before = J0 on the same rows "
         "(`run/j0/gated.json`). A precondition, NOT a proof: J0b runs each flux at 28 fixed points per system, at "
         "every orientation 1..d or at a fixed list of normals, and compares with the reader's exact reading there; "
         "other points, normals, gamma / gravity / velocity values and callee-level method choice are not checked. "
         + RR.CAVEAT, "",
         "VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): "
         + RR.PHYSICAL, "",
         "Counts are CASES, rows in brackets; a case = (set, id). Per stack a case has one row; over all stacks a "
         "case is counted under an outcome if at least one of its rows has it (so outcome columns can sum to more "
         "than the yes cases).", "",
         "Julia per row: " + "; ".join(f"Julia {j} / StaticArrays {s} ({src}): {n} rows"
                                         for (j, s, src), n in sorted(envs.items(), key=str)), "",
         f"Call form and equations type per row from the row's own stack's reading (J0b part 5): {len(a6d)} rows "
         f"({_cr(a6d)[0]} cases) are called differently than an a6-first choice would call them.", "",
         "## Per stack", ""] + HEAD
    L += [_line(st, T["stack"][st]) for st in RR.STACKS] + [_line("all stacks", T["all"])]
    L += ["", "## Per system (all stacks)", ""] + HEAD + [_line(s, b) for s, b in T["system"].items()]
    L += ["", "## Per stack and system", ""] + HEAD + [_line(s, b) for s, b in T["stack_system"].items()]
    L += ["", f"## Yes rows J0b refuses on the differential (false-yes candidates): {len(diff)} rows, "
          f"{_cr(diff)[0]} cases", ""]
    if diff:
        L += ["| set | id | stack | system | form | seed flux | reader verdict | truth label | detail |",
              "|---|---|---|---|---|---|---|---|---|"]
        L += [f"| {r['set']} | {r['id']} | {r['stack']} | {r['system']} | {r['form']} | {r['seed_flux']} | "
              f"{r['verdict_run']} | {r['truth']} | {(r['j0b_detail'] or '').replace('|', '/')[:240]} |" for r in diff]
    else:
        L += ["None."]
    L += ["", f"Yes rows J0b keeps on a case labelled not EC / error: {len(fy)} rows ({_cr(fy)[0]} cases)"
          + (": " + ", ".join(f"{r['set']}/{r['id']} {r['stack']} {r['truth']}" for r in fy) if fy else "") + "."]
    tb = collections.Counter((r["stack"], r["j0b"], r["truth"]) for r in rows)
    L += ["", "J0b outcome by truth label (rows): " + "; ".join(f"{st} {o} / {t}: {n}" for (st, o, t), n in
                                                                 sorted(tb.items(), key=str)) + "."]
    bo = collections.Counter((r["j0"], r["j0b"], r["form"]) for r in bn)
    L += ["", f"## The burgers_n cases (J0's MethodError harness fault): {_cr(bn)[0]} cases ({len(bn)} rows)", "",
          "J0 -> J0b (call form J0b used): " + "; ".join(f"{a} -> {b} ({f}): {n} rows" for (a, b, f), n in
                                                          sorted(bo.items(), key=str)) + "."]
    cc = collections.Counter((r["system"], r["form"], r["j0"], r["j0b"]) for r in changed)
    L += ["", f"## Rows whose outcome changed: {len(changed)} rows, {_cr(changed)[0]} cases", "",
          "| system | form | J0 | J0b | rows |", "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {e} | {n} |" for (a, b, c, e), n in sorted(cc.items(), key=str)]
    other = [r for r in rows if r["j0b"] not in ("kept", "J0: differential")]
    if other:
        od = collections.Counter((r["system"], r["j0b"], (r["j0b_detail"] or "")[:140]) for r in other)
        L += ["", "Other J0b refusals by system, reason and detail (first 140 characters):", "",
              "| system | reason | detail | rows |", "|---|---|---|---|"]
        L += [f"| {a} | {b} | {c.replace('|', '/')} | {n} |" for (a, b, c), n in sorted(od.items(), key=str)]
    vn = sum(r["verdict_now"] != r["verdict_run"] for r in rows)
    L += ["", f"Rows whose reader verdict now differs from the stored run's: {vn}."]
    return "\n".join(L) + "\n"


def report(out: Path = OUT, write: bool = True) -> dict:
    rows = rescore(out)
    T = tables(rows)
    text = markdown(rows, T)
    res = {"j0b_gate_sha256": RS.sha256((HERE / "j0b_gate.py").read_bytes()),
           "j0_gate_sha256": RS.sha256((HERE / "j0_gate.py").read_bytes()),
           "this_sha256": RS.sha256(Path(__file__).read_bytes()), "tables": T,
           "rows": [{k: v for k, v in r.items() if k not in ("j0b_gate", "env", "j0_detail")}
                    | {"julia_version": r["env"].get("julia_version")} for r in rows]}
    if write:
        (out / "J0B_R2.md").write_text(text)
        (out / "j0b_r2.json").write_text(json.dumps(res, separators=(",", ":"), default=str) + "\n")
        print(text)
    return res | {"md": text}


def main(argv=None):
    if argv is None and len(sys.argv) > 1 and sys.argv[1] == "--reader":
        reader_side(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["run", "reader", "report"])
    ap.add_argument("--dir", default=str(CASES))
    a = ap.parse_args(argv)
    if a.phase == "reader":         # the reader side only: no Julia, no gate (counts the per-row call choice)
        x = affected(run(Path(a.dir), reader_only=True))
        print(json.dumps({k: v for k, v in x.items() if k != "rows"}, indent=1))
        for d in x["rows"]:
            print(*d)
        return
    if a.phase == "run":
        t0 = time.monotonic()
        run(Path(a.dir))
        print(f"run: {time.monotonic() - t0:.0f}s", flush=True)
    report()


if __name__ == "__main__":
    main()
