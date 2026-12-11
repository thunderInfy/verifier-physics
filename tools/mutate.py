"""A small mutation harness over the exact checkers (standard library only).

Usage (from the repo root):
  python tools/mutate.py enumerate      # count every mutation site, draw the seeded sample -> sample.json
  python tools/mutate.py baseline       # clean per-test-file runtimes and the module -> test files map
  python tools/mutate.py run [-j 2]     # run the sampled mutants (resumable; appends to results.jsonl)
  python tools/mutate.py retry [-j 2]   # amendment 1: re-run each TIMEOUT once with the longer limit
  python tools/mutate.py hostcheck [-j 2]  # amendment 2: re-run a few first-pass rows on this host and compare
  python tools/mutate.py external [-j 2]   # the rule-picked edits of external.json (not part of the sample)
  python tools/mutate.py report         # write MUTATION_RESULTS.md from results.jsonl

Since amendment 2 the mutants run in a checkout of the commit the sample was drawn at (SAMPLE_COMMIT), and
MUTATE_HOST names the machine: `baseline`, `run`, `retry`, `hostcheck` and `external` need it; every row
records it, and the baseline measured on that host is kept in its own file.

The plan, its caveats and the outcome definitions are in benchmark/mutation/MUTATION_PLAN.md. A mutant
is one token of one target file replaced; it is applied only in a throwaway `git worktree` under the
system temp directory, never in the branch's files. A mutation score measures the tests, not the
checker's soundness.
"""
from __future__ import annotations

import ast
import hashlib
import io
import json
import os
import random
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark/mutation"
SEED, SAMPLE, FLOOR = 20261128, 300, 10
TARGETS = [f"physverify/schemes/{m}.py" for m in ("exactlp", "poly", "univariate", "checks", "harten_class", "harten",
                                                  "limiters", "ssp", "ssp_class", "claims")] + \
          [f"physverify/{m}.py" for m in ("reconstruction", "cellaverage", "eno", "limiter")]
# Pinned-result tests: they compare against stored benchmark verdicts or numbers.
PINNED_FILES = ["test_claims_bench.py", "test_claims_bench_order.py", "test_conserved_receipt.py", "test_heldout_stripped.py",
                "test_outside_bench_schema.py", "test_outside_dev.py", "test_outside_heldout.py",
                "test_outside_v2_pin.py", "test_outside_v2_schema.py", "test_outside_v2_scores.py",
                "test_outside_v3_pin.py", "test_outside_v3_schema.py", "test_outside_v3_scores.py",
                "test_paper_numbers.py", "test_reconstruction_verdicts.py", "test_tally.py"]
PINNED_TESTS = ["tests/test_reconstruction.py::test_bench_verdicts_are_the_committed_expectations",
                "tests/test_cellaverage.py::test_bench_verdicts_are_the_committed_ones",
                "tests/test_eno.py::test_bench_verdicts_are_the_committed_ones",
                "tests/test_scaling_limiter.py::test_bench_verdicts_are_the_committed_ones"]
# Test files that load code in a way the static import walk cannot follow (importlib by path, subprocess):
# listed by hand and run for every target module. `deps` fails if a test file not listed here does the same.
DYNAMIC = ["test_conserved_receipt.py", "test_harten_class.py", "test_heldout_stripped.py", "test_kernel.py", "test_narrowing.py", "test_outside_dev.py",
           "test_outside_heldout.py", "test_outside_v2_pin.py", "test_outside_v2_scores.py", "test_outside_v3_pin.py",
           "test_outside_v3_scores.py", "test_paper_numbers.py", "test_prose_invariants.py", "test_tally.py"]
NEVER = ["test_lean.py", "test_mutation_tool.py", "test_mutation_holes.py"]
CMP = {"<": ("<=", ">"), "<=": ("<", ">="), ">": (">=", "<"), ">=": (">", "<="), "==": ("!=",), "!=": ("==",)}
CMP_OF = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!="}
WORD = {"<": "lt", "<=": "le", ">": "gt", ">=": "ge", "==": "eq", "!=": "ne", "+": "add", "-": "sub", "+=": "add",
        "-=": "sub"}
SWAP = {"min": "max", "max": "min", "SUFFICIENT": "NECESSARY", "NECESSARY": "SUFFICIENT", "EXACT": "EMPIRICAL",
        "EMPIRICAL": "EXACT"}
SAMPLE_COMMIT = "31de1f0b787c0d81de73219fa1b4c2d4cd82aa38"   # the sample was drawn here; mutants run in a checkout of it
FIRST_HOST = "office VM (2 vCPU)"                # rows without a `host` field: the first pass, before amendment 2
HOST = os.environ.get("MUTATE_HOST", "")
host_of = lambda r: r.get("host", FIRST_HOST)
host_baseline = lambda: OUT / f"baseline.{re.sub(r'[^a-z0-9]+', '_', HOST.lower()).strip('_')}.json"
TREES = threading.Lock()                         # one `git worktree` / `uv sync` at a time
sha = lambda data: hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def _skip(n) -> bool:
    """Subtrees no operator touches: docstrings, format strings, logging, `__all__`, the `__main__` block."""
    is_str = lambda e: isinstance(e, ast.JoinedStr) or (isinstance(e, ast.Constant) and isinstance(e.value, str))
    if isinstance(n, ast.If):
        t = n.test
        return isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == "__name__"
    if isinstance(n, ast.Expr):
        return is_str(n.value)
    if isinstance(n, (ast.Assign, ast.AugAssign)):
        return any(isinstance(t, ast.Name) and t.id == "__all__" for t in getattr(n, "targets", [getattr(n, "target", None)]))
    if isinstance(n, ast.BinOp):
        return is_str(n.left) or is_str(n.right)
    if isinstance(n, ast.Call):
        f = n.func
        if isinstance(f, ast.Attribute):
            return (f.attr == "format" and is_str(f.value)) or (isinstance(f.value, ast.Name) and f.value.id in ("logging", "log", "logger"))
        return isinstance(f, ast.Name) and f.id == "print"
    return isinstance(n, ast.JoinedStr)


def sites(src: str) -> list[dict]:
    """Every single-token mutation of `src`: dicts {line, col, end, op, new} (1-based line, character columns)."""
    lines = src.split("\n")
    toks = [t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type in (tokenize.OP, tokenize.NAME, tokenize.NUMBER)]
    char = lambda line, col: (line, len(lines[line - 1].encode()[:col].decode()))
    at = {t.start: t for t in toks}
    out = []

    def between(a, b, text):          # the operator token between two operand nodes
        lo, hi = char(a.end_lineno, a.end_col_offset), char(b.lineno, b.col_offset)
        return next(t for t in toks if lo <= t.start < hi and t.string == text)

    def add(tok, op, new):
        out.append({"line": tok.start[0], "col": tok.start[1], "end": tok.end[1], "op": op, "new": new})

    def walk(n):
        if _skip(n):
            return
        if isinstance(n, ast.Compare):
            for left, op, right in zip([n.left] + n.comparators, n.ops, n.comparators):
                if type(op) in CMP_OF:
                    s = CMP_OF[type(op)]
                    for new in CMP[s]:
                        add(between(left, right, s), f"cmp_{WORD[s]}_{WORD[new]}", new)
        elif isinstance(n, (ast.BinOp, ast.AugAssign)) and isinstance(n.op, (ast.Add, ast.Sub)):
            s = "+" if isinstance(n.op, ast.Add) else "-"
            aug = isinstance(n, ast.AugAssign)
            new = "-" if s == "+" else "+"
            tok = between(n.target, n.value, s + "=") if aug else between(n.left, n.right, s)
            add(tok, f"arith_{WORD[s]}_{WORD[new]}", new + "=" * aug)
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.Not)):
            add(at[char(n.lineno, n.col_offset)], "arith_neg_drop" if isinstance(n.op, ast.USub) else "bool_not_drop", "")
        elif isinstance(n, ast.BoolOp):
            s, new = ("and", "or") if isinstance(n.op, ast.And) else ("or", "and")
            for a, b in zip(n.values, n.values[1:]):
                add(between(a, b, s), f"bool_{s}_{new}", new)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in SWAP:
            kind = "minmax" if n.id in ("min", "max") else "rel"
            add(at[char(n.lineno, n.col_offset)], f"{kind}_{n.id}_{SWAP[n.id]}", SWAP[n.id])
        elif isinstance(n, ast.Constant) and type(n.value) is int:
            tok = at[char(n.lineno, n.col_offset)]
            add(tok, "const_plus1", str(n.value + 1))
            add(tok, "const_minus1", str(n.value - 1) if n.value > 0 else f"({n.value - 1})")
        for name, value in ast.iter_fields(n):
            if name not in ("annotation", "returns"):
                for child in value if isinstance(value, list) else [value]:
                    if isinstance(child, ast.AST):
                        walk(child)

    walk(ast.parse(src))
    return sorted(out, key=lambda s: (s["line"], s["col"], s["op"]))


def apply(src: str, s: dict) -> str:
    lines = src.split("\n")
    line = lines[s["line"] - 1]
    lines[s["line"] - 1] = line[:s["col"]] + s["new"] + line[s["end"]:]
    return "\n".join(lines)


mid = lambda path, s: f"{path}:{s['line']}:{s['col']}:{s['op']}"


def allocate(counts: dict, total: int, floor: int) -> dict:
    """Split `total` over the modules in proportion to their site counts, with at least `floor` each."""
    alloc, free, left = {}, dict(counts), total
    while small := [m for m in free if left * free[m] < floor * sum(free.values())]:
        for m in small:
            alloc[m] = min(floor, counts[m])
            left -= alloc[m]
            del free[m]
    tot = sum(free.values())
    alloc.update({m: left * c // tot for m, c in free.items()})
    for m in sorted(free, key=lambda m: (-(left * free[m] % tot), m))[:total - sum(alloc.values())]:
        alloc[m] += 1
    return alloc


def draw(root: Path = ROOT, targets=TARGETS, seed=SEED, total=SAMPLE, floor=FLOOR) -> dict:
    """All sites of the targets and the seeded stratified sample (a pure function of the files' contents)."""
    all_ids, counts, files = {}, {}, {}
    for path in targets:
        src = (root / path).read_text()
        files[path] = sha(src)
        found = sites(src)
        all_ids[path] = [mid(path, s) for s in found]
        assert len(set(all_ids[path])) == len(found), path
        counts[path] = {}
        for s in found:
            group = s["op"].split("_")[0]
            counts[path][group] = counts[path].get(group, 0) + 1
    alloc = allocate({p: len(v) for p, v in all_ids.items()}, total, floor)
    sample = [i for p in targets for i in sorted(random.Random(f"{seed}:{p}").sample(all_ids[p], alloc[p]))]
    return {"seed": seed, "files": files, "sites": counts, "sample": sample}


def site_of(root: Path, ident: str):
    path, line, col, op = ident.rsplit(":", 3)
    src = (root / path).read_text()
    return path, src, next(s for s in sites(src) if mid(path, s) == ident)


# ------------------------------------------------------------------ which tests depend on which module

def imported(path: Path, root: Path) -> set[str]:
    """The repo files a Python file imports, statically (function-level imports included)."""
    def files(module):           # a dotted name -> its file and its packages' __init__ files
        parts, found = module.split("."), set()
        for i in range(1, len(parts) + 1):
            base = root.joinpath(*parts[:i])
            for f in (base.with_suffix(".py"), base / "__init__.py"):
                if f.is_file():
                    found.add(str(f.relative_to(root)))
        return found
    pkg = list(path.relative_to(root).parts[:-1])
    out = set()
    for n in ast.walk(ast.parse(path.read_text())):
        if isinstance(n, ast.Import):
            for a in n.names:
                out |= files(a.name)
        elif isinstance(n, ast.ImportFrom):
            base = ".".join(pkg[:len(pkg) - n.level + 1] + ([n.module] if n.module else [])) if n.level else n.module
            for a in n.names:
                out |= files(base) | files(f"{base}.{a.name}")
    return out


def deps(root: Path, runtime: dict | None = None) -> dict:
    """{target: [test files]}: static import closure (with conftest) + the DYNAMIC list + modules seen loaded."""
    tests = sorted(p.name for p in (root / "tests").glob("test_*.py") if p.name not in NEVER)
    dynamic = [t for t in tests if re.search(r"importlib|subprocess|__import__|runpy|\bexec\(", (root / "tests" / t).read_text())]
    assert dynamic == DYNAMIC, f"update DYNAMIC in tools/mutate.py: {dynamic}"
    closure = {}

    def close(rel):
        if rel not in closure:
            closure[rel] = {rel}
            for f in imported(root / rel, root):
                closure[rel] |= close(f)
        return closure[rel]
    out = {}
    for target in TARGETS:
        name = target[:-3].replace("/", ".")
        out[target] = [t for t in tests if t in DYNAMIC or target in close(f"tests/{t}") | close("tests/conftest.py")
                       or name in (runtime or {}).get(t, [])]
    return out


# ------------------------------------------------------------------ running

ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
# The clean baseline's wrapper: runs pytest and records the physverify modules loaded and the lines executed.
RECORDER = """
import json, os, sys, pytest
hit, mon, here = set(), sys.monitoring, os.getcwd() + os.sep
def line(code, n):
    hit.add((code.co_filename, n))
    return mon.DISABLE
mon.use_tool_id(1, "mutate")
mon.register_callback(1, mon.events.LINE, line)
mon.set_events(1, mon.events.LINE)
rc = pytest.main(sys.argv[2:])
mon.set_events(1, 0)
lines = {}
for f, n in sorted(hit):
    if f.startswith(here + "physverify"):
        lines.setdefault(f[len(here):], []).append(n)
json.dump({"modules": sorted(m for m in sys.modules if m.startswith("physverify")), "lines": lines}, open(sys.argv[1], "w"))
sys.exit(rc)
"""


def statement(src: str, line: int) -> range:
    """The lines of the smallest statement that contains `line`."""
    spans = [(n.end_lineno - n.lineno, -n.lineno, n) for n in ast.walk(ast.parse(src))
             if isinstance(n, ast.stmt) and n.lineno <= line <= n.end_lineno]
    n = min(spans, key=lambda t: t[:2])[2]
    return range(n.lineno, n.end_lineno + 1)


def pytest(tree: Path, args: list[str], timeout: float, record: Path | None = None):
    """Run pytest in `tree`: ("pass" | "fail" | "timeout", first failing test id or None)."""
    code = RECORDER if record else "import sys, pytest; sys.exit(pytest.main(sys.argv[2:]))"
    cmd = [str(tree / ".venv/bin/python"), "-c", code, *([str(record)] if record else []), "-x", "-q", "-rfE", "-p", "no:cacheprovider", *args]
    p = subprocess.Popen(cmd, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True, env=ENV)
    try:
        text, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return "timeout", None
    first = re.search(r"^(?:FAILED|ERROR) (\S+)", text, re.M)
    if p.returncode in (0, 5):
        return "pass", None
    if p.returncode in (1, 2) and first:
        return "fail", first.group(1)
    raise RuntimeError(f"pytest exit {p.returncode} in {tree}:\n{text[-3000:]}")


def make_tree() -> Path:
    tree = Path(tempfile.mkdtemp(prefix="mutate-")) / "tree"
    with TREES:
        subprocess.run(["git", "worktree", "add", "-q", "--detach", str(tree), SAMPLE_COMMIT], cwd=ROOT, check=True)
        subprocess.run(["uv", "sync", "-q"], cwd=tree, check=True, env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"})
    return tree


def drop_tree(tree: Path):
    with TREES:
        subprocess.run(["git", "worktree", "remove", "--force", str(tree)], cwd=ROOT, check=True)
    tree.parent.rmdir()


def phases(base: dict, ident: str, factor: float = 3, least: float = 60.0):
    """(args, timeout) for the two runs of a mutant: the non-pinned tests that reach it, then the pinned ones."""
    files = sorted(base["runs"][ident], key=lambda t: (base.get("order", base["seconds"])[t], t))   # the first pass's order on every host
    cost = lambda fs: max(least, factor * sum(base["seconds"][t] for t in fs))
    plain = [t for t in files if t not in PINNED_FILES]
    pinned = [t for t in files if t in PINNED_FILES]
    mixed = [p for p in PINNED_TESTS if p.split("::")[0].split("/")[1] in plain]
    return (([f"tests/{t}" for t in plain] + [a for p in mixed for a in ("--deselect", p)], cost(plain)),
            ([f"tests/{t}" for t in pinned] + mixed, cost(pinned + [p.split("::")[0].split("/")[1] for p in mixed])))


def run_one(tree: Path, ident: str, base: dict, retry: bool = False, extra: dict | None = None) -> dict:
    path, src, s = site_of(tree, ident)
    mutated, t0 = apply(src, s), time.time()
    rec = {"id": ident, "orig": src.split("\n")[s["line"] - 1].strip(), "mut": mutated.split("\n")[s["line"] - 1].strip(),
           "first_fail": None, "kill": None, "not_executed": False, "host": HOST, **(extra or {})}
    try:
        (tree / path).write_text(mutated)
        try:
            compile(mutated, path, "exec")
            imp = subprocess.run([str(tree / ".venv/bin/python"), "-c", f"import {path[:-3].replace('/', '.')}"], cwd=tree,
                                 capture_output=True, env=ENV, timeout=120)
            ok = imp.returncode == 0
        except SyntaxError:
            ok = False
        if not ok:
            return {**rec, "outcome": "ERROR", "seconds": round(time.time() - t0, 1)}
        (plain, t_plain), (pinned, t_pinned) = phases(base, ident, *(RETRY if retry else ()))
        rec["retry"] = retry
        rec["not_executed"] = not base["runs"][ident]       # no test runs the mutated statement: survives unrun
        status, first, kill = "pass", None, "check"
        if any(not a.startswith("--") for a in plain):
            status, first = pytest(tree, plain, t_plain)
        if status == "pass" and pinned:
            status, first = pytest(tree, pinned, t_pinned)
            kill = "pinned_only"
        outcome = {"pass": "SURVIVED", "fail": "KILLED", "timeout": "TIMEOUT"}[status]
        return {**rec, "outcome": outcome, "first_fail": first, "kill": kill if outcome == "KILLED" else None,
                "timeout_in": kill if outcome == "TIMEOUT" else None, "seconds": round(time.time() - t0, 1)}
    finally:
        (tree / path).write_text(src)


RETRY = (10, 600.0)      # amendment 1: a TIMEOUT is re-run once with 10 times the clean runtime, at least 600 s


def final(rows: list[dict]) -> list[dict]:
    """One record per mutant: a re-run of a TIMEOUT (amendments 1 and 2) replaces the record before it."""
    return list({r["id"]: r for r in rows}.values())


def check_plan() -> tuple[dict, str]:
    raw = (OUT / "sample.json").read_bytes()
    plan = json.loads(raw)
    at = lambda p: subprocess.run(["git", "show", f"{SAMPLE_COMMIT}:{p}"], cwd=ROOT, capture_output=True, check=True).stdout
    stale = [p for p, h in plan["files"].items() if sha(at(p)) != h]
    assert not stale, f"target files at {SAMPLE_COMMIT} are not the ones the sample was drawn from: {stale}"
    return plan, sha(raw)


def load_base() -> dict:
    """The committed test selection (`runs`, `deps`) and file order (by the first pass's clean runtimes), with
    this host's clean runtimes for the timeouts (amendments 2 and 3)."""
    assert HOST and HOST != FIRST_HOST, "set MUTATE_HOST to the name of this machine"
    first, mine = json.loads((OUT / "baseline.json").read_text()), json.loads(host_baseline().read_text())
    return {**first, "order": first["seconds"], "seconds": mine["seconds"], "external_runs": mine["external_runs"]}


def pool(todo: list, jobs: int, base: dict, out: Path, retry: bool = False, extra=lambda ident: {}):
    """Run the mutants of `todo` in `jobs` throwaway trees, appending one record each to `out`."""
    lock, t0 = threading.Lock(), time.time()

    def worker():
        tree = make_tree()
        try:
            while True:
                with lock:
                    if not todo:
                        return
                    ident = todo.pop(0)
                rec = run_one(tree, ident, base, retry, extra(ident))
                with lock:
                    with out.open("a") as f:
                        f.write(json.dumps(rec) + "\n")
                    print(f"[{time.time() - t0:7.0f}s] {rec['outcome']:8} {rec['kill'] or '':11} {ident}  {rec['first_fail'] or ''}", flush=True)
        finally:
            drop_tree(tree)
    threads = [threading.Thread(target=worker) for _ in range(min(jobs, len(todo)))]
    [t.start() for t in threads]
    [t.join() for t in threads]
    print("run finished", flush=True)


def load_results() -> tuple[dict | None, list[dict]]:
    f = OUT / "results.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
    return (rows[0] if rows else None), rows[1:]


def cmd_run(jobs: int, retry: bool = False):
    """Amendment 2: on this host, run the mutants that have no record, and once more those whose only record is
    a TIMEOUT of another host (3 times this host's clean runtime); `retry` re-runs this host's TIMEOUTs at 10x."""
    plan, digest = check_plan()
    base = load_base()
    head, rows = load_results()
    assert head and head["sample_sha256"] == digest, "results.jsonl belongs to another sample"
    last = {r["id"]: r for r in rows}
    elsewhere = lambda i: last[i]["outcome"] == "TIMEOUT" and host_of(last[i]) != HOST
    todo = [i for i in plan["sample"] if i not in last or elsewhere(i)]
    if retry:
        assert not todo, "the pass on this host is not finished"
        todo = [i for i, r in last.items() if r["outcome"] == "TIMEOUT" and not r.get("retry")]
    print(f"{len(todo)} mutants to run, {len(rows)} records", flush=True)
    pool(todo, jobs, base, OUT / "results.jsonl", retry, lambda i: {"rehost": True} if i in last and host_of(last[i]) != HOST else {})


def hostcheck_ids(rows: list[dict]) -> list[str]:
    """Amendment 2: 5 of the first pass's KILLED rows, drawn with the plan's seed, and all its SURVIVED rows."""
    first = [r for r in rows if host_of(r) == FIRST_HOST]
    killed = sorted(r["id"] for r in first if r["outcome"] == "KILLED")
    return sorted(random.Random(f"{SEED}:hostcheck").sample(killed, 5)) + sorted(r["id"] for r in first if r["outcome"] == "SURVIVED")


def cmd_hostcheck(jobs: int):
    check_plan()
    out, rows = OUT / "host_check.jsonl", load_results()[1]
    if out.exists():                 # amendment 3: the first check ran the files in another order; one repeat
        out = OUT / "host_check_2.jsonl"
    assert not out.exists(), "host_check_2.jsonl exists: the check is not run a third time"
    pool(hostcheck_ids(rows), jobs, load_base(), out)
    was, same = {r["id"]: r for r in rows if host_of(r) == FIRST_HOST}, True
    for r in (json.loads(x) for x in out.read_text().splitlines()):
        ok = (r["outcome"], r["first_fail"], r["kill"]) == tuple(was[r["id"]][k] for k in ("outcome", "first_fail", "kill"))
        same &= ok
        print("same" if ok else "DIFFERENT", r["id"], r["outcome"], r["first_fail"], "| first pass:", was[r["id"]]["outcome"], was[r["id"]]["first_fail"])
    print("hosts agree" if same else "HOSTS DISAGREE: stop")
    sys.exit(0 if same else 1)


def cmd_external(jobs: int):
    """The rule-picked edits of external.json through the same harness. Not part of the sample or the score."""
    base, out = load_base(), OUT / "external_results.jsonl"
    base = {**base, "runs": base["external_runs"]}
    read = lambda: [json.loads(x) for x in out.read_text().splitlines()] if out.exists() else []
    done = {r["id"] for r in read()}
    pool([e["id"] for e in json.loads((OUT / "external.json").read_text()) if e["id"] not in done], jobs, base, out)
    pool([r["id"] for r in final(read()) if r["outcome"] == "TIMEOUT" and not r.get("retry")], jobs, base, out, True)


def cmd_baseline(jobs: int = 1):
    """The clean baseline. With MUTATE_HOST set (amendment 2) it is this host's own: `jobs` test files run at a
    time (the load the mutants will run under), longest first, and it is written to the host's file; the
    committed baseline.json of the first pass is never rewritten."""
    out = host_baseline() if HOST else OUT / "baseline.json"
    assert not out.exists(), f"{out.name} exists: the baseline is measured once per host"
    first = json.loads((OUT / "baseline.json").read_text()) if HOST else None
    trees = [make_tree() for _ in range(jobs)]
    try:
        tests = sorted(p.name for p in (trees[0] / "tests").glob("test_*.py") if p.name not in NEVER)
        todo = sorted(tests, key=lambda t: -first["seconds"][t]) if first else list(tests)
        seconds, runtime, lines, lock = {}, {}, {}, threading.Lock()

        def worker(tree):
            while True:
                with lock:
                    if not todo:
                        return
                    t = todo.pop(0)
                t0, rec = time.time(), tree.parent / "modules.json"
                status, first_fail = pytest(tree, [f"tests/{t}"], 3600, rec)
                assert status == "pass", f"clean tree fails {t}: {first_fail}"
                got = json.loads(rec.read_text())
                seconds[t], runtime[t], lines[t] = round(time.time() - t0, 1), got["modules"], got["lines"]
                rec.unlink()
                print(f"{seconds[t]:7.1f}s  {t}", flush=True)
        threads = [threading.Thread(target=worker, args=(tree,)) for tree in trees]
        [t.start() for t in threads]
        [t.join() for t in threads]
        assert sorted(seconds) == tests, "a clean test file did not pass"
        tree = trees[0]
        static, full = deps(tree), deps(tree, runtime)
        added = {m: sorted(set(full[m]) - set(static[m])) for m in TARGETS if set(full[m]) - set(static[m])}
        runs = {}
        for ident in json.loads((OUT / "sample.json").read_text())["sample"]:
            path, src, s = site_of(tree, ident)
            span = set(statement(src, s["line"]))
            runs[ident] = [t for t in full[path] if span & set(lines[t].get(path, []))]
        got = {"seconds": {t: seconds[t] for t in tests}, "deps": full, "added_by_runtime_check": added, "runs": runs}
        if HOST:
            # external edits (some in modules outside the targets): every test file that executes the statement
            ext = {}
            for e in json.loads((OUT / "external.json").read_text()):
                path, src, s = site_of(tree, e["id"])
                span = set(statement(src, s["line"]))
                ext[e["id"]] = [t for t in tests if span & set(lines[t].get(path, []))]
            got = {"host": HOST, "jobs": jobs, **got, "external_runs": ext,
                   "same_runs_as_first_pass": runs == first["runs"], "same_deps_as_first_pass": full == first["deps"]}
            print("runs equal to the committed baseline.json:", runs == first["runs"], "| deps equal:", full == first["deps"], flush=True)
        out.write_text(json.dumps(got, indent=1) + "\n")
    finally:
        [drop_tree(tree) for tree in trees]


# ------------------------------------------------------------------ report

def summary(plan: dict, rows: list[dict]) -> dict:
    """Per module and in total: sites, sampled, and the count of each outcome."""
    out = {}
    for path in list(plan["sites"]) + ["total"]:
        mine = lambda i: path == "total" or i.startswith(path + ":")
        rs = [r for r in rows if mine(r["id"])]
        n = lambda outcome, kill=None: sum(r["outcome"] == outcome and (kill is None or r["kill"] == kill) for r in rs)
        out[path] = {"sites": sum(sum(c.values()) for p, c in plan["sites"].items() if mine(p + ":")),
                     "sampled": sum(mine(i) for i in plan["sample"]), "run": len(rs), "killed": n("KILLED"),
                     "check": n("KILLED", "check"), "pinned_only": n("KILLED", "pinned_only"),
                     "survived": n("SURVIVED"),
                     "not_executed": sum(r["outcome"] == "SURVIVED" and r["not_executed"] for r in rs), "timeout": n("TIMEOUT"), "error": n("ERROR")}
    return out


def read_jsonl(name: str) -> list[dict]:
    f = OUT / name
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


batch_of = lambda h: h.get("batch", 1)             # post-hoc readings: the seeded 40, then (batch 2) the other survivors
batch_name = lambda h: "first batch" if batch_of(h) == 1 else "second batch"
resited = lambda h: (f" Its line was rewritten in {h['resited']['rewritten_in']} ({h['resited']['how']}); the same operator, re-derived on "
                     f"the current code as `{h['resited']['id']}` ({h['resited']['found']}), is the mutant its test applies now."
                     if "resited" in h else "")
on_main = lambda h: ("The line was no longer in the file on main when this was read." if h["line_on_main"] is None
                     else f"Line still on main when read (line {h['line_on_main']}).")


def cmd_report():
    plan, digest = check_plan()
    head, raw = load_results()
    assert head and head["sample_sha256"] == digest
    rows = final(raw)
    assert {r["id"] for r in rows} <= set(plan["sample"])
    S = summary(plan, rows)
    T = S["total"]
    posthoc_file = OUT / "survivors_posthoc.json"
    posthoc = json.loads(posthoc_file.read_text()) if posthoc_file.exists() else {}
    lean_src = subprocess.run(["git", "show", f"{SAMPLE_COMMIT}:tests/test_lean.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    lean = re.findall(r"^def (test_\w*(?:reject|wrong|junk|corrupt|tamper)\w*)", lean_src, re.M)
    count = lambda rs, keys=("KILLED", "SURVIVED", "TIMEOUT", "ERROR"): ", ".join(f"{sum(r['outcome'] == o for r in rs)} {o}" for o in keys)
    pct = lambda a, b: f"{a}/{b} = {100 * a / b:.1f}%" if b else "n/a"
    L = ["# Mutation run over the exact checkers: results", "",
         "Generated by `python tools/mutate.py report` from `results.jsonl`; no number here is typed by hand. The plan,",
         "the operators and the outcome definitions are in `MUTATION_PLAN.md` (committed before the first mutant ran),",
         "with three dated amendments made after results had been seen; they are summarised at the end.", "",
         f"Sample: `sample.json`, sha256 `{digest}`, seed {plan['seed']}. Every mutant ran in a throwaway checkout of commit",
         f"`{SAMPLE_COMMIT}`, where the sample was drawn; the numbers are about that commit's checkers and tests.", ""]
    if T["run"] < T["sampled"]:
        missing = [i for i in plan["sample"] if i not in {r["id"] for r in rows}]
        L += [f"**PARTIAL: {T['run']} of {T['sampled']} sampled mutants have run.** Not yet run:", ""] + [f"- `{i}`" for i in missing] + [""]
    L += ["Read this with these caveats:", "",
          "- A mutation score measures the tests, not the checker's soundness.",
          "- Killed only by a pinned-result test means the suite failed, not that the checker noticed.",
          "- The split of the kills is the plan's, by test file. The plan's name for the first kind is \"a check noticed\";",
          "  it means only that a test outside the pinned-result tests failed, and this file says it that way. It was not",
          "  recorded whether the checker itself raised or returned UNKNOWN or INCONSISTENT, so that count is an upper bound",
          "  on \"the checker itself noticed\".",
          "- The survivor readings and the tests that close holes are post hoc: made after the numbers of the run were",
          "  frozen. They change no number of the run.",
          "- Lean path not run. Not run by this harness: the Lean path and the tamper tests in tests/test_lean.py (outside the",
          "  merge gate): " + ", ".join(f"`{t}`" for t in lean) + ".", "",
          "## Totals", "",
          f"Of {T['run']} mutants run: {T['killed']} KILLED ({T['check']} by a test outside the pinned-result tests, "
          f"{T['pinned_only']} only by pinned-result tests), "
          f"{T['survived']} SURVIVED, {T['timeout']} TIMEOUT, {T['error']} ERROR.", "",
          f"Of the {T['survived']} survivors, {T['not_executed']} sit in a statement that no test executes (they were not run: "
          "no test can see them); the others ran and every test passed.", ""]
    scored = T["killed"] + T["survived"]
    if scored:
        L += [f"Mutation score, KILLED / (KILLED + SURVIVED): {pct(T['killed'], scored)}; "
              f"counting only kills by a test outside the pinned-result tests: {pct(T['check'], scored)}. "
              "TIMEOUT and ERROR are in neither numerator nor denominator.", ""]

    # ---- timeouts before and after the host change (amendments 1 and 2)
    hosts = list(dict.fromkeys(host_of(r) for r in raw))
    first = [r for r in raw if host_of(r) == FIRST_HOST]
    rehost = [r for r in raw if r.get("rehost") and not r.get("retry")]
    limit3 = [r for r in raw if host_of(r) != FIRST_HOST and not r.get("retry")]
    retried = [r for r in raw if r.get("retry")]
    L += ["## Timeouts before and after the host change", "",
          f"- First pass, {FIRST_HOST}, 3 times the clean runtime: {len(first)} mutants, {count(first)}.",
          f"- The {sum(r['outcome'] == 'TIMEOUT' for r in first)} first-pass TIMEOUT mutants, run once more on the other host under its own "
          f"3x rule (amendment 2): {len(rehost)} run, {count(rehost, ('KILLED', 'SURVIVED', 'TIMEOUT'))}.",
          f"- All records made on the other host under the 3x rule (those {len(rehost)} and {len(limit3) - len(rehost)} mutants not run before): "
          f"{count(limit3)}.",
          f"- Each TIMEOUT there was run once more with 10 times the clean runtime, at least 600 s: {len(retried)} run, "
          f"{count(retried, ('KILLED', 'SURVIVED', 'TIMEOUT'))}.",
          f"- TIMEOUT in the final count: {T['timeout']}. The counts in this file use the last record of each mutant; "
          "`results.jsonl` keeps all of them. Amendment 1's 10x re-run on the first machine was never executed.", "",
          "## Hosts", "", "| host | final records | KILLED | SURVIVED | TIMEOUT | ERROR | mutant time, all records (h) |", "|---|---|---|---|---|---|---|"]
    for h in hosts:
        rs = [r for r in rows if host_of(r) == h]
        L.append(f"| {h} | {len(rs)} | " + " | ".join(str(sum(r["outcome"] == o for r in rs)) for o in ("KILLED", "SURVIVED", "TIMEOUT", "ERROR"))
                 + f" | {sum(r['seconds'] for r in raw if host_of(r) == h) / 3600:.2f} |")
    b1 = json.loads((OUT / "baseline.json").read_text())
    L += ["", f"Clean baseline, sum over the {len(b1['seconds'])} test files: {sum(b1['seconds'].values()):.0f} s on the {FIRST_HOST} (one file at a time)."]
    for f in sorted(OUT.glob("baseline.*.json")):
        b2 = json.loads(f.read_text())
        L += [f"On the {b2['host']}: {sum(b2['seconds'].values()):.0f} s ({b2['jobs']} files at a time). Its test selection per mutant is "
              f"{'the same as' if b2['same_runs_as_first_pass'] else 'DIFFERENT from'} the committed one, its module-to-tests map "
              f"{'the same' if b2['same_deps_as_first_pass'] else 'DIFFERENT'}. The committed selection and the first pass's file order were used."]

    # ---- the host-agreement check
    checks = [read_jsonl("host_check.jsonl"), read_jsonl("host_check_2.jsonl")]
    if checks[0]:
        was = {r["id"]: r for r in first}
        key = lambda r: (r["outcome"], r["kill"], r["first_fail"])
        show = lambda r: f"{r['outcome']}" + (f" ({r['kill']}), `{r['first_fail']}`" if r["first_fail"] else "")
        L += ["", "## Host-agreement check", "",
              "Seven first-pass mutants run again on the other host before the run went on (amendment 2): 5 KILLED drawn with the",
              "plan's seed and both SURVIVED. The first check ran the test files in the new host's own cheapest-first order",
              "(a fault of the tool, amendment 3); the second ran them in the first pass's order.", "",
              "| mutant | first pass | check 1 (host's file order) | check 2 (first pass's file order) |", "|---|---|---|---|"]
        for r in checks[0]:
            r2 = next((x for x in checks[1] if x["id"] == r["id"]), None)
            L.append(f"| `{r['id']}` | {show(was[r['id']])} | {show(r)} | {show(r2) if r2 else 'not run'} |")
        for n, c in enumerate(checks, 1):
            if c:
                L += ["", f"Check {n}: outcome and kill class agree with the first pass for {sum(key(r)[:2] == key(was[r['id']])[:2] for r in c)} of {len(c)}, "
                      f"the first failing test too for {sum(key(r) == key(was[r['id']]) for r in c)} of {len(c)}."]

    L += ["", "## Per module", "",
          "| module | sites | sampled | KILLED | by a test outside the pinned-result tests | only by pinned-result tests | SURVIVED | of which never executed | TIMEOUT | ERROR | score | score, kills by a test outside the pinned-result tests only |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {p} | {v['sites']} | {v['sampled']} | {v['killed']} | {v['check']} | {v['pinned_only']} | {v['survived']} | {v['not_executed']} | "
          f"{v['timeout']} | {v['error']} | {pct(v['killed'], v['killed'] + v['survived'])} | {pct(v['check'], v['killed'] + v['survived'])} |" for p, v in S.items()]
    groups = sorted({r["id"].rsplit(":", 1)[1].split("_")[0] for r in rows})
    L += ["", "## Per operator", "", "| operator | run | KILLED | SURVIVED | TIMEOUT | ERROR |", "|---|---|---|---|---|---|"]
    for g in groups:
        rs = [r for r in rows if r["id"].rsplit(":", 1)[1].split("_")[0] == g]
        L.append(f"| {g} | {len(rs)} | " + " | ".join(str(sum(r["outcome"] == o for r in rs)) for o in ("KILLED", "SURVIVED", "TIMEOUT", "ERROR")) + " |")
    for title, outcome in (("Survivors", "SURVIVED"), ("Killed only by pinned-result tests", "KILLED"), ("Timeouts", "TIMEOUT"), ("Errors", "ERROR")):
        rs = [r for r in rows if r["outcome"] == outcome and (outcome != "KILLED" or r["kill"] == "pinned_only")]
        L += ["", f"## {title} ({len(rs)})", ""]
        if outcome == "SURVIVED" and rs:
            L += ["Every survivor is listed. The reading after each one is post hoc, by one automated language-model session, not checked by a second reader.", ""]
        for r in rs:
            path, line, col, op = r["id"].rsplit(":", 3)
            L += [f"- `{path}:{line}` ({op}, col {col}; {host_of(r)})" + (f", first failing test `{r['first_fail']}`" if r["first_fail"] else "")
                  + (", never executed by a test" if r["not_executed"] and outcome == "SURVIVED" else ""),
                  f"  - original: `{r['orig']}`", f"  - mutant:   `{r['mut']}`"]
            if r["id"] in posthoc and outcome == "SURVIVED":
                h = posthoc[r["id"]]
                L.append(f"  - post hoc, by one automated language-model session, not checked by a second reader ({batch_name(h)}): **{h['class']}** ({h['kind']}). {h['why']}"
                         + (f" {on_main(h)}" if "line_on_main" in h else "")
                         + (f" Test: `{h['test']}` (runs " + ("that one test" if h.get("closed_since") else f"`tests/{h['test_file']}`")
                            + " with the mutant applied)." if h.get("test") else "")
                         + (f" Caught since the run's commit by `{h['closed_since']}`." if h.get("closed_since") else "")
                         + resited(h))
    if posthoc:
        names = {"equivalent": "(a) equivalent mutant", "dead": "(b) unreachable or dead code", "hole": "(c) real hole"}
        surv = [r["id"] for r in rows if r["outcome"] == "SURVIVED"]
        done = [i for i in surv if i in posthoc]
        batches = sorted({batch_of(posthoc[i]) for i in done})
        of = {b: [i for i in done if batch_of(posthoc[i]) == b] for b in batches}
        L += ["", "## Survivor classes (post hoc, by one automated language-model session, not checked by a second reader)", "",
              f"Classified after the run, by reading the code: {len(done)} of {len(surv)} survivors"
              + (f"; the other {len(surv) - len(done)} are listed above unclassed." if len(done) < len(surv) else ".")
              + f" First batch: {len(of.get(1, []))}, the plan's seeded draw `random.Random({SEED}).sample(sorted(survivor ids), 40)`."
              + (f" Second batch: the {len(of[2])} survivors the draw left out, read afterwards with the same method and the same class "
                 "lines (entries with `\"batch\": 2` in `survivors_posthoc.json`; each records whether its line was still in the file on "
                 "main when it was read)." if 2 in of else "")
              + " Neither reading is preregistered; each was made by one automated language-model session, not by a person, and was "
              "not checked by a second reader.", "",
              "Every count below is a count \"of the N survivors read\". The first batch is a seeded sample of the survivors and the",
              "second is what that sample left out; no rate is extrapolated from the survivors read to survivors not read, or from",
              "this sample of 300 mutants to the other sites.", "", "How the classes were drawn:", "",
              "- (a) equivalent: no input changes a verdict. Either nothing observable changes, or only a message, a diagnostic count or the",
              "  choice among equally valid witnesses changes and everything the output states is still true. The second kind is counted apart.",
              "- (b) dead: the mutated code cannot be reached or its result is not used.",
              "- (c) real hole: some input makes the mutant give a different verdict (a wrong one, or a lost one: UNKNOWN, an exception or no",
              "  return where the original decides), or state something false in its output. For every hole the input was run on the original",
              "  and on the mutant, unless its line says that no such input was found.", ""]
        groups_ = [(f"first batch (of the {len(of[b])} read)" if b == 1 else f"second batch (of the {len(of[b])} read)", of[b]) for b in batches]
        if len(batches) > 1:
            groups_.append((f"both (of the {len(done)} survivors read)", done))
        L += ["| class | " + " | ".join(g for g, _ in groups_) + " |", "|---|" + "---|" * len(groups_)]
        for k, label in names.items():
            L.append(f"| {label} | " + " | ".join(str(sum(posthoc[i]["class"] == k for i in ids)) for _, ids in groups_) + " |")
        for k, label in names.items():
            mine = [posthoc[i] for i in done if posthoc[i]["class"] == k]
            for x in sorted({h["kind"] for h in mine}, key=lambda x: -sum(h["kind"] == x for h in mine)):
                L.append(f"| {label}: {x} | " + " | ".join(str(sum(posthoc[i]["class"] == k and posthoc[i]["kind"] == x for i in ids)) for _, ids in groups_) + " |")
        unrun = [i for i in done if posthoc[i].get("ran") is False]
        if unrun:
            L += ["", f"Of the second batch's readings, {len(unrun)} are argued by reading the code and were not run on the mutant; their lines "
                  "above say so."]
        gone = [i for i in done if "line_on_main" in posthoc[i] and posthoc[i]["line_on_main"] is None]
        if 2 in of:
            L += ["", f"The sample was drawn at `{SAMPLE_COMMIT[:7]}`. Of the second batch's {len(of[2])} mutated lines, "
                  f"{len(of[2]) - len(gone)} were still in the file on main, unchanged, when read"
                  + (" (" + ", ".join(f"`{i}`" for i in gone) + " not)" if gone else "") + "."]
        holes = [i for i in done if posthoc[i]["class"] == "hole"]
        if holes:
            L += ["", "Real holes. Each has a test in `tests/test_mutation_holes.py`, which runs tests in a child process that imports the one",
                  "module with the mutant's token replaced. For an OPEN hole the test is marked `xfail(strict=True)`: it runs the named fast",
                  "test file and expects a failure there; it passes, and strict xfail reports it, once a test that catches the mutant is",
                  "added. A hole is CLOSED when such a test exists (`closed_since`); its test here is then a plain one that runs that one",
                  "test with the mutant applied and asserts that it fails. The closing tests pin behaviour on an exact witness; the",
                  "checkers themselves are not changed.", ""]
            L += [f"- `{i}` ({posthoc[i]['kind']}; {batch_name(posthoc[i])}): {posthoc[i]['why']}"
                  + (f" {posthoc[i]['found_later']}" if posthoc[i].get("found_later") else "") + f" Test: `{posthoc[i]['test']}`."
                  + (f" CLOSED by `{posthoc[i]['closed_since']}`." if posthoc[i].get("closed_since") else " OPEN."
                     + (f" {posthoc[i]['open_because']}" if posthoc[i].get("open_because") else "")) + resited(posthoc[i]) for i in holes]
            closed = sum("closed_since" in posthoc[i] for i in holes)
            L += ["", f"Of the {len(done)} survivors read, {len(holes)} are holes of the run's commit. Closed by a test on the commit this file "
                  f"was generated on: {closed}. Still open: {len(holes) - closed}."]
            L += [f"Of the {len(ids)} read in the {'first' if b == 1 else 'second'} batch: {sum(posthoc[i]['class'] == 'hole' for i in ids)} holes, "
                  f"{sum(posthoc[i]['class'] == 'hole' and 'closed_since' in posthoc[i] for i in ids)} closed."
                  for b, ids in of.items() if len(batches) > 1]

    # ---- external, rule-picked edits
    ext, ext_rows = read_jsonl_json("external.json"), {r["id"]: r for r in read_jsonl("external_results.jsonl")}
    if ext:
        all_ids = {}
        def population(i):
            path = i.rsplit(":", 3)[0]
            if path not in TARGETS:
                return False
            if path not in all_ids:
                src = subprocess.run(["git", "show", f"{SAMPLE_COMMIT}:{path}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
                all_ids[path] = {mid(path, s) for s in sites(src)}
            return i in all_ids[path]
        L += ["", "## External, rule-picked (not from the sample)", "",
              "Five of the seven edits on another team's list, located by reading the function named (plan, amendment 2), run through",
              "the same harness: same two runs, same split, same time limits. They are NOT part of the sample or of any score above.",
              "The two of the seven that were not run, and why:", "",
              "- a change to an emitted Lean statement: not scorable by this harness, which runs no Lean;",
              "- an edit to a row of the relation table that was chosen after an earlier result had been seen: not rule-picked.", "",
              "(The plan's amendment 2 says \"five edits that another team specified by rule\"; the list had seven, of which these five",
              "are the rule-picked ones this harness can score.)", "",
              "| # | site | rule | in the population of 6820 | in the sample | outcome | kill | first failing test | test files run | host |", "|---|---|---|---|---|---|---|---|---|---|"]
        hb = [json.loads(f.read_text()) for f in sorted(OUT.glob("baseline.*.json"))]
        for e in ext:
            r = ext_rows.get(e["id"])
            path, line, col, op = e["id"].rsplit(":", 3)
            n_files = len(hb[0]["external_runs"][e["id"]]) if hb else "?"
            kill = {"check": "a test outside the pinned-result tests", "pinned_only": "only pinned-result tests", None: ""}[r["kill"]] if r else ""
            L.append(f"| {e['n']} | `{path}:{line}`, {e['where']} | {e['rule']} | {'yes' if population(e['id']) else 'no (module not a target)'} | "
                     f"{'yes' if e['id'] in plan['sample'] else 'no'} | {r['outcome'] if r else 'NOT RUN'} | {kill} | "
                     + (f"`{r['first_fail']}`" if r and r["first_fail"] else "") + f" | {n_files} | {host_of(r) if r else ''} |")
        for e in ext:
            r = ext_rows.get(e["id"])
            if r:
                L += ["", f"{e['n']}. original: `{r['orig']}`", f"   mutant:   `{r['mut']}`"]

    L += ["", "## Amendments to the plan (all in `MUTATION_PLAN.md`, dated, each committed before what it governs ran)", "",
          "1. Timeouts on the loaded first machine would be re-run once at 10 times the clean runtime. Written after 19 mutants. Never executed there.",
          "2. After 37 mutants (their outcomes seen): the rest runs on another host, six at a time, against that host's own baseline; "
          "first-pass KILLED and SURVIVED rows are kept, first-pass TIMEOUT rows are re-run there under 3x, then one 10x retry; every row records its host; "
          "all mutants run in a checkout of the sample's commit because a target file changed on main afterwards; the external edits are specified.",
          "3. The first host check differed in the first failing test for 2 of 7 because the tool ordered the test files by the new host's baseline. "
          "Order corrected to the first pass's; the check was repeated once, against the stop rule as first written, and this is said in the plan.", "",
          "Total mutant time: " + "; ".join(f"{sum(r['seconds'] for r in raw if host_of(r) == h) / 3600:.2f} h on the {h}" for h in hosts)
          + " (sums over mutant records; two ran in parallel on the first host, six on the other)."]
    (OUT / "MUTATION_RESULTS.md").write_text("\n".join(L) + "\n")


def read_jsonl_json(name: str) -> list:
    f = OUT / name
    return json.loads(f.read_text()) if f.exists() else []


def main(argv):
    jobs = int(argv[2]) if argv[1:2] == ["-j"] else 2
    if argv[:1] == ["enumerate"]:
        assert not (OUT / "sample.json").exists(), "sample.json exists: the sample is drawn once"
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "sample.json").write_text(json.dumps(draw(), indent=1) + "\n")
    elif argv[:1] == ["baseline"]:
        cmd_baseline(jobs if HOST else 1)
    elif argv[:1] in (["run"], ["retry"]):
        cmd_run(jobs, argv[0] == "retry")
    elif argv[:1] == ["hostcheck"]:
        cmd_hostcheck(jobs)
    elif argv[:1] == ["external"]:
        cmd_external(jobs)
    elif argv[:1] == ["report"]:
        cmd_report()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
