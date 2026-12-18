"""One fresh Linux process per query, with per-PID resource accounting."""

import importlib.metadata
import json
import os
import resource
import select
import signal
import subprocess
import sys
import tempfile
import time
import tomllib

from cohort import HERE, ROOT, body, digest, require
from solver import memory, response
from tvd_check import rational

VERSIONS = {"z3-solver": "5.4.1.0", "cvc5": "1.4.2"}
SOLVERS = ("z3", "cvc5")
LIMIT_NS = 60_000_000_000
LIMIT_AS = 2 * 1024**3


def versions():
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    locked = {p["name"]: p["version"] for p in lock["package"] if p["name"] in VERSIONS}
    installed = {k: importlib.metadata.version(k) for k in VERSIONS}
    require(locked == installed == VERSIONS, "solver wheel version mismatch")
    return installed


def schedule(queries):
    first = SOLVERS
    for q in queries:
        if q["status"] == "supported":
            for solver in first:
                yield q, solver
            first = first[::-1]


def identity(q, solver):
    original = q["smtlib"].encode()
    payload = body(q["smtlib"])
    return dict(id=q["id"], solver=solver, version=VERSIONS["z3-solver" if solver == "z3" else solver],
                smt_sha256=digest(original), smt_bytes=len(original),
                body_sha256=digest(payload), stdin_bytes=len(payload),
                limit_ns=LIMIT_NS, limit_as_bytes=LIMIT_AS)


def cap():
    resource.setrlimit(resource.RLIMIT_AS, (LIMIT_AS, LIMIT_AS))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def execute(command, payload, limit_ns=LIMIT_NS):
    # Regular files avoid pipe backpressure. No Popen.wait/poll before wait4.
    with (tempfile.TemporaryFile() as source, tempfile.TemporaryFile() as out,
          tempfile.TemporaryFile() as err):
        source.write(payload)
        source.seek(0)
        start = time.monotonic_ns()
        try:
            child = subprocess.Popen(command, stdin=source, stdout=out, stderr=err,
                                     preexec_fn=cap)
        except (OSError, subprocess.SubprocessError):
            return dict(exit=None, wall_ns=time.monotonic_ns() - start, cpu_ns=None,
                        rss_kib=None, stdout_bytes=0, stderr_bytes=0, **response("error", "spawn"))
        with child:
            try:
                fd = os.pidfd_open(child.pid)
                try:
                    left = limit_ns - (time.monotonic_ns() - start)
                    expired = left <= 0 or not select.select([fd], [], [], left / 1e9)[0]
                    if expired:
                        os.kill(child.pid, signal.SIGKILL)
                finally:
                    os.close(fd)
            finally:
                _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
                wall = time.monotonic_ns() - start
        counts = dict(exit=child.returncode, wall_ns=wall, rss_kib=usage.ru_maxrss,
                      cpu_ns=round((usage.ru_utime + usage.ru_stime) * 1e9),
                      stdout_bytes=out.tell(), stderr_bytes=err.tell())
        out.seek(0)
        err.seek(0)
        return counts | decode(child.returncode, expired, out.read(4096), err.read(4096))


def valid_response(r):
    result, diag, step = r["result"], r["diagnostic"], r["lam"]
    if result == "sat" and step is not None:
        return diag is None and str(rational(step)) == step
    allowed = {"sat": ("missing_model", "malformed_model"), "unsat": (None,),
               "unknown": ("unknown", "memory"),
               "error": ("import", "parse", "command", "check", "solver", "output"),
               "memory": ("import", "parse", "check", "missing_model", "malformed_model")}
    return step is None and diag in allowed.get(result, ())


def decode(code, expired, stdout, stderr):
    # Never export arbitrary native error text, which can contain local paths.
    if expired:
        return response("timeout", "deadline")
    if code or stderr:
        if stderr and memory(stderr):
            return response("memory", "native")
        if code < 0:
            return response("killed", "signal")
        return response("error", "exit" if code else "stderr")
    try:
        r = json.loads(stdout)
        if (r.keys() == response(None).keys() and valid_response(r)
                and stdout == (json.dumps(r) + "\n").encode()):
            return r
    except (ValueError, AttributeError, TypeError):
        pass
    return response("error", "output")


def attempt(q, solver):
    command = [sys.executable, "-I", "-B", str(HERE / "solver.py"), solver]
    return identity(q, solver) | execute(command, body(q["smtlib"]))


def validate_attempt(r, q, solver):
    expected = identity(q, solver)
    metrics = ("exit", "wall_ns", "cpu_ns", "rss_kib", "stdout_bytes", "stderr_bytes")
    require(r.keys() == expected.keys() | set(metrics) | response(None).keys()
            and all(type(r[k]) is type(v) and r[k] == v for k, v in expected.items()),
            "attempt identity mismatch")
    code = r["exit"]
    require(all(type(r[k]) is int and r[k] >= 0 for k in metrics[1:]
                if code is not None or k not in ("cpu_ns", "rss_kib")), "bad metrics")
    if code is None:
        require(r["cpu_ns"] is r["rss_kib"] is None and not r["stdout_bytes"]
                and not r["stderr_bytes"], "bad spawn metrics")
        expected = response("error", "spawn")
    else:
        require(type(code) is int and -64 <= code <= 255, "bad exit")
        if r["result"] == "timeout":
            require(r["wall_ns"] >= LIMIT_NS, "early timeout")
            expected = response("timeout", "deadline")
        elif (code or r["stderr_bytes"]) and r["diagnostic"] == "native":
            expected = response("memory", "native")
        elif code or r["stderr_bytes"]:
            expected = decode(code, False, b"", b"diagnostic")
        else:
            expected = response(r["result"], r["diagnostic"], r["lam"])
            require(valid_response(expected), "invalid solver response")
            if r["diagnostic"] != "output":
                require(r["stdout_bytes"] == len(json.dumps(expected)) + 1, "bad output size")
    require(all(r[k] == v for k, v in expected.items()), "inconsistent exit/result")
