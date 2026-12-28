#!/usr/bin/env python3
"""Compile the Lean files that this paper cites and print the axioms of every theorem listed in lean_files.json.

    uv run python papers/exact-step-limits/check_lean.py --group GROUP [--packages DIR]     (or --all)
    python3 papers/exact-step-limits/check_lean.py --matrix             the groups, as JSON for the workflow
    python3 papers/exact-step-limits/check_lean.py --covers '["..."]'   fail unless these groups are the whole list

Needs `lake exe cache get` in lean/ first, or --packages with the packages folder of a checkout that has the same
lake-manifest.json. It writes nothing into the repository.

Every module is compiled in this run into a new temporary folder: the listed files and everything of ours that they
import, generated modules included. The module texts and their order come from the check script beside the Lean files.
LEAN_PATH holds only that folder and the packages, so no compiled file of ours from an earlier run can be used. Then,
for each listed file, Lean is asked in a separate small module for `#print axioms` of each full name and for the module
and the kind (theorem or not) of each declaration. Only that output counts.

Exit 0 only if every compile succeeds, every listed name is reported exactly once, from the module of the file that the
list gives, and its axioms are among propext, Classical.choice and Quot.sound.

This is our own script. A green run on another machine says that a clean checkout compiles there. It is not an
independent reproduction. The scripts beside the Lean files check more (altered statements that must fail, comparisons
with the Python code); that is not repeated here.

A green run checks that each named theorem compiles and uses only the standard axioms. It does NOT check that the
theorem's statement is what the paper says: a theorem weakened under the same name would stay green. Comparing the
statements with the paper is still done by reading.
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEAN = ROOT / "lean"
LIST = HERE / "lean_files.json"
RESEARCH = ROOT / "research"
NEXT = RESEARCH / "next-paper"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
AXIOMS = re.compile(r"'([^'\n]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)")
DECLARED = re.compile(r"DECLARED (\S+) IN (\S+) AS (theorem|other)")


class Failure(Exception):
    pass


# --- the texts of the modules, in the order in which they are compiled ------------------------------------------------

@contextlib.contextmanager
def loaded(script: Path):
    """The names of one of our check scripts. The scripts share file names (check.py), so what they import is forgotten.
    A script may raise the recursion limit (roe-lean loads a program that sets 20000); the old limit is put back."""
    path, modules, limit = list(sys.path), dict(sys.modules), sys.getrecursionlimit()
    sys.path.insert(0, str(script.parent))
    try:
        yield runpy.run_path(str(script))
    finally:
        sys.path[:] = path
        sys.setrecursionlimit(limit)
        for name in set(sys.modules) - set(modules):
            if str(RESEARCH) in str(getattr(sys.modules[name], "__file__", None)):
                del sys.modules[name]


def burgers_jump() -> dict[str, str]:
    folder = RESEARCH / "milestone-burgers"
    names = []
    for script in ("check_jump_time.py", "check_entropy_solution.py"):
        with loaded(folder / script) as s:
            names += [n for n in s["SOURCES"] if n not in names]
    return {n.removesuffix(".lean"): (folder / n).read_text() for n in names}


def burgers_spec() -> dict[str, str]:
    with loaded(RESEARCH / "milestone-burgers/check_godunov.py") as s:
        return {"GodunovSpec": s["source"]((ROOT / "specs/burgers.json").read_bytes()).decode()}


def second_order() -> dict[str, str]:
    folder, tool = RESEARCH / "milestone-order2/exact-limit-lean", RESEARCH / "milestone-order2/limit-tool"
    with loaded(folder / "check.py") as s:
        texts = {m.replace("/", "."): p.read_text() for m, p in s["SOURCES"].items()}
    for m in ("SSP", "BurgersRange"):
        texts[f"PhysVerify.{m}"] = (LEAN / f"PhysVerify/{m}.lean").read_text()
    for p in (tool / "LimitCert.lean", *sorted((tool / "examples").glob("*.lean"))):
        texts[p.stem] = p.read_text()
    return texts


def muscl_hancock() -> dict[str, str]:
    return {m: (RESEARCH / f"muscl-hancock/lean/{m}.lean").read_text() for m in ("RusanovLimit", "GodunovLimit")}


def one_step(folder: str):
    def texts() -> dict[str, str]:
        with loaded(NEXT / folder / "check.py") as s:
            return {m: s["text_of"](m) for m in s["SOURCES"]}
    return texts


def roe_lower() -> dict[str, str]:
    with loaded(NEXT / "roe-lean/check.py") as s:
        return s["modules"]()


def spec_to_bound() -> dict[str, str]:
    with loaded(ROOT / "tools/sharp_bound.py") as s:
        return s["modules"]()


def pipeline() -> dict[str, str]:
    with loaded(RESEARCH / "numspec-semantics/pipeline/check.py") as s:
        # The cited theorems hold for every input; the script writes one into the text, so take its own small one.
        return {"Pipeline": s["source"](s["PAPER"].read_bytes(), False)}


CHAINS = {
    "burgers-jump": burgers_jump, "burgers-spec": burgers_spec, "second-order": second_order,
    "muscl-hancock": muscl_hancock, "roe-lower": roe_lower, "roe-limit": one_step("roe-limit-lean"),
    "roe-run": one_step("roe-run-lean"), "hll-run": one_step("hll-run-lean"), "hh1-run": one_step("hh1-run-lean"),
    "hh2-run": one_step("hh2-run-lean"), "spec-to-bound": spec_to_bound, "pipeline": pipeline,
}


# --- the list ---------------------------------------------------------------------------------------------------------

def names_of(entry: dict) -> list[str]:
    return entry["theorems"] + entry.get("definitions", [])


def read_list(path: Path = LIST) -> list[dict]:
    """The listed files. An empty list, a file without theorems or definitions, or a missing file fails."""
    entries = json.loads(path.read_text())["files"]
    if not entries:
        raise Failure("the list of Lean files is empty")
    seen = set()
    for e in entries:
        if not names_of(e):
            raise Failure(f"{e['file']}: no theorem listed")
        if not (ROOT / e["file"]).is_file():
            raise Failure(f"{e['file']}: no such file")
        if e["chain"] not in CHAINS:
            raise Failure(f"{e['file']}: unknown chain {e['chain']}")
        if e["file"] in seen or len(set(names_of(e))) != len(names_of(e)):
            raise Failure(f"{e['file']}: listed twice, or a name listed twice")
        seen.add(e["file"])
    return entries


def groups(entries: list[dict]) -> list[str]:
    return list(dict.fromkeys(e["group"] for e in entries))


def select(entries: list[dict], group: str) -> list[dict]:
    chosen = [e for e in entries if e["group"] == group]
    if not chosen:
        raise Failure(f"unknown or empty group {group!r}; the groups are {groups(entries)}")
    return chosen


def covers(entries: list[dict], given: list[str]) -> None:
    files = [e["file"] for g in given for e in select(entries, g)]
    if sorted(files) != sorted(e["file"] for e in entries):
        raise Failure(f"the groups {given} are not the whole list, each file once")


# --- Lean -------------------------------------------------------------------------------------------------------------

def parse(output: str, module: str, theorems: list[str], definitions: list[str] = ()) -> dict[str, list[str]]:
    """The axioms of each name in Lean's output. Fails unless every name is there once, with allowed axioms only."""
    wanted = [*theorems, *definitions]
    if not wanted:
        raise Failure(f"{module}: nothing to check")
    axioms, declared = AXIOMS.findall(output), DECLARED.findall(output)
    for name in wanted:
        found = [a for n, a in axioms if n == name]
        if len(found) != 1:
            raise Failure(f"{name}: {len(found)} axiom lines in Lean's output, expected 1")
        used = {a.strip() for a in found[0].split(",") if a.strip()}
        if not used <= ALLOWED:
            raise Failure(f"{name}: axioms not allowed: {sorted(used - ALLOWED)}")
        kind = "theorem" if name in theorems else "other"
        if [(m, k) for n, m, k in declared if n == name] != [(module, kind)]:
            raise Failure(f"{name}: not declared once in {module} as {kind}")
    return {name: [a.strip() for n, found in axioms if n == name for a in found.split(",") if a.strip()]
            for name in wanted}


def question(module: str, names: list[str]) -> str:
    quoted = ", ".join(f"`{n}" for n in names)
    return "\n".join([
        f"import {module}", "import Lean.Elab.Command", "open Lean Elab Command in", "run_cmd do",
        "  let env ← getEnv", f"  for n in [{quoted}] do",
        '    let some i := env.getModuleIdxFor? n | throwError "{n}: not found in an imported module"',
        "    let some c := env.find? n | throwError \"{n}: not found\"",
        '    let kind := if c matches .thmInfo _ then "theorem" else "other"',
        '    logInfo m!"DECLARED {n} IN {env.header.moduleNames[i.toNat]!} AS {kind}"',
        *(f"#print axioms {n}" for n in names), ""])


def lean(folder: Path, packages: Path, module: str, text: str) -> tuple[int, str, float, float]:
    """Compile one module; (exit code, output, seconds, peak memory in GB)."""
    source = folder / (module.replace(".", "/") + ".lean")
    source.parent.mkdir(parents=True, exist_ok=True)
    olean = source.with_suffix(".olean")
    if source.exists() or olean.exists():
        raise Failure(f"{module}: compiled already in this run")
    source.write_text(text)
    paths = [folder, *sorted(packages.glob("*/.lake/build/lib/lean"))]
    env = os.environ | {"LEAN_PATH": os.pathsep.join(map(str, paths))}
    log = source.with_suffix(".log")
    start = time.monotonic()
    with log.open("wb") as out:
        p = subprocess.Popen(["lean", "-j1", f"--root={folder}", "-o", str(olean), str(source)], cwd=LEAN, env=env,
                             stdout=out, stderr=subprocess.STDOUT)
        _, status, used = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(status)
    code = p.returncode
    if code == 0 and not olean.is_file():
        raise Failure(f"{module}: Lean exited 0 and wrote no compiled file")
    return code, log.read_text(errors="replace"), time.monotonic() - start, used.ru_maxrss / 1e6


def run_chain(chain: str, entries: list[dict], packages: Path, after=None) -> list[tuple[str, str, str, float]]:
    """One row for each listed name. after(folder) is called while the compiled files still exist (replay/replay.py)."""
    texts, rows, seconds = CHAINS[chain](), [], {}
    print(f"\n== {chain}: {len(texts)} modules", flush=True)
    for e in entries:
        if e["module"] not in texts:
            raise Failure(f"{e['file']}: no module {e['module']} in {chain}")
    files = {e["module"]: e["file"] for e in entries}
    with tempfile.TemporaryDirectory(prefix="check-lean-") as tmp:
        for module, text in texts.items():
            code, out, spent, gb = lean(Path(tmp), packages, module, text)
            seconds[module] = spent
            sha = hashlib.sha256(text.encode()).hexdigest()[:12]
            print(f"compiled {module} ({files.get(module, 'imported')}) sha256 {sha} exit {code} {spent:.1f} s "
                  f"{gb:.1f} GB", flush=True)
            if code:
                at = max(out.find("error"), 0)
                raise Failure(f"{module}: Lean exited {code}\n{out[max(at - 200, 0):at + 6000]}")
        for i, e in enumerate(entries):
            code, out, _, _ = lean(Path(tmp), packages, f"PrintAxioms{i}", question(e["module"], names_of(e)))
            print(f"\n{e['file']}: Lean exited {code} and printed\n{out}", flush=True)
            if code:
                raise Failure(f"{e['file']}: Lean exited {code} on the axioms question")
            for name, axioms in parse(out, e["module"], e["theorems"], e.get("definitions", [])).items():
                rows.append((e["file"], name, ", ".join(axioms) or "none", seconds[e["module"]]))
        if after:
            after(Path(tmp))
    return rows


def command(*args: str) -> str:
    return subprocess.run(args, cwd=LEAN, check=True, capture_output=True, text=True).stdout.strip()


def check(entries: list[dict], packages: Path) -> None:
    if not list(packages.glob("mathlib/.lake/build/lib/lean/Mathlib")):
        raise Failure(f"no compiled Mathlib in {packages}")
    for name in ("lean-toolchain", "lake-manifest.json"):
        if (packages.parents[1] / name).read_bytes() != (LEAN / name).read_bytes():
            raise Failure(f"{packages}: its {name} is not ours")
    print("commit", command("git", "rev-parse", "HEAD"))
    print("uncommitted changes:", command("git", "status", "--porcelain") or "none")
    print(command("lean", "--version"), flush=True)
    rows = []
    for chain in dict.fromkeys(e["chain"] for e in entries):
        rows += run_chain(chain, [e for e in entries if e["chain"] == chain], packages)
    if len(rows) != sum(len(names_of(e)) for e in entries):
        raise Failure("the table does not have one row for each listed name")
    print("\n| file | theorem | axioms | seconds to compile the file |\n|---|---|---|---|")
    for file, name, axioms, spent in rows:
        print(f"| {file} | {name} | {axioms} | {spent:.1f} |")
    print(f"\n{len(rows)} names in {len(entries)} files checked, at commit", command("git", "rev-parse", "HEAD"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--group")
    mode.add_argument("--all", action="store_true")
    mode.add_argument("--matrix", action="store_true")
    mode.add_argument("--covers", metavar="JSON")
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    a = ap.parse_args()
    try:
        entries = read_list()
        if a.matrix:
            print(json.dumps(groups(entries)))
        elif a.covers is not None:
            covers(entries, json.loads(a.covers))
            print(f"the groups {a.covers} are the whole list: {len(entries)} files")
        else:
            check(entries if a.all else select(entries, a.group), a.packages.absolute())
    except Failure as e:
        print("FAILED:", e, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
