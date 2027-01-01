"""Runs the judge on a list of files under the rules of a scored run (PROPERTIES.md, "Rule for scored runs").

    python scored_run.py RUN_DIR JOBS.json --judge DIR --tree HASH [--side-by-side 4] [--command JSON]

JOBS.json is a list of {"name": "x01", "map": "path/to/map.json"}, begun in this order. DIR is the directory code-audit of a clean
checkout whose tree (`git rev-parse HEAD^{tree}`) must be HASH. --command is a list of words in which {python}, {judge}, {map}, {out}
and {base} (the path of the attempt without a suffix) are replaced. A command may log more than judge.py does, but it must run the
judge with its own limits.

One process for each file, at most four at once, and no swap: otherwise the runner refuses to start. In RUN_DIR:
  attempts/NAME.N.run.json   attempt N of a file: begin, end, exit code or signal, load, peak memory, machine, versions, commit, tree
  attempts/NAME.N.json       the record that the judge wrote; attempts/NAME.N.log is what it printed
  kernel/BEGIN.log           the kernel log of each session of the runner
  summary.json, summary.txt  the state of every file, and what has to be named
No file of an attempt is ever written by another one. A new start of the runner skips what has ended.

What an attempt can come to:
  finished   exit code 0 and a complete record.
  failed     the judge ended by itself without that: no complete record, and no rerun.
  killed     a signal ended it: no complete record, and no rerun, with one exception: the kernel log shows an out-of-memory kill of
             this process and its resident size, below 6 GB. Then there is one rerun, alone, after all other files. Its result stands.
  cut off    the runner itself ended (say, the machine stopped) before the judge did, and the kernel log shows no out-of-memory kill of
             the judge. This says nothing about the judge or the file: the file runs again from its beginning. After a second cut, counted
             over all its attempts, it has no complete record. The summary names every cut, and each verdict that the partial record
             had decided and the full one gives otherwise.
While judges run, a kernel log that cannot be read does not end the runner: the last saved one stays, and the next summary tries again.
After a kill the runner tries for some minutes; if the log stays unreadable, that is the reason, and there is no rerun.
The summary says which files have a complete record, and in which directions such a file is BLOCKED and by what. It does not decide
which files are audited: that takes a complete record that is not BLOCKED (PROPERTIES.md).
Exit code: 0 if every file has ended, with or without a complete record; 2 if the runner refuses to go on; 3 if it stopped early because swap appeared.
"""
import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import platform
import re
import signal
import subprocess
import sys
import time
from importlib import metadata

MOST = 4                                        # judges side by side
SMALL = 6 * 1024 ** 2                           # kB: the judge's hard limit. A kill below it was not the judge's fault
COMMAND = ["{python}", "{judge}/hllc/judge.py", "{map}", "{out}"]
LOCK = "/tmp/scored_run.lock"                   # one runner on a machine, whatever its directory
KILL = re.compile(r"Killed process (\d+) \(.*?\)(.*)")
SIZES = re.compile(r"\b(?:anon|file|shmem)-rss:(\d+)kB")
MEMORY = re.compile(r"\bmemory limit of ")
FINISHED, FAILED, KILLED, CUT, RUNS = "finished", "failed", "killed", "cut off", "runs"
ALONE = "alone, after an out-of-memory kill"
NO_MEMORY, SAFETY = "UNKNOWN by a memory limit, no rerun", "scan met its safety stop, no rerun"
CUT_OFF = "cut off by the end of the runner"
BLOCKED = "BLOCKED"
OTHERWISE = "decided otherwise in a partial record"
CUTS = 2                                        # so many cuts of one file end its attempts


class Refused(Exception):
    """The rules do not allow a start."""


def stamp(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def words(*command, cwd=None):
    try:
        r = subprocess.run(command, capture_output=True, text=True, errors="replace", cwd=cwd, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Refused(f"{' '.join(command)}: {e}")
    if r.returncode:
        raise Refused(f"{' '.join(command)}: exit {r.returncode}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


def read(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def replace(path, text):
    with open(f"{path}.part", "w") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f"{path}.part", path)


def kernel_log(since):
    """The lines of the kernel log from this moment on, over all boots."""
    return words("journalctl", "_TRANSPORT=kernel", "--since", f"@{int(since)}", "--no-pager", "-o", "short-iso")


def booted():
    with open("/proc/uptime") as f:
        return time.time() - float(f.read().split()[0])


def swap(path="/proc/swaps"):
    try:
        with open(path) as f:
            return [line for line in f.read().splitlines()[1:] if line.strip()]
    except OSError as e:
        raise Refused(f"no word on the swap space: {e}")


def killed_by_kernel(pid, log):
    """None without an out-of-memory kill of pid in the log, else {"line", "resident_kb"}: None as the size if the line has none."""
    for line in log.splitlines():
        m = KILL.search(line)
        if m and int(m[1]) == pid:
            sizes = SIZES.findall(m[2])
            return {"line": line, "resident_kb": sum(map(int, sizes)) if sizes else None}
    return None


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def inputs(name):
    """sha256 of the mapping and of the C files that it names."""
    with open(name) as f:
        files = json.load(f).get("file", [])
    beside = os.path.dirname(os.path.abspath(name))
    files = [files] if isinstance(files, str) else files
    return {os.path.basename(p): digest(p) for p in [name, *(os.path.join(beside, x) for x in files)]}


def with_runner():
    """In the child: it dies with the runner, so that no judge goes on without a log."""
    ctypes.CDLL(None).prctl(1, signal.SIGKILL)


def last_line(path):
    with open(path, errors="replace") as f:
        return next((x.strip()[:300] for x in reversed(f.read().splitlines()) if x.strip()), "nothing printed")


def named(record):
    """What the summary names in a finished record. Nothing of it is a reason for a rerun."""
    memory, scans = [], []
    for d in record.get("directions", []):
        for group in ("joining", "verdicts"):
            for k, v in (d.get(group) or {}).items():
                if isinstance(v, dict) and v.get("verdict") == "UNKNOWN" and MEMORY.search(json.dumps(v)):
                    memory.append(f"direction {d['direction']} {k}")
        for s in ((d.get("joining") or {}).get("(ii-a)") or {}).get("scans", []):
            if s.get("stopped at time limit"):
                scans.append(f"direction {d['direction']} {s['scan']}")
    return {NO_MEMORY: memory, SAFETY: scans}


def blocked(record):
    """{direction: what blocks it}, as the record says it. None: the direction has no such list, since the judge refused to read it."""
    return {str(d["direction"]): d.get("blocked") for d in record.get("directions", [])}


def blocked_line(found, most=200):
    """One line for summary.txt; summary.json has the full texts."""
    by = [f"direction {d} by " + "; ".join(x if len(x) <= most else x[:most] + " ..." for x in why) for d, why in found.items() if why]
    by += [f"direction {d} not known, the record has no list of what blocks it" for d, why in found.items() if why is None]
    return " | ".join(by) or "in no direction"


def verdicts(record):
    """{(direction, name): verdict}, also of a record that is not complete, whose verdicts are provisional."""
    parts = [*record.get("directions", []), *record.get("finished directions", []), record.get("in progress")]
    return {(d["direction"], k): v.get("verdict", v.get("provisional verdict"))
            for d in parts if d for group in ("joining", "verdicts") for k, v in (d.get(group) or {}).items() if isinstance(v, dict)}


def otherwise(part, full):
    """What the partial record had decided and the full one gives otherwise. What was still open or UNKNOWN is no difference."""
    full = verdicts(full)
    return [f"direction {d} {k}: {v} in the partial record, {full.get((d, k))} in the full one"
            for (d, k), v in verdicts(part).items() if v not in (None, "UNKNOWN", "BLOCKED") and v != full.get((d, k))]


class Run:
    def __init__(self, where, jobs, judge, tree, side_by_side=MOST, command=COMMAND, kernel=kernel_log, swaps=swap, lock=LOCK, patience=10,
                 retry=300):
        self.where, self.jobs, self.judge, self.tree = os.path.abspath(where), jobs, os.path.abspath(judge), tree
        self.side_by_side, self.command, self.kernel, self.swaps = side_by_side, command, kernel, swaps
        self.lock, self.patience = lock, patience               # seconds to wait for a line of the kernel log
        self.retry, self.unsaved = retry, None                  # seconds to try again if the kernel log cannot be read; the last failure
        self.running = {}                                       # pid: its attempt and its process

    # what may stop a start

    def check(self):
        if not 1 <= self.side_by_side <= MOST:
            raise Refused(f"{self.side_by_side} judges side by side: 1 to {MOST} are allowed")
        names = [j["name"] for j in self.jobs]
        if len(set(names)) != len(names) or not all(re.fullmatch(r"[\w-]+", n) for n in names):
            raise Refused("the names of the jobs must differ, and have only letters, digits, _ and -")
        if there := self.swaps():
            raise Refused(f"swap is on: {there}")
        self.handle = open(self.lock, "a")
        try:
            fcntl.flock(self.handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Refused(f"another runner holds {self.lock}")
        self.commit = words("git", "rev-parse", "HEAD", cwd=self.judge)
        if (tree := words("git", "rev-parse", "HEAD^{tree}", cwd=self.judge)) != self.tree:
            raise Refused(f"the tree of the judge is {tree}, not {self.tree}")
        if changed := words("git", "status", "--porcelain", "--untracked-files=no", cwd=self.judge):
            raise Refused(f"the checkout of the judge has changes: {changed[:300]}")
        if more := [x for x in words("git", "ls-files", "--others", ".", cwd=self.judge).splitlines() if x.endswith(".py")]:
            raise Refused(f"the checkout of the judge has modules that git does not know: {more[:5]}")
        if "kernel" not in self.kernel(booted() - 60):          # better now than after a kill
            raise Refused("the kernel log is empty or cannot be read")
        self.sums = {j["name"]: inputs(j["map"]) for j in self.jobs}
        for name in names:
            for a in self.attempts(name):
                if (a["judge tree"], a["sha256"]) != (self.tree, self.sums[name]):
                    raise Refused(f"attempt {a['attempt']} of {name} had another judge or other inputs: take a new directory")
        for file in sorted(os.listdir(there) if os.path.isdir(there := os.path.join(self.where, "attempts")) else []):
            m = re.fullmatch(r"([\w-]+)\.(\d+)\.(json|log)", file)
            if m and m[1] in names and int(m[2]) > len(self.attempts(m[1])):
                raise Refused(f"{file} is there without an entry of its attempt: look at it, nothing is overwritten")

    def facts(self):
        out = {"machine": f"{platform.node()}, {os.cpu_count()} CPUs, {os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') // 1024 ** 2} MB",
               "system": platform.platform(), "python": sys.version.split()[0], "compiler": words("gcc", "--version").splitlines()[0]}
        for package in ("sympy", "pycparser"):
            try:
                out[package] = metadata.version(package)
            except metadata.PackageNotFoundError:
                out[package] = "not there"
        return out

    # attempts

    def base(self, name, n):
        return os.path.join(self.where, "attempts", f"{name}.{n}")

    def attempts(self, name):
        out = []
        while a := read(f"{self.base(name, len(out) + 1)}.run.json"):
            out.append(a)
        return out

    def keep(self, a):
        replace(f"{self.base(a['name'], a['attempt'])}.run.json", json.dumps(a, indent=1) + "\n")

    def begin(self, job, alone):
        name = job["name"]
        n = len(self.attempts(name)) + 1
        base = self.base(name, n)
        fill = {"python": sys.executable, "judge": self.judge, "map": os.path.abspath(job["map"]), "out": f"{base}.json", "base": base}
        command = [re.sub(r"\{(\w+)\}", lambda m: fill[m[1]], x) for x in self.command]
        now, beside = time.time(), 1 if alone else self.side_by_side
        a = {"name": name, "attempt": n, "state": RUNS, ALONE: alone, "command": command, "judges side by side": beside,
             "judge commit": self.commit, "judge tree": self.tree, "sha256": self.sums[name], **self.versions,
             "begin": stamp(now), "begin_s": now, "load at begin": os.getloadavg(), "swap": []}
        self.keep(a)                                            # before the judge exists: a stop of the machine leaves this entry
        with open(f"{base}.log", "x") as log:
            p = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=self.where, preexec_fn=with_runner,
                                 env={**os.environ, "JUDGE_JOBS": str(beside), "PYTHONDONTWRITEBYTECODE": "1"})
        a["pid"] = p.pid
        self.keep(a)
        self.running[p.pid] = a, p
        self.say(f"begin {name} attempt {n} pid {p.pid} load {a['load at begin'][0]:.1f}{', alone' if alone else ''}")

    def end(self, pid, status, used):
        a, p = self.running.pop(pid)
        code = p.returncode = os.waitstatus_to_exitcode(status)
        now = time.time()
        a.update({"end": stamp(now), "seconds": round(now - a["begin_s"], 1), "cpu_seconds": round(used.ru_utime + used.ru_stime, 1),
                  "load at end": os.getloadavg(), "peak_resident_kb": used.ru_maxrss, "exit code": code if code >= 0 else None,
                  "signal": signal.Signals(-code).name if code < 0 else None, "reason": None})
        if code < 0:
            self.killed(a, a["signal"], self.patience if -code == signal.SIGKILL else 0)
        else:
            base = self.base(a["name"], a["attempt"])
            whole = (read(f"{base}.json") or {}).get("complete") is True
            a["state"] = FINISHED if whole and code == 0 else FAILED
            if a["state"] == FAILED:
                a["reason"] = f"the judge ended with exit code {code} and {'a' if whole else 'no'} complete record: {last_line(f'{base}.log')}"
        self.keep(a)
        self.say(f"end {a['name']} attempt {a['attempt']} {a['state']} exit {a['exit code']} signal {a['signal']} {a['seconds']} s, "
                 f"{a['peak_resident_kb'] // 1024} MB{': ' + a['reason'] if a['reason'] else ''}")

    def killed(self, a, by, patience=0):
        """The entry of an attempt that a signal ended. The kernel's line may come a moment later than the end."""
        now = time.time()
        while True:
            try:
                found, unread = killed_by_kernel(a["pid"], self.kernel(a["begin_s"])), None
            except Refused as e:
                found, unread = None, str(e)
            if found or time.time() >= now + (self.retry if unread else patience):
                return self.judged_killed(a, by, found, unread)
            time.sleep(min(1, self.retry if unread else patience))

    def judged_killed(self, a, by, found, unread=None):
        size = found and found["resident_kb"]
        a.update({"state": KILLED, "kernel": found, "one rerun": size is not None and size < SMALL and not a[ALONE]})
        a["reason"] = (f"killed by {by}, and the kernel log could not be read: {unread}" if unread else
                       f"killed by {by}, and the kernel log shows no out-of-memory kill of it" if not found else
                       "out-of-memory kill, the kernel log has no resident size" if size is None else
                       f"out-of-memory kill with {size} kB resident, {'below' if size < SMALL else 'not below'} the {SMALL} kB of the judge's limit")

    def left_over(self):
        """Entries without an end: the runner ended before the judge. Nothing runs yet, so an unreadable kernel log is refused."""
        for job in self.jobs:
            for a in self.attempts(job["name"]):
                if a["state"] != RUNS:
                    continue
                self.begun = min(self.begun, a["begin_s"])      # the kernel log of that time is kept too
                if found := a.get("pid") and killed_by_kernel(a["pid"], self.kernel(a["begin_s"])):
                    self.judged_killed(a, "SIGKILL", found)
                else:
                    a.update({"state": CUT, "reason": "the runner ended before the judge did; found at the next start"})
                a["found"] = stamp(time.time())
                self.keep(a)
                self.say(f"found {a['name']} attempt {a['attempt']} without an end: {a['state']}: {a['reason']}")

    def next_of(self, name):
        """None if the file has ended or runs, else whether its next attempt is the one alone."""
        tried = self.attempts(name)
        done = [a for a in tried if a["state"] != CUT]
        if len(tried) - len(done) >= CUTS:
            return None
        if not done:
            return False
        return True if done[-1].get("one rerun") else None

    # the run

    def say(self, text):
        line = f"{stamp(time.time())} {text}"
        print(line, flush=True)
        with open(os.path.join(self.where, "progress"), "a") as f:
            f.write(line + "\n")

    def go(self):
        self.check()
        for x in ("attempts", "kernel"):
            os.makedirs(os.path.join(self.where, x), exist_ok=True)
        self.versions, self.started = self.facts(), time.time()
        self.begun = self.started
        self.say(f"the runner starts: {len(self.jobs)} files, {self.side_by_side} side by side, judge {self.commit} tree {self.tree}")
        self.left_over()
        stopped = None
        for alone in (False, True):                             # the reruns come when nothing else runs
            waiting = [j for j in self.jobs if self.next_of(j["name"]) is alone]
            while self.running or (waiting and not stopped):
                while waiting and not stopped and len(self.running) < (1 if alone else self.side_by_side):
                    try:
                        there = self.swaps()
                    except Refused as e:                        # no reason to end the judges that run
                        there = str(e)
                    if there:
                        stopped = f"swap appeared, no other file is begun: {there}"
                        self.say(stopped)
                    else:
                        self.begin(waiting.pop(0), alone)
                        self.summary()
                if self.running:
                    self.end(*os.wait4(-1, 0))
                    self.summary()
        self.say("the runner ends: " + (stopped or "every file has ended"))
        until = time.time() + self.retry
        self.summary()
        while self.unsaved and time.time() < until:
            time.sleep(min(1, self.retry))
            self.summary()
        return 3 if stopped else 0

    def summary(self):
        try:
            replace(os.path.join(self.where, "kernel", stamp(self.started).replace(":", "") + ".log"), self.kernel(self.begun) + "\n")
            self.unsaved = None
        except Refused as e:
            if not self.unsaved:
                self.say(f"the kernel log could not be read, the last saved one stays: {e}")
            self.unsaved = f"{stamp(time.time())}: {e}"
        files = {j["name"]: self.about(j["name"]) for j in self.jobs}
        replace(os.path.join(self.where, "summary.json"), json.dumps({"judge commit": self.commit, "judge tree": self.tree, "kernel log not saved": self.unsaved,
                                                                         "files": files}, indent=1) + "\n")
        lines = [f"judge {self.commit} tree {self.tree}"] + ([f"the kernel log could not be read, {self.unsaved}"] if self.unsaved else [])
        for name, x in files.items():
            lines.append(f"{name}: {x['state']} ({', '.join(x['attempts']) or 'no attempt'})" + (f": {x['why']}" if "why" in x else ""))
            lines += [f"    {BLOCKED}: {blocked_line(x[BLOCKED])}"] if BLOCKED in x else []
            lines += [f"    {k}: {x[k]}" for k in (CUT_OFF, OTHERWISE, "rerun alone", NO_MEMORY, SAFETY) if x.get(k)]
        replace(os.path.join(self.where, "summary.txt"), "\n".join(lines) + "\n")

    def about(self, name):
        tried = self.attempts(name)
        if not tried:
            return {"state": "not begun", "attempts": []}
        last, ahead = tried[-1], self.next_of(name)
        x = {"state": last["state"], "attempts": [f"{a['attempt']}: {a['state']}" for a in tried]}
        cut = [a for a in tried if a["state"] == CUT]
        if last["state"] == FINISHED:
            record = f"{self.base(name, last['attempt'])}.json"
            full = read(record)
            x |= {"record": os.path.relpath(record, self.where), BLOCKED: blocked(full), **named(full)}
            if other := [f"attempt {a['attempt']}, {y}" for a in cut for y in otherwise(read(f"{self.base(name, a['attempt'])}.json") or {}, full)]:
                x[OTHERWISE] = other
        elif ahead is not None:
            x["state"] = "waits for its rerun alone" if ahead else "cut off, waits for its new start"
        elif last["state"] != RUNS:
            x |= {"state": "no complete record", "why": f"cut off {len(cut)} times, no further attempt" if last["state"] == CUT else last["reason"]}
        if cut:
            x[CUT_OFF] = [f"attempt {a['attempt']}, begun {a['begin']}, found {a['found']}" for a in cut]
            x["partial records"] = [f"attempts/{name}.{a['attempt']}.json" for a in cut if os.path.exists(f"{self.base(name, a['attempt'])}.json")]
        if again := [a for a in tried if a[ALONE]]:
            x["rerun alone"] = f"attempt {again[-1]['attempt']}, after: {next(a['reason'] for a in tried if a.get('one rerun'))}"
        return x


def main(args):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("run_dir")
    p.add_argument("jobs")
    p.add_argument("--judge", required=True)
    p.add_argument("--tree", required=True)
    p.add_argument("--side-by-side", type=int, default=MOST)
    p.add_argument("--command", type=json.loads, default=COMMAND)
    a = p.parse_args(args)
    try:
        with open(a.jobs) as f:
            jobs = json.load(f)
        return Run(a.run_dir, jobs, a.judge, a.tree, a.side_by_side, a.command).go()
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
