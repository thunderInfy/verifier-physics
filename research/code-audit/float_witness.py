"""Is a mistake in a formula shown by the compiled C, or is it no larger than the rounding of float?

The rule is rule 6 of hllc/PROPERTIES.md, in hllc/witness.py; this file only fills in its numbers from a reading. A state
gives each input a value that is exactly a float. The formula is taken in the exact view and its value is exact, or
enclosed in two fractions if it has irrational roots or powers. The rounding R is measured on the compiled code.

    counts(...)   D = |formula - textbook|, R = max(|C - formula|, 2^-24 S), and the state counts if D > 0 and D >= 100 R
    jump(...)     the same for two paths that do not meet, at two neighbouring floats on the two sides of a tie
"""
import importlib.util
import os
from fractions import Fraction

from branches import classify, exact_choice
from cvalues import beside, bounds, exact_path, narrow

_spec = importlib.util.spec_from_file_location(  # by its path: hllc/ has files with names of its own
    "hllc_witness", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hllc", "witness.py"))
rule = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rule)


def _floats(state: dict) -> dict:
    for v, x in state.items():
        if Fraction(narrow(float(x))) != Fraction(x):
            raise ValueError(f"{v} = {x} is not a float")
    return {v: float(x) for v, x in state.items()}


def _at(table, node, state):
    return bounds(table, [node], {v: Fraction(x) for v, x in state.items()})[0]


def counts(code, function: str, output: int, table, formula: int, state: dict, textbook, S):
    """One output of one function at one state. code: evaluate.Compiled. formula: a node of the table. textbook: a
    fraction, or (low, high) around it. S: the size of the terms the output is made of. Returns D, R and "counts"."""
    state = _floats(state)
    return rule.row(code.call(function, state)[output], _at(table, formula, state), textbook, S)


def jump(code, function: str, output: int, table, paths, at: dict, v: str, up: bool, S0, S1) -> bool:
    """Is a jump shown between the state `at` and the state with the next float (up or down) for the input v?
    False too if the paths there are the same, or if rounding changes the path that is taken at one of the two."""
    zero = _floats(at)
    one = {**zero, v: beside(zero[v], up, "float")}
    real, taken = [exact_path(table, p) for p in paths], []
    for state in (zero, one):
        k = exact_choice(table, real, state)
        if k is None or classify(table, paths, state)[0] != [k]:
            return False
        taken.append(paths[k].out[output])
    if taken[0] == taken[1]:
        return False
    a, b = taken
    return rule.jump(code.call(function, zero)[output], code.call(function, one)[output],
                     *(_at(table, n, x) for n in (a, b) for x in (zero, one)), S0, S1)
