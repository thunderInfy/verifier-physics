"""Adapters for one supplied tableau. No case lookup or reference radii."""

from fractions import Fraction as Q
from importlib.metadata import version
from math import inf
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from nodepy import rk
from physverify.schemes import ssp


def check_environment():
    scratch = Path(__file__).resolve().parent / ".scratch"
    archive = scratch / "numspec.zip"
    if sys.version_info[:3] != (3, 12, 15) or version("nodepy") != "1.1.1":
        raise RuntimeError("Unexpected runtime or distribution")
    if not Path(rk.__file__).resolve().is_relative_to(scratch / "env"):
        raise RuntimeError("NodePy outside pilot environment")
    with ZipFile(archive) as source:
        if (source.comment != b"d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
                or Path(ssp.__file__) != archive / "physverify/schemes/ssp.py"):
            raise RuntimeError("Unexpected NumSpec source")


def rational(x):
    if not isinstance(x, str) or str(Q(x)) != x:
        raise ValueError("Expected a reduced rational string")
    return Q(x)


def prepare(tableau):
    """Require both native representations to match every exact source entry."""
    A = [[rational(x) for x in row] for row in tableau["A"]]
    b = [rational(x) for x in tableau["b"]]
    method = {"butcher": tableau}
    K = ssp.method_K(method)[0]
    node = rk.ExplicitRungeKuttaMethod(A=np.array(A, object), b=np.array(b, object))
    if K != [row + [Q(0)] for row in A + [b]]:
        raise ValueError("NumSpec tableau mismatch")
    for native, source in ((node.A, A), (node.b, b)):
        if not all(x.is_Rational for x in native.flat) or native.tolist() != source:
            raise ValueError("NodePy tableau mismatch")
    return method, node


def conversion_errors(node):
    """Signed exact deltas in NodePy's input cast, indexed like A and b."""
    def errors(array):
        return [Q.from_float(float(y)) - Q(x)
                for x, y in zip(array.flat, array.astype(float).flat, strict=True)]

    return [errors(row) for row in node.A], errors(node.b)


def numspec_radius(method):
    return ssp.coefficient(method)


def node_radius(node, *, rmax=200, acc=1e-10, tol=3e-16):
    raw = node.absolute_monotonicity_radius(acc=acc, rmax=rmax, tol=tol)
    if raw == inf:
        return raw, "cap-censored"
    if not 0 <= raw <= rmax:
        raise ValueError("Invalid native return")
    return raw, "estimate"
