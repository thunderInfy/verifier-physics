"""A third reader of a numerical flux F(uL, uR) given as text. The syntax rules are Python's own, not ours.

`^` is replaced by `**`, Python's `ast` parses the text as one expression, and we walk the tree. Nothing is executed.
Values are exact fractions. This file imports nothing from physverify and nothing from parsers.py, so an error in those
two readers is not repeated here by construction."""

import ast
import math
import re
import warnings
from fractions import Fraction

NAMES = ("uL", "uR")
NUMBER = re.compile(r"(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")
MAX_POWER, MAX_EXPONENT = 64, 300


class Refused(ValueError):
    """The text is not a formula of this reader. The message says why."""


class NoValue(ArithmeticError):
    """The formula has no rational value at this state."""


def read(text: str) -> tuple:
    """The tree of the text: ("num", q), ("var", 0 or 1), ("pow", a, k), or (operation, a, b, ...)."""
    if not isinstance(text, str):
        raise Refused("not a string")
    text = text.strip(" ").replace("^", "**")
    if not text.isascii() or re.search(r"[#\\\n\r\f]", text):         # Python drops comments and renames some letters
        raise Refused("a character outside formulas")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return walk(ast.parse(text, mode="eval").body, text)
    except (SyntaxError, RecursionError, MemoryError) as ex:
        raise Refused(f"Python cannot parse it ({type(ex).__name__})") from None


def walk(node: ast.AST, text: str) -> tuple:
    if isinstance(node, ast.Constant):
        source = ast.get_source_segment(text, node) or ""
        m = NUMBER.fullmatch(source)
        if not m or abs(int((m[2] or "e0")[1:])) > MAX_EXPONENT:
            raise Refused(f"a literal we do not take: {source[:20]}")
        return "num", Fraction(source)                              # from the text of the literal, never a float
    if isinstance(node, ast.Name):
        if node.id not in NAMES:
            raise Refused(f"unknown name {node.id}")
        return "var", NAMES.index(node.id)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        a = walk(node.operand, text)
        return ("neg", a) if isinstance(node.op, ast.USub) else a
    if isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Pow):
            return "pow", walk(node.left, text), exponent(walk(node.right, text))
        kind = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul", ast.Div: "div"}.get(type(node.op))
        if kind:
            return kind, walk(node.left, text), walk(node.right, text)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        name, args = node.func.id, [walk(a, text) for a in node.args]
        if name in ("sqrt", "abs") and len(args) == 1 or name in ("max", "min") and len(args) >= 2:
            return name, *args
        if name in ("sqrt", "abs", "max", "min"):
            raise Refused(f"{name} with {len(args)} arguments")
        raise Refused(f"unknown function {name}")
    raise Refused(f"not allowed: {type(node).__name__}")


def exponent(t: tuple) -> int:
    """An integer, possibly with a sign. `x^y` and `x^(1/2)` are refused."""
    q = t[1] if t[0] == "num" else -t[1][1] if t[0] == "neg" and t[1][0] == "num" else None
    if q is None or q.denominator != 1 or abs(q) > MAX_POWER:
        raise Refused("a power that is not a small integer")
    return int(q)


def value(t: tuple, state: tuple) -> Fraction:
    """The exact value at a state (uL, uR) of two fractions, or NoValue."""
    kind = t[0]
    if kind == "num":
        return t[1]
    if kind == "var":
        return state[t[1]]
    if kind == "pow":
        a = value(t[1], state)
        if a == 0 and t[2] < 0:
            raise NoValue("0 to a negative power")
        return a ** t[2]
    v = [value(a, state) for a in t[1:]]
    if kind == "neg":
        return -v[0]
    if kind == "add":
        return v[0] + v[1]
    if kind == "sub":
        return v[0] - v[1]
    if kind == "mul":
        return v[0] * v[1]
    if kind == "div":
        if v[1] == 0:
            raise NoValue("division by zero")
        return v[0] / v[1]
    if kind == "abs":
        return abs(v[0])
    if kind == "max":
        return max(v)
    if kind == "min":
        return min(v)
    q = v[0]                                                        # sqrt
    if q < 0:
        raise NoValue("sqrt of a negative number")
    r = Fraction(math.isqrt(q.numerator), math.isqrt(q.denominator))
    if r * r != q:
        raise NoValue("sqrt of a number that is not a rational square")
    return r
