"""Expand the completed pilot with the frozen standard-library checks only."""

import argparse
from fractions import Fraction as Q
import sys

import diagnostics
import evidence
import plan
from protocol import HERE, LIMIT, decode, digest, encode, inputs, require
import report
import runner

ARCHIVE_SHA256 = "326433d107c70bafba9de4596f360d88bac50181546839c1d7ba0b5ffb59727d"


def load():
    data = (HERE / "paired.json").read_bytes()
    require(digest(data) == ARCHIVE_SHA256, "archive digest")
    return decode(data)


def binary(x):
    return Q.from_float(float(Q(x)))


def rounded(data, errors):
    def cast(row):
        return [binary(x) for x in row]

    rows = data["A"] + [data["b"]]
    floats = list(map(cast, rows))
    delta = [[y-Q(x) for x, y in zip(a, b, strict=True)] for a, b in zip(rows, floats)]
    require(encode([delta[:-1], delta[-1]]) == encode(errors), "input conversion")
    return dict(A=floats[:-1], b=floats[-1])


def point(value, data, floats, comparisons):
    r = Q(value["r"])
    cast = binary(r)
    require(value["origin"] is (r == 0) and value["cast_error"] == str(cast-r), "radius cast")
    result = dict(value, **comparisons)
    for key, tableau, radius in (("exact", data, r), ("rounded", floats, cast)):
        full, _ = diagnostics.describe(tableau, radius)
        require(value[key] == dict(vP=full["vP"], vB=full["vB"]), "point predicates")
        result[key] = full
    return result


def expand(archive, ledger, jobs, cases, floats):
    for packed, expected in zip(archive[ledger], jobs, strict=True):
        cost = dict(zip(archive["columns"], packed, strict=True))
        job = cost.pop("job")
        side, name = expected["side"], expected["case"]
        phases = archive["phase_columns"][side]
        cost["phase_ns"] = dict(zip(phases, cost["phase_ns"], strict=True))
        cost.update(archive["constant_cost"])
        value = archive["returns"][cost.pop("return")]
        if side == "point":
            value = point(value, cases[name], floats[name], archive["point_comparisons"])
        row = dict(archive["common"], job=job, cost=cost, result=value)
        runner.validate(row, expected)
        require(row["status"] == "ok", "incomplete attempt")
        yield row


def ledger(header, rows, trailer):
    require(trailer["records"] == len(rows), "record count")
    return b"".join(encode(row) + b"\n" for row in [header, *rows, trailer])


def reconstruct(archive):
    meta, files = archive["freeze"], archive["files"]
    lines = [meta["date"], meta["revision"], meta["tree"]]
    lines.extend(f"{h}  {name}" for name, h in files.items())
    outputs = {"ssp-primary.freeze": ("\n".join(lines) + "\n").encode()}
    hashes = archive["sha256"]
    require(digest(outputs["ssp-primary.freeze"]) == hashes["ssp-primary.freeze"], "freeze")
    for name, h in files.items():
        require(digest((HERE / name).read_bytes()) == h, name)

    cases = inputs()
    preflight = archive["preflight"]
    errors = preflight["result"]["conversion_errors"]
    floats = {n: rounded(data, errors[n]) for n, data in cases.items()}
    raw = list(expand(archive, "raw", plan.schedule(cases, False), cases, floats))
    checks = list(expand(archive, "replay", runner.replays(raw), cases, floats))
    for row in checks:
        job = row["job"]
        result = raw[job["source_index"]]["result"]
        proof = evidence.check(cases[job["case"]], result)
        require(encode(proof) == encode(row["result"]), "replay disagreement")
        require(proof["status"] == "proved", "unproved bound")

    common = dict(code=runner.source(), limit_s=LIMIT)
    header = dict(common, preflight=preflight, smoke=False)
    trailer, end = archive["raw_trailer"], archive["replay_trailer"]
    outputs["raw.jsonl"] = ledger(header, raw, trailer)
    link = dict(common, raw_sha256=digest(outputs["raw.jsonl"]))
    outputs["replay.jsonl"] = ledger(link, checks, end)
    summary = report.summary(header, raw, checks, trailer, end)
    for case in summary["cases"].values():
        require(case["generation"][0]["matches"] == [True]*4, "generation digest")
    outputs["summary.json"] = encode(summary) + b"\n"
    for name, data in outputs.items():
        require(digest(data) == hashes[name], name + " digest")
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", choices=("raw.jsonl", "replay.jsonl", "summary.json"))
    args = parser.parse_args()
    outputs = reconstruct(load())
    if args.output:
        sys.stdout.buffer.write(outputs[args.output])
    else:
        for name, data in outputs.items():
            print(digest(data), name)
