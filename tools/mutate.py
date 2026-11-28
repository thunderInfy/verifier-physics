"""A small mutation harness over the exact checkers (standard library only).

Usage (from the repo root):
  python tools/mutate.py enumerate      # count every mutation site, draw the seeded sample -> sample.json
  python tools/mutate.py baseline       # clean per-test-file runtimes and the module -> test files map
  python tools/mutate.py run [-j 2]     # run the sampled mutants (resumable; appends to results.jsonl)
  python tools/mutate.py retry [-j 2]   # amendment 1: re-run each TIMEOUT once with the longer limit
  python tools/mutate.py report         # write MUTATION_RESULTS.md from results.jsonl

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
    subprocess.run(["git", "worktree", "add", "-q", "--detach", str(tree), "HEAD"], cwd=ROOT, check=True)
    subprocess.run(["uv", "sync", "-q"], cwd=tree, check=True, env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"})
    return tree


def drop_tree(tree: Path):
    subprocess.run(["git", "worktree", "remove", "--force", str(tree)], cwd=ROOT, check=True)
    tree.parent.rmdir()


def phases(base: dict, ident: str, factor: float = 3, least: float = 60.0):
    """(args, timeout) for the two runs of a mutant: the non-pinned tests that reach it, then the pinned ones."""
    files = sorted(base["runs"][ident], key=lambda t: (base["seconds"][t], t))
    cost = lambda fs: max(least, factor * sum(base["seconds"][t] for t in fs))
    plain = [t for t in files if t not in PINNED_FILES]
    pinned = [t for t in files if t in PINNED_FILES]
    mixed = [p for p in PINNED_TESTS if p.split("::")[0].split("/")[1] in plain]
    return (([f"tests/{t}" for t in plain] + [a for p in mixed for a in ("--deselect", p)], cost(plain)),
            ([f"tests/{t}" for t in pinned] + mixed, cost(pinned + [p.split("::")[0].split("/")[1] for p in mixed])))


def run_one(tree: Path, ident: str, base: dict, retry: bool = False) -> dict:
    path, src, s = site_of(tree, ident)
    mutated, t0 = apply(src, s), time.time()
    rec = {"id": ident, "orig": src.split("\n")[s["line"] - 1].strip(), "mut": mutated.split("\n")[s["line"] - 1].strip(),
           "first_fail": None, "kill": None, "not_executed": False}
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
    """One record per mutant: the re-run of a TIMEOUT (amendment 1) replaces its first record."""
    return list({r["id"]: r for r in rows}.values())


def check_plan() -> tuple[dict, str]:
    raw = (OUT / "sample.json").read_bytes()
    plan = json.loads(raw)
    stale = [p for p, h in plan["files"].items() if sha((ROOT / p).read_text()) != h]
    assert not stale, f"target files changed since the sample was drawn: {stale}"
    return plan, sha(raw)


def load_results() -> tuple[dict | None, list[dict]]:
    f = OUT / "results.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
    return (rows[0] if rows else None), rows[1:]


def cmd_run(jobs: int, retry: bool = False):
    plan, digest = check_plan()
    base = json.loads((OUT / "baseline.json").read_text())
    head, rows = load_results()
    if head is None:
        (OUT / "results.jsonl").write_text(json.dumps({"sample_sha256": digest}) + "\n")
    else:
        assert head["sample_sha256"] == digest, "results.jsonl belongs to another sample"
    todo = [i for i in plan["sample"] if i not in {r["id"] for r in rows}]
    if retry:
        assert not todo, "the first pass is not finished"
        todo = [r["id"] for r in final(rows) if r["outcome"] == "TIMEOUT" and not r.get("retry")]
    lock, t0 = threading.Lock(), time.time()
    print(f"{len(todo)} mutants to run, {len(rows)} done", flush=True)

    def worker():
        tree = make_tree()
        try:
            while True:
                with lock:
                    if not todo:
                        return
                    ident = todo.pop(0)
                rec = run_one(tree, ident, base, retry)
                with lock:
                    with (OUT / "results.jsonl").open("a") as f:
                        f.write(json.dumps(rec) + "\n")
                    print(f"[{time.time() - t0:7.0f}s] {rec['outcome']:8} {rec['kill'] or '':11} {ident}  {rec['first_fail'] or ''}", flush=True)
        finally:
            drop_tree(tree)
    threads = [threading.Thread(target=worker) for _ in range(jobs)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    print("run finished", flush=True)


def cmd_baseline():
    tree = make_tree()
    try:
        tests = sorted(p.name for p in (tree / "tests").glob("test_*.py") if p.name not in NEVER)
        seconds, runtime, lines = {}, {}, {}
        for t in tests:
            t0, rec = time.time(), tree.parent / "modules.json"
            status, first = pytest(tree, [f"tests/{t}"], 3600, rec)
            assert status == "pass", f"clean tree fails {t}: {first}"
            got = json.loads(rec.read_text())
            seconds[t], runtime[t], lines[t] = round(time.time() - t0, 1), got["modules"], got["lines"]
            rec.unlink()
            print(f"{seconds[t]:7.1f}s  {t}", flush=True)
        static, full = deps(tree), deps(tree, runtime)
        added = {m: sorted(set(full[m]) - set(static[m])) for m in TARGETS if set(full[m]) - set(static[m])}
        runs = {}
        for ident in json.loads((OUT / "sample.json").read_text())["sample"]:
            path, src, s = site_of(tree, ident)
            span = set(statement(src, s["line"]))
            runs[ident] = [t for t in full[path] if span & set(lines[t].get(path, []))]
        (OUT / "baseline.json").write_text(json.dumps({"seconds": seconds, "deps": full, "added_by_runtime_check": added,
                                                       "runs": runs}, indent=1) + "\n")
    finally:
        drop_tree(tree)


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


def cmd_report():
    plan, digest = check_plan()
    head, rows = load_results()
    assert head and head["sample_sha256"] == digest
    first_timeouts = sum(r["outcome"] == "TIMEOUT" and not r.get("retry") for r in rows)
    retried = [r for r in rows if r.get("retry")]
    rows = final(rows)
    assert {r["id"] for r in rows} <= set(plan["sample"])
    S = summary(plan, rows)
    T = S["total"]
    posthoc_file = OUT / "survivors_posthoc.json"
    posthoc = json.loads(posthoc_file.read_text()) if posthoc_file.exists() else {}
    lean = re.findall(r"^def (test_\w*(?:reject|wrong|junk|corrupt|tamper)\w*)", (ROOT / "tests/test_lean.py").read_text(), re.M)
    L = ["# Mutation run over the exact checkers: results", "",
         "Generated by `python tools/mutate.py report` from `results.jsonl`; no number here is typed by hand. The plan,",
         "the operators and the outcome definitions are in `MUTATION_PLAN.md` (committed before the first mutant ran).", "",
         f"Sample: `sample.json`, sha256 `{digest}`, seed {plan['seed']}.", ""]
    if T["run"] < T["sampled"]:
        missing = [i for i in plan["sample"] if i not in {r["id"] for r in rows}]
        L += [f"**PARTIAL: {T['run']} of {T['sampled']} sampled mutants have run.** Not yet run:", ""] + [f"- `{i}`" for i in missing] + [""]
    L += ["Read this with three caveats:", "",
          "- A mutation score measures the tests, not the checker's soundness.",
          "- Killed only by a pinned-result test means the suite failed, not that the checker noticed.",
          "- Not run by this harness: the Lean path and the tamper tests in tests/test_lean.py (outside the merge gate):",
          "  " + ", ".join(f"`{t}`" for t in lean) + ".", "",
          "## Totals", "",
          f"Of {T['run']} mutants run: {T['killed']} KILLED ({T['check']} a check noticed, {T['pinned_only']} only pinned-result tests), "
          f"{T['survived']} SURVIVED, {T['timeout']} TIMEOUT, {T['error']} ERROR.", "",
          f"Of the {T['survived']} survivors, {T['not_executed']} sit in a statement that no test executes (they were not run: "
          "no test can see them); the others ran and every test passed.", "",
          f"In the first pass {first_timeouts} mutants hit the preregistered limit (3 times the clean runtime). Under amendment 1 of the "
          f"plan (committed before any re-run) each was re-run once with 10 times the clean runtime; {len(retried)} re-runs are "
          "recorded: " + ", ".join(f"{sum(r['outcome'] == o for r in retried)} {o}" for o in ("KILLED", "SURVIVED", "TIMEOUT"))
          + ". The counts here use the re-run where there is one; `results.jsonl` keeps both records.", ""]
    scored = T["killed"] + T["survived"]
    if scored:
        L += [f"Mutation score, KILLED / (KILLED + SURVIVED): {T['killed']}/{scored} = {100 * T['killed'] / scored:.1f}%; "
              f"counting only kills a check noticed: {T['check']}/{scored} = {100 * T['check'] / scored:.1f}%. "
              "TIMEOUT and ERROR are in neither numerator nor denominator.", ""]
    L += ["## Per module", "",
          "| module | sites | sampled | KILLED | a check noticed | only pinned-result tests | SURVIVED | of which never executed | TIMEOUT | ERROR |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {p} | {v['sites']} | {v['sampled']} | {v['killed']} | {v['check']} | {v['pinned_only']} | {v['survived']} | {v['not_executed']} | "
          f"{v['timeout']} | {v['error']} |" for p, v in S.items()]
    groups = sorted({r["id"].rsplit(":", 1)[1].split("_")[0] for r in rows})
    L += ["", "## Per operator", "", "| operator | run | KILLED | SURVIVED | TIMEOUT | ERROR |", "|---|---|---|---|---|---|"]
    for g in groups:
        rs = [r for r in rows if r["id"].rsplit(":", 1)[1].split("_")[0] == g]
        L.append(f"| {g} | {len(rs)} | " + " | ".join(str(sum(r["outcome"] == o for r in rs)) for o in ("KILLED", "SURVIVED", "TIMEOUT", "ERROR")) + " |")
    for title, outcome in (("Survivors", "SURVIVED"), ("Killed only by pinned-result tests", "KILLED"), ("Timeouts", "TIMEOUT"), ("Errors", "ERROR")):
        rs = [r for r in rows if r["outcome"] == outcome and (outcome != "KILLED" or r["kill"] == "pinned_only")]
        L += ["", f"## {title} ({len(rs)})", ""]
        for r in rs:
            path, line, col, op = r["id"].rsplit(":", 3)
            L += [f"- `{path}:{line}` ({op}, col {col})" + (f", first failing test `{r['first_fail']}`" if r["first_fail"] else "")
                  + (", never executed by a test" if r["not_executed"] and outcome == "SURVIVED" else ""),
                  f"  - original: `{r['orig']}`", f"  - mutant:   `{r['mut']}`"]
            if r["id"] in posthoc and outcome == "SURVIVED":
                h = posthoc[r["id"]]
                L.append(f"  - post-hoc, by hand: **{h['class']}**. {h['why']}" + (f" Test: `{h['test']}`." if h.get("test") else ""))
    if posthoc:
        names = {"equivalent": "(a) equivalent mutant", "dead": "(b) unreachable or dead code", "hole": "(c) real hole"}
        surv = [r["id"] for r in rows if r["outcome"] == "SURVIVED"]
        L += ["", "## Survivor classes (post-hoc, by hand)", "",
              f"Classified after the run, by reading the code: {sum(i in posthoc for i in surv)} of {len(surv)} survivors. "
              "This classification is not preregistered and is one reader's judgement.", ""]
        L += [f"- {label}: {sum(posthoc[i]['class'] == k for i in surv if i in posthoc)}" for k, label in names.items()]
    L += ["", f"Total mutant time: {sum(r['seconds'] for r in rows) / 3600:.1f} h (sum over mutants; two ran in parallel)."]
    (OUT / "MUTATION_RESULTS.md").write_text("\n".join(L) + "\n")


def main(argv):
    if argv[:1] == ["enumerate"]:
        assert not (OUT / "sample.json").exists(), "sample.json exists: the sample is drawn once"
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "sample.json").write_text(json.dumps(draw(), indent=1) + "\n")
    elif argv[:1] == ["baseline"]:
        cmd_baseline()
    elif argv[:1] in (["run"], ["retry"]):
        cmd_run(int(argv[2]) if argv[1:2] == ["-j"] else 2, argv[0] == "retry")
    elif argv[:1] == ["report"]:
        cmd_report()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
