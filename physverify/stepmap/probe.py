"""One probed call of a step map (benchmark/ARTIFACT_PREREG.md s13.3): the state y is a fresh LinearForm (or a
ProbeArray of them, one per component), f is the tagging right-hand side, t and h are numbers.

A map is called as step(t, y, h, f) -> value (an adapter turns a repository's own API into this). f(t, y) records
(state, time) for the call and returns k_j, a fresh form numbered by call order (j = 1, 2, ...). The state argument
must hold LinearForms of this run or the number 0 (empty form); an Opaque there stops the probe with the class of its
first nonlinear op (in a continuation pass it is recorded as 'opaque' and the pass goes on). The time argument must be
a number (int, Fraction, float); a LinearForm there stops with class other, an Opaque with adaptive step control (a
continuation pass records 'opaque').
"""

from __future__ import annotations

from fractions import Fraction

from .forms import ADAPTIVE, OTHER, Budget, ExactNum, LinearForm, Opaque, ProbeArray, ProbeRaise, Run, _objects

import numpy as np

OPAQUE = "opaque"


def fresh(run: Run, head, shape):
    """The form named head ('y' or ('k', j)) with the shape of the state: a scalar LinearForm for shape None, else a
    ProbeArray whose element i is the form of component i (basis head + (i,))."""
    if shape is None:
        return LinearForm({head: Fraction(1)}, run)
    a = np.empty(shape, dtype=object)
    for idx in np.ndindex(*shape):
        base = (head,) if isinstance(head, str) else head
        a[idx] = LinearForm({base + idx: Fraction(1)}, run)
    return ProbeArray(a)


def check_value(run: Run, v, where: str):
    """The forms of a state value (an object array of LinearForm, or 'opaque' in a continuation pass)."""
    arr = np.empty((), dtype=object)
    raw = _objects(v)
    if isinstance(raw, np.ndarray):
        arr = raw
    else:
        arr[()] = raw
    out = np.empty(arr.shape, dtype=object)
    for idx in np.ndindex(*arr.shape):
        e = arr[idx]
        if isinstance(e, LinearForm):
            if e.run is not run:
                run.stop(f"{where} holds a value of another probed call", OTHER, detail="state leak")
            out[idx] = e
        elif isinstance(e, Opaque):
            if run.mode != "strict":
                return OPAQUE
            run.stop(f"{where} is a nonlinear value", e.origin["class"], origin=e.origin, ydiff=e.ydiff)
        else:
            s = run.scalar(e) if not isinstance(e, (list, tuple, dict, str)) else None
            if s is None or s[0] != 0:
                run.stop(f"{where} is a number or other non-form {type(e).__name__}", OTHER,
                         detail="not a form in y and the k_j")
            out[idx] = LinearForm({}, run)
    return out


class Tagger:
    """The tagging f(t, y) of one run."""

    def __init__(self, run: Run, shape):
        self.run, self.shape = run, shape

    def __call__(self, t, y):
        run = self.run
        if run.budget is not None and len(run.calls) >= run.budget:
            raise Budget()
        state = check_value(run, y, "the state argument of f")
        if isinstance(t, LinearForm):
            run.stop("the time argument of f depends on the state", OTHER)
        if isinstance(t, Opaque):
            if run.mode == "strict":
                run.stop("the time argument of f is computed from the state", ADAPTIVE, origin=t.origin,
                         ydiff=t.ydiff)
            tv, exact = OPAQUE, False
        else:
            s = run.scalar(t)
            if s is None:
                run.stop(f"the time argument of f is a {type(t).__name__}", OTHER)
            tv, exact = s       # exact: the Meta of the time value
        run.calls.append((state, tv, exact))
        return fresh(run, ("k", len(run.calls)), self.shape)


# ---------------------------------------------------------------- the trace (JSON), shared with the Julia probe

def enc_basis(b):
    """'y' -> ['y']; ('y', i, ...) -> ['y', i, ...]; ('k', j) -> ['k', j]; ('k', j, i, ...) -> ['k', j, i, ...]."""
    return ["y"] if b == "y" else [b[0], *[int(x) for x in b[1:]]]


def enc_meta(m):
    return [m.n, str(m.S), m.fp]


def enc_value(v):
    """An object array of LinearForms (check_value) or 'opaque' -> {'shape', 'elems': [[[basis, value, meta]...]...]}
    in C order."""
    if isinstance(v, str):
        return v
    return {"shape": list(v.shape), "elems": [[[enc_basis(b), str(c), enc_meta(e.meta[b])] for b, c in e.coef.items()]
                                              for e in v.flat]}


def enc_run(r: dict) -> dict:
    run = r["run"]
    d = {"used_float": run.used_float, "budget": r["budget"],
         "calls": [{"state": enc_value(s), "time": tv if isinstance(tv, str) else str(tv),
                    "time_meta": None if isinstance(tv, str) else enc_meta(m)} for s, tv, m in run.calls],
         "opaque_branches": list(run.opaque_branches)}
    if r["raise"] is not None:
        d["status"] = "raise"
        d["raise"] = r["raise"].as_dict()
    elif r["error"] is not None:
        d["status"], d["error"] = "error", r["error"]
    elif r["budget"]:
        d["status"] = "budget"
    else:
        d["status"], d["out"] = "ok", enc_value(r["out"])
    return d


def probe_once(step, t, h, shape=None, mode="strict", answer=None, glue=(), budget=None) -> dict:
    """Run step(t, y, h, f) once with y and f from the probe. Returns {'run', 'out' (object array of forms or
    'opaque'), 'raise' (ProbeRaise or None), 'error' (another exception's text, the map failed to run) }."""
    run = Run(mode, answer, glue, budget)
    if isinstance(t, Fraction):
        t, h = ExactNum(t, run), ExactNum(h, run)
    y = fresh(run, "y", shape)
    f = Tagger(run, shape)
    res = {"run": run, "out": None, "raise": None, "error": None, "budget": False}
    try:
        out = step(t, y, h, f)
        res["out"] = check_value(run, out, "the map's output")
    except ProbeRaise as e:
        res["raise"] = e
    except Budget:
        res["budget"] = True
    except Exception as e:          # the map itself failed (not a probe raise): UNKNOWN
        res["error"] = f"{type(e).__name__}: {e}"
    if res["raise"] is None and run.raises:     # a raise the map swallowed still counts (the first one)
        res["raise"] = run.raises[0]
    return res
