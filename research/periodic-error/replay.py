"""Offline checks of four archived occurrences followed by one serial Lean module."""

import json
import os
import re
import runpy
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LINEAR = HERE.with_name("periodic-linear")
TREE = "165eb6c539ee118c466b88c76b2ee0238379e8ab"
PIN = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
CLAIM = "converges_order_p"
LF = "schemes/advection-lax-friedrichs.json"
LW = "schemes/advection-lax-wendroff.json"
UP = "schemes/advection-upwind.json"
COMBINED = {"claims": {"order": {"combined": 1}}}
SEPARATE = {"claims": {"order": {"space": 1, "time": 1}}}

# Numerical flux as written, lower CFL endpoint, order, Lean flux at 1/2, theorem.
FORMULAS = {
    LF: ("a*(uL + uR)/2 - (uR - uL)/(2*lam)", "-1", 1, "(lfFlux (1/2) (by norm_num))", "lf_sine"),
    LW: ("a*(uL + uR)/2 - a^2*lam*(uR - uL)/2", "-1", 2, "(lwFlux (1/2))", "lw_sine"),
    UP: ("a*uL", "0", 1, "upFlux", "up_sine"),
}


def prior_checks():
    for name in ("Periodic.lean", "README.md", "replay.py"):
        data = subprocess.check_output(["git", "show", f"{TREE}:{name}"], cwd=ROOT)
        assert (LINEAR / name).read_bytes() == data, name
    prior = runpy.run_path(str(LINEAR / "replay.py"))
    assert prior["PIN"] == PIN
    return prior


def conventions(blob):
    # Source anchors for the manual interpretation. No Python solver is executed.
    anchors = {
        "claims": ['("truncation_order", SUFFICIENT, _LAX_RICHTMYER, ("von_neumann", "lax_richtmyer_scope"))'],
        "linear": ['if set(order) != {"combined"}:', 'order.get("combined") != p',
                   'test.get("boundary", "periodic") != "periodic"', 'Fraction(r[0]) <= nu <= Fraction(r[1])'],
        "convergence": ["GRIDS = (25, 50, 100, 200, 400)", "return np.arange(n) / n",
                        "np.roll(u, -k)", 'amp = problem.get("amplitude", 1.0)',
                        'amp * np.sin(2 * np.pi * (x - problem["speed"] * t))',
                        'test.get("boundary", "periodic")', "x, dx = _grid(n), 1 / n",
                        "max(1, math.ceil(T / dt - 1e-9))", "return n, T / n",
                        "steps, dt = _steps(T, lam * dx)", "u = exact(problem, x, 0)",
                        "u = _stencil(f, u, dt / dx)", "_errors(u, exact(problem, x, T), dx)",
                        "float(np.sum(d) * dx)"],
    }
    for module, parts in anchors.items():
        source = blob(f"physverify/schemes/{module}.py").decode()
        for part in parts:
            assert part in source, (module, part)


def bench_key(path, override):
    return "benchmark/scheme-claims " + json.dumps(["../../" + path, override], sort_keys=True)


def benchmark(original):
    items = original("benchmark/scheme-claims/claims.json")["claims"]
    assert len(items) == 23
    names = {}
    for path, override, positions in [
        (LW, {}, [(0, 0, 0), (0, 0, 1), (0, 1, 0)]),
        (UP, COMBINED, [(18, 0, 0)]),
        (UP, SEPARATE, [(18, 3, 0)]),
    ]:
        matches = [((i, j, k), f) for i, item in enumerate(items)
                   for j, reading in enumerate(item["readings"])
                   for k, f in enumerate(reading["formalization"])
                   if f.get("spec") == "../../" + path and f.get("override", {}) == override]
        assert [pos for pos, _ in matches] == positions
        [claim] = [f for _, f in matches if f["claim"] == CLAIM]
        assert claim["relation"] == "same" and claim["expected"] is True
        names[bench_key(path, override)] = [f["claim"] for _, f in matches]
    return names


def archive(prior):
    blob, original = prior["blob"], prior["original"]
    conventions(blob)
    store = json.loads(blob("papers/scheme-claims/lean_measured_b2cafbe.json"))
    assert (store["commit"], store["file_commit"]) == (prior["RUN"], prior["RETRY"])
    specs = store["specs"]
    assert len(specs) == 107 and sum(len(s["claims"]) for s in specs.values()) == 278
    rows = [(key, i, c) for key, unit in specs.items() for i, c in enumerate(unit["claims"])
            if c["claim"] == CLAIM]
    counts = {("NOT_REFUTED", "empirical"): 9, ("REFUTED_EMPIRICALLY", "empirical"): 4,
              ("VERIFIED", "exact"): 4}
    assert Counter((c["verdict"], c["guarantee"]) for _, _, c in rows) == counts
    assurance = blob("benchmark/sign_cover/ASSURANCE_PIN.md").decode().splitlines()
    for (verdict, guarantee), count in counts.items():
        label = "exact Python only" if guarantee == "exact" else guarantee
        assert f"| {CLAIM} | {verdict} | {label} | {count} |" in assurance

    names = benchmark(original)
    empirical = {"claim": CLAIM, "verdict": "NOT_REFUTED", "guarantee": "empirical"}
    assert specs[UP]["claims"][3] == empirical
    assert specs[bench_key(UP, SEPARATE)]["claims"] == [empirical]
    expected, examples = [], []
    for path, override, i in [(LF, None, 3), (LW, None, 2), (LW, {}, 1), (UP, COMBINED, 0)]:
        key = path if override is None else bench_key(path, override)
        unit = specs[key]
        assert unit["kind"] == ("schemes" if override is None else "bench")
        assert unit["commit"] == prior["RUN"] and unit["key"] == store["key"]
        spec = original(path)
        assert [v["claim"] for v in unit["claims"]] == names.get(key, spec["named_claims"])
        assert unit["claims"][i] == {"claim": CLAIM, "verdict": "VERIFIED", "guarantee": "exact"}
        expected.append((key, i))

        flux, lo, p, lean_flux, theorem = FORMULAS[path]
        assert set(spec) == {"name", "pde", "params", "scheme", "test", "named_claims", "claims"}
        assert spec["params"] == {"a": "1"} and spec["pde"] == {"flux": "a*u"}
        assert spec["scheme"] == {"numerical_flux": flux}
        assert spec["test"] == {"problem": {"kind": "advection-sine", "speed": 1}, "T": 0.25, "lam": 0.5}
        if path == UP:
            assert spec["claims"]["order"] == {"combined": 1, "space": 1, "time": 1}
        # bench._spec merges claims one level deep, replacing the entire order dictionary.
        claims = {**spec["claims"], **(override or {}).get("claims", {})}
        assert claims["order"] == {"combined": p} and claims["consistent_order"] == p
        assert claims["von_neumann_cfl"] == [lo, "1"]
        example = (f"example : Rate {lean_flux} (fun x => Real.sin (2 * Real.pi * x)) {p} "
                   f"((2 * Real.pi)^({p}+1) / (Nat.factorial ({p}+1) : ℝ)) := {theorem}")
        examples.append(example)
        print(key, i, CLAIM, example)
    actual = [(key, i) for key, i, c in rows if c["verdict"] == "VERIFIED"]
    assert sorted(actual) == sorted(expected)
    return store["key"], examples


def check_reports(output):
    required = {
        "PeriodicLinear": """of_coefficients conservative symbol_sq fourier_iff dissipation
            contractive_of_bounds iterate_le triangle_loss contractive_iff fourier_iff_contractive
            signed_growth up_growth lf_update lf_extension_zero lw_update up_update
            lf_iff lw_iff up_iff lf_small lw_small up_small""",
        "PeriodicError": """l1_of_energy transfer transfer_l1 local_defect aligned wrap sample_defect
            profile_rate smooth_remainder smooth_rate lf_rate lw_rate up_rate sine_periodic
            sine_remainder lf_sine lw_sine up_sine""",
    }
    names = {f"{ns}.{name}" for ns, group in required.items() for name in group.split()}
    reports = re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", output)
    assert len(reports) == len(names) and {name for name, _ in reports} == names
    for name, deps in reports:
        assert {d.strip() for d in deps.split(",")} <= {"propext", "Classical.choice", "Quot.sound"}, name
    print(f"Checked {len(reports)} axiom reports.")


def replay():
    if not __debug__:
        raise SystemExit("Enable Python assertions.")
    os.environ.update(GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1")
    prior = prior_checks()
    key, examples = archive(prior)
    os.environ["LEAN_PATH"] = prior["libraries"](key)
    cmd = ["elan", "run", key["lean_toolchain"], "lean"]
    version = subprocess.check_output([*cmd, "--version"], text=True)
    assert "version " + key["lean_toolchain"].split(":v")[1] + "," in version
    print(version.strip(), "Mathlib", key["mathlib_rev"], flush=True)

    imports, body = (HERE / "Error.lean").read_text().split("\n\n", 1)
    source = imports + "\n" + (LINEAR / "Periodic.lean").read_text() + "\n" + body
    source += "\nopen PeriodicLinear PeriodicError\n" + "\n".join(examples) + "\n"
    result = subprocess.run([*cmd, "-j1", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
                            input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(result.stdout, end="")
    result.check_returncode()
    check_reports(result.stdout)
    print(f"Checked {len(examples)} archived occurrences.")


if __name__ == "__main__":
    replay()
