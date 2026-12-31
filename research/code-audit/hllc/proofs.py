"""The proofs of `judge.py`. Each function returns {path: (proved, reason)} for one property and one direction.

A proof covers all admissible states of the path (rule 2): SL and SR are free, SL = uL - dL and SR = uR + dR with dL, dR > 0,
S* is a free number between them (condition G) wherever the code uses the textbook S*. What the code's own speeds satisfy
is proved apart, on the estimator. "Not proved" is never a verdict against the code.
"""
from math import lcm

import clock
import reals as R
from reading import component, inputs, nodes_of
from textbook import T

GEN = R.G
TERMS = 8  # on the estimator longer values get a letter of their own
CLOCK = {"path": None, "end": None}  # seconds for one path; the moment the whole property must stop (clock.End)
GRACE = 5  # seconds after which work outside the paths is stopped too


class Late(Exception):
    """A limit of time or memory was reached."""


def alarm(seconds, what):
    """seconds, what: of the CPU limit and of the clock limit."""
    for k in (0, 1):
        clock.ring(k, seconds[k], lambda k=k: Late(clock.late(k, what[k])))


def grace(seconds):
    """What is left on the two clocks, with GRACE CPU seconds more and the same factor for the clock behind them."""
    return seconds[0] + GRACE, seconds[1] + clock.FACTOR * GRACE


def in_time(prove, p):
    """prove(p) within the limit of a path and what is left of the limit of the property."""
    if CLOCK["path"] is None:
        return prove(p)
    left, path = CLOCK["end"].left(), (CLOCK["path"], clock.FACTOR * CLOCK["path"])
    for k in (0, 1):
        if left[k] <= 0:
            raise Late(clock.late(k, "the property", "reached before this path"))
    alarm([min(x) for x in zip(left, path)], [f"{y} s per path" if y < x else "the property" for x, y in zip(left, path)])
    try:
        return prove(p)
    finally:
        alarm(grace(CLOCK["end"].left()), ["the property"] * 2)


def setting(S, kind="any"):
    """kind: any (two states), equal (WL = WR), contact (equal pressure and normal velocity)."""
    made = S.setdefault("settings", {})
    if kind not in made:
        made[kind] = _setting(S, kind)
    return made[kind]


def _setting(S, kind):
    g = R.num(S["g"])
    WL = (GEN["rL"], GEN["uL"], GEN["vL"], GEN["rL"] * GEN["aL"]**2 / g)
    aR, uR = (GEN["aL"], GEN["uL"]) if kind == "equal" else (GEN["aR"], GEN["uL"] if kind == "contact" else GEN["uR"])
    rR = {"equal": GEN["rL"], "contact": GEN["rL"] * GEN["aL"]**2 / GEN["aR"]**2}.get(kind, GEN["rR"])
    WR = WL if kind == "equal" else (rR, uR, GEN["vR"], rR * aR**2 / g)
    return finish(S, {"kind": kind, "g": g, "WL": WL, "WR": WR, "aL": GEN["aL"], "aR": aR, "SL": WL[1] - GEN["dL"],
                      "SR": uR + GEN["dR"], "Ss": GEN["Ss"] if kind == "any" else GEN["uL"]})


def finish(S, s):
    s["cache"] = clock.Cache()
    s["env"] = inputs(S["map"]["entry"], s["WL"], s["WR"], S["axis"], s["g"], GEN["sh"] if S.get("anywhere") else R.F(0))
    room = 2 * (s["aL"] + s["aR"]) / (s["g"] - 1) - (s["WR"][1] - s["WL"][1])
    s["floor"] = above(S, s)
    s["novac"], s["vac"] = [(room, ">"), *s["floor"]], [(-room, ">="), *s["floor"]]
    s["G"] = [(s["Ss"] - s["SL"], ">"), (s["SR"] - s["Ss"], ">")]
    s["same"] = [(T.sstar(s["WL"], s["WR"], s["SL"], s["SR"]), s["Ss"])] if s["kind"] == "any" else []
    return s


def above(S, s):
    """No floor of rho or p acts at the two states."""
    fl = S["floors"]
    return [(W[k] - R.num(fl[n]), ">=") for W in (s["WL"], s["WR"]) for n, k in (("rho", 0), ("p", 3)) if n in fl]


def moved(S, s, state, speed):
    """The same setting at other states: state maps (rho, u, v, p), speed maps a velocity along the normal."""
    n = dict(s, WL=state(s["WL"]), WR=state(s["WR"]), SL=speed(s["SL"]), SR=speed(s["SR"]), Ss=speed(s["Ss"]))
    n["env"] = inputs(S["map"]["entry"], n["WL"], n["WR"], S["axis"], s["g"], R.F(0))
    n["same"] = [(T.sstar(n["WL"], n["WR"], n["SL"], n["SR"]), n["Ss"])] if s["kind"] == "any" else []
    n["floor"] = above(S, n)
    return n


def floored(S, ctx, s, facts):
    """The velocity floor acts at all these states."""
    f = S["floors"].get("u")
    if f is None:
        return False
    return any(R.impossible(ctx, facts, [(u - R.num(f), ">=")]) and R.impossible(ctx, facts, [(-u - R.num(f), ">=")])
               for W in (s["WL"], s["WR"]) for u in W[1:3])


def view(S, p, s, facts, env=None, same=(), terms=0):
    """[(values, facts)] of a path: the cases of its kinks, without those that no state reaches."""
    env = {**s["env"], **(env or {})}
    key = (terms, tuple(facts), tuple(sorted(env.items(), key=lambda x: x[0])), tuple(same))
    return [x for x in R.walk(R.context(terms), S["table"], p["conds"], nodes_of(p), env, facts, None, same,
                              cache=s["cache"].setdefault(key, {})) if not floored(S, x[0], s, x[2])]


def speeds_env(S, p, s):
    t = S["table"]
    return {t.nodes[x][1]: s[{"SL": "SL", "SR": "SR", "S*": "Ss"}[role]] for role, x in p["symbols"].items()}


def flux_view(S, p, s, facts):
    if p["route"] == "hllc" and "S*" in p["symbols"] and not S["sstar"][0]:
        raise R.Unproved(f"S* is not shown to be the textbook S*: {S['sstar'][1]}")
    return view(S, p, s, facts, speeds_env(S, p, s), s["same"])


def outside(ctx, facts, regions) -> bool:
    """No state satisfies the facts and lies outside every one of the closed regions."""
    def go(k, more):
        if R.impossible(ctx, facts, more):
            return True
        if k == len(regions):
            return False
        return all(go(k + 1, more + [(-x, ">")]) for x in regions[k])
    return go(0, [])


def equal(a, b):
    return all(x == y for x, y in zip(a, b, strict=True))


def per_path(paths, prove):
    out = {}
    for p in paths:
        try:
            out[p["k"]] = in_time(prove, p)
        except Late as e:
            out[p["k"]] = (False, clock.stopped(e) or str(e))
        except R.Undefined as e:
            out[p["k"]] = (False, f"undefined at every state: {e}")
        except R.Split:
            out[p["k"]] = (False, "an fmin, fmax or fabs may change its side")
        except R.Unproved as e:
            out[p["k"]] = (False, str(e))
        except Exception as e:
            out[p["k"]] = (False, clock.stopped(e) or f"stopped by {type(e).__name__}: {e}")
    return out


# ---------------------------------------------------------------- S* and the estimator

def sstar_status(S):
    """(True, how) if S* is the textbook S* of the SL and SR outputs, for all states. Only the plain identity is tried:
    the code's formula for S*, with the values of SL and SR replaced by free letters."""
    if all("S*" not in p["symbols"] for p in S["paths"]):
        return True, "S* is computed after the estimator: compared where it is used"
    s = setting(S)
    for e in S["est"]:
        if e["paths"] is None:
            return False, "the estimator was not read"
        done = set()
        for q in e["paths"]:
            L, X, M = q["role"]["SL"], q["role"]["SR"], q["role"]["S*"]
            if (L, X, M) in done:
                continue
            done.add((L, X, M))
            ctx = R.context()
            try:
                for v, _ in R.cases(ctx, S["table"], [M], s["env"], s["novac"], {L: s["SL"], X: s["SR"]}):
                    if v[M] != s["same"][0][0]:
                        return False, f"no identity on path {q['k']} of the estimator"
            except (R.Unproved, R.Undefined) as err:
                return False, f"path {q['k']} of the estimator: {err}"
    return True, "identity on every path of the estimator, with SL and SR free"


def est_view(S, e, q, s, facts):
    pre = {"conds": e["pre"] + q["conds"], "needs": q["needs"], "out": q["out"]}
    return view(S, pre, s, facts, terms=TERMS)


def on_estimator(S, s, prove):
    """prove(ctx, values, facts, path) -> reason it fails, or None, for every reading and path of the estimator."""
    out = {}
    for n, e in enumerate(S["est"]):
        if e["paths"] is None:
            return {"estimator": (False, "the estimator was not read")}

        def one(q):
            seen = est_view(S, e, q, s, s["novac"])
            for ctx, v, f in seen:
                if why := prove(ctx, v, f, q):
                    return False, why
            return True, "all states" if seen else "no state reaches it"
        for k, r in per_path(e["paths"], one).items():
            out[f"{n}.{k}"] = r
    return out or {"estimator": (False, "no path calls the estimator")}


def h8_equal(S):
    s = setting(S, "equal")

    def prove(ctx, v, f, q):
        for role, x in (("SL", v[q["role"]["SL"]] - (s["WL"][1] - s["aL"])),
                        ("SR", s["WL"][1] + s["aL"] - v[q["role"]["SR"]])):
            if not R.impossible(ctx, f, [(x, ">")]):
                return f"{role} is not shown to enclose the sound wave"
    return on_estimator(S, s, prove)


def order(S, both=True):
    """H14 by the lemma: SL <= u - a and SR >= u + a of both states (both=False: only of the own side, H8 (i))."""
    s = setting(S)

    def prove(ctx, v, f, q):
        for role, sign in (("SL", 1), ("SR", -1)):
            for side in "LR" if both else ("L" if role == "SL" else "R"):
                x = sign * (v[q["role"][role]] - s["W" + side][1]) + s["a" + side]
                if not R.impossible(ctx, f, [(x, ">")]):
                    return f"{role} is not shown to lie outside {'u-a' if sign > 0 else 'u+a'} of the {side} state"
    return on_estimator(S, s, prove)


def est_needs(S, ordered):
    """ordered: SL < uL and SR > uR are proved, so SL = uL - dL and SR = uR + dR may be used in what comes after them."""
    s, out = setting(S), {}
    for n, e in enumerate(S["est"]):
        if e["paths"] is None:
            return {"estimator": (False, "the estimator was not read")}

        def one(q):
            seen = est_view(S, e, q, s, s["novac"])
            left = [_needs(ctx, v, f, q["needs"]) for ctx, v, f in seen]
            if not any(left):
                return True, "no divisor is 0, no root or power of a negative number" if seen else "no state reaches it"
            L, X = q["role"]["SL"], q["role"]["SR"]
            if not ordered:
                return False, next(x for x in left if x)
            for ctx, v, f in seen:
                rest = [(k, n) for k, n in q["needs"] if _needs(ctx, v, f, [(k, n)])]
                for w, h in R.cases(ctx, S["table"], [n for _, n in rest], s["env"], f, {L: s["SL"], X: s["SR"]}):
                    if why := _needs(ctx, w, h, rest):
                        return False, why
            return True, "no divisor is 0, no root or power of a negative number, as SL < uL and SR > uR"
        for k, r in per_path(e["paths"], one).items():
            out[f"{n}.{k}"] = r
    return out or {"estimator": (False, "no path calls the estimator")}


def _needs(ctx, v, f, needs):
    for kind, n in needs:
        bad = {"nonzero": (v[n], "="), "nonneg": (-v[n], ">"), "positive": (-v[n], ">=")}[kind]
        tries = [bad, (v[n], ">="), (-v[n], ">=")] if kind == "nonzero" else [bad]  # one sign is often easier to show
        if not any(R.impossible(ctx, f, [x]) for x in tries):
            return f"a value is not shown to be {kind}"


def continuous(S):
    """SL and SR have one value at equal states, from whichever path they are approached. (proved, reason)"""
    s, values, limits = setting(S, "equal"), [], []
    for e in S["est"]:
        cache = {}
        for q in e["paths"] or []:
            pre = {"conds": e["pre"] + q["conds"], "needs": q["needs"], "out": q["out"]}
            for ctx, v, f in R.walk(R.context(), S["table"], pre["conds"], nodes_of(pre), s["env"], s["novac"],
                                    close=True, cache=cache):
                if why := _needs(ctx, v, f, q["needs"]):
                    return False, f"path {q['k']} of the estimator near equal states: {why}"
                values.append((v[q["role"]["SL"]], v[q["role"]["SR"]]))
    for x in values:
        if x not in limits:
            limits.append(x)
    if not limits:
        return False, "no path of the estimator reaches equal states"
    return len(limits) == 1, f"{len(limits)} pair(s) of speeds at equal states"


def unchanged(S, state, speed, letter):
    """SL and SR follow the change of the states, and no condition of the estimator changes its side."""
    s = setting(S)
    n = moved(S, s, state, speed)

    def prove(ctx, v, f, q):
        nodes = nodes_of({**q, "conds": []}) + [x for c in S["est"][0]["pre"] + q["conds"] for x in c[1:3]]
        w = R.evaluate(ctx, S["table"], nodes, n["env"], [*f, *n["floor"]], twin=v)
        for role in ("SL", "SR"):
            x = q["role"][role]
            if w[x] != speed(v[x]):
                return f"{role} does not follow {letter}"
        return _same_side(v, w, q["conds"])
    return on_estimator(S, s, prove)


def _same_side(v, w, conds):
    for _, a, b, text in conds:
        x, y = v[a] - v[b], w[a] - w[b]
        if (x == 0) != (y == 0) or (x != 0 and x != y and R.one_sign((y / x).numer) * R.one_sign((y / x).denom) <= 0):
            return f"the side of {text} may change"


# ---------------------------------------------------------------- the flux

def _regions(s):
    zero, WL, WR, g = R.F(0), s["WL"], s["WR"], s["g"]
    return [("L", T.flux(WL, g), [s["SL"]]), ("L*", T.star_flux(WL, s["SL"], s["Ss"], g, WR), [-s["SL"], s["Ss"]]),
            ("R*", T.star_flux(WR, s["SR"], s["Ss"], g, WL), [-s["Ss"], s["SR"]]), ("R", T.flux(WR, g), [-s["SR"]])], zero


def h3(S, extra=None):
    """The textbook flux of the region, at every state in G that does not form vacuum. extra: facts to add (H1)."""
    s = setting(S)
    regions = _regions(s)[0]

    def prove(p):
        if p["route"] == "vacuum":
            seen = view(S, p, s, s["novac"])
            return (not seen, "no state without vacuum reaches it" if not seen else "states without vacuum may reach it")
        used, seen = set(), []
        for side in extra(s) if extra else [[]]:
            seen = flux_view(S, p, s, s["novac"] + s["G"] + side)
            for ctx, v, f in seen:
                out = [v[x] for x in p["out"]]
                hit = [r for r in regions if equal(out, r[1])]
                used |= {r[0] for r in hit}
                if not outside(ctx, f, [r[2] for r in hit]):
                    return False, (f"is {' and '.join(r[0] for r in hit)}, not shown to be used only there" if hit
                                   else "equals none of the four textbook fluxes")
        return True, f"identical to {', '.join(sorted(used))} and used only there" if used else "no state in G reaches it"
    return per_path(S["paths"], prove)


def h1(S):
    return h3(S, lambda s: [[(s["SL"], ">")], [(-s["SR"], ">")]])


def h2(S):
    s = setting(S, "equal")
    want = T.flux(s["WL"], s["g"])
    return _always(S, s, lambda p, v: equal([v[x] for x in p["out"]], want))


def _always(S, s, right):
    def prove(p):
        seen = flux_view(S, p, s, s["novac"]) if p["route"] == "hllc" else view(S, p, s, s["novac"])
        for _, v, _ in seen:
            if not right(p, v):
                return False, "no identity"
        return True, "identity for all states" if seen else "no such state reaches it"
    return per_path(S["paths"], prove)


def h6(S):
    s = setting(S, "contact")
    u, g = s["WL"][1], s["g"]
    regions = [(T.flux(s["WL"], g), [u]), (T.flux(s["WR"], g), [-u])]

    def prove(p):
        seen = flux_view(S, p, s, s["novac"]) if p["route"] == "hllc" else view(S, p, s, s["novac"])
        for ctx, v, f in seen:
            if not outside(ctx, f, [r for w, r in regions if equal([v[x] for x in p["out"]], w)]):
                return False, "not shown to be the flux of the upwind state"
        return True, "the flux of the upwind state" if seen else "no such state reaches it"
    return per_path(S["paths"], prove)


def follows(S, state, speed, change, letter):
    """The flux follows a change of the states (H12, H15), with SL and SR changed in the same way. No floor acts before or
    after the change."""
    s = setting(S)
    n = moved(S, s, state, speed)

    def prove(p):
        if p["route"] == "vacuum":
            seen = view(S, p, s, s["novac"])
            return (not seen, "no state without vacuum reaches it" if not seen else "states without vacuum may reach it")
        seen = flux_view(S, p, s, s["novac"])
        for ctx, v, f in seen:
            env = {**n["env"], **speeds_env(S, p, n)}
            w = R.evaluate(ctx, S["table"], nodes_of(p), env, [*f, *n["floor"]], None, n["same"])
            if not equal([w[x] for x in p["out"]], change([v[x] for x in p["out"]])):
                return False, f"the flux does not follow {letter} by an identity"
            if why := _same_side(v, w, p["conds"]):
                return False, why
        return True, "identity" if seen else "no state reaches it"
    return per_path(S["paths"], prove)


def scaling(g):
    """k and s are written as powers of a letter, so that the roots a code takes of them are powers too."""
    n = lcm(2, *(Q.denominator for Q in ((g - 1) / (2 * g), 2 / (g - 1), 2 * g / (g - 1))))
    k, c = GEN["kk"]**n, GEN["ss"]**n
    return (lambda W: (k * W[0], c * W[1], c * W[2], k * c**2 * W[3]), lambda x: c * x,
            lambda F: [k * c * F[0], k * c**2 * F[1], k * c**2 * F[2], k * c**3 * F[3]], "k and s")


def shift():
    h = GEN["sh"]
    return (lambda W: (W[0], W[1], W[2] + h, W[3]), lambda x: x,
            lambda F: [F[0], F[1], F[2] + h * F[0], F[3] + h * F[2] + h**2 * F[0] / 2], "the shift of v")


def h13(S, ordered, sides):
    """ordered: the code's speeds are proved to satisfy G. sides: SL < uL and SR > uR are proved for them. `setting` assumes
    these two, so without them only a path that needs nothing is proved."""
    s = setting(S)

    def prove(p):
        if p["route"] == "vacuum":
            seen = view(S, p, s, s["novac"])
            return (not seen, "no state without vacuum reaches it" if not seen else "states without vacuum may reach it")
        if p["needs"] and not sides:
            return False, "that SL < uL and SR > uR hold for the code's speeds is not shown"
        seen = flux_view(S, p, s, s["novac"] + (s["G"] if ordered else []))
        for ctx, v, f in seen:
            if why := _needs(ctx, v, f, p["needs"]):
                return False, why
        return True, "no divisor is 0, no root or power of a negative number" if seen else "no state reaches it"
    return per_path(S["paths"], prove)


# ---------------------------------------------------------------- vacuum

def _vacuum_regions(ctx, s):
    g, zero = s["g"], R.F(0)
    n = R.Q(int(g.numer.coeff(1).numerator), int(g.denom.coeff(1).numerator) * int(g.numer.coeff(1).denominator))
    out = [("left state", T.flux(s["WL"], g), [s["WL"][1] - s["aL"]]),
           ("right state", T.flux(s["WR"], g), [-s["WR"][1] - s["aR"]])]
    for side, sign in (("L", 1), ("R", -1)):
        W, a = s["W" + side], s["a" + side]
        c = (2 * a + sign * (g - 1) * W[1]) / (g + 1)
        try:
            q = [R.power(ctx, c / a, e) for e in (2 / (n - 1), 2 * n / (n - 1))]
        except R.Unproved:
            continue
        out.append((f"{'left' if sign > 0 else 'right'} fan", T.flux((W[0] * q[0], sign * c, W[2], W[3] * q[1]), g),
                    [a - sign * W[1], sign * W[1] + 2 * a / (g - 1)]))
    out.append(("empty", (zero,) * 4, [-s["WL"][1] - 2 * s["aL"] / (g - 1), s["WR"][1] - 2 * s["aR"] / (g - 1)]))
    return out


def v1(S):
    s = setting(S)

    def prove(p):
        if p["route"] == "hllc":
            pre = {"conds": p["conds"][:p["at"]], "needs": [], "out": []}
            seen = view(S, pre, s, s["vac"])
            return (not seen, "no state with vacuum reaches it" if not seen else "states with vacuum may reach it")
        used, seen = set(), view(S, p, s, s["vac"])
        for ctx, v, f in seen:
            hit = [r for r in _vacuum_regions(ctx, s) if equal([v[x] for x in p["out"]], r[1])]
            used |= {r[0] for r in hit}
            if not outside(ctx, f, [r[2] for r in hit]):
                return False, (f"is {' and '.join(r[0] for r in hit)}, not shown to be used only there" if hit
                               else "equals none of the five exact fluxes")
        return True, f"identical to {', '.join(sorted(used))} and used only there" if used else "no state reaches it"
    return per_path(S["paths"], prove)


def v3(S):
    s = setting(S)

    def prove(p):
        # The stored exponent of a power may miss a whole number, so what is raised must not be negative either.
        p = {**p, "needs": list(p["needs"]) + [("nonneg", x) for x in p["bases"]]}
        pre = {"conds": p["conds"][:p["at"]], "needs": [], "out": []}
        seen = view(S, p if p["route"] == "vacuum" else pre, s, s["vac"])
        if p["route"] == "hllc":
            return (not seen, "no state with vacuum reaches it" if not seen else "states with vacuum may reach it")
        for ctx, v, f in seen:
            if why := _needs(ctx, v, f, p["needs"]):
                return False, why
        return True, "no divisor is 0, no root or power of a negative number" if seen else "no state reaches it"
    return per_path(S["paths"], prove)


def v5(S):
    """The code's test is the exact condition: each route is reached only by its own states."""
    s = setting(S)

    def prove(p):
        pre = {"conds": p["conds"][:p["at"]], "needs": [], "out": []}
        seen = view(S, pre, s, s["novac"] if p["route"] == "vacuum" else s["vac"])
        return not seen, "only states of its own kind reach it" if not seen else "states of the other kind may reach it"
    return per_path(S["paths"], prove)


# ---------------------------------------------------------------- the paths themselves and the mapping

def empty(S, ordered):
    """{path: reason} for the paths of the entry function that no admissible state reaches."""
    s, out = setting(S), {}
    for p in S["paths"]:
        try:
            G = s["G"] if ordered and S["sstar"][0] else []
            kinds = [view(S, p, s, s[k][:1] + G, speeds_env(S, p, s) if p["route"] == "hllc" else None, s["same"])
                     for k in ("novac", "vac")]
            if not any(kinds) and (ordered or p["route"] == "vacuum"):
                out[p["k"]] = "no admissible state reaches it" + (", as SL < S* < SR" if p["route"] == "hllc" else "")
        except (R.Unproved, R.Undefined):
            pass
    return out


def may_clip(S, node, conds):
    """The node may be min(SL, 0) or max(SR, 0). Not if it is made by + - * / alone, without a condition on the speeds: such an
    expression that is SL wherever SL < 0 is SL everywhere. conds: those of reading.on_speeds."""
    t = S["table"]
    return bool(conds) or t.nodes[node] == ("num", 0) or any(t.nodes[i][0] not in ("var", "num", "+", "-", "*", "/", "neg")
                                                              for i in t.reach([node]))


def clip(S, role, node, symbols, conds, env):
    """What the node is on its entry path, for all real numbers that the estimator may return and that satisfy conds:
    (it is the speed itself, it is min(SL, 0) or max(SR, 0)). A text: why this is not known. conds, node: the exact view."""
    s, t, free = setting(S), S["table"], {"SL": R.G["c21"], "S*": R.G["c22"], "SR": R.G["c23"]}
    env = {**env, **{t.nodes[x][1]: free[r] for r, x in symbols.items()}}
    x, sign = free[role], 1 if role == "SL" else -1
    itself = clipped = True
    try:
        for ctx, v, f in R.walk(R.context(), t, conds, [node], env, s["floor"]):
            if floored(S, ctx, s, f):
                continue
            itself &= v[node] == x
            clipped &= (v[node] == x and R.impossible(ctx, f, [(sign * x, ">")])
                        or v[node] == R.F(0) and R.impossible(ctx, f, [(-sign * x, ">")]))
    except (R.Unproved, R.Undefined, R.Split) as e:
        return str(e) or "an fmin, fmax or fabs may change its side"
    return itself, clipped


def clipped_everywhere(role, answers):
    """(True or None, why) for the answers of `clip` at all the calls of a piece. Never False: only a state can show that."""
    want = "min(SL, 0)" if role == "SL" else "max(SR, 0)"
    if why := next((x for x in answers if isinstance(x, str)), None):
        return None, f"that this is {want} is not proved: {why}"
    if all(clipped for _, clipped in answers):
        return True, ""
    if all(map(any, answers)):
        return None, f"it is {want} on some paths only, and {role} itself on others"
    return None, f"that this is {want} does not follow from the conditions of the path"


def clips(S):
    """The speeds that the entry function clips at zero, or may clip, before the sampler gets them: a part of ("SL", "SR").
    A clip moves SL down and SR up, so what fails with the clipped speeds fails with those of the estimator too."""
    if "clips" not in S:
        roles(S)
    return S["clips"]


def clipped_speeds(S, SL, SR):
    """What the sampler gets for these two speeds of the estimator."""
    acts = clips(S)
    return min(SL, 0) if "SL" in acts else SL, max(SR, 0) if "SR" in acts else SR


def roles(S):
    """Where a piece receives something else than the mapping says, at states where no floor acts. SL and SR may also be
    clipped at zero."""
    s, bad, speeds, acts = setting(S), [], {}, []
    others = {"SL": s["SL"], "SR": s["SR"], "S*": s["Ss"]}
    for piece, role, node, symbols, conds in S["arguments"]:
        ctx = R.context()
        env = dict(s["env"])
        for r, x in symbols:
            env[S["table"].nodes[x][1]] = others[r]
        if role == "position":
            want = R.F(0)
        elif role in others:
            want = others[role]
        elif role.split(".")[0] in ("left", "right"):
            side, part = role.split(".")
            want = component(part, s["WL" if side == "left" else "WR"], S["axis"], s["g"])
        else:
            continue
        why = ""
        try:
            for v, f in R.cases(ctx, S["table"], [node], env, s["floor"], None, s["same"]):
                if v[node] != want and not floored(S, ctx, s, f):
                    why = f"{piece}: the argument with the role {role} receives something else in the entry function"
                    break
        except (R.Unproved, R.Undefined) as e:
            why = f"{piece}: the argument with the role {role} could not be checked: {e}"
        if role in ("SL", "SR") and role in dict(symbols):
            speeds.setdefault((piece, role), []).append((node, dict(symbols), conds, why))
        elif why:
            bad.append(why)
    for (piece, role), rows in speeds.items():
        whys = [why for *_, why in rows if why]
        if any(why and may_clip(S, node, conds) for node, _, conds, why in rows):
            ok, why = clipped_everywhere(role, [clip(S, role, node, symbols, conds, s["env"]) for node, symbols, conds, _ in rows])
            whys = [] if ok else [f"{piece}: the argument with the role {role} could not be checked: {why}"]
            acts += [role] * (piece == "sampler")
        bad += whys
    S["clips"] = tuple(acts)
    return sorted(set(bad))
