"""What recent merges touched, for costing a path-triggered opt-in tier (option d).

    gh run list --repo <repo> --workflow tests.yml --limit 400 \
        --json headSha,headBranch,conclusion,createdAt \
        --jq '.[] | select(.conclusion=="success" and (.headBranch|startswith("gate/"))) | [.createdAt,.headBranch,.headSha] | @tsv' > gates.tsv
    uv run python research/test-audit/merge_paths.py gates.tsv

Each successful gate run's head is a merge's tip on main (the gate fast-forwards main to it). Merges are ordered by
their position on main's first-parent history; each merge's diff is previous tip..tip. For every tier test (TRIGGERS
in options.py) it prints the share of merges whose diff touches its trigger paths, i.e. how often the test would
still run at merge time. Measured on the listed merges; the expected CI saving per merge is then an estimate.
"""
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import options as O  # noqa: E402

ROOT = HERE.parents[1]


def git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


def main() -> None:
    tips = [line.split("\t")[2].strip() for line in Path(sys.argv[1]).read_text().splitlines() if line.strip()]
    order = {sha: i for i, sha in enumerate(git("rev-list", "--first-parent", "main").split())}
    tips = sorted({t for t in tips if t in order}, key=lambda t: -order[t])       # oldest first
    diffs = []
    for a, b in zip(tips, tips[1:]):
        diffs.append(git("diff", "--name-only", a, b).split())
    print(f"merges: {len(diffs)} (successful gate runs whose tip is on main's first-parent history)")

    def hit(files: list[str], prefixes: tuple[str, ...]) -> bool:
        return any(f == p or f.startswith(p) for f in files for p in prefixes)

    for name, pre in (("physverify/", ("physverify/",)), ("schemes/", ("schemes/",)), ("tools/", ("tools/",)),
                      ("papers/", ("papers/",)), ("benchmark/", ("benchmark/",)), ("tests/", ("tests/",)),
                      ("shared code (BASE)", O.BASE)):
        print(f"  touch {name:22} {sum(hit(d, pre) for d in diffs) / len(diffs):5.0%}")
    tests = O._tests()
    per = defaultdict(float)
    for t in tests:
        for (f, p), trig in O.TRIGGERS.items():
            if t["file"] == f and t["test"].startswith(p):
                per[(f, p)] += float(t["ci_s_est"])
    print("\ntier test: share of merges that would still run it at merge time; expected CI saving per merge")
    tot_ci = tot_saved = 0.0
    for (f, p), trig in O.TRIGGERS.items():
        pre = O.BASE + trig + (f"tests/{f}",)
        r = sum(hit(d, pre) for d in diffs) / len(diffs)
        tot_ci += per[(f, p)]
        tot_saved += per[(f, p)] * (1 - r)
        print(f"  {r:5.0%} runs   saves ~{per[(f, p)] * (1 - r):5.1f} of {per[(f, p)]:5.1f} s   {f}::{p or '(all)'}")
    print(f"tier CI seconds {tot_ci:.0f}; expected saving per merge ~{tot_saved:.0f} s (estimate)")


if __name__ == "__main__":
    main()
