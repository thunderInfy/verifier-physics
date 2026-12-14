"""Align a CI log of `pytest -q` (one progress character per test, in collection order, lines of up to 72
characters, each log line timestamped by GitHub Actions) with the collection order, to get per test:
the CI outcome (. s x F E) and a CI time estimate.

    gh run view <id> --repo <repo> --log > ci.log        (read-only)
    uv run pytest --collect-only -q tests/ --ignore=tests/test_lean.py > collect.txt
    uv run python research/test-audit/ci_align.py ci.log collect.txt --out research/test-audit/ci_tests.csv

CI time per test is estimated: a progress line's wall time (its timestamp minus the previous line's) is split over
its tests in proportion to their junit times on this VM (pass --junit), or evenly without it. The per-line totals
are measured by CI's own clock; the split inside a line is an estimate. Run on the same commit as the collection.
"""
import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

LINE = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z ([.sxXFE]+)\s*(\[ *\d+%\])?\s*$")
START = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z .*Run uv run pytest|(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z collected|"
                   r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z ##\[group\]Run uv run pytest")


def _ts(s: str) -> float:
    return datetime.fromisoformat(s[:26]).timestamp()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("ci_log", type=Path)
    ap.add_argument("collect", type=Path)
    ap.add_argument("--junit", type=Path)
    ap.add_argument("--out", type=Path, default=HERE / "ci_tests.csv")
    a = ap.parse_args()
    ids = [x.strip() for x in a.collect.read_text().splitlines() if x.startswith("tests/") and "::" in x]
    chunks, start = [], None
    for raw in a.ci_log.read_text(errors="replace").splitlines():
        if start is None:
            m = START.search(raw)
            if m:
                start = _ts(next(g for g in m.groups() if g))
        m = LINE.search(raw)
        if m and start is not None:
            chunks.append((_ts(m.group(1)), m.group(2)))
    chars = "".join(c for _, c in chunks)
    assert len(chars) == len(ids), (len(chars), len(ids))
    vm = {}
    if a.junit:
        import durations as D
        for f, cases in D.load(a.junit).items():
            for c in cases:
                vm[(f, c["name"])] = c["time"]
    out, i, prev = [], 0, start
    for t, cs in chunks:
        span = max(t - prev, 0.0)
        part = ids[i:i + len(cs)]
        keys = [(p.split("::")[0][len("tests/"):], p.split("::", 1)[1].split("::")[-1]) for p in part]
        w = [0.0 if ch == "s" else vm.get(k, 0.0) for k, ch in zip(keys, cs)]   # a CI skip costs ~0 there
        tot = sum(w)
        for (f, name), ch, wi in zip(keys, cs, w):
            share = (wi / tot) if tot > 0 else 1.0 / len(cs)
            out.append({"file": f, "test": name, "ci_outcome": ch, "vm_s": round(vm.get((f, name), 0.0), 3),
                        "ci_s_est": round(span * share, 3)})
        i += len(cs)
        prev = t
    with a.out.open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0]))
        wr.writeheader()
        wr.writerows(out)
    print(f"{len(out)} tests aligned; CI pytest span {prev - start:.0f} s; "
          f"skipped in CI {sum(r['ci_outcome'] == 's' for r in out)}")


if __name__ == "__main__":
    main()
