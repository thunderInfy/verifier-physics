"""Our reader of formulas (`formula` in SpecToBound.lean) against Python's (physverify/expr.py), without rounding.

`check.py parser` asks Lean for its tree of every text in `texts()` and records it in parsers.json. `compare` then needs
no Lean: it reads each text with Python and compares the trees and the values at the rational STATES. The root of the
square of a rational is exact, and that is every root in `max`, `min` and `abs`. For another number q the root is
replaced on both sides by the same rational, q + 1/7, so nothing is rounded. Equal values then still mean that the two
readers agree; a difference there would have to be looked at."""

import collections
import json
import math
import random
import re
from fractions import Fraction
from pathlib import Path

from physverify import expr

RECORD = Path(__file__).resolve().parent / "parsers.json"
SEED = 2645
STATES = [(Fraction(x), Fraction(y)) for x, y in
          [(4, 9), (9, 4), (-3, 2), (3, -2), (-2, -5), (-5, -2), (0, 1), (1, 0), ("9/4", "1/4"), ("-7/3", "5/2")]]
BY_HAND = """-x^2|a/2*b|a/2/3|a-b-c|a-(b-c)|a-b+c|a-(b+c)|a*b/2/3|a/2*b/3|2*-x|2--x|2+-x|--x|-(-x)|-x*y|-x/2|-x/2*y|-x-y|-x+y
+x|x++y|(+x)|x**2|x**2*y|x^2|x^2*y|x*y^2|2*x^2|(2*x)^2|(-x)^2|-x^2-y^2|(-x^2)|(-x^2)*y|x^0|x^1|x^3|x^4|x^5|0^0|0*x|2^3
x^2^2|(x^2)^2|x^-2|x^(2)|x^2.0|x^(1/2)|x^y|-2^2|x/2^2|(x/2)^2|x/y|x/(2)|x/(1+1)|x/0|0/2|1/2/2|1/2*x|x*1/2|x/2.0|2.5*x|.5*x
2.*x|1e2*x|max(x,y)|min(x,y)|abs(x)|abs(-x)|-abs(x)|-max(x,y)|-max(x,y)^2/2|max(-x,-y)|min(-x,y)|max(x,y)^2|max(x^2,y^2)/2
max(x, max(y, 0))|max(max(x, y), 0)|min(max(x,0),max(y,0))|max(min(x,0),min(y,0))|abs(abs(x)-abs(y))|abs(x-y-1)|abs(x-(y-1))
max(x-y,y-x)|max(x,0)-min(y,0)|max(x,0)-min(y,0)-abs(x)|max(x,0)*min(y,0)/2|abs(max(x,min(y,x-y)))|min(x-y-1,2*x/3)
sqrt(x^2)|sqrt((x-y)^2)|sqrt(x)|sqrt(x*y)|-sqrt(x^2)|sqrt(-x)|sqrt(x)^2|sqrt(4)|(x+y+sqrt((x-y)^2))/2|(x+y-sqrt((x-y)^2))/2
max(x)|max(x,y,0)|abs(x,y)|max x|max|max(x,y|max(x;y)|max()|abs()|sqrt()|abs x|minmod(x,y)|sin(x)|exp(x)|log(x)|pi|pi*x
x+|*x|x y|2x|x2|x 2|1 2|x_1|z|xy|(x|x)|()||x*/2|x* *2|x- y -1|x-|(x)(y)|x=y|x%2|((x))|((x-y)-(x+y))|x-(-y)|x*(-y)|x*(y-1)
 x - y | x-y |max ( x , y )|- x ^ 2|x ^2/ 2 * y|abs (x)|x / 2|x	-y|(x)^2|((x)^2)|(x-y)^2/2-(x+y)^2/2|x-y*2-3|x*y-2*x-3*y-1
00*x|007*x|x/02|x^02|x*y*x|x*y/2*x/3|(x*y)/(2)|x/2-y/3-1/6|(x-(y-(x-(y-1))))""".replace("\n", "|").split("|")
BY_HAND = [t.replace("a", "x").replace("b", "y").replace("c", "3") if re.fullmatch(r"[abc0-9+*/()-]+", t) else t
           for t in BY_HAND]


def generated(rng: random.Random, depth: int) -> str:
    """A formula of both languages, written from the rules (sums of products of powers), not from a tree."""
    def atom() -> str:
        kind = rng.choice(["name"] * 4 + ["numeral"] * 2 + (["group"] * 2 + ["max", "min", "abs", "sqrt"]) * (depth > 0))
        if kind == "name":
            return rng.choice("xy")
        if kind == "numeral":
            return str(rng.randrange(5))
        inner = generated(rng, depth - 1)
        if kind in ("max", "min"):
            return f"{kind}({inner},{space()}{generated(rng, depth - 1)})"
        return {"group": f"({inner})", "abs": f"abs({inner})", "sqrt": f"sqrt(({inner})^2)"}[kind]

    def product() -> str:
        text = atom() + rng.choice(["", "", "", "^2", "^1", "^3"])
        for _ in range(rng.choice([0, 0, 1, 1, 2, 3])):
            text += space() + (rng.choice(["*", "*", "/"]))
            text += space() + (str(rng.randrange(1, 5)) if text.rstrip()[-1] == "/" else atom() + rng.choice(["", "", "^2"]))
        return text

    def space() -> str:
        return rng.choice(["", " "])

    text = rng.choice(["", "", "-"]) + product()
    for _ in range(rng.choice([0, 1, 1, 2, 3])):
        text += space() + rng.choice("+--") + space() + product()
    return text


def damaged(rng: random.Random, text: str) -> str:
    """One token removed, doubled, or replaced."""
    parts = re.findall(r"\s*(?:\d+|[a-z]+|.)", text)
    i = rng.randrange(len(parts))
    parts[i] = rng.choice(["", parts[i] * 2, *"+-*/^(),xy2.", "**", "-(", "z"])
    return "".join(parts)


def texts() -> dict[str, list[str]]:
    rng = random.Random(SEED)
    good = [generated(rng, rng.choice([0, 1, 1, 2])) for _ in range(500)]
    return {"by hand": BY_HAND, "generated": good, "damaged": [damaged(rng, t) for t in good[:300]]}


# Lean prints a tree in prefix form: "sub num 0 var 1" is 0 - y.
QUESTION = """import SpecToBound
open BurgersGodunov.Spec SpecToBound
def tree : Expr → String
  | .var i => s!"var {i}"
  | .num n => s!"num {n}"
  | .add a b => s!"add {tree a} {tree b}"
  | .sub a b => s!"sub {tree a} {tree b}"
  | .mul a b => s!"mul {tree a} {tree b}"
  | .divNum a n => s!"div {n} {tree a}"
  | .pow a n => s!"pow {n} {tree a}"
  | .sqrt a => s!"sqrt {tree a}"
def answer (text : Bytes) : String := match formula ["x", "y"] text with
  | .ok e => s!"read {tree e}"
  | .error r => s!"refused {r.render}"
"""


def question(rows: list[str]) -> str:
    """The bytes of each text as one number, so that no quoting is involved."""
    cells = ",\n".join(f"  ({len(t.encode())}, 0x0{t.encode().hex()})" for t in rows)
    return QUESTION + f"""def rows : List (Nat × Nat) := [\n{cells}]
#eval show IO Unit from do
  for ((k, n), i) in rows.zipIdx do
    IO.println s!"TREE {{i}} {{answer (unpack k n [])}}"
"""


def answers(output: str, count: int) -> list[str]:
    got = re.findall(r"TREE (\d+) (.*)", output)
    assert [int(i) for i, _ in got] == list(range(count)), output[:2000]
    return [a for _, a in got]


def lean_tree(text: str) -> tuple:
    words = iter(text.split())

    def one() -> tuple:
        kind = next(words)
        if kind in ("var", "num"):
            return kind, int(next(words))
        if kind in ("div", "pow"):
            return kind, int(next(words)), one()
        return (kind, one()) if kind == "sqrt" else (kind, one(), one())

    out = one()
    assert next(words, None) is None
    return out


def python_tree(e: expr.E):
    """Python's tree in the terms of Lean's, or None if it has something that Lean's cannot say."""
    args = [python_tree(a) for a in e.args]
    if None in args:
        return None
    if e.kind == "var" and e.name in ("x", "y"):
        return "var", "xy".index(e.name)
    if e.kind == "lit" and e.q.denominator == 1:
        return "num", int(e.q)
    if e.kind == "neg":
        return "sub", ("num", 0), args[0]
    if e.kind == "div" and args[1][0] == "num":
        return "div", args[1][1], args[0]
    if e.kind == "powi" and e.q >= 0:
        return "pow", e.q, args[0]
    return (e.kind, *args) if e.kind in ("add", "sub", "mul", "sqrt") else None


def root(q: Fraction) -> Fraction:
    r = Fraction(math.isqrt(max(q.numerator, 0)), math.isqrt(q.denominator))
    return r if r * r == q else q + Fraction(1, 7)


def lean_value(t: tuple, state: tuple) -> Fraction:
    """The rational form of `Expr.meaning` in SpecReader.lean."""
    kind, *a = t
    if kind == "var":
        return state[a[0]]
    if kind == "num":
        return Fraction(a[0])
    if kind in ("div", "pow"):
        v = lean_value(a[1], state)
        return v / a[0] if kind == "div" else v ** a[0]
    v = [lean_value(x, state) for x in a]
    return root(v[0]) if kind == "sqrt" else v[0] + v[1] if kind == "add" else v[0] - v[1] if kind == "sub" else v[0] * v[1]


def python_value(e: expr.E, state: tuple) -> Fraction:
    """The value of Python's own tree, not of `python_tree`."""
    if e.kind == "var":
        return state["xy".index(e.name)]
    if e.kind == "lit":
        return e.q
    v = [python_value(a, state) for a in e.args]
    if e.kind == "powi":
        return v[0] ** e.q
    return {"neg": lambda: -v[0], "add": lambda: v[0] + v[1], "sub": lambda: v[0] - v[1], "mul": lambda: v[0] * v[1],
            "div": lambda: v[0] / v[1], "sqrt": lambda: root(v[0])}[e.kind]()


def compare(text: str, answer: str) -> str:
    """What the two readers do with one text."""
    try:
        e = expr.parse(text)
    except (ValueError, ZeroDivisionError):
        e = None
    if answer.startswith("refused "):
        if e is None:
            return "both refuse"
        # expr.parse takes any token as a name where a name can stand: "/" alone is a variable called "/"
        named = all(re.fullmatch(r"[A-Za-z_]\w*", n) for n in expr.variables(e))
        return "only Python reads" if named else "only Python reads, a sign taken as a name"
    if e is None:
        return "ONLY LEAN READS"
    ours = lean_tree(answer.removeprefix("read "))
    try:
        same = all(lean_value(ours, s) == python_value(e, s) for s in STATES)
    except (ZeroDivisionError, KeyError, ValueError):               # a node or a name that only Python has
        same = False
    return "DIFFERENT VALUE" if not same else "same tree" if python_tree(e) == ours else "other tree, same values"


def summary(record: dict) -> dict:
    """Per group: how many texts of each kind, and Lean's reasons where only Python reads."""
    out = {}
    for group, rows in record["answers"].items():
        kinds = [(compare(t, a), a) for t, a in rows]
        out[group] = {"texts": len(rows), **dict(sorted(collections.Counter(k for k, _ in kinds).items())),
                      "reasons, only Python reads": dict(sorted(collections.Counter(
                          a.split()[1] for k, a in kinds if k == "only Python reads").items()))}
    return out


if __name__ == "__main__":
    print(json.dumps(summary(json.loads(RECORD.read_text())), indent=1))
