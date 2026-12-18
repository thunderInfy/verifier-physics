"""Private serial pilot. See RUNNER.md for commands and artifact semantics."""

import argparse
from collections import Counter
from pathlib import Path
import re
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import schedule
from process import attempt
from protocol import HERE, LIMIT, SCRATCH, decode, digest, encode, estimate, inputs, require


def preflight():
    row = attempt(dict(side="preflight"))
    if row["status"] != "ok":
        raise ValueError(f'preflight {row["status"]} in {row["last_phase"]} {row.get("error", "")}')
    return row


def source():
    files = ("cli.sh", "runner.py", "plan.py", "child.py", "protocol.py", "preflight.py",
             "process.py", "diagnostics.py", "evidence.py", "report.py", "probes.py", "pilot.py")
    return {name: digest((HERE/name).read_bytes()) for name in files}


def save(path, header, records, start):
    with path.open("xb") as f:
        f.write(encode(header)+b"\n")
        statuses = Counter()
        for item in records:
            statuses[item["status"]] += 1
            f.write(encode(item)+b"\n")
            f.flush()
        f.write(encode(dict(records=statuses.total(), elapsed_ns=time.perf_counter_ns()-start))+b"\n")
    checksum = digest(path.read_bytes())
    with path.with_suffix(".sha256").open("x") as f:
        print(checksum, file=f)
    print(path.name, dict(statuses), checksum)
    if statuses["rejected"]:
        raise ValueError("rejected evidence")


def run(folder, cases, smoke):
    start = time.perf_counter_ns()
    folder.mkdir(mode=0o700)
    header = dict(smoke=smoke, preflight=preflight(), code=source(), limit_s=LIMIT)

    def records():
        for job in schedule(cases, smoke):
            request = dict(side=job["side"], settings=job["settings"], data=cases[job["case"]])
            yield dict(job=job, **attempt(request))

    save(folder/"raw.jsonl", header, records(), start)


def replays(raw):
    for i, row in enumerate(raw):
        job = row["job"]
        if job["side"] == "numspec":
            yield dict(job, budget="replay", side="replay", source_index=i)


def replay(folder, cases, raw, checksum):
    start = time.perf_counter_ns()

    def records():
        for job in replays(raw):
            parent = raw[job["source_index"]]
            if parent["status"] != "ok":
                yield dict(job=job, status="missing")
            else:
                req = dict(side="replay", data=cases[job["case"]], evidence=parent["result"])
                yield dict(job=job, **attempt(req))

    save(folder/"replay.jsonl", dict(raw_sha256=checksum, code=source(), limit_s=LIMIT),
         records(), start)


def validate(row, job):
    require(encode(row["job"]) == encode(job), "unexpected schedule entry")
    side, status = job["side"], row["status"]
    if status == "missing":
        require(side == "replay" and set(row) == {"job", "status"}, "missing")
        return
    fields = {"job", "cost", "status", "last_phase"}
    c = row["cost"]
    require(set(c) == {"phase_ns", "input_bytes", "output_bytes", "stderr_bytes", "wall_ns",
                       "user_s", "system_s", "rss_kib", "exit"}, "cost fields")
    require(row["last_phase"] in c["phase_ns"] and sum(c["phase_ns"].values()) == c["wall_ns"]
            and all(type(x) is int and x >= 0 for x in
                    [c["input_bytes"], c["output_bytes"], c["stderr_bytes"], *c["phase_ns"].values()]),
            "phase accounting")
    if status != "spawn":
        require(type(c["exit"]) is int and type(c["rss_kib"]) is int and c["rss_kib"] >= 0
                and all(type(c[k]) is float and c[k] >= 0 for k in ("user_s", "system_s")), "usage")
    if status in ("timeout", "spawn", "exit", "transport"):
        require(set(row) == fields, "failure fields")
        return
    require(c["exit"] == 0 and 0 < c["wall_ns"] <= LIMIT*10**9, "completion")
    if status != "ok":
        require(set(row) == fields | {"error"} and type(row["error"]) is str and
                status in ("unsupported", "exception", "input-mismatch", "rejected"), "error fields")
        return
    value = row["result"]
    require(set(row) == fields | {"result"} and type(value) is dict
            and row["last_phase"] == "shutdown" and "serialize" in c["phase_ns"], "result fields")
    if side in ("nodepy", "numspec"):
        require("native" in c["phase_ns"], "native measurement")
    if side == "nodepy":
        number, = struct.unpack(">d", bytes.fromhex(value["bits"]))
        if value["integer"]:
            number = int(number)
        require(encode(estimate(number, job["settings"]["rmax"])) == encode(value), "estimate")
    elif side == "point":
        require(value["r"] == job["settings"]["r"] and set(value) ==
                {"r", "origin", "cast_error", "exact", "rounded", "native", "numspec", "nodepy_aux"},
                "point")
    elif side == "generation":
        require(set(value) == {"generation_ns", "result_sha256"} and
                re.fullmatch("[0-9a-f]{64}", value["result_sha256"]), "generation")
    elif side == "replay":
        proof = value["proof"]
        require(set(value) == {"proof", "certificate", "witness", "status"}
                and type(proof["lower"]) is bool and type(proof["upper"]) is bool
                and value["status"] == ("proved" if proof["lower"] and proof["upper"] else "unproved"),
                "proof fields")


def read(path):
    data = path.read_bytes()
    checksum = digest(data)
    require(path.with_suffix(".sha256").read_bytes() == (checksum+"\n").encode(), "file digest")
    header, *records, trailer = map(decode, data.splitlines())
    require(header["code"] == source() and header["limit_s"] == LIMIT and
            trailer["records"] == len(records) and type(trailer["elapsed_ns"]) is int, "ledger")
    return header, records, trailer, checksum


def load_run(folder, cases):
    header, rows, trailer, checksum = read(folder/"raw.jsonl")
    require(type(header["smoke"]) is bool and header["preflight"]["status"] == "ok", "header")
    for row, job in zip(rows, schedule(cases, header["smoke"]), strict=True):
        validate(row, job)
    return header, rows, trailer, checksum


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("dry", "preflight", "run", "replay", "summary", "test"):
        sub = commands.add_parser(action)
        if action in ("run", "replay", "summary"):
            sub.add_argument("label")
        if action in ("dry", "run"):
            sub.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    cases = inputs()
    if args.action == "test":
        import unittest
        unittest.main(module="test_runner", argv=["test"], verbosity=2)
    if args.action == "dry":
        jobs = list(schedule(cases, args.smoke))
        print(encode(dict(jobs=jobs, counts=Counter(j["budget"] for j in jobs),
                          replay_slots=len(list(replays([dict(job=j) for j in jobs]))))).decode())
    elif args.action == "preflight":
        print(encode(preflight()).decode())
    else:
        require(re.fullmatch("[a-z0-9][a-z0-9_-]{0,47}", args.label), "invalid label")
        folder = SCRATCH / args.label
        if args.action == "run":
            run(folder, cases, args.smoke)
            return
        header, raw, trailer, checksum = load_run(folder, cases)
        if args.action == "replay":
            replay(folder, cases, raw, checksum)
            return
        from report import summary
        link, checks, end, _ = read(folder/"replay.jsonl")
        require(link["raw_sha256"] == checksum, "replay source")
        for row, job in zip(checks, replays(raw), strict=True):
            validate(row, job)
            require((row["status"] == "missing") ==
                    (raw[job["source_index"]]["status"] != "ok"), "replay coverage")
        print(encode(summary(header, raw, checks, trailer, end)).decode())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, struct.error, ArithmeticError) as exc:
        sys.exit("Rejected pilot data or command (" + type(exc).__name__ + ")")
