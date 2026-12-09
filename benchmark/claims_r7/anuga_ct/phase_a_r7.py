"""Round 7 anuga COMPUTED-TRANSCRIBED, phase A: transcriptions vs the shipped code (bitwise, doubles), mutation
control, helper-level and step-level coverage, and the probed step inputs. Writes PHASE_A_R7.{json,md}.

No claim outcome is computed here: no exact-type run, no coefficient table, order, grade or verdict, no shadow trace or
replay (entry item 1 (iv)). The stepped state at the probed inputs is recorded only as a sha256; the arguments of the
compiled calls the probed step makes (intermediate stage values) go to a scratch file for gcov and are never printed
or committed (only the file's sha256 is).

Commands
- `run --src TREE --scratch DIR` with the anuga 4.2.0 wheel venv's interpreter (the reference is the shipped wheel's
  compiled code through its Cython entry points, never the -O0 coverage build and never ctypes on the .so):
    uv run -q --no-project --python <venv>/bin/python python -I phase_a_r7.py run --src <src> --scratch <dir>
  DIR gets the coverage build (`cov/`) and the call files; nothing else is written outside this directory.
- `--check` (repository interpreter): the MD is the render of the JSON; the transcriptions, inputs and mutant lists in
  the JSON equal what this code and transcriptions_r7.py give; counts are consistent. With `--venv-python`, `--src`
  and `--scratch`, a fresh run must equal the JSON (wall times excepted).
- `_step --method M --mode trace|record --out FILE [--calls FILE]`: internal, one probed step on doubles.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import helpers_r7 as H  # noqa: E402
import mutation_harness as M  # noqa: E402
import transcriptions_r7 as T  # noqa: E402

OUT_JSON = os.path.join(HERE, "PHASE_A_R7.json")
OUT_MD = os.path.join(HERE, "PHASE_A_R7.md")
SCHEMA = "anuga-ct-phase-a-r7/1"
SO_REL = "anuga/abstract_2d_finite_volumes/quantity_openmp_ext.cpython-312-x86_64-linux-gnu.so"
C_HELPERS = ["_backup_centroid_values", "_saxpy_centroid_values", "_update"]

LIMIT = ("limit (PREREG_R7.md, 2026-12-09 entry, item 4): the shipped .so is mapped to its record-commit sources "
         "(WHEEL_CHECK_R7), not rebuilt; only the bitwise check ties the transcription to the code that runs")
APPLIES = ("Everything here is on the Generic_Domain path. It applies to claims #11 and #12 (DOMAINS_R7: settled, "
           "Generic_Domain), and to #3 and #4 only if their domain is ruled Generic_Domain (DOMAINS_R7: defaulted "
           "(ambiguous), STOP: the shallow-water Domain's step calls none of these helpers).")
# Written AFTER the mutation run had shown this survivor (labelled so); it changes no result.
SURVIVOR_NOTES = {
    ("_update", "coefficient", "line 9: 1 -> 2"):
        "Written after seeing the run. The mutant turns `err = -1` (quantity_openmp.c:639) into `err = -2`. Through "
        "the shipped entry the value of err is not observable: pyx:86 only asserts `err == 0`, so -1 and -2 behave "
        "the same (the assertion is raised either way, the arrays are identical). We think it is an equivalent "
        "mutant, not a missed fault. Under the letter of item 1 (i) it still voids _update's part of the grade "
        "unless the team rules that a mutant equivalent at the reference's interface does not count. The input sets "
        "were not changed after this result (no input could kill it).",
}
FMA_NOTE = ("FMA contraction in the shipped binary (of `a*Q + b*Q_backup`, quantity_openmp.c:606, or `Q + dt*E`, 634) "
            "was not checked by disassembly; the bitwise check would expose it as a mismatch on inputs where the fused "
            "and unfused results differ.")

# ---------------------------------------------------------------- helper-level inputs (fixed before any run)
# Chosen to (a) round in every product/sum (0.1, 1/3, 1/7), (b) hold distinct values in every slot, so an index fault
# moves a value, (c) include +0.0, -0.0, a subnormal and values near the overflow edge, and (d) for _update, run
# both arms of line 631 (a zero state entry, also with a nonzero semi_implicit_update) and, in helper-only sets U3
# and U4, both arms of line 638 (a denominator exactly 0.0, one below 0, one above). U1 is the generic-path shape
# (semi_implicit_update all zero). The PREREG 2026-12-09 entry, item 3: the 638 sets are helper-only.

_SUB = 2.0 ** -1074
HELPER_INPUTS = {
    "_update": [
        {"id": "U1 generic path (semi_implicit_update = 0)", "N": 5, "timestep": 0.1,
         "centroid_values": [0.0, 0.3, -1.7, 2.0 ** -30, 1e10], "explicit_update": [1.0, -0.2, 1 / 3, 5.0, -7e9],
         "semi_implicit_update": [0.0, 0.0, 0.0, 0.0, 0.0]},
        {"id": "U2 semi-implicit, all denominators > 0", "N": 4, "timestep": 0.125,
         "centroid_values": [0.5, -0.25, 3.0, 0.1], "explicit_update": [0.7, 0.0, -2.5, 1e-3],
         "semi_implicit_update": [-0.3, -0.05, -6.0, -0.2]},
        {"id": "U3 helper only: 638 both arms (denominator 0, < 0, > 0)", "N": 4, "timestep": 0.5,
         "centroid_values": [1.0, 2.0, -1.0, 0.25], "explicit_update": [0.1, 0.2, 0.3, 0.4],
         "semi_implicit_update": [2.0, 5.0, -1.0, 0.1]},
        {"id": "U4 helper only: x == 0 (+0.0, -0.0) with nonzero semi_implicit_update; 638 true arm last", "N": 4,
         "timestep": 0.25, "centroid_values": [0.0, -0.0, 0.75, 1 / 7], "explicit_update": [1.5, -1.0, 0.0, 0.2],
         "semi_implicit_update": [3.0, -2.0, -0.5, 9.0]},
        {"id": "U5 one element", "N": 1, "timestep": 1 / 3, "centroid_values": [0.2], "explicit_update": [-0.6],
         "semi_implicit_update": [-0.1]},
    ],
    "_saxpy_centroid_values": [
        {"id": "S1 rk2 weights", "N": 4, "a": 0.5, "b": 0.5, "centroid_values": [0.1, -0.3, 1e16, _SUB],
         "centroid_backup_values": [0.7, 0.3, 1.0, 0.0]},
        {"id": "S2 rk3 stage-2 weights", "N": 5, "a": 0.25, "b": 0.75,
         "centroid_values": [1 / 3, -2.0, 0.0, -0.0, 3e-310], "centroid_backup_values": [0.2, 0.6, -0.0, 0.0, 1.0]},
        {"id": "S3 rk3 final weights, near overflow", "N": 3, "a": 2.0, "b": 1.0,
         "centroid_values": [0.1, 1.7976931348623157e308 / 4, -5.5], "centroid_backup_values": [0.3, -1e308, 2.25]},
        {"id": "S4 rounding weights", "N": 3, "a": 0.1, "b": -0.7, "centroid_values": [1.0, 2.0, 3.0],
         "centroid_backup_values": [-1.0, 0.5, 1 / 7]},
    ],
    "_backup_centroid_values": [
        {"id": "B1", "N": 4, "centroid_values": [0.1, -0.0, 1e300, -3.5],
         "centroid_backup_values": [9.0, 8.0, 7.0, 6.0]},
        {"id": "B2 one element", "N": 1, "centroid_values": [0.5], "centroid_backup_values": [0.0]},
        {"id": "B3", "N": 5, "centroid_values": [1 / 3, _SUB, -2.0, 0.0, 42.0],
         "centroid_backup_values": [-1.0, -2.0, -3.0, -4.0, -5.0]},
    ],
    "_py_divide_centroid_values": [
        {"id": "D1 c = 3", "N": 4, "c": 3.0, "centroid_values": [1.0, 0.1, -2.0, 1e-320]},
        {"id": "D2 c = 3, signed zeros", "N": 3, "c": 3.0, "centroid_values": [0.0, -0.0, 7.0]},
        {"id": "D3 c = 0.1", "N": 2, "c": 0.1, "centroid_values": [1.0, -3.0]},
    ],
}

# ---------------------------------------------------------------- probed step inputs (fixed before any exact run)
PROBE = {
    "domain": "Generic_Domain subclass (ProbeDomain below): compute_fluxes writes explicit_update; "
              "apply_protection_against_isolated_degenerate_timesteps does nothing (only subclasses define it)",
    "mesh": "mesh_factory.rectangular(2, 1): 4 triangles",
    "conserved_quantities": ["u", "v"],
    "y0": {"u": [0.0, 0.5, -0.25, 1.0], "v": [1.0, -0.75, 0.125, 0.0]},
    "rhs": "explicit_update = lam * centroid_values + mu * t, per quantity, t = domain.get_time()",
    "lam": -0.5, "mu": 0.25, "dt": 0.125,
    "set_default_order": 1,
    "methods": ["rk2", "rk3"],
    "boundary": "Dirichlet 0 on every tag (read by nothing in this right-hand side)",
    "evolve": "set_fixed_flux_timestep(dt); evolve(yieldstep=dt, finaltime=dt): one step",
}
PROBE_REASONS = [
    "Generic_Domain: the domain of all four claims (DOMAINS_R7). Its right-hand side hook is compute_fluxes, the "
    "extension point Advection_Domain uses; nothing of the package is redefined.",
    "4 triangles x 2 quantities: more than one element per array, so an index fault in a helper moves a value, and "
    "two quantities show the per-quantity calls; small enough to keep every trace short.",
    "y0 holds an exact 0.0 in each quantity, so the first stage's _update runs the x == 0.0 arm of "
    "quantity_openmp.c:631; the other entries run its other arm. Signs are mixed.",
    "Right-hand side lam*y + mu*t: depends on the state (so the stages couple) and on t (so the stage times enter the "
    "values the replay must reproduce). lam, mu, dt and y0 are dyadic, so the doubles are short; the RK3 `/ 3` "
    "still rounds (as SCOPE_COMPILED_R7.md 3.1 (b) expects).",
    "set_default_order(1): the claims are about the time stepper; order 1 removes the two order-2 compiled calls "
    "(gradients, vertex/edge extrapolation) that do not write the state (anuga_ct/README.md, item 5), so the "
    "helper list is exactly the state writers.",
    "rk2 for #3 and #11, rk3 for #4 and #12; one step each.",
    "No semi-implicit forcing (Generic_Domain starts forcing_terms empty, generic_domain.py:297), so line 638's "
    "true arm is not on this path; PREREG 2026-12-09 entry, items 1-2.",
]


# ---------------------------------------------------------------- encoding


def _hex(v):
    return float(v).hex() if isinstance(v, float) else v


def enc_set(s: dict) -> dict:
    return {k: ([float(x).hex() for x in v] if isinstance(v, list) else _hex(v)) for k, v in s.items()}


def args_of(name: str, s: dict) -> dict:
    """The argument dict (SIGS names only) of an input set."""
    return {n: (list(s[n]) if isinstance(s[n], list) else s[n]) for n, _k in T.SIGS[name]}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def mutant_list(name: str) -> list[dict]:
    return [{"kind": m["kind"], "site": m["site"], "change": m["change"]}
            for m in M.mutants(T.SOURCES[name], every_site=True)]


# ---------------------------------------------------------------- references (anuga venv only)


class _Q:
    """A small object holding C-contiguous float64 arrays, as the Cython entries read them (pyx:77-79, 97-98,
    113-114)."""


def references():
    import numpy as np
    from anuga.abstract_2d_finite_volumes import quantity_openmp_ext as ext
    from anuga.abstract_2d_finite_volumes.generic_domain import Generic_Domain

    def q_of(args, names):
        q = _Q()
        for n in names:
            setattr(q, n, np.ascontiguousarray(np.array(args[n], dtype=np.float64)))
        return q

    def back(q, args, names):
        for n in names:
            args[n][:] = [float(x) for x in getattr(q, n)]

    def ref_update(args):
        names = ["centroid_values", "explicit_update", "semi_implicit_update"]
        q = q_of(args, names)
        try:
            ext.update(q, args["timestep"])
            flag = 0
        except AssertionError:  # pyx:86, `assert err == 0`: the only trace of err the entry gives
            flag = 1
        back(q, args, names)
        return flag

    def ref_saxpy(args):
        names = ["centroid_values", "centroid_backup_values"]
        q = q_of(args, names)
        ext.saxpy_centroid_values(q, args["a"], args["b"])
        back(q, args, names)
        return 0  # the entry discards err (pyx:119); nothing to compare but the arrays

    def ref_backup(args):
        names = ["centroid_values", "centroid_backup_values"]
        q = q_of(args, names)
        ext.backup_centroid_values(q)
        back(q, args, names)
        return 0  # likewise (pyx:103)

    def ref_divide(args):
        # Runs the shipped Python method itself on a stub domain whose one quantity's compiled saxpy is a no-op,
        # so generic_domain.py:2415 executes as shipped (numpy on a float64 array).
        q = q_of(args, ["centroid_values"])
        q.saxpy_centroid_values = lambda a, b: None
        stub = _Q()
        stub.conserved_quantities = ["q"]
        stub.quantities = {"q": q}
        Generic_Domain.saxpy_conserved_quantities(stub, 1.0, 0.0, args["c"])
        back(q, args, ["centroid_values"])
        return 0

    return {"_update": ref_update, "_saxpy_centroid_values": ref_saxpy, "_backup_centroid_values": ref_backup,
            "_py_divide_centroid_values": ref_divide}


def candidate(name: str, source: str | None = None):
    f = T.load(name, source)
    sig = T.SIGS[name]

    def call(args):
        r = f(*[args[n] for n, _k in sig])
        if name == "_update":
            return 1 if r != 0 else 0  # what the entry exposes: pyx:86 raises iff err != 0
        return r
    return call


# ---------------------------------------------------------------- probed step (anuga venv, child process)


def step_main(a) -> int:
    import numpy as num
    from anuga.abstract_2d_finite_volumes.generic_boundary_conditions import Dirichlet_boundary
    from anuga.abstract_2d_finite_volumes.generic_domain import Generic_Domain
    from anuga.abstract_2d_finite_volumes.mesh_factory import rectangular

    lam, mu, dt = PROBE["lam"], PROBE["mu"], PROBE["dt"]

    class ProbeDomain(Generic_Domain):
        def compute_fluxes(self):
            t = self.get_time()
            for name in self.conserved_quantities:
                Q = self.quantities[name]
                Q.explicit_update[:] = lam * Q.centroid_values + mu * t
            self.flux_timestep = dt

        def apply_protection_against_isolated_degenerate_timesteps(self):
            return

    points, vertices, boundary = rectangular(2, 1)
    domain = ProbeDomain(source=points, triangles=vertices, boundary=boundary,
                         conserved_quantities=PROBE["conserved_quantities"], other_quantities=[])
    domain.set_default_order(PROBE["set_default_order"])
    domain.set_timestepping_method(a.method)
    domain.set_fixed_flux_timestep(dt)
    domain.set_boundary({tag: Dirichlet_boundary([0.0] * 2) for tag in domain.get_boundary_tags()})
    for name, vals in PROBE["y0"].items():
        domain.quantities[name].centroid_values[:] = vals

    out = {"method": a.method, "order": PROBE["set_default_order"], "number_of_triangles": len(domain)}
    if a.mode == "trace":
        import trace_step as TS
        tracer = TS.Tracer(domain)
        TS.install_wrappers(tracer)
        sys.settrace(tracer.global_trace)
        tracer.active = True
        try:
            for _t in domain.evolve(yieldstep=dt, finaltime=dt):
                tracer.events.append({"kind": "yield", "time": float(_t)})
        finally:
            tracer.active = False
            sys.settrace(None)
        summ = H.summarise_traces({"probe": {"method": a.method, "order": out["order"], "events": tracer.events}})
        out["compiled_calls"] = [e["function"] for e in tracer.events if e["kind"] == "compiled"]
        out["compiled_writes_state"] = sorted(k for k, v in summ["compiled"].items() if v["writes_state"])
        out["python_state_ops"] = {k: v["writes"] for k, v in summ["python_state_ops"].items()}
    else:
        from anuga.abstract_2d_finite_volumes import quantity_openmp_ext as ext
        calls = []
        orig = {n: getattr(ext, n) for n in ("update", "backup_centroid_values", "saxpy_centroid_values")}

        def hx(arr):
            return [float(x).hex() for x in arr]

        def rec_update(q, timestep):
            calls.append({"helper": "_update", "args": {
                "N": len(q.centroid_values), "timestep": float(timestep).hex(), "centroid_values": hx(q.centroid_values),
                "explicit_update": hx(q.explicit_update), "semi_implicit_update": hx(q.semi_implicit_update)}})
            return orig["update"](q, timestep)

        def rec_backup(q):
            calls.append({"helper": "_backup_centroid_values", "args": {
                "N": len(q.centroid_values), "centroid_values": hx(q.centroid_values),
                "centroid_backup_values": hx(q.centroid_backup_values)}})
            return orig["backup_centroid_values"](q)

        def rec_saxpy(q, a_, b_):
            calls.append({"helper": "_saxpy_centroid_values", "args": {
                "N": len(q.centroid_values), "a": float(a_).hex(), "b": float(b_).hex(),
                "centroid_values": hx(q.centroid_values), "centroid_backup_values": hx(q.centroid_backup_values)}})
            return orig["saxpy_centroid_values"](q, a_, b_)

        new = {"update": rec_update, "backup_centroid_values": rec_backup, "saxpy_centroid_values": rec_saxpy}
        by_id = {id(orig[n]): new[n] for n in orig}
        for n in orig:  # the module attribute, and every `from ... import` binding of it in an anuga module
            setattr(ext, n, new[n])
        for mname, mod in list(sys.modules.items()):
            if mname.startswith("anuga") and mod is not None and mod is not ext:
                for an, v in list(vars(mod).items()):
                    if id(v) in by_id:
                        setattr(mod, an, by_id[id(v)])
        for _t in domain.evolve(yieldstep=dt, finaltime=dt):
            pass
        data = json.dumps({"calls": calls}, sort_keys=True).encode()
        with open(a.calls, "wb") as fh:  # scratch only: intermediate stage values, never printed or committed
            fh.write(data)
        out["calls_file_sha256"] = sha256_bytes(data)
        out["calls_per_helper"] = {h: sum(c["helper"] == h for c in calls) for h in C_HELPERS}
    y1 = {n: [float(x).hex() for x in domain.quantities[n].centroid_values] for n in PROBE["conserved_quantities"]}
    out["y1_sha256"] = sha256_bytes(json.dumps(y1, sort_keys=True).encode())
    del y1
    out["numpy"] = num.__version__
    with open(a.out, "w") as fh:
        json.dump(out, fh, sort_keys=True)
    return 0


# ---------------------------------------------------------------- run


def coverage_gaps(per: dict, exempt_638: bool) -> dict:
    """Lines / branch arcs not run, per helper on the path; the PREREG 2026-12-09 entry item 2 exemption (lines
    638-639 of _update) is applied only when asked and only to exactly those lines."""
    out = {}
    for h in C_HELPERS:
        c = per[h]
        lines = list(c["lines_not_executed"])
        arcs = list(c["branch_arcs_not_taken_at"])
        exempted = []
        if exempt_638 and h == "_update":
            exempted = [x for x in lines if x in (638, 639)] + [f"arc@{x}" for x in arcs if x == 638]
            lines = [x for x in lines if x not in (638, 639)]
            arcs = [x for x in arcs if x != 638]
        out[h] = {"lines_not_executed": lines, "arcs_not_taken_at": arcs, "exempted": exempted,
                  "complete": not lines and not arcs}
    return out


def cov_summary(per: dict) -> dict:
    keep = ("start_line", "end_line", "executions", "lines_instrumented", "lines_executed", "lines_not_executed",
            "branch_arcs", "branch_arcs_taken", "branch_arcs_not_taken_at")
    return {h: {k: per[h][k] for k in keep} for h in C_HELPERS}


def run(src: str, scratch: str) -> dict:
    import anuga
    import numpy
    wall = {}
    t0 = time.monotonic()
    refs = references()
    so_path = os.path.join(os.path.dirname(os.path.dirname(anuga.__file__)), *SO_REL.split("/"))
    with open(so_path, "rb") as fh:
        so_sha = sha256_bytes(fh.read())
    with open(os.path.join(HERE, "WHEEL_CHECK_R7.json")) as fh:
        wc = json.load(fh)
    wc_sha = next(c["sha256"] for c in wc["compiled"] if c["path"] == SO_REL)

    # 4: faithful transcription vs the shipped entry, per input set
    bitwise = {}
    for name in T.HELPERS:
        rows = []
        for s in HELPER_INPUTS[name]:
            r = M.compare(refs[name], candidate(name), [args_of(name, s)])
            rows.append({"set": s["id"], "verdict": r["verdict"], "why": r.get("why")})
        bitwise[name] = rows
    # the reference's own view of line 638 on each _update set (did the entry raise?)
    raised = {s["id"]: refs["_update"](args_of("_update", s)) == 1 for s in HELPER_INPUTS["_update"]}
    wall["bitwise"] = time.monotonic() - t0

    # 5: mutation control, every site, against the shipped entry on all helper inputs of that helper
    t1 = time.monotonic()
    mutation = {}
    for name in T.HELPERS:
        inputs = [args_of(name, s) for s in HELPER_INPUTS[name]]
        rows = []
        for m in M.mutants(T.SOURCES[name], every_site=True):
            if m["source"] is None:
                rows.append({"kind": m["kind"], "site": None, "change": m["change"], "result": "NO MUTANT"})
                continue
            r = M.compare(refs[name], candidate(name, m["source"]), copy.deepcopy(inputs))
            row = {"kind": m["kind"], "site": m["site"], "change": m["change"],
                   "result": "KILLED" if r["verdict"] == "FAIL" else "SURVIVED", "why": r.get("why")}
            note = SURVIVOR_NOTES.get((name, m["kind"], m["change"]))
            if row["result"] == "SURVIVED" and note:
                row["note_after_run"] = note
            rows.append(row)
        mutation[name] = {"mutants": rows, "killed": sum(r["result"] == "KILLED" for r in rows),
                          "survived": sum(r["result"] == "SURVIVED" for r in rows),
                          "kinds_without_site": [r["kind"] for r in rows if r["result"] == "NO MUTANT"]}
    wall["mutation"] = time.monotonic() - t1

    # coverage build (own copy in the scratch dir; -O0, serial, coverage only)
    t2 = time.monotonic()
    objdir = os.path.join(scratch, "cov")
    cmds = H.build_cov(src, objdir)
    helper_calls = {"calls": [{"helper": name, "args": enc_set(args_of(name, s))}
                              for name in C_HELPERS for s in HELPER_INPUTS[name]]}
    hp = os.path.join(scratch, "helper_inputs_calls.json")
    with open(hp, "w") as fh:
        json.dump(helper_calls, fh, sort_keys=True)
    hcov = H.cover(src, objdir, hp)
    wall["helper_coverage"] = time.monotonic() - t2

    # 6: the probed step on doubles: trace (helper list) and record (calls for gcov), per method
    step = {}
    for method in PROBE["methods"]:
        t3 = time.monotonic()
        res = {}
        for mode in ("trace", "record"):
            outp = os.path.join(scratch, f"step_{method}_{mode}.json")
            cmd = [sys.executable, "-I", os.path.abspath(__file__), "_step", "--method", method, "--mode", mode,
                   "--out", outp, "--calls", os.path.join(scratch, f"step_{method}_calls.json")]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with open(outp) as fh:
                res[mode] = json.load(fh)
        cov = H.cover(src, objdir, os.path.join(scratch, f"step_{method}_calls.json"))
        per = cov_summary(cov["per_helper"])
        tr, rc = res["trace"], res["record"]
        helpers_on_path = sorted(set(tr["compiled_calls"]))
        py_to_c = {"update": "_update", "backup_centroid_values": "_backup_centroid_values",
                   "saxpy_centroid_values": "_saxpy_centroid_values"}
        traced = {py_to_c[f]: tr["compiled_calls"].count(f) for f in py_to_c}
        if traced != rc["calls_per_helper"] or set(helpers_on_path) - set(py_to_c):
            raise SystemExit(f"{method}: recorded calls {rc['calls_per_helper']} != traced {traced} "
                             f"(or an unexpected compiled call: {helpers_on_path})")
        step[method] = {
            "compiled_calls": tr["compiled_calls"], "compiled_functions": helpers_on_path,
            "compiled_writes_state": tr["compiled_writes_state"], "python_state_ops": tr["python_state_ops"],
            "calls_per_helper": rc["calls_per_helper"], "calls_file_sha256": rc["calls_file_sha256"],
            "y1_sha256": tr["y1_sha256"], "y1_sha256_record_run": rc["y1_sha256"],
            "coverage": per, "gaps_generic_domain": coverage_gaps(per, exempt_638=True),
            "gaps_no_exemption": coverage_gaps(per, exempt_638=False)}
        wall[f"step_{method}"] = time.monotonic() - t3
    wall["total"] = time.monotonic() - t0

    with open(os.path.abspath(__file__), "rb") as fh:
        me = fh.read()
    with open(os.path.join(HERE, "transcriptions_r7.py"), "rb") as fh:
        tr_bytes = fh.read()
    gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    return {
        "schema": SCHEMA, "record_commit": T.RECORD_COMMIT, "builder_sha256": sha256_bytes(me), "applies_to": APPLIES,
        "transcriptions_sha256": sha256_bytes(tr_bytes),
        "environment": {"python": sys.version.split()[0], "anuga": anuga.__version__, "numpy": numpy.__version__,
                        "so": SO_REL, "so_sha256": so_sha, "so_sha256_in_wheel_check": wc_sha,
                        "so_equals_wheel_check": so_sha == wc_sha,
                        "omp_num_threads": os.environ.get("OMP_NUM_THREADS")},
        "transcriptions": {n: {"source": T.SOURCES[n], "origin": T.ORIGIN[n], "signature": T.SIGS[n],
                               "cited_lines": T.cited_lines(n)} for n in T.HELPERS},
        "helper_inputs": {n: [enc_set(s) for s in v] for n, v in HELPER_INPUTS.items()},
        "bitwise": bitwise,
        "update_638_helper_level": {"entry_raised_per_set": raised,
                                    "note": "helper only, not on any claim's path, no verdict evidence "
                                            "(PREREG 2026-12-09 entry, item 3)"},
        "mutation": mutation,
        "helper_level_coverage": {"inputs_sha256": sha256_bytes(dumps(helper_calls).encode()),
                                  "coverage_build": {"compiler": gcc, "commands": cmds},
                                  "per_helper": cov_summary(hcov["per_helper"]),
                                  "gaps": coverage_gaps(cov_summary(hcov["per_helper"]), exempt_638=False)},
        "probe": {"inputs": PROBE, "reasons": PROBE_REASONS},
        "step": step,
        "limits": [LIMIT, FMA_NOTE],
        "wall_seconds": {k: round(v, 2) for k, v in wall.items()},
    }


# ---------------------------------------------------------------- render


def _gap_text(g: dict) -> str:
    parts = []
    if g["lines_not_executed"]:
        parts.append("lines " + ", ".join(map(str, g["lines_not_executed"])))
    if g["arcs_not_taken_at"]:
        parts.append("arcs at " + ", ".join(map(str, g["arcs_not_taken_at"])))
    s = "; ".join(parts) or "none"
    if g["exempted"]:
        s += " (exempt: " + ", ".join(map(str, g["exempted"])) + ")"
    return s


def render_md(doc: dict) -> str:
    L = ["# PHASE_A_R7: anuga COMPUTED-TRANSCRIBED, phase A (transcriptions, mutation control, coverage, inputs)", "",
         "Generated by `phase_a_r7.py run`; `phase_a_r7.py --check` re-renders it. PREREG_R7.md: compiled-grades "
         "entry item 1 (i), (ii), (v); 2026-12-09 entry items 1-4. Upstream record id (anuga_core) `"
         + doc["record_commit"] + "`. Nothing here is a claim outcome: no exact-type run, no coefficient table, order, "
         "grade or verdict, no shadow trace or replay (item 1 (iv)). The stepped state at the probed inputs is kept "
         "only as a sha256.", "",
         "Every result line below that bears on COMPUTED-TRANSCRIBED carries this " + LIMIT + ".", "",
         "**Which claims.** " + doc["applies_to"], "",
         "## Reference", "",
         f"The shipped wheel's compiled code through its Cython entry points (`quantity_openmp_ext.update`, "
         "`saxpy_centroid_values`, `backup_centroid_values`) on a small object holding C-contiguous float64 arrays; "
         "for the numpy division, the shipped `Generic_Domain.saxpy_conserved_quantities` run on a stub domain whose "
         "compiled saxpy is a no-op, so generic_domain.py:2415 itself runs. Never the -O0 coverage build, never "
         f"ctypes on the .so. Environment: Python {doc['environment']['python']}, anuga "
         f"{doc['environment']['anuga']}, numpy {doc['environment']['numpy']}; `{doc['environment']['so']}` sha256 "
         f"`{doc['environment']['so_sha256']}`, equal to WHEEL_CHECK_R7: **{doc['environment']['so_equals_wheel_check']}**"
         f"; OMP_NUM_THREADS={doc['environment']['omp_num_threads']}.", "",
         "Through the `update` entry the C return value `err` is visible only as whether pyx:86 (`assert err == 0`) "
         "raised; both sides are compared on that flag. The other two entries discard `err`, so only their arrays are "
         "compared.", "",
         "## Transcriptions (`transcriptions_r7.py`)", "",
         "| helper | mirrors | reference entry | file:line cited |", "|---|---|---|---|"]
    for n, t in doc["transcriptions"].items():
        L.append(f"| `{n}` | {t['origin']['source']} | {t['origin']['entry']} | "
                 + ", ".join(dict.fromkeys(t["cited_lines"])) + " |")
    L += ["", "The numpy division at generic_domain.py:2415 (`Q.centroid_values[:] = Q.centroid_values / c`, RK3 only) "
          "is transcribed and named like a helper: `_py_divide_centroid_values` (entry item 1 (v)).", ""]
    for n, t in doc["transcriptions"].items():
        L += ["```python", t["source"].rstrip(), "```", ""]
    L += ["## Helper-level bitwise check on doubles (entry item 1 (i); brief step 4)", "",
          "| helper | input set | verdict | first difference |", "|---|---|---|---|"]
    for n, rows in doc["bitwise"].items():
        for r in rows:
            L.append(f"| `{n}` | {r['set']} | {r['verdict']} | {r['why'] or '-'} |")
    allpass = all(r["verdict"] == "PASS" for rows in doc["bitwise"].values() for r in rows)
    L += ["", f"All transcriptions bitwise equal to the shipped entries on every helper input set: **{allpass}** "
          f"({LIMIT}).", "",
          "**Line 638, helper level only** (PREREG 2026-12-09 entry, item 3: not on any claim's path, no verdict "
          "evidence): the shipped `update` entry raised (638 true arm, err = -1) on: "
          + (", ".join(k for k, v in doc["update_638_helper_level"]["entry_raised_per_set"].items() if v) or "none")
          + "; the transcription agreed on every set (table above).", "",
          "## Mutation control (entry item 1 (i); `mutation_harness.mutants(source, every_site=True)`)", "",
          "Each mutant is compared with the shipped entry on all of that helper's input sets above (the first and "
          "only result; inputs were fixed before any mutant ran).", "",
          "| helper | mutants | killed | survived | kinds with no site |", "|---|---|---|---|---|"]
    for n, m in doc["mutation"].items():
        L.append(f"| `{n}` | {m['killed'] + m['survived']} | {m['killed']} | {m['survived']} | "
                 + (", ".join(m["kinds_without_site"]) or "-") + " |")
    L += ["", "| helper | kind | change | result | first difference |", "|---|---|---|---|---|"]
    for n, m in doc["mutation"].items():
        for r in m["mutants"]:
            L.append(f"| `{n}` | {r['kind']} | `{r['change']}` | {r['result']} | {r.get('why') or '-'} |")
    surv = [(n, r) for n, m in doc["mutation"].items() for r in m["mutants"] if r["result"] == "SURVIVED"]
    L += [""]
    if surv:
        L.append("**Survivors** (each voids that helper's part of the grade under item 1 (i) unless ruled otherwise; "
                 f"{LIMIT}):")
        for n, r in surv:
            L.append(f"- `{n}`: {r['kind']} `{r['change']}`"
                     + (f". {r['note_after_run']}" if r.get("note_after_run") else ""))
    else:
        L.append(f"No mutant survived ({LIMIT}).")
    L += ["", "## Probed step inputs (chosen and committed before any exact-type run)", "", "```json",
          json.dumps(doc["probe"]["inputs"], indent=1, sort_keys=True), "```", "", "Reasons:", ""]
    L += [f"- {r}" for r in doc["probe"]["reasons"]]
    L += ["", "## Step-level coverage at the probed inputs (doubles; entry item 1 (ii))", "",
          "Compiled calls the shipped step makes at the probed inputs were recorded (their arguments are in a scratch "
          "file, kept only as a sha256) and replayed through `helpers_r7.py cover` (gcc -O0 --coverage build of "
          "quantity_openmp.c at the record commit).", ""]
    for method, s in doc["step"].items():
        L += [f"### {method}", "",
              "Compiled functions called: " + ", ".join(f"`{f}`" for f in s["compiled_functions"])
              + "; those writing the state: " + ", ".join(f"`{f}`" for f in s["compiled_writes_state"])
              + ". Python lines writing the state: "
              + (", ".join(f"`{k}`" for k in sorted(s["python_state_ops"])) or "none")
              + f". Calls per C helper: " + ", ".join(f"`{k}` {v}" for k, v in s["calls_per_helper"].items())
              + f". Stepped state sha256 `{s['y1_sha256']}` (record run: "
              + ("same" if s["y1_sha256"] == s["y1_sha256_record_run"] else "DIFFERENT") + ").", "",
              "| C helper | lines run / instrumented | branch arcs taken / total | gap (Generic_Domain claims, entry "
              "item 2 exemption) | gap without exemption |", "|---|---|---|---|---|"]
        for h in C_HELPERS:
            c = s["coverage"][h]
            L.append(f"| `{h}` ({c['start_line']}-{c['end_line']}) | {c['lines_executed']} / "
                     f"{c['lines_instrumented']} | {c['branch_arcs_taken']} / {c['branch_arcs']} | "
                     f"{_gap_text(s['gaps_generic_domain'][h])} | {_gap_text(s['gaps_no_exemption'][h])} |")
        L += ["", f"({LIMIT}.)", ""]
    L += ["Lines 638-639 for a Generic_Domain claim, in the words of PREREG 2026-12-09 entry item 2: \"unreachable on "
          "the claim's path (argued from code, observed in trace, not proven)\"; not counted as a coverage gap.", "",
          "## Helper-level coverage (helper input sets above; separate from the step-level line)", "",
          "| C helper | lines run / instrumented | branch arcs taken / total | gap |", "|---|---|---|---|"]
    for h in C_HELPERS:
        c = doc["helper_level_coverage"]["per_helper"][h]
        L.append(f"| `{h}` | {c['lines_executed']} / {c['lines_instrumented']} | {c['branch_arcs_taken']} / "
                 f"{c['branch_arcs']} | {_gap_text(doc['helper_level_coverage']['gaps'][h])} |")
    L += ["", "Coverage build: " + "; ".join(f"`{c}`" for c in doc["helper_level_coverage"]["coverage_build"]["commands"])
          + f" ({doc['helper_level_coverage']['coverage_build']['compiler']}).", "",
          "## Limits", ""] + [f"- {x}" for x in doc["limits"]] + [
          "- The bitwise check is an inductive check at these inputs, not a proof of the transcription (compiled-grades "
          "entry item 1).", "",
          "## Wall times (seconds, this VM)", "",
          ", ".join(f"{k} {v}" for k, v in doc["wall_seconds"].items()), ""]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- check


def consistency(doc: dict) -> list[str]:
    """Checks that need no anuga: the JSON agrees with this code and transcriptions_r7.py."""
    errs = []
    for n in T.HELPERS:
        t = doc["transcriptions"].get(n, {})
        if t.get("source") != T.SOURCES[n] or t.get("cited_lines") != T.cited_lines(n):
            errs.append(f"{n}: transcription source differs from transcriptions_r7.py")
        if [list(x) for x in t.get("signature", [])] != [list(x) for x in T.SIGS[n]]:
            errs.append(f"{n}: signature differs")
        if doc["helper_inputs"].get(n) != [enc_set(s) for s in HELPER_INPUTS[n]]:
            errs.append(f"{n}: helper inputs differ from HELPER_INPUTS")
        m = doc["mutation"].get(n)
        if m is None:
            errs.append(f"{n}: no mutation record")
            continue
        got = [{"kind": r["kind"], "site": r["site"], "change": r["change"]} for r in m["mutants"]]
        if got != mutant_list(n):
            errs.append(f"{n}: mutant list differs from mutants(source, every_site=True)")
        if m["killed"] != sum(r["result"] == "KILLED" for r in m["mutants"]) or \
                m["survived"] != sum(r["result"] == "SURVIVED" for r in m["mutants"]):
            errs.append(f"{n}: killed/survived counts inconsistent")
        if len(doc["bitwise"].get(n, [])) != len(HELPER_INPUTS[n]):
            errs.append(f"{n}: bitwise rows != input sets")
    if doc.get("applies_to") != APPLIES:
        errs.append("applies_to differs from APPLIES")
    if doc["probe"]["inputs"] != json.loads(json.dumps(PROBE)) or doc["probe"]["reasons"] != PROBE_REASONS:
        errs.append("probe inputs/reasons differ from PROBE / PROBE_REASONS")
    with open(os.path.join(HERE, "transcriptions_r7.py"), "rb") as fh:
        if doc["transcriptions_sha256"] != sha256_bytes(fh.read()):
            errs.append("transcriptions_r7.py changed since the run")
    for method, s in doc["step"].items():
        for h in C_HELPERS:
            if s["gaps_generic_domain"][h] != coverage_gaps(s["coverage"], True)[h]:
                errs.append(f"{method} {h}: gap record inconsistent with coverage")
    return errs


def check(a) -> int:
    with open(OUT_JSON) as fh:
        doc = json.load(fh)
    ok = True
    with open(OUT_MD) as fh:
        if fh.read() != render_md(doc):
            print("FAIL: the MD is not the render of the JSON")
            ok = False
    for e in consistency(doc):
        print("FAIL:", e)
        ok = False
    if a.venv_python and a.src and a.scratch:
        outp = os.path.join(a.scratch, "fresh_phase_a.json")
        subprocess.run([a.venv_python, "-I", os.path.abspath(__file__), "run", "--src", a.src, "--scratch",
                        a.scratch, "--out-json", outp, "--no-md"], check=True)
        with open(outp) as fh:
            fresh = json.load(fh)
        if dumps({**fresh, "wall_seconds": None}) != dumps({**doc, "wall_seconds": None}):
            print("FAIL: a fresh run differs from the committed JSON")
            ok = False
        else:
            print("fresh run equals the committed JSON (wall times excepted)")
    else:
        print("no --venv-python/--src/--scratch: checked the render and consistency only")
    print("OK" if ok else "CHECK FAILED")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["run", "_step"])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--src")
    ap.add_argument("--scratch")
    ap.add_argument("--venv-python")
    ap.add_argument("--method", choices=["rk2", "rk3"])
    ap.add_argument("--mode", choices=["trace", "record"])
    ap.add_argument("--out")
    ap.add_argument("--calls")
    ap.add_argument("--out-json", default=OUT_JSON)
    ap.add_argument("--no-md", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        return check(a)
    if a.cmd == "_step":
        return step_main(a)
    if a.cmd == "run":
        os.makedirs(a.scratch, exist_ok=True)
        doc = run(a.src, a.scratch)
        with open(a.out_json, "w") as fh:
            fh.write(dumps(doc))
        if not a.no_md:
            with open(OUT_MD, "w") as fh:
                fh.write(render_md(json.loads(dumps(doc))))  # render what the JSON holds (sorted keys)
        allpass = all(r["verdict"] == "PASS" for rows in doc["bitwise"].values() for r in rows)
        print(f"bitwise all PASS: {allpass}; mutants " + "; ".join(
            f"{n} {m['killed']}/{m['killed'] + m['survived']} killed" for n, m in doc["mutation"].items())
            + f"; wall {doc['wall_seconds']['total']} s")
        return 0
    ap.error("give run or --check")
    return 2


if __name__ == "__main__":
    sys.exit(main())
