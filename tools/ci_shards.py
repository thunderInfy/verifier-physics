"""Split the CI test files into N shards of about equal estimated time.

    python tools/ci_shards.py --shards 4 --index 0     # files of shard 0, one per line
    python tools/ci_shards.py --shards 4 --check       # per-shard count and seconds; fails unless a partition
    python tools/ci_shards.py --refresh junit.xml ...  # rewrite tests/ci_durations.json from pytest junit files

The files to split are the test files on disk (everything pytest would collect under tests/ except
tests/test_lean.py), not the keys of tests/ci_durations.json. A file missing from the JSON gets the median time,
so a new test file always lands in some shard. Assignment is greedy longest-first, ties broken by name, so the
output depends only on the files and the JSON.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
DURATIONS = TESTS / "ci_durations.json"
EXCLUDED = {"tests/test_lean.py"}  # needs Lean; CI runs without it (same as --ignore in the old single job)


def universe(tests: Path = TESTS) -> list[str]:
    """Every test file pytest collects under tests/ (default patterns test_*.py, *_test.py), minus EXCLUDED."""
    found = {p for pat in ("test_*.py", "*_test.py") for p in tests.rglob(pat)}
    rel = {p.relative_to(tests.parent).as_posix() for p in found}
    return sorted(rel - EXCLUDED)


def load_times(path: Path = DURATIONS) -> dict[str, float]:
    return json.loads(path.read_text()) if path.exists() else {}


def partition(files: list[str], times: dict[str, float], n: int) -> list[list[str]]:
    """Greedy LPT: longest file first (ties by name) onto the least-loaded shard (ties by index)."""
    if n < 1:
        raise ValueError("need at least one shard")
    default = statistics.median(times.values()) if times else 1.0
    est = {f: times.get(Path(f).name, default) for f in files}
    shards: list[list[str]] = [[] for _ in range(n)]
    load = [0.0] * n
    for f in sorted(files, key=lambda f: (-est[f], f)):
        k = min(range(n), key=lambda i: (load[i], i))
        shards[k].append(f)
        load[k] += est[f]
    return [sorted(s) for s in shards]  # run each shard in the usual alphabetical order


def check(files: list[str], times: dict[str, float], n: int) -> bool:
    shards = partition(files, times, n)
    default = statistics.median(times.values()) if times else 1.0
    for k, s in enumerate(shards):
        secs = sum(times.get(Path(f).name, default) for f in s)
        print(f"shard {k}: {len(s)} files, {secs:.1f} s estimated")
    names = {Path(f).name for f in files}
    unknown = sorted(names - times.keys())
    stale = sorted(times.keys() - names)
    print(f"total: {len(files)} files; {len(unknown)} not in {DURATIONS.name} (median {default:.2f} s each)"
          + (f": {', '.join(unknown)}" if unknown else ""))
    if stale:
        print(f"in {DURATIONS.name} but not on disk (ignored): {', '.join(stale)}")
    flat = [f for s in shards for f in s]
    ok = len(flat) == len(set(flat)) and set(flat) == set(files) and all(shards)
    print("partition OK" if ok else "PARTITION BROKEN: shards overlap, miss a file or one is empty")
    return ok


def refresh(junits: list[Path], out: Path = DURATIONS) -> dict[str, float]:
    """Per-file sum of testcase times over the given junit files, written as sorted JSON."""
    times: dict[str, float] = {}
    for j in junits:
        for case in ET.parse(j).getroot().iter("testcase"):
            parts = (case.get("classname") or "").split(".")
            mod = next((p for p in parts if p.startswith("test_") or p.endswith("_test")), None)
            if mod is None:
                continue
            name = f"{mod}.py"
            times[name] = times.get(name, 0.0) + float(case.get("time") or 0.0)
    data = {k: round(v, 2) for k, v in sorted(times.items())}
    out.write_text(json.dumps(data, indent=1) + "\n")
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--shards", type=int, default=4)
    ap.add_argument("--index", type=int)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--refresh", nargs="+", type=Path, metavar="JUNIT")
    a = ap.parse_args(argv)
    if a.refresh:
        print(f"wrote {len(refresh(a.refresh))} files to {DURATIONS}")
        return 0
    files, times = universe(), load_times()
    if a.check:
        return 0 if check(files, times, a.shards) else 1
    if a.index is None or not 0 <= a.index < a.shards:
        ap.error("--index k with 0 <= k < --shards is required")
    print("\n".join(partition(files, times, a.shards)[a.index]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
