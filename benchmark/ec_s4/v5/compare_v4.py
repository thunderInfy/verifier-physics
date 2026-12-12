"""v5 S2: is the IR translation of a key the same exact real expression as v4's reading of it?

v4's reading is rebuilt from its committed certificate (run 14, `run/out14_13/<n>_<key>_S.json`, the reading v4
VERIFIED): the certificate's straight-line trace is replayed through v4's own Alg (ln_mean / inv_ln_mean nodes
through Alg.helper, v4's exact helper), so nothing is re-read from source. For every direction and check
(consistency, Tadmor), every path of the IR translation is compared with v4's flux, component by component, as
exact rational functions (ec_poly.rf_equal; log atoms independent, as in v4).

This is a test of the front end (equality with the reader it replaces), not a verdict on the key.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import translate as T  # noqa: E402

from ec_poly import rf_equal  # noqa: E402
from ec_reader import Alg, Trace  # noqa: E402

RUN14 = HERE.parent / "run" / "out14_13"


def certificate_for(key_id: str) -> dict | None:
    """The run-14 certificate of reading S for the key `file_stem:L<line>:<name>`, or None."""
    stem, line, name = key_id.split(":")
    tail = f"_{stem}_{line}_{name}_S.json"
    hits = sorted(p for p in RUN14.glob("*_S.json") if p.name.endswith(tail))
    if len(hits) != 1:
        return None
    return json.loads(hits[0].read_text())["result"]


def replay(trace: list) -> list:
    """v4's trace nodes as Sc values (index = node id), rebuilt with v4's Alg."""
    sink = []
    A = Alg(Trace(), lambda *a: sink.append(a))
    out = []
    for n in trace:
        op = n[0]
        if op == "atom":
            v = A.atom(n[1])
        elif op == "const":
            v = A.const(Fraction(n[1]))
        elif op in ("add", "sub", "mul"):
            v = getattr(A, op)(out[n[1]], out[n[2]])
        elif op == "div":
            v = A.div(out[n[1]], out[n[2]], "v4")
        elif op == "neg":
            v = A.neg(out[n[1]])
        elif op == "pow":
            v = A.pow(out[n[1]], n[2], "v4")
        elif op == "ln":
            v = A.ln(out[n[1]], "v4")
        elif op == "sqrt":
            v = A.sqrt(out[n[1]], "v4")
        elif op in ("ln_mean", "inv_ln_mean"):
            v = A.helper(op, out[n[1]], out[n[2]], "v4")
        else:
            raise ValueError(f"v4 trace node {n!r}")
        out.append(v)
    return out


def compare(res: dict, ctx: T.Ctx, v4: dict) -> dict:
    """Per (direction, check): v4's outputs against every IR path's. res = prove.prove_key(..., keep_ctx=True);
    v4 = certificate_for(key)."""
    cert = v4["certificate"]
    vals = replay(cert["trace"])
    rows = []
    for rd in cert["readings"]:
        d, check = rd["direction"], rd["check"]
        mine = [r for r in res["readings"] if r["direction"] == d and r["check"] == check]
        theirs = [vals[i] for i in rd["outputs"]]
        row = {"direction": d, "check": check, "v4_components": len(theirs), "paths": []}
        for p in (mine[0]["paths"] if mine else []):
            ir = [ctx.sc[i] for i in p["outputs"]]
            eq = len(ir) == len(theirs) and all(rf_equal(a.rf, b.rf) for a, b in zip(ir, theirs))
            row["paths"].append({"conds": [(c["op"], c["truth"]) for c in p["conds"]], "equal_to_v4": eq,
                                 "proved": p["proved"]})
        rows.append(row)
    return {"key": res["key"], "v4_verdict": v4["verdict"], "rows": rows}


def summary(cmp: dict) -> dict:
    """Counts for the 13-key table: readings, paths, paths equal to v4, and whether each reading has a path equal to
    v4 on which every branch condition is the log branch (lt false) or there is no branch."""
    paths = [p for r in cmp["rows"] for p in r["paths"]]
    log_path_equal = all(any(p["equal_to_v4"] and all(not t for _, t in p["conds"]) for p in r["paths"])
                         for r in cmp["rows"])
    return {"readings": len(cmp["rows"]), "paths": len(paths), "paths_equal": sum(p["equal_to_v4"] for p in paths),
            "every_reading_has_an_equal_path": all(any(p["equal_to_v4"] for p in r["paths"]) for r in cmp["rows"]),
            "unbranched_or_log_path_equal": log_path_equal,
            "paths_not_equal": [(r["direction"], r["check"], p["conds"]) for r in cmp["rows"] for p in r["paths"]
                                if not p["equal_to_v4"]]}
