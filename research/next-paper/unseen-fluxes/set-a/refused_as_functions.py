"""Post hoc, after the results were known: which refused strings of set A are functions we had not seen in development?

We take the 16 strings of A.json with `if`, and number 22 (counting from 1). We compare their values, in exact fractions,
with those of the 42 development strings (spec-to-bound/runs.json). Equal values at all states is a test, not a proof.
A string has no value where it is 0/0. Two strings count as equal if they agree at every state where both have a value.

    uv run python research/next-paper/unseen-fluxes/set-a/refused_as_functions.py"""

import ast
import json
import math
import operator
import random
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATES_WANTED, SEED = 2000, 20261223
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
COMPARE = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Eq: operator.eq}


def minmod(a, b):
    return Q(0) if a * b <= 0 else min(a, b, key=abs)


def sqrt(q):
    r = Q(math.isqrt(q.numerator), math.isqrt(q.denominator))
    assert r * r == q, "not the square of a fraction"
    return r


FUNCTIONS = {"abs": abs, "max": max, "min": min, "minmod": minmod, "sqrt": sqrt}


def parse(text):
    return ast.parse(text.replace("^", "**").replace("&&", " and ").replace("if(", "If("), mode="eval").body


def value(t, at):
    """The exact value of the tree t; `at` gives the names. Only the branch of an `if` that is chosen is evaluated."""
    if isinstance(t, ast.Constant):
        return Q(str(t.value))
    if isinstance(t, ast.Name):
        return at[t.id]
    if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.USub):
        return -value(t.operand, at)
    if isinstance(t, ast.BinOp):
        if isinstance(t.op, ast.Pow):
            return value(t.left, at) ** int(value(t.right, at))
        return BINARY[type(t.op)](value(t.left, at), value(t.right, at))
    if isinstance(t, ast.BoolOp) and isinstance(t.op, ast.And):
        return all(value(x, at) for x in t.values)
    if isinstance(t, ast.Compare) and len(t.ops) == 1:
        return COMPARE[type(t.ops[0])](value(t.left, at), value(t.comparators[0], at))
    if isinstance(t, ast.Call) and t.func.id == "If":
        condition, yes, no = t.args
        return value(yes if value(condition, at) else no, at)
    if isinstance(t, ast.Call):
        return FUNCTIONS[t.func.id](*(value(x, at) for x in t.args))
    raise ValueError(ast.dump(t))


def value_or_none(t, at):
    try:
        return value(t, at)
    except ZeroDivisionError:
        return None


def names(t):
    called = {id(n.func) for n in ast.walk(t) if isinstance(n, ast.Call)}
    return {n.id for n in ast.walk(t) if isinstance(n, ast.Name) and id(n) not in called}


def beyond_if(t):
    """What the tool would still refuse in this string if it read `if`."""
    out = [f"the name {n}" for n in sorted(names(t) - {"uL", "uR"})]
    if any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div) and names(n.right) & {"uL", "uR"} for n in ast.walk(t)):
        out.append("division by an expression in the states")
    called = {n.func.id for n in ast.walk(t) if isinstance(n, ast.Call)} - {"If", "abs", "max", "min"}
    return out + [f"the function {f}" for f in sorted(called)]


def equal(v, w):
    return all(a == b for a, b in zip(v, w) if None not in (a, b))


rng = random.Random(SEED)
small = [Q(n) for n in range(-3, 4)]
pairs = [(a, b) for a in small for b in small]
pairs += [tuple(Q(rng.randint(-60, 60), rng.randint(1, 12)) for _ in "LR") for _ in range(STATES_WANTED)]
states = [{"uL": a, "uR": b, "delta": Q(rng.randint(1, 60), rng.randint(1, 12))} for a, b in pairs]

rows = json.loads((HERE / "A.json").read_text())
strings = json.loads((HERE.parent.parent / "spec-to-bound/runs.json").read_text())["coverage"]["strings"]
dev = [(i, s["numerical_flux"], parse(s["numerical_flux"])) for i, s in enumerate(strings, 1)]
usable = [(i, s, names(t), [value_or_none(t, at) for at in states]) for i, s, t in dev if names(t) <= {"uL", "uR", "delta"}]
print(f"{len(states)} states: {len(small) ** 2} pairs of small integers, {STATES_WANTED} random pairs; a random delta > 0 at each")
print(f"development strings: {len(dev)}, of which {len(usable)} use no name but uL, uR, delta and are compared\n")

groups = []                                                         # (numbers, values) of strings equal to no development string
counts = {"equal": 0, "delta": 0, "new": 0}
for number, row in enumerate(rows, 1):
    tree = parse(row["flux"])
    has_if = "if(" in row["flux"]
    if not has_if and number != 22:
        continue
    v = [value_or_none(tree, at) for at in states]
    same = [(i, s) for i, s, free, w in usable if free == names(tree) and equal(v, w)]
    print(f"{number} ({row['author']}) {row['name']}")
    print(f"    refused besides `if`: {', '.join(beyond_if(tree)) or 'nothing'}" if has_if else "    has no `if`")
    if None in v:
        print(f"    no value at {v.count(None)} states, uL = uR = 0 at all of them: "
              f"{all(at['uL'] == at['uR'] == 0 for at, x in zip(states, v) if x is None)}")
    if same:
        print(f"    equals development string {', '.join(str(i) for i, _ in same)}: {same[0][1]}")
    else:
        print("    equals no development string")
        for numbers, w in groups:
            if equal(v, w):
                numbers.append(number)
                break
        else:
            groups.append(([number], v))
    if has_if:
        counts["delta" if "delta" in names(tree) else "equal" if same else "new"] += 1

print(f"\nof the {sum(counts.values())} strings with `if`: {counts['equal']} equal a development function, "
      f"{counts['delta']} have the parameter delta, {counts['new']} are new")
print("new functions, by the numbers of their strings:", [n for n, _ in groups])
refused = [beyond_if(parse(r["flux"])) for r in rows if "if(" in r["flux"]]
print(f"with `if` alone added, still refused: {sum(map(bool, refused))} of {len(refused)}")

plain = parse("(uL^2+uR^2)/4 - max(abs(uL+uR)/2, (uR-uL)/2)*(uR-uL)/2")
print("13 equals (uL^2+uR^2)/4 - max(|uL+uR|/2, (uR-uL)/2)*(uR-uL)/2:",
      equal([value(plain, at) for at in states], [value(parse(rows[12]["flux"]), at) for at in states]))
near = [value(parse(rows[13]["flux"]), {"uL": Q(1), "uR": x}) for x in (Q(1, 10 ** 6), Q(0), Q(-1, 10 ** 6))]
print("14 at uL = 1 and uR = 1e-6, 0, -1e-6:", ", ".join(f"{float(x):.6f}" for x in near))
