"""Run from the repository root using the system Python via uv."""
import argparse
import hashlib
import json
import os
import resource
import select
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

import oracle

HERE = Path("research/phocus-comparison")
SCRATCH = HERE / ".scratch"
PHOCUS = "0f3d7485fb59e7f5866fa4b425f88213e8e1614d"
NUMSPEC = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
SPEC = "schemes/burgers-lax-friedrichs.json"
SIDES = ("phocus", "numspec")
MODES = ("dirichlet", "periodic")
SECONDS = 120


def plan():
    for rep in (1, 2):
        for i, mode in enumerate(MODES):
            for side in (SIDES if (rep+i) % 2 else SIDES[::-1]):
                yield dict(rep=rep, mode=mode, side=side, updates=5,
                           questions=8-i, id=f"{rep}-{mode}-{side}")


def verify_tree(repo, commit, paths, root):
    # Compare the actual bytes mounted, including checks for extra importable files.
    listing = subprocess.check_output(["git", "-C", repo, "ls-tree", "-rz", "-r",
                                       commit, "--", *paths])
    expected = set()
    for item in listing.rstrip(b"\0").split(b"\0"):
        meta, name = item.split(b"\t", 1)
        _, kind, oid = meta.split()
        path = root / name.decode()
        content = path.read_bytes()
        blob = b"blob %d\0" % len(content) + content
        if kind != b"blob" or hashlib.sha1(blob).hexdigest().encode() != oid:
            raise ValueError("source mismatch", name)
        expected.add(path)
    actual = set()
    for p in paths:
        directory = root / p
        if directory.is_file():
            directory = directory.parent
        for path in directory.rglob("*"):
            if ".git" in path.relative_to(root).parts:
                continue
            if path.is_symlink():
                raise ValueError("source symlink")
            if not path.is_dir():
                actual.add(path)
    if actual != expected:
        raise ValueError("source file set changed")


def setup():
    ph = SCRATCH / "Phocus"
    if subprocess.check_output(["git", "-C", ph, "rev-parse", "HEAD"]).strip().decode() != PHOCUS:
        raise ValueError("checkout mismatch")
    verify_tree(ph, PHOCUS, ["."], ph)
    verify_tree(".", NUMSPEC, ["physverify", SPEC], SCRATCH)


def sandbox(script, *args):
    cpu = min(os.sched_getaffinity(0))
    cmd = ["taskset", "-c", str(cpu), "prlimit", "--as=2147483648", "--cpu=120", "--",
           "bwrap", "--unshare-all", "--die-with-parent", "--ro-bind", "/usr", "/usr",
           "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
           "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--chdir", "/tmp",
           "--ro-bind", "/etc/fonts", "/etc/fonts", "--dir", "/src/lean/build_certs"]
    for name in ("env", "Phocus", "physverify", "schemes", "adapter.py",
                 "preflight.py", "pilot.py", "wheels.txt"):
        base = HERE if name.endswith((".py", ".txt")) else SCRATCH
        cmd.extend(["--ro-bind", str(base/name), "/src/"+name])
    return cmd + ["/src/env/bin/python", "-IB", "/src/"+script, *args]


ENV = dict(PATH="/usr/bin:/bin", HOME="/tmp", MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1",
           MKL_NUM_THREADS="1", OMP_NUM_THREADS="1", BLIS_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")


def bounded(cmd, stem, payload, timeout=SECONDS):
    """Linux pidfd readiness gives a deadline without reaping before wait4."""
    stdin, stdout, stderr = [stem.with_suffix(s) for s in (".in", ".out", ".err")]
    stdin.write_text(json.dumps(payload))
    with stdin.open("rb") as src, stdout.open("xb") as out, stderr.open("xb") as err:
        before = time.perf_counter()
        with subprocess.Popen(cmd, env=ENV, stdin=src, stdout=out, stderr=err,
                              start_new_session=True) as proc:
            fd = os.pidfd_open(proc.pid)
            try:
                remaining = max(0, timeout - (time.perf_counter() - before))
                expired = not select.select([fd], [], [], remaining)[0]
                if expired:
                    os.killpg(proc.pid, signal.SIGKILL)
                _, status, usage = os.wait4(proc.pid, 0)
                code = proc.returncode = os.waitstatus_to_exitcode(status)
            finally:
                os.close(fd)
        wall = time.perf_counter() - before
    state = {0: "ok", 70: "memory", 71: "unsupported", 72: "translation"}.get(code, "error")
    return dict(state="timeout" if expired else state, exit=code, wall_s=wall,
                cpu_s=usage.ru_utime + usage.ru_stime, peak_kib=usage.ru_maxrss,
                input_bytes=stdin.stat().st_size, output_bytes=stdout.stat().st_size,
                error_bytes=stderr.stat().st_size)


def save(path, obj):
    path.write_text(json.dumps(obj, default=str, allow_nan=False, indent=2) + "\n")


def measure(costs, key, fn, *args):
    wall, cpu = time.perf_counter(), time.process_time()
    try:
        return fn(*args)
    finally:
        costs[key] = dict(wall_s=time.perf_counter()-wall, cpu_s=time.process_time()-cpu,
                          parent_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def prepare(directory):
    setup()
    return bounded(sandbox("preflight.py"), directory/"translation", {})


def construct(mode):
    return oracle.targets(oracle.corners(oracle.product(), mode), mode)


def audit(stem, item, queries):
    data = json.loads(stem.with_suffix(".out").read_text())
    report = oracle.validate(data, item["mode"], item["side"], queries)
    save(stem.with_suffix(".validation"), report)
    return dict(answers={q: ans["status"] for q, ans in data["answers"].items()},
                discrepancies=report["discrepancies"],
                undercoverage_sites=len(report["undercoverage"]))


def attempt(directory, item, queries):
    stem = directory/item["id"]
    record = dict(item)
    try:
        cmd = sandbox("adapter.py", item["side"], item["mode"])
        record.update(bounded(cmd, stem, queries))
        if record["state"] == "ok":
            record.update(measure(record, "validation", audit, stem, item, queries))
            if record["discrepancies"]:
                record["state"] = "discrepancy"
    except Exception as exc:
        record.update(state="invalid" if record.get("exit") == 0 else "error", error=repr(exc))
    return record


def summary(records):
    """Joint support includes unknowns. Keep distinct strengths in each pair."""
    groups = {}
    for left, right in zip(records[::2], records[1::2], strict=True):
        pair = {r["side"]: r for r in (left, right)}
        for label, count in (("J", int(left["mode"] == "dirichlet")),
                             ("sensitivity", 6), ("envelope", 1)):
            stats = groups.setdefault(label, dict(planned_pairs=0, supported_pairs=0,
                                                  phocus=Counter(), numspec=Counter(),
                                                  joint_evidence=Counter()))
            stats["planned_pairs"] += count
            for side, r in pair.items():
                if r["state"] != "ok":
                    stats[side][r["state"]] += count
                    continue
                for q, status in r["answers"].items():
                    if (q if q in ("J", "envelope") else "sensitivity") == label:
                        stats[side][status] += 1
                        if side == "phocus" and pair["numspec"]["state"] == "ok":
                            stats["supported_pairs"] += 1
                            other = pair["numspec"]["answers"][q]
                            stats["joint_evidence"][f"{status}/{other}"] += 1
    return dict(attempts=Counter(r["state"] for r in records),
                failures=sum(r["state"] != "ok" for r in records), questions=groups)


def compare():
    os.umask(0o077)
    SCRATCH.mkdir(exist_ok=True)
    directory = Path(tempfile.mkdtemp(dir=SCRATCH, prefix="private-"))
    costs = dict(phocus=PHOCUS, numspec=NUMSPEC, cpu=min(os.sched_getaffinity(0)),
                 lock_sha256=hashlib.sha256((HERE/"wheels.txt").read_bytes()).hexdigest())
    records = []
    try:
        costs["translation"] = measure(costs, "setup", prepare, directory)
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        costs["setup"]["child_cpu_s"] = usage.ru_utime + usage.ru_stime
        if costs["translation"]["state"] != "ok":
            raise RuntimeError("translation preflight failed")
        queries = {m: measure(costs, m, construct, m) for m in MODES}
    except Exception as exc:
        costs["error"] = repr(exc)
        records = [dict(item, state="setup") for item in plan()]
    save(directory/"setup.json", costs)
    if not records:
        for item in plan():
            records.append(attempt(directory, item, queries[item["mode"]]))
            save(directory/"attempts.json", records)
    totals = summary(records)
    save(directory/"attempts.json", records)
    save(directory/"counts.json", totals)
    print(directory)
    return int(totals["failures"] > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "smoke", "compare"])
    action = parser.parse_args().action
    if action == "plan":
        print(json.dumps(list(plan()), indent=2))
    elif action == "smoke":
        setup()
        subprocess.run(sandbox("preflight.py", "smoke"), env=ENV, timeout=SECONDS, check=True)
    else:
        return compare()


if __name__ == "__main__":
    sys.exit(main())
