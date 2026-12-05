"""Round 3 harvest: the adapter manifest (benchmark/ARTIFACT_PREREG.md s13; PIN 13.2 population, AMENDMENT (a)).

Writes benchmark/stepmap/adapters/harvest/manifest.json: for every map of the harvest set (the 242 DIRECT maps and the
150 ids of delegate_sample.json, sorted by id within each stratum) either the adapter that turns it into a step map
step(t, y, h, f), with the file's sha256 and every choice the source does not force, or 'no adapter' with one line
why. Written before any harvested map is called; no map is called here. Usage:
  uv run python benchmark/stepmap/harvest_adapters.py [--src /tmp/w0708/h3/src]
The source tree is read only to find a Python definition's parameter list (Julia's comes from population.json).

THE RULE (benchmark/ARTIFACT_PREREG.md s13, AMENDMENT D; applied to EVERY map of the harvest set, in this order,
the first that decides wins). It replaces an earlier rule R0-R3 whose R2 refused every object, instance, local,
global-julia and delegate map outright (3 of 392 maps had an adapter); that rule was committed and superseded before
any harvested map was called, and its commit is kept as history.
R0  The map has an adapter in the pinned 13.5 harness: pyGIMLi RungeKutta.step (adapters/pygimli.py) and moose
    SSPRK.solveStep (adapters/moose.py), reused unchanged; ClimaTimeSteppers step_u! for
    LowStorageRungeKutta2NIncCache, whose integrator stub is the pinned julia/run_mutants.jl make_step, ported to the
    loaded package (adapters/harvest/cts_lsrk_step_u__<alg>.jl, one per algorithm type the source pairs with that
    cache: the three LowStorageRungeKutta2N subtypes in lsrk.jl).
R1  The parameter list cannot be read (Python: no def at path:line, or the file does not parse; Julia: no
    signature_args): no adapter, reason 'signature unreadable'.
R2' adapter_kind is object, instance, local, global-julia or delegate (f enters through an object, an instance, a
    local name, a global method or another definition): an adapter exists iff what the map needs can be built with
    the REPOSITORY'S OWN PUBLIC API (its constructors / init functions, as its own tests, examples or elixirs use
    them) from only (right-hand side f, algorithm or tableau object, initial state y0, step size h, start time t0);
    the map is then called once and y_{n+1} is read from the state it returns or mutates. There is ONE template per
    (repository, object type), applied unchanged to every map of that type and instantiated per algorithm type the
    source pairs with the map (as R0 does for the LSRK subtypes); no per-map edits. Every choice the source does not
    force is listed in the manifest. A template whose building fails for a map gives UNKNOWN 'adapter construction
    failed: <error>' at run time and is not patched.
R3  adapter_kind is argument or signature. Every required parameter (self/cls dropped; Python parameters with
    defaults, *args, **kwargs and Julia kwargs/args varargs are optional) must take a role by its exact name:
      F  the parameter call_recipe names ('with f passed as parameter X');
      Y  state: y u u0 y0 yn Y U q phi phi_old u_old uold y_old u_n y_n state;
      H  step size: h dt dT DT Δt delta_t deltat timestep time_step dt_;
      T  time: t t0 tn t_n t_old told time T;
      P  p (a parameters argument, filled with None/nothing: recorded as a choice).
    A map that passes R3 and has no R0 adapter gets the generic template.
NO ADAPTER. Every other map has 'no adapter' with ONE reason from this list, read from the map's own code and cited
path:line: 'not a step map' (quadrature/integrate, boundary condition, mesh adaptation, solver set-up, GUI,
callback, ...), 'needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)', 'f is not a right-hand side of y',
'signature unreadable'. For an R3 map that fails R3 the mechanical R3 result (e.g. 'no state parameter') is kept
beside the reason. The reasons are assigned before the run, kept in adapters/harvest/reasons.json and frozen into the
manifest, whose sha256 is recorded in the run commit before the first harvested map is called; no reason is revised
after any verdict exists. 'no adapter' is an UNKNOWN cause, reported per stratum and repository by reason; it never
leaves the denominator (the population is pinned) and never counts toward 13.8.
NO PEEKING. Before the run an adapter is checked only for 'constructs, and one step on a trivial problem returns a
finite array of the right shape' (smoke_adapters.py); no reference value, order or verifier call. No map of the
harvest set is called while the adapters are written.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "adapters", "harvest", "manifest.json")

STATE = {"y", "u", "u0", "y0", "yn", "Y", "U", "q", "phi", "phi_old", "u_old", "uold", "y_old", "u_n", "y_n", "state"}
STEP = {"h", "dt", "dT", "DT", "Δt", "delta_t", "deltat", "timestep", "time_step", "dt_"}
TIME = {"t", "t0", "tn", "t_n", "t_old", "told", "time", "T"}
R2_KINDS = {"object", "instance", "local", "global-julia", "delegate"}

PYG = "gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step"
MOOSE = "idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep"
CTS_LSRK = "CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!"
LSRK_ALGS = ("LSRK144NiegemannDiehlBusch", "LSRK54CarpenterKennedy", "LSRKEulerMethod")


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def r0(cid):
    """The R0 adapter entry, or None."""
    rel = lambda p: os.path.relpath(p, ROOT)  # noqa: E731
    if cid == PYG:
        f = os.path.join(HERE, "adapters", "pygimli.py")
        return {"language": "python", "runner": "py", "configs": [
            {"config": f"pyGIMLi RungeKutta.step order={o}", "adapter": rel(f), "sha256": sha256(f)}
            for o in (1, 3, 4, 5)],
            "choices": ["orders 1, 3, 4, 5 (rk.order is set by the adapter; the 13.5 adapter's set, reused)",
                        "solver = SimpleNamespace(explicitRHS=lambda u, t: f(t, u)) (argument order from the call "
                        "site solver.py, glue)",
                        "start() not called: time, dt, tMax = 1, u, resU = 0 set on the instance as start() would"]}
    if cid == MOOSE:
        f = os.path.join(HERE, "adapters", "moose.py")
        return {"language": "python", "runner": "py", "configs": [
            {"config": f"moose SSPRK.solveStep {n}", "adapter": rel(f), "sha256": sha256(f)}
            for n in ("ssprk11", "ssprk22", "ssprk33")],
            "choices": ["tables ssprk11, ssprk22, ssprk33 (every SSPRK instance the file defines)"]}
    if cid == CTS_LSRK:
        cfgs = []
        for a in LSRK_ALGS:
            f = os.path.join(HERE, "adapters", "harvest", f"cts_lsrk_step_u__{a}.jl")
            cfgs.append({"config": f"ClimaTimeSteppers step_u! {a}", "adapter": rel(f), "sha256": sha256(f)})
        return {"language": "julia", "runner": "jl", "configs": cfgs,
                "choices": ["algorithm: each of the 3 LowStorageRungeKutta2N subtypes in lsrk.jl, one config each",
                            "tableau(alg, Float64) (RT = Float64)", "state shape (2,)", "p = nothing",
                            "integrator = NamedTuple stub (u, p, t, dt, sol.prob.f) of the pinned 13.5 harness",
                            "f!(du, u, p, t, a, b): du .= a .* f(t, u) .+ b .* du (the incrementing call form the "
                            "lsrk.jl docstring states)"]}
    return None


def py_params(src, c):
    path = os.path.join(src, c["repo"].replace("/", "__"), c["path"])
    try:
        with open(path, "rb") as fh:
            tree = ast.parse(fh.read().lstrip(b"\xef\xbb\xbf"))
    except Exception as e:      # noqa: BLE001
        return None, f"source does not parse here ({type(e).__name__})"
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno == c["line"]:
            a = n.args
            pos = a.posonlyargs + a.args
            req = [q.arg for q in pos[:len(pos) - len(a.defaults)]]
            req += [q.arg for q, d in zip(a.kwonlyargs, a.kw_defaults) if d is None]
            return req, None
    return None, "no def at the listed line"


def jl_params(c):
    sig = c.get("signature_args")
    if sig is None:
        return None, "no signature_args in population.json"
    out = []
    for s in sig:
        nm = s.split("::")[0].strip()
        if nm in ("kwargs", "args"):
            continue
        out.append(nm if nm else s)
    return out, None


def classify(src, c):
    e = r0(c["id"])
    if e is not None:
        return {"adapter": True, "rule": "R0", **e}
    req, err = (py_params(src, c) if c["language"] == "python" else jl_params(c))
    if req is None:
        return {"adapter": False, "rule": "R1", "why": err}
    if c["adapter_kind"] in R2_KINDS:
        ev = ", ".join(sorted({x["expr"] for x in c["f_evidence"]}))[:120]
        return {"adapter": False, "rule": "R2",
                "why": f"f enters via {c['adapter_kind']} ({ev}); the object or callee is not buildable from the "
                       f"signature"}
    if req and req[0] in ("self", "cls"):
        req = req[1:]
    m = re.search(r"with f passed as parameter (\S+)", c["call_recipe"])
    fp = m.group(1) if m else None
    roles = {}
    for q in req:
        roles[q] = ("F" if q == fp else "Y" if q in STATE else "H" if q in STEP else "T" if q in TIME
                    else "P" if q == "p" else None)
    vals = set(roles.values())
    if "Y" not in vals:
        why = "no state parameter"
    elif "H" not in vals:
        why = "no step-size parameter"
    elif None in vals:
        why = "unfilled " + ", ".join(q for q, r in roles.items() if r is None)
    elif "F" not in vals:
        why = "f is not a parameter"
    else:
        why = "passes R3 but no generic-template adapter was written (not expected at this population)"
    return {"adapter": False, "rule": "R3", "why": f"{why} (required: {', '.join(req) or 'none'})"}


def harvest_set():
    pop = json.load(open(os.path.join(HERE, "population.json")))
    ds = json.load(open(os.path.join(HERE, "delegate_sample.json")))
    byid = {c["id"]: c for c in pop["candidates"]}
    direct = sorted(c["id"] for c in pop["candidates"] if c["in_scope"] and c["adapter_kind"] != "delegate")
    deleg = sorted(ds["ids"])
    return byid, direct, deleg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/tmp/w0708/h3/src")
    a = ap.parse_args()
    byid, direct, deleg = harvest_set()
    assert len(direct) == 242 and len(deleg) == 150 and not set(direct) & set(deleg)
    maps = {}
    for stratum, ids in (("DIRECT", direct), ("DELEGATE", deleg)):
        for i in ids:
            c = byid[i]
            maps[i] = {"stratum": stratum, "repo": c["repo"], "language": c["language"],
                       "adapter_kind": c["adapter_kind"], **classify(a.src, c)}
    n = {s: sum(1 for m in maps.values() if m["stratum"] == s and m["adapter"]) for s in ("DIRECT", "DELEGATE")}
    doc = {"what": "round 3 harvest adapter manifest (harvest_adapters.py); id -> adapter files with sha256, or "
                   "'no adapter' with the rule and one line why",
           "population_json_sha256": sha256(os.path.join(HERE, "population.json")),
           "delegate_sample_json_sha256": sha256(os.path.join(HERE, "delegate_sample.json")),
           "harvest_adapters_py_sha256": sha256(os.path.abspath(__file__)),
           "counts": {"maps": len(maps), "with_adapter": n,
                      "no_adapter_by_rule": {r: sum(1 for m in maps.values() if not m["adapter"] and m["rule"] == r)
                                             for r in ("R1", "R2", "R3")}},
           "maps": maps}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps(doc["counts"], indent=1))


if __name__ == "__main__":
    main()
