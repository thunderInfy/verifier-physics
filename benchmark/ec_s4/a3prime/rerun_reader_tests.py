"""Rerun the frozen reader's own test files (round 1 adversarial, round 2, refreeze, base) against the A3' DRAFT
reader, without editing them: each file is copied to a temporary directory with its reader path pointed at
benchmark/ec_s4/a3prime/reader, then pytest runs the copies. Prints and writes (--out) the pass / fail list; every
failure is a behaviour change of the draft that the addendum must explain, or a regression.

Usage: uv run python benchmark/ec_s4/a3prime/rerun_reader_tests.py [--out FILE]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILES = ["test_ec_s4_reader.py", "test_ec_s4_reader_adversarial.py", "test_ec_s4_reader_r2.py",
         "test_ec_s4_reader_refreeze.py"]


HELPER_PATCH = [  # pass 2 only: the adversarial suite's shared helpers get a branch at x == y (A3' M5)
    ("    return (x - y) / log(x / y)\n", "    return x == y ? x : (x - y) / log(x / y)\n"),
    ("    return log(x / y) / (x - y)\n", "    return x == y ? 1 / x : log(x / y) / (x - y)\n"),
]


def run(diagonal: bool):
    tmp = Path(tempfile.mkdtemp(prefix="a3p-reader-tests-"))
    for f in FILES:
        t = (ROOT / "tests" / f).read_text()
        if diagonal and f == "test_ec_s4_reader_adversarial.py":
            head, rest = t.split('HELPERS = """', 1)
            block, tail = rest.split('"""', 1)
            for a, b in HELPER_PATCH:
                assert block.count(a) == 1, a
                block = block.replace(a, b)
            t = head + 'HELPERS = """' + block + '"""' + tail
        t2 = t.replace("ROOT = Path(__file__).resolve().parents[1]", f"ROOT = Path({str(ROOT)!r})")
        t2 = t2.replace('READER = ROOT / "benchmark" / "ec_s4" / "reader"',
                        'READER = ROOT / "benchmark" / "ec_s4" / "a3prime" / "reader"')
        t2 = t2.replace('sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "reader"))',
                        'sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "a3prime" / "reader"))')
        assert t2.count("a3prime") >= 1, f
        (tmp / f).write_text(t2)
    cp = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=line", "-rf",
                         str(tmp)], capture_output=True, text=True, cwd=str(tmp))
    lines = cp.stdout.splitlines()
    msgs = [x.split(": ", 1)[1] for x in lines if x.startswith(str(tmp)) and ": " in x]
    ids = [x.split("::", 1)[1].split(" - ")[0] for x in lines if x.startswith("FAILED")]
    summary = lines[-1] if lines else cp.stderr[-2000:]
    return summary, list(zip(ids, msgs + [""] * (len(ids) - len(msgs))))


def main(out: Path | None) -> int:
    report = ["# The frozen reader's tests rerun on the A3' draft reader", "",
              f"Files: {', '.join(FILES)} (copies; only the reader path is changed, to "
              "benchmark/ec_s4/a3prime/reader). Pass 2 also gives the adversarial suite's shared HELPERS (no branch "
              "at x == y) the branch `x == y ? x : ...` (resp. `1 / x`), so that its failures show what else "
              "changed.", ""]
    for diagonal in (False, True):
        summary, fails = run(diagonal)
        report += [f"## Pass {2 if diagonal else 1}: {'helpers with a diagonal branch' if diagonal else 'as is'}",
                   "", f"Result: {summary}", ""]
        report += [f"- FAILED {i}: {m[:300]}" for i, m in fails] + [""]
    print("\n".join(report))
    if out:
        out.write_text("\n".join(report) + "\n")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args()
    sys.exit(main(Path(a.out) if a.out else None))
