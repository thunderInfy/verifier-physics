"""The nesting probes re-timed, before and after the normal form is kept across calls (nesting_after2.json).

usage: uv run python benchmark/differential/fix1/nesting_after2.py [--before-rev REV] [--state <jsonl>]
       # about 20 to 40 minutes; REV defaults to 75a37a8 (main before the change)

nesting_after.py (nesting_after.json) ran the probes of nesting_bound.py (abs, min, max and minmod nested d deep,
and the sweep's balanced minmod tree, on the 8 carriers of the no-answer sweep, each in its own subprocess with
10 s and 2 GiB) and recorded outcomes only; minmod 7 deep as a numerical flux took about 7.5 s of the 10. This
script runs the same probes, and depth 8 as well, on two copies of physverify/ made in a temporary directory:
`before` (physverify/ of REV, from git archive) and `after` (physverify/ of this working tree), each with
limits.MAX_PIECEWISE_DEPTH set to 8 in the copy only, so that no probe of depth 8 is refused for its depth.
The seconds of a probe are counted as the sweep counts them: from the child's `ready` line (the end of its
imports) to its `result` line; a probe without an answer in 10 s has no seconds (null). The repository's bound
is not changed by this script (it stays 7: raising it is a separate decision).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nesting_bound as B  # noqa: E402

S = B.S
ROOT = B.ROOT
OUT = HERE / "nesting_after2.json"
DEPTHS = (*B.DEPTHS, 8)
TREES = ("before", "after")


def inputs():
    for d in DEPTHS:
        for f in B.FUNCTIONS:
            yield d, f, B.nested(f, d)
    yield 3, "minmod (balanced: 7 minmods)", B.BALANCED


def _bound_8(tree: Path) -> None:
    path = tree / "physverify" / "limits.py"
    text, n = re.subn(r"^MAX_PIECEWISE_DEPTH = \d+", "MAX_PIECEWISE_DEPTH = 8", path.read_text(), flags=re.M)
    assert n == 1, "MAX_PIECEWISE_DEPTH not found"
    path.write_text(text)


def make_trees(rev: str, tmp: Path) -> dict[str, Path]:
    before, after = tmp / "before", tmp / "after"
    before.mkdir()
    archive = subprocess.run(["git", "-C", str(ROOT), "archive", rev, "physverify"], check=True,
                             capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(before)], input=archive, check=True)
    after.mkdir()
    subprocess.run(["cp", "-r", str(ROOT / "physverify"), str(after / "physverify")], check=True)
    for tree in (before, after):
        for cache in (tree / "physverify").rglob("__pycache__"):
            subprocess.run(["rm", "-rf", str(cache)], check=True)
        _bound_8(tree)
        (tree / "lean").mkdir()                          # lean_backend makes lean/build_certs at import
    return {"before": before, "after": after}


def timed_probe(tree: Path, carrier: str, text: str) -> dict:
    """S.probe, with the seconds from the child's `ready` line to its `result` line."""
    marks: dict = {}
    line = S._line

    def _line(p, seconds):
        got = line(p, seconds)
        if got and got.startswith("ready "):
            marks["ready"] = time.monotonic()
        elif got and got.startswith("result "):
            marks["result"] = time.monotonic()
        return got

    S._line = _line
    try:
        out = S.probe(tree, carrier, text)
    finally:
        S._line = line
    seconds = marks["result"] - marks["ready"] if "result" in marks and "ready" in marks else None
    return {"outcome": out["outcome"], "seconds": None if seconds is None else round(seconds, 2)}


def main(argv: list[str]) -> int:
    rev = argv[argv.index("--before-rev") + 1] if "--before-rev" in argv else "75a37a8"
    state = Path(argv[argv.index("--state") + 1]) if "--state" in argv else None
    done = {}
    if state and state.is_file():
        for row in map(json.loads, state.read_text().splitlines()):
            done[row["tree"], row["carrier"], row["input"]] = row["result"]
    rows = []
    with tempfile.TemporaryDirectory(prefix="nesting-after2-") as tmp:
        trees = make_trees(rev, Path(tmp))
        for d, f, text in inputs():
            for carrier in S.CARRIERS:
                row = {"depth": d, "function": f, "input": text, "carrier": carrier}
                for name in TREES:
                    if (name, carrier, text) not in done:
                        done[name, carrier, text] = timed_probe(trees[name], carrier, text)
                        if state:
                            with state.open("a") as fh:
                                fh.write(json.dumps({"tree": name, "carrier": carrier, "input": text,
                                                     "result": done[name, carrier, text]}) + "\n")
                    r = done[name, carrier, text]
                    row[name] = {**r, "kind": S.kind(r["outcome"])}
                print(d, f, carrier, row["before"]["seconds"], row["after"]["seconds"],
                      row["after"]["outcome"][:60], flush=True)
                rows.append(row)
    ok = lambda r: r["kind"] in ("answer", "refusal")
    chains = [r for r in rows if r["function"] in B.FUNCTIONS]

    def slowest(rs, name):
        s = [r[name]["seconds"] for r in rs]
        return None if any(x is None for x in s) else max(s, default=None)

    table = {str(d): {"probes": sum(r["depth"] == d for r in chains),
                      **{f"no verdict {n}": sum(r["depth"] == d and not ok(r[n]) for r in chains) for n in TREES},
                      **{f"slowest seconds {n}": slowest([r for r in chains if r["depth"] == d], n) for n in TREES}}
             for d in DEPTHS}
    minmod_flux = {str(r["depth"]): {n: r[n]["seconds"] for n in TREES} for r in chains
                   if r["function"] == "minmod" and r["carrier"] == "scheme, scheme.numerical_flux"}
    balanced = [r for r in rows if r["function"] not in B.FUNCTIONS]
    OUT.write_text(json.dumps({
        "about": "nesting_after2.py (never edited by hand): the probes of nesting_after.json and depth 8, each as the "
                 "no-answer sweep runs it (10 s, 2 GiB), timed from the end of the child's imports to its result, "
                 f"on physverify/ of {rev} (before) and of the working tree (after), both with the depth bound at 8 "
                 "in the copy only. seconds null = no answer in 10 s.",
        "limits": {"wall_seconds": S.WALL, "address_space_bytes": S.MEMORY},
        "before_rev": rev, "depths": list(DEPTHS), "functions": list(B.FUNCTIONS),
        "by_depth": table,
        "minmod_as_numerical_flux_seconds": minmod_flux,
        "balanced_tree": {"input": B.BALANCED, "probes": len(balanced),
                          **{f"no verdict {n}": sum(not ok(r[n]) for r in balanced) for n in TREES},
                          **{f"slowest seconds {n}": slowest(balanced, n) for n in TREES}},
        "outcomes_differ": [{"input": r["input"], "carrier": r["carrier"], "before": r["before"]["outcome"],
                             "after": r["after"]["outcome"]}
                            for r in rows if ok(r["before"]) and r["before"]["outcome"] != r["after"]["outcome"]],
        "probes": rows}, indent=1) + "\n")
    print(json.dumps({"by_depth": table, "minmod_as_numerical_flux_seconds": minmod_flux}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
