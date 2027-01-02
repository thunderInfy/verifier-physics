"""What `judge.py` reads from the C files, for one value of the direction: the entry function with the speed estimator left
out, and the estimator in the variables of the entry function. Everything is in the exact view (real numbers).

A path here is a dict: conds [(op, left, right, text)] with op as it holds on the path, needs [(kind, node)], out (nodes in
the order of `names`), route "hllc" (the estimator was called) or "vacuum", at (how many conditions come before that call),
symbols {role: node} of the estimator's outputs, bases (what pow is applied to), est (which reading of the estimator belongs to it).
"""
import pieces as pc
import reals as R
from cvalues import Refused, exact_path, exact_view, place
from mapping import axis_of, integers
from textbook import T

ROWS = ("mass", "normal momentum", "transverse momentum", "energy")


def along(name, axis):
    """The component u0, un, mt, ... at a face normal to this axis: "n" (normal) or "t" (transverse)."""
    if axis not in (0, 1):
        raise ValueError(f"{axis!r} is not an axis")            # the value of a direction argument is not one: mapping.axis_of
    return name[1] if name[1] in "nt" else "n" if int(name[1]) == axis else "t"


def component(name, W, axis, g):
    """W = (rho, normal velocity, transverse velocity, p)."""
    if name == "rho":
        return W[0]
    if name == "p":
        return W[3]
    if name == "E":
        return T.energy(W, g)
    x = W[1] if along(name, axis) == "n" else W[2]
    return x if name[0] == "u" else W[0] * x


def row_of(name, axis):
    return {"rho": 0, "E": 3}[name] if name in ("rho", "E") else 1 if along(name, axis) == "n" else 2


def inputs(F, WL, WR, axis, g, zero, others=None):
    """{input symbol: value}. others: values of the roles that are not part of a state."""
    out = {}
    for name, role in F["inputs"].items():
        if role == "position":
            out[name] = zero
        elif "." in role and role.split(".")[0] in ("left", "right", "state"):
            side, part = role.split(".")
            W = {"left": WL, "right": WR, "state": (others or {}).get("state")}[side]
            out[name] = component(part, W, axis, g)
        elif others and role in others:
            out[name] = others[role]
    return out


def plain(p, names=None):
    order = {n: k for k, n in enumerate(p.out_names)}
    return {"conds": [(c.op if t else R.NOT[c.op], c.left, c.right, f"{'' if t else 'not '}{c.text} (line {c.line})")
                      for c, t in p.conditions],
            "needs": list(p.needs), "out": [p.out[order[n]] for n in names or p.out_names]}


def nodes_of(p):
    return [*p["out"], *(x for c in p["conds"] for x in c[1:3]), *(n for _, n in p["needs"])]


def read(m, d):
    """Never raises Refused: S["refused"] = {piece: message}, S["paths"] is None if the entry function was refused."""
    f, t, E, P = m["cfile"], m["cfile"].table, m["entry"], m["pieces"]
    f.literals = {}                                  # of this direction
    S = {"d": d, "axis": axis_of(m, d), "g": m["g"], "floors": m["floors"], "table": t, "cfile": f, "map": m, "refused": {}, "pieces": {},
         "paths": None, "est": [], "notes": [], "raw": {}, "unchecked": [], "literals": f.literals}

    def take(F, opaque=(), piece=False):            # a number that a piece also returns is no part of its formulas
        return f.extract_paths(F["function"], integers(F, S["axis"]) or None, F["outputs"], opaque, piece)

    for name, F in P.items():
        try:
            if name == "vacuum_test":
                S["notes"].append("the vacuum test returns an int: it is read inside the entry function")
                continue
            r = take(F, piece=True)
            S["raw"][name] = r
            S["pieces"][name] = [plain(exact_path(t, p), r["out_names"]) for p in r["paths"]]
        except Refused as e:
            S["refused"][name] = str(e)
    est = P["estimator"]["function"]
    try:
        r = take(E, [est])
        for c in (c for p in r["paths"] for c in p.calls if c.result is not None):
            raise Refused(f"{place(c.line, c.file)}: the number that the estimator {est} returns is used; only the speeds "
                          "that it writes through its pointers are read here")
        _scratch_of_estimator(S, r, est)
        S["raw"]["entry"] = r
        S["notes"] += lengths(f, E["function"], r)
    except Refused as e:
        S["refused"]["entry"] = str(e)
        return S
    S["names"] = sorted(r["out_names"], key=lambda n: row_of(E["out"][n].split(".")[1], S["axis"]))
    S["paths"], seen = [], {}
    for k, p in enumerate(r["paths"]):
        q = plain(exact_path(t, p), S["names"])
        calls = [c for c in p.calls if c.function == est]
        q["bases"] = [exact_view(t, [t.nodes[i][1]])[0] for i in t.reach(p.out) if t.nodes[i][0] in ("pow", "powf")]
        q.update(k=k, route="hllc" if calls else "vacuum", at=len(q["conds"]), symbols={}, est=None)
        if len(calls) > 1:
            S["notes"].append(f"path {k} calls the estimator {len(calls)} times: only the last call is judged")
        if calls:
            c = calls[-1]
            q["at"] = c.at
            before = {n: exact_view(t, [x])[0] for a in c.arguments for n, x in _given(a) if x is not None}
            q["symbols"] = {P["estimator"]["out"][n]: exact_view(t, [x])[0] for a in c.arguments for n, x in a.after.items()
                            if n in P["estimator"]["out"]}
            key = tuple(sorted(before.items())), tuple(c[:3] for c in q["conds"][:c.at])
            if key not in seen:
                seen[key] = len(S["est"])
                S["est"].append({"before": before, "pre": q["conds"][:c.at], "paths": _composed(S, before)})
            q["est"] = seen[key]
        S["paths"].append(q)
    S["arguments"] = _arguments(S, take, est)
    return S


ASSUMED = "assumed of the caller: "


def lengths(f, name, r):
    """What the record says of each array parameter of the entry function that declares no length."""
    return [f"{ASSUMED}{p.name} of {name} has no length, and points to at least {r['elements'][p.name]} elements"
            for p in f.params(name) if p.array and p.size is None and p.name in r["elements"]]


def _scratch_of_estimator(S, r, est):
    """Refuses an entry function that uses what the estimator leaves in a scratch parameter: the proofs and the searches know
    the estimator by its speeds only. And a cut call of the estimator that may use a number which is not set."""
    f, t = S["cfile"], S["table"]
    if not f.scratch:
        return
    mine = {t.nodes[x][1]: n for p in r["paths"] for c in p.calls if c.function == est for a in c.arguments
            if set(a.after) - set(a.before) for n, x in a.after.items()}
    for p in r["paths"]:
        used = t.variables([*p.out, *(x for c, _ in p.conditions for x in (c.left, c.right)), *(x for _, x in p.needs)])
        if x := sorted(used & mine.keys()):
            raise Refused(f"the entry function uses what the estimator {est} leaves in {mine[x[0]]}; only the speeds that it returns are "
                          "read here")
    if "estimator" in S["raw"] and (why := pc.not_set(t, r, {est: [S["raw"]["estimator"]]})):
        raise Refused(why)


def _given(a):
    if a.before:
        return a.before.items()
    return [(a.name, a.value)] if a.value is not None else []


def _composed(S, before):
    """The estimator's paths with its inputs replaced by what the entry function passes."""
    t = S["table"]
    if "estimator" not in S["pieces"]:
        return None
    var = {n[1]: i for i, n in enumerate(t.nodes) if n[0] == "var"}
    env = {var[n]: x for n, x in before.items() if n in var}
    out, names = [], list(S["map"]["pieces"]["estimator"]["out"])
    order = None
    for k, p in enumerate(S["pieces"]["estimator"]):
        roots = nodes_of(p)
        new = iter(exact_view(t, t.substitute(roots, env)))
        q = {"k": k, "out": [next(new) for _ in p["out"]],
             "conds": [(c[0], next(new), next(new), c[3]) for c in p["conds"]], "needs": [(kind, next(new)) for kind, _ in p["needs"]]}
        order = order or _names(S, "estimator")
        q["role"] = {S["map"]["pieces"]["estimator"]["out"][n]: x for n, x in zip(order, q["out"])}
        out.append(q)
    assert names
    return out


def _names(S, piece):
    F, f = S["map"]["pieces"][piece], S["cfile"]
    r = f.extract_paths(F["function"], integers(F, S["axis"]) or None, F["outputs"], [], True)
    return list(r["out_names"])


def on_speeds(t, conds, symbols):
    """The conditions that depend on what the estimator returned. symbols: {role: node}."""
    names = {t.nodes[x][1] for x in symbols.values()}
    return tuple(c for c in conds if names & t.variables(c[1:3]))


def _arguments(S, take, est):
    """[(piece, role, node, estimator symbols, conditions)]: what each piece receives in the entry function, to check the
    mapping. conditions: for SL and SR, those before the call that depend on what the estimator returned.
    A number that a left out piece returned is only a symbol here, so an argument made from it is not compared."""
    P, out, t, paths = S["map"]["pieces"], [], S["table"], list(S["raw"]["entry"]["paths"])
    for n in ("sampler", "vacuum_solution", "state_to_flux"):
        if n in P and P[n]["function"] != S["map"]["entry"]["function"]:
            try:
                paths += take(S["map"]["entry"], [est, P[n]["function"]])["paths"]
            except Refused as e:
                S["unchecked"].append(f"{n}: that its arguments have the roles in the mapping was not checked: {e}")
    by = {P[n]["function"]: n for n in P}
    for p in paths:
        symbols = {role: x for c in p.calls if c.function == est for a in c.arguments for n, x in a.after.items()
                   for role in [P["estimator"]["out"].get(n)] if role}
        returned = {t.nodes[c.result][1] for c in p.calls if c.result is not None}
        conds = plain(exact_path(t, p))["conds"]
        for c in p.calls:
            F = P[by[c.function]]
            for a in c.arguments:
                for n, x in _given(a):
                    if x is not None and n in F["inputs"] and returned & t.variables([x]):
                        why = f"{by[c.function]}: that {n} has the role {F['inputs'][n]} was not checked: it depends on a " \
                              "number that a piece returns"
                        S["unchecked"] += [why] * (why not in S["unchecked"])
                    elif x is not None and n in F["inputs"]:
                        item = (by[c.function], F["inputs"][n], exact_view(t, [x])[0], tuple(sorted(symbols.items())),
                                on_speeds(t, conds[:c.at], symbols) if F["inputs"][n] in ("SL", "SR") else ())
                        if item not in out:
                            out.append(item)
    return out
