"""Explicit prepare, run and solver-free replay commands."""

import argparse
import json
import os
from pathlib import Path
import platform
import sys
import time

import attempt
from cohort import PINS, digest, environment, prepare, pretty, require, timed
import evidence


def write(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def projections(folder, inputs, queries):
    folder.mkdir()
    write(folder / "input.json", inputs)
    write(folder / "queries.json", queries)


def cpu_info():
    model = next((line.partition(":")[2].strip() for line in
                  Path("/proc/cpuinfo").read_text().splitlines()
                  if line.startswith("model name")), platform.machine())
    return dict(model=model, logical_cpu=min(os.sched_getaffinity(0)),
                cache="uncontrolled, no flush", contention="uncontrolled",
                load1_start=os.getloadavg()[0])


def collect(folder, queries):
    rows = []
    with (folder / "attempts.jsonl").open("xb") as log:
        for q, name in attempt.schedule(json.loads(queries)):
            raw = attempt.attempt(q, name)
            log.write(log_bytes([raw]))
            log.flush()
            os.fsync(log.fileno())
            rows.append(raw)
    return rows


def analyze(times, inputs, queries, rows):
    cases = timed(times, "check", evidence.evaluate, inputs, queries, rows)
    return timed(times, "compare", lambda: evidence.report(cases, rows, evidence.historical()))


def log_bytes(rows):
    return b"".join((json.dumps(r) + "\n").encode() for r in rows)


def bindings(inputs, queries):
    return dict(protocol=1, pins=PINS, wheels=attempt.VERSIONS,
                count=sum(1 for _ in attempt.schedule(json.loads(queries))),
                input_sha256=digest(inputs), queries_sha256=digest(queries))


def run(folder):
    start, parent = time.monotonic_ns(), time.process_time_ns()
    environment()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    os.close(os.pidfd_open(os.getpid()))  # Require pidfd support before any attempt.
    attempt.versions()
    cpu = cpu_info()
    times = {}
    inputs, queries = prepare(times)
    projections(folder, inputs, queries)
    rows = timed(times, "collect", collect, folder, queries)
    result = analyze(times, inputs, queries, rows)
    write(folder / "report.json", pretty(result))
    record = bindings(inputs, queries)
    raw = (folder / "attempts.jsonl").read_bytes()
    require(raw == log_bytes(rows), "log changed during run")
    record.update(attempts_sha256=digest(raw), report_sha256=digest(pretty(result)))
    cpu["load1_end"] = os.getloadavg()[0]
    record.update(cpu=cpu, python=platform.python_version(), phases=times,
                  total_wall_ns=time.monotonic_ns() - start,
                  total_cpu_ns=time.process_time_ns() - parent + sum(r["cpu_ns"] or 0 for r in rows))
    data = pretty(record)
    write(folder / "manifest.json", data)
    write(folder / "manifest.sha256", (digest(data) + "\n").encode())
    return result["summary"]


def replay(folder):
    times = {}
    inputs, queries = prepare(times)
    data = (folder / "manifest.json").read_bytes()
    require((folder / "manifest.sha256").read_bytes() == (digest(data) + "\n").encode(),
            "manifest digest mismatch")
    manifest = json.loads(data)
    require(data == pretty(manifest) and manifest["python"].startswith("3.12."),
            "manifest format or Python mismatch")
    require((folder / "input.json").read_bytes() == inputs
            and (folder / "queries.json").read_bytes() == queries, "projection mismatch")
    for key, value in bindings(inputs, queries).items():
        require(pretty(manifest[key]) == pretty(value), f"manifest mismatch for {key}")
    raw = (folder / "attempts.jsonl").read_bytes()
    require(digest(raw) == manifest["attempts_sha256"], "attempt digest mismatch")
    rows = [json.loads(line) for line in raw.splitlines()]
    require(raw == log_bytes(rows) and len(rows) == manifest["count"], "invalid log")
    result = analyze(times, inputs, queries, rows)
    saved = (folder / "report.json").read_bytes()
    require(digest(saved) == manifest["report_sha256"] and saved == pretty(result),
            "report mismatch")
    return result["summary"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("prepare").add_argument("folder", nargs="?", type=Path)
    for name in ("run", "replay"):
        commands.add_parser(name).add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        inputs, queries = prepare({})
        if args.folder:
            projections(args.folder, inputs, queries)
        print("516 IDs, 38 selected, 36 supported, 2 unsupported")
        print(digest(inputs), "input.json")
        print(digest(queries), "queries.json")
    else:
        operation = run if args.command == "run" else replay
        print(json.dumps(operation(args.folder), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        # Do not echo local paths or untrusted file contents.
        sys.exit(str(exc) if type(exc) is ValueError else f"study failed ({type(exc).__name__})")
