"""Entry items 1(ii) and 1(v), tracing part: which compiled helpers the shipped generic RK2/RK3 step calls, and which
lines write the state. Runs ONE doubles step in the anuga 4.2.0 wheel venv; prints a JSON trace on stdout.

Run with the anuga venv's interpreter (not this repository's), e.g.
  uv run -q --no-project --python <venv>/bin/python python -I trace_step.py --method rk2 --order 2 --out trace.json

This is call tracing only. It records what the shipped code calls and writes; it computes no coefficient, order or
grade, and the values used (a 2-triangle mesh, the demo state and dt below) are a demonstration, not probed inputs.

How a write is attributed (so that no write to the tracked arrays can go unlisted):
- every callable in every loaded `anuga.*_ext` module is wrapped (module attribute and every `from ... import` binding
  in an anuga module) by a logger that hashes the tracked arrays before and after the call; a change during a wrapped
  call is attributed to that compiled function;
- `sys.settrace` follows every Python frame; at each line/return event in an anuga file or this file, the tracked
  arrays are hashed again; a change since the previous event that no wrapped call explains is attributed to the
  previously executed line (anything untraced it called, e.g. numpy, counts as that line).
Tracked arrays, per conserved quantity: centroid_values (the state), centroid_backup_values, explicit_update,
semi_implicit_update, vertex_values, edge_values, boundary_values. An attribute rebinding (a new array object) also
counts as a change.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import sys

import numpy as num

import anuga
from anuga.abstract_2d_finite_volumes.generic_boundary_conditions import Dirichlet_boundary
from anuga.abstract_2d_finite_volumes.generic_domain import Generic_Domain
from anuga.abstract_2d_finite_volumes.mesh_factory import rectangular

ANUGA_DIR = os.path.dirname(os.path.abspath(anuga.__file__))
ME = os.path.abspath(__file__)
TRACKED = ["centroid_values", "centroid_backup_values", "explicit_update", "semi_implicit_update", "vertex_values",
           "edge_values", "boundary_values"]

# Demonstration values only (dyadic so the doubles are easy to read); NOT the probed inputs.
DEMO_LAMBDA = -0.5
DEMO_DT = 0.125
DEMO_STATE = {"u": [0.5, 0.25], "v": [1.0, -0.75]}


class TraceDomain(Generic_Domain):
    """Generic_Domain with the right-hand side y' = DEMO_LAMBDA * y written into explicit_update (the extension
    point Advection_Domain uses), and the hook update_timestep needs. Nothing of the package is redefined."""

    def compute_fluxes(self):
        for name in self.conserved_quantities:
            Q = self.quantities[name]
            Q.explicit_update[:] = DEMO_LAMBDA * Q.centroid_values
        self.flux_timestep = DEMO_DT

    def apply_protection_against_isolated_degenerate_timesteps(self):
        # Generic_Domain.update_timestep calls this but only the subclasses define it; here it does nothing.
        return


OUR_HOOKS = {"compute_fluxes", "apply_protection_against_isolated_degenerate_timesteps"}


def rel(path: str) -> str:
    p = os.path.abspath(path)
    if p.startswith(ANUGA_DIR + os.sep):
        return "anuga/" + os.path.relpath(p, ANUGA_DIR).replace(os.sep, "/")
    if p == ME:
        return "<trace_step.py>"
    return "<other>"


class Tracer:
    def __init__(self, domain):
        self.domain = domain
        self.events: list[dict] = []
        self.in_digest = False
        self.last = self.digest()
        self.prev_site: str | None = None
        self.depth_ext = 0
        self.active = False

    def digest(self) -> dict:
        self.in_digest = True
        try:
            return self._digest()
        finally:
            self.in_digest = False

    def _digest(self) -> dict:
        out = {}
        for name in self.domain.conserved_quantities:
            Q = self.domain.quantities[name]
            for a in TRACKED:
                arr = getattr(Q, a, None)
                key = f"{name}.{a}"
                if arr is None:
                    out[key] = None
                else:
                    out[key] = (id(arr), hashlib.sha256(num.ascontiguousarray(arr).tobytes()).hexdigest()[:16])
        return out

    def changed(self, new: dict) -> list[str]:
        return sorted(k for k in new if new[k] != self.last.get(k))

    # --- compiled calls
    def wrap(self, mod, fname, fn):
        tracer = self

        def wrapped(*args, **kw):
            if not tracer.active or tracer.depth_ext:
                return fn(*args, **kw)
            # depth_ext > 0 for the whole wrapper: frames started here (property getters read by digest(), or
            # by the compiled function itself) are not traced; their writes count for this compiled call.
            tracer.depth_ext += 1
            before = tracer.digest()
            unexplained = tracer.changed(before)
            if unexplained:
                tracer.record_python_write(unexplained, before)
            try:
                return fn(*args, **kw)
            finally:
                after = tracer.digest()
                tracer.depth_ext -= 1
                ch = sorted(k for k in after if after[k] != before[k])
                q = next((a for a in args if hasattr(a, "centroid_values")), None)
                qname = next((n for n, Q in tracer.domain.quantities.items() if Q is q), None)
                scal = [a for a in args if isinstance(a, float)]
                tracer.events.append({"kind": "compiled", "module": mod, "function": fname, "quantity": qname,
                                      "float_args": scal, "called_from": tracer.prev_site, "writes": ch})
                tracer.last = after

        wrapped.__wrapped__ = fn
        return wrapped

    def record_python_write(self, keys: list[str], now: dict):
        self.events.append({"kind": "python", "site": self.prev_site, "writes": keys})
        self.last = now

    # --- python lines
    def global_trace(self, frame, event, arg):
        if self.depth_ext or self.in_digest:
            return None
        r = rel(frame.f_code.co_filename)
        if r == "<other>":
            return None
        if r == "<trace_step.py>" and frame.f_code.co_name not in OUR_HOOKS:
            return None  # the tracer's own code (wrappers, digests) is not traced
        return self.local_trace

    def local_trace(self, frame, event, arg):
        if not self.active:
            return self.local_trace
        if event in ("line", "return") and not self.depth_ext:
            now = self.digest()
            ch = self.changed(now)
            if ch:
                self.record_python_write(ch, now)
        if event == "line":
            self.prev_site = f"{rel(frame.f_code.co_filename)}:{frame.f_lineno} ({frame.f_code.co_name})"
        return self.local_trace


def install_wrappers(tracer) -> list[str]:
    exts = {n: m for n, m in list(sys.modules.items()) if n.startswith("anuga.") and n.endswith("_ext") and m}
    origmap = {}
    for mname, m in exts.items():
        for an in dir(m):
            fn = getattr(m, an)
            if an.startswith("__") or not callable(fn) or isinstance(fn, type):
                continue
            if getattr(fn, "__module__", mname) not in (mname, None) and not mname.endswith(str(fn.__module__)):
                continue
            w = tracer.wrap(mname, an, fn)
            origmap[id(fn)] = w
            setattr(m, an, w)
    for mname, m in list(sys.modules.items()):
        if not mname.startswith("anuga") or m is None or mname in exts:
            continue
        for an, v in list(vars(m).items()):
            if id(v) in origmap:
                setattr(m, an, origmap[id(v)])
    return sorted(exts)


def shipped_symbols() -> dict:
    """Whether the shipped extension exports the C helpers (callable by ctypes) or only the Python wrappers."""
    from anuga.abstract_2d_finite_volumes import quantity_openmp_ext as ext
    lib = ctypes.CDLL(ext.__file__)
    out = {}
    for s in ["_update", "_saxpy_centroid_values", "_backup_centroid_values", "_compute_gradients",
              "_extrapolate_from_gradient"]:
        try:
            getattr(lib, s)
            out[s] = True
        except AttributeError:
            out[s] = False
    return {"so": rel(ext.__file__), "exported": out}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--method", choices=["rk2", "rk3"], required=True)
    ap.add_argument("--order", type=int, choices=[1, 2], required=True)
    ap.add_argument("--out", required=True, help="JSON trace file to write")
    a = ap.parse_args(argv)

    points, vertices, boundary = rectangular(1, 1)
    domain = TraceDomain(source=points, triangles=vertices, boundary=boundary,
                         conserved_quantities=list(DEMO_STATE), other_quantities=[])
    domain.set_default_order(a.order)
    domain.set_timestepping_method(a.method)
    domain.set_fixed_flux_timestep(DEMO_DT)
    domain.set_boundary({tag: Dirichlet_boundary([0.0] * len(DEMO_STATE)) for tag in domain.get_boundary_tags()})
    for name, vals in DEMO_STATE.items():
        domain.quantities[name].centroid_values[:] = vals

    tracer = Tracer(domain)
    exts = install_wrappers(tracer)
    y0 = {n: domain.quantities[n].centroid_values.tolist() for n in DEMO_STATE}
    sys.settrace(tracer.global_trace)
    tracer.active = True
    try:
        for _t in domain.evolve(yieldstep=DEMO_DT, finaltime=DEMO_DT):
            tracer.events.append({"kind": "yield", "time": float(_t)})
    finally:
        tracer.active = False
        sys.settrace(None)
    y1 = {n: domain.quantities[n].centroid_values.tolist() for n in DEMO_STATE}
    doc = {"method": a.method, "order": a.order, "python": sys.version.split()[0], "anuga": anuga.__version__,
           "numpy": num.__version__, "anuga_multiprocessor_mode": getattr(domain, "multiprocessor_mode", None),
           "number_of_triangles": len(domain), "conserved_quantities": list(DEMO_STATE),
           # y1 is recorded only as a hash: its values would carry outcome information (the step's response at
           # one input), which this groundwork deliberately does not keep.
           "demo": {"lambda": DEMO_LAMBDA, "dt": DEMO_DT, "y0": y0,
                    "y1_sha256": hashlib.sha256(json.dumps(
                        {n: [float(x).hex() for x in v] for n, v in y1.items()}, sort_keys=True).encode()).hexdigest()},
           "wrapped_ext_modules": exts, "shipped_symbols": shipped_symbols(), "events": tracer.events}
    with open(a.out, "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
