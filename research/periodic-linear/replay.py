"""Offline archive cross-check and one Lean invocation. Run with assertions enabled."""

import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PIN = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
RUN = "1d73a80e0d344eefb250d34cc0ba3649686009d1"
RETRY = "b2cafbebed25a0aab659616eaafcd8db90c49426"
VN = "von_neumann_stable_under_cfl"
SMALL = "stable_for_small_cfl"
OUT = "upwind-advection.json"
OUT_KEY = 'benchmark/outside ["upwind-advection.json", {}]'

# Unit, first stability claim index, flux string, lower endpoint, Lean prefix and d.
ROWS = [
    ("schemes/advection-lax-friedrichs.json", 6, "a*(uL + uR)/2 - (uR - uL)/(2*lam)",
     "-1", "lf", "1"),
    ("schemes/advection-lax-wendroff.json", 4, "a*(uL + uR)/2 - a^2*lam*(uR - uL)/2",
     "-1", "lw", "(ν^2)"),
    ("schemes/advection-upwind.json", 6, "a*uL", "0", "up", "ν"),
    (OUT_KEY, 0, "a*uL", "0", "up", "ν"),
]


def blob(path, revision=PIN):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def original(path):
    raw = blob(path)
    assert raw == blob(path, RUN) == blob(path, RETRY), path
    return json.loads(raw)


def archive():
    store = json.loads(blob("papers/scheme-claims/lean_measured_b2cafbe.json"))
    assert (store["commit"], store["file_commit"]) == (RUN, RETRY)
    specs = store["specs"]
    assert len(specs) == 107 and sum(len(s["claims"]) for s in specs.values()) == 278
    assurance = blob("benchmark/sign_cover/ASSURANCE_PIN.md").decode().splitlines()
    for claim, count in [(VN, 4), (SMALL, 3)]:
        assert f"| {claim} | VERIFIED | exact Python only | {count} |" in assurance
    outside = original("benchmark/outside/dev_readings.json")
    names = [f["claim"] for item in outside["items"] for r in item["readings"]
             for f in r["formalization"] if [f.get("spec"), f.get("override", {})] == [OUT, {}]]
    assert names == [VN, VN, "positive_under_cfl"]
    assert OUT_KEY == "benchmark/outside " + json.dumps([OUT, {}])

    expected, examples = [], []
    for key, index, flux, lo, prefix, d in ROWS:
        ext = key == OUT_KEY
        spec = original("benchmark/outside/specs/" + OUT if ext else key)
        assert spec["pde"] == {"flux": "a*u"} and spec["params"] == {"a": "1"}
        assert spec["scheme"] == {"numerical_flux": flux}
        assert spec["claims"]["von_neumann_cfl"] == [lo, "1"]
        unit = specs[key]
        assert unit["kind"] == ("outside" if ext else "schemes")
        assert unit["commit"] == RUN and unit["key"] == store["key"]
        claims = unit["claims"]
        assert [v["claim"] for v in claims] == spec["named_claims"]
        if ext:
            assert spec["named_claims"] == list(dict.fromkeys(names))
        for j, claim in enumerate([VN] if ext else [VN, SMALL], index):
            expected.append((key, j, claim))
            assert claims[j] == {"claim": claim, "verdict": "VERIFIED", "guarantee": "exact"}
            if claim == VN:
                examples.append(f"example (ν : ℝ) : Sharp ν {d} ({lo} ≤ ν ∧ ν ≤ 1) := {prefix}_iff ν")
            else:
                arg = "_" if d == "1" else "ν"
                examples.append(f"example : Small (fun {arg} : ℝ => {d}) 1 := {prefix}_small")
            print(key, j, claim, examples[-1])
    actual = [(key, i, v["claim"]) for key, unit in specs.items()
              for i, v in enumerate(unit["claims"])
              if v["claim"] in (VN, SMALL) and v["verdict"] == "VERIFIED"]
    assert sorted(actual) == sorted(expected) and len(actual) == 7
    return store["key"], examples


def libraries(key):
    for path in ("lean/lean-toolchain", "lean/lake-manifest.json"):
        assert (ROOT / path).read_bytes() == blob(path), path
    assert (ROOT / "lean/lean-toolchain").read_text().strip() == key["lean_toolchain"]
    manifest = json.loads(blob("lean/lake-manifest.json"))
    [pin] = [p["rev"] for p in manifest["packages"] if p["name"] == "mathlib"]
    assert pin == key["mathlib_rev"]
    if os.environ.get("LEAN_PATH"):
        paths = list(map(Path, os.environ["LEAN_PATH"].split(os.pathsep)))
    else:
        paths = sorted((ROOT / "lean/.lake/packages").glob("*/.lake/build/lib/lean"))
    if not paths or not all(p.is_absolute() and p.is_dir() for p in paths):
        raise SystemExit("Need prebuilt packages or absolute library directories in LEAN_PATH.")
    [lib] = [p for p in paths if (p / "Mathlib").is_dir()]
    checkout = lib.parents[3]
    assert (checkout / ".git").exists(), "Need a Mathlib Git checkout with prebuilt modules"
    rev = subprocess.check_output(["git", "-C", checkout, "rev-parse", "HEAD"], text=True)
    assert rev.strip() == pin, f"Expected Mathlib {pin}"
    return os.pathsep.join(map(str, paths))


def replay():
    if not __debug__:
        raise SystemExit("Enable Python assertions.")
    os.environ.update(GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1")
    key, examples = archive()
    os.environ["LEAN_PATH"] = libraries(key)
    cmd = ["elan", "run", key["lean_toolchain"], "lean"]
    version = subprocess.check_output([*cmd, "--version"], text=True)
    assert "version " + key["lean_toolchain"].split(":v")[1] + "," in version
    print(version.strip(), "Mathlib", key["mathlib_rev"], flush=True)
    source = (HERE / "Periodic.lean").read_text()
    source += "\nopen PeriodicLinear\n" + "\n".join(examples) + "\n"
    result = subprocess.run([*cmd, "-j1", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
                            input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(result.stdout, end="")
    result.check_returncode()
    required = set("""of_coefficients conservative symbol_sq fourier_iff dissipation contractive_of_bounds iterate_le
        triangle_loss contractive_iff fourier_iff_contractive signed_growth up_growth
        lf_update lf_extension_zero lw_update up_update
        lf_iff lw_iff up_iff lf_small lw_small up_small""".split())
    reports = re.findall(r"'PeriodicLinear\.([^']+)' depends on axioms:\s*\[([^\]]*)\]", result.stdout)
    assert len(reports) == len(required) and {n for n, _ in reports} == required
    for name, deps in reports:
        assert {d.strip() for d in deps.split(",")} <= {"propext", "Classical.choice", "Quot.sound"}, name
    print(f"Checked {len(examples)} archived verdicts and {len(reports)} axiom reports.")


if __name__ == "__main__":
    replay()
