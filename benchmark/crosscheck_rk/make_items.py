"""Build the shared item set of the rk_box / second-method cross-check (development, not a result).

    uv run python benchmark/crosscheck_rk/make_items.py      # writes items.jsonl and tableaux.json here

Standard library only. Deterministic: every random choice comes from random.Random(f"{SEED}:<tableau>:<variant>:<op>").

THE TABLEAUX (`TABLEAUX`): each is defined exactly. Rational entries are Fractions; an irrational entry is an element
a + b*sqrt(2) of Q(sqrt 2), kept as the pair (a, b), so its rounding is done exactly (`Q2`, `round_places`), never
through a float. Known order = the order of the exact method (textbook). SSPRK(5,4) has no closed form we can write
exactly (its coefficients are roots of a polynomial system), so it is skipped as a Butcher tableau and appears only
as the Shu-Osher items below (as stored in ssp.py and as printed).

THE ITEMS (one JSON line each; `id` names it):
* exact:  the exact tableau, entries "p/q" (rational tableaux only; an irrational tableau has no exact text, counted
  under not_applicable);
* round:  copies rounded half-even to 6, 10 and 15 places after the point, in two variants:
  (i)  every entry a decimal, including the zeros on and above the diagonal ("0.000000");
  (ii) the structural entries 0, 1/2 and 1 written exactly ("0", "1/2", "1"), every other entry a decimal;
* mutants of the 15-place copies, both variants, 3 per tableau per variant per operator (seeded): typo3 / typo8 /
  typo12 (the digit at place k after the point replaced by another digit), transpose (two adjacent, different
  digits after the point swapped), scale (one nonzero entry times (1 + 10^-6), rounded back to 15 places). Only
  decimal entries of A strictly below the diagonal and of b are mutated (the entries on and above the diagonal are
  structure, not coefficients). A tableau with fewer than 3 eligible entries gets fewer mutants: the shortfall is
  counted in tableaux.json["not_applicable"], never skipped silently;
* properties: order p for p = known order, known order + 1 (<= 5) and known order - 1 (>= 1);
* Shu-Osher items (form "shu_osher"): SSPRK(3,3) and SSPRK(2,2) exact; SSPRK(3,3) with 12-place decimals, integers
  written "1"/"0" (so) and "1.0"/"0.0" (sow); the same with the beta[3][2] typo of the second method's self-test
  (4th place +1: 0.666666666667 -> 0.666766666667); ssp.py's SSPRK(5,4) as stored (alpha[5][4] = ...268) and as
  printed (...269), copied here verbatim. Order properties as above and the SSP coefficient: "1" for SSPRK(2,2)
  and (3,3), "1.508" (as the sources print it) for SSPRK(5,4).

No verdict is stored here. `known_order` is the key only for exact and rounded items; for mutants there is no key
(the cross-check measures agreement).
"""

from __future__ import annotations

import json
import random
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261202
DIGITS = (6, 10, 15)
TYPO_PLACES = (3, 8, 12)
OPERATORS = ("typo3", "typo8", "typo12", "transpose", "scale")
PER_OPERATOR = 3
STRUCTURAL = (F(0), F(1, 2), F(1))


# ---------------------------------------------------------------- exact arithmetic in Q(sqrt 2)

class Q2:
    """a + b*sqrt(2) with a, b rational."""

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(self, o):
        o = _q(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __sub__(self, o):
        return self + (-_q(o))

    def __rsub__(self, o):
        return _q(o) - self

    def __mul__(self, o):
        o = _q(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = _q(o)
        n = o.a * o.a - 2 * o.b * o.b
        return self * Q2(o.a / n, -o.b / n)

    def sign(self) -> int:
        a, b = self.a, self.b
        sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
        if sa == sb or sb == 0:
            return sa if sa else sb
        if sa == 0:
            return sb
        d = a * a - 2 * b * b          # |a| vs |b| sqrt2
        return sa if d > 0 else sb      # d == 0 impossible for b != 0 (sqrt 2 irrational)

    def cmp(self, x) -> int:
        return (self - x).sign()

    def rational(self):
        return self.a if self.b == 0 else None

    def json(self):
        return [str(self.a), str(self.b)]


def _q(x):
    return x if isinstance(x, Q2) else Q2(x)


SQ2 = Q2(0, 1)


def floor_q2(x: Q2) -> int:
    """floor(x), exactly."""
    r = x.rational()
    if r is not None:
        return r.numerator // r.denominator
    # an approximation, then exact correction
    import math
    approx = x.a + x.b * F(math.isqrt(2 * 10 ** 60), 10 ** 30)
    n = approx.numerator // approx.denominator
    while x.cmp(n) < 0:
        n -= 1
    while x.cmp(n + 1) >= 0:
        n += 1
    return n


def round_places(x, d: int) -> str:
    """x rounded half-even to d places after the point, as text with exactly d places (exact)."""
    y = _q(x) * (10 ** d)
    n = floor_q2(y)
    frac = y - n                        # in [0, 1)
    c = frac.cmp(F(1, 2))
    if c > 0 or (c == 0 and n % 2 == 1):
        n += 1
    sign = "-" if n < 0 else ""
    ip, fp = divmod(abs(n), 10 ** d)
    return f"{sign}{ip}.{str(fp).zfill(d)}"


# ---------------------------------------------------------------- the exact tableaux

def _b(A, b):
    return {"A": [[_q(x) for x in row] for row in A], "b": [_q(x) for x in b]}


h, t, q = F(1, 2), F(1, 3), F(1, 4)
TABLEAUX = {
    "euler": dict(known_order=1, ref="forward Euler", **_b([[0]], [1])),
    "midpoint": dict(known_order=2, ref="explicit midpoint", **_b([[0, 0], [h, 0]], [0, 1])),
    "heun": dict(known_order=2, ref="Heun (explicit trapezoid)", **_b([[0, 0], [1, 0]], [h, h])),
    "ralston2": dict(known_order=2, ref="Ralston, 2 stages (a21 = 2/3)",
                     **_b([[0, 0], [F(2, 3), 0]], [q, F(3, 4)])),
    "ralston3": dict(known_order=3, ref="Ralston, 3 stages",
                     **_b([[0, 0, 0], [h, 0, 0], [0, F(3, 4), 0]], [F(2, 9), t, F(4, 9)])),
    "kutta3": dict(known_order=3, ref="Kutta's third-order method",
                   **_b([[0, 0, 0], [h, 0, 0], [-1, 2, 0]], [F(1, 6), F(2, 3), F(1, 6)])),
    "ssprk33": dict(known_order=3, ref="SSPRK(3,3), Butcher form",
                    **_b([[0, 0, 0], [1, 0, 0], [q, q, 0]], [F(1, 6), F(1, 6), F(2, 3)])),
    "rk4": dict(known_order=4, ref="classical RK4",
                **_b([[0, 0, 0, 0], [h, 0, 0, 0], [0, h, 0, 0], [0, 0, 1, 0]], [F(1, 6), t, t, F(1, 6)])),
    "rk38": dict(known_order=4, ref="Kutta's 3/8 rule",
                 **_b([[0, 0, 0, 0], [t, 0, 0, 0], [-t, 1, 0, 0], [1, -1, 1, 0]],
                      [F(1, 8), F(3, 8), F(3, 8), F(1, 8)])),
    "gill": dict(known_order=4, ref="Gill's method (entries in Q(sqrt 2))",
                 **_b([[0, 0, 0, 0], [h, 0, 0, 0], [(SQ2 - 1) / 2, (2 - SQ2) / 2, 0, 0],
                       [0, -SQ2 / 2, 1 + SQ2 / 2, 0]],
                      [F(1, 6), (2 - SQ2) / 6, (2 + SQ2) / 6, F(1, 6)])),
    "sqrt2rk2": dict(known_order=2, ref="2 stages, a21 = sqrt(2)/2, b = (1 - sqrt(2)/2, sqrt(2)/2)",
                     **_b([[0, 0], [SQ2 / 2, 0]], [1 - SQ2 / 2, SQ2 / 2])),
}
NOT_DEFINED = {"ssprk54": "SSPRK(5,4) has no closed form we can write exactly; only its Shu-Osher items "
                          "(as stored, as printed) are in the set"}


def exact_text(x: Q2) -> str | None:
    r = x.rational()
    return None if r is None else (str(r.numerator) if r.denominator == 1 else f"{r.numerator}/{r.denominator}")


def rounded(tab, d: int, variant: str) -> dict:
    s = len(tab["b"])

    def w(x, on_or_above=False):
        if variant == "ii" and x.rational() is not None and x.rational() in STRUCTURAL:
            return exact_text(x)
        return round_places(x, d)

    A = [[w(tab["A"][i][j], j >= i) for j in range(s)] for i in range(s)]
    return {"A": A, "b": [w(x) for x in tab["b"]]}


# ---------------------------------------------------------------- mutants

def _positions(raw):
    s = len(raw["b"])
    out = [("A", i, j) for i in range(s) for j in range(i)] + [("b", i, None) for i in range(s)]
    return [p for p in out if "." in _get(raw, p)]


def _get(raw, p):
    k, i, j = p
    return raw["A"][i][j] if k == "A" else raw["b"][i]


def _set(raw, p, v):
    k, i, j = p
    new = json.loads(json.dumps(raw))
    if k == "A":
        new["A"][i][j] = v
    else:
        new["b"][i] = v
    return new


def _pname(p):
    k, i, j = p
    return f"A[{i + 1}][{j + 1}]" if k == "A" else f"b[{i + 1}]"


def mutate(raw, op, rng):
    """Up to PER_OPERATOR mutants of `raw` under operator op: [(new raw, record)], and the shortfall."""
    cands = []
    for p in _positions(raw):
        txt = _get(raw, p)
        frac = txt.split(".")[1]
        if op.startswith("typo"):
            k = int(op[4:])
            if len(frac) >= k:
                cands.append(p)
        elif op == "transpose":
            if any(frac[j] != frac[j + 1] for j in range(len(frac) - 1)):
                cands.append(p)
        elif op == "scale":
            if F(txt) != 0 and round_places(F(txt) * (1 + F(1, 10 ** 6)), len(frac)) != txt:
                cands.append(p)
    chosen = rng.sample(cands, min(PER_OPERATOR, len(cands)))
    out = []
    for p in chosen:
        txt = _get(raw, p)
        ip, frac = txt.split(".")
        if op.startswith("typo"):
            k = int(op[4:])
            old = frac[k - 1]
            new_digit = rng.choice([c for c in "0123456789" if c != old])
            frac2 = frac[:k - 1] + new_digit + frac[k:]
            new = f"{ip}.{frac2}"
        elif op == "transpose":
            js = [j for j in range(len(frac) - 1) if frac[j] != frac[j + 1]]
            j = rng.choice(js)
            frac2 = frac[:j] + frac[j + 1] + frac[j] + frac[j + 2:]
            new = f"{ip}.{frac2}"
        else:
            new = round_places(F(txt) * (1 + F(1, 10 ** 6)), len(frac))
        out.append((_set(raw, p, new), {"entry": _pname(p), "from": txt, "to": new}))
    return out, PER_OPERATOR - len(chosen)


# ---------------------------------------------------------------- Shu-Osher items

SO_SSP33 = {"alpha": [["1"], ["3/4", "1/4"], ["1/3", "0", "2/3"]],
            "beta": [["1"], ["0", "1/4"], ["0", "0", "2/3"]]}
SO_SSP22 = {"alpha": [["1"], ["1/2", "1/2"]], "beta": [["1"], ["0", "1/2"]]}
# physverify/schemes/ssp.py METHODS["ssprk54"], copied verbatim (tests/test_crosscheck_rk.py checks the copy)
SO_SSP54_STORED = {
    "alpha": [["1"],
              ["0.444370493651235", "0.555629506348765"],
              ["0.620101851488403", "0", "0.379898148511597"],
              ["0.178079954393132", "0", "0", "0.821920045606868"],
              ["0", "0", "0.517231671970585", "0.096059710526147", "0.386708617503268"]],
    "beta": [["0.391752226571890"],
             ["0", "0.368410593050371"],
             ["0", "0", "0.251891774271694"],
             ["0", "0", "0", "0.544974750228521"],
             ["0", "0", "0", "0.063692468666290", "0.226007483236906"]]}


def so_decimal(so, ints_as_decimals: bool):
    """The second method's self-test encoding: non-terminating entries rounded to 12 places, terminating ones
    with their own digits (3/4 -> 0.75), integers "1"/"0" or "1.0"/"0.0"."""
    def enc(text):
        x = F(text)
        if x.denominator == 1:
            return f"{x.numerator}.0" if ints_as_decimals else str(x.numerator)
        d = x.denominator
        for pr in (2, 5):
            while d % pr == 0:
                d //= pr
        if d != 1:
            return round_places(x, 12)
        k = 1
        while (x * 10 ** k).denominator != 1:
            k += 1
        return round_places(x, k)
    return {"alpha": [[enc(v) for v in r] for r in so["alpha"]], "beta": [[enc(v) for v in r] for r in so["beta"]]}


def typo4(text):
    i = text.index(".") + 4
    return text[:i] + str((int(text[i]) + 1) % 10) + text[i + 1:]


def so_items():
    out = []

    def add(name, so, known, variant, note, ssp):
        for p in (known - 1, known, known + 1):
            if 1 <= p <= 5:
                out.append({"id": f"so/{name}/p{p}", "form": "shu_osher", "source": name, "variant": variant,
                            "digits": None, "operator": "none", "mutation": None, "property": {"order": p},
                            "known_order": known if variant == "exact" else None, "stages": len(so["alpha"]),
                            "raw": so, "note": note})
        out.append({"id": f"so/{name}/ssp", "form": "shu_osher", "source": name, "variant": variant, "digits": None,
                    "operator": "none", "mutation": None, "property": {"ssp_coefficient": ssp},
                    "known_order": None, "stages": len(so["alpha"]), "raw": so, "note": note})

    add("ssprk33_exact", SO_SSP33, 3, "exact", "SSPRK(3,3), exact", "1")
    add("ssprk22_exact", SO_SSP22, 2, "exact", "SSPRK(2,2), exact", "1")
    d = so_decimal(SO_SSP33, False)
    add("ssprk33_d12", d, 3, "so", "SSPRK(3,3), 12-place decimals, integers written 1/0", "1")
    dw = so_decimal(SO_SSP33, True)
    add("ssprk33_d12w", dw, 3, "sow", "SSPRK(3,3), 12-place decimals, integers written 1.0/0.0", "1")
    for nm, base, var in (("ssprk33_d12_typo", d, "so"), ("ssprk33_d12w_typo", dw, "sow")):
        tb = json.loads(json.dumps(base))
        tb["beta"][2][2] = typo4(tb["beta"][2][2])
        add(nm, tb, 3, var, f"SSPRK(3,3) 12-place decimals with the beta[3][2] typo {base['beta'][2][2]} -> "
            f"{tb['beta'][2][2]}" + (" (integers written 1.0/0.0: the required item)" if var == "sow" else ""), "1")
    add("ssprk54_stored", SO_SSP54_STORED, 4, "so", "ssp.py METHODS['ssprk54'] as stored (alpha[5][4] ...268)",
        "1.508")
    pr = json.loads(json.dumps(SO_SSP54_STORED))
    pr["alpha"][4][4] = "0.386708617503269"
    add("ssprk54_printed", pr, 4, "so", "SSPRK(5,4) with the printed alpha[5][4] ...269 (row sum 1 + 1e-15)",
        "1.508")
    for it in out:          # SSPRK(5,4): the known order is not a key (see benchmark/ssp54_source_check.md)
        if it["source"].startswith("ssprk54"):
            it["known_order"] = None
    return out


# ---------------------------------------------------------------- build

def butcher_items():
    items, na = [], []

    def props(known):
        return [p for p in (known - 1, known, known + 1) if 1 <= p <= 5]

    def add(name, tab, variant, digits, op, mut, raw, k):
        for p in props(tab["known_order"]):
            tag = name + "/" + ("exact" if variant == "exact" else f"r{digits}/{variant}")
            if op not in ("none", "round"):
                tag += f"/{op}#{k}"
            items.append({"id": f"{tag}/p{p}", "form": "butcher", "source": name, "variant": variant,
                          "digits": digits, "operator": op, "mutation": mut, "property": {"order": p},
                          "known_order": tab["known_order"] if op in ("none", "round") else None,
                          "stages": len(tab["b"]), "raw": raw})

    for name, tab in TABLEAUX.items():
        s = len(tab["b"])
        ex = [[exact_text(tab["A"][i][j]) for j in range(s)] for i in range(s)]
        exb = [exact_text(x) for x in tab["b"]]
        if all(v is not None for v in exb) and all(v is not None for r in ex for v in r):
            add(name, tab, "exact", None, "none", None, {"A": ex, "b": exb}, 0)
        else:
            na.append({"tableau": name, "what": "exact item", "why": "irrational entries have no exact text"})
        for d in DIGITS:
            for v in ("i", "ii"):
                raw = rounded(tab, d, v)
                add(name, tab, v, d, "round", None, raw, 0)
                if d != 15:
                    continue
                for op in OPERATORS:
                    rng = random.Random(f"{SEED}:{name}:{v}:{op}")
                    muts, short = mutate(raw, op, rng)
                    for k, (mraw, rec) in enumerate(muts):
                        add(name, tab, v, d, op, rec, mraw, k)
                    if short:
                        na.append({"tableau": name, "what": f"{op} mutants, variant ({v})", "missing": short,
                                   "why": "fewer than 3 eligible decimal entries"})
    return items, na


def main():
    items, na = butcher_items()
    items += so_items()
    ids = [it["id"] for it in items]
    assert len(ids) == len(set(ids)), "duplicate item ids"
    with open(HERE / "items.jsonl", "w") as fh:
        for it in items:
            fh.write(json.dumps(it, sort_keys=True) + "\n")
    tabs = {name: {"known_order": t["known_order"], "stages": len(t["b"]), "ref": t["ref"],
                   "A": [[x.json() for x in r] for r in t["A"]], "b": [x.json() for x in t["b"]]}
            for name, t in TABLEAUX.items()}
    meta = {"seed": SEED, "digits": DIGITS, "typo_places": TYPO_PLACES, "operators": OPERATORS,
            "per_operator": PER_OPERATOR, "entry_format": "[a, b] means a + b*sqrt(2), a and b rationals",
            "tableaux": tabs, "not_defined": NOT_DEFINED, "not_applicable": na, "n_items": len(items)}
    (HERE / "tableaux.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print(f"{len(items)} items; not applicable: {sum(x.get('missing', 1) for x in na)} "
          f"({len(na)} records)")


if __name__ == "__main__":
    main()
