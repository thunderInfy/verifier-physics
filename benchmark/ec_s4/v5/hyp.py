"""v5 S2b: the hypothesis of a VERIFIED-UNDER, extracted from the typed IR (prereg 20261212T120849Z, parts 2-4, 6).

When v4's claim proves on some paths of a key's IR and fails on others, the hypothesis H is, per reading (direction
x check) with a failing path, the conjunction over its failing paths of the negation of that path's branch condition
(the conjunction of its branch literals: the real comparisons the IR makes, true or false on the path). H is stated
exactly on the flux inputs: each literal compares two rational functions of the input atoms (rho_S, w<i>_S, p_S,
u_S, G, n<i>), Float64 literals as their exact binary values. Rounding is outside the claim.

Refused (the extraction gives no hypothesis, with the reason):
  - a literal of a failing path that is not a rational function of the input atoms with integer exponents (a log,
    sqrt, helper or opaque atom, a half-integer exponent): "[hypothesis not stated exactly]";
  - a failing path with no branch literal (its region is everything): "[hypothesis excludes everything]";
  - no point of v4's candidate set where a reading's H holds (exact evaluation): "[hypothesis region not shown
    nonempty]".

The only input is the proof (prove.prove_key(..., keep_ctx=True)): its paths and its translation context. There is
no table, argument or file that sets, replaces or drops a hypothesis or a literal (decision a2: a different region
for a key needs a new prereg entry). `lines` (the debuginfo export) only adds source stacks to the call sites.
"""
from __future__ import annotations

import re
from fractions import Fraction

import translate as T  # first: it puts v4/reader on sys.path

import ec_check as C  # noqa: E402
from ec_poly import rf_atoms  # noqa: E402
from ec_reader import SYSTEMS  # noqa: E402

INPUT_ATOM = re.compile(r"^(?:(?:rho|p|u|w\d+)_[LR]|G|n\d+)$")
NEGATE = {"<": ">=", "<=": ">", "==": "!=", "!=": "=="}
MAX_MIN_ATOMS = 16                 # the minimal form is computed over at most this many literals
VU_SENTENCE = ("VERIFIED-UNDER is not VERIFIED: the claim is proved only where the hypothesis holds. The excluded "
               "region is a path the code really executes (Julia's own IR branches into it); what the code computes "
               "there is not checked.")
LOG_MEAN_SENTENCE = ("Here it is the log-mean series branch, taken when f2 < 1e-4 (exactly the Float64 value of "
                     "1e-4): nearly equal left and right states, i.e. smooth flow, arguably the most common regime.")
COUNT_SENTENCE = ("hypothesis excludes the region of the failing paths (for the log mean: its series branch, nearly "
                  "equal states, the common case in smooth flow); what the code computes there is NOT checked")


class NoHypothesis(Exception):
    def __init__(self, reason: str, detail: str):
        super().__init__(f"{reason} {detail}")
        self.reason, self.detail = reason, detail


# ------------------------------------------------------------------------------------------------ exact values
def _exact_rf(rf) -> str | None:
    """None when rf is a rational function of input atoms with integer exponents, else why not."""
    bad = sorted(a for a in rf_atoms(rf) if not INPUT_ATOM.match(a))
    if bad:
        return f"atoms {bad} are not flux inputs"
    monos = list(rf.num)
    for k in rf.den:
        monos += [m for m, _ in k]
    if any(Fraction(e).denominator != 1 for m in monos for _, e in m):
        return "a non-integer exponent (a square root)"
    return None


def eval_poly(p, pt: dict) -> Fraction:
    s = Fraction(0)
    for m, c in p.items():
        t = Fraction(c)
        for a, e in m:
            t *= Fraction(pt[a]) ** int(e)
        s += t
    return s


def eval_rf(rf, pt: dict):
    """The exact value of rf at pt, or None where a denominator factor vanishes or an atom is missing."""
    try:
        den = Fraction(1)
        for k, e in rf.den.items():
            v = eval_poly(dict(k), pt)
            if v == 0:
                return None
            den *= v ** e
        return eval_poly(rf.num, pt) / den
    except (KeyError, ZeroDivisionError):
        return None


def holds(op: str, x: Fraction, y: Fraction) -> bool:
    return {"<": x < y, "<=": x <= y, "==": x == y, "!=": x != y}[op]


# ------------------------------------------------------------------------------------------------ text
def _mono_text(m) -> str:
    return "*".join(a if e == 1 else f"{a}^{e}" for a, e in m)


def poly_text(p) -> str:
    if not p:
        return "0"
    terms = []
    for m, c in sorted(p.items(), key=lambda kv: (-sum(abs(e) for _, e in kv[0]), kv[0])):
        mt = _mono_text(m)
        c = Fraction(c)
        sign = "-" if c < 0 else "+"
        c = abs(c)
        body = (mt if c == 1 else f"{c}*{mt}") if mt else str(c)
        terms.append((sign, body))
    out = ("-" if terms[0][0] == "-" else "") + terms[0][1]
    for s, b in terms[1:]:
        out += f" {s} {b}"
    return out


def rf_text(rf) -> str:
    num = poly_text(rf.num)
    if not rf.den:
        return num
    den = " * ".join(f"({poly_text(dict(k))})" + (f"^{e}" if e != 1 else "") for k, e in sorted(
        rf.den.items(), key=lambda kv: poly_text(dict(kv[0]))))
    return f"({num}) / ({den})"


def side_text(ctx: T.Ctx, node: int) -> str:
    rf = ctx.sc[node].rf
    v = rf.const_value()
    if v is not None:
        v = Fraction(v)
        if v.denominator & (v.denominator - 1) == 0:          # dyadic: a Float64 literal's exact value
            return T.exact_decimal(v)
        return str(v)
    return rf_text(rf)


# ------------------------------------------------------------------------------------------------ call sites
def _frames(lines: dict | None, method: str, stmt: int):
    if not lines:
        return None
    m = lines.get("methods", {}).get(method)
    if m is None:
        return None
    st = m.get(str(stmt))
    return st


def call_site(loc: dict, targets: dict, lines: dict | None) -> dict:
    method = loc["method"]
    stmt = int(loc["cmp"].rsplit(" ", 1)[1])
    key = "ROOT" if method == "ROOT" else targets.get(method, method)
    frames = _frames(lines, key, stmt)
    return {"method": method, "statement": loc["cmp"], "branch": loc["branch"], "ir": loc["ir"],
            "source": frames if frames is not None else "IR statement only (no line export for this statement)"}


def site_text(cs: dict) -> str:
    src = cs["source"]
    if isinstance(src, list):
        src = " <- ".join(f"{f[0]} at {f[1]}:{f[2]}" for f in reversed(src)) or "no source frame"
    return f"{cs['statement']} `{cs['ir']}` (branch {cs['branch']}); source: {src}"


# ------------------------------------------------------------------------------------------------ minimal form
def _cube_text(cube, lits) -> str:
    return " and ".join(lits[i]["text"] if v else lits[i]["negated_text"] for i, v in sorted(cube.items()))


def minimal_form(n: int, excluded: list[dict]):
    """H = not (union of the cubes in `excluded`) over n boolean literals, as a list of cubes (dicts i -> bool) whose
    union is exactly H's points (prime implicants, greedy cover). None if n > MAX_MIN_ATOMS."""
    if n > MAX_MIN_ATOMS:
        return None
    sat = [a for a in range(2 ** n)
           if not any(all(((a >> i) & 1) == v for i, v in c.items()) for c in excluded)]
    if not sat:
        return []
    # Quine-McCluskey: terms as (value bits, care mask)
    full = (1 << n) - 1
    terms = {(a, full) for a in sat}
    primes = set()
    while terms:
        nxt, used = set(), set()
        tl = sorted(terms)
        for i, (v1, m1) in enumerate(tl):
            for v2, m2 in tl[i + 1:]:
                if m1 != m2:
                    continue
                d = (v1 ^ v2) & m1
                if d and d & (d - 1) == 0:
                    nxt.add((v1 & ~d, m1 & ~d))
                    used |= {(v1, m1), (v2, m2)}
        primes |= terms - used
        terms = nxt
    cover, left = [], set(sat)
    for v, m in sorted(primes, key=lambda t: (bin(t[1]).count("1"), t)):
        pts = {a for a in left if (a & m) == (v & m)}
        if pts:
            cover.append((v, m))
            left -= pts
    return [{i: bool((v >> i) & 1) for i in range(n) if (m >> i) & 1} for v, m in cover]


# ------------------------------------------------------------------------------------------------ extraction
def _point_in(cube_lits: list, pt: dict, ctx: T.Ctx):
    """True / False if the conjunction of (literal, truth) holds at pt exactly; None if undecided there."""
    for lit, truth in cube_lits:
        a, b = eval_rf(ctx.sc[lit["a"]].rf, pt), eval_rf(ctx.sc[lit["b"]].rf, pt)
        if a is None or b is None:
            return None
        if holds(lit["op"], a, b) != truth:
            return False
    return True


def reading_holds(rh: dict, pt: dict, ctx: T.Ctx):
    """H of one reading at pt: True / False, or None when some literal cannot be decided there."""
    out = True
    for path in rh["excluded_paths"]:
        r = _point_in([(rh["literals"][i], v) for i, v in path.items()], pt, ctx)
        if r is None:
            return None
        if r:
            out = False
    return out


def extract(proof: dict, lines: dict | None = None) -> dict:
    """The hypothesis of a key whose claim proves on some paths and fails on others. Raises NoHypothesis."""
    ctx = proof["_ctx"]
    kind, d = SYSTEMS[proof["system"]]
    readings = []
    for rd in proof["readings"]:
        failing = [p for p in rd["paths"] if not p["proved"]]
        if not failing:
            continue
        lits, index, excluded = [], {}, []
        for p in failing:
            if not p["conds"]:
                raise NoHypothesis("[hypothesis excludes everything]",
                                   f"a failing path with no branch condition ({rd['direction']}, {rd['check']})")
            cube = {}
            for c in p["conds"]:
                for node in (c["a"], c["b"]):
                    why = _exact_rf(ctx.sc[node].rf)
                    if why:
                        raise NoHypothesis("[hypothesis not stated exactly]",
                                           f"{c['loc']['cmp'] if c['loc'] else '?'}: {why}")
                k = (c["ir_op"], c["a"], c["b"])
                if k not in index:
                    index[k] = len(lits)
                    at, bt = side_text(ctx, c["a"]), side_text(ctx, c["b"])
                    lits.append({"op": c["op"], "a": c["a"], "b": c["b"], "ir_op": c["ir_op"],
                                 "text": f"{at} {c['op']} {bt}",
                                 "negated_text": f"{at} {NEGATE[c['op']]} {bt}",
                                 "sites": []})
                lit = lits[index[k]]
                if c["loc"]:
                    cs = call_site(c["loc"], proof.get("method_targets", {}), lines)
                    if cs not in lit["sites"]:
                        lit["sites"].append(cs)
                if index[k] in cube and cube[index[k]] != c["truth"]:
                    cube = None             # contradictory literals: an empty region, nothing to exclude
                    break
                cube[index[k]] = c["truth"]
            if cube is not None:
                excluded.append(cube)
        rh = {"direction": rd["direction"], "check": rd["check"], "literals": lits, "excluded_paths": excluded,
              "proved_paths": [{index[(c["ir_op"], c["a"], c["b"])]: c["truth"] for c in p["conds"]
                                if (c["ir_op"], c["a"], c["b"]) in index}
                               for p in rd["paths"] if p["proved"]]}
        rh["verbatim"] = " and ".join("not (" + (" and ".join(
            lits[i]["text"] if v else f"not ({lits[i]['text']})" for i, v in sorted(cube.items())) or "true") + ")"
            for cube in excluded) or "true"
        mf = minimal_form(len(lits), excluded)
        rh["minimal"] = None if mf is None else (" or ".join(f"({_cube_text(c, lits)})" if len(mf) > 1 else
                                                             _cube_text(c, lits) for c in mf) or "false")
        if mf == []:
            raise NoHypothesis("[hypothesis excludes everything]",
                               f"the failing paths of ({rd['direction']}, {rd['check']}) cover every assignment")
        readings.append(rh)
    if not readings:
        raise NoHypothesis("[no failing path]", "every path is proved")
    # nonempty (decision a4), on v4's candidate points, exactly
    cands = C.all_candidates(kind, d, proof["direction"] == "normal")
    for rh in readings:
        inside = outside = undecided = 0
        first_in = first_out = None
        for pas, i, gamma, pt in cands:
            r = reading_holds(rh, pt, ctx)
            if r is None:
                undecided += 1
            elif r:
                inside += 1
                first_in = first_in or {"pass": pas, "index": i, "gamma": str(gamma)}
            else:
                outside += 1
                first_out = first_out or {"pass": pas, "index": i, "gamma": str(gamma)}
        rh["candidates"] = {"in_H": inside, "excluded": outside, "undecided": undecided, "first_in_H": first_in,
                            "first_excluded": first_out}
        if not inside:
            raise NoHypothesis("[hypothesis region not shown nonempty]",
                               f"no candidate point satisfies H of ({rh['direction']}, {rh['check']})")
    frames = [f for rh in readings for lit in rh["literals"] for s in lit["sites"]
              if isinstance(s["source"], list) for f in s["source"]]
    log_mean = any(re.search(r"\b(?:inv_)?ln_mean\b", str(f[0])) for f in frames)
    return {"readings": readings, "log_mean_series": log_mean,
            "sentences": [VU_SENTENCE] + ([LOG_MEAN_SENTENCE] if log_mean else [])}


def text(h: dict) -> list[str]:
    """The hypothesis as printed in every verdict that carries it."""
    out = []
    for rh in h["readings"]:
        out.append(f"reading (direction {rh['direction']}, {rh['check']}): H = {rh['verbatim']}")
        if rh["minimal"] is not None and rh["minimal"] != rh["verbatim"]:
            out.append(f"  equivalently (boolean minimisation over the literals): {rh['minimal']}")
        for k, lit in enumerate(rh["literals"], 1):
            out.append(f"  literal {k}: {lit['text']}")
            for s in lit["sites"]:
                out.append(f"    at {site_text(s)}")
        c = rh["candidates"]
        out.append(f"  v4 candidate points: {c['in_H']} in H, {c['excluded']} excluded, {c['undecided']} undecided")
    return out + h["sentences"]
