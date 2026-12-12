"""Usage:
    uv run python benchmark/differential/p1.py all                # rerun (new dated directory) + render + tables
    uv run python benchmark/differential/p1.py rerun [--dir D]    # checker (head and original tree) + solvers, resumable
    uv run python benchmark/differential/p1.py render --dir D     # D/rerun.json, D/RERUN.md from the working files
    uv run python benchmark/differential/p1.py tables [--dir D]   # D/TABLES.md (D: the newest rerun_* directory)

The rerun of the workshop paper's preregistered benchmark sets on the checker at hand, fixed by
benchmark/prereg/20261212T170451Z-p1-rerun-on-head.md. Three sets: the feasibility run (PREREG.md, cases.json),
the full run (PREREG_FULL.md, seed 20261201) and fix 1 (fix1/PREREG_FIX1.md, seed 20261202). Their original
records are read, never written. Per case:

- the checker of this tree (`head`) and of the set's original physverify/ tree (`orig`, from `git archive` into a
  scratch directory), each in its own process: verdict, reason (as run_fix1.py stores it), certificate presence,
  seconds of `check()` alone and of the whole process;
- the sentence of encode.py asked of z3 and cvc5 by run.run_case (60 s, 2 GB per query, no retry), keeping the
  solver's own seconds beside the process's.

Working files (one line per case, resumable) and results go to benchmark/differential/rerun_<UTC>/. Test code, not
trusted code: nothing under physverify/ imports this. The original runs' files are not edited."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import gen as G  # noqa: E402
import run as R  # noqa: E402

PREREG = "benchmark/prereg/20261212T170451Z-p1-rerun-on-head.md"
from p1_tables import MAIN_COMMIT  # noqa: E402  (the main commit whose physverify/ tree the rerun ran)
# orig_commit: the main commit the record names for the set's original tree (None: the record names none)
SETS = {
    "feasibility": {"prereg": "benchmark/differential/PREREG.md", "orig_tree": "8c5a3dd", "orig_commit": None,
                    "orig_label": "main column of cases.json (physverify/ tree 8c5a3dd)"},
    "full": {"prereg": "benchmark/differential/PREREG_FULL.md", "orig_tree": "8c5a3dd", "orig_commit": "dda51a7",
             "orig_label": "full_rows.jsonl (dda51a7, physverify/ tree 8c5a3dd)"},
    "fix1": {"prereg": "benchmark/differential/fix1/PREREG_FIX1.md", "orig_tree": "8cb0129a:physverify",
             "orig_commit": "8cb0129a", "orig_label": "after_fix1.jsonl (8cb0129a, physverify/ tree b277795d)"},
}
# a verdict as counted in the tables: V / R / U, or "other" (MALFORMED, NOT_APPLICABLE, an exception)
VRU = {"VERIFIED": "V", "REFUTED": "R", "UNKNOWN": "U"}


def bucket(verdict: str) -> str:
    return VRU.get(verdict, "other")


# ---------------------------------------------------------------- the cases and their original records

def _jsonl(path: Path) -> dict:
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r
    return out


def cases(name: str) -> list:
    """The set's cases, each with `original` (the stored verdict of the preregistered run) and, for fix 1, `base`."""
    if name == "feasibility":
        out = R.load_cases()
        for c in out:
            c["original"] = c["checker"]["main"]
        return out
    if name == "full":
        stored = _jsonl(HERE / "full_rows.jsonl")
        out = G.cases(20261201)
        for c in out:
            c["original"] = stored[c["id"]]["checker"]
        return out
    after, rows = _jsonl(HERE / "fix1" / "after_fix1.jsonl"), _jsonl(HERE / "fix1" / "rows_fix1.jsonl")
    out = G.cases(20261202)
    for c in out:
        c["original"] = after[c["id"]]["checker_after"]["verdict"]
        c["original_detail"] = after[c["id"]]["checker_after"].get("detail")
        c["base"] = rows[c["id"]]["checker_base"]["verdict"]
    return out


def original_rows(name: str) -> dict:
    """id -> the stored solver outcome and seconds of the original run (feasibility: results.json)."""
    if name == "feasibility":
        return {r["id"]: r for r in json.loads((HERE / "results.json").read_text())["cases"]}
    return _jsonl(HERE / ("full_rows.jsonl" if name == "full" else "fix1/rows_fix1.jsonl"))


# ---------------------------------------------------------------- the checker, in a child process

def _checker_child(root: str) -> None:
    """In the child: verdict, reason, certificate presence and the seconds of check() for the case on stdin,
    from the package under `root`."""
    sys.path[:] = [root] + [p for p in sys.path if Path(p).resolve() not in (HERE, ROOT)]
    for name in [m for m in sys.modules if m.split(".")[0] == "physverify"]:
        del sys.modules[name]
    case = json.load(sys.stdin)
    t0 = time.perf_counter()
    try:
        if case.get("layer") == "reconstruction":
            from physverify import reconstruction as layer
            rep = layer.check(case["spec"])
            seconds = time.perf_counter() - t0
            v = rep["claims"][(case.get("variant") or {}).get("claim", 0)]
            out = {"verdict": v["verdict"], "detail": str(v.get("detail", ""))[:3000], "seconds": seconds,
                   "witness": bool(v.get("witness")), "lean_statements": "n/a (reconstruction layer)"}
        else:
            from physverify import schemes as layer
            spec = {**case["spec"], "named_claims": [case["kind"]]}
            rep = layer.check(spec)
            seconds = time.perf_counter() - t0
            v = next(c for c in rep["claims"])
            used = {e["check"] for e in v.get("evidence", [])}
            deciding = set(v.get("decided_by") or [])
            rows = [f"{r['check']} {r['status']}: {r['detail']}"[:600] for r in rep["checks"] if r["check"] in used]
            out = {"verdict": v["verdict"], "detail": " || ".join([str(v.get("detail", ""))[:1000]] + rows)[:3000],
                   "seconds": seconds, "decided_by": sorted(deciding),
                   "witness": any(bool(r.get("witness")) for r in rep["checks"] if r["check"] in deciding),
                   "lean_statements": _lean_statements(spec, rep, deciding)}
        assert Path(layer.__file__).resolve().is_relative_to(Path(root).resolve()), layer.__file__
    except Exception as ex:  # noqa: BLE001  (an exception of the checker is its answer to the spec)
        out = {"verdict": f"raises {type(ex).__name__}: {ex}"[:120], "detail": "", "seconds": time.perf_counter() - t0,
               "witness": False, "lean_statements": 0}
    print(json.dumps(out))


def _lean_statements(spec: dict, rep: dict, deciding: set):
    """How many Lean theorems the judge states for the deciding checks: lean_cert.certify with Lean replaced by a
    stub that records the statements and accepts none, so no guarantee changes and Lean never runs. An int, or a
    string saying why it could not be counted (an older tree without this interface)."""
    try:
        from physverify import lean_backend
        from physverify.schemes import lean_cert
    except Exception as ex:  # noqa: BLE001
        return f"n/a: {type(ex).__name__}"
    seen = []

    class _No:
        ok = False

    def stub(items, **_):
        seen.extend(n for n, *_ in items)
        return {n: _No() for n, *_ in items}

    keep = lean_backend.check_batch
    lean_backend.check_batch = stub
    try:
        lean_cert.certify([(spec, rep)])     # after the verdict was read; it may relabel guarantees only
    except Exception as ex:  # noqa: BLE001
        return f"n/a: {type(ex).__name__}: {ex}"[:120]
    finally:
        lean_backend.check_batch = keep
    return sum(any(n.startswith(f"s0_{c}_") or n.startswith(f"s0_{c}") for c in deciding) for n in seen)


def checker(root: Path, case: dict) -> dict:
    t0 = time.time()
    p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--checker-child", str(root)],
                       input=json.dumps(case), capture_output=True, text=True, timeout=900)
    got = (json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 and p.stdout.strip()
           else {"verdict": f"failed: {p.stderr[-200:]}", "detail": "", "seconds": None})
    if got.get("seconds") is not None:
        got["seconds"] = round(got["seconds"], 4)
    return {**got, "process_seconds": round(time.time() - t0, 2)}


# ---------------------------------------------------------------- the solvers, with their own seconds

def ask(solver: str, text: str, seconds: float = R.SECONDS) -> dict:
    """run.ask, keeping the solver's own seconds (`solve_seconds`, measured in the child around parsing and
    solving, the import excluded), which run.ask drops. The child is run.py's own `--solve`."""
    import resource
    import re
    import signal
    import threading
    with tempfile.TemporaryDirectory() as tmp:
        q, o_, e_ = (Path(tmp) / n for n in ("q.smt2", "out", "err"))
        q.write_text(text)
        t0 = time.time()
        with open(o_, "w") as o, open(e_, "w") as e:
            p = subprocess.Popen([sys.executable, str(HERE / "run.py"), "--solve", solver, str(q)], stdout=o, stderr=e,
                                 preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (R.ADDRESS_SPACE,) * 2))
            timer = threading.Timer(seconds, p.kill)
            timer.start()
            _, status, usage = os.wait4(p.pid, 0)
            fired = not timer.is_alive()
            timer.cancel()
            p.returncode = os.waitstatus_to_exitcode(status)
        got = {"seconds": round(time.time() - t0, 2), "peak_mb": round(usage.ru_maxrss / 1024), "model": {}, "note": "",
               "solve_seconds": None}
        stdout, stderr = o_.read_text().strip(), e_.read_text()
    if p.returncode == -signal.SIGKILL and fired:
        return {**got, "result": "timeout", "note": f"killed after {seconds} s"}
    if p.returncode == 0 and stdout:
        return {**got, **json.loads(stdout.splitlines()[-1])}
    last = (stderr.strip().splitlines() or [f"exit {p.returncode}"])[-1][:200]
    oom = re.search(r"MemoryError|bad_alloc|out of memory|memout|Cannot allocate", stderr, re.I)
    return {**got, "result": "memory" if oom else "unknown", "note": f"the process ended with: {last}"}


_judge = R.judge


def judge(sentence: dict, got: dict) -> dict:
    out = _judge(sentence, got)
    s = got.get("solve_seconds")
    out["solve_seconds"] = round(s, 3) if isinstance(s, (int, float)) else None
    return out


# ---------------------------------------------------------------- the run

def _tree(ref: str, tmp: Path) -> Path:
    """A scratch root whose physverify/ is the tree `ref` (a tree id of physverify/, or <commit>:physverify)."""
    root = tmp / ref.replace(":", "_")
    if not root.exists():
        (root / "physverify").mkdir(parents=True)
        (root / "lean").mkdir()       # older lean_backend.py makes lean/build_certs at import; Lean never runs here
        tar = subprocess.run(["git", "archive", ref], cwd=ROOT, capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(root / "physverify")], input=tar, check=True)
    return root


def _append(path: Path, row: dict) -> None:
    with path.open("a") as f:
        f.write(json.dumps(row) + "\n")


def phase_checker(out: Path, tmp: Path) -> None:
    for name, meta in SETS.items():
        orig_root = _tree(meta["orig_tree"], tmp)
        path, done = out / f"checker_{name}.jsonl", _jsonl(out / f"checker_{name}.jsonl")
        print(f"[{name}] checker: {len(done)} done", flush=True)
        for c in cases(name):
            if c["id"] in done:
                continue
            load = os.getloadavg()[0]
            row = {"id": c["id"], "kind": c["kind"], "variant": c.get("variant") or {}, "purpose": c.get("purpose", "compare"),
                   "original": c["original"], "load1": round(load, 2),
                   "head": checker(ROOT, c), "orig": checker(orig_root, c)}
            if "base" in c:
                row["base"] = c["base"]
            _append(path, row)
            print(f"  {name:11s} {c['id']:46s} orig {c['original'][:14]:14s} head {row['head']['verdict'][:14]:14s} "
                  f"{row['head']['seconds']} s load {load:.2f}", flush=True)


def phase_solvers(out: Path) -> None:
    R.ask, R.judge = ask, judge
    for name in SETS:
        path, done = out / f"solvers_{name}.jsonl", _jsonl(out / f"solvers_{name}.jsonl")
        heads = _jsonl(out / f"checker_{name}.jsonl")
        print(f"[{name}] solvers: {len(done)} done", flush=True)
        for c in cases(name):
            if c["id"] in done:
                continue
            load, t0 = os.getloadavg()[0], time.time()
            r = R.run_case({**c, "checker": {"pin": c["original"], "main": heads[c["id"]]["head"]["verdict"]}}, R.SECONDS)
            row = {"id": c["id"], "load1": round(load, 2), "relation": r["relation"],
                   "well_formed": (r["well_formed"] or {}).get("well_formed"),
                   "denominators": [{n: x[n]["outcome"] for n in R.SOLVERS} | {"verdict": x["verdict"]}
                                    for x in r["denominators"]],
                   "sentence_sha256": hashlib.sha256((r["sentence"] or "").encode()).hexdigest(),
                   "solvers": {n: {k: s.get(k) for k in ("outcome", "seconds", "solve_seconds", "peak_mb", "witness_check")}
                               for n, s in r["solvers"].items()},
                   "outcome": r["outcome"], "comparison_original": r["comparison"]["pin"],
                   "comparison_head": r["comparison"]["main"], "wall_seconds": round(time.time() - t0, 2)}
            _append(path, row)
            print(f"  {name:11s} {c['id']:46s} {r['outcome']:14s} {row['comparison_head']:28s} "
                  f"{row['wall_seconds']:7.1f} s load {load:.2f}", flush=True)


def machine() -> dict:
    cpu = next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                if line.startswith("model name")), "unknown")
    mem = next((line.split(":", 1)[1].strip() for line in Path("/proc/meminfo").read_text().splitlines()
                if line.startswith("MemTotal")), "unknown")
    return {"cpu": cpu, "cpus": os.cpu_count(), "memory": mem, "kernel": platform.release(),
            "python": platform.python_version()}


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def rerun(out: Path | None) -> Path:
    out = out or HERE / f"rerun_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
    out.mkdir(parents=True, exist_ok=True)
    meta_path = out / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {
        "prereg": PREREG, "commit": git("rev-parse", "--short", "HEAD"),
        "physverify_tree": git("rev-parse", "--short", "HEAD:physverify"), "machine": machine(),
        "versions": R.versions(), "limits": {"seconds": R.SECONDS, "address_space_gb": R.ADDRESS_SPACE // 1024 ** 3},
        "phases": {}}
    if meta["physverify_tree"] != git("rev-parse", "--short", "HEAD:physverify"):
        raise SystemExit(f"{out.name} was started on physverify/ tree {meta['physverify_tree']}; this tree differs")
    meta_path.write_text(json.dumps(meta, indent=1) + "\n")
    with tempfile.TemporaryDirectory() as tmp:
        for phase, fn in (("checker", lambda: phase_checker(out, Path(tmp))), ("solvers", lambda: phase_solvers(out))):
            t0 = time.time()
            started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            fn()
            meta["phases"].setdefault(phase, []).append({"started": started, "wall_seconds": round(time.time() - t0, 1)})
            meta_path.write_text(json.dumps(meta, indent=1) + "\n")
    return out


# ---------------------------------------------------------------- render: rerun.json, RERUN.md

def _stats(xs: list) -> dict:
    xs = [x for x in xs if isinstance(x, (int, float))]
    return {"n": len(xs), "median": round(statistics.median(xs), 3) if xs else None,
            "max": round(max(xs), 3) if xs else None}


def kind_label(row: dict) -> str:
    sentence = (row.get("variant") or {}).get("sentence")
    return row["kind"] + (f" ({sentence})" if sentence else "")


def load(out: Path) -> dict:
    data = {}
    for name in SETS:
        ck, sv = _jsonl(out / f"checker_{name}.jsonl"), _jsonl(out / f"solvers_{name}.jsonl")
        n = len(cases(name))
        if len(ck) != n or len(sv) != n:
            raise SystemExit(f"{name}: {len(ck)} checker rows, {len(sv)} solver rows of {n}; run `rerun --dir {out}`")
        data[name] = [{**ck[i], "solver": sv[i]} for i in ck]
    return data


def causes(out: Path) -> dict:
    """id -> cause of a changed verdict, from CAUSES.json in the rerun directory (written by reading the reasons and
    the commits; a change with no entry is 'unexplained')."""
    p = out / "CAUSES.json"
    return json.loads(p.read_text()) if p.exists() else {}


def summarize(out: Path) -> dict:
    data, orig_solvers, why = load(out), {n: original_rows(n) for n in SETS}, causes(out)
    meta = json.loads((out / "meta.json").read_text())
    res = {"about": "p1.py render (never edited by hand): the rerun of the P1 benchmark sets on head, beside the "
                    "stored original verdicts", "meta": meta, "sets": {}}
    for name, rows in data.items():
        changed, reproduced, reason_changed, cert_changed, solver_changed = [], [], [], [], []
        for r in rows:
            h, o = r["head"], r["orig"]
            if o["verdict"] != r["original"]:
                reproduced.append({"id": r["id"], "stored": r["original"], "orig_tree_now": o["verdict"]})
            if h["verdict"] != r["original"]:
                changed.append({"id": r["id"], "kind": kind_label(r), "original": r["original"], "head": h["verdict"],
                                "orig_reason": o["detail"][:400], "head_reason": h["detail"][:400],
                                "cause": why.get(f"{name}/{r['id']}", "unexplained")})
            elif h["detail"] != o["detail"]:
                reason_changed.append({"id": r["id"], "verdict": h["verdict"], "orig": o["detail"][:300],
                                       "head": h["detail"][:300]})
            if (h.get("witness"), h.get("lean_statements")) != (o.get("witness"), o.get("lean_statements")):
                cert_changed.append({"id": r["id"], "verdict": f"{r['original']} -> {h['verdict']}",
                                     "orig": [o.get("witness"), o.get("lean_statements")],
                                     "head": [h.get("witness"), h.get("lean_statements")]})
            stored = orig_solvers[name][r["id"]]
            if stored.get("outcome") != r["solver"]["outcome"]:
                solver_changed.append({"id": r["id"], "stored": stored.get("outcome"), "rerun": r["solver"]["outcome"],
                                       "seconds": {n: r["solver"]["solvers"][n]["seconds"] for n in R.SOLVERS}})
        res["sets"][name] = {
            "cases": len(rows), "original": SETS[name]["orig_label"],
            "orig_tree": git("rev-parse", "--short=7", SETS[name]["orig_tree"]),
            "verdicts_original": dict(Counter(r["original"] for r in rows)),
            "verdicts_head": dict(Counter(r["head"]["verdict"] for r in rows)),
            "verdict_changed": changed, "original_not_reproduced": reproduced,
            "reason_changed_same_verdict": reason_changed, "certificate_changed": cert_changed,
            "solver_outcome_changed": solver_changed,
            "comparison_head": dict(Counter(r["solver"]["comparison_head"] for r in rows)),
            "disagreements_head": [r["id"] for r in rows if r["solver"]["comparison_head"] == "DISAGREEMENT"],
            "checker_seconds_total": round(sum(r["head"]["seconds"] or 0 for r in rows), 1),
            "solver_wall_seconds_total": round(sum(r["solver"]["wall_seconds"] for r in rows), 1),
            "load1": _stats([r["load1"] for r in rows] + [r["solver"]["load1"] for r in rows])}
        res["sets"][name]["per_kind"] = per_kind(rows)
    return res


def per_kind(rows: list) -> list:
    out = []
    for kind in dict.fromkeys(kind_label(r) for r in rows if r["purpose"] == "compare"):
        ks = [r for r in rows if r["purpose"] == "compare" and kind_label(r) == kind]
        out.append(_kind_row(kind, ks))
    wf = [r for r in rows if r["purpose"] == "well_formed"]
    if wf:
        out.append(_kind_row("emptying spellings (well-formedness only)", wf))
    return out


def _kind_row(kind: str, ks: list) -> dict:
    solved = lambda n: [r["solver"]["solvers"][n] for r in ks if r["solver"]["solvers"][n]["outcome"] != "not_defined"
                        and r["solver"]["solvers"][n]["outcome"] != "not_encoded"]
    return {"kind": kind, "claims": len(ks),
            "original": {b: sum(bucket(r["original"]) == b for r in ks) for b in ("V", "R", "U", "other")},
            "head": {b: sum(bucket(r["head"]["verdict"]) == b for r in ks) for b in ("V", "R", "U", "other")},
            "changed": sum(r["head"]["verdict"] != r["original"] for r in ks),
            "checker_seconds": _stats([r["head"]["seconds"] for r in ks]),
            "checker_process_seconds": _stats([r["head"]["process_seconds"] for r in ks]),
            **{n: {"asked": len(solved(n)), "timeout": sum(s["outcome"] == "timeout" for s in solved(n)),
                   "decided": sum(s["outcome"] in ("holds", "fails") for s in solved(n)),
                   "solve_seconds": _stats([s["solve_seconds"] for s in solved(n) if s["outcome"] in ("holds", "fails")]),
                   "process_seconds": _stats([s["seconds"] for s in solved(n) if s["outcome"] in ("holds", "fails")])}
               for n in R.SOLVERS}}


def _fmt(s: dict) -> str:
    return "-" if not s["n"] else f"{s['median']:.3g} / {s['max']:.3g}"


def render(out: Path) -> None:
    res = summarize(out)
    (out / "rerun.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "RERUN.md").write_text(report(res, out))


def report(res: dict, out: Path) -> str:
    m = res["meta"]
    L = [f"# P1 rerun on head ({out.name})", "",
         f"Generated by `benchmark/differential/p1.py render`; never edited by hand. Fixed beforehand by `{PREREG}`. "
         "The original preregistered results are the primary result and are not edited; this is a separate, dated "
         "record. The causes of changed verdicts are in CAUSES.json (written by reading the reasons and the commits).",
         "",
         f"- Checker: physverify/ tree {m['physverify_tree']}, the tree of main at {MAIN_COMMIT}. The `commit` field "
         f"of meta.json and rerun.json, {m['commit']}, is the work-branch commit the run started from (it changes no "
         "file under physverify/), not on main after the merge's rebase.",
         f"- Machine: {m['machine']['cpu']}, {m['machine']['cpus']} CPUs, {m['machine']['memory']}; Python "
         f"{m['machine']['python']}; kernel {m['machine']['kernel']}.",
         f"- Solvers: z3 {m['versions']['z3']}, cvc5 {m['versions']['cvc5']}; {m['limits']['seconds']} s wall clock and "
         f"{m['limits']['address_space_gb']} GB address space per query; no retry.",
         "- Phases (wall clock): " + "; ".join(f"{p} {sum(x['wall_seconds'] for x in xs) / 60:.1f} min"
                                               + (f" (in {len(xs)} parts)" if len(xs) > 1 else "")
                                               for p, xs in m["phases"].items()) + ".", ""]
    for name, s in res["sets"].items():
        L += [f"## {name} ({s['cases']} cases; original: {s['original']})", "",
              f"- Verdicts, original: {_counts(s['verdicts_original'])}; head: {_counts(s['verdicts_head'])}.",
              f"- Comparison with the solvers on head: {_counts(s['comparison_head'])}; disagreements: "
              f"{len(s['disagreements_head']) or 'none'}.",
              f"- Original tree re-executed now: {s['cases'] - len(s['original_not_reproduced'])} of {s['cases']} stored "
              f"verdicts reproduced" + (": not reproduced " + ", ".join(f"{x['id']} ({x['stored']} stored, "
                                                                          f"{x['orig_tree_now']} now)"
                                                                          for x in s['original_not_reproduced'])
                                        if s['original_not_reproduced'] else "") + ".",
              f"- Same verdict, different reason: {len(s['reason_changed_same_verdict'])}; certificate presence "
              f"changed: {len(s['certificate_changed'])}; solver outcome differs from the stored one: "
              f"{len(s['solver_outcome_changed'])}.",
              f"- Seconds: check() summed over the set {s['checker_seconds_total']}; solver phase wall "
              f"{s['solver_wall_seconds_total']}; 1-min load average during the set median {s['load1']['median']}, "
              f"max {s['load1']['max']}.", "",
              "| kind | claims | original V/R/U/other | head V/R/U/other | changed | check() s median / max | "
              "z3 s median / max (decided) | cvc5 s median / max (decided) |", "|---|---|---|---|---|---|---|---|"]
        for k in s["per_kind"]:
            L.append(f"| {k['kind']} | {k['claims']} | {_vru(k['original'])} | {_vru(k['head'])} | {k['changed']} | "
                     f"{_fmt(k['checker_seconds'])} | {_fmt(k['z3']['solve_seconds'])} ({k['z3']['decided']}/{k['z3']['asked']}) "
                     f"| {_fmt(k['cvc5']['solve_seconds'])} ({k['cvc5']['decided']}/{k['cvc5']['asked']}) |")
        L += ["", f"### Changed verdicts ({len(s['verdict_changed'])})", ""]
        if s["verdict_changed"]:
            L += ["| case | kind | original | head | cause |", "|---|---|---|---|---|"]
            L += [f"| {c['id']} | {c['kind']} | {c['original']} | {c['head']} | {c['cause']} |" for c in s["verdict_changed"]]
        else:
            L.append("None.")
        if s["solver_outcome_changed"]:
            L += ["", f"### Solver outcomes that differ from the stored run ({len(s['solver_outcome_changed'])})", "",
                  "| case | stored | rerun | z3 s | cvc5 s |", "|---|---|---|---|---|"]
            L += [f"| {c['id']} | {c['stored']} | {c['rerun']} | {c['seconds']['z3']} | {c['seconds']['cvc5']} |"
                  for c in s["solver_outcome_changed"]]
        L.append("")
    return "\n".join(L) + "\n"


def _counts(c: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))


def _vru(c: dict) -> str:
    return f"{c['V']}/{c['R']}/{c['U']}/{c['other']}"


def newest() -> Path:
    dirs = sorted(HERE.glob("rerun_*/rerun.json"))
    if not dirs:
        raise SystemExit("no rerun_*/rerun.json yet")
    return dirs[-1].parent


def main() -> None:
    if len(sys.argv) > 2 and sys.argv[1] == "--checker-child":
        return _checker_child(sys.argv[2])
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("all", "rerun", "render", "tables"))
    ap.add_argument("--dir", type=Path)
    a = ap.parse_args()
    if a.command in ("all", "rerun"):
        out = rerun(a.dir)
        if a.command == "rerun":
            return
        render(out)
        import p1_tables
        return p1_tables.write(out)
    if a.command == "render":
        return render(a.dir or newest())
    import p1_tables
    p1_tables.write(a.dir or newest())


if __name__ == "__main__":
    main()
