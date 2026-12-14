"""Assemble classification.csv from the per-batch rows (classification_rows.csv) and the junit durations.

    uv run python research/test-audit/build_classification.py /tmp/ta-junit.xml

classification_rows.csv is the hand classification (one row per file, or per test group where a file mixes
categories). This script adds, per row, the junit seconds on this VM (vm_s, measured) and the CI seconds (ci_s,
from ci_tests.csv: CI's measured line spans split by VM weights, so estimated per test) of the tests the row's scope
names (all of the file for scope `all`), and an estimate of the CI seconds the proposed action saves:
  keep              0
  remove, opt-in:*  all the scope's seconds
  hash-manifest     the scope's seconds minus ~0.05 s (one sha256 test over the same files stays)
  merge-into:*      the scope's seconds minus its slowest test (the merged test keeps one copy of the work),
                    except where the row's notes say the work is shared (then: per-test overhead only)
  thin:*            per the row's `thin_keep_fraction` (default: 0.05 of the parametrised cases stay)
Every estimate is an estimate; the measured part is the junit time of the tests it would affect.
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import durations as D  # noqa: E402


def _match(scope: str, name: str) -> bool:
    if scope.strip() in ("", "all"):
        return True
    base = name.split("[")[0]
    for part in re.split(r"[;,]\s*|\s+", scope):
        part = part.strip().split("::")[-1]
        if "[" in part:                         # test_x[*] or test_x[case]: the whole parametrised test
            part = part.split("[")[0] + "*" if part.endswith("*]") else part.split("[")[0]
        if not part or not part.startswith("test"):
            continue
        if part.endswith("*"):
            if base.startswith(part.rstrip("*")):
                return True
        elif base == part:
            return True
    return False


def main() -> None:
    junit = Path(sys.argv[1])
    per_file = D.load(junit)
    ci = {(r["file"], r["test"]): (float(r["ci_s_est"]), r["ci_outcome"])
          for r in csv.DictReader((HERE / "ci_tests.csv").open(newline=""))}
    for f, cases in per_file.items():
        for c in cases:
            c["vm"] = c["time"]
            c["time"] = ci.get((f, c["name"]), (0.0, ""))[0]      # saving is costed in CI seconds
    rows = list(csv.DictReader((HERE / "classification_rows.csv").open(newline="")))
    by_file: dict[str, list[dict]] = {}
    for r in rows:
        by_file.setdefault(r["file"], []).append(r)
    out = []
    for f, rs in by_file.items():
        cases = per_file.get(f, [])
        claimed = set()
        # a scope that names no test function ("all", "rest", "all other tests", "toy tree, toys, ...") is the
        # remainder of the file after the rows that do name tests
        names_tests = lambda s: "except" not in s and bool(re.search(r"(?<![\w])test_\w+", s))   # noqa: E731
        specific = [r for r in rs if names_tests(r["scope"])]
        for r in specific:                      # a test named by two rows counts once, for the first
            r["_cases"] = [c for c in cases if id(c) not in claimed and _match(r["scope"], c["name"])]
            claimed.update(id(c) for c in r["_cases"])
        rest = [r for r in rs if not names_tests(r["scope"])]
        left = [c for c in cases if id(c) not in claimed]
        if not rest and left:                   # rows name only some tests: the others go to the file's first keep row
            rest = [next((r for r in rs if r["proposed_action"].startswith("keep")), rs[0])]
            rest[0]["_cases"] = rest[0]["_cases"] + left
            rest[0]["notes"] = (rest[0].get("notes") or "") + f" [timing: also counts {len(left)} tests no row names]"
        else:
            for k, r in enumerate(rest):
                r["_cases"] = left if k == 0 else []
        for r in rs:
            cs = r["_cases"]
            secs = sum(c["time"] for c in cs)
            act = r["proposed_action"].split(":")[0].strip()
            if act in ("remove", "opt-in"):
                saved = secs
            elif act == "hash-manifest":
                saved = max(secs - 0.05, 0.0)
            elif act == "merge-into":
                saved = max(secs - max((c["time"] for c in cs), default=0.0), 0.0)
                if "shared" in r.get("notes", "").lower():
                    saved = min(saved, 0.002 * len(cs))
            elif act == "thin":
                frac = float(r.get("thin_keep_fraction") or 0.05)
                saved = secs * (1 - frac)
            else:
                saved = 0.0
            o = {k: v for k, v in r.items() if not k.startswith("_")}
            o["measured_tests"] = len(cs)
            o["vm_s"] = round(sum(c["vm"] for c in cs), 2)
            o["ci_s"] = round(secs, 2)
            o["est_ci_s_saved"] = round(saved, 2)
            out.append(o)
    tail = ("measured_tests", "vm_s", "ci_s", "est_ci_s_saved")
    fields = [k for k in out[0] if k not in tail] + list(tail)
    with (HERE / "classification.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f"wrote classification.csv: {len(out)} rows, {len(by_file)} files")


if __name__ == "__main__":
    main()
