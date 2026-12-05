"""Round 4 harvest: the adapter manifest for the 59 maps of the PIN R4 population (benchmark/ARTIFACT_PREREG.md s14).

Writes benchmark/stepmap/adapters/harvest_r4/manifest.json (and the Julia instance files of the two round-4
templates): for every kept map of population_r4.json (14 DIRECT, 45 DELEGATE; delegate_sample_r4.json lists all 45)
either the adapter configurations with each file's sha256 and every choice the source does not force, or 'no
adapter' with ONE reason from the AMENDMENT D list, the cited line and one line why. Written and committed before any
of these maps is called; no map is called here. Usage: uv run python benchmark/stepmap/harvest_adapters_r4.py

THE RULE is AMENDMENT D's (harvest_adapters.py docstring: R0, R1, R2', R3, NO ADAPTER), applied as follows:
* REUSED. A map that had an adapter in round 3 (7 maps) keeps its round-3 manifest entry unchanged: the same
  adapter, template and instance files, byte-identical, with the sha256 the round-3 manifest records
  (adapters/harvest/manifest.json, sha256 in REUSED_MANIFEST_SHA256).
* CARRIED. A map seen in round 3 without an adapter (16 maps) keeps its round-3 'no adapter' reading
  (adapters/harvest/reasons.json: reason, cite, evidence). That reading was made under the same rule R2' from the
  same source tree; round 4 changes the population gate, not the adapter rule, so the reading is not redone.
* NEW. A map not seen in round 3 (36 maps) is read here, from its own code at the record commit (READING below,
  one entry per map, cited path:line). Where the map passed the population gate through one level (s14 R4-(iii)
  AMENDMENT), the one-level record of population_r4.json (callee and call path:line) is copied into the entry.
  Two maps get an adapter, each from a new template written from a round-3 template:
  - ClimaTimeSteppers step_u!(integrator) (src/integrators.jl:449): template cts__TimeStepperIntegrator.jl (from
    adapters/harvest/cts__RosenbrockCache.jl), one instance per algorithm type that CTS.init can pair with it from
    the five inputs (CTS_ALGS); the algorithm families it cannot pair are listed with why (CTS_EXCLUDED).
  - Trixi.jl step! for SimpleIntegrator3Sstar (methods_3Sstar.jl:175): template trixi__SimpleIntegrator3Sstar.jl
    (from adapters/harvest/trixi__SimpleIntegrator2N.jl), one instance per SimpleAlgorithm3Sstar subtype.
  Every other new map has 'no adapter' with one reason.
No adapter is smoke-tested here or later: the round-4 brief forbids calling any map before the scored run, so the
AMENDMENT D (iii) pre-run check ('constructs and steps') is not done; an adapter that fails in the run is UNKNOWN
'adapter construction failed: <error>' (or the run's crash cause) and is not patched.
"""
from __future__ import annotations

import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "adapters", "harvest_r4")
R3_MANIFEST = os.path.join(HERE, "adapters", "harvest", "manifest.json")
R3_REASONS = os.path.join(HERE, "adapters", "harvest", "reasons.json")
REUSED_MANIFEST_SHA256 = "6ea0bfc9edee7ad121b629da8e0e509f5d037c5f483d4f4ae89b46f44f1dcbde"
NO_ADAPTER_REASONS = ("not a step map", "needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)",
                      "f is not a right-hand side of y", "signature unreadable")
NSM, MESH = NO_ADAPTER_REASONS[0], NO_ADAPTER_REASONS[1]

CTS_TEMPLATE = "benchmark/stepmap/adapters/harvest_r4/cts__TimeStepperIntegrator.jl"
TRIXI3S_TEMPLATE = "benchmark/stepmap/adapters/harvest_r4/trixi__SimpleIntegrator3Sstar.jl"
CTS_MAP = "CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u!"
TRIXI3S_MAP = "trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step!"

# Algorithm types CTS.init pairs with step_u!(integrator) from the five inputs, each with its definition line
# (record commit 70702b2133e965d9c78f4d082e8b16a039b4efe1, src/solvers/).
CTS_ALGS = (
    # IMEXARKAlgorithmName, Unconstrained (IMEXARKCache, imex_ark.jl:69)
    ("ARS111", "imex_tableaus.jl:192"), ("ARS121", "imex_tableaus.jl:204"), ("ARS122", "imex_tableaus.jl:219"),
    ("ARS233", "imex_tableaus.jl:235"), ("ARS232", "imex_tableaus.jl:260"), ("ARS222", "imex_tableaus.jl:285"),
    ("ARS343", "imex_tableaus.jl:309"), ("ARS443", "imex_tableaus.jl:347"),
    ("IMKG232a", "imex_tableaus.jl:415"), ("IMKG232b", "imex_tableaus.jl:426"), ("IMKG242a", "imex_tableaus.jl:437"),
    ("IMKG242b", "imex_tableaus.jl:452"), ("IMKG243a", "imex_tableaus.jl:467"), ("IMKG252a", "imex_tableaus.jl:483"),
    ("IMKG252b", "imex_tableaus.jl:498"), ("IMKG253a", "imex_tableaus.jl:513"), ("IMKG253b", "imex_tableaus.jl:529"),
    ("IMKG254a", "imex_tableaus.jl:545"), ("IMKG254b", "imex_tableaus.jl:560"), ("IMKG254c", "imex_tableaus.jl:575"),
    ("IMKG342a", "imex_tableaus.jl:590"), ("IMKG343a", "imex_tableaus.jl:615"),
    ("DBM453", "imex_tableaus.jl:805"), ("HOMMEM1", "imex_tableaus.jl:843"), ("ARK437L2SA1", "imex_tableaus.jl:904"),
    ("ARK548L2SA2", "imex_tableaus.jl:991"),
    # IMEXSSPRKAlgorithmName, SSP constraint (IMEXSSPRKCache, imex_ssprk.jl:33)
    ("SSP222", "imex_tableaus.jl:670"), ("SSP322", "imex_tableaus.jl:693"), ("SSP332", "imex_tableaus.jl:717"),
    ("SSP433", "imex_tableaus.jl:772"),
    # ERKAlgorithmName via ExplicitAlgorithm (RK4 Unconstrained -> IMEXARKCache; the two SSPRK names -> SSP)
    ("RK4", "explicit_tableaus.jl:121"), ("SSP22Heuns", "explicit_tableaus.jl:90"),
    ("SSP33ShuOsher", "explicit_tableaus.jl:103"),
    # RosenbrockAlgorithmName (RosenbrockCache, rosenbrock.jl:154)
    ("SSPKnoth", "rosenbrock.jl:277"),
)
CTS_EXCLUDED = (
    "LowStorageRungeKutta2N (LSRKEulerMethod, LSRK54CarpenterKennedy, LSRK144NiegemannDiehlBusch): not instantiated; "
    "init_cache builds the tableau in the state's element type, tableau(alg, eltype(du)) (lsrk.jl:49-51), and "
    "the step calls f in the incrementing form f(du, u, p, t, 1, A) (lsrk.jl:65), so through CTS.init the tableau "
    "would be converted to the probe's form type; the 2-argument map step_u!(int, ::LowStorageRungeKutta2NIncCache) "
    "(lsrk.jl:56) is probed by its own round-3 R0 adapter (RT = Float64)",
    "Multirate (multirate.jl:31), MultirateInfinitesimalStep (mis.jl:17) and WickerSkamarockRungeKutta "
    "(wickerskamarock.jl:15): not instantiated; their caches need a split right-hand side (prob.f isa SplitFunction, "
    "multirate.jl:71; prob.f.f1, mis.jl:95, wickerskamarock.jl:55), a fast/slow split that is not one of the five "
    "inputs",
)
CTS_CHOICES = [
    "algorithm: every algorithm type CTS.init pairs with step_u!(integrator) from the five inputs, one config each: "
    "the 26 Unconstrained IMEXARKAlgorithmName types and the 4 IMEXSSPRKAlgorithmName types as "
    "IMEXAlgorithm(name, NewtonsMethod()), RK4 / SSP22Heuns / SSP33ShuOsher as ExplicitAlgorithm(name), SSPKnoth as "
    "RosenbrockAlgorithm(tableau(SSPKnoth()))",
    *("excluded algorithm family: " + x for x in CTS_EXCLUDED),
    "f enters as the explicit tendency T_exp! of ClimaODEFunction only (T_imp! = nothing: no Newton cache, "
    "imex_ark.jl:53-55, implicit increments NullBroadcasted, imex_ark.jl:82-83, so an IMEX algorithm runs its explicit "
    "tableau alone; for SSPKnoth W = nothing and J = 0, rosenbrock.jl:121-125, as in round 3)",
    "NewtonsMethod() with its defaults for the IMEX constructors (unused without T_imp!)",
    "f!(du, u, p, t) = (du .= f(t, u)); p = nothing",
    "tspan = (t0, t0 + h); init(prob, alg; dt = h, save = false); int.u is prob.u0, so y0 is copied",
    "state shape (2,), the probe's element type",
]
TRIXI3S_ALGS = (("HypDiffN3Erk3Sstar52", "methods_3Sstar.jl:17"),
                ("ParsaniKetchesonDeconinck3Sstar94", "methods_3Sstar.jl:57"),
                ("ParsaniKetchesonDeconinck3Sstar32", "methods_3Sstar.jl:109"))
TRIXI3S_CHOICES = [
    "algorithm: each SimpleAlgorithm3Sstar subtype in methods_3Sstar.jl (HypDiffN3Erk3Sstar52 :17, "
    "ParsaniKetchesonDeconinck3Sstar94 :57, ParsaniKetchesonDeconinck3Sstar32 :109), one config each",
    "f!(du, u, p, t) = (du .= f(t, u)): step! calls prob.f(du, u, p, t_stage) (methods_3Sstar.jl:193; the wrapper "
    "is ours)",
    "p omitted (SciMLBase NullParameters; step! only forwards it to f)",
    "callback = nothing (the default; no callback runs)",
    "tspan = (t0, t0 + 10h): only limit_dt! and tstops read the end; dt stays h",
    "state shape (2,), the probe's element type (no Float64 conversion)",
]

# The round-4 reading of every NEW map without an adapter: id -> (reason, cite, why). Read from the map's own code
# at the record commit (/tmp/w0708/h3/src/<repo>, the round-3 checkouts); no map was called.
PERK_WHY = ("the algorithm object {alg} cannot be built from the five inputs: its file constructor asserts a "
            "coefficient file a_<S>.txt for every stage count ({f}), and the other constructors need a "
            "semidiscretization or eigenvalues and the Convex/ECOS stability optimisation ({g}); the step map itself "
            "is not reached")
READING = {
    "CliMA/ClimaTimeSteppers.jl:src/nl_solvers/newtons_method.jl:567:solve_krylov!": (
        NSM, "src/nl_solvers/newtons_method.jl:567",
        "Krylov solve for the Newton correction Δx inside NewtonsMethod; no state is advanced in time"),
    "CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:110:update_stage!": (
        NSM, "src/solvers/imex_ark.jl:110",
        "recursion over a tuple of stage indices, one stage update each (111-112); the step is step_u! "
        "(imex_ark.jl:69)"),
    "CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:114:update_stage!": (
        NSM, "src/solvers/imex_ark.jl:114",
        "one stage of the IMEX ARK step (stage value, implicit solve, stage tendencies); the step is step_u! "
        "(imex_ark.jl:69)"),
    "CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:177:solve_stage_implicit!": (
        NSM, "src/solvers/imex_ark.jl:177",
        "implicit solve of one stage equation (Newton on the stage value), not a step"),
    "CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ssprk.jl:141:update_stage!": (
        NSM, "src/solvers/imex_ssprk.jl:141",
        "one stage of the IMEX SSPRK step; the step is step_u! of IMEXSSPRKCache"),
    "WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:13:solve_step!": (
        MESH, "src/vfvm_solver.jl:13",
        "one implicit time step of a VoronoiFVM SystemState (a PDE system discretised on a grid, solved by Newton); "
        "the state and its right-hand side come from the system, not from a user f of y"),
    "WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:267:solve_transient!": (
        MESH, "src/vfvm_solver.jl:267",
        "transient driver over a VoronoiFVM SystemState (grid-discretised PDE system); no user f of y"),
    "WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:551:CommonSolve.solve!": (
        MESH, "src/vfvm_solver.jl:551",
        "solve! of a VoronoiFVM SystemState (state::SystemState, 552); needs the discretised system and grid"),
    "gimli-org/pyGIMLi:pygimli/frameworks/inversion.py:376:InversionBase.oneStep": (
        NSM, "pygimli/frameworks/inversion.py:376",
        "one iteration of an inversion (modelUpdate, lineSearch, 378-381), not a time step"),
    "gimli-org/pyGIMLi:pygimli/frameworks/inversion.py:731:GaussNewtonInversion.modelUpdate": (
        NSM, "pygimli/frameworks/inversion.py:731", "Gauss-Newton model update of an inversion (Jacobian, 738)"),
    "gimli-org/pyGIMLi:pygimli/frameworks/lsqrinversion.py:28:LSQRInversion.oneStep": (
        NSM, "pygimli/frameworks/lsqrinversion.py:28", "one LSQR inversion step (Jacobian, 35), not a time step"),
    "gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:416:MethodManager.invert": (
        NSM, "pygimli/frameworks/methodManager.py:416", "runs a data inversion (docstring 417-420)"),
    "gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:809:MeshMethodManager.invert": (
        NSM, "pygimli/frameworks/methodManager.py:809", "runs a mesh-based data inversion (docstring 810)"),
    "gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:892:MeshMethodManager.showFit": (
        NSM, "pygimli/frameworks/methodManager.py:892", "plots data and the inversion response (GUI)"),
    "gimli-org/pyGIMLi:pygimli/frameworks/modelling.py:119:Modelling.__call__": (
        NSM, "pygimli/frameworks/modelling.py:119", "calls the forward operator's response (121)"),
    "gimli-org/pyGIMLi:pygimli/physics/em/hemmodelling.py:79:HEMmodelling.response_mt": (
        NSM, "pygimli/physics/em/hemmodelling.py:79", "forward response of an EM model (81)"),
    "gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:262:VMDTimeDomainModelling.calcRhoa": (
        NSM, "pygimli/physics/em/vmd.py:262", "apparent resistivity from a transient EM field (264-273)"),
    "gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:279:VMDTimeDomainModelling.calcEphiT": (
        NSM, "pygimli/physics/em/vmd.py:279",
        "radial electric field on a time grid by a Hankel transform (282-290), not a step of an ODE"),
    "gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:72:VMDModelling.calcEPhiF": (
        NSM, "pygimli/physics/em/vmd.py:72", "frequency-domain EM field of a vertical magnetic dipole (73-78)"),
    "gimli-org/pyGIMLi:pygimli/physics/ert/ertModelling.py:204:ERTModelling.response": (
        NSM, "pygimli/physics/ert/ertModelling.py:204", "ERT forward response (apparent resistivity, 205)"),
    "gimli-org/pyGIMLi:pygimli/physics/ert/ertModelling.py:347:ERTModellingReference.createJacobian": (
        NSM, "pygimli/physics/ert/ertModelling.py:347", "builds the ERT Jacobian matrix (348)"),
    "gimli-org/pyGIMLi:pygimli/physics/ert/ipModelling.py:8:IPSeigelModelling.__init__": (
        NSM, "pygimli/physics/ert/ipModelling.py:8", "constructor of an IP forward operator (9-19)"),
    "gimli-org/pyGIMLi:pygimli/physics/traveltime/modelling.py:102:TravelTimeDijkstraModelling.response": (
        NSM, "pygimli/physics/traveltime/modelling.py:102", "travel-time forward response (103-106)"),
    "gimli-org/pyGIMLi:pygimli/physics/ves/vesModelling.py:442:VESRhoModelling.response": (
        NSM, "pygimli/physics/ves/vesModelling.py:442", "VES forward response (443-444)"),
    "gimli-org/pyGIMLi:pygimli/solver/solver.py:2739:RungeKutta.run": (
        NSM, "pygimli/solver/solver.py:2739",
        "driver loop: start() then nSteps calls of step() (2741-2744); start() sets time = 0 (2752), so no t0 can be "
        "given; the step map is step() (2763), probed by its own round-3 R0 adapter"),
    "mdolab/adflow:adflow/pyADflow.py:1847:ADFLOW.solveCL": (
        NSM, "adflow/pyADflow.py:1847",
        "solves the flow for a target lift coefficient by iterating on the angle of attack (CLStar, tol, maxIter, "
        "1850-1856); not a time step"),
    "simpeg/simpeg:examples/20-published/plot_heagyetal2017_casing.py:432:PrimSecCasingExample.solvePrimary": (
        MESH, "examples/20-published/plot_heagyetal2017_casing.py:432",
        "computes the fields of a primary simulation on a mesh (primaryProblem.fields(m), 437); round 3 read its "
        "sibling solveSecondary (605) the same way"),
    "simpeg/simpeg:simpeg/electromagnetics/static/induced_polarization/simulation.py:130:BaseIPSimulation.forward": (
        NSM, "simpeg/electromagnetics/static/induced_polarization/simulation.py:130",
        "predicted IP data, Jvec(m, m) (131), not a time step"),
    "simpeg/simpeg:simpeg/electromagnetics/static/spectral_induced_polarization/simulation.py:428:"
    "BaseSIPSimulation.forward": (
        NSM, "simpeg/electromagnetics/static/spectral_induced_polarization/simulation.py:428",
        "predicted spectral IP data (429-438), not a time step"),
    "usnistgov/fipy:fipy/terms/__init__.py:6:ExplicitVariableError.__init__": (
        NSM, "fipy/terms/__init__.py:6", "exception constructor (7)"),
    "trixi-framework/Trixi.jl:src/semidiscretization/semidiscretization_euler_gravity.jl:238:rhs_hyperbolic!": (
        NSM, "src/semidiscretization/semidiscretization_euler_gravity.jl:238",
        "the semidiscretization's right-hand side du = RHS(u, t) (Euler solver plus gravity update, 249-252), not a "
        "step"),
    "trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:147:solve!": (
        NSM, "src/time_integration/methods_SSP.jl:147",
        "driver loop: step!(integrator) until finalstep (152-154); round 3 read solve! (time_integration.jl:111) "
        "the same way; the step map is step! (methods_SSP.jl:170), probed by its own adapter"),
    "trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:241:step!": (
        MESH, "src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:152",
        PERK_WHY.format(alg="PairedExplicitRK3", f="methods_PERK3.jl:152-160, 82-86",
                        g="methods_PERK3.jl:164-182, 42; ext/TrixiConvexECOSExt.jl:113")),
    "trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl:282:step!": (
        MESH, "src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl:152",
        PERK_WHY.format(alg="PairedExplicitRK4", f="methods_PERK4.jl:152-160, 80-83 (the assert at 83 runs for S = 5 too)",
                        g="methods_PERK4.jl:164-182, 42; ext/TrixiConvexECOSExt.jl:113")),
}


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def rel(p):
    return os.path.relpath(p, ROOT)


def write_instance(template, alg, label):
    name = os.path.basename(template).removesuffix(".jl")
    path = os.path.join(OUT, f"{name}__{alg}.jl")
    with open(path, "w") as fh:
        fh.write(f"# Round 4 harvest adapter instance (AMENDMENT D, rule R2'): template {os.path.basename(template)} "
                 f"with the algorithm type {alg}.\n"
                 "# (Base.include: run_probe.jl loads this file into a bare Module, which has no include of its own)\n"
                 f"const ALG = :{alg}\n"
                 f"Base.include(@__MODULE__, joinpath(@__DIR__, \"{os.path.basename(template)}\"))\n")
    return {"adapter": rel(path), "config": f"{label} {alg}", "sha256": sha256(path),
            "template": template, "template_sha256": sha256(os.path.join(ROOT, template))}


def kept_maps():
    pop = json.load(open(os.path.join(HERE, "population_r4.json")))
    return sorted((c for c in pop["candidates"] if c["kept"]), key=lambda c: c["id"])


def main():
    os.makedirs(OUT, exist_ok=True)
    assert sha256(R3_MANIFEST) == REUSED_MANIFEST_SHA256, "round-3 manifest changed"
    r3 = json.load(open(R3_MANIFEST))["maps"]
    reasons = json.load(open(R3_REASONS))["maps"]
    pop13 = {c["id"]: c for c in json.load(open(os.path.join(HERE, "population.json")))["candidates"]}
    ds = json.load(open(os.path.join(HERE, "delegate_sample_r4.json")))
    maps = {}
    for c in kept_maps():
        mid = c["id"]
        e = {"repo": c["repo"], "language": c["language"], "adapter_kind": pop13[mid]["adapter_kind"],
             "stratum": c["stratum"], "passed_on": c["passed_on"], "seen_in_round3": c["seen_in_round3"],
             "one_level": ({k: {f: v[f] for f in ("callee", "definition", "call")} for k, v in c["via"].items()}
                           if c.get("via") else None)}
        if mid in r3 and r3[mid].get("adapter"):
            old = r3[mid]
            for cfg in old["configs"]:
                assert sha256(os.path.join(ROOT, cfg["adapter"])) == cfg["sha256"], cfg["adapter"]
                if "template" in cfg:
                    assert sha256(os.path.join(ROOT, cfg["template"])) == cfg["template_sha256"], cfg["template"]
            e.update({k: old[k] for k in ("adapter", "rule", "configs", "choices", "runner") if k in old})
            e["adapter_mediated"] = bool(old.get("adapter_mediated"))
            if "template_key" in old:
                e["template_key"] = old["template_key"]
            e["source"] = (f"round-3 manifest (adapters/harvest/manifest.json sha256 {REUSED_MANIFEST_SHA256}), "
                           "entry and files reused byte-identical")
        elif c["seen_in_round3"]:
            rd = reasons[mid]
            assert rd["decision"] == "no adapter" and rd["reason"] in NO_ADAPTER_REASONS, mid
            e.update({"adapter": False, "rule": "R2'", "reason": rd["reason"], "cite": rd["cite"],
                      "why": rd["evidence"],
                      "source": "carried from the round-3 reading (adapters/harvest/reasons.json), unchanged"})
        elif mid == CTS_MAP:
            e.update({"adapter": True, "rule": "R2'", "adapter_mediated": True, "runner": "jl",
                      "template_key": "CliMA/ClimaTimeSteppers.jl:TimeStepperIntegrator(init)",
                      "configs": [write_instance(CTS_TEMPLATE, a, "ClimaTimeSteppers step_u!(integrator)")
                                  for a, _ in CTS_ALGS],
                      "algorithm_definitions": {a: f"src/solvers/{d}" for a, d in CTS_ALGS},
                      "choices": CTS_CHOICES, "source": "round-4 reading (new template from cts__RosenbrockCache.jl)"})
        elif mid == TRIXI3S_MAP:
            e.update({"adapter": True, "rule": "R2'", "adapter_mediated": True, "runner": "jl",
                      "template_key": "trixi-framework/Trixi.jl:SimpleIntegrator3Sstar",
                      "configs": [write_instance(TRIXI3S_TEMPLATE, a, "Trixi step! SimpleIntegrator3Sstar")
                                  for a, _ in TRIXI3S_ALGS],
                      "algorithm_definitions": {a: f"src/time_integration/{d}" for a, d in TRIXI3S_ALGS},
                      "choices": TRIXI3S_CHOICES,
                      "source": "round-4 reading (new template from trixi__SimpleIntegrator2N.jl)"})
        else:
            reason, cite, why = READING[mid]
            assert reason in NO_ADAPTER_REASONS
            e.update({"adapter": False, "rule": "R2'", "reason": reason, "cite": cite, "why": why,
                      "source": "round-4 reading"})
        maps[mid] = e
    assert len(maps) == 59 and set(READING) <= set(maps)
    deleg = sorted(i for i, e in maps.items() if e["stratum"] == "DELEGATE")
    assert deleg == sorted(ds["ids"]) and len(deleg) == 45
    counts = {}
    for e in maps.values():
        k = ("adapter (" + ("reused " if "round-3 manifest" in e["source"] else "new ") + e["rule"] + ")"
             if e["adapter"] else e["reason"])
        d = counts.setdefault(e["stratum"], {})
        d[k] = d.get(k, 0) + 1
    doc = {"what": "round 4 harvest adapter manifest (harvest_adapters_r4.py; AMENDMENT D rule, s14 PIN R4 "
                   "population): id -> adapter configurations with sha256 and the choices the source does not "
                   "force, or 'no adapter' with one reason, cite and why. Committed before any of these maps is "
                   "called.",
           "population_r4_json_sha256": sha256(os.path.join(HERE, "population_r4.json")),
           "delegate_sample_r4_json_sha256": sha256(os.path.join(HERE, "delegate_sample_r4.json")),
           "round3_manifest_sha256": REUSED_MANIFEST_SHA256,
           "round3_reasons_json_sha256": sha256(R3_REASONS),
           "harvest_adapters_r4_py_sha256": sha256(os.path.abspath(__file__)),
           "counts": counts, "maps": maps}
    with open(os.path.join(OUT, "manifest.json"), "w") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
