"""Freeze the ordered formulas and solver texts. No decisions here."""

import hashlib
import json
from pathlib import Path
import sys
import time

import tvd_check
import tvd_encoder

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "benchmark/differential"
SEED = 20261201
PINS = {
    "results_full.json": "b479b6d0bde0ad4cae40934d86c523a3c89ecab901e523e9e1ea2fb201fcf0e3",
    "gen.py": "80607081556b7f3bffee6d3bf380e2dd129d0fb3aa6245d2fcf55278ebddb0da",
    "tvd_encoder.py": "7e4e855bd2ea2b45c68a0caa076cb43b5dea4e86febab2756ecd9a8e465a3c4d",
    "tvd_check.py": "e113b7284d3128b4bd1a10c9a4d3be95677205835b55ff41a3439301d6e45106",
    "input.json": "d8d7bece4e64fc81bb951074b3c06641c14e022a69bfec434e3e3a15b35ceee2",
    "queries.json": "494d56782dba6f1a139f53e963ae81b752ca31dc28e48e5c0e174ac4114268c1",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def environment():
    require(__debug__ and sys.version_info[:2] == (3, 12) and sys.platform == "linux",
            "use Linux Python 3.12 without optimization")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(name, data):
    require(digest(data) == PINS[name], f"SHA-256 mismatch for {name}")
    return data


def pretty(obj):
    return (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()


def index(rows):
    by_id = {r["id"]: r for r in rows}
    require(len(by_id) == len(rows) == 516 and all(type(i) is str for i in by_id),
            "expected 516 unique IDs")
    return by_id


def project(row, generated):
    kind, scheme = row["scheme"].split(": ", 1)
    label, bounds = row["claim"].split(" ", 1)
    spec = dict(pde={"flux": row["pde_flux"]}, params=row["params"],
                scheme={kind: scheme}, claims={label: json.loads(bounds)})
    require(generated["kind"] == row["kind"] and generated["purpose"] == row["purpose"]
            and generated["variant"] == row["variant"] and generated["spec"] == spec,
            f"generator mismatch for {row['id']}")
    return {k: row[k] for k in ("id", "pde_flux", "params", "scheme", "claim")}


def extract():
    data = pinned("results_full.json", (SOURCE / "results_full.json").read_bytes())
    code = pinned("gen.py", (SOURCE / "gen.py").read_bytes())
    # Execute exactly the verified bytes, bypassing import caches and __main__.
    gen = {"__name__": "fixed_generator"}
    exec(compile(code, "gen.py", "exec", dont_inherit=True), gen)
    archive = json.loads(data)
    require(archive["seed"] == gen["SEED"] == SEED, "seed mismatch")
    rows = archive["cases"]
    generated = index(gen["cases"](SEED))
    require(index(rows).keys() == generated.keys(), "generator ID mismatch")
    comparisons = [r for r in rows if r["purpose"] == "compare"]
    other = [r for r in comparisons if r["comparison"] != "agreement"]
    selected = [r for r in other if r["kind"] == "tvd_under_cfl"]
    require((len(comparisons), len(other), len(selected)) == (486, 58, 38),
            "selection drift")
    inputs = [project(r, generated[r["id"]]) for r in selected]
    return pinned("input.json", pretty(inputs))


def encode(inputs):
    return pretty([tvd_encoder.encode(row) for row in json.loads(inputs)])


def body(text):
    # Only the pinned encoder's one-command-per-line dialect is admitted.
    terminal = "(check-sat)\n"
    require(text.endswith(terminal) and text.count("check-sat") == 1, "bad check-sat")
    prefix = text[:-len(terminal)]
    for line in prefix.splitlines():
        require(line.startswith(("(set-logic ", "(declare-fun ", "(assert ", "(define-fun "))
                and line.endswith(")") and ";" not in line, "unexpected SMT command")
        depth = 0
        for char in line[:-1]:
            depth += (char == "(") - (char == ")")
            require(depth > 0, "unexpected SMT command boundary")
        require(depth == 1, "unbalanced SMT command")
    require(prefix.count("(declare-fun lam () Real)\n") == 1, "missing lam")
    return prefix.encode("ascii")


def validate(inputs, queries):
    supported = 0
    for row, q in zip(json.loads(inputs), json.loads(queries), strict=True):
        require(row["id"] == q["id"], "row mismatch")
        update, wide, domain = tvd_check.prepare(row)
        if wide:
            require(q["status"] == "unsupported" and "minmod" in q["reason"]
                    and "smtlib" not in q, "unexpected limiter encoding")
        else:
            require(q["status"] == "supported", "unexpected rejection")
            body(q["smtlib"])
            tvd_check.verify(q, domain, tvd_check.interpolate(update))
            supported += 1
    return supported


def timed(times, name, function, *args):
    start = time.monotonic_ns()
    cpu = time.process_time_ns()
    result = function(*args)
    times[name] = dict(wall_ns=time.monotonic_ns() - start,
                       cpu_ns=time.process_time_ns() - cpu)
    return result


def prepare(times):
    environment()
    for name in ("tvd_encoder.py", "tvd_check.py"):
        pinned(name, (HERE / name).read_bytes())
    inputs = timed(times, "extract", extract)
    queries = pinned("queries.json", timed(times, "encode", encode, inputs))
    require(timed(times, "validate", validate, inputs, queries) == 36, "support drift")
    return inputs, queries
