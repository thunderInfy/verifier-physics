"""The recorded runs of this folder, kept in runs.json: uv run python check.py PART... [--lean-packages=DIR]

build     compile the modules from nothing, with their axiom reports, then Controls.lean
measure   seconds per file, 3 runs each: Lean with the import only, Lean on one file, and the whole command
mutants   changed copies of real spec files, each with the answer it must get
coverage  every tracked one-scheme file whose PDE flux is u^2/2 or u^2, through the Lean reader; exact Python on the
          claimed bound of the same files; no answer may contradict the other
parser    the reader's tree of each formula in parsers.py, kept in parsers.json, and the comparison with Python

At most two Lean processes run at a time."""

import collections
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import sharp_bound as tool  # noqa: E402
import parsers  # noqa: E402
from physverify.schemes import load  # noqa: E402

RUNS = HERE / "runs.json"
BURGERS = "specs/generated/burgers/"
TIMED = ["engquist-osher", "rusanov", "godunov", "broken-roe-no-entropy-fix", "godunov-max-form"]
SPEED = "(sqrt(uL^2) + sqrt(uR^2) + sqrt((sqrt(uL^2) - sqrt(uR^2))^2))/4"       # max(|uL|, |uR|)/2 in rusanov
# file, text to replace, its replacement, the answer ("other" = certified, but not at the radius of the file)
MUTANTS = {
    "unchanged": ("engquist-osher", "", "", "certified 1/1"),
    "more viscosity": ("rusanov", "/4*(uR - uL)", "/2*(uR - uL)", "other"),
    "inconsistent flux": ("engquist-osher", "/2)^2/2 + ", "/2)^2/3 + ", "inconsistent"),
    "PDE flux u^2/3": ("engquist-osher", '"u^2/2"', '"u^2/3"', "pde-not-burgers"),
    "update beside the flux": ("engquist-osher", '"numerical_flux"', '"update": "u", "numerical_flux"',
                               "outside extra-key update"),
    "bare sqrt": ("engquist-osher", "sqrt(uL^2)", "sqrt(uL)", "outside bare-sqrt"),
    "lam in the flux": ("engquist-osher", "sqrt(uL^2)", "sqrt(uL^2)*lam", "outside unknown-name lam"),
    "division by a state": ("engquist-osher", "/2)^2/2 + ", "/uL)^2/2 + ", "outside division-by-formula"),
    "division by zero": ("engquist-osher", "/2)^2/2 + ", "/0)^2/2 + ", "outside division-by-zero"),
    "a decimal, 1/4 as 0.25": ("rusanov", "(uL^2 + uR^2)/4", "0.25*(uL^2 + uR^2)", "certified 1/3"),
    "a constant divisor, 4 as (2^2)": ("rusanov", "(uL^2 + uR^2)/4", "(uL^2 + uR^2)/(2^2)", "certified 1/3"),
    "a rounded decimal, 0.249": ("rusanov", "(uL^2 + uR^2)/4", "0.249*(uL^2 + uR^2)", "inconsistent"),
    "a number with an exponent": ("rusanov", "(uL^2 + uR^2)/4", "2.5e-1*(uL^2 + uR^2)", "outside exponent-notation"),
    "a constant divisor that is 0": ("rusanov", "(uL^2 + uR^2)/4", "(uL^2 + uR^2)/(1-1)", "outside division-by-zero"),
    "** for ^": ("rusanov", "(uL^2 + uR^2)/4", "(uL**2 + uR ** 2)/2**2", "certified 1/3"),
    "a maximum of 3": ("rusanov", SPEED, "max(abs(uL), abs(uR), 0)/2", "certified 1/3"),
    "a maximum of 4": ("rusanov", SPEED, "max(uL, -uL, uR, -uR)/2", "certified 1/3"),
    "a maximum of 3 without abs": ("rusanov", SPEED, "max(uL, uR, 0)/2", "certified 0/1"),
    "* * for ^": ("rusanov", "(uL^2 + uR^2)/4", "(uL* *2 + uR^2)/4", "not-readable syntax"),
    "not JSON": ("engquist-osher", '"numerical_flux":', '"numerical_flux"', "not-readable json"),
}


def record(part: str, value) -> None:
    runs = json.loads(RUNS.read_text()) if RUNS.exists() else {}
    RUNS.write_text(json.dumps(runs | {part: value}, indent=1) + "\n")


def build(pkgs: Path) -> None:
    (tool.OUT / "stamps.json").unlink(missing_ok=True)
    runs = tool.build(pkgs)
    assert tool.not_ready(pkgs) is None, runs
    runs["Controls"] = tool.lean(pkgs, "Controls", (HERE / "Controls.lean").read_text(), "-DwarningAsError=true")
    assert runs["Controls"]["exit"] == 0, runs["Controls"]
    ours = [line for line in runs["SpecToBound"]["output"].splitlines() if "axioms" in line]
    record("build", {"wall_s": {n: r["wall_s"] for n, r in runs.items()}, "axioms": ours, "stamps": tool.stamps()})


def measure(pkgs: Path) -> None:
    """One process at a time. Inside: the whole process, so start, imports, reading and the kernel's check."""
    out = {"import only": [tool.lean(pkgs, "Import", "import SpecToBound\n")["wall_s"] for _ in range(3)]}
    for name in TIMED:
        raw = (ROOT / BURGERS / f"{name}.json").read_bytes()
        got = [tool.ask(pkgs, [(None, raw)]) for _ in range(3)]
        assert all(g[0] and g[0] == got[0][0] for g in got), got
        out[name] = {"answer": got[0][0][0], "lean_s": [g[1]["wall_s"] for g in got]}
    for name in ("engquist-osher", "rusanov"):
        out[name]["command_s"] = []
        for _ in range(3):
            start = time.monotonic()
            subprocess.run([sys.executable, "-m", "physverify", f"{BURGERS}{name}.json", f"--lean-packages={pkgs}"],
                           cwd=ROOT, check=True, capture_output=True)
            out[name]["command_s"].append(round(time.monotonic() - start, 2))
    record("measure", out)


def mutants(pkgs: Path) -> None:
    files = []
    for name, old, new, _ in MUTANTS.values():
        text = (ROOT / BURGERS / f"{name}.json").read_text()
        assert old in text
        files.append((None, text.replace(old, new, 1).encode()))
    got, run = tool.ask(pkgs, files, "Mutants")
    assert got, run["output"]
    for (label, (_, _, _, want)), answer in zip(MUTANTS.items(), got):
        assert answer == want or want == "other" and answer.startswith("certified") and answer != "certified 1/3", (
            label, answer)
    record("mutants", {label: {"file": m[0], "was": m[1], "is": m[2], "answer": a}
                       for (label, m), a in zip(MUTANTS.items(), got)})


def burgers_files() -> dict[str, list[tuple[str, str | None]]]:
    """Distinct numerical_flux -> the files with it (and the row, in a file with rows). Runs of the seeded study are
    copies of the same specs under research/, and are included."""
    out = collections.defaultdict(list)
    for name in subprocess.run(["git", "ls-files", "*.json"], cwd=ROOT, capture_output=True, text=True,
                               check=True).stdout.split():
        try:
            spec = json.loads((ROOT / name).read_text())
        except ValueError:
            continue
        if not isinstance(spec, dict):
            continue
        here = lambda o: isinstance(o, dict) and isinstance(o.get("scheme"), dict) and "numerical_flux" in o["scheme"]
        pde = lambda o: (o.get("pde") or {}).get("flux") if isinstance(o.get("pde"), dict) else None
        if here(spec) and pde(spec) in ("u^2/2", "u^2"):
            out[json.dumps(spec["scheme"]["numerical_flux"])].append((name, None))
        elif isinstance(spec.get("system"), dict) and pde(spec["system"]) == "u^2/2":
            for row in filter(here, spec.get("schemes", [])):
                out[json.dumps(row["scheme"]["numerical_flux"])].append((name, row["slug"]))
    return out


def python_row(name: str) -> tuple[str | None, str | None]:
    """The claimed bound and what exact Python says about it."""
    spec = load(ROOT / name)
    return spec.get("claims", {}).get("monotone_cfl"), tool.checks.monotonicity(spec)["status"]


def coverage(pkgs: Path) -> None:
    found = burgers_files()
    files = [f for rows in found.values() for f in rows]
    parts = [files[i::8] for i in range(8)]

    def one(i: int):
        got, run = tool.ask(pkgs, [(row, (ROOT / name).read_bytes()) for name, row in parts[i]], f"Coverage{i}-")
        assert got, run["output"][:2000]
        return dict(zip(parts[i], got)), run["wall_s"]

    with ThreadPoolExecutor(2) as pool:
        done = list(pool.map(one, range(len(parts))))
    answer = {k: v for d, _ in done for k, v in d.items()}
    single = [name for name, row in files if row is None]
    with ProcessPoolExecutor(2) as pool:
        said = dict(zip(single, pool.map(python_row, single)))
    compared = 0
    for name, (claim, status) in said.items():
        a = answer[name, None]
        if a.startswith("certified") and status in ("VERIFIED", "REFUTED"):
            compared += 1
            assert (status == "VERIFIED") == (tool.Fraction(claim) <= tool.Fraction(a.split()[1])), (name, claim, a)
    table = [{"numerical_flux": json.loads(flux), "in_specs": any(n.startswith("specs/") for n, _ in rows),
              "answers": {a: len(g) for a, g in sorted(by.items())},
              "example": {a: ":".join(filter(None, g[0])) for a, g in sorted(by.items())}}
             for flux, rows in found.items()
             for by in [{a: [r for r in rows if answer[r] == a] for a in {answer[r] for r in rows}}]]
    record("coverage", {"files": len(files), "lean_s": [s for _, s in done], "claims_compared_with_python": compared,
                        "strings": table})


def parser(pkgs: Path) -> None:
    """The record is written before the comparison, so a difference stays visible in it."""
    assert tool.not_ready(pkgs) is None
    groups = parsers.texts()
    rows = [t for g in groups.values() for t in g]
    run = tool.lean(pkgs, "Parser", parsers.question(rows), limit=tool.LIMIT)
    assert run["exit"] == 0, run["output"][:2000]
    got = iter(parsers.answers(run["output"], len(rows)))
    out = {"stamp": tool.stamps()["SpecToBound"], "answers": {g: [[t, next(got)] for t in ts] for g, ts in groups.items()}}
    parsers.RECORD.write_text(json.dumps(out, indent=0) + "\n")
    print(run["wall_s"], "s", json.dumps(parsers.summary(out), indent=1))
    bad = [(t, a, k) for rows in out["answers"].values() for t, a in rows if (k := parsers.compare(t, a)).isupper()]
    assert not bad, bad


if __name__ == "__main__":
    pkgs = tool.packages(sys.argv)
    for part in [a for a in sys.argv[1:] if not a.startswith("--")]:
        {"build": build, "measure": measure, "mutants": mutants, "coverage": coverage, "parser": parser}[part](pkgs)
        print(part, "done")
