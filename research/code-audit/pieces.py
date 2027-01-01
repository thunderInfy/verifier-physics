"""Joining separately read functions, and one output written in terms of others.

`compose` puts the paths of the callees back into the paths of a caller that was read with them opaque. `in_terms_of`
replaces the formulas of some outputs by symbols inside another output. Both only substitute formula nodes, so what they
return is true whenever what they are given is true; they simplify nothing.
uv run --with pycparser python research/code-audit/pieces.py research/code-audit/examples/join/join.json"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter

import branches
from creader import MAX_PATHS
from cvalues import LEAVES, SINGLE, Comparison, Path, Refused, Table, place, scratch_name

INFIX = {"+": "({} + {})", "-": "({} - {})", "*": "({} * {})", "/": "({} / {})", "neg": "(-{})"}
INFIX |= {"+f": "({} +f {})", "-f": "({} -f {})", "*f": "({} *f {})", "/f": "({} /f {})", "negf": "(-{})"}  # in float


def text(table: Table, root: int) -> str:
    """A formula as text, with every pair of brackets."""
    memo = {}
    for i in table.reach([root]):
        op, *a = table.nodes[i]
        memo[i] = str(a[0]) if op in LEAVES else INFIX[op].format(*(memo[j] for j in a)) if op in INFIX \
            else f"{op}({', '.join(memo[j] for j in a)})"
    return memo[root]


def recorded(table: Table, path: Path) -> list:
    """The opaque calls of a path: (function, {parameter, member or element: formula}, {what it can write: symbol})."""
    out = []
    for c in path.calls:
        given = {}
        for a in c.arguments:
            given |= {a.name: a.value} if a.value is not None else a.before
        after = {k: table.nodes[v][1] for a in c.arguments for k, v in a.after.items()}
        out.append((c.function, {k: "not set" if v is None else text(table, v) for k, v in given.items()}, after))
    return out


def _bind(table: Table, call, result: dict, so_far: dict) -> tuple[dict, dict]:
    """({callee's input name: node}, {callee's output name: (symbol of the cut, node from before the call)}).
    Arguments go to parameters by position, as in C; so_far replaces the symbols of earlier calls."""
    at = f"{call.function} at {place(call.line, call.file)}"
    if len(call.arguments) != len(result["parameters"]):
        raise Refused(f"{at}: the piece has another number of parameters")
    given, after = {}, {}

    def now(node):
        return None if node is None else table.substitute([node], so_far)[0]

    for a, name in zip(call.arguments, result["parameters"]):
        if a.value is not None:
            given[name] = now(a.value)
            continue
        given |= {name + k[len(a.name):]: now(v) for k, v in a.before.items()}
        if not a.after:
            continue
        for (k, symbol), v in zip(a.after.items(), a.before.values(), strict=True):
            if name in result["scratch"]:
                after[scratch_name(name + k[len(scratch_name(a.name)):])] = symbol, now(v)
                continue
            struct = next(iter(a.before)).startswith(a.name + ".")
            k = k if struct else name + k[len(a.name):]
            after[k if name in result["outputs"] else f"unwritten {name}.{k}"] = symbol, now(v)
    for name, value in result["fixed"].items():
        if table.nodes[given.pop(name)] != ("num", value):
            raise Refused(f"{at}: the piece was read for {name} = {value} only")
    return given, after


def read_pieces(cfile, caller: dict, outputs: dict) -> dict:
    """Read every function that is opaque in caller, once for each set of integers it is called with.
    outputs: {function: the outputs it must have}, for the functions where that is to be checked. A number that a function
    also returns is left out: the caller drops it, or `compose` refuses the call."""
    out = {}
    for c in (c for p in caller["paths"] for c in p.calls):
        fixed = {p.name: int(cfile.table.nodes[a.value][1])
                 for a, p in zip(c.arguments, cfile.params(c.function), strict=True) if p.integer}
        done = out.setdefault(c.function, [])
        if fixed not in [r["fixed"] for r in done]:
            done.append(cfile.extract_paths(c.function, fixed, outputs.get(c.function), without_return=True))
    return out


def not_set(table: Table, caller: dict, pieces: dict) -> str:
    """Where a path of the caller, or a piece that it calls, uses a number that may not be set; "" if nowhere.

    A piece that writes a number on some of its paths only leaves the old one on the others. Which paths go together is
    not looked at, so this can name a place that no state reaches, and never misses one."""
    def uses(path, more=()):
        return table.variables([*path.out, *more, *(x for c, _ in path.conditions for x in (c.left, c.right)),
                                *(x for _, x in path.needs)])

    for path in caller["paths"]:
        maybe = set()  # symbols of the cut that may not be set
        for call in path.calls:
            at = f"{call.function} at {place(call.line, call.file)}"
            for r in pieces[call.function]:
                numbers = {name: a.value for name, a in zip(r["parameters"], call.arguments)}
                if any(table.nodes[numbers[k]] != ("num", v) for k, v in r["fixed"].items()):
                    continue
                given, after = _bind(table, call, r, {})
                for v in sorted(set().union(*(uses(p, p.left.values()) for p in r["paths"]))):
                    if given.get(v) is None or table.variables([given[v]]) & maybe:
                        return f"{at} uses {v}, which may not be set there"
                for k, (symbol, before) in after.items():
                    if not all(k in p.out_names or k in p.left for p in r["paths"]) \
                            and (before is None or table.variables([before]) & maybe):
                        maybe |= table.variables([symbol])
        if bad := uses(path) & maybe:
            return f"{', '.join(sorted(bad))} is used and may not be set [path: {path.name()}]"
    return ""


def compose(table: Table, caller: dict, pieces: dict, limit: int = MAX_PATHS) -> dict:
    """The result of extract_paths for the caller as if nothing had been opaque.

    caller: its result with opaque callees. pieces: {function: [results of extract_paths]}, one result for each set of
    fixed integers. All must come from readers that share this table."""
    done = []
    for path in caller["paths"]:
        # (conditions, needs, lines, known, {symbol of a cut: node}) for every choice of callee paths so far
        states, start = [([], list(path.needs), list(path.lines), list(path.known), {})], 0
        loose = {at for call in path.calls for r in pieces.get(call.function, ()) for p in r["paths"] for at in p.loose}
        for call in path.calls:
            at = f"{call.function} at {place(call.line, call.file)}"
            if call.result is not None or call.function not in pieces:
                raise Refused(f"{at}: there is no piece for it")
            own, start, new = path.conditions[start:call.at], call.at, []
            for conditions, needs, lines, known, cut in states:
                numbers = {name: a.value for r in pieces[call.function][:1] for name, a in zip(r["parameters"], call.arguments)}
                fits = [r for r in pieces[call.function]
                        if all(table.nodes[numbers[k]] == ("num", v) for k, v in r["fixed"].items())]
                if len(fits) != 1:
                    raise Refused(f"{at}: {len(fits)} pieces were read for the integers given here")
                given, after = _bind(table, call, fits[0], cut)
                for p in fits[0]["paths"]:
                    if p.calls:
                        raise Refused(f"{at}: its piece has opaque calls itself; compose that first")
                    inside = {}
                    for i in table.reach([*p.out, *p.left.values(),
                                          *(x for c, _ in p.conditions for x in (c.left, c.right)), *(x for _, x in p.needs)]):
                        op, v, *_ = table.nodes[i]
                        if op != "var":
                            continue
                        if given.get(v) is None:
                            raise Refused(f"{at}: the piece reads {v}, which is not given")
                        inside[i] = given[v]
                    out = dict(zip([*p.out_names, *p.left], table.substitute([*p.out, *p.left.values()], inside), strict=True))
                    if not out.keys() <= after.keys():
                        raise Refused(f"{at}: the piece writes {sorted(out.keys() - after.keys())}, which the cut does not have")
                    new.append(([*conditions, *_put(table, own, cut), *_put(table, p.conditions, inside)],
                                needs + [(k, table.substitute([x], inside)[0]) for k, x in p.needs],
                                lines + p.lines, known + p.known,
                                {**cut, **{s: out.get(k, before) for k, (s, before) in after.items()}}))
            states = new
            if len(done) + len(states) > limit:
                raise Refused(f"more than {limit} paths")
        for conditions, needs, lines, known, cut in states:
            cut = {k: v for k, v in cut.items() if v is not None}  # not set by the callee
            own = len(path.needs)
            needs[:own] = [(k, table.substitute([x], cut)[0]) for k, x in needs[:own]]
            left = dict(zip(path.left, table.substitute(list(path.left.values()), cut)))
            left = {k: x for k, x in left.items() if not any("#" in v for v in table.variables([x]))}  # the others are not set
            done.append(Path(conditions + _put(table, path.conditions[start:], cut), needs, lines,
                             table.substitute(path.out, cut), path.out_names, [], known, path.loose | loose, left))
    done.sort(key=lambda p: [not taken for _, taken in p.conditions])  # the order in which the reader meets them
    for p in done:
        left = {v for v in table.variables([*p.out, *(x for c, _ in p.conditions for x in (c.left, c.right))]) if "#" in v}
        if left:
            raise Refused(f"{', '.join(sorted(left))} is used but not set [path: {p.name()}]")
    return {**caller, "paths": done}


def _put(table, conditions, env) -> list:
    return [(Comparison(c.op, *table.substitute([c.left, c.right], env), c.line, c.column, c.text, c.file), taken)
            for c, taken in conditions]


def differences(one: dict, two: dict) -> list[str]:
    """How two results for the same function differ: conditions, formulas, divisors and radicands, executed lines."""
    a, b = one["paths"], two["paths"]
    if len(a) != len(b):
        return [f"{len(a)} and {len(b)} paths"]
    bad = []
    for p, q in zip(a, b):
        for what, x, y in (("conditions", p.conditions, q.conditions), ("outputs", (p.out_names, p.out), (q.out_names, q.out)),
                           ("needs", Counter(p.needs), Counter(q.needs)), ("lines", Counter(p.lines), Counter(q.lines)),
                           ("known conditions", Counter(p.known), Counter(q.known))):
            if x != y:
                bad.append(f"other {what} [path: {p.name()}]")
    return bad


def in_terms_of(table: Table, paths: list, target: str, given: dict) -> dict:
    """The output `target` with the formulas of other outputs replaced by symbols. given: {output name: symbol}.
    A formula in float is replaced by a float symbol, so the result still has both views.

    On each path: "formula" (a node) and "text"; "inputs", the variables left in it; "shared", the largest values left in
    it that are also computed on the way to a given output; "notes". A given output that is a plain number is not
    replaced, because the same number elsewhere has nothing to do with it. "same": one formula for all paths."""
    taken = {v for p in paths for v in table.variables(p.out)} & set(given.values())
    if taken or len(set(given.values())) < len(given) or target in given:
        raise Refused(f"the symbols {sorted(given.values())} must be new, different and not for {target} itself")
    rows = []
    for p in paths:
        out, env, notes = dict(zip(p.out_names, p.out, strict=True)), {}, []
        for name, symbol in given.items():
            node = out[name]
            op, *a = table.nodes[node]
            if op in ("num", "decimal"):
                notes.append(f"{name} is the number {a[0]}; not replaced")
                continue
            if op == "var":
                notes.append(f"{name} is the input {a[0]}; all of its uses are replaced")
            if node in env:
                notes.append(f"{name} is the same formula as {table.nodes[env[node]][1]}; that symbol is used")
            single = op in SINGLE or "float" in (op, a[-1])
            env.setdefault(node, table.var(symbol, "float" if single else "double"))
        formula, = table.substitute([out[target]], env)
        shared, inner = [], {i for i in table.reach(env) if table.nodes[i][0] not in LEAVES}
        todo = [formula]
        while todo:
            i = todo.pop()
            if i in inner:
                shared.append(i)
            elif table.nodes[i][0] not in LEAVES:
                todo += table.nodes[i][1:]
        rows.append({"path": p.name(), "formula": formula, "text": text(table, formula), "notes": notes,
                     "inputs": sorted(table.variables([formula]) - set(given.values())),
                     "shared": sorted({text(table, i) for i in shared})})
    return {"paths": rows, "same": len({r["formula"] for r in rows}) == 1}


def run_case(base: str, case: dict, samples=1500) -> dict:
    """Read the function of a case with its opaque callees, read those separately, join them, and compare the join with
    the compiled code and with the function read whole."""
    f, cut = branches.read(base, case)
    parts = read_pieces(f, cut, case.get("pieces", {}))
    joined = compose(f.table, cut, parts)
    whole = f.extract_paths(case["function"], case.get("fixed"), case.get("outputs"))
    signs = {**dict.fromkeys(case.get("positive", []), "pos"), **dict.fromkeys(case.get("nonneg", []), "nonneg")}
    r = branches.test_paths(f, case["function"], f.table, joined["paths"], joined["names"], signs, samples,
                            joined["fixed"], joined["outputs"])
    r.pop("envs")
    return {"table": f.table, "cut": cut, "pieces": parts, "joined": joined, "whole": differences(joined, whole), **r}


def main():
    ap = argparse.ArgumentParser(description="Print the recorded opaque calls of each case and test the join.")
    ap.add_argument("list")
    a = ap.parse_args()
    with open(a.list) as f:
        cases = json.load(f)
    for case in cases:
        r = run_case(os.path.dirname(os.path.abspath(a.list)), case)
        print(case.get("name", case["file"]), "| only for", r["cut"]["fixed"])
        for p in r["cut"]["paths"]:
            print(" ", p.name())
            for function, given, after in recorded(r["table"], p):
                print(f"    {function}({', '.join(f'{k} = {v}' for k, v in given.items())}) sets {', '.join(after.values())}")
        print("  paths:", {k: [len(x["paths"]) for x in v] for k, v in r["pieces"].items()}, "joined", len(r["joined"]["paths"]))
        print(f"  joined against compiled: {r['inputs']} inputs, fewest on a path {min(r['per path'])}, {len(r['bad'])} disagreements")
        print("  joined against the function read whole:", r["whole"] or "same paths and formulas")


if __name__ == "__main__":
    main()
