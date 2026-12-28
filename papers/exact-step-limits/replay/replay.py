#!/usr/bin/env python3
"""Check the listed theorems of one group a second time, with a kernel that is not Lean's.

    uv run python papers/exact-step-limits/replay/replay.py --exporter FILE --checker FILE --work DIR \\
        (--group GROUP | --controls) [--split] [--out results.json]

--exporter is the program lean4export, --checker the program nanoda_bin. README.md says which versions we used, and which
groups we ran: only milestone-burgers.

For each chain of the group, check_lean.py compiles our modules into a temporary folder and asks for the axioms, as it
always does. Then the exporter writes the listed names with everything they depend on, Mathlib and Lean's own library
included, to one text file. This script looks for each name in that file, and the checker reads the file and checks
every declaration in it. With --split each name gets its own file; that also happens by itself when a file with several
names is not accepted, because the checker gives one answer for a file.

Exporter and checker run one at a time, each under a limit on its address space and on its time. The address space is
what a program has reserved, not the memory it really uses (resident memory); the peak in the results is resident memory.
Every name gets one outcome:
    accepted   the checker ended normally and said that it checked every declaration without errors
    rejected   the checker said no
    ran out    time, memory or stack ended before there was an answer
    not run    there was no answer for another reason
A listed name that is not in the export, or is there as the wrong kind, is an error. Exit 0 only if all are accepted
(with --controls: only if each control ends as expected).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import re
import resource
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("exact_step_limits_check_lean_for_replay", HERE.parent / "check_lean.py")
check_lean = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_lean)
Failure = check_lean.Failure

ACCEPTED, REJECTED, RAN_OUT, NOT_RUN = OUTCOMES = "accepted", "rejected", "ran out", "not run"
CHECKER = {"num_threads": 1, "stack_size_bytes": 1 << 30, "permitted_axioms": sorted(check_lean.ALLOWED),
           "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True,
           "print_success_message": True, "print_axioms": False}    # printing them needs an output file
SUCCESS = re.compile(r"Checked (\d+) declarations with no errors")
NO_ROOM = re.compile(r"memory allocation of \d+ bytes failed|out of memory|std::bad_alloc|cannot allocate memory|"
                     r"has overflowed its stack|stack overflow|failed to spawn|resource temporarily unavailable", re.I)
PANIC = re.compile(r"panicked at (\S+?\.rs):\d+")
AXIOM = "export file declares unpermitted axiom"
DECLARATIONS = tuple(f'{{"{k}":' for k in ("axiom", "def", "opaque", "thm", "quot", "inductive"))


def classify(code: int, output: str, timed_out: bool, declarations: int) -> tuple[str, str]:
    """The outcome of a checker run and the reason. Only the exact sentence for the whole file counts as accepted."""
    if timed_out:
        return RAN_OUT, "time"
    if found := NO_ROOM.search(output):
        return RAN_OUT, found[0]
    if code == 0:
        said = SUCCESS.fullmatch(output.strip())
        if said and int(said[1]) == declarations > 0:
            return ACCEPTED, said[0]
        return NOT_RUN, f"exit 0, but not the expected sentence about {declarations} declarations: {output[-300:]}"
    if code == -9:
        return RAN_OUT, "killed from outside (SIGKILL), most likely for memory"
    if code == 1 and AXIOM in output:
        return REJECTED, output[output.find(AXIOM):].split("\n")[0]
    place = PANIC.search(output)
    if code == 101 and place and not place[1].endswith(("parser.rs", "main.rs")):
        return REJECTED, output[place.start():].strip()[:600]
    return NOT_RUN, f"no answer, exit {code}: {output[-300:]}"


def limited(command: list, out: Path, gib: float, seconds: float, env: dict | None = None) -> dict:
    """Run one program with a hard limit on its address space. Standard output goes to `out`."""
    size = int(gib * 2**30)
    stopped = threading.Event()
    start = time.monotonic()
    with out.open("wb") as stdout, tempfile.TemporaryFile() as stderr:
        p = subprocess.Popen(list(map(str, command)), stdout=stdout, stderr=stderr, env=env, cwd=check_lean.LEAN,
                             preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (size, size)))
        timer = threading.Timer(seconds, lambda: (stopped.set(), p.kill()))
        timer.start()
        _, status, used = os.wait4(p.pid, 0)
        timer.cancel()
        p.returncode = os.waitstatus_to_exitcode(status)
        stderr.seek(0)
        errors = stderr.read().decode(errors="replace")
    return {"code": p.returncode, "timed_out": stopped.is_set(), "seconds": round(time.monotonic() - start, 1),
            "peak_gb": round(used.ru_maxrss * 1024 / 1e9, 2), "errors": errors}


def items(lines) -> Iterator[tuple[str, dict | None, dict[int, str]]]:
    """Each line of an export; its content if it is a declaration, else None; and the names so far by number.

    Almost every line is an expression, and those are not parsed. The keys of a line are sorted. A line that is missed
    here makes a name or the number of declarations wrong, so it cannot turn into an acceptance."""
    names = {0: ""}
    for line in lines:
        item = None
        if line.startswith('{"in":'):
            entry = json.loads(line)
            part = entry.get("str") or entry["num"]
            last = part["str"] if "str" in part else str(part["i"])
            names[entry["in"]] = f"{names[part['pre']]}.{last}" if part["pre"] else last
        elif line.startswith(DECLARATIONS):
            item = json.loads(line)
        yield line, item, names


def read_export(path: Path) -> tuple[dict[str, str], list[str]]:
    """Every declaration in an export with its kind, and the axioms. Fails if a name is declared twice."""
    kinds = {}
    with path.open() as lines:
        for _, item, names in items(lines):
            if item is None:
                continue
            (key, d), = item.items()
            parts = [(key, d)] if key != "inductive" else [
                (kind, x) for k, kind in (("types", "inductive"), ("ctors", "constructor"), ("recs", "recursor"))
                for x in d[k]]
            for kind, x in parts:
                name = names[x["name"]]
                if name in kinds:
                    raise Failure(f"{name}: declared twice in the export")
                kinds[name] = kind
    return kinds, [n for n, k in kinds.items() if k == "axiom"]


def find(kinds: dict[str, str], theorems: list[str], definitions: list[str]) -> None:
    """Fail unless every name is in the export: a theorem as a theorem, a definition as something else."""
    if not theorems and not definitions:
        raise Failure("nothing to look for")
    for name in [*theorems, *definitions]:
        if name not in kinds:
            raise Failure(f"{name}: not in the export")
        if (kinds[name] == "thm") != (name in theorems) or kinds[name] == "axiom":
            raise Failure(f"{name}: in the export as {kinds[name]}")


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


class Replay:
    def __init__(self, a: argparse.Namespace):
        self.a = a
        a.work.mkdir(parents=True, exist_ok=True)

    def export(self, folder: Path, modules: list[str], names: list[str], path: Path) -> dict:
        paths = [folder, *sorted(self.a.packages.glob("*/.lake/build/lib/lean"))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(map(str, paths))}
        return limited([self.a.exporter, *modules, "--", *names], path, self.a.gib, self.a.seconds, env)

    def check(self, path: Path, declarations: int, **changed) -> dict:
        """Run the checker on one export. `changed` holds other limits, for the controls."""
        config, out = path.with_suffix(".config.json"), path.with_suffix(".checker.out")
        config.write_text(json.dumps(CHECKER | {"export_file_path": str(path)}))
        run = limited([self.a.checker, config], out, changed.get("gib", self.a.gib),
                      changed.get("seconds", self.a.seconds))
        run["outcome"], run["reason"] = classify(run["code"], out.read_text(errors="replace") + run.pop("errors"),
                                                 run["timed_out"], declarations)
        return run

    def one(self, folder: Path, entries: list[dict], label: str) -> dict:
        """Export the names of these entries to one file and check it."""
        path = self.a.work / f"{label}.ndjson"
        theorems = [n for e in entries for n in e["theorems"]]
        definitions = [n for e in entries for n in e.get("definitions", [])]
        run = {"label": label, "names": len(theorems) + len(definitions)}
        made = self.export(folder, [e["module"] for e in entries], theorems + definitions, path)
        errors = made.pop("errors")
        run["export"] = made | {"bytes": path.stat().st_size}
        if made["timed_out"] or made["code"]:
            full = made["timed_out"] or made["code"] == -9 or NO_ROOM.search(errors)
            run |= {"outcome": RAN_OUT if full else NOT_RUN, "reason": f"exporter: exit {made['code']} {errors[-300:]}"}
        else:
            kinds, axioms = read_export(path)
            find(kinds, theorems, definitions)
            run["export"] |= {"sha256": digest(path), "declarations": len(kinds), "axioms": axioms,
                              "theorems": sum(k == "thm" for k in kinds.values())}
            print(f"{label}: exported {json.dumps(run['export'])}", flush=True)
            run["check"] = self.check(path, len(kinds))
            run |= {"outcome": run["check"].pop("outcome"), "reason": run["check"].pop("reason")}
        print(f"{label}: {run['outcome']}: {run['reason']} {json.dumps(run.get('check'))}", flush=True)
        if run["outcome"] != REJECTED:
            path.unlink()
        return run

    def group(self, group: str) -> dict:
        entries, runs, outcomes = check_lean.select(check_lean.read_list(), group), [], {}

        def replay(folder: Path) -> None:
            if not self.a.split:
                runs.append(self.one(folder, chosen, chain))
                if runs[-1]["outcome"] == ACCEPTED or sum(len(check_lean.names_of(e)) for e in chosen) == 1:
                    outcomes.update({(e["file"], n): runs[-1] for e in chosen for n in check_lean.names_of(e)})
                    return
            for e in chosen:
                for kind in ("theorems", "definitions"):
                    for n in e.get(kind, []):
                        single = {"module": e["module"], "theorems": [], "definitions": []} | {kind: [n]}
                        runs.append(self.one(folder, [single], f"{chain}-{e['module']}-{n}"))
                        outcomes[e["file"], n] = runs[-1]

        for chain in dict.fromkeys(e["chain"] for e in entries):
            chosen = [e for e in entries if e["chain"] == chain]
            check_lean.run_chain(chain, chosen, self.a.packages, replay)
            if any(r["outcome"] == REJECTED for r in runs):
                break    # a disagreement between the two kernels: stop and look at it
        nothing = {"outcome": NOT_RUN, "reason": "stopped at an earlier rejection", "label": None}
        table = {e["file"]: {n: {k: outcomes.get((e["file"], n), nothing)[k] for k in ("outcome", "reason", "label")}
                             for n in check_lean.names_of(e)} for e in entries}
        return {"runs": runs, "names": table}

    # --- the controls -------------------------------------------------------------------------------------------------

    def controls(self) -> dict:
        """Each case with what is expected of it. The small true theorem and the export before the change must pass; the
        others must not, for the reason given."""
        rows = {}

        def add(name: str, expected: str, reason: str, run: dict) -> None:
            fits = run["outcome"] == expected and reason in run["reason"]
            rows[name] = {"expected": f"{expected}: ...{reason}...", "outcome": run["outcome"], "reason": run["reason"],
                          "as_expected": fits}
            print(f"control {name}: {'as expected' if fits else 'NOT AS EXPECTED'}: {run['outcome']}: {run['reason']}",
                  flush=True)

        def attempt(folder: Path, module: str, name: str) -> dict:
            try:
                return self.one(folder, [{"module": module, "theorems": [name]}], f"control-{name}")
            except Failure as e:
                return {"outcome": "error", "reason": str(e)}

        with tempfile.TemporaryDirectory(prefix="replay-controls-") as tmp:
            for module in ("Good", "Unchecked", "Sorry", "Native"):
                code, out, _, _ = check_lean.lean(Path(tmp), self.a.packages, module,
                                                  (HERE / f"controls/{module}.lean").read_text())
                if code:
                    raise Failure(f"control {module}: Lean exited {code}\n{out}")
            folder = Path(tmp)
            add("a small true theorem", ACCEPTED, "no errors", attempt(folder, "Good", "Control.good"))
            add("a: False, added without Lean's kernel", REJECTED, "src/tc.rs",
                attempt(folder, "Unchecked", "Control.absurd"))
            add("a: 2 + 2 = 5, added without Lean's kernel", REJECTED, "src/tc.rs",
                attempt(folder, "Unchecked", "Control.five"))
            add("c: sorry", REJECTED, 'unpermitted axiom "sorryAx"', attempt(folder, "Sorry", "Control.unproved"))
            add("native_decide", REJECTED, "unpermitted axiom", attempt(folder, "Native", "Control.native"))
            add("d: a name that does not exist", "error", "not in the export", attempt(folder, "Good", "Control.none"))

        def tamper(folder: Path) -> None:
            path = self.a.work / "control-swap.ndjson"
            wanted = "BurgersGodunov.Spec.spec_godunov_H2_to_H6"
            made = self.export(folder, ["GodunovSpec"], [wanted], path)
            if made["code"]:
                raise Failure(f"control b: the exporter failed: {made['errors']}")
            kinds, _ = read_export(path)
            add("b: the export before the change", ACCEPTED, "no errors", self.check(path, len(kinds)))
            add("too little memory", RAN_OUT, "memory allocation", self.check(path, len(kinds), gib=0.05))
            add("too little time", RAN_OUT, "time", self.check(path, len(kinds), seconds=1))
            swap_proof(path, wanted)
            add("b: one proof replaced by the proof of another theorem", REJECTED, "src/tc.rs",
                self.check(path, len(kinds)))
            path.unlink()

        entries = [e for e in check_lean.read_list() if e["chain"] == "burgers-spec"]
        check_lean.run_chain("burgers-spec", entries, self.a.packages, tamper)
        return rows


def swap_proof(path: Path, wanted: str) -> None:
    """In an export, give the theorem `wanted` the proof of the theorem before it. The size of the file may change."""
    last, changed = None, 0
    new = path.with_suffix(".new")
    with path.open() as lines, new.open("w") as out:
        for line, item, names in items(lines):
            if item and "thm" in item:
                if names[item["thm"]["name"]] == wanted and last is not None:
                    item["thm"]["value"] = last
                    line = json.dumps(item, separators=(",", ":")) + "\n"
                    changed += 1
                last = item["thm"]["value"]
            out.write(line)
    if changed != 1:
        raise Failure(f"{wanted}: {changed} proofs replaced, expected 1")
    new.replace(path)


def program(path: Path) -> dict:
    """The hash of a program and the git revision of the folder it was built in, with the source files changed there."""
    def git(*args: str) -> str | None:
        p = subprocess.run(["git", "-C", str(path.parent), *args], capture_output=True, text=True)
        return p.stdout.strip() if p.returncode == 0 else None
    return {"sha256": digest(path), "source": git("remote", "get-url", "origin"), "revision": git("rev-parse", "HEAD"),
            "changed_files": git("status", "--porcelain", "--untracked-files=no")}


def machine() -> dict:
    cpu = re.search(r"model name\s*: (.*)", Path("/proc/cpuinfo").read_text())
    return {"cpu": cpu[1] if cpu else platform.machine(), "cpus": os.cpu_count(),
            "ram_gb": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9, 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--group")
    mode.add_argument("--controls", action="store_true")
    ap.add_argument("--exporter", type=Path, required=True)
    ap.add_argument("--checker", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True, help="folder for the exports, which can be large")
    ap.add_argument("--packages", type=Path, default=check_lean.LEAN / ".lake/packages")
    ap.add_argument("--split", action="store_true", help="one export for each name")
    ap.add_argument("--gib", type=float, default=10,
                    help="limit on the address space of each program, which is not its resident memory")
    ap.add_argument("--seconds", type=float, default=3600, help="limit on the time of each program")
    ap.add_argument("--out", type=Path, help="JSON file to put the results in; other groups in it are kept")
    a = ap.parse_args()
    for key in ("exporter", "checker", "work", "packages"):
        setattr(a, key, getattr(a, key).absolute())
    try:
        result = Replay(a).controls() if a.controls else Replay(a).group(a.group)
    except Failure as e:
        print("FAILED:", e, flush=True)
        return 1
    setup = {"limits": {"address_space_gib": a.gib, "seconds": a.seconds}, "checker_settings": CHECKER,
             "programs": {"exporter": program(a.exporter), "checker": program(a.checker)},
             # Lean's own build commit is written as "build": tests/test_commits_on_history.py reads "commit" as ours.
             "lean": check_lean.command("lean", "--version").replace(" commit ", " build "), "machine": machine(),
             "date": time.strftime("%Y-%m-%d", time.gmtime())}
    if a.out:
        data = json.loads(a.out.read_text()) if a.out.exists() else {}
        if a.controls:
            data["controls"] = {"setup": setup, "cases": result}
        else:
            done = data.get("groups", {}) | {a.group: {"setup": setup} | result}
            data["groups"] = {g: done[g] for g in check_lean.groups(check_lean.read_list()) if g in done}
        a.out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    if a.controls:
        good = all(r["as_expected"] for r in result.values())
    else:
        found = [n["outcome"] for names in result["names"].values() for n in names.values()]
        print({o: found.count(o) for o in OUTCOMES})
        good = set(found) == {ACCEPTED}
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
