"""Check the Burgers proofs and byte decisions together in one offline Lean process."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]


def driver(directory):
    return run_path(str(BASE / directory / "replay.py"))


# Invariant supplies the discovery core, real input bytes, kernel equality and demos.
INVARIANT = driver("primitive/invariant")
LEAN = INVARIANT["LEAN"]
DECISION = INVARIANT["DECISION"]
CERTIFIED = driver("primitive/certified")
THRESHOLD = driver("primitive/threshold")
BLEND = driver("rigidity/inverse/blend")
JOINT = BLEND["JOINT"]
PROBE = driver("rigidity/inverse/blend/probe")["RESULTS"]
SPLIT = driver("rigidity/inverse/split")["RESULTS"]
UPDATE = (
    "common_box", "observation_eq", "observation_from_probes", "sum_of_observation",
    "cost_of_observation",
    "step_iff_observation", "underCFL_iff_observation", "half_iff_observation",
    "zero_queries", "symmetric_of_sum_eq", "different_fluxes",
    "one_flux_ambiguous", "paper_observation",
)

INHERITED = DECISION["FILES"] + (
    "primitive/decision/Input", "primitive/cumulative/Cumulative",
    "primitive/prefix/Prefix", "primitive/invariant/Invariant",
)
ADDITIONS = (
    "unitradius/Bounds", "unitradius/Segment", "unitradius/Formula",
    "unitradius/Transfer", "unitradius/Examples",
    "rigidity/sharp/Sharp", "rigidity/joint/Joint", "rigidity/inverse/Inverse",
    "rigidity/inverse/blend/Blend", "extracut/ExtraCut", "envelope/Envelope", "shock/Shock",
    "primitive/transfer/Transfer", "primitive/certified/Certified",
    "primitive/persistence/Persistence", "primitive/peak/Peak", "primitive/locality/Locality",
    "primitive/threshold/Threshold", "primitive/threshold/Radius", "primitive/threshold/FixedBox",
    "primitive/finite/Finite", "primitive/trajectories/Trajectories",
    "rigidity/inverse/blend/probe/Probe", "rigidity/inverse/split/Split",
    "rigidity/inverse/split/Update",
)
FILES = INHERITED + ADDITIONS
TREES = ("unitradius", "rigidity", "extracut", "envelope", "shock", "primitive")
IMPORTS = (
    "Mathlib.Data.Real.Sqrt", "Mathlib.Topology.Order.IntermediateValue",
    "Mathlib.Topology.Instances.Real.Lemmas", "Mathlib.Topology.Algebra.InfiniteSum.Real",
)

# These two lists and the private queries come from trajectories/check.sh.
PRIVATE = ("box_interval", "decrement", "LF_difference")
EXTRA = {
    **CERTIFIED["EXTRA"],
    "Rigidity.Sharp": JOINT["SHARP"]["RESULTS"],
    "Rigidity.Joint": JOINT["RESULTS"],
    "Rigidity.Inverse": BLEND["INVERSE"]["RESULTS"],
    "Rigidity.Blend": BLEND["RESULTS"],
    "Primitive.Persistence": driver("primitive/persistence")["PERSISTENCE"],
    "Primitive.Peak": THRESHOLD["LOCALITY"]["PEAK"],
    "Primitive.Locality": THRESHOLD["LOCALITY"]["LOCALITY"],
    "Primitive.Threshold": THRESHOLD["THRESHOLD"] + THRESHOLD["RADIUS"] + THRESHOLD["FIXED_BOX"],
    "Primitive.Finite": (
        "h0_zero", "h0_controlled", "z_bounds", "h0_nonneg", "bump_controlled",
        "consistent", "vanishes", "G_increment", "G_symm", "G_change", "monoAt",
        "F0_consistent", "F0_monoAt", "F0_vanishes", "F0_cost", "F0_lower_iterate",
        "cutoff", "bump_zero", "agrees", "uniform_bound", "shock", "loses_peak",
        "LosesPeak.not_cost", "finite_samples", "finite_peaks",
    ),
    "Primitive.Trajectories": (
        "profile_controlled", "profile_left", "profile_zero", "uniform_bound", "eventually_samples",
        "smallTail_of_summable", "SmallTail.step", "finite_range_step", "eventually_step",
        "eventually_iterate", "peak_loss", "finite_trajectories",
    ),
    "Primitive": PRIVATE,
}
names = CERTIFIED["names"]
EMBEDDED = {
    *names(CERTIFIED["EMBEDDED"]),
    *names({"QueryLower": driver("querylower")["REPORTS"]}),
    *("NumSpec." + name for name in driver("extracut")["REPORTS"]),
    *DECISION["REQUIRED"],
    *names({"Primitive." + ns: group for ns, group in INVARIANT["REPORTS"].items()}),
}
# Rigidity is already queried by Decision. Require the shared list to agree.
if EXTRA.pop("Rigidity") != DECISION["REPORTS"]["Rigidity"]:
    sys.exit("Inconsistent inherited Rigidity queries.")


def check_files():
    targets = {str(path.relative_to(BASE).with_suffix(""))
               for tree in TREES for path in (BASE / tree).rglob("*.lean")}
    listed = {name for name in FILES if name.split("/")[0] in TREES}
    if targets != listed or len(set(FILES)) != len(FILES) or len(FILES) != 68:
        sys.exit(f"Duplicate or mismatched Burgers sources: {sorted(targets ^ listed)}")
    if not set(CERTIFIED["FILES"]) <= set(FILES):
        sys.exit("Missing certified dependencies.")


def module():
    check_files()
    imports = dict.fromkeys(f"import {name}" for name in IMPORTS)
    body = []
    parts = [INVARIANT["module"]()]
    parts.extend((BASE / f"{name}.lean").read_text(encoding="utf-8") for name in ADDITIONS)
    for line in "\n".join(parts).splitlines():
        if line.startswith("import "):
            imports[line] = None
        else:
            body.append(line)
    source = "\n".join([*imports, *body])
    # Verify the combined assembly against the actual fragments after import hoisting.
    for name in FILES:
        lines = (BASE / f"{name}.lean").read_text(encoding="utf-8").splitlines()
        fragment = "\n".join(line for line in lines if not line.startswith("import "))
        if source.count(fragment) != 1:
            sys.exit(f"Expected exactly one copy of {name}.lean")
    embedded = list(INVARIANT["expected_names"](source))
    if set(embedded) != EMBEDDED or len(embedded) != len(EMBEDDED):
        sys.exit(f"Duplicate or mismatched embedded queries: {sorted(set(embedded) ^ EMBEDDED)}")
    extra = list(names(EXTRA))
    if (len(embedded) + len(extra), len(PROBE), len(SPLIT), len(UPDATE)) != (511, 10, 20, 13):
        sys.exit("Expected 511 inherited, 10 Probe, 20 Split and 13 Update queries.")
    extra.extend(names({"Rigidity.Blend.Probe": PROBE, "Rigidity.Split": SPLIT + UPDATE}))
    queries = embedded + extra
    source += "".join(f"\n#print axioms {name}" for name in extra)
    if len(queries) != 554 or len(set(queries)) != 554 or source.count("#print axioms ") != 554:
        sys.exit("Expected 554 distinct axiom queries.")
    private = {"NumSpec.Primitive." + name for name in PRIVATE}
    return source, ["_private._stdin.0." + q if q in private else q for q in queries]


def check(expected, output):
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    reports = []
    demos = []
    for line in output.splitlines():
        match = DECISION["DISCOVER"]["REPORT"].fullmatch(line)
        if not match:
            demos.append(line)
            continue
        name, used = match.groups()
        if used is not None and not set(used.split(", ")) <= allowed:
            sys.exit(f"Unexpected Lean axioms: {line}")
        reports.append(name)
    if len(reports) != len(expected) or len(set(reports)) != len(reports):
        sys.exit(f"Expected {len(expected)} distinct reports, "
                 f"got {len(set(reports))} in {len(reports)} lines.")
    for want, got in zip(expected, reports):
        if want != got:
            sys.exit(f"Expected report for {want}, got {got}.")
    demo = DECISION["DEMO"]
    if demos != [*demo, demo[0].replace("Local Rusanov", "File")]:
        sys.exit(f"Unexpected Lean output: {demos}")
    return demos


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        paths = [Path(p) for p in env["LEAN_PATH"].split(os.pathsep)]
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
    if not paths or not all(p.is_absolute() and p.is_dir() for p in paths):
        sys.exit("Prebuild the pinned packages or supply absolute library directories in LEAN_PATH.")
    env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source, expected = module()
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    if run.returncode:
        print(run.stdout, end="", file=sys.stderr)
        sys.exit(run.returncode)
    print(*check(expected, run.stdout), sep="\n")
    print(f"Checked {len(FILES)} Lean sources and {len(expected)} distinct axiom reports.")


if __name__ == "__main__":
    main()
