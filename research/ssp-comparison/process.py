"""Linux serial transport. wait4 accounts for this child even after SIGKILL."""

import os
import select
import signal
import subprocess
import sys
from tempfile import TemporaryFile
from time import perf_counter_ns as now

from protocol import HERE, LIMIT, SCRATCH, decode, encode, require


def collect(output, start, end, cost, failure):
    phases = cost["phase_ns"]
    current, since = "startup", start
    response = None
    try:
        for line in output:
            value = decode(line)
            require(response is None or (current == "serialize" and type(value) is list
                                         and value[0:1] == ["shutdown"]), "extra output")
            if isinstance(value, dict):
                require(value.get("status") in ("ok", "exception", "input-mismatch",
                                                "unsupported", "rejected"), "status")
                require(set(value) == {"status", "result" if value["status"] == "ok" else "error"},
                        "payload")
                response = value
            else:
                if current == "native":
                    # Remove the cost of writing the start marker from native time.
                    name, stamp, begin = value
                    require(type(begin) is int and since <= begin <= stamp <= end, "native clock")
                    phases["dispatch"] = begin-since
                    since = begin
                else:
                    name, stamp = value
                require(isinstance(name, str) and type(stamp) is int and since <= stamp <= end,
                        "phase")
                phases[current] = phases.get(current, 0) + stamp-since
                current, since = name, stamp
        require(response and (response["status"] != "ok" or current == "shutdown"), "no result")
    except (ValueError, TypeError, RecursionError):
        failure = failure or "transport"
    phases[current] = phases.get(current, 0) + end-since
    if failure:
        return dict(status=failure, last_phase=current, cost=cost)
    return dict(**response, last_phase=current, cost=cost)


def attempt(request, *, limit=LIMIT, command=None):
    cmd = [sys.executable, "-I", "-B"]
    if request["side"] == "replay":
        cmd.append("-S")
    cmd.append(str(HERE/"child.py"))
    start = now()
    cost = dict(phase_ns={})
    with TemporaryFile() as src, TemporaryFile() as out, TemporaryFile() as err:
        cost["input_bytes"] = src.write(encode(request))
        src.seek(0)
        try:
            proc = subprocess.Popen(command or cmd, stdin=src, stdout=out, stderr=err,
                                    cwd=SCRATCH, start_new_session=True)
        except OSError:
            wall = now()-start
            return dict(status="spawn", last_phase="startup",
                        cost=dict(cost, wall_ns=wall, phase_ns=dict(startup=wall),
                                  user_s=None, system_s=None, rss_kib=None, exit=None,
                                  output_bytes=0, stderr_bytes=0))
        with proc:
            fd = os.pidfd_open(proc.pid)
            try:
                left = max(0, limit-(now()-start)/1e9)
                ready, _, _ = select.select([fd], [], [], left)
                if not ready:
                    os.killpg(proc.pid, signal.SIGKILL)
                _, status, usage = os.wait4(proc.pid, 0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                end = now()
            finally:
                os.close(fd)
        cost.update(wall_ns=end-start, user_s=usage.ru_utime, system_s=usage.ru_stime,
                    rss_kib=usage.ru_maxrss, exit=proc.returncode, output_bytes=out.tell(),
                    stderr_bytes=err.tell())
        out.seek(0)
        failure = "exit" if proc.returncode else None
        if not ready or end-start > limit*1e9:
            failure = "timeout"
        return collect(out, start, end, cost, failure)
