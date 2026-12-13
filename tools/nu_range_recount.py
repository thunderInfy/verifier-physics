"""Before/after recount of the nu-range fix (ee4debb8, parent f92a6eef) on every committed scheme spec.

    uv run python tools/nu_range_recount.py            # run both trees, write benchmark/nu_range_recount.json
    uv run python tools/nu_range_recount.py --check    # the totals of the stored record (no run)

Each of the two commits is extracted with `git archive` into its own temporary directory, and `schemes.check`
of THAT tree runs on the specs of THAT tree in a subprocess (cwd and PYTHONPATH the extracted tree); the working
tree is never read. Exact checker only, no Lean.

A committed spec is what the census behind the commit message read (same rule): in every tracked `*.json` and
`*.jsonl` outside papers/ and lean/, at any depth, a dict with a `named_claims` list and one of `pde`, `scheme`,
`claims`, and every differential case with `layer` "schemes" (its `spec`, with `named_claims` set to its
`kind`). Specs with the same content (sha256 of the sorted JSON) are run once; `specs` counts the distinct ones.
A row is a row of the report's `checks`; `VERIFIED rows` counts those with status VERIFIED. A spec that raises
or runs past TIMEOUT seconds is kept with the error in place of its rows.

The record holds no spec, only names, hashes and verdicts, so the scans of committed specs do not count it.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark" / "nu_range_recount.json"
BEFORE, AFTER = "f92a6eef", "ee4debb8"
SKIP = ("papers/", "lean/")
TIMEOUT = 300


# ---------------------------------------------------------------- run inside one extracted tree

def walk(x, path):
    if isinstance(x, dict) and x.get("layer") == "schemes" and isinstance(x.get("spec"), dict) and "kind" in x:
        yield f"{path}/{x.get('id')}", {**x["spec"], "named_claims": [x["kind"]]}      # differential cases
        return
    if isinstance(x, dict):
        if isinstance(x.get("named_claims"), list) and ("pde" in x or "scheme" in x or "claims" in x):
            yield path, x
            return
        for k, v in x.items():
            yield from walk(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walk(v, f"{path}[{i}]")


class Slow(Exception):
    pass


def _alarm(*_):
    raise Slow()


def measure(tree: Path) -> dict:
    """Every committed spec of `tree` (a git-archive extraction, also the cwd) and its rows under that tree's
    checker: {"files": {name: sha256}, "entries": {path: spec sha256}, "specs": {spec sha256: result}}."""
    import physverify
    from physverify.schemes import check
    here = Path(physverify.__file__).resolve()
    if tree.resolve() not in here.parents:
        raise SystemExit(f"physverify imported from {here}, not from {tree}")
    names = sorted((tree / "FILES").read_text().split("\n"))
    files, entries, specs = {}, {}, {}
    signal.signal(signal.SIGALRM, _alarm)
    for n in names:
        if not n or n.startswith(SKIP):
            continue
        raw = (tree / n).read_bytes()
        try:
            text = raw.decode()
            data = ([json.loads(l) for l in text.splitlines() if l.strip()] if n.endswith(".jsonl")
                    else json.loads(text))
        except ValueError:
            continue                                    # not JSON: no spec
        found = list(walk(data, n))
        if not found:
            continue
        files[n] = hashlib.sha256(raw).hexdigest()
        for path, spec in found:
            key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
            entries[path] = key
            if key in specs:
                specs[key]["also"].append(path)
                continue
            signal.alarm(TIMEOUT)
            try:
                rep = check(json.loads(json.dumps(spec)))
                r = {"checks": [[c["check"], c["status"]] for c in rep["checks"]],
                     "claims": [[c["claim"], c["verdict"]] for c in rep["claims"]],
                     "report_sha256": hashlib.sha256(json.dumps(rep, sort_keys=True, default=str).encode()).hexdigest()}
            except Slow:
                r = {"error": f"timeout ({TIMEOUT} s)"}
            except Exception as ex:                     # noqa: BLE001  (kept as the spec's outcome)
                r = {"error": f"{type(ex).__name__}: {ex}"[:300]}
            finally:
                signal.alarm(0)
            specs[key] = {"first": path, "also": [], **r}
            print(path, r.get("error") or [c[1] for c in r["claims"]], file=sys.stderr, flush=True)
    return {"files": files, "entries": entries, "specs": specs}


# ---------------------------------------------------------------- the two runs and the record

def _git(*args, **kw):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, **kw).stdout


def extract(rev: str, into: Path) -> str:
    """`git archive` of rev into `into`, with FILES = its tracked *.json / *.jsonl names; the full sha."""
    full = _git("rev-parse", f"{rev}^{{commit}}", text=True).strip()
    subprocess.run(["tar", "-x", "-C", str(into)], input=_git("archive", full), check=True)
    names = _git("ls-tree", "-r", "--name-only", full, text=True).split("\n")
    (into / "FILES").write_text("\n".join(n for n in names if n.endswith((".json", ".jsonl"))))
    return full


def start(tree: Path, out: Path) -> subprocess.Popen:
    env = {**os.environ, "PYTHONPATH": str(tree)}
    return subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--measure", str(tree), str(out)],
                            cwd=tree, env=env)


def statuses(r: dict) -> list:
    return r.get("checks") or []


def compare(before: dict, after: dict) -> dict:
    """Per distinct spec the rows at each commit, and the totals."""
    if before["entries"] != after["entries"]:
        raise SystemExit("the two commits hold different specs: the recount compares the same specs")
    rows, changed, claims_changed, detail_only, errors = [], [], [], [], []
    for key in sorted(before["specs"], key=lambda k: before["specs"][k]["first"]):
        b, a = before["specs"][key], after["specs"][key]
        name = b["first"]
        rows.append({"spec": name, "spec_sha256": key, "same_spec_at": b["also"],
                     **({"error": {"before": b.get("error"), "after": a.get("error")}}
                        if "error" in b or "error" in a else {}),
                     "before": statuses(b), "after": statuses(a),
                     "claims_before": b.get("claims", []), "claims_after": a.get("claims", [])})
        if "error" in b or "error" in a:
            errors.append(name)
            if b.get("error") != a.get("error"):
                changed.append({"spec": name, "old": b.get("error") or statuses(b), "new": a.get("error") or statuses(a)})
            continue
        if len(b["checks"]) != len(a["checks"]):
            changed.append({"spec": name, "old": b["checks"], "new": a["checks"]})
        else:
            changed += [{"spec": name, "check": p[0], "old": p[1], "new": q[1]}
                        for p, q in zip(b["checks"], a["checks"]) if p != q]
        if b["claims"] != a["claims"]:
            claims_changed.append({"spec": name, "old": b["claims"], "new": a["claims"]})
        if b["checks"] == a["checks"] and b["claims"] == a["claims"] and b["report_sha256"] != a["report_sha256"]:
            detail_only.append(name)
    nv = lambda run: sum(s == "VERIFIED" for r in run["specs"].values() for _, s in statuses(r))  # noqa: E731
    totals = {"spec files": len(before["files"]), "entries": len(before["entries"]), "specs": len(before["specs"]),
              "rows before": sum(len(statuses(r)) for r in before["specs"].values()),
              "rows after": sum(len(statuses(r)) for r in after["specs"].values()),
              "VERIFIED rows before": nv(before), "VERIFIED rows after": nv(after),
              "rows changed": len(changed), "claim verdicts changed": len(claims_changed),
              "report detail changed only": len(detail_only),
              "specs with an error": len(errors)}
    return {"totals": totals, "changed": changed, "claims_changed": claims_changed, "detail_only": detail_only,
            "specs_with_an_error": errors, "rows": rows}


def run(argv: list[str]) -> dict:
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="nu-recount-") as tmp:
        trees, shas, procs = {}, {}, {}
        for side, rev in (("before", BEFORE), ("after", AFTER)):
            trees[side] = Path(tmp) / side
            trees[side].mkdir()
            shas[side] = extract(rev, trees[side])
        for side in trees:                                # both trees at once (one process each)
            procs[side] = start(trees[side], Path(tmp) / f"{side}.json")
        for side, p in procs.items():
            if p.wait():
                raise SystemExit(f"the {side} run exited {p.returncode}")
        runs = {side: json.loads((Path(tmp) / f"{side}.json").read_text()) for side in trees}
    if runs["before"]["files"] != runs["after"]["files"]:
        raise SystemExit("the spec files differ between the two commits")
    if _git("rev-parse", f"{AFTER}^", text=True).strip() != shas["before"]:
        raise SystemExit(f"{BEFORE} is not the parent of {AFTER}")
    return {"about": "Before/after recount of the nu-range fix on every committed scheme spec, written by "
                     "tools/nu_range_recount.py (never edited by hand; the rules are in its docstring). `before` "
                     "is the fix's parent, `after` the fix; each ran its own checker (schemes.check, exact, no Lean) "
                     "on its own tree. `rows`: per distinct spec, the status of each check row at each commit.",
            "before": shas["before"], "after": shas["after"],
            "command": "uv run python " + " ".join(["tools/nu_range_recount.py", *argv]),
            "run_date_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "runtime_s": round(time.time() - t0),
            "python": sys.version.split()[0], "timeout_s": TIMEOUT,
            "spec_files": runs["before"]["files"],
            **compare(runs["before"], runs["after"])}


def main(argv: list[str]) -> None:
    if argv[:1] == ["--measure"]:
        Path(argv[2]).write_text(json.dumps(measure(Path(argv[1]))))
        return
    if argv[:1] == ["--check"]:
        print(json.dumps(json.loads(OUT.read_text())["totals"], indent=1))
        return
    record = run(argv)
    OUT.write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record["totals"], indent=1))
    for c in record["changed"]:
        print("CHANGED", c)


if __name__ == "__main__":
    main(sys.argv[1:])
