"""The mapping file of `judge.py`: which name in the C code is which quantity. Names and positions only.

There is no field for a formula, an expected verdict, a tolerance or a list of paths to skip, and an unknown key is
refused. `load(path)` returns a plain dict; every mistake it can see raises `BadMapping`.

    {"file": "face.c", "sources": [], "include": ["."], "defines": [], "cflags": [],
     "entry": {"function": "face_flux",
               "arguments": {"ql": "left", "qr": "right", "dim": "direction", "at": "position", "out": "flux"}},
     "state": {"rho": "rho", "u[0]": "u0", "u[1]": "u1", "p": "p"},       or rho, m0, m1, E for a conserved state
     "flux": {"f[0]": "rho", "f[1]": "m0", "f[2]": "m1", "f[3]": "E"},
     "directions": [0, 1],                                                the values that mean "along u0", "along u1"
     "pieces": {"estimator": {"function": ..., "arguments": {..., "sl": "SL", "sm": "S*", "sr": "SR"}},
                "sampler": {...}, "vacuum_test": {..., "returns": "1=vacuum"}, "vacuum_solution": {...},
                "state_to_flux": {...}},                                  only if the vacuum solution returns a state
     "g": "5/3", "floors": {"rho": "1e-6", "p": "1e-6"},                  or "none"
     "build": ["-O0", "-std=c11"], "notes": ["free text"]}                both optional

A state in plain numbers: give each argument the role "left.rho", "left.u0", ... and "state": "none"; the same for the
flux with "flux": "none". Speeds in a struct or an array: "s.sl": "SL", "speed[0]": "SL". A role that a function really
does not have (say, no sampling position) must be listed in its "absent". "other" is for an input of a piece that the
entry function computes from the rest; its formula is read from the entry function.

u0, u1, m0, m1 belong to the fixed axes 0 and 1; un, mn (normal to the face) and ut, mt (transverse) go with the face. A
state is rho, u0, u1, p or rho, un, ut, p or rho, m0, m1, E or rho, mn, mt, E, and a flux is one of the last two, never a mix.
Without a direction ("directions": "none") axis 0 is the normal. The value of the direction argument is not the axis:
"directions" [1, 2] says that 1 means axis 0 and 2 means axis 1. A piece whose direction argument has other values than the
entry's has its own "directions", such as [1, 2] for an index into an array of rho, u, v, p. "transverse" is for a second
integer that has the other value of the same pair. `axis_of` and `integers` below are the only places that know this.

The role says whether a parameter is an input or an output, and the bodies must agree, with or without `const` in the code:
an input that the function writes through, itself or in a function it passes the pointer to, is refused, and so is an
output that it never writes, or that is `const`.

"build" lists the compiler flags the code is really built with; `judge_join.py` compiles it a second time with these alone.
A flag that lets the compiler fuse or reorder operations, or that names a processor, is refused: the reading would not be
what runs. "notes" is printed and has no effect.
"""
import hashlib
import json
import os
import re
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))

import branches  # noqa: E402
import constants  # noqa: E402
from cvalues import Refused, leaves  # noqa: E402

TOP = {"file", "sources", "include", "defines", "cflags", "entry", "state", "flux", "directions", "pieces", "g",
       "floors", "build", "notes"}
LISTS = {"sources", "include", "defines", "cflags"}
OPTIONAL = LISTS | {"build", "notes"}
# Flags that leave every operation as it is written. Defines and include directories have their own keys.
HARMLESS = re.compile(r"-g[0-3]?|-ggdb[0-3]?|-O[0-3gs]?|-pedantic|-ansi|-std=(c|gnu)\d\w|-fPIC|-fpic|-w|-pipe|-W(?![alp],)[\w=+-]*"
                      r"|-ffp-contract=off|-fno-builtin(-\w+)?|-fno-strict-aliasing|-fno-fast-math|-fno-finite-math-only"
                      r"|-fsigned-zeros|-frounding-math|-ftrapping-math|-fno-associative-math|-fno-unsafe-math-optimizations")
READ = ("-ffinite-math-only", "-fno-signed-zeros", "-fsignaling-nans")  # the reader has to know them too
PIECES = ("estimator", "sampler", "vacuum_test", "vacuum_solution", "state_to_flux")
FLUXES = (("rho", "m0", "m1", "E"), ("rho", "mn", "mt", "E"))         # fixed axes, or normal and transverse to the face
STATES = (("rho", "u0", "u1", "p"), ("rho", "un", "ut", "p"), *FLUXES)
INTEGERS = ("direction", "transverse")
ROLES = {  # function -> (inputs, outputs)
    "entry": (("left", "right", "direction", "position"), ("flux",)),
    "estimator": (("left", "right", "direction"), ("SL", "S*", "SR")),
    "sampler": (("left", "right", "direction", "position", "SL", "S*", "SR"), ("flux",)),
    "vacuum_test": (("left", "right", "direction"), ()),
    "vacuum_solution": (("left", "right", "direction", "position"), ("flux", "state")),
    "state_to_flux": (("state", "direction"), ("flux",)),
}
PARTS = {f"{side}.{m}" for side in ("left", "right") for m in ("u0", "u1", "un", "ut")}  # maybe unused by speeds and test
NEVER_ABSENT = {"left", "right", "flux", "state", "SL", "SR"}


class BadMapping(Exception):
    pass


def bad(text):
    raise BadMapping(text)


def once(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            bad(f"the key {k!r} is there twice")
        out[k] = v
    return out


def keys(d, allowed, needed, where):
    if not isinstance(d, dict):
        bad(f"{where}: expected an object")
    if set(d) - set(allowed):
        bad(f"{where}: unknown keys {sorted(set(d) - set(allowed))}")
    if set(needed) - set(d):
        bad(f"{where}: missing keys {sorted(set(needed) - set(d))}")


def members(d, wanted, where):
    """{member: component}, a one-to-one map onto one of the tuples in wanted; None for "none"."""
    if d == "none":
        return None
    if not isinstance(d, dict):
        bad(f"{where}: expected an object or \"none\"")
    values = list(d.values())
    if any(not isinstance(v, str) for v in values):
        bad(f"{where}: a component is a name")
    twice = sorted({v for v in values if values.count(v) > 1})
    if twice:
        bad(f"{where}: {twice} used twice")
    if set(values) not in [set(w) for w in wanted]:
        bad(f"{where}: the components are {sorted(values)}, not one of {[list(w) for w in wanted]}")
    return dict(d)


def pair(d, where):
    """The two integers of "directions"; None for "none"."""
    if d == "none":
        return None
    if not (isinstance(d, list) and len(d) == 2 and all(type(x) is int for x in d) and d[0] != d[1]):
        bad(f'{where}: two different integers, or "none"')
    return d


def axis_of(m, d):
    """The axis, 0 or 1, that the face is normal to when the entry function's direction argument is d."""
    return 0 if m["directions"] is None else m["directions"].index(d)


def integers(F, axis):
    """{integer parameter: its value} of a function (entry or piece) at a face normal to this axis."""
    return {F[role]: F["directions"][k] for role, k in (("direction", axis), ("transverse", 1 - axis)) if F[role]}


def rational(text, where):
    if not isinstance(text, str):
        bad(f"{where}: write it as a string, so that it stays exact")
    try:
        return Q(text)
    except (ValueError, ZeroDivisionError):
        bad(f"{where}: {text!r} is not a number")


def bind(cfile, what, spec, state, flux, directions):
    """One function: {"function", "inputs": {symbol of the reader: role}, "outputs": [parameters],
    "out": {output name of the reader: role}, "scratch": [parameters], "direction", "transverse": parameter or None, "directions": the values that the
    direction argument has for axis 0 and 1, None if there is no such argument}. directions: the pair of the entry function."""
    keys(spec, {"function", "arguments", "absent", "state", "flux"} | ({"returns"} if what == "vacuum_test" else set())
         | ({"directions"} if what != "entry" else set()), {"function", "arguments"}, what)
    own = directions
    if "directions" in spec:
        if directions is None:
            bad(f"{what}.directions: the \"directions\" of the mapping is \"none\", so a piece cannot have its own")
        own = pair(spec["directions"], f"{what}.directions")
        if own is None:
            bad(f"{what}.directions: two different integers; leave it out if the piece has no direction argument")
    state = members(spec["state"], STATES, f"{what}.state") if "state" in spec else state
    flux = members(spec["flux"], FLUXES, f"{what}.flux") if "flux" in spec else flux
    fn, arguments = spec["function"], spec["arguments"]
    if fn not in cfile.functions:
        bad(f"{what}: no function {fn!r} in the C files")
    if not isinstance(arguments, dict) or any(not isinstance(r, str) for r in arguments.values()):
        bad(f"{what}.arguments: expected names and roles")
    params = {p.name: p for p in cfile.params(fn)}
    wanted_in, wanted_out = ROLES[what]
    out = {"function": fn, "inputs": {}, "outputs": [], "out": {}, "scratch": [], "direction": None, "transverse": None}
    used, roles, groups, kinds = set(), [], {}, {}
    stored, unclear = cfile.stores(fn)

    def give(symbol, role, is_output, name):
        kind = role.split(".")[0]
        if role != "other":
            if role in roles:
                bad(f"{what}: the role {role!r} is used twice")
            roles.append(role)
        if kind not in (*wanted_in, *wanted_out, "other"):
            bad(f"{what}: {symbol} cannot be {role!r}: that is no input and no output of this function")
        if not is_output and base in stored:
            bad(f"{what}: {symbol} is written by the function ({stored[base]}), it cannot be {role!r}")
        if is_output and (p.const or base not in stored and base not in unclear):  # if it is unclear, the reader decides
            bad(f"{what}: {symbol} is only read by the function, it cannot be {role!r}")
        if what == "vacuum_test" and base in unclear:  # it is never read on its own, so no reader decides
            bad(f"{what}: {symbol} is used in a way that leaves open whether the function writes it, it cannot be {role!r}")
        out["out" if is_output else "inputs"][name] = role

    def parameter(key):
        return key if key in params else key.split(".")[0].split("[")[0]

    for key, role in arguments.items():
        base = parameter(key)
        if base not in params:
            bad(f"{what}: {fn} has no argument {key!r}")
        p = params[base]
        used.add(base)
        if role == "scratch":
            if what == "vacuum_test":
                bad(f"{what}: {key} cannot be 'scratch': the vacuum test writes nothing")
            if key != base or [parameter(k) for k in arguments].count(base) > 1:
                bad(f"{what}: 'scratch' is a role for the whole argument {base}, not for a part of it")
            if not (p.struct or p.array):
                bad(f"{what}: {key} is passed by value, so the function can leave nothing in it; it cannot be 'scratch'")
            if p.const:
                bad(f"{what}: {key} is const, so the function only reads it; it is an input and cannot be 'scratch'")
            if base not in stored and base not in unclear:
                bad(f"{what}: {fn} never writes to {key}; it is an input (\"other\", if it has no role of its own) and cannot be "
                    "'scratch'")
            out["scratch"].append(base)
            continue
        is_output = role.split(".")[0] in wanted_out
        if base in kinds and kinds[base] != is_output:
            bad(f"{what}: {base} has both roles that are read and roles that are written")
        kinds[base] = is_output
        if is_output and base not in out["outputs"]:
            out["outputs"].append(base)
        there = leaves(p.struct) if p.struct else None
        name = (lambda m, p=p, o=is_output: (m if o else f"{p.name}.{m}") if p.struct else f"{p.name}{m}")
        if role in INTEGERS and (key != base or p.struct or p.array):
            bad(f"{what}: {key} is not an integer argument, it cannot be the {role}: a direction in a struct or an array cannot be "
                "described")
        if key != base:  # one member or one element
            member = key[len(base) + 1:] if p.struct else key[len(base):]
            if p.struct and member not in there:
                bad(f"{what}: {base} has no member {member!r}")
            if not p.struct and not p.array:
                bad(f"{what}: {base} is a plain number")
            if role in ("left", "right", "state", "flux"):
                bad(f"{what}: {key} is one number, the role {role!r} needs a whole state")
            give(key, role, is_output, name(member))
            groups.setdefault(base, set()).add(member)
        elif role in ("left", "right", "state", "flux"):
            m = flux if role == "flux" else state
            if m is None:
                bad(f"{what}: {key} is {role!r}, but the mapping says \"none\" for its members")
            if not (p.struct or p.array):
                bad(f"{what}: {key} is a plain number, the role {role!r} needs a struct or an array")
            for member, component in m.items():
                if p.struct and member not in there:
                    bad(f"{what}: {key} has no member {member!r}")
                if not p.struct and not (member.startswith("[") and member.endswith("]") and member[1:-1].isdigit()):
                    bad(f"{what}: {key} is an array, its members are written \"[0]\", not {member!r}")
                give(key, f"{role}.{component}", is_output, name(member))
            groups[base] = set(m)
        elif role in INTEGERS:
            if not p.integer:
                bad(f"{what}: {key} is not an integer, it cannot be the {role}")
            if directions is None:
                bad(f"{what}: {key} is the {role}, but \"directions\" is \"none\"")
            if role in roles:
                bad(f"{what}: the role {role!r} is used twice")
            roles.append(role)
            out[role] = key
        else:
            if p.struct:
                bad(f"{what}: {key} is a struct, give the roles of its members")
            if p.integer:
                bad(f"{what}: {key} is an integer, it cannot be {role!r}: the only integers that can be described are the direction "
                    "and the transverse index")
            give(key, role, is_output, f"{key}[0]" if p.array else key)
    left_out = sorted(set(params) - used)
    if left_out:
        bad(f"{what}: no role for the arguments {left_out} of {fn}")
    for base, given in groups.items():
        p = params[base]
        if p.struct and set(leaves(p.struct)) - given:
            bad(f"{what}: no role for the members {sorted(set(leaves(p.struct)) - given)} of {base}")
    if out["transverse"] and not out["direction"]:
        bad(f"{what}: {out['transverse']} is the transverse index, but no argument has the role 'direction'")
    if "directions" in spec and not out["direction"]:
        bad(f"{what}.directions: {fn} has no argument with the role 'direction'")
    if what == "entry" and directions is not None and not out["direction"]:
        bad("entry: no argument has the role 'direction', so \"directions\" is \"none\"")
    out["directions"] = own if out["direction"] else None
    absent = spec.get("absent", [])
    if not isinstance(absent, list) or len(set(map(str, absent))) != len(absent):
        bad(f"{what}.absent: expected a list of different roles")
    for role in absent:
        if role in PARTS and what in ("estimator", "vacuum_test") and role not in roles:
            continue
        if role not in wanted_in + wanted_out or role in NEVER_ABSENT:
            bad(f"{what}.absent: {role!r} cannot be absent")
        if any(role in (r, r.split(".")[0]) for r in roles):
            bad(f"{what}: {role!r} is given and listed as absent")
    for role in wanted_in + wanted_out:
        if role in ("flux", "state") and what == "vacuum_solution":
            continue
        mine = {r.split(".")[1] for r in roles if r.startswith(role + ".")}
        if role in ("left", "right", "state", "flux"):
            mine |= {r.split(".")[1] for r in absent if r.startswith(role + ".")}
            if mine not in [set(w) for w in (FLUXES if role == "flux" else STATES)]:
                bad(f"{what}: the role {role!r} is missing or not complete (found {sorted(mine)})")
        elif role not in roles and role not in absent:
            bad(f"{what}: the role {role!r} is missing; if the function has none, list it in \"absent\"")
    if what == "vacuum_solution":
        got = {r.split(".")[0] for r in out["out"].values()}
        if len(got) != 1:
            bad("vacuum_solution: it gives either a flux or a state")
        out["gives"] = got.pop()
        mine = {r.split(".")[1] for r in out["out"].values()}
        if mine not in [set(w) for w in (FLUXES if out["gives"] == "flux" else STATES)]:
            bad(f"vacuum_solution: its {out['gives']} is not complete (found {sorted(mine)})")
    if what == "vacuum_test":
        if spec.get("returns") not in ("1=vacuum", "0=vacuum"):
            bad('vacuum_test: "returns" is "1=vacuum" or "0=vacuum"')
        if cfile._returns(fn) != "int":
            bad(f"vacuum_test: {fn} does not return an int")
        out["one_is_vacuum"] = spec["returns"] == "1=vacuum"
    return out


def built(flags, cflags):
    """The flags of "build", if the compiled code then does what is read."""
    if not isinstance(flags, list) or any(not isinstance(x, str) for x in flags):
        bad("build: expected a list of strings")
    for x in flags:
        if x in READ:
            if x not in cflags:
                bad(f"build: {x} changes what may be read from the code, so it must be in \"cflags\" too")
        elif not HARMLESS.fullmatch(x):
            bad(f"build: {x!r} is not accepted: it may fuse or reorder operations, or it depends on the processor, or it "
                "is not known here")
    return list(flags)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path: str) -> dict:
    with open(path) as f:
        text = f.read()
    try:
        m = json.loads(text, object_pairs_hook=once)
    except json.JSONDecodeError as e:
        bad(f"not JSON: {e}")
    keys(m, TOP, TOP - OPTIONAL, "mapping")
    for k in LISTS & set(m):
        if not isinstance(m[k], list) or any(not isinstance(x, str) for x in m[k]):
            bad(f"{k}: expected a list of strings")
    base = os.path.dirname(os.path.abspath(path))
    for name in (m["file"], *m.get("sources", ()), *m.get("include", ())):
        if not isinstance(name, str) or not os.path.exists(os.path.join(base, name)):
            bad(f"cannot read the C files: {name!r} does not exist")
    cfile = branches.load(base, m)  # Refused if the reader cannot read them
    state, flux = members(m["state"], STATES, "state"), members(m["flux"], FLUXES, "flux")
    d = pair(m["directions"], "directions")
    keys(m["pieces"], PIECES, PIECES[:4], "pieces")
    out = {"path": os.path.abspath(path), "base": base, "case": {k: m[k] for k in ("file", *LISTS) if k in m},
           "cfile": cfile, "directions": d, "pieces": {},
           "build": built(m["build"], m.get("cflags", ())) if "build" in m else None}
    notes = m.get("notes", [])
    out["notes"] = [notes] if isinstance(notes, str) else notes
    if not isinstance(out["notes"], list) or any(not isinstance(x, str) for x in out["notes"]):
        bad("notes: expected a text or a list of texts")
    out["entry"] = bind(cfile, "entry", m["entry"], state, flux, d)
    for name, spec in m["pieces"].items():
        if spec == "none" and name in ("vacuum_test", "vacuum_solution"):
            continue
        if spec == "none":
            bad(f"pieces: {name} cannot be \"none\"")
        out["pieces"][name] = bind(cfile, name, spec, state, flux, d)
    cfile.scratch = {x["function"]: frozenset(x["scratch"]) for x in (out["entry"], *out["pieces"].values()) if x["scratch"]}
    cfile.directions = {x["function"]: tuple(integers(x, axis) for axis in (0, 1)) for x in out["pieces"].values() if x["direction"]}
    names = [x["function"] for x in (out["entry"], *out["pieces"].values())]
    if len(set(names)) != len(names):
        bad(f"one function has two jobs: {names}")
    solution = out["pieces"].get("vacuum_solution")
    if ("state_to_flux" in out["pieces"]) != bool(solution and solution["gives"] == "state"):
        bad("state_to_flux is there exactly when the vacuum solution gives a state")
    if solution and "vacuum_test" not in out["pieces"]:
        bad("there is a vacuum solution but no vacuum test")
    out["g"] = rational(m["g"], "g")
    if out["g"] <= 1:
        bad("g: it is larger than 1")
    cfile.known = constants.known(out["g"])            # no function is read before this
    floors = m["floors"]
    if floors != "none":
        keys(floors, {"rho", "u", "p"}, (), "floors")
        if not floors:
            bad('floors: write "none" if there are none')
    out["floors"] = {} if floors == "none" else {k: rational(v, f"floors.{k}") for k, v in floors.items()}
    if any(v <= 0 for v in out["floors"].values()):
        bad("floors: a floor is positive")
    files = [m["file"], *m.get("sources", ())]
    out["sha256"] = {"mapping": sha(path), **{f: sha(os.path.join(base, f)) for f in files}}
    for d in m.get("include", ()):  # the headers beside them
        for f in sorted(os.listdir(os.path.join(base, d))):
            if f.endswith(".h"):
                out["sha256"][os.path.normpath(os.path.join(d, f))] = sha(os.path.join(base, d, f))
    return out


__all__ = ["BadMapping", "Refused", "axis_of", "integers", "load"]
