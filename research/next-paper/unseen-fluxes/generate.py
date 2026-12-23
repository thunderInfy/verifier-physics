"""Usage: python generate.py --seed S [--per-size 40] [--inconsistent 20] --out FILE.json

Set B, random fluxes F(uL, uR) for Burgers' equation, and set I, fluxes that are not consistent. The same seed gives the
same bytes. The kinds M, S and F, the sizes and the argument for each block are in README.md. Every string is checked with
third_reader.py before the file is written; one that fails stops the program with an error, and no file is written.

A flux is built as a tree: ("n", q), ("v", name), ("sum", [(coefficient, tree), ...]), ("prod", a, b), ("sq", a),
("abs", a), ("max", a, b), ("min", a, b). `plain` writes it in one fixed spelling, `spell` in a random one."""

import argparse
import json
import random
from fractions import Fraction as Q
from pathlib import Path

import third_reader as reader

SIZES = (1, 2, 4, 8, 16)
GRID = [Q(k, 4) for k in range(-16, 17)]
CHECK = [tuple(map(Q, pair.split())) for pair in """1 1|-1 -1|3/2 3/2|0 0|1 0|0 1|-1 0|0 -1|1 -1|-1 1|1 2|2 1|-1 -2|-2 -1|2 -1|1 -2|-2 1
-1 2|1/3 5/7|-9/4 2/3|7/5 -3/8|-5/6 -1/9|11/3 4|-3 -13/4|1/10 -6|-1/7 5|3 -1/11|17/6 5/2""".replace("\n", "|").split("|")]

# ---------------------------------------------------------------- trees

L, R, ZERO = ("v", "uL"), ("v", "uR"), ("n", Q(0))


def add(*terms) -> tuple:
    return "sum", [(Q(c), t) for c, t in terms]


def pos(a): return "max", a, ZERO
def neg(a): return "min", a, ZERO
def sq(a): return "sq", a
def jump(a): return "prod", add((1, L), (-1, R)), a                 # (uL - uR)*A


HALF = Q(1, 2)
CENTRAL = add((Q(1, 4), sq(L)), (Q(1, 4), sq(R)))
SPLIT = add((HALF, sq(pos(L))), (HALF, sq(neg(R))))
GODUNOV_SQUARE = add((HALF, sq(("max", pos(L), add((-1, neg(R)))))))
GODUNOV_MAX = add((HALF, ("max", sq(pos(L)), sq(neg(R)))))

# Monotone and consistent fluxes. The argument for each is in README.md under the same name.
FLUXES = {
    "rusanov": add((1, CENTRAL), (HALF, jump(("max", ("abs", L), ("abs", R))))),
    "rusanov-sum": add((1, CENTRAL), (HALF, jump(add((1, ("abs", L)), (1, ("abs", R)))))),
    "split": SPLIT,
    "split-abs": add((Q(1, 4), ("prod", L, add((1, L), (1, ("abs", L))))),
                     (Q(1, 4), ("prod", R, add((1, R), (-1, ("abs", R)))))),
    "godunov-square": GODUNOV_SQUARE,
    "godunov-max": GODUNOV_MAX,
}
SQUARE_FLUXES = {k: FLUXES[k] for k in ("split", "godunov-square", "godunov-max")}

# Zero on the diagonal, nondecreasing in uL, nonincreasing in uR. The arguments are in README.md.
BLOCKS = {
    "own-abs": add((1, ("prod", L, ("abs", L))), (-1, ("prod", R, ("abs", R)))),
    "jump-abs-jump": jump(("abs", add((1, L), (-1, R)))),
    "jump-abs-sum": jump(add((1, ("abs", L)), (1, ("abs", R)))),
    "jump-max-abs": jump(("max", ("abs", L), ("abs", R))),
    "jump-max-pos": jump(pos(("max", L, R))),
    "jump-max-neg": jump(pos(("max", add((-1, L)), add((-1, R))))),
    "jump-pos-jump": jump(pos(add((1, L), (-1, R)))),
}
SQUARE_BLOCKS = {
    "sq-jump": sq(pos(add((1, L), (-1, R)))),
    "sq-pos": add((1, sq(pos(L))), (-1, sq(pos(R)))),
    "sq-neg": add((1, sq(neg(R))), (-1, sq(neg(L)))),
}


def monotone(rng: random.Random, size: int, squares: bool) -> tuple[tuple, list[str]]:
    """size + 1 blocks: a convex combination of 1 to 4 fluxes, then dissipation blocks with positive factors."""
    fluxes, blocks = (SQUARE_FLUXES, SQUARE_BLOCKS) if squares else (FLUXES, BLOCKS | SQUARE_BLOCKS)
    parts = rng.randint(1, min(4, size))
    total = rng.choice([q for q in (2, 3, 4, 5, 6, 7, 8, 10, 12, 20) if q >= parts]) if parts > 1 else 1
    cuts = [0, *sorted(rng.sample(range(1, total), parts - 1)), total]
    names, terms = [], []
    for a, b in zip(cuts, cuts[1:]):
        names.append(rng.choice(list(fluxes)))
        terms.append((Q(b - a, total), fluxes[names[-1]]))
    for _ in range(size + 1 - parts):
        names.append(rng.choice(list(blocks)))
        terms.append((coefficient(rng), blocks[names[-1]]))
    rng.shuffle(terms)
    return add(*terms), names


def coefficient(rng: random.Random) -> Q:
    return Q(rng.randint(1, 6), rng.choice([1, 2, 3, 4, 5, 8, 10, 20]))


def linear(rng: random.Random) -> tuple:
    a, b = rng.choice([(1, 0), (0, 1), (1, 1), (1, -1), (-1, 1), (2, 1), (1, 2), (1, -2), (2, -1), (-1, 0), (0, -1)])
    return add(*[(c, v) for c, v in ((a, L), (b, R)) if c])


def rough(rng: random.Random, depth: int) -> tuple:
    """A random term of degree 1: linear, abs, max or min, nested up to `depth` times."""
    kind = rng.choice(["linear", "abs", "abs", "max", "max", "min"]) if depth else "linear"
    if kind == "linear":
        return linear(rng)
    a = rough(rng, depth - 1 if rng.random() < 0.4 else 0)
    if kind == "abs":
        return "abs", a
    return kind, a, ZERO if rng.random() < 0.4 else rough(rng, 0)


def free(rng: random.Random, size: int) -> tuple[tuple, list[str]]:
    """(uL^2 + uR^2)/4 + (uR - uL)*A with `size` random terms in A. In half of the strings every factor in A is negative
    and every term is abs or max, which leans towards dissipation. Nothing is promised about R."""
    lean, terms = rng.random() < 0.5, []
    while len(terms) < size:
        t = rough(rng, 2)
        if not lean or t[0] in ("abs", "max"):
            terms.append(((-1 if lean else rng.choice([-1, 1])) * coefficient(rng), t))
    return add((1, CENTRAL), (1, ("prod", add((1, R), (-1, L)), add(*terms)))), ["leaning" if lean else "any"]


def inconsistent(rng: random.Random, i: int) -> tuple[tuple, list[str]]:
    """A monotone flux of size 1 or 2 with one fault that changes F(u, u)."""
    base, names = monotone(rng, rng.choice([1, 2]), rng.random() < 0.4)
    c = coefficient(rng) * rng.choice([1, -1])
    faults = [("scaled", None), ("extra-square", sq(L)), ("extra-product", ("prod", L, R)),
              ("extra-pos", sq(pos(R))), ("extra-neg", sq(neg(L))), ("extra-abs", ("prod", R, ("abs", L))),
              ("min-form", None)]
    name, extra = faults[i % len(faults)]
    if name == "scaled":
        return add((1 + Q(rng.choice([-1, 1]), rng.choice([10, 20, 100])), base)), [*names, name]
    if name == "min-form":
        return add((HALF, ("min", sq(pos(L)), sq(neg(R)))), (coefficient(rng), rng.choice(list(BLOCKS.values())))), [name]
    return add((1, base), (c, extra)), [*names, name]


# ---------------------------------------------------------------- spelling

def plain(t: tuple) -> str:
    """One fixed spelling, with every bracket."""
    kind = t[0]
    if kind == "n":
        return f"({t[1]})"
    if kind == "v":
        return t[1]
    if kind == "sum":
        return "(" + " + ".join(f"({c})*{plain(a)}" for c, a in t[1]) + ")"
    if kind == "prod":
        return f"({plain(t[1])}*{plain(t[2])})"
    if kind == "sq":
        return f"({plain(t[1])})^2"
    return f"{kind}({', '.join(plain(a) for a in t[1:])})"


def decimal(q: Q) -> str | None:
    """The exact decimal of q if it has at most three places, else None."""
    if q.denominator == 1 or 1000 % q.denominator:
        return None
    return f"{q.numerator // q.denominator}." + f"{q % 1 * 1000}".rjust(3, "0").rstrip("0")


SUM, PRODUCT, POWER, ATOM = range(4)                                # how tightly a text binds


class Speller:
    """Random spellings with the same meaning. Two limits, because the tool is known to refuse the other forms and this
    set does not test reading: no sign right after an operator, and no `x*x` inside a max or min of two squares."""

    def __init__(self, rng: random.Random):
        self.rng, self.tight = rng, rng.random() < 0.3              # tight: no spaces in this string

    def gap(self) -> str:
        return "" if self.tight or self.rng.random() < 0.15 else " "

    def op(self, sign: str) -> str:
        return self.gap() + sign + self.gap() if sign in "+-" else self.rng.choice([sign] * 4 + [f" {sign} "])

    def at(self, level: int, text: str, own: int) -> str:
        return f"({text})" if own < level or self.rng.random() < 0.04 else text

    def number(self, q: Q) -> str:
        """A positive number as a factor."""
        d = decimal(q)
        if d and self.rng.random() < 0.5:
            return d[1:] if d.startswith("0") and self.rng.random() < 0.2 else d
        return str(q) if q.denominator == 1 else f"{q}" if self.rng.random() < 0.4 else f"({q})"

    def divisor(self, n: int) -> str:
        """An integer n > 1 after `/`."""
        ways, small = [str(n)] * 3, next((k for k in range(2, n) if n % k == 0), None)
        if small:
            ways.append(f"({small}*{n // small})")
            if small ** 2 == n:
                ways.append(f"{small}^2")
        d = decimal(Q(1, n))
        return self.rng.choice(ways) if not d or self.rng.random() < 0.9 else f"(1/{d})"

    def scaled(self, c: Q, t: tuple) -> str:
        """c*t for c > 0, as a product."""
        text, own = self.tree(t)
        if c == 1:
            return self.at(PRODUCT, text, own)
        text, way = self.at(PRODUCT, text, own), self.rng.random()
        if way < 0.45 or c.denominator == 1 and way < 0.8:
            return self.number(c) + self.op("*") + text             # before the term: c*a*b reads as (c*a)*b
        if way < 0.6 and decimal(c):
            return text + self.op("*") + decimal(c)
        if c.denominator == 1:
            return text + self.op("*") + str(c)
        if c.numerator != 1:
            text = f"{c.numerator}{self.op('*')}{text}" if self.rng.random() < 0.5 else f"{text}{self.op('*')}{c.numerator}"
        inverse = decimal(1 / c) if c.numerator != 1 else None
        if inverse and self.rng.random() < 0.3:
            text, own = self.tree(t)
            return self.at(PRODUCT, text, own) + self.op("/") + inverse
        return text + self.op("/") + self.divisor(c.denominator)

    def tree(self, t: tuple, squares: bool = False) -> tuple[str, int]:
        """The text and how tightly it binds. `squares`: directly inside a max or min of two squares."""
        kind, rng = t[0], self.rng
        if kind == "n":
            return str(t[1]), ATOM
        if kind == "v":
            return t[1], ATOM
        if kind == "sum":
            return self.sum(t[1])
        if kind == "prod":
            pair = [self.at(PRODUCT, *self.tree(a)) for a in t[1:]]
            rng.shuffle(pair)
            return self.op("*").join(pair), PRODUCT
        if kind == "sq":
            text, own = self.tree(t[1])
            text = self.at(ATOM, text, own)
            if not squares and len(text) < 30 and rng.random() < 0.3:
                return text + self.op("*") + text, PRODUCT
            return text + "^2", POWER
        inside = kind != "abs" and all(a[0] == "sq" for a in t[1:])
        args = [self.tree(a, inside)[0] for a in t[1:]]
        rng.shuffle(args)
        return f"{kind}({(',' + self.gap()).join(args)})", ATOM

    def sum(self, terms: list) -> tuple[str, int]:
        rng, terms = self.rng, list(terms)
        rng.shuffle(terms)
        if len(terms) == 1 and terms[0][0] == 1:
            return self.tree(terms[0][1])
        common = rng.choice([1, 1, 1, HALF, Q(1, 4)]) if len(terms) > 1 else 1
        if common != 1 and all((c / common).denominator <= 40 for c, _ in terms):
            inner = self.signed([(c / common, a) for c, a in terms])
            return self.number(common) + self.op("*") + f"({inner})" if rng.random() < 0.5 else (
                f"({inner})" + self.op("/") + self.divisor(int(1 / common))), PRODUCT
        text = self.signed(terms)
        return text, PRODUCT if len(terms) == 1 and terms[0][0] > 0 else SUM

    def signed(self, terms: list) -> str:
        out = ""
        for i, (c, a) in enumerate(terms):
            body = self.scaled(abs(c), a)
            out += ("-" if c < 0 else "") + body if i == 0 else self.op("-" if c < 0 else "+") + body
        return out


# ---------------------------------------------------------------- checks

class Bad(Exception):
    """A generated string does not have the property it was built for."""


def check_monotone(text: str) -> None:
    """Both directions on the grid of quarters in [-4, 4], from the final text."""
    tree = reader.read(text)
    rows = [[reader.value(tree, (a, b)) for b in GRID] for a in GRID]
    for i, a in enumerate(GRID):
        for j, b in enumerate(GRID):
            if i and rows[i][j] < rows[i - 1][j]:
                raise Bad(f"decreasing in uL between {GRID[i - 1]} and {a} at uR = {b}: {text}")
            if j and rows[i][j] > rows[i][j - 1]:
                raise Bad(f"increasing in uR between {GRID[j - 1]} and {b} at uL = {a}: {text}")


def check_same(text: str, plain_text: str) -> None:
    """The random spelling means what the fixed one means, at the states CHECK."""
    a, b = reader.read(text), reader.read(plain_text)
    for state in CHECK:
        if reader.value(a, state) != reader.value(b, state):
            raise Bad(f"spelling changed the value at {tuple(map(str, state))}: {text} against {plain_text}")


def fault(text: str) -> str | None:
    """A u with F(u, u) != u^2/2, or None if none of the tested ones shows it."""
    tree = reader.read(text)
    return next((str(u) for u in map(Q, (1, -1, 2, -2)) if reader.value(tree, (u, u)) != u * u / 2), None)


def generate(seed: str, per_size: int = 40, bad: int = 20) -> list[dict]:
    rng, rows = random.Random(f"unseen-fluxes {seed}"), []

    def row(kind: str, size: int, tree: tuple, blocks: list[str]) -> None:
        text = Speller(rng).tree(tree)[0]
        check_same(text, plain(tree))
        u = fault(text)
        if (u is None) == (kind == "I"):
            raise Bad(f"kind {kind}, but F(u, u) = u^2/2 {'holds' if u is None else 'fails'} at the tested u: {text}")
        if kind in "MS":
            check_monotone(text)
        rows.append({"name": f"{'I' if kind == 'I' else 'B'}{len(rows) + 1:03}", "source": f"generate.py, seed {seed}",
                     "author": "generator", "flux": text, "kind": kind, "size": size, "blocks": blocks}
                    | ({"fails_at": u} if u else {}))

    for size in SIZES:
        both = -(-per_size * 3 // 5)                                # monotone by construction, S included
        squares = -(-both * 3 // 8)
        for i in range(per_size):
            kind = "S" if i < squares else "M" if i < both else "F"
            row(kind, size, *(free(rng, size) if kind == "F" else monotone(rng, size, kind == "S")))
    for i in range(bad):
        row("I", 0, *inconsistent(rng, i))
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("--seed", required=True)
    p.add_argument("--per-size", type=int, default=40)
    p.add_argument("--inconsistent", type=int, default=20)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    a.out.write_text(json.dumps(generate(a.seed, a.per_size, a.inconsistent), indent=1) + "\n")
    print(f"{a.out}: written")
