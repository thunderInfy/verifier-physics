"""What the record of a run says about the run itself (PROPERTIES.md, "Limits of memory")."""
import os

import sympy
from sympy.external.gmpy import GROUND_TYPES

import clock
import wiring

JOBS = "JUDGE_JOBS"         # environment: how many judges the caller runs side by side


class WrongIntegers(Exception):
    """sympy computes with another library than Python's own integers."""


def need_python_integers():
    if GROUND_TYPES != "python":
        raise WrongIntegers(f"the ground types of sympy are {GROUND_TYPES}, not python: an allocation that fails there aborts the process and "
                            "raises no MemoryError. Set SYMPY_GROUND_TYPES=python")


def swap(path="/proc/swaps"):
    """[{"name", "size_kb", "used_kb"}], empty without swap; or "not told"."""
    try:
        with open(path) as f:
            rows = [line.split() for line in f.read().splitlines()[1:]]
        return [{"name": r[0], "size_kb": int(r[2]), "used_kb": int(r[3])} for r in rows if r]
    except (OSError, IndexError, ValueError):
        return "not told"


def facts():
    """Within `clock.watched`."""
    standard = {"soft": clock.size(clock.SHARE * clock.HARD * clock.GB), "hard": clock.size(clock.HARD * clock.GB)}
    return {"standard memory limits": standard, "limits are the standard ones": clock.limits() == standard,
            "judges side by side": os.environ.get(JOBS) or "not told", "swap": swap(),
            "sympy": sympy.__version__, "ground types": GROUND_TYPES}


def paths(directions):
    """Over all directions and pieces: how many paths were hit, are shown empty, and neither. A direction without these numbers is
    named, since its paths are not in the sums."""
    rows = [(r["direction"], r.get("joining", {}).get("(ii-a)", {}).get("counts")) for r in directions]
    each = [x for _, counts in rows for x in counts or []]
    return {"hit": sum(x["hit"] for x in each), wiring.NEVER_RUN: sum(x[wiring.NEVER_RUN] for x in each), "neither": sum(x["open"] for x in each),
            "in all": sum(x["in all"] for x in each), "directions without numbers": [d for d, counts in rows if not counts]}


def shown(record):
    """Lines for the summary."""
    lines = []
    if r := record.get("run"):
        lines.append(f"run: sympy {r['sympy']} with {r['ground types']} integers, judges side by side: {r['judges side by side']}, swap: {r['swap'] or 'none'}")
        if not r["limits are the standard ones"]:
            lines.append(f"THE MEMORY LIMITS ARE NOT THE STANDARD ONES {r['standard memory limits']}: not to be compared with a scored run")
    if p := record.get("paths in all"):
        lines.append(f"paths: {p['hit']} hit, {p[wiring.NEVER_RUN]} {wiring.NEVER_RUN}, {p['neither']} neither, {p['in all']} in all"
                     + (f"; without numbers: directions {p['directions without numbers']}" if p["directions without numbers"] else ""))
    return lines
