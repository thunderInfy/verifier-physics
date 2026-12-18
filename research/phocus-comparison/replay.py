"""Verify the frozen batches and inspect their rational endpoints offline."""
import hashlib
import json
import math
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREEZE = "6ef724b8abf754144ce76c89e61b6bcd81a760f8281851e46c38945b2406b71a"
MANIFEST = "ccfbc1f91b96e078ec6db8cabcf78f4783140bd86e4805fd389ef25ef42c11d4"
WARNING = ("End-to-end CPU and peak RSS unavailable, including preflight. "
           "Preserve wait4 fields only for audit. Inner phase CPU exceeds "
           "reported process CPU in all eight attempts.")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_sources(record):
    p = record["provenance"]
    freeze = [p["frozen_utc"], p["commit"], p["tree"]]
    freeze.extend(f"{digest}  {name}" for name, digest in p["files"].items())
    require(sha(("\n".join(freeze) + "\n").encode()) == p["freeze_sha256"] == FREEZE,
            "freeze")
    for name, digest in p["files"].items():
        require(sha((HERE / name).read_bytes()) == digest, name)
    sums = "".join(f"{h}  raw/{f}\n" for f, h in sorted(record["originals"].items()))
    require(sha(sums.encode()) == p["manifest_sha256"] == MANIFEST, "manifest")


def wire(obj, pretty=False):
    return (json.dumps(obj, default=str, indent=2 if pretty else None,
                       allow_nan=False) + ("\n" if pretty else "")).encode()


def duration(value):
    require(type(value) is float and math.isfinite(value) and value >= 0, "duration")
    return value


def parent(cost):
    duration(cost["wall_s"])
    duration(cost["cpu_s"])
    require(cost["parent_peak_kib"] > 0, "parent cost")


def streams(files, stem, cost, stdin, stdout, stderr):
    require(cost["state"] == "ok" and cost["exit"] == 0, stem)
    duration(cost["wall_s"])
    duration(cost["cpu_s"])
    require(cost["peak_kib"] > 0, "raw resource fields")
    for ext, field, data in [(".in", "input", stdin), (".out", "output", stdout),
                             (".err", "error", stderr)]:
        require(cost[field + "_bytes"] == len(data), stem + ext + " length")
        files[stem + ext] = data


def phase_stream(phases, attempt):
    # Reconstruct only the known fixed banner and structured measurement lines.
    proof = attempt["side"] == "numspec"
    names = ["imports", "input", "adapter", "solve", "checking", "output"]
    if proof:
        names.insert(3, "proof")
    require(list(phases) == names, "phase order")
    wall = cpu = 0
    lines = []
    for name, pair in phases.items():
        elapsed, used = pair
        wall += duration(elapsed)
        cpu += duration(used)
        lines.append(wire({name: pair}) + b"\n")
    require(wall <= attempt["wall_s"] and cpu > attempt["cpu_s"], "phase accounting")
    if not proof:
        lines.insert(1, b"\nBurgers\n")
    return b"".join(lines)


def diagnostics(side, diag):
    if side == "numspec":
        require([(p["check"], p["status"]) for p in diag["proofs"]] ==
                [("consistency", "VERIFIED"), ("monotonicity", "VERIFIED")], "proofs")
    else:
        require(diag["cfl"] == "Safe" and Q(diag["tv_upper"]) > 0, "CFL or TV")


def replay(record):
    verify_sources(record)
    import oracle
    import runner  # only the frozen constants, plan and summary

    require(record["accounting"] == WARNING and
            record["phase_units"] == ["wall_s", "inner_cpu_s"], "accounting warning")
    setup, attempts, counts = (record[k] for k in ("setup", "attempts", "counts"))
    require((setup["phocus"], setup["numspec"], setup["lock_sha256"]) ==
            (runner.PHOCUS, runner.NUMSPEC, record["provenance"]["files"]["wheels.txt"]),
            "setup pins")
    for key in ("setup", *runner.MODES):
        parent(setup[key])
    duration(setup["setup"]["child_cpu_s"])
    require(setup["setup"]["wall_s"] >= setup["translation"]["wall_s"], "setup wall")
    files = {"setup.json": wire(setup, True), "attempts.json": wire(attempts, True),
             "counts.json": wire(counts, True)}
    streams(files, "translation", setup["translation"], b"{}",
            b"Versions and both synthetic boundary paths passed\n", b"")

    plan = list(runner.plan())
    require(list(record["phases"]) == [p["id"] for p in plan], "attempt phases")
    require(set(record["outputs"]) == {f"{p['mode']}-{p['side']}" for p in plan}, "outputs")
    findings = {}
    for planned, a in zip(plan, attempts, strict=True):
        require(all(a[k] == v for k, v in planned.items()), "plan")
        stem, mode, side = a["id"], a["mode"], a["side"]
        data = record["outputs"][f"{mode}-{side}"]
        exact = oracle.corners(oracle.product(), mode)
        queries = oracle.targets(exact, mode)
        diagnostics(side, data["diagnostics"])
        validation = oracle.validate(data, mode, side, queries)
        require(validation["discrepancies"] == a["discrepancies"] == [], "validation")
        require(len(validation["undercoverage"]) == a["undercoverage_sites"], "miss count")
        require(len(queries) == a["questions"] and
                {q: x["status"] for q, x in data["answers"].items()} == a["answers"],
                "answer summary")
        parent(a["validation"])
        files[stem + ".validation"] = wire(validation, True)
        streams(files, stem, a, wire(queries), wire(data) + b"\n",
                phase_stream(record["phases"][stem], a))
        if side == "phocus":
            findings[stem] = inspect_rows(data, exact, mode)

    require(counts == runner.summary(attempts), "counts")
    require(files.keys() == record["originals"].keys(), "file set")
    for name, content in files.items():
        require(sha(content) == record["originals"][name], name)
    return files, runner.summary(attempts[:4])["questions"], findings


def peak(row):
    value = max(b for _, b in row)
    site, = [i for i, (_, b) in enumerate(row) if b == value]
    return value, site


def misses(rows, reference):
    return [sum(a > l or b < h for (a, b), (l, h) in zip(row, ref, strict=True))
            for row, ref in zip(rows, reference, strict=True)]


def inspect_rows(data, exact, mode):
    import oracle

    rows = [[tuple(map(Q, cell)) for cell in row] for row in data["rows"]]
    stored = oracle.corners(rows[0], mode)  # post hoc independent product
    errors = {}
    for k in (1, 5):
        value, site = peak(rows[k])
        upper, index = peak(exact[k])
        require(site == index, "peak site")
        errors[k] = dict(site=site, exact=upper, reported=value, error=value-upper)
    slack = [(Q(cell[edge]), i, edge) for i, cell in enumerate(data["envelope_slack"])
             for edge in ("lower", "upper")]

    # Separate adaptive illustration. Never append to queries or counts.
    limit, site = peak(rows[1])
    require(all(Q(-1, 16) <= a <= b <= limit for a, b in rows[1]), "adaptive inclusion")
    adaptive = dict(limit=limit, site=site)
    for label, ref in [("specified", exact), ("stored_product", stored)]:
        upper, index = peak(ref[1])
        witness = oracle.evidence(ref, mode, [1, [["-1/16", str(limit)]]])
        require(index == site == 4 and witness["status"] == "violation" and
                witness["site"] == site and Q(witness["value"]) == upper > limit and
                witness["initial"] == [str(h) for _, h in ref[0]], "adaptive witness")
        adaptive[label + "_excess"] = upper - limit
    return dict(peaks=errors, misses=misses(rows, exact),
                slack_min=min(slack), slack_max=max(slack),
                post_hoc_product_misses=misses(rows, stored), post_hoc_limit=adaptive)


if __name__ == "__main__":
    archive = json.loads((HERE / "primary.json").read_bytes())
    originals, unique, results = replay(archive)
    print(WARNING)
    print(f"Verified {len(originals)} originals and {len(archive['attempts'])} attempts.")
    print(wire(dict(with_repeats=archive["counts"], distinct_questions=unique,
                    phocus=results), True).decode(), end="")
