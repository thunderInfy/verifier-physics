"""Usage:
    uv run python tools/spec_answer.py --set PIN [--part v3|v4] --bundle PATH [--first FIRST] [--limit 60] [--out report.json]

Does the pin's parser answer on each spec of a specs bundle within a time limit? A detect-only tool, run on a
spec writer's (or a repair session's) output BEFORE it is committed at the pin's path. It never edits the
bundle, never substitutes a spec, writes nothing into the repository unless --out names a path there, and says
nothing about the answer itself: per spec only `answered` or `no answer`. benchmark/SPEC_ANSWER.md says what it
does and does not do.

PIN is a pin file of the later readings (benchmark/later_readings/REREAD_PIN.md, V4_PIN.md), read by the frozen
runner's `load_pin`; for the development pin of sets 3 and 4 (DEV_PIN.md, a pin of several sets) `--part v3` or
`--part v4` names the set, passed to `load_pin` (its `pick_part`) as run_later.py's `main` passes it, and a
single-set pin refuses `--part` as the runner does. PATH is any path: the bundle need not be committed and need
not be at the pin's path. With --first, PATH is a repair bundle (only `specs`), and each of its specs is validated for the kinds the FIRST
bundle's entries give that name, as the runner does at the run (`pin_run`: `kinds = kinds_of(bundle)`, then
`validate(P, K, n, repaired[n], kinds[n])` for each repaired spec).

What it runs. For each spec of the bundle, in its own subprocess, the runner's own
`validate(P, K, name, body, kinds)` at the pin, on that one spec, with `kinds` from the runner's `kinds_of`. Every
spec of `specs` is tried, also one no entry names: the runner's `pin_validate` and `pin_run` (their `first = ...`
lines) call `validate` on every name `kinds_of` gives, and `kinds_of` gives every spec of the bundle (with no kind if no
entry names it), so a spec no entry names reaches the pin's parser too. A spec whose call has not returned when
the limit is reached is killed (with its process group) and tried ONCE more, alone; it is `no answer` only if
both tries reach the limit. The limit is wall time, counted from the moment the subprocess has imported the pin's
checker and passed the runner's `at_pin` checks (it prints a line then), to the end of the `validate` call; the
import has its own, larger bound (--setup-limit, 300 s), and an import over it is an error of the tool, not a
spec without an answer.

What it takes from the frozen runner (benchmark/run_later.py, imported as a module, nothing copied): `load_pin`,
`recorded_hashes`, `load_spec_keys` (the key file at its recorded sha256, as the runner requires for
--validate-specs), `spec_keys_file` (which key file the pin reads), `kinds_of`, `sha256`, `git`; in the subprocess `at_pin` (the pin's physverify, HEAD at the
pin, a clean tree, the Lean store's key, claimkinds.py), `pin_spec_keys` (the key file the parent passed) and
`validate`; `RV3.clean_env` for the subprocess's environment. It does NOT call `checks`: the bundle is not
delivered, so the order, manifest and bundle rules are not this tool's (the runner applies them later).

What it mirrors from the runner where the step is inline (the minimum, named here by function, not by line, so
that the citations do not go stale when the runner's lines move):
  - run_later.py `main`, where it reads `--set`: the repository root of the set is the git top level of the pin file's
    directory (the key file is read from there);
  - `at_the_pin`, its first and its `finally` lines: a scratch directory from `tempfile.mkdtemp`, the pin checked out
    with `git worktree add --detach <scratch>/checker <checker_commit>` from the runner's ROOT, and in `finally`
    `git worktree remove --force` and `shutil.rmtree` of the scratch directory;
  - `at_the_pin`, the loop over the jobs: a job file in the scratch directory, and the subprocess `sys.executable -S <this
    file> --pin-one <checkout> --job <job>` with `env=RV3.clean_env(checkout)` and `cwd="/tmp"`. Our job holds the
    pin, the root, `inputs.spec_keys` (what `pin_spec_keys` compares) and the one spec with its kinds. What is
    ours: the subprocess gets its own process group (`start_new_session=True`), so that at the limit the group is
    killed and checked gone (`os.killpg(..., 0)` raises ProcessLookupError).

The report (--out, else only the summary on stdout): a header with the sha256 of the bundle file (and of the
first bundle), of this tool, of run_later.py and of the pin file, the part (`--part`, else null), the checker
commit, the limit; per spec its name, `answered` or `no answer`, the seconds of each try, and the sha256 of the spec body as canonical JSON:
`json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")`.

Exit status: 0 every spec answered; 3 a spec has no answer; 2 an error (one line beginning `ERROR:`): the
bundle is not JSON or not an object with `entries` and `specs` (a repair bundle: with `specs`), an entry names a
spec the bundle does not hold, the pin file or the key file cannot be used, the checkout or the import at the pin
fails, a subprocess outlives the kill, or the runner's `validate` raised on a spec (an exception that would stop
the runner's --validate-specs; the call ended, so this is not `no answer`). If a spec has no answer, the status
is 3 whatever else happened. Standard library only, beyond what the runner imports."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TOOL = Path(__file__).resolve()
RUNNER = TOOL.parent.parent / "benchmark" / "run_later.py"
ANSWERED, NO_ANSWER, RAISED = "answered", "no answer", "raised"
READY, DONE = "spec_answer: ready", "spec_answer: answered"
SETUP_LIMIT = 300.0


def _load_runner():
    sys.dont_write_bytecode = True                     # no __pycache__ in the repository from this tool
    spec = importlib.util.spec_from_file_location("run_later_for_spec_answer", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def canonical_sha256(body) -> str:
    """The sha256 of a spec body as canonical JSON (the one json.dumps call the module docstring names)."""
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


class ToolError(Exception):
    """A real error: the tool cannot say whether the specs answer. One line, exit status 2."""


# ---------------------------------------------------------------- the subprocess (at the pin)

def pin_one(checker_root: Path, job_path: Path) -> int:
    RL = _load_runner()
    job = json.loads(job_path.read_text())
    P = RL.at_pin(checker_root, job["pin"])
    K = RL.pin_spec_keys(job["pin"], job)
    print(READY, flush=True)
    try:
        RL.validate(P, K, job["name"], job["body"], job["kinds"])
    except Exception as ex:  # noqa: BLE001: the call ended; the parent records that it raised
        print(f"{RAISED}: {type(ex).__name__}: {str(ex)[:300]}", flush=True)
        return 0
    print(DONE, flush=True)
    return 0


# ---------------------------------------------------------------- the parent (no physverify import)

def _gone(pgid: int, wait: float = 5.0) -> bool:
    end = time.monotonic() + wait
    while time.monotonic() < end:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.05)
    return False


def _kill_group(p: subprocess.Popen) -> None:
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    p.wait()
    if not _gone(p.pid):
        raise ToolError(f"a process of the group {p.pid} is still there after SIGKILL")


def one_try(RL, wt: Path, scratch: Path, job: dict, limit: float, setup_limit: float) -> dict:
    """One subprocess on one spec. Returns {"status", "seconds", "setup_seconds"}."""
    path = scratch / "job.json"
    path.write_text(json.dumps(job))
    err = (scratch / "stderr.txt").open("w+")
    t0 = time.monotonic()
    p = subprocess.Popen([sys.executable, "-S", str(TOOL), "--pin-one", str(wt), "--job", str(path)],
                         env=RL.RV3.clean_env(wt), cwd="/tmp", stdout=subprocess.PIPE, stderr=err, text=True,
                         start_new_session=True)
    sel = selectors.DefaultSelector()
    sel.register(p.stdout, selectors.EVENT_READ)
    ready_at, status, deadline = None, None, t0 + setup_limit
    try:
        while status is None:
            left = deadline - time.monotonic()
            if left <= 0:
                break
            if not sel.select(timeout=left):
                continue
            line = p.stdout.readline()
            if not line:                                   # the subprocess ended without a last line
                break
            line = line.strip()
            if line == READY:
                ready_at = time.monotonic()
                deadline = ready_at + limit
            elif line == DONE:
                status = ANSWERED
            elif line.startswith(RAISED + ":"):
                status = line
        end = time.monotonic()
        if status is None:
            _kill_group(p)
            if ready_at is not None and end >= deadline:
                return {"status": NO_ANSWER, "seconds": round(end - ready_at, 3),
                        "setup_seconds": round(ready_at - t0, 3)}
            err.seek(0)
            tail = " | ".join(err.read().strip().splitlines()[-3:])
            what = "did not import the checker" if ready_at is None and end >= deadline else "failed"
            raise ToolError(f"the subprocess at the pin {what} (spec `{job['name']}`): {tail or 'no output'}")
        try:
            p.wait(timeout=30)
        except subprocess.TimeoutExpired:
            pass
        _kill_group(p)                                     # nothing of the group may outlive the try
        return {"status": status, "seconds": round(end - ready_at, 3), "setup_seconds": round(ready_at - t0, 3)}
    finally:
        sel.close()
        p.stdout.close()
        err.close()


def _read_bundle(path: Path, repair: bool) -> dict:
    try:
        obj = json.loads(path.read_text())
    except OSError as ex:
        raise ToolError(f"{path}: cannot be read ({ex})")
    except ValueError as ex:
        raise ToolError(f"{path}: not JSON ({ex})")
    need = ("specs",) if repair else ("entries", "specs")
    if not isinstance(obj, dict) or any(k not in obj for k in need) or not isinstance(obj["specs"], dict) \
            or (not repair and not isinstance(obj["entries"], list)):
        raise ToolError(f"{path}: not an object with " + " and ".join(f"`{k}`" for k in need)
                        + " (`specs` an object" + ("" if repair else ", `entries` a list") + ")")
    return obj


def _kinds(RL, bundle: dict, path: Path) -> dict:
    try:
        return RL.kinds_of(bundle)
    except (KeyError, TypeError) as ex:
        raise ToolError(f"{path}: the entries cannot be read as the runner reads them (kinds_of: "
                        f"{type(ex).__name__} {ex}); an entry with a spec needs `kind` and a `spec` the bundle holds")


def resolve_pin(RL, set_path: Path, part: str | None = None) -> tuple[dict, Path]:
    """The pin of the set (`load_pin`, with `part` for a pin of several sets, as run_later.py's `main` passes
    `--part`), the repository root of the set, and the key file checked at its recorded sha256."""
    try:
        pin = RL.load_pin(set_path, part)
        root = Path(RL.git(set_path if set_path.is_dir() else set_path.parent, "rev-parse", "--show-toplevel"))
        RL.load_spec_keys(root, pin, RL.recorded_hashes(root, pin))
    except RL.Refusal as ex:
        raise ToolError(" ".join(str(ex).split()))
    except subprocess.CalledProcessError as ex:
        raise ToolError(f"{set_path} is not in a git repository ({ex})")
    return pin, root


def answer(set_path: Path, bundle_path: Path, first_path: Path | None, limit: float,
           setup_limit: float = SETUP_LIMIT, log=print, part: str | None = None) -> dict:
    RL = _load_runner()
    set_path = set_path.resolve()
    pin, root = resolve_pin(RL, set_path, part)
    bundle = _read_bundle(bundle_path, repair=first_path is not None)
    if first_path is None:
        kinds = _kinds(RL, bundle, bundle_path)
    else:
        first_kinds = _kinds(RL, _read_bundle(first_path, repair=False), first_path)
        alien = sorted(set(bundle["specs"]) - set(first_kinds))
        if alien:
            raise ToolError(f"{bundle_path}: the repair bundle holds `{alien[0]}`, no spec of the first bundle")
        kinds = {n: first_kinds[n] for n in bundle["specs"]}
    head = {"about": "tools/spec_answer.py: does the pin's parser answer on each spec within the limit "
                     "(benchmark/SPEC_ANSWER.md). Nothing about the answer itself is recorded.",
            "bundle": str(bundle_path), "bundle_sha256": RL.sha256(bundle_path.read_bytes()),
            "first": str(first_path) if first_path else None,
            "first_sha256": RL.sha256(first_path.read_bytes()) if first_path else None,
            "tool_sha256": RL.sha256(TOOL.read_bytes()), "run_later_sha256": RL.sha256(RUNNER.read_bytes()),
            "pin_file": str(RL.pin_file(set_path)), "pin_file_sha256": RL.sha256(RL.pin_file(set_path).read_bytes()),
            "part": part,
            "checker_commit": pin["checker_commit"], "limit_seconds": limit, "setup_limit_seconds": setup_limit,
            "spec_sha256_of": 'json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False), utf-8'}
    keys_sha = RL.sha256((root / RL.spec_keys_file(pin)).read_bytes())
    rows: dict = {}
    scratch = Path(tempfile.mkdtemp(prefix="spec-answer-"))
    wt = scratch / "checker"
    try:
        p = subprocess.run(["git", "worktree", "add", "--detach", str(wt), pin["checker_commit"]], cwd=RL.ROOT,
                           capture_output=True, text=True, timeout=600)
        if p.returncode:
            raise ToolError(f"cannot check out the pin {pin['checker_commit'][:12]}: {p.stderr.strip()[-300:]}")
        for name in sorted(bundle["specs"]):
            body = bundle["specs"][name]
            job = {"pin": pin, "root": str(root), "inputs": {"spec_keys": keys_sha}, "name": name, "body": body,
                   "kinds": kinds[name]}
            tries = [one_try(RL, wt, scratch, job, limit, setup_limit)]
            if tries[0]["status"] == NO_ANSWER:              # once more, alone; wall time on a shared machine
                tries.append(one_try(RL, wt, scratch, job, limit, setup_limit))
            status = tries[-1]["status"]
            rows[name] = {"status": NO_ANSWER if status == NO_ANSWER else ANSWERED if status == ANSWERED else RAISED,
                          "kinds": kinds[name], "spec_sha256": canonical_sha256(body),
                          "seconds": [t["seconds"] for t in tries],
                          "setup_seconds": [t["setup_seconds"] for t in tries]}
            if status.startswith(RAISED + ":"):
                rows[name]["raised"] = status.split(":", 1)[1].strip()
            log(f"{name}: {rows[name]['status']} ({', '.join(f'{s:.2f}' for s in rows[name]['seconds'])} s)")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=RL.ROOT, capture_output=True, timeout=120)
        shutil.rmtree(scratch, ignore_errors=True)
    return {**head, "specs": rows,
            "counts": {s: sum(r["status"] == s for r in rows.values()) for s in (ANSWERED, NO_ANSWER, RAISED)}}


def main(argv: list[str]) -> int:
    if "--pin-one" in argv:
        return pin_one(Path(argv[argv.index("--pin-one") + 1]), Path(argv[argv.index("--job") + 1]))
    ap = argparse.ArgumentParser(prog="tools/spec_answer.py", description=__doc__.split("\n\n")[1])
    ap.add_argument("--set", required=True, type=Path, help="the pin file of the set")
    ap.add_argument("--part", help="the set of a pin of several sets (DEV_PIN.md): v3 or v4")
    ap.add_argument("--bundle", required=True, type=Path, help="the bundle (or repair bundle) to try; any path")
    ap.add_argument("--first", type=Path, help="the first bundle, when --bundle is a repair bundle")
    ap.add_argument("--limit", type=float, default=60.0, help="seconds per try of one spec (default 60)")
    ap.add_argument("--setup-limit", type=float, default=SETUP_LIMIT, help=argparse.SUPPRESS)
    ap.add_argument("--out", type=Path, help="write the report (JSON) here")
    a = ap.parse_args(argv)
    if a.limit <= 0:
        print("ERROR: --limit must be positive")
        return 2
    try:
        rep = answer(a.set, a.bundle, a.first, a.limit, a.setup_limit, part=a.part)
    except ToolError as ex:
        print(f"ERROR: {ex}")
        return 2
    if a.out:
        a.out.write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    c = rep["counts"]
    print(f"{c[ANSWERED]} answered, {c[NO_ANSWER]} no answer, {c[RAISED]} raised; limit {a.limit:g} s")
    if c[NO_ANSWER]:
        return 3
    if c[RAISED]:
        print("ERROR: the runner's validate raised on " + ", ".join(n for n, r in rep["specs"].items()
                                                                    if r["status"] == RAISED))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
