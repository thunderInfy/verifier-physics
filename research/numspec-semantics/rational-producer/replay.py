"""Replay the direct search and its certificate producer in one Lean invocation."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent


def replay(name):
    return runpy.run_path(str(BASE / f"rational-{name}" / "replay.py"))


DIRECT = replay("direct")
RUNS = replay("runs")
CERTIFICATE = replay("certificate")
CACHE = replay("cache")
INTERIOR = replay("interior")
LEAN = DIRECT["LEAN"]
STANDARD = DIRECT["STANDARD"]
FRAGMENTS = ("Counted", "Miss", "Runs", "Certificate", "Cache", "Interior", "Producer")
PRODUCER = (
    "NumSpec.Edge.localDirectCertificate",
    "NumSpec.Edge.localDirectCertificate_spec",
    "NumSpec.Edge.localDirectCertificate_projection",
)
CASES = tuple(
    (
        f"(localDirectCertificate ({c})).map fun (n, bs, w) => "
        f"(n, bs, w.lam, w.u, w.v, checkFirstPrefix ⟨Paper.localFlux, {c}⟩ n w)",
        result,
    )
    for c, result in (
        ("1/3", "none"),
        ("2", "some (4, [8, 4, 2, 3], 2, (-1, -1, -1), (-1, 0, -1), true)"),
        ("1/2", "some (12, [20, 12, 8, 10, 11], 1, "
         "(1 / 3, -1 / 2, 1 / 3), (1 / 3, -1 / 3, 1 / 3), true)"),
        ("3/8", "some (35, [40, 28, 34, 37, 35], 1 / 2, "
         "(2 / 3, -3 / 4, 2 / 3), (2 / 3, -2 / 3, 2 / 3), true)"),
    )
)


def sources():
    paths = DIRECT["sources"]() + tuple(
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in FRAGMENTS
    )
    if len(paths) != len(set(paths)):
        sys.exit("Duplicate source fragment.")
    return paths


def reports(items, private=()):
    lines = []
    for name, result in items:
        prefix = "_private._stdin.0." if name in private else ""
        lines.append((name, f"'{prefix}{name}' {result}"))
    return tuple(lines)


def standard(names, private=()):
    return reports(((name, STANDARD) for name in names), private)


def runs_checks():
    counted = RUNS["COUNTED"]
    miss = RUNS["MISS"]
    names = counted["COUNTED"] + miss["HELPERS"] + ("searchCounted_miss",)
    extra = tuple((name, STANDARD) for name in names) + RUNS["RUNS"]
    axioms = reports(
        ((f"NumSpec.Edge.{name}", result) for name, result in extra),
        {f"NumSpec.Edge.{name}" for name in RUNS["PRIVATE"]},
    )
    misses = tuple(
        (
            f"let xs : List ℚ := {xs}\n"
            "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
            "(searchCounted Paper.spec xs).2)",
            f"(true, {distinct}, {calls})",
        )
        for xs, distinct, calls in miss["MISSES"]
    )
    return axioms, counted["EVALS"] + misses + RUNS["EVALS"]


def cache_checks():
    prefix = CACHE["PREFIX"]
    axioms = reports((f"{prefix}.{name}", result) for name, result in CACHE["CACHE_REPORTS"])
    cases = tuple(
        (f"{prefix}.bisectCached (fun B => if {n} ≤ B then some (100 + B) else none) {lo} {hi}",
         cached)
        for lo, hi, n, _, cached in CACHE["CASES"]
    )
    return axioms, cases


def checks():
    names, transcript = DIRECT["reports"]()
    inherited = tuple(zip(names, transcript.splitlines(), strict=True))
    interior = INTERIOR["INTERIOR"]
    stages = (
        (inherited, DIRECT["evaluations"]()),
        (standard(DIRECT["DIRECT"]), DIRECT["CASES"]),
        runs_checks(),
        (standard(CERTIFICATE["report_names"]()[40:]), CERTIFICATE["EXAMPLES"]),
        cache_checks(),
        (standard(interior, interior[:-1]), ()),
        (standard(PRODUCER), CASES),
    )
    counts = [(len(reports), len(cases)) for reports, cases in stages]
    if counts != [(160, 43), (5, 4), (28, 17), (7, 2), (5, 6), (4, 0), (3, 4)]:
        sys.exit("Unexpected replay inventory.")
    if (len({name for reports, _ in stages for name, _ in reports}) != 212
            or len({expr for _, cases in stages for expr, _ in cases}) != 76):
        sys.exit("Duplicate replay check.")
    return stages


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = [
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        "open NumSpec NumSpec.Edge",
    ]
    expected = []
    for index, (axioms, cases) in enumerate(checks()):
        # Checker already prints the first three reports.
        start = 3 if index == 0 else 0
        module.extend(f"#print axioms {name}" for name, _ in axioms[start:])
        module.extend(f"#eval {expr}" for expr, _ in cases)
        expected.extend(result for _, result in axioms + cases)

    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input="\n".join(module), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    if run.stdout != "".join(f"{result}\n" for result in expected):
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
