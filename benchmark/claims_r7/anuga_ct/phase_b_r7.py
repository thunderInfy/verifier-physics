"""Round 7 anuga COMPUTED-TRANSCRIBED, phase B: equivalence by execution, the shadow trace, the replay, the exact-type
run and the grades for anuga_core #3, #4, #11, #12. Writes REPORT_ANUGA_CT_R7.{json,md}.

Rules applied: PREREG_R7.md, the compiled-grades entry (item 1 (i)-(v), item 3), the 2026-12-09 `_update` entry
(items 1-4) and the 2026-12-09 rulings entry (items 1-3). Inputs: phase A's transcriptions (transcriptions_r7.py),
helper input sets and probed step inputs (phase_a_r7.HELPER_INPUTS / PROBE, unchanged) and its mutation record
(PHASE_A_R7.json).

Pieces (each in the anuga 4.2.0 wheel venv, the shipped compiled code as reference):
1. Equivalence (rulings entry item 2 (a)): `_update` and its surviving mutant run through the same entry wrapper
   (`entry_update`, a line-by-line mirror of quantity_openmp_ext.pyx:76-86) on every helper input set; the shipped
   entry runs on the same sets too, to tie the wrapper to it. Item 2 (b): the killed sign, index and coefficient
   mutants on `_update`'s state arithmetic, cited from PHASE_A_R7.json.
2. Shadow trace (child `_shadow`): the shipped step on doubles at the probed inputs, every compiled callable of every
   anuga *_ext module wrapped and every anuga Python line followed (trace_step.Tracer's method); each write to a
   tracked array is recorded in order with its writer and code location, and the arrays' values after it (scratch
   only). A write to the state by anything outside the phase A helper list stops the run.
3. Replay (item 1 (iv)): the recorded trace is replayed on doubles from the initial state with the transcriptions in
   place of the C helpers; after every event and every stage the replica must equal the shipped state bit for bit.
4. Exact types (child `_exact`): the shipped Python orchestration (Generic_Domain.evolve -> evolve_one_rk2/3_step)
   with the three C entries replaced by `entry_*` over the transcriptions and the state in object arrays:
   (a) kind `fraction`: forms.ExactNum values (Fractions whose arithmetic with a double stays exact) at the probed
       inputs; logs the `x == 0` (631) and 638 decisions per `_update` call for comparison with the doubles run;
   (b) kind `forms`: the round 5 machinery unchanged, `physverify.stepmap.recognise.collect` + `analyse` (LinearForm
       states, ExactNum t and h); the coefficient table and `attach_verdicts` (rk_round2) only if it returns RK-FORM.
       Kept as the phase B record: it stops at `_update`'s `x == 0` (quantity_openmp.c:631).
   (c) kind `valued` (step 4, PREREG_R7.md branch-rule entry items 1-4): the same probe, the state in
       valued_forms_r7.ValuedForm, the entries over the transcriptions instrumented by valued_forms_r7.instrument
       (comparisons kind a / b, both arms at every kind b, structural-zero division); at the three probe pairs and
       once at PHASE_A_R7's own point (t = 0, h = dt) to compare values with (a) and branches with the doubles run.
5. Step 4 runs only if CONTROLS_R7.json (controls_r7.py, item 5) says every control behaves and was made with the
   same valued_forms_r7.py; the grades come from (c).

Commands
  uv run -q --no-project --python <venv>/bin/python python -I phase_b_r7.py run --scratch <dir>
      (refuses on a dirty work tree: the runs are made from a commit, recorded by its subject)
  uv run python phase_b_r7.py --check [--venv-python P --scratch DIR] [--no-git]
      render, consistency with PHASE_A_R7.json / DOMAINS_R7.json / the transcriptions, the ancestor checks
      (`git merge-base --is-ancestor`, commits found by subject); with the venv, a fresh run equals the JSON
      (wall times excepted).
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
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [HERE, ROOT]

import mutation_harness as M  # noqa: E402
import phase_a_r7 as P  # noqa: E402
import transcriptions_r7 as T  # noqa: E402

OUT_JSON = os.path.join(HERE, "REPORT_ANUGA_CT_R7.json")
OUT_MD = os.path.join(HERE, "REPORT_ANUGA_CT_R7.md")
SCHEMA = "anuga-ct-report-r7/1"
ME = os.path.abspath(__file__)
REL = "benchmark/claims_r7/anuga_ct/"

PHASE_A_SUBJECT = ("R7 anuga CT phase A: transcriptions, bitwise check vs the shipped entries, mutation control, "
                   "coverage, probed inputs")
STEP0_PREFIX = "R7 anuga: rulings entry"
STEP0_BRANCH_PREFIX = "R7 anuga: branch-rule entry"
CONTROLS_PREFIX = "R7 anuga CT step 4: CONTROLS_R7"
# the first phase B report (no grade) was made from this commit; since step 4 the whole report is re-run from a commit
# whose subject starts with RUN_FROM_PREFIX
PHASE_B_FIRST_RUN_SUBJECT = ("R7 anuga CT phase B: phase_b_r7.py (equivalence by execution, shadow trace, replay, "
                             "exact-type runs, grades), the commit the phase B runs are made from")
RUN_FROM_PREFIX = "R7 anuga CT step 4: phase_b_r7.py"

# quantity_openmp_ext.pyx:86 at the record commit (quoted in the rulings entry, item 2)
ENTRY_MSG = "update: division by zero in semi implicit update - call Stephen :)"
SURVIVOR = ("_update", "coefficient", "line 9: 1 -> 2")
# _update transcription lines doing state arithmetic: 6 (c:634 explicit update), 7 (c:637 denominator), 11 (c:641)
UPDATE_STATE_LINES = (6, 7, 11)

LIMIT = P.LIMIT
FMA_LINE = ("FMA contraction not checked by disassembly (of `a*Q + b*Q_backup`, quantity_openmp.c:606, or `Q + dt*E`, "
            "634); the bitwise checks would expose it only where fused and unfused results differ at these inputs.")
ERRATUM = ("Erratum (rulings entry item 3): the round 5 rk2 record's why_not_forced says the shallow-water override "
           "uses the same Quantity.update / saxpy C kernels; the phase A traces (anuga_ct/traces_sw) show it does not "
           "(it uses sw_domain_openmp_ext.update_conserved_quantities / saxpy_conserved_quantities). The round 5 "
           "record is left as it stands.")
NOT_REACHED_DE = "DE1/DE2 shallow-water path NOT REACHED (compiled, x*c/c at core_kernels.c:2453)"
LINE_638 = ("Helper-level coverage of quantity_openmp.c:638 (no verdict evidence; 2026-12-09 `_update` entry item 3): "
            "both arms ran at helper level only, through the shipped entry, on sets {sets}; on the claims' path the "
            "line is 'unreachable on the claim's path (argued from code, observed in trace, not proven)'.")

TRACKED = ["centroid_values", "centroid_backup_values", "explicit_update", "semi_implicit_update", "vertex_values",
           "edge_values", "boundary_values"]
STATE = ("centroid_values", "centroid_backup_values", "semi_implicit_update")
REPLAYED = STATE + ("explicit_update",)
EXT = "anuga.abstract_2d_finite_volumes.quantity_openmp_ext"
C_HELPER_OF = {"update": "_update", "backup_centroid_values": "_backup_centroid_values",
               "saxpy_centroid_values": "_saxpy_centroid_values"}
PY_DIVIDE_SITE = "anuga/abstract_2d_finite_volumes/generic_domain.py:2415"
RHS_WRITER = "ProbeDomain.compute_fluxes (our right-hand side; writes explicit_update only)"
ALLOWED = {f"{EXT}.{f}" for f in C_HELPER_OF} | {PY_DIVIDE_SITE}


# ---------------------------------------------------------------- entry wrappers (mirror quantity_openmp_ext.pyx)


def entry_update(helper, quantity, timestep):
    """quantity_openmp_ext.pyx:38-86 `update`: read the three arrays (76-78), N (80), call the helper (83), and
    `assert err == 0, ENTRY_MSG` (86, written as a raise so that python -O cannot drop it)."""
    centroid_values = quantity.centroid_values
    explicit_update = quantity.explicit_update
    semi_implicit_update = quantity.semi_implicit_update
    N = len(centroid_values)
    err = helper(N, timestep, centroid_values, explicit_update, semi_implicit_update)
    if not err == 0:
        raise AssertionError(ENTRY_MSG)


def entry_backup(helper, quantity):
    """pyx:89-103: the helper's err is discarded."""
    helper(len(quantity.centroid_values), quantity.centroid_values, quantity.centroid_backup_values)


def entry_saxpy(helper, quantity, a, b):
    """pyx:105-119: the helper's err is discarded."""
    helper(len(quantity.centroid_values), a, b, quantity.centroid_values, quantity.centroid_backup_values)


class _Q:
    """A small object holding the arrays the entries read."""


def sha_arr(arr) -> str:
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(np.asarray(arr, dtype="<f8")).tobytes()).hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def survivor_source() -> str:
    for m in M.mutants(T.SOURCES["_update"], every_site=True):
        if (m["kind"], m["change"]) == SURVIVOR[1:]:
            return m["source"]
    raise SystemExit("the phase A survivor is not among the regenerated mutants")


# ---------------------------------------------------------------- 1. equivalence by execution


def equivalence() -> dict:
    import numpy as np
    from anuga.abstract_2d_finite_volumes import quantity_openmp_ext as ext
    names = ["centroid_values", "explicit_update", "semi_implicit_update"]
    runners = {"original": lambda q, dt: entry_update(T.load("_update"), q, dt),
               "mutant": lambda q, dt: entry_update(T.load("_update", survivor_source()), q, dt),
               "shipped": lambda q, dt: ext.update(q, dt)}
    rows = []
    for s in P.HELPER_INPUTS["_update"]:
        row = {"set": s["id"]}
        for who, fn in runners.items():
            q = _Q()
            for n in names:
                setattr(q, n, np.ascontiguousarray(np.array(s[n], dtype=np.float64)))
            exc = None
            try:
                fn(q, float(s["timestep"]))
            except Exception as e:  # noqa: BLE001 - the exception is the observable
                exc = {"type": type(e).__name__, "message": str(e)}
            row[who] = {"exception": exc, "sha256": {n: sha_arr(getattr(q, n)) for n in names}}
        row["mutant_equals_original"] = row["mutant"] == row["original"]
        row["shipped_equals_original"] = row["shipped"] == row["original"]
        row["line_638_true_arm"] = row["shipped"]["exception"] is not None
        rows.append(row)
    return {"mutant": {"helper": SURVIVOR[0], "kind": SURVIVOR[1], "change": SURVIVOR[2],
                       "c_line": "quantity_openmp.c:639 (err = -1 -> err = -2)"},
            "entry_wrapper": "phase_b_r7.entry_update (mirrors quantity_openmp_ext.pyx:76-86)",
            "rows": rows,
            "identical_on_all_sets": all(r["mutant_equals_original"] for r in rows),
            "wrapper_equals_shipped_entry_on_all_sets": all(r["shipped_equals_original"] for r in rows),
            "sets_with_638_true_arm": [r["set"] for r in rows if r["line_638_true_arm"]]}


def cited_kills(phase_a: dict) -> dict:
    """Rulings entry item 2 (b): killed sign / index / coefficient mutants of `_update` on its state arithmetic."""
    out = {}
    for kind in ("sign", "index", "coefficient"):
        hits = []
        for i, r in enumerate(phase_a["mutation"]["_update"]["mutants"]):
            if r["kind"] != kind or r["result"] != "KILLED":
                continue
            line = int(r["change"].split(":")[0].split()[1])
            if line in UPDATE_STATE_LINES:
                hits.append({"row": i, "site": r["site"], "change": r["change"], "why": r["why"]})
        out[kind] = hits
    return out


# ---------------------------------------------------------------- the probed domain (doubles or exact)


def make_domain(method, start=0.0, dt=None, rhs=None, exact=False):
    import numpy as num
    from anuga.abstract_2d_finite_volumes.generic_boundary_conditions import Dirichlet_boundary
    from anuga.abstract_2d_finite_volumes.generic_domain import Generic_Domain
    from anuga.abstract_2d_finite_volumes.mesh_factory import rectangular

    lam, mu = P.PROBE["lam"], P.PROBE["mu"]
    dt = P.PROBE["dt"] if dt is None else dt

    class ProbeDomain(Generic_Domain):
        def compute_fluxes(self):
            if rhs is not None:
                rhs(self)
            else:  # phase_a_r7.step_main's right-hand side, unchanged
                t = self.get_time()
                for name in self.conserved_quantities:
                    Q = self.quantities[name]
                    Q.explicit_update[:] = lam * Q.centroid_values + mu * t
            self.flux_timestep = dt

        def apply_protection_against_isolated_degenerate_timesteps(self):
            return

    points, vertices, boundary = rectangular(2, 1)
    domain = ProbeDomain(source=points, triangles=vertices, boundary=boundary,
                         conserved_quantities=P.PROBE["conserved_quantities"], other_quantities=[])
    domain.set_default_order(P.PROBE["set_default_order"])
    domain.set_timestepping_method(method)
    if start:
        domain.set_starttime(start)
    domain.set_fixed_flux_timestep(dt)
    domain.set_boundary({tag: Dirichlet_boundary([0.0] * 2) for tag in domain.get_boundary_tags()})
    if exact:
        # State arrays as object arrays (exact element types). vertex_values goes through its backing attribute
        # because the property's setter casts to float (quantity.py:197-202); nothing of the package is redefined.
        for name in domain.conserved_quantities:
            Q = domain.quantities[name]
            for a in ("centroid_values", "centroid_backup_values", "explicit_update", "semi_implicit_update",
                      "vertex_values", "edge_values"):
                arr = getattr(Q, a)
                o = num.empty(arr.shape, dtype=object)
                o[...] = 0
                setattr(Q, "_vertex_values" if a == "vertex_values" else a, o)
    return domain, ProbeDomain


def patch_entries(new: dict):
    """Replace quantity_openmp_ext.update / backup_centroid_values / saxpy_centroid_values (the module attribute and
    every `from ... import` binding in an anuga module), as phase_a_r7.step_main's record mode does."""
    from anuga.abstract_2d_finite_volumes import quantity_openmp_ext as ext
    orig = {n: getattr(ext, n) for n in new}
    by_id = {id(orig[n]): new[n] for n in orig}
    for n in orig:
        setattr(ext, n, new[n])
    for mname, mod in list(sys.modules.items()):
        if mname.startswith("anuga") and mod is not None and mod is not ext:
            for an, v in list(vars(mod).items()):
                if id(v) in by_id:
                    setattr(mod, an, by_id[id(v)])
    return orig


# ---------------------------------------------------------------- 2. shadow trace (child)


def _anuga_rel(path):
    import anuga
    d = os.path.dirname(os.path.abspath(anuga.__file__))
    p = os.path.abspath(path)
    return "anuga/" + os.path.relpath(p, d).replace(os.sep, "/") if p.startswith(d + os.sep) else None


def _call_path(frame):
    """The anuga Python frames above a call, innermost first, as 'file:line (function)'."""
    out = []
    f = frame
    while f is not None:
        r = _anuga_rel(f.f_code.co_filename)
        if r:
            out.append(f"{r}:{f.f_lineno} ({f.f_code.co_name})")
        f = f.f_back
    return out


def _step_line(frame):
    f = frame
    while f is not None:
        if f.f_code.co_name.startswith("evolve_one_rk") and _anuga_rel(f.f_code.co_filename):
            return f"{_anuga_rel(f.f_code.co_filename)}:{f.f_lineno} ({f.f_code.co_name})"
        f = f.f_back
    return None


def shadow_main(a) -> int:
    import numpy as num
    import trace_step as TS

    class Shadow(TS.Tracer):
        def __init__(self, domain):
            self.pending_c = None
            super().__init__(domain)

        def values(self):
            self.in_digest = True
            try:
                out = {}
                for name in self.domain.conserved_quantities:
                    Q = self.domain.quantities[name]
                    for k in TRACKED:
                        arr = getattr(Q, k, None)
                        out[f"{name}.{k}"] = None if arr is None else [float(x).hex() for x in num.ravel(arr)]
                return out
            finally:
                self.in_digest = False

        def state_values(self, v):
            return {k: x for k, x in v.items() if k.split(".", 1)[1] in REPLAYED}

        def wrap(self, mod, fname, fn):
            tracer = self

            def wrapped(*args, **kw):
                if not tracer.active or tracer.depth_ext:
                    return fn(*args, **kw)
                tracer.depth_ext += 1
                fr = sys._getframe(1)
                before = tracer.digest()
                unexplained = tracer.changed(before)
                if unexplained:
                    tracer.record_python_write(unexplained, before)
                vb = tracer.values()
                try:
                    return fn(*args, **kw)
                finally:
                    after = tracer.digest()
                    va = tracer.values()
                    tracer.depth_ext -= 1
                    ch = sorted(k for k in after if after[k] != before[k])
                    q = next((x for x in args if hasattr(x, "centroid_values")), None)
                    qname = next((n for n, Q in tracer.domain.quantities.items() if Q is q), None)
                    tracer.events.append({
                        "kind": "compiled", "writer": f"{mod}.{fname}", "quantity": qname,
                        "float_args": [float(x).hex() for x in args if isinstance(x, float)],
                        "call_path": _call_path(fr), "step_line": _step_line(fr), "writes": ch,
                        "before": tracer.state_values(vb), "after": tracer.state_values(va)})
                    tracer.last = after

            wrapped.__wrapped__ = fn
            return wrapped

        def record_python_write(self, keys, now):
            ev = {"kind": "python", "writer": self.prev_site.split(" ", 1)[0] if self.prev_site else None,
                  "site": self.prev_site, "step_line": self.cur_step_line, "writes": keys,
                  "after": self.state_values(self.values())}
            if ev["writer"] == PY_DIVIDE_SITE:
                ev["c"] = float(self.pending_c).hex()
            self.events.append(ev)
            self.last = now

        def local_trace(self, frame, event, arg):
            if self.active and not self.depth_ext:
                self.cur_step_line = _step_line(frame)
            if event == "line" and self.active and not self.depth_ext and \
                    f"{_anuga_rel(frame.f_code.co_filename)}:{frame.f_lineno}" == PY_DIVIDE_SITE:
                self.pending_c = frame.f_locals.get("c")
            return super().local_trace(frame, event, arg)

        def flush(self, frame):
            now = self.digest()
            ch = self.changed(now)
            if ch:
                self.cur_step_line = _step_line(frame)
                self.record_python_write(ch, now)

    lam, mu = P.PROBE["lam"], P.PROBE["mu"]
    holder = {}

    def rhs(dom):
        tr = holder["tracer"]
        if not tr.active:
            t = dom.get_time()
            for name in dom.conserved_quantities:
                Q = dom.quantities[name]
                Q.explicit_update[:] = lam * Q.centroid_values + mu * t
            return
        fr = sys._getframe(1)
        tr.flush(fr)
        t = dom.get_time()
        for name in dom.conserved_quantities:
            Q = dom.quantities[name]
            Q.explicit_update[:] = lam * Q.centroid_values + mu * t
        now = tr.digest()
        tr.events.append({"kind": "rhs", "writer": RHS_WRITER, "time": float(t).hex(), "call_path": _call_path(fr),
                          "step_line": _step_line(fr), "writes": tr.changed(now),
                          "after": tr.state_values(tr.values())})
        tr.last = now

    domain, _cls = make_domain(a.method, rhs=rhs)
    for name, vals in P.PROBE["y0"].items():
        domain.quantities[name].centroid_values[:] = vals
    tracer = Shadow(domain)
    tracer.cur_step_line = None
    holder["tracer"] = tracer
    wrapped_modules = TS.install_wrappers(tracer)
    initial = tracer.values()
    sys.settrace(tracer.global_trace)
    tracer.active = True
    try:
        for _t in domain.evolve(yieldstep=P.PROBE["dt"], finaltime=P.PROBE["dt"]):
            tracer.events.append({"kind": "yield", "time": float(_t).hex()})
    finally:
        tracer.active = False
        sys.settrace(None)
    final = tracer.values()
    y1 = {n: [float(x).hex() for x in domain.quantities[n].centroid_values] for n in P.PROBE["conserved_quantities"]}
    out = {"method": a.method, "wrapped_ext_modules": wrapped_modules, "initial": initial, "final": final,
           "events": tracer.events, "y1_sha256": sha256_bytes(json.dumps(y1, sort_keys=True).encode())}
    with open(a.out, "w") as fh:
        json.dump(out, fh, sort_keys=True)
    return 0


def writer_list(tr: dict) -> dict:
    """Every write in the shadow trace, in order, classified; STOP (an entry in `stops`) on a write to the state by a
    writer outside the phase A helper list, or to explicit_update by anything but our right-hand side."""
    rows, stops = [], []
    for i, e in enumerate(tr["events"]):
        if e["kind"] == "yield" or not e.get("writes"):
            continue
        keys = sorted({k.split(".", 1)[1] for k in e["writes"]})
        loc = e.get("site") or (e["call_path"][0] if e.get("call_path") else None)
        c_loc = None
        if e["kind"] == "compiled" and e["writer"].startswith(EXT + "."):
            fn = e["writer"].rsplit(".", 1)[1]
            if fn in C_HELPER_OF:
                c_loc = T.ORIGIN[C_HELPER_OF[fn]]["source"]
        state_keys = [k for k in keys if k in STATE]
        if state_keys and e["writer"] not in ALLOWED:
            stops.append(f"event {i}: {e['writer']} writes {state_keys} (not in the phase A helper list)")
        if "explicit_update" in keys and e["writer"] != RHS_WRITER:
            stops.append(f"event {i}: {e['writer']} writes explicit_update")
        if e["kind"] == "rhs" and set(keys) - {"explicit_update"}:
            stops.append(f"event {i}: the right-hand side wrote {keys}")
        rows.append({"event": i, "kind": e["kind"], "writer": e["writer"], "quantity": e.get("quantity"),
                     "arrays": keys, "state": bool(state_keys), "python_location": loc, "c_location": c_loc,
                     "step_line": e.get("step_line")})
    return {"rows": rows, "stops": stops}


# ---------------------------------------------------------------- 3. replay (parent, doubles)


def _arr(hexes):
    import numpy as np
    return np.array([float.fromhex(h) for h in hexes], dtype=np.float64)


def replay(tr: dict) -> dict:
    lam, mu = P.PROBE["lam"], P.PROBE["mu"]
    qs = P.PROBE["conserved_quantities"]
    rep = {}
    for q in qs:
        o = _Q()
        for k in REPLAYED:
            setattr(o, k, _arr(tr["initial"][f"{q}.{k}"]))
        rep[q] = o
    U, S, B = T.load("_update"), T.load("_saxpy_centroid_values"), T.load("_backup_centroid_values")
    D = T.load("_py_divide_centroid_values")

    def snapshot():
        return {f"{q}.{k}": [float(x).hex() for x in getattr(rep[q], k)] for q in qs for k in REPLAYED}

    per_event = []
    for i, e in enumerate(tr["events"]):
        if e["kind"] == "yield" or "after" not in e:
            continue
        applied = None
        if e["kind"] == "compiled" and e["writer"].startswith(EXT + ".") and \
                e["writer"].rsplit(".", 1)[1] in C_HELPER_OF and e["writes"]:
            fn = e["writer"].rsplit(".", 1)[1]
            Q = rep[e["quantity"]]
            fa = [float.fromhex(x) for x in e["float_args"]]
            if fn == "update":
                entry_update(U, Q, fa[0])
            elif fn == "backup_centroid_values":
                entry_backup(B, Q)
            else:
                entry_saxpy(S, Q, fa[0], fa[1])
            applied = f"{T.ORIGIN[C_HELPER_OF[fn]]['source']} via transcription {C_HELPER_OF[fn]}"
        elif e["kind"] == "compiled" and e["writer"].startswith(EXT + ".") and \
                e["writer"].rsplit(".", 1)[1] in C_HELPER_OF:
            # a state helper whose bytes did not change (e.g. update of semi_implicit_update 0 -> 0): replay it too
            fn = e["writer"].rsplit(".", 1)[1]
            Q = rep[e["quantity"]]
            fa = [float.fromhex(x) for x in e["float_args"]]
            {"update": lambda: entry_update(U, Q, fa[0]), "backup_centroid_values": lambda: entry_backup(B, Q),
             "saxpy_centroid_values": lambda: entry_saxpy(S, Q, fa[0], fa[1])}[fn]()
            applied = f"{T.ORIGIN[C_HELPER_OF[fn]]['source']} via transcription {C_HELPER_OF[fn]} (no byte change)"
        elif e["kind"] == "python" and e["writer"] == PY_DIVIDE_SITE:
            q = sorted({k.split(".", 1)[0] for k in e["writes"]})
            if len(q) != 1:
                raise SystemExit(f"event {i}: 2415 wrote {e['writes']}")
            Q = rep[q[0]]
            D(len(Q.centroid_values), float.fromhex(e["c"]), Q.centroid_values)
            applied = f"{PY_DIVIDE_SITE} via transcription _py_divide_centroid_values"
        elif e["kind"] == "rhs":
            t = float.fromhex(e["time"])
            for q in qs:
                rep[q].explicit_update[:] = lam * rep[q].centroid_values + mu * t
            applied = "our right-hand side (lam*y + mu*t on doubles, as the adapter)"
        else:
            # vertex / edge / boundary values only (writer_list stops on anything else): not part of the replica
            if any(k.split(".", 1)[1] in REPLAYED for k in e["writes"]):
                raise SystemExit(f"event {i}: unreplayable write {e}")
        snap = snapshot()
        diff = next((f"{k}[{j}]: replica {a} vs shipped {b}" for k in sorted(snap)
                     for j, (a, b) in enumerate(zip(snap[k], e["after"][k])) if a != b), None)
        per_event.append({"event": i, "applied": applied, "step_line": e.get("step_line"), "equal": diff is None,
                          "first_difference": diff})
    fin = snapshot()
    final_diff = next((f"{k}[{j}]" for k in sorted(fin) for j, (a, b) in
                       enumerate(zip(fin[k], tr["final"][k])) if a != b), None)
    # stages: consecutive state-helper / 2415 events with the same step-function line
    stages, cur = [], None
    for pe in per_event:
        if pe["applied"] is None or pe["applied"].startswith("our right-hand side"):
            continue
        if cur is None or cur["step_line"] != pe["step_line"]:
            cur = {"step_line": pe["step_line"], "events": []}
            stages.append(cur)
        cur["events"].append(pe["event"])
    by_ev = {pe["event"]: pe for pe in per_event}
    out_st = []
    for k, st in enumerate(stages):
        upto = [pe for pe in per_event if pe["event"] <= st["events"][-1]]
        out_st.append({"stage": k, "step_line": st["step_line"], "events": st["events"],
                       "writers": sorted({by_ev[i]["applied"].split(" via ")[1] for i in st["events"]}),
                       "bit_for_bit_after_stage": by_ev[st["events"][-1]]["equal"],
                       "bit_for_bit_all_events_so_far": all(pe["equal"] for pe in upto)})
    first_bad = next((s for s in out_st if not s["bit_for_bit_all_events_so_far"]), None)
    return {"per_event_equal": all(pe["equal"] for pe in per_event), "events_replayed": len(per_event),
            "first_difference": next((pe for pe in per_event if not pe["equal"]), None),
            "final_equal": final_diff is None, "final_first_difference": final_diff,
            "stages": out_st, "first_stage_that_differs": first_bad["stage"] if first_bad else None,
            "replica_final_sha256": sha256_bytes(json.dumps(fin, sort_keys=True).encode())}


# ---------------------------------------------------------------- 4. exact types (child)


def _transcription_line(tb):
    """(transcription line, C file:line) of the innermost transcription frame in a traceback."""
    last = None
    while tb is not None:
        if tb.tb_frame.f_code.co_filename.startswith("<transcription "):
            last = (tb.tb_frame.f_code.co_filename[len("<transcription "):-1], tb.tb_lineno)
        tb = tb.tb_next
    if last is None:
        return None
    name, ln = last
    src = T.SOURCES[name].splitlines()[ln - 1]
    c = src.split("# ", 1)[1].split(" ", 1)[0] if "# " in src else None
    return {"transcription": name, "line": ln, "statement": src.split("  #", 1)[0].strip(), "mirrors": c}


def exact_main(a) -> int:
    import numpy as num
    from fractions import Fraction

    from physverify.stepmap import forms as FM

    U, S, B = T.load("_update"), T.load("_saxpy_centroid_values"), T.load("_backup_centroid_values")
    log = {"update_calls": [], "raise_in_transcription": None, "types_after_2415": set()}

    def e_update(q, timestep):
        zeros = [k for k, x in enumerate(q.centroid_values) if not isinstance(x, FM.LinearForm) and x == 0]
        try:
            entry_update(U, q, timestep)
            log["update_calls"].append({"zero_entries_631": zeros, "entry_raised_638": False})
        except AssertionError:
            log["update_calls"].append({"zero_entries_631": zeros, "entry_raised_638": True})
            raise
        except BaseException:
            if log["raise_in_transcription"] is None:
                log["raise_in_transcription"] = _transcription_line(sys.exc_info()[2])
                log["raise_call_path"] = _call_path(sys._getframe(1))
            raise

    patch_entries({"update": e_update, "backup_centroid_values": lambda q: entry_backup(B, q),
                   "saxpy_centroid_values": lambda q, x, y: entry_saxpy(S, q, x, y)})
    qs = P.PROBE["conserved_quantities"]
    out = {"method": a.method, "kind": a.kind}

    if a.kind == "valued":
        return valued_main(a)
    if a.kind == "fraction":
        run = FM.Run()
        dt = FM.ExactNum(Fraction(P.PROBE["dt"]), run)
        domain, _c = make_domain(a.method, dt=dt, exact=True)
        for name, vals in P.PROBE["y0"].items():
            domain.quantities[name].centroid_values[:] = [FM.ExactNum(Fraction(v), run) for v in vals]
        err = None
        try:
            for _t in domain.evolve(yieldstep=P.PROBE["dt"], finaltime=P.PROBE["dt"]):
                pass
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
        y1 = {n: [str(Fraction(x)) for x in domain.quantities[n].centroid_values] for n in qs}
        out.update({"error": err, "update_calls": log["update_calls"],
                    "element_types": sorted({type(x).__name__ for n in qs
                                             for x in domain.quantities[n].centroid_values}),
                    "y1_exact": y1, "y1_exact_sha256": sha256_bytes(json.dumps(y1, sort_keys=True).encode())})
    else:
        from physverify.stepmap.recognise import RK_FORM, analyse, attach_verdicts, collect

        def step(t, y, h, f):
            def rhs(dom):
                Y = num.empty((len(qs), len(dom)), dtype=object)
                for i, n in enumerate(qs):
                    Y[i, :] = dom.quantities[n].centroid_values
                k = f(dom.get_time(), Y)
                k = k.a if hasattr(k, "a") else k
                for i, n in enumerate(qs):
                    dom.quantities[n].explicit_update[:] = k[i]
            domain, _c = make_domain(a.method, start=t, dt=h, rhs=rhs, exact=True)
            for i, n in enumerate(qs):
                domain.quantities[n].centroid_values[:] = (y.a if hasattr(y, "a") else y)[i]
            for _t in domain.evolve(yieldstep=h, finaltime=t + h):
                pass
            res = num.empty((len(qs), len(domain)), dtype=object)
            for i, n in enumerate(qs):
                res[i, :] = domain.quantities[n].centroid_values
            return res

        trace = collect(step, (len(qs), 4), glue=(ME,))
        res = analyse(trace, "state")
        if res.get("verdict") == RK_FORM:
            attach_verdicts(res)
        pairs = [{k: p.get(k) for k in ("t", "h", "status", "raise", "error")} | {"f_calls": len(p["calls"])}
                 for p in trace["pairs"]]
        out.update({"pairs": pairs, "analyse": json.loads(json.dumps(res, default=str)),
                    "raise_in_transcription": log["raise_in_transcription"],
                    "raise_call_path": log.get("raise_call_path"), "update_calls": log["update_calls"],
                    "trace_sha256": sha256_bytes(json.dumps(trace, sort_keys=True, default=str).encode())})
    with open(a.out, "w") as fh:
        json.dump(out, fh, sort_keys=True, default=str)
    return 0


def valued_main(a) -> int:
    """Step 4 (branch-rule entry items 1-4): the shipped orchestration with the entries over the INSTRUMENTED
    transcriptions (valued_forms_r7.instrument: comparisons and conditional expressions routed through the rule hooks;
    the text is phase A's), the state in valued forms. Probed (a) by the reused collect + analyse at its three
    (t, h) pairs, values from PHASE_A_R7's y0, lam, mu; (b) once more at PHASE_A_R7's own point (t = 0, h = dt), to
    compare the carried values with the Fraction run and the value-decided branches with the doubles run."""
    import numpy as num
    from fractions import Fraction

    import valued_forms_r7 as VF
    from physverify.stepmap.probe import probe_once
    from physverify.stepmap.recognise import RK_FORM, analyse, attach_verdicts, collect

    UI = VF.instrument("_update", T.SOURCES["_update"])
    SI = VF.instrument("_saxpy_centroid_values", T.SOURCES["_saxpy_centroid_values"])
    BI = VF.instrument("_backup_centroid_values", T.SOURCES["_backup_centroid_values"])
    calls = []

    def e_update(q, timestep):
        ctx = VF.active()
        mark = len(ctx.log)
        raised = False
        try:
            entry_update(UI, q, timestep)
        except AssertionError:
            raised = True
            raise
        finally:
            ctx.n_update = getattr(ctx, "n_update", 0) + 1
            for r in ctx.log[mark:]:
                r["update_call"] = ctx.n_update
            r631 = [r for r in ctx.log[mark:] if r["site"]["mirrors"] == "quantity_openmp.c:631"]
            for i, r in enumerate(r631):
                r["element"] = i
            calls.append({"zero_entries_631": [i for i, r in enumerate(r631) if r["branch"]],
                          "entry_raised_638": raised})

    patch_entries({"update": e_update, "backup_centroid_values": lambda q: entry_backup(BI, q),
                   "saxpy_centroid_values": lambda q, x, y: entry_saxpy(SI, q, x, y)})
    qs = P.PROBE["conserved_quantities"]
    lam, mu = Fraction(P.PROBE["lam"]), Fraction(P.PROBE["mu"])

    def inner(t, y, h, f):
        def rhs(dom):
            Y = num.empty((len(qs), len(dom)), dtype=object)
            for i, n in enumerate(qs):
                Y[i, :] = dom.quantities[n].centroid_values
            k = f(dom.get_time(), Y)
            k = k.a if hasattr(k, "a") else k
            for i, n in enumerate(qs):
                dom.quantities[n].explicit_update[:] = k[i]
        domain, _c = make_domain(a.method, start=t, dt=h, rhs=rhs, exact=True)
        for i, n in enumerate(qs):
            domain.quantities[n].centroid_values[:] = (y.a if hasattr(y, "a") else y)[i]
        for _t in domain.evolve(yieldstep=h, finaltime=t + h):
            pass
        res = num.empty((len(qs), len(domain)), dtype=object)
        for i, n in enumerate(qs):
            res[i, :] = domain.quantities[n].centroid_values
        return res

    def y_value(idx):
        return Fraction(P.PROBE["y0"][qs[idx[0]]][idx[1]])

    def rhs_value(t, vals):
        out = num.empty(vals.shape, dtype=object)
        for idx in num.ndindex(*vals.shape):
            out[idx] = lam * vals[idx] + mu * t
        return out

    fns = (UI, SI, BI)
    ctxs = []
    trace = collect(VF.valued_step(inner, y_value, rhs_value, fns=fns, ctxs=ctxs), (len(qs), 4), glue=(ME,))
    res = analyse(trace, "state")
    if res.get("verdict") == RK_FORM:
        attach_verdicts(res)
    summ = VF.summary(ctxs)
    ok, why = VF.gradable(res, summ)
    b_rows = [{"pair": i + 1, "update_call": r.get("update_call"), "element": r.get("element"),
               **{k: r[k] for k in ("op", "operands", "branch", "arms_identical", "arm_true", "arm_false")},
               "site": f"{r['site']['transcription']} line {r['site']['line']} ({r['site']['mirrors']})"}
              for i, c in enumerate(ctxs) for r in c.log if r["kind"] == "b"]
    del summ["value_decided"]  # replaced by b_rows (the same records, with the pair, call and element)
    pairs = [{k: p.get(k) for k in ("t", "h", "status", "raise", "error")} | {"f_calls": len(p["calls"])}
             for p in trace["pairs"]]
    probe_calls = list(calls)

    # PHASE_A_R7's own point: t = 0, h = dt
    calls.clear()
    ctx0 = []
    r0 = probe_once(VF.valued_step(inner, y_value, rhs_value, fns=fns, ctxs=ctx0), Fraction(0),
                    Fraction(P.PROBE["dt"]), (len(qs), 4), glue=(ME,))
    s0 = VF.summary(ctx0)
    y1v = None
    if r0["out"] is not None and not isinstance(r0["out"], str):
        y1v = {n: [str(VF.value_of(e, ctx0[0])) for e in r0["out"][i]] for i, n in enumerate(qs)}
    out = {"method": a.method, "kind": "valued",
           "rules": summ["rules"], "pairs": pairs, "analyse": json.loads(json.dumps(res, default=str)),
           "summary": summ, "b_rows": b_rows, "gradable": ok, "gradable_why": why, "update_calls_pairs": probe_calls,
           "phase_a_point": {"t": "0", "h": str(Fraction(P.PROBE["dt"])),
                             "status": "raise" if r0["raise"] else "error" if r0["error"] else "ok",
                             "error": r0["error"], "raise": r0["raise"].as_dict() if r0["raise"] else None,
                             "summary": {k: v for k, v in s0.items() if k != "value_decided"},
                             "update_calls": list(calls), "y1_values": y1v},
           "trace_sha256": sha256_bytes(json.dumps(trace, sort_keys=True, default=str).encode())}
    with open(a.out, "w") as fh:
        json.dump(out, fh, sort_keys=True, default=str)
    return 0


def doubles_branches(tr: dict) -> list[dict]:
    """The 631 / 638 decisions of each shipped `update` call in the shadow trace (inputs from the recorded values)."""
    out = []
    for e in tr["events"]:
        if e["kind"] == "compiled" and e["writer"] == f"{EXT}.update":
            cv = e["before"][f"{e['quantity']}.centroid_values"]
            si = e["before"][f"{e['quantity']}.semi_implicit_update"]
            zeros = [k for k, h in enumerate(cv) if float.fromhex(h) == 0.0]
            # line 638's true arm needs a nonzero semi_implicit_update; the entry raised iff the call raised, which
            # the shadow run would have shown as an exception (none was): record the input that decides it
            out.append({"quantity": e["quantity"], "zero_entries_631": zeros,
                        "semi_implicit_update_all_zero": all(float.fromhex(h) == 0.0 for h in si),
                        "entry_raised_638": False})
    return out


# ---------------------------------------------------------------- run


def git(*args) -> str:
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True, check=True).stdout


def run(scratch: str, dev: bool = False) -> dict:
    import anuga
    import numpy

    if dev:
        run_from = "DEV (uncommitted work tree; not a report)"
    elif git("status", "--porcelain").strip():
        raise SystemExit("the work tree is not clean: commit first (the runs are made from a commit)")
    else:
        run_from = git("log", "-1", "--format=%s").strip()
    if not dev and not run_from.startswith(RUN_FROM_PREFIX):
        raise SystemExit(f"HEAD's subject must start with {RUN_FROM_PREFIX!r} (got {run_from!r})")
    wall = {}
    with open(P.OUT_JSON) as fh:
        phase_a = json.load(fh)

    controls = controls_status()
    if not controls["ok"]:
        raise SystemExit("STOP (branch-rule entry item 5): " + controls["why"])
    t0 = time.monotonic()
    eq = equivalence()
    wall["equivalence"] = time.monotonic() - t0
    kills = cited_kills(phase_a)

    methods = {}
    for method in P.PROBE["methods"]:
        t1 = time.monotonic()
        sp = os.path.join(scratch, f"shadow_{method}.json")
        subprocess.run([sys.executable, "-I", ME, "_shadow", "--method", method, "--out", sp], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(sp, "rb") as fh:
            raw = fh.read()
        tr = json.loads(raw)
        wl = writer_list(tr)
        if wl["stops"]:
            raise SystemExit("STOP: " + "; ".join(wl["stops"]))
        wall[f"shadow_{method}"] = time.monotonic() - t1
        t2 = time.monotonic()
        rp = replay(tr)
        wall[f"replay_{method}"] = time.monotonic() - t2
        m = {"shadow": {"file_sha256": sha256_bytes(raw), "events": len(tr["events"]),
                        "wrapped_ext_modules": tr["wrapped_ext_modules"], "y1_sha256": tr["y1_sha256"],
                        "y1_sha256_phase_a": phase_a["step"][method]["y1_sha256"],
                        "writers": wl["rows"]},
             "replay": rp, "doubles_branches": doubles_branches(tr)}
        if not (rp["per_event_equal"] and rp["final_equal"]):
            m["exact"] = None  # STOP for this method: no exact-type run, no grade
            methods[method] = m
            continue
        for kind in ("fraction", "forms", "valued"):
            t3 = time.monotonic()
            ep = os.path.join(scratch, f"exact_{method}_{kind}.json")
            subprocess.run([sys.executable, "-I", ME, "_exact", "--method", method, "--kind", kind, "--out", ep],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with open(ep) as fh:
                m.setdefault("exact", {})[kind] = json.load(fh)
            wall[f"exact_{method}_{kind}"] = time.monotonic() - t3
        fr = m["exact"]["fraction"]
        y1d = {n: [float.fromhex(h) for h in tr["final"][f"{n}.centroid_values"]] for n in P.PROBE["conserved_quantities"]}
        from fractions import Fraction
        fr["y1_exact_equals_doubles"] = {n: [Fraction(x) == Fraction(v) for x, v in zip(fr["y1_exact"][n], y1d[n])]
                                         for n in y1d}
        dbl = [{k: v for k, v in r.items() if k in ("zero_entries_631", "entry_raised_638")}
               for r in m["doubles_branches"]]
        fr["branches_equal_doubles"] = dbl == fr["update_calls"]
        va = m["exact"]["valued"]
        pa = va["phase_a_point"]
        pa["y1_values_equal_fraction_run"] = pa["y1_values"] == fr["y1_exact"]
        pa["branches_equal_doubles"] = dbl == pa["update_calls"]
        pa["y1_values_sha256"] = sha256_bytes(json.dumps(pa["y1_values"], sort_keys=True).encode())
        del pa["y1_values"]  # kept only as its sha256, like the Fraction run's
        del fr["y1_exact"]  # kept only as its sha256 (the exact y1 is not needed for any rule)
        methods[method] = m
    wall["total"] = time.monotonic() - t0

    with open(ME, "rb") as fh:
        me_sha = sha256_bytes(fh.read())
    with open(os.path.join(HERE, "transcriptions_r7.py"), "rb") as fh:
        tr_sha = sha256_bytes(fh.read())
    doc = {"schema": SCHEMA, "record_commit": T.RECORD_COMMIT, "builder_sha256": me_sha,
           "transcriptions_sha256": tr_sha, "valued_forms_sha256": controls["valued_forms_sha256"],
           "controls": controls,
           "commits": {"phase_a_subject": PHASE_A_SUBJECT, "step0_subject": step0_subject(),
                       "step0_branch_subject": step0_subject(STEP0_BRANCH_PREFIX),
                       "controls_subject": step0_subject(CONTROLS_PREFIX),
                       "phase_b_first_run_subject": PHASE_B_FIRST_RUN_SUBJECT,
                       "run_from_subject": run_from},
           "environment": {"python": sys.version.split()[0], "anuga": anuga.__version__, "numpy": numpy.__version__,
                           "omp_num_threads": os.environ.get("OMP_NUM_THREADS")},
           "probe": {"inputs": P.PROBE, "phase_a_probe_unchanged": phase_a["probe"]["inputs"] ==
                     json.loads(json.dumps(P.PROBE))},
           "equivalence": eq, "cited_kills_2b": kills,
           "helper_638_sets": [k for k, v in phase_a["update_638_helper_level"]["entry_raised_per_set"].items() if v],
           "methods": methods, "wall_seconds": {k: round(v, 2) for k, v in wall.items()}}
    doc["grades"] = grades(doc)
    return doc


def step0_subject(prefix: str = STEP0_PREFIX) -> str:
    lines = [s for s in git("log", "--format=%s").splitlines() if s.startswith(prefix)]
    if len(lines) != 1:
        raise SystemExit(f"expected exactly one commit whose subject starts with {prefix!r}, found {len(lines)}")
    return lines[0]


def controls_status() -> dict:
    """Branch-rule entry item 5: the committed controls (CONTROLS_R7.json) behave, and were made with the
    valued_forms_r7.py the claim runs use (same sha256). Otherwise no claim is run."""
    import controls_r7 as C
    with open(C.OUT_JSON, "rb") as fh:
        raw = fh.read()
    cd = json.loads(raw)
    with open(os.path.join(HERE, "valued_forms_r7.py"), "rb") as fh:
        vf = sha256_bytes(fh.read())
    ok = cd["all_controls_behave"] and cd["valued_forms_sha256"] == vf
    why = ("" if ok else "the controls do not all behave" if not cd["all_controls_behave"] else
           "CONTROLS_R7.json was made with another valued_forms_r7.py")
    return {"ok": ok, "why": why, "valued_forms_sha256": vf, "controls_json_sha256": sha256_bytes(raw),
            "verdicts": cd["verdicts"],
            "runs": [{k: r[k] for k in ("toy", "rules", "outcome", "why", "table", "silent_zero_divisions")}
                     for r in cd["runs"]]}


# ---------------------------------------------------------------- grades


def _trusted(method: str) -> str:
    with open(os.path.join(HERE, "transcriptions_r7.py")) as fh:
        lines = fh.read().split("\n")
    names = ["_backup_centroid_values", "_update", "_saxpy_centroid_values"] + \
        (["_py_divide_centroid_values"] if method == "rk3" else [])
    parts = []
    for n in names:
        ln = next(i + 1 for i, s in enumerate(lines) if s.lstrip().startswith(f'"{n}": \'\'\'def {n}('))
        parts.append(f"{T.ORIGIN[n]['source']} by transcriptions_r7.py:{ln} `{n}`")
    return "; ".join(parts)


def update_status(doc: dict) -> dict:
    eq = doc["equivalence"]
    kinds_ok = all(doc["cited_kills_2b"][k] for k in ("sign", "index", "coefficient"))
    equivalent = eq["identical_on_all_sets"] and bool(eq["sets_with_638_true_arm"])
    return {"equivalent_at_interface": equivalent, "kinds_killed": kinds_ok,
            "void": not (equivalent and kinds_ok),
            "why": ("EQUIVALENT-AT-INTERFACE by execution and a killed sign, index and coefficient fault on the state "
                    "arithmetic: `_update`'s part is not void (rulings entry item 2)") if equivalent and kinds_ok else
                   ("the survivor is a plain survivor" if not equivalent else
                    "a fault kind has no killed mutant on the state arithmetic") + ": `_update` is void"}


CERTIFIED = ("VERIFIED", "WITHIN-WRITTEN-PRECISION")
SCHEME_NOTE = {
    "rk2": "Not graded (the grade is the order): this table is the textbook Heun / explicit trapezoidal tableau "
           "(A21 = 1, b = (1/2, 1/2), c = (0, 1)).",
    "rk3": "Not graded (the grade is the order): this table is the Shu-Osher SSP-RK3 tableau (A21 = 1, A31 = A32 = "
           "1/4, b = (1/6, 1/6, 2/3), c = (0, 1, 1/2)).",
}


def VALUED_SITES_TEXT(va: dict) -> str:  # noqa: N802 - a text builder used like a constant
    s = va["summary"]
    sites = "; ".join(f"{k}: {v['count']} (branches {v['branches']})" for k, v in s["per_site"].items())
    return (f"comparisons kind a {s['counts']['a']}, kind b {s['counts']['b']} ({sites}); every kind b with both arms "
            f"identical: {s['all_b_arms_identical']}; structural-zero divisions {len(s['divisions'])}")


def _flat(x) -> list[str]:
    return [y for z in x for y in _flat(z)] if isinstance(x, list) else [x]


def radius_note(method: str, a: dict, order: int) -> str:
    """The radius clause of a graded row, read from the valued run's analyse record (radius strings: '0' exact,
    a rational bound gamma_n S otherwise, recognise._radius). rk3's b is divided by the double 3.0 at
    generic_domain.py:2415: 3.0 enters exact (forms.float_meta, dyadic), and the quotient form / 3.0 is counted as one
    rounding because a double took part and the exact quotient is not a double (forms.meta_div, forms.py:136)."""
    rad = a["radius"]
    y_exact = all(r["kind"] == "EXACT" for r in a["y_rule"])
    nz = {k: [Fraction(v) for v in _flat(rad[k]) if v != "0"] for k in ("A", "b", "c")}
    if y_exact and not any(nz.values()):
        return f"the {method} table is exact (all radii 0: A, b, c and the y-coefficients)"
    if y_exact and nz["b"] and not nz["A"] and not nz["c"] and method == "rk3":
        mx = max(nz["b"])
        return (f"b carries a radius of at most {mx} (about {float(mx):.3g}) from the double constant 3.0 at "
                f"generic_domain.py:2415 (the exact-type run counts one rounding for the division of a form by a "
                f"double whose exact quotient is not a double, physverify/stepmap/forms.py:136; A, c and "
                f"y-coefficients exact); the order-{order} certificate is not affected by that radius: rk_round2's "
                f"VERIFIED is the exact pass at the computed values b = ({', '.join(a['b'])}), and the radius only "
                f"bounds how far the doubles run's b may be from them (no box check was needed or made)")
    return (f"radii A {rad['A']}, b {rad['b']}, c {rad['c']}; y-coefficients all EXACT: {y_exact} (no qualifier "
            "written for this case)")


def grades(doc: dict) -> list[dict]:
    import domains_r7 as DOM
    us = update_status(doc)
    rows = []
    for c in DOM.CLAIMS:
        method = "rk2" if c["function"].endswith("rk2_step") else "rk3"
        m = doc["methods"][method]
        num_key = c["claim"].rsplit("#", 1)[1]
        reasons, grade, table, rnote = [], None, None, None
        if not (m["replay"]["per_event_equal"] and m["replay"]["final_equal"]):
            grade = "NO GRADE (STOP: replay not bit for bit, first stage that differs: " \
                    f"{m['replay']['first_stage_that_differs']})"
        elif us["void"]:
            grade = "NO GRADE (`_update` void under item 1 (i))"
        else:
            fo = m["exact"]["forms"]
            va = m["exact"].get("valued")
            v = fo["analyse"].get("verdict")
            rt = fo.get("raise_in_transcription") or {}
            where = (f"transcription {rt.get('transcription')} line {rt.get('line')} `{rt.get('statement')}` "
                     f"({rt.get('mirrors')})") if rt else "no transcription frame"
            first = next((p for p in fo["pairs"] if p["status"] != "ok"), None)
            op = (first.get("raise") or {}).get("op") if first else None
            cls = (first.get("raise") or {}).get("class") if first else None
            prof = (va or {}).get("analyse", {}).get("rk_round2") or {}
            if va and va["gradable"] and prof.get("orders"):
                lab = prof["orders"][str(c["order"])]
                table = {k: va["analyse"].get(k) for k in ("A", "b", "c")}
                rnote = radius_note(method, va["analyse"], c["order"])
                holds = lab["autonomous"] in CERTIFIED and lab["nonautonomous"] in CERTIFIED
                nb = va["summary"]["counts"]["b"]
                what = (f"rk_round2 certifies order {c['order']} on this table, autonomous and non-autonomous"
                        if holds else f"rk_round2 at order {c['order']}: autonomous {lab['autonomous']}, "
                        f"non-autonomous {lab['nonautonomous']}")
                grade = (f"COMPUTED-TRANSCRIBED: claimed order {c['order']} "
                         f"{'HOLDS' if holds else 'NOT CERTIFIED'} on the transcribed step ({what}; exact "
                         f"non-autonomous order {prof.get('nonautonomous_exact_order')}; table kind "
                         f"{va['analyse'].get('table_kind')}; reported on its own line, not ranked with the other "
                         "grades, compiled-grades entry item 1); "
                         f"the coefficient table does not depend on the path (both arms identical at all {nb} "
                         "value-decided comparisons, branch-rule entry item 3)")
                reasons.append(f"Step 4 (branch-rule entry): valued-form run of the shipped orchestration with the "
                               f"instrumented transcriptions at the reused probe's three (t, h) pairs, values from "
                               f"PHASE_A_R7's y0, lam, mu: {va['analyse']['verdict']}, table A = {table['A']}, b = "
                               f"{table['b']}, c = {table['c']}; {VALUED_SITES_TEXT(va)}; lockstep "
                               f"{va['summary']['lockstep']['ok']} ({va['summary']['lockstep']['forms_checked']} "
                               f"forms). {SCHEME_NOTE.get(method, '')}")
                reasons.append(f"Phase B, before the branch-rule entry: the reused probe on plain LinearForms stopped "
                               f"with {v} '{cls}', op '{op}', at {where} (kept below).")
            elif va:
                grade = (f"NO GRADE (step 4: {va['gradable_why']}; branch-rule entry item 3 or the reused probe; no "
                         "coefficient table graded)")
                reasons.append(f"Step 4 valued-form run: {VALUED_SITES_TEXT(va)}.")
            else:
                grade = ("NO GRADE (COMPUTED-TRANSCRIBED not reached: the exact-type run on the reused probe stopped "
                         f"with {v} '{cls}', op '{op}', at {where}; no coefficient table)")
                reasons.append("The reused round 5 probe (physverify.stepmap, unchanged) represents the state by "
                               "LinearForms; `_update`'s `x == 0` test (quantity_openmp.c:631), kept in the "
                               "transcription because dropping it is not faithful, is a comparison of a state value, "
                               "which the probe stops on as a data-dependent branch. Its else arm `s / x` would also "
                               "be a division by a form (nonlinear for the probe). No rule in PREREG_R7.md says how to "
                               "decide that branch on exact types; we did not add one after the fact.")
        fr = (m.get("exact") or {}).get("fraction")
        if fr:
            reasons.append(f"Fraction run at the probed inputs ({method}): {fr['error'] or 'ran through'}; "
                           f"631/638 decisions equal the doubles run's: {fr['branches_equal_doubles']}; element types "
                           f"after the step: {', '.join(fr['element_types'])}.")
        reasons.append(us["why"] + ".")
        rows.append({"claim": c["claim"], "key": num_key, "method": method, "scheme": c["scheme"],
                     "order": c["order"], "grade": grade, "table": table, "radius_note": rnote, "trusted_step": _trusted(method),
                     "not_reached_de": NOT_REACHED_DE if c.get("ruling") else None,
                     "graded_statement": c.get("graded_statement"), "reasons": reasons})
    return rows


# ---------------------------------------------------------------- render


EQUIV_CLAUSE = ("EQUIVALENT-AT-INTERFACE: `_update` mutant err = -1 -> -2 (quantity_openmp.c:639), relative to "
                "quantity_openmp_ext.update only (see below)")


def row_line(r: dict) -> str:
    s = f"- **{r['claim']}** ({r['method']}, claimed {r['scheme']}, order {r['order']}): {r['grade']}"
    if r.get("table"):
        t = r["table"]
        s += f"; table A = {t['A']}, b = {t['b']}, c = {t['c']}"
    if r.get("radius_note"):
        s += f"; {r['radius_note']}"
    if r["not_reached_de"]:
        s += f"; graded statement: {r['graded_statement']}; {r['not_reached_de']}"
    s += f"; trusted step: {r['trusted_step']}; {LIMIT}; {EQUIV_CLAUSE}."
    return s


def equivalence_line(doc: dict) -> str:
    eq = doc["equivalence"]
    ev = "; ".join(
        f"{r['set']}: original {_exc(r['original'])}, mutant {_exc(r['mutant'])}, arrays "
        + ("identical" if r["mutant"]["sha256"] == r["original"]["sha256"] else "DIFFERENT")
        + f" (centroid_values {r['original']['sha256']['centroid_values'][:12]}...)" for r in eq["rows"])
    status = "EQUIVALENT-AT-INTERFACE" if eq["identical_on_all_sets"] else "NOT equivalent (plain survivor)"
    return (f"EQUIVALENT-AT-INTERFACE mutants: `{eq['mutant']['helper']}` {eq['mutant']['kind']} "
            f"`{eq['mutant']['change']}` ({eq['mutant']['c_line']}): {status}, relative to the entry point "
            f"quantity_openmp_ext.update only. Evidence by execution through {eq['entry_wrapper']} on all "
            f"{len(eq['rows'])} helper input sets (638 true arm on {', '.join(eq['sets_with_638_true_arm'])}): {ev}. "
            f"The wrapper equals the shipped entry (exception and array bits) on every set: "
            f"{eq['wrapper_equals_shipped_entry_on_all_sets']}.")


def _where(rt) -> str:
    if not rt:
        return "no transcription frame"
    return f"transcription `{rt['transcription']}` line {rt['line']} `{rt['statement']}` ({rt['mirrors']})"


RULING_NEEDED = [
    "No coefficient table was computed, so no grade: the reused probe cannot decide `_update`'s `x == 0` (631) on a "
    "LinearForm state, and its else arm `semi_implicit_update[k] / x` divides by a form. Any way past this is a new "
    "rule and needs a dated PREREG_R7.md entry before any run; we did not compute a table under any of them.",
    "Candidate (a): a form that also carries its exact value at the probed inputs (the Fraction run above, in "
    "lockstep), every comparison decided by that value and logged, and `0 / x` with a nonzero value read as exactly 0; "
    "the table would then hold for the branch path taken at the probed inputs (the Fraction run shows it is the "
    "doubles run's path). It does not touch the DE1/DE2 reason (PREREG_R7.md:69): `x*c/c` multiplies two state values.",
    "Candidate (b): on the generic path `semi_implicit_update` is exactly 0 on entry (2026-12-09 `_update` entry item "
    "1), so both arms of 631 store 0 and 641 divides by exactly 1; a transcription variant without them would run, but "
    "phase A kept them because dropping them is not faithful (README, item 2), so this needs a ruling too.",
]


def _exc(x):
    e = x["exception"]
    return "no exception" if e is None else f"{e['type']}('{e['message']}')"


def step4_md(doc: dict) -> list[str]:
    """The step 4 section: controls, the valued-form runs, the comparison log (every value-decided comparison)."""
    co = doc["controls"]
    L = ["## Step 4: branch rules on valued forms (branch-rule entry, PREREG_R7.md)", "",
         "Machinery: `valued_forms_r7.py` (sha256 `" + doc["valued_forms_sha256"][:16] + "...`): valued forms (item 1), "
         "comparisons routed by an AST rewrite of each transcription's text (item 2: kind a constant-form, decided "
         "from the form; kind b value-decided, by the exact value), both arms computed and compared at every kind b "
         "(item 3), structural-zero division (item 4). physverify/stepmap and the transcriptions are unchanged; the "
         "table and order are read by the reused `recognise.collect` + `analyse` + `attach_verdicts`.", "",
         "### Negative controls (item 5; CONTROLS_R7.md, run and committed before any claim run)", "",
         f"Controls behave as stated, made with the same valued_forms_r7.py: **{co['ok']}** (CONTROLS_R7.json sha256 "
         f"`{co['controls_json_sha256'][:16]}...`).", ""]
    for v in co["verdicts"]:
        runs = [r for r in co["runs"] if r["toy"] == v["toy"]]
        txt = "; ".join(f"rules {'on' if all(r['rules'].values()) else 'with ' + ', '.join(k for k, x in r['rules'].items() if not x) + ' off'}: "
                        f"{r['outcome']} ({r['why']}), table {r['table']}"
                        + (f", {len(r['silent_zero_divisions'])} silent zeros" if r["silent_zero_divisions"] else "")
                        for r in runs)
        if v.get("control"):
            L.append(f"- control {v['control']} {v['toy']}: expected {v['expect']}; {txt}. Behaves with rules on: "
                     f"**{v['behaves_with_rules_on']}**; fails with its rule off: **{v['fails_with_rule_off']}**.")
        else:
            L.append(f"- positive toy {v['toy']}: expected {v['expect']}; {txt}. Behaves: **{v['behaves']}**.")
    L.append("")
    for method, m in doc["methods"].items():
        va = (m.get("exact") or {}).get("valued")
        if not va:
            continue
        a, s, pa = va["analyse"], va["summary"], va["phase_a_point"]
        L += [f"### {method}: valued-form run", "",
              f"- Rules: {s['rules']}. Pairs (reused probe): " + "; ".join(
                  f"t={p['t']} h={p['h']} {p['status']}, {p['f_calls']} f calls" for p in va["pairs"]) + ".",
              f"- Reused probe: **{a.get('verdict')}**, table kind {a.get('table_kind')}; A = {a.get('A')}, b = "
              f"{a.get('b')}, c = {a.get('c')} (c note: {a.get('c_note')}); radius A {a['radius']['A']}, b "
              f"{a['radius']['b']}, c {a['radius']['c']}; y-coefficients {a.get('gamma')} / output "
              f"{a.get('gamma_out')}, all EXACT: {all(r['kind'] == 'EXACT' for r in a['y_rule'])}.",
              "- rk_round2: " + "; ".join(f"order {p}: autonomous {o['autonomous']}, non-autonomous "
                                          f"{o['nonautonomous']}" for p, o in a["rk_round2"]["orders"].items())
              + f"; exact non-autonomous order {a['rk_round2'].get('nonautonomous_exact_order')}; stage times "
              f"{a['rk_round2'].get('stage_times')}." if a.get("rk_round2") else "- rk_round2: not run.",
              f"- Gradable (item 3 and lockstep): **{va['gradable']}** ({va['gradable_why']}).",
              f"- Comparison log (three pairs): {VALUED_SITES_TEXT(va)}. Lockstep: {s['lockstep']['ok']} "
              f"({s['lockstep']['forms_checked']} forms re-evaluated from their coefficients).",
              f"- At PHASE_A_R7's own point (t = {pa['t']}, h = {pa['h']}): {pa['status']}; comparisons kind a "
              f"{pa['summary']['counts']['a']}, kind b {pa['summary']['counts']['b']}, every kind b with both arms "
              f"identical: {pa['summary']['all_b_arms_identical']}; carried values of the stepped state equal the "
              f"Fraction run's: **{pa['y1_values_equal_fraction_run']}**; per `_update` call the 631 branch taken "
              f"(by value) and the 638 arm equal the doubles run's: **{pa['branches_equal_doubles']}** "
              f"({pa['update_calls']}).", "",
              "Every value-decided comparison (kind b) at the three pairs, with both arms:", "",
              "| pair | `_update` call | element | site | operands | branch (by value) | true arm | false arm | "
              "identical |", "|---|---|---|---|---|---|---|---|---|"]
        for r in va["b_rows"]:
            L.append(f"| {r['pair']} | {r['update_call']} | {r['element']} | {r['site']} | `{r['operands'][0]} "
                     f"{r['op']} {r['operands'][1]}` | {r['branch']} | {r['arm_true']} | {r['arm_false']} | "
                     f"{r['arms_identical']} |")
        L.append("")
    return L


def render_md(doc: dict) -> str:
    anc = doc.get("ancestry_at_generation", {})
    cm = doc["commits"]
    L = ["# REPORT_ANUGA_CT_R7: anuga COMPUTED-TRANSCRIBED, phase B and step 4 (anuga_core #3, #4, #11, #12)", "",
         "Generated by `phase_b_r7.py run`; `phase_b_r7.py --check` re-renders it and re-checks the ancestry. "
         "PREREG_R7.md: compiled-grades entry item 1 (i)-(v) and item 3; 2026-12-09 `_update` entry items 1-4; "
         "2026-12-09 rulings entry items 1-3; 2026-12-09 branch-rule entry items 1-6. Upstream record id "
         "(anuga_core) `" + doc["record_commit"] + "`.", "",
         "## Commits", "",
         f"- Phase A inputs and coverage: \"{cm['phase_a_subject']}\"; ancestor of the run commit: "
         f"**{anc.get('phase_a')}**.",
         f"- Rulings entry (phase B step 0): \"{cm['step0_subject']}\"; ancestor of the run commit: "
         f"**{anc.get('step0')}**.",
         f"- Branch-rule entry (step 4 step 0): \"{cm['step0_branch_subject']}\"; ancestor of the run commit: "
         f"**{anc.get('step0_branch')}**.",
         f"- Negative controls (branch-rule entry item 5), committed and run before any claim run: "
         f"\"{cm['controls_subject']}\"; ancestor of the run commit: **{anc.get('controls')}**.",
         f"- The runs in this report (the phase B pieces re-run, and step 4) were made from the commit "
         f"\"{cm['run_from_subject']}\" (clean work tree checked by the generator). The first phase B report (no "
         f"grade) was made from \"{cm['phase_b_first_run_subject']}\". The checks are `git merge-base "
         "--is-ancestor`, commits found by subject.", "",
         "## Grades (one row per claim)", ""]
    L += [row_line(r) for r in doc["grades"]]
    L += ["", "Reasons:", ""]
    for r in doc["grades"]:
        L += [f"- {r['claim']}: " + " ".join(r["reasons"])]
    L += ["", "## Equivalence at the entry point (rulings entry item 2)", "", equivalence_line(doc), "",
          "Item 2 (b), killed faults on `_update`'s state arithmetic (PHASE_A_R7.json, mutation._update.mutants):", ""]
    for kind, hits in doc["cited_kills_2b"].items():
        L.append(f"- {kind}: " + ("; ".join(f"row {h['row']} `{h['change']}` KILLED ({h['why']})" for h in hits)
                                  or "NONE (voids `_update`)"))
    us = update_status(doc)
    L += ["", f"`_update` under item 1 (i): {'VOID' if us['void'] else 'not void'} ({us['why']}).", "",
          LINE_638.format(sets=", ".join(doc["helper_638_sets"])), "",
          "## Shadow trace and replay (items 1 (iv), 1 (v))", ""]
    for method, m in doc["methods"].items():
        sh, rp = m["shadow"], m["replay"]
        L += [f"### {method}", "",
              f"Shadow run at the phase A probed inputs (unchanged: {doc['probe']['phase_a_probe_unchanged']}); "
              f"stepped state sha256 equal to phase A's: {sh['y1_sha256'] == sh['y1_sha256_phase_a']}. "
              f"{sh['events']} events; wrapped compiled modules: {len(sh['wrapped_ext_modules'])}.", "",
              "Writer list (every write to a tracked array, in order):", "",
              "| event | writer | quantity | arrays | state | Python location | C location | step line |",
              "|---|---|---|---|---|---|---|---|"]
        for w in sh["writers"]:
            L.append(f"| {w['event']} | `{w['writer']}` | {w['quantity'] or '-'} | {', '.join(w['arrays'])} | "
                     f"{'yes' if w['state'] else 'no'} | {w['python_location'] or '-'} | {w['c_location'] or '-'} | "
                     f"{w['step_line'] or '-'} |")
        L += ["", "No write to the state outside the phase A helper list (`update`, `backup_centroid_values`, "
              "`saxpy_centroid_values`, generic_domain.py:2415). `_update`'s write of semi_implicit_update keeps its "
              "bytes (0.0 -> 0.0), so the tracer does not list it; the replay applies it.", "",
              "Replay on doubles with the transcriptions, per stage:", "",
              "| stage | step line | events | writers | bit for bit after the stage | all events so far |",
              "|---|---|---|---|---|---|"]
        for s in rp["stages"]:
            L.append(f"| {s['stage']} | {s['step_line']} | {', '.join(map(str, s['events']))} | "
                     f"{', '.join(s['writers'])} | {s['bit_for_bit_after_stage']} | "
                     f"{s['bit_for_bit_all_events_so_far']} |")
        L += ["", f"Every replayed event equal: **{rp['per_event_equal']}** ({rp['events_replayed']} events); final "
              f"state after evolve equal: **{rp['final_equal']}** ({LIMIT}).", ""]
        ex = m.get("exact")
        if ex:
            fr, fo = ex["fraction"], ex["forms"]
            L += [f"Exact types, {method}:", "",
                  f"- Fraction run (forms.ExactNum state at the probed inputs; the numpy `/ c` of "
                  f"generic_domain.py:2415 ran on exact types, numpy object-dtype elementwise): "
                  f"{fr['error'] or 'ran through'}; element types {', '.join(fr['element_types'])}; per `_update` "
                  f"call, the 631 `x == 0` entries and the 638 arm equal the doubles run's: "
                  f"**{fr['branches_equal_doubles']}** ({fr['update_calls']}). Exact stepped state equal to the "
                  "doubles one, per element: " + "; ".join(f"{n} {v}" for n, v in fr["y1_exact_equals_doubles"].items())
                  + ".",
                  f"- Reused probe (recognise.collect + analyse, LinearForm state): verdict "
                  f"**{fo['analyse'].get('verdict')}** ({fo['analyse'].get('class')}); pairs: "
                  + "; ".join(f"t={p['t']} h={p['h']} {p['status']}"
                              + (f" ({p['raise']['class']}: {p['raise']['op']})" if p.get("raise") else "")
                              + f", {p['f_calls']} f calls" for p in fo["pairs"])
                  + "; stop inside " + _where(fo["raise_in_transcription"]) + "; anuga call path: "
                  + " <- ".join(fo.get("raise_call_path") or []) + ".", ""]
    L += step4_md(doc)
    if any(r["grade"].startswith("NO GRADE (COMPUTED-TRANSCRIBED not reached") for r in doc["grades"]):
        L += ["## What a grade needs now", ""] + [f"- {x}" for x in RULING_NEEDED] + [""]
    L += ["## Limits and notes", "", f"- {LIMIT} (on every COMPUTED-TRANSCRIBED line above).", f"- {FMA_LINE}",
          f"- {ERRATUM}",
          "- The bitwise agreement and the replay are inductive checks at the probed inputs, not a proof of the "
          "transcription (compiled-grades entry item 1).",
          "- The reused probe reports a null raise site here: in this venv its skip list contains the venv's "
          "lib/python3.12/ (sysconfig platstdlib), which holds site-packages/anuga; the stop is located above from "
          "the traceback instead.", "",
          "## Wall times (seconds, this VM)", "", ", ".join(f"{k} {v}" for k, v in doc["wall_seconds"].items()), ""]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- check


ANCESTORS = ("phase_a", "step0", "step0_branch", "controls")
ANCESTOR_FIELD = {"phase_a": "phase_a_subject", "step0": "step0_subject", "step0_branch": "step0_branch_subject",
                  "controls": "controls_subject"}


def ancestry(doc: dict) -> dict:
    """{'phase_a', 'step0'}: True / False from `git merge-base --is-ancestor X RUN`, or 'not found'."""
    try:
        log = git("log", "--format=%H%x09%s").splitlines()
    except Exception:  # noqa: BLE001
        return {k: "not found" for k in ANCESTORS + ("run_from",)}
    by = {}
    for ln in log:
        h, s = ln.split("\t", 1)
        by.setdefault(s, []).append(h)

    def one(s):
        v = by.get(s, [])
        return v[0] if len(v) == 1 else None
    run = one(doc["commits"]["run_from_subject"])
    out = {"run_from": "found" if run else "not found"}
    for k in ANCESTORS:
        h = one(doc["commits"][ANCESTOR_FIELD[k]])
        if not (h and run):
            out[k] = "not found"
            continue
        r = subprocess.run(["git", "-C", ROOT, "merge-base", "--is-ancestor", h, run])
        out[k] = r.returncode == 0
    return out


def consistency(doc: dict) -> list[str]:
    errs = []
    with open(P.OUT_JSON) as fh:
        phase_a = json.load(fh)
    if doc["cited_kills_2b"] != cited_kills(phase_a):
        errs.append("cited kills differ from PHASE_A_R7.json")
    sv = [r for r in phase_a["mutation"]["_update"]["mutants"] if r["result"] == "SURVIVED"]
    if [(r["kind"], r["change"]) for r in sv] != [SURVIVOR[1:]]:
        errs.append("PHASE_A_R7.json's `_update` survivors differ from SURVIVOR")
    if doc["probe"]["inputs"] != json.loads(json.dumps(P.PROBE)) or not doc["probe"]["phase_a_probe_unchanged"]:
        errs.append("probed inputs differ from phase A")
    with open(os.path.join(HERE, "transcriptions_r7.py"), "rb") as fh:
        if doc["transcriptions_sha256"] != sha256_bytes(fh.read()):
            errs.append("transcriptions_r7.py changed since the run")
    if doc["grades"] != json.loads(json.dumps(grades(doc))):
        errs.append("grades differ from grades(doc)")
    for r in doc["grades"]:
        if r["claim"].endswith(("#3", "#4")) and NOT_REACHED_DE not in row_line(r):
            errs.append(f"{r['claim']}: the NOT REACHED clause is not on the grade line")
        if "COMPUTED-TRANSCRIBED" in r["grade"] and LIMIT not in row_line(r):
            errs.append(f"{r['claim']}: limit missing")
        if r["grade"].startswith("COMPUTED-TRANSCRIBED") and not r.get("radius_note"):
            errs.append(f"{r['claim']}: radius clause missing")
    if not doc["controls"]["ok"]:
        errs.append("the negative controls did not behave, yet the report exists")
    with open(os.path.join(HERE, "valued_forms_r7.py"), "rb") as fh:
        if doc["valued_forms_sha256"] != sha256_bytes(fh.read()):
            errs.append("valued_forms_r7.py changed since the run")
    for r in doc["grades"]:
        if EQUIV_CLAUSE not in row_line(r):
            errs.append(f"{r['claim']}: EQUIVALENT-AT-INTERFACE clause missing")
        va = doc["methods"][r["method"]]["exact"]["valued"]
        if "does not depend on the path" in r["grade"] and not (va["summary"]["all_b_arms_identical"]
                                                                and va["summary"]["rules"]["arm_rule"]):
            errs.append(f"{r['claim']}: 'does not depend on the path' without item 3 holding everywhere")
    for method, m in doc["methods"].items():
        if m["shadow"]["y1_sha256"] != m["shadow"]["y1_sha256_phase_a"]:
            errs.append(f"{method}: the shadow run's stepped state differs from phase A's")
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
    if a.no_git:
        print("--no-git: ancestry not re-checked")
    else:
        anc = ancestry(doc)
        rec = doc.get("ancestry_at_generation", {})
        for k in ANCESTORS:
            if anc[k] is not True:
                print(f"FAIL: {k} commit is not an ancestor of the run commit ({anc[k]})")
                ok = False
            if rec.get(k) is not True:
                print(f"FAIL: the recorded ancestry for {k} is {rec.get(k)}")
                ok = False
    if a.venv_python and a.scratch:
        outp = os.path.join(a.scratch, "fresh_report.json")
        subprocess.run([a.venv_python, "-I", ME, "run", "--scratch", a.scratch, "--out-json", outp, "--no-md",
                        "--allow-run-from-any"], check=True)
        with open(outp) as fh:
            fresh = json.load(fh)
        strip = ("wall_seconds", "commits", "ancestry_at_generation", "builder_sha256")
        if dumps({k: v for k, v in fresh.items() if k not in strip}) != dumps({k: v for k, v in doc.items()
                                                                               if k not in strip}):
            print("FAIL: a fresh run differs from the committed JSON")
            ok = False
        else:
            print("fresh run equals the committed JSON (wall times, commit subjects and builder hash excepted)")
    print("OK" if ok else "CHECK FAILED")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["run", "_shadow", "_exact"])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument("--scratch")
    ap.add_argument("--venv-python")
    ap.add_argument("--method", choices=["rk2", "rk3"])
    ap.add_argument("--kind", choices=["fraction", "forms", "valued"])
    ap.add_argument("--out")
    ap.add_argument("--out-json", default=OUT_JSON)
    ap.add_argument("--no-md", action="store_true")
    ap.add_argument("--allow-run-from-any", action="store_true", help="for --check's fresh run only")
    ap.add_argument("--dev", action="store_true", help="development run into the scratch dir only")
    a = ap.parse_args(argv)
    if a.check:
        return check(a)
    if a.cmd == "_shadow":
        return shadow_main(a)
    if a.cmd == "_exact":
        return exact_main(a)
    if a.cmd == "run":
        os.makedirs(a.scratch, exist_ok=True)
        global RUN_FROM_PREFIX
        if a.allow_run_from_any:
            RUN_FROM_PREFIX = ""
        if a.dev:  # development only: never writes the committed report
            a.no_md, a.out_json = True, os.path.join(a.scratch, "dev_report.json")
        doc = run(a.scratch, dev=a.dev)
        doc["ancestry_at_generation"] = ancestry(doc)
        with open(a.out_json, "w") as fh:
            fh.write(dumps(doc))
        if not a.no_md:
            with open(OUT_MD, "w") as fh:
                fh.write(render_md(json.loads(dumps(doc))))
        for r in doc["grades"]:
            print(r["claim"], "|", r["grade"])
        print("wall", doc["wall_seconds"]["total"], "s")
        return 0
    ap.error("give run or --check")
    return 2


if __name__ == "__main__":
    sys.exit(main())
