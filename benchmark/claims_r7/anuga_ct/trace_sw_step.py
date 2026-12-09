"""Phase A, domain question (DOMAINS_R7): which compiled functions the SHALLOW-WATER Domain's rk2/rk3 step calls, and
which of them write the state. Same tracer as trace_step.py; one doubles step on a demonstration state (NOT probed
inputs; the stepped state is kept only as a sha256). Run with the anuga venv's interpreter:
  uv run -q --no-project --python <venv>/bin/python python -I trace_sw_step.py --method rk2 --out traces_sw/trace_sw_rk2.json

Domain: anuga.rectangular_cross_domain(1, 1) (4 triangles), default flow algorithm, default multiprocessor mode, its
default forcing term (Manning friction, shallow_water_domain.py:890) with friction 0.03 so the friction kernel writes
something, a sloping stage, reflective boundaries, fixed dt. Writes a summary (no values).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import trace_step as T  # noqa: E402
import anuga  # noqa: E402

DEMO_DT = 0.0078125


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--method", choices=["rk2", "rk3"], required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    domain = anuga.rectangular_cross_domain(1, 1, len1=1.0, len2=1.0)
    domain.set_timestepping_method(a.method)
    domain.set_store(False)  # no .sww output file
    domain.set_quantity("elevation", 0.0)
    domain.set_quantity("stage", lambda x, y: 1.0 + 0.125 * x)
    domain.set_quantity("friction", 0.03)
    domain.set_quantity("xmomentum", 0.25)
    domain.set_boundary({tag: anuga.Reflective_boundary(domain) for tag in domain.get_boundary_tags()})
    domain.set_fixed_flux_timestep(DEMO_DT)
    forcing = [getattr(f, "__name__", repr(f)) for f in domain.forcing_terms]
    tr = T.Tracer(domain)
    T.install_wrappers(tr)
    sys.settrace(tr.global_trace)
    tr.active = True
    try:
        for _t in domain.evolve(yieldstep=DEMO_DT, finaltime=DEMO_DT):
            tr.events.append({"kind": "yield", "time": float(_t)})
    finally:
        tr.active = False
        sys.settrace(None)
    y1 = {n: [float(x).hex() for x in domain.quantities[n].centroid_values] for n in domain.conserved_quantities}
    started = next(i for i, e in enumerate(tr.events) if e["kind"] == "yield")  # the step starts after the t=0 yield
    step = tr.events[started + 1:]
    calls = [{"module": e["module"], "function": e["function"], "called_from": e["called_from"],
              "writes": e["writes"]} for e in step if e["kind"] == "compiled"]
    doc = {"method": a.method, "domain": "anuga.Domain (shallow water), rectangular_cross_domain(1, 1)",
           "anuga": anuga.__version__, "flow_algorithm": domain.get_flow_algorithm(),
           "timestepping_method": domain.get_timestepping_method(), "multiprocessor_mode": domain.multiprocessor_mode,
           "forcing_terms": forcing, "dt": DEMO_DT,
           "step_compiled_calls": calls,
           "step_python_writes": [{"site": e["site"], "writes": e["writes"]} for e in step if e["kind"] == "python"],
           "state_writers": sorted({f"{c['module']}.{c['function']}" for c in calls
                                    if any(w.endswith(".centroid_values") for w in c["writes"])}),
           "semi_implicit_writers": sorted({f"{c['module']}.{c['function']}" for c in calls
                                            if any(w.endswith(".semi_implicit_update") for w in c["writes"])}),
           "quantity_openmp_state_helpers_called": sorted({c["function"] for c in calls
                                                           if c["module"].endswith("quantity_openmp_ext") and
                                                           c["function"] in ("update", "backup_centroid_values",
                                                                             "saxpy_centroid_values")}),
           "y1_sha256": hashlib.sha256(json.dumps(y1, sort_keys=True).encode()).hexdigest()}
    with open(a.out, "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
