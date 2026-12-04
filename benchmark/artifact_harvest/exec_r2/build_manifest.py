"""Route (b), round 2: writes exec_r2/manifest.json, one row per type-T artifact of round 1 (the 74, from
round1/loader_S6.jsonl): language, status, call path (file:line at the record's commit), reason, seen_by_spike.

    uv run python benchmark/artifact_harvest/exec_r2/build_manifest.py

STATUSES (AMENDMENT route (b) (5), and the brief):
  ACCEPTING                        an adapter that CALLS repository code: a constructor or function returning the
                                   table, or the step function with only its right-hand side replaced by the tagging
                                   probe; positions from the code's own structure.
  NON-ACCEPTING                    an adapter that runs, but clears nothing: statement selection and evaluation, or
                                   positions supplied by the record.
  not executable with exact types  the code that does the arithmetic will not take exact or symbolic values.
  not executable on this VM        a compiled language or compiled extension the VM cannot build (no C++ or Fortran
                                   compiler, no root); a toolchain limit, not a limit of the method.
  not code                         docstring prose or commented-out code; running it needs an edit.
seen_by_spike: the artifact was extracted by exec_spike (EXPLORATORY; exec_spike/results.json executable == true).
Reads only round-1 files and exec_spike/results.json; no round-2 record.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AH = HERE.parent

STATUSES = ("ACCEPTING", "NON-ACCEPTING", "not executable with exact types", "not executable on this VM", "not code")

GODUNOV = "src/Solvers/Solvers_4_Godunov.jl"
SWD = "anuga/shallow_water/shallow_water_domain.py"
TST = "cdac_script/test_DE_gpu.py"
ANUGA_VM = ("anuga's stage arithmetic is in its compiled extension (C/C++/Cython, meson-python); the build at the "
            "commit fails on this VM: meson.build:9 declares 'cpp' and there is no C++ compiler (no root to install "
            "one); built, it would still combine float64 arrays in compiled code (not exact types)")

# (repository, artifact_id) -> (status, call path, reason); every adapter repository is listed in full
ADAPTER_ROWS = {
    ("gimli-org/pyGIMLi", "T0002.1"): ("ACCEPTING", ["pygimli/solver/solver.py:2763 step", "pygimli/solver/solver.py:2768-2772"], None),
    ("gimli-org/pyGIMLi", "T0002.2"): ("ACCEPTING", ["pygimli/solver/solver.py:2763 step", "pygimli/solver/solver.py:2774-2783"], None),
    ("gimli-org/pyGIMLi", "T0002.3"): ("ACCEPTING", ["pygimli/solver/solver.py:2763 step", "pygimli/solver/solver.py:2785-2795"], None),
    ("idaholab/moose", "T0030.1"): ("ACCEPTING", ["test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35-45 solveStep", "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:61 ssprk11"], None),
    ("idaholab/moose", "T0030.2"): ("ACCEPTING", ["test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35-45 solveStep", "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:62 ssprk22"], None),
    ("idaholab/moose", "T0030.3"): ("ACCEPTING", ["test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35-45 solveStep", "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:63-68 ssprk33"], None),
    ("CliMA/ClimaTimeSteppers.jl", "T0007.1"): ("ACCEPTING", ["src/solvers/explicit_tableaus.jl:91-96 ExplicitTableau(::SSP22Heuns)", "src/solvers/explicit_tableaus.jl:27-38"], None),
    ("CliMA/ClimaTimeSteppers.jl", "T0007.2"): ("ACCEPTING", ["src/solvers/explicit_tableaus.jl:104-113 ExplicitTableau(::SSP33ShuOsher)", "src/solvers/explicit_tableaus.jl:27-38"], None),
    ("CliMA/ClimaTimeSteppers.jl", "T0007.3"): ("ACCEPTING", ["src/solvers/explicit_tableaus.jl:122-132 ExplicitTableau(::RK4)", "src/solvers/explicit_tableaus.jl:27-38"], None),
    ("SciML/RootedTrees.jl", "T0001.1"): ("NON-ACCEPTING", ["benchmark/benchmarks.jl:6,12,13"], "statement evaluation (inline table in a benchmark script)"),
    ("SciML/RootedTrees.jl", "T0009.1"): ("NON-ACCEPTING", ["src/RootedTrees.jl:2105-2107"], "statement evaluation (inline table in a precompile workload)"),
    ("SciML/RootedTrees.jl", "T0013.1"): ("not code", ["src/precompile.jl:22-23"], "commented out (each line starts with '#')"),
    ("SciML/RootedTrees.jl", "T0013.2"): ("not code", ["src/precompile.jl:70-71"], "commented out (each line starts with '#')"),
    ("SciML/RootedTrees.jl", "T0015.1"): ("NON-ACCEPTING", ["src/time_integration_methods.jl:26 (jldoctest input)"], "statement evaluation of a doctest input; CONTROL artifact (AMENDMENT route (b) (1))"),
    ("SciML/RootedTrees.jl", "T0019.1"): ("NON-ACCEPTING", ["test/order_conditions_tests.jl:7-9"], "statement evaluation (inline table in a test); CONTROL artifact (AMENDMENT route (b) (1))"),
    ("SciML/RootedTrees.jl", "T0019.2"): ("NON-ACCEPTING", ["test/order_conditions_tests.jl:26-28"], "statement evaluation (inline table in a test)"),
    ("SciML/RootedTrees.jl", "T0019.3"): ("NON-ACCEPTING", ["test/order_conditions_tests.jl:57"], "statement evaluation (inline table in a test)"),
    ("SciML/RootedTrees.jl", "T0019.4"): ("NON-ACCEPTING", ["test/order_conditions_tests.jl:143-145"], "statement evaluation (inline table in a test)"),
    ("SciML/RootedTrees.jl", "T0019.5"): ("NON-ACCEPTING", ["test/order_conditions_tests.jl:172,178,184"], "statement evaluation (inline table in a test)"),
    ("SciML/RootedTrees.jl", "T0019.6"): ("NON-ACCEPTING", ["test/order_conditions_tests.jl:218-220"], "statement evaluation (inline table in a test)"),
    ("mberto79/XCALibre.jl", "T0007.1"): ("not code", [GODUNOV + ":44-47"], "docstring prose (struct RK2, 43-48)"),
    ("mberto79/XCALibre.jl", "T0007.2"): ("not code", [GODUNOV + ":54"], "docstring prose (struct RKJST, 51-58)"),
    ("mberto79/XCALibre.jl", "T0007.3"): ("not code", [GODUNOV + ":54"], "docstring prose (struct RKJST, 51-58)"),
    ("mberto79/XCALibre.jl", "T0007.4"): ("not code", [GODUNOV + ":55"], "docstring prose (struct RKJST, 51-58)"),
    ("mberto79/XCALibre.jl", "T0007.5"): ("NON-ACCEPTING", [GODUNOV + ":63 _rk_alpha(::RKJST{3})"], "function call gives values only; position map (tuple element k -> beta[k][k-1]) supplied by the record; the consuming step (1455-1482, float kernel _rk_stage! 874-888) cannot run under the probe"),
    ("mberto79/XCALibre.jl", "T0007.6"): ("NON-ACCEPTING", [GODUNOV + ":64 _rk_alpha(::RKJST{4})"], "function call gives values only; position map (tuple element k -> beta[k][k-1]) supplied by the record; the consuming step (1455-1482, float kernel _rk_stage! 874-888) cannot run under the probe"),
    ("mberto79/XCALibre.jl", "T0007.7"): ("NON-ACCEPTING", [GODUNOV + ":65 _rk_alpha(::RKJST{5})"], "function call gives values only; position map (tuple element k -> beta[k][k-1]) supplied by the record; the consuming step (1455-1482, float kernel _rk_stage! 874-888) cannot run under the probe"),
    ("mberto79/XCALibre.jl", "T0010.1"): ("not executable with exact types", [GODUNOV + ":1488-1526 step!(::RK2)", GODUNOV + ":843-859", GODUNOV + ":890-902"], "KernelAbstractions kernels write in place into mesh-float field arrays (TF = _get_float(mesh), 1501) and clamp with max(rho, TF(1e-10)) (857, 896)"),
    ("mberto79/XCALibre.jl", "T0010.2"): ("not code", [GODUNOV + ":1485"], "docstring prose (step!(::RK2), 1484-1487)"),
    ("trixi-framework/Trixi.jl", "T1007.2"): ("not code", ["src/time_integration/methods_SSP.jl:41-47"], "comment block (the Butcher tableau drawn in '#' lines inside SimpleSSPRK33's constructor); no Trixi.jl precompile was run, since no Trixi.jl artifact is code"),
    ("GeoscienceAustralia/anuga_core", "T0050.1"): ("not executable on this VM", [SWD + ":7130 _evolve_one_rk2_step_gpu", SWD + ":7315"], ANUGA_VM),
    ("GeoscienceAustralia/anuga_core", "T0054.1"): ("not executable on this VM", [SWD + ":7639 _evolve_one_rk3_step_gpu", SWD + ":7771", SWD + ":7791"], ANUGA_VM),
    ("GeoscienceAustralia/anuga_core", "T0055.1"): ("not code", [SWD + ":7903-7905"], "docstring prose of evolve_one_rk3_step"),
    ("GeoscienceAustralia/anuga_core", "T0056.1"): ("not executable on this VM", [SWD + ":7902 evolve_one_rk3_step", SWD + ":7993", SWD + ":8030", SWD + ":8054-8070"], ANUGA_VM),
    ("GeoscienceAustralia/anuga_core", "T0056.2"): ("not code", [SWD + ":8026"], "commented-out call"),
    ("GeoscienceAustralia/anuga_core", "T0090.1"): ("not executable on this VM", [TST + ":353-428"], ANUGA_VM),
    ("GeoscienceAustralia/anuga_core", "T0090.2"): ("not executable on this VM", [TST + ":352-427"], ANUGA_VM),
    ("GeoscienceAustralia/anuga_core", "T0093.1"): ("not executable on this VM", [TST + ":674-748"], ANUGA_VM),
    ("GeoscienceAustralia/anuga_core", "T0093.2"): ("not executable on this VM", [TST + ":673-747"], ANUGA_VM),
}

LANG_REASON = {
    "fortran": "Fortran source; no Fortran compiler on this VM and no root to install one (not attempted)",
    "c": "C++ source (or C built only inside a C++ project); no C++ compiler on this VM and no root to install one "
         "(not attempted); in-place double buffers would also make exact execution unlikely",
}
ANUGA_C = ("C file of anuga's GPU/OpenMP extension (gcc exists, but the extension is built by meson, which needs a "
           "C++ compiler, meson.build:9; none on this VM, no root); its arithmetic is on float64 device arrays")


def round1_rows():
    rows = []
    for line in (AH / "round1" / "loader_S6.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("type_T"):
            rows.append(r)
    return rows


def spike_seen():
    d = json.loads((AH / "exec_spike" / "results.json").read_text())
    return {(a["repository"], a["artifact_id"]) for a in d["artifacts"] if a.get("executable")}


def build():
    seen = spike_seen()
    out = []
    for r in round1_rows():
        key = (r["repository"], r["artifact_id"])
        lang = r["language"]
        if key in ADAPTER_ROWS:
            status, calls, reason = ADAPTER_ROWS[key]
        elif lang in LANG_REASON:
            status = "not executable on this VM"
            calls = ["%s:%d-%d" % (r["file"], r["lines"][0], r["lines"][1])]
            reason = ANUGA_C if r["repository"] == "GeoscienceAustralia/anuga_core" else LANG_REASON[lang]
        else:
            raise SystemExit("no manifest row for %r" % (key,))
        assert status in STATUSES, status
        out.append({"repository": r["repository"], "artifact_id": r["artifact_id"], "chunk": r["chunk"],
                    "file": r["file"], "lines": r["lines"], "language": lang, "inactive": r["inactive"],
                    "step_code": r["step_code"], "status": status, "call_path": calls, "reason": reason,
                    "seen_by_spike": key in seen})
    counts = {s: sum(1 for x in out if x["status"] == s) for s in STATUSES}
    return {"population": "the 74 type-T artifacts of round1/loader_S6.jsonl", "n": len(out),
            "counts": counts, "seen_by_spike": sum(1 for x in out if x["seen_by_spike"]), "artifacts": out}


def main():
    m = build()
    (HERE / "manifest.json").write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")
    print(m["n"], m["counts"], "seen_by_spike", m["seen_by_spike"])


if __name__ == "__main__":
    main()
