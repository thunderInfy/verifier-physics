"""Replay the archived bindings and check the adjusted time step in the same Lean module."""

import os
import re
import runpy
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = "7e45139b04415bfc54799eeda7fabfcf4ec01e3f"


def adjusted_example(example, prior):
    # Keep each checked occurrence's profile, order and constant.
    fluxes = {prior["LF"]: "lfFlux", prior["LW"]: "(fun ν _ => lwFlux ν)",
              prior["UP"]: "(fun _ _ => upFlux)"}
    statement, proof = example.split(" := ")
    for path, flux in fluxes.items():
        _, _, _, fixed, theorem = prior["FORMULAS"][path]
        if proof == theorem:
            prefix = f"example : Rate {fixed} "
            assert statement.startswith(prefix)
            return (f"example : PeriodicAdjusted.Rate {flux} {statement.removeprefix(prefix)}"
                    f" := PeriodicAdjusted.{theorem}")
    raise ValueError(example)


def replay():
    if not __debug__:
        raise SystemExit("Enable Python assertions.")
    os.environ.update(GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1")
    for name in ("Error.lean", "README.md", "replay.py"):
        data = subprocess.check_output(["git", "show", f"{TREE}:{name}"], cwd=HERE)
        assert (HERE / name).read_bytes() == data, name
    prior = runpy.run_path(str(HERE / "replay.py"))
    linear = prior["prior_checks"]()
    key, fixed = prior["archive"](linear)
    examples = [adjusted_example(example, prior) for example in fixed]
    assert len(examples) == 4
    print(*examples, sep="\n")
    os.environ["LEAN_PATH"] = linear["libraries"](key)
    cmd = ["elan", "run", key["lean_toolchain"], "lean"]
    version = subprocess.check_output([*cmd, "--version"], text=True)
    assert "version " + key["lean_toolchain"].split(":v")[1] + "," in version
    print(version.strip(), "Mathlib", key["mathlib_rev"], flush=True)

    imports, body = (HERE / "Error.lean").read_text().split("\n\n", 1)
    adjusted = (HERE / "Adjusted.lean").read_text()
    source = "\n".join([imports, (prior["LINEAR"] / "Periodic.lean").read_text(), body,
                        adjusted, "open PeriodicLinear PeriodicError", *fixed, *examples, ""])
    result = subprocess.run([*cmd, "-j1", "-DwarningAsError=true", "--stdin"], cwd=prior["ROOT"] / "lean",
                            input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(result.stdout, end="")
    result.check_returncode()
    prior["check_reports"](result.stdout.split("'PeriodicAdjusted.", 1)[0])
    names = """steps_pos steps_eq dt_pos final_time ratio_eq displacement grid25 even_grid
        grid_bounds ratio_pos local_defect sample_defect grid_rate profile_rate smooth_rate
        lf_scheme lw_scheme up_scheme sine_rate lf_sine lw_sine up_sine""".split()
    assert re.findall(r"^theorem (\w+)", adjusted, re.M) == names
    reports = re.findall(r"'PeriodicAdjusted\.(\w+)' depends on axioms:\s*\[([^\]]*)\]", result.stdout)
    assert [name for name, _ in reports] == names
    for name, deps in reports:
        assert {d.strip() for d in deps.split(",")} <= {"propext", "Classical.choice", "Quot.sound"}, name
    print(f"Checked {len(names)} adjusted reports and {len(examples)} adjusted occurrences.")


if __name__ == "__main__":
    replay()
