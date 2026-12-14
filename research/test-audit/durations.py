"""Per-file test durations from a pytest junit file.

    uv run python research/test-audit/durations.py /tmp/ta-junit.xml [--out research/test-audit/durations.csv]

The junit file comes from
    uv run pytest -q -p no:cacheprovider tests/ --ignore=tests/test_lean.py --durations=0 --junitxml=/tmp/ta-junit.xml

A junit testcase time is setup + call + teardown, so a module- or session-scoped fixture's cost lands on the first
test that uses it (session fixtures in conftest.py land on whichever file runs first). Writes one row per test file
and prints the shape of the run: how many files and tests make up 50/80/95% of the summed time, and the top 30
files by time and by test count.
"""
import argparse
import csv
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = HERE.parents[1] / "tests"


def _file_of(classname: str, known: set[str]) -> str:
    """'tests.test_foo.TestBar' -> 'test_foo.py' (longest dotted prefix that is a file under tests/)."""
    parts = classname.split(".")
    if parts and parts[0] == "tests":
        parts = parts[1:]
    for k in range(len(parts), 0, -1):
        cand = "/".join(parts[:k]) + ".py"
        if cand in known:
            return cand
    return ".".join(parts) + ".py"


def load(junit: Path) -> dict[str, list[dict]]:
    known = {str(p.relative_to(TESTS)) for p in TESTS.rglob("test_*.py")}
    per_file: dict[str, list[dict]] = defaultdict(list)
    for tc in ET.parse(junit).getroot().iter("testcase"):
        outcome = "passed"
        for child in tc:
            if child.tag in ("skipped", "failure", "error"):
                outcome = child.tag
                if child.tag == "skipped" and "xfail" in (child.get("type") or "") + (child.get("message") or ""):
                    outcome = "xfail"
        per_file[_file_of(tc.get("classname", ""), known)].append(
            {"name": tc.get("name", ""), "time": float(tc.get("time") or 0.0), "outcome": outcome})
    return per_file


def rows(per_file: dict[str, list[dict]]) -> list[dict]:
    out = []
    for f, cases in per_file.items():
        slow = max(cases, key=lambda c: c["time"])
        count = defaultdict(int)
        for c in cases:
            count[c["outcome"]] += 1
        out.append({
            "file": f,
            "tests": len(cases),
            "passed": count["passed"],
            "skipped": count["skipped"] + count["xfail"],
            "failed": count["failure"] + count["error"],
            "param_cases": sum("[" in c["name"] for c in cases),
            "total_s": round(sum(c["time"] for c in cases), 3),
            "slowest_test": slow["name"],
            "slowest_s": round(slow["time"], 3),
        })
    out.sort(key=lambda r: -r["total_s"])
    total = sum(r["total_s"] for r in out) or 1.0
    cum = 0.0
    for r in out:
        cum += r["total_s"]
        r["share"] = round(r["total_s"] / total, 5)
        r["cum_share"] = round(cum / total, 5)
    return out


def shape(table: list[dict], per_file: dict[str, list[dict]]) -> str:
    total = sum(r["total_s"] for r in table)
    ntests = sum(r["tests"] for r in table)
    lines = [f"files {len(table)}, tests {ntests}, summed junit time {total:.1f} s ({total / 60:.1f} min)"]
    for q in (0.5, 0.8, 0.95):
        k = next(i for i, r in enumerate(table, 1) if r["cum_share"] >= q)
        lines.append(f"{int(q * 100)}% of time: {k} files ({k / len(table):.1%}), "
                     f"{sum(r['tests'] for r in table[:k])} tests")
        times = sorted((c["time"] for cs in per_file.values() for c in cs), reverse=True)
        acc, j = 0.0, 0
        while acc < q * total:
            acc += times[j]
            j += 1
        lines.append(f"    by single test: {j} tests ({j / ntests:.1%}) make up {int(q * 100)}%")
    lines.append("\ntop 30 files by time:")
    lines += [f"  {r['total_s']:8.1f} s {r['share']:6.1%} {r['tests']:5d} tests  {r['file']}  "
              f"(slowest {r['slowest_s']:.1f} s {r['slowest_test']})" for r in table[:30]]
    lines.append("\ntop 30 files by test count:")
    lines += [f"  {r['tests']:5d} tests ({r['param_cases']} parametrised) {r['total_s']:8.1f} s  {r['file']}"
              for r in sorted(table, key=lambda r: -r["tests"])[:30]]
    return "\n".join(lines)


def add_ci(table: list[dict], ci_csv: Path) -> None:
    """Columns from ci_tests.csv (ci_align.py): tests CI skipped, and CI seconds per file (estimated: each CI
    progress line's measured span split over its tests by their VM junit times)."""
    per = defaultdict(lambda: [0, 0.0, 0.0])
    for r in csv.DictReader(ci_csv.open(newline="")):
        p = per[r["file"]]
        p[0] += r["ci_outcome"] == "s"
        p[1] += float(r["ci_s_est"])
        if r["ci_outcome"] != "s":
            p[2] += float(r["vm_s"])
    for r in table:
        p = per[r["file"]]
        r["ci_skipped"] = p[0]
        r["vm_s_of_ci_run_tests"] = round(p[2], 3)
        r["ci_s_est"] = round(p[1], 2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("junit", type=Path)
    ap.add_argument("--ci", type=Path, help="ci_tests.csv from ci_align.py (adds the CI columns)")
    ap.add_argument("--out", type=Path, default=HERE / "durations.csv")
    args = ap.parse_args()
    per_file = load(args.junit)
    table = rows(per_file)
    if args.ci:
        add_ci(table, args.ci)
        tot = sum(r["ci_s_est"] for r in table)
        print(f"CI (estimated per file, measured in total): {tot:.0f} s; top 20 files by CI time:")
        for r in sorted(table, key=lambda r: -r["ci_s_est"])[:20]:
            print(f"  {r['ci_s_est']:7.1f} s  vm {r['total_s']:7.1f} s  ci-skipped {r['ci_skipped']:3d}  {r['file']}")
        print()
    with args.out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    print(shape(table, per_file))


if __name__ == "__main__":
    main()
