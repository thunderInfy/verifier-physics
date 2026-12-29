"""60 small C functions that were written without sight of the reader (examples/ordinary_c_cases.c): what the reader reads of
them, and whether that is the compiled C, bit for bit.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/test_ordinary_cases.py

OUTCOME has the result of each case as it was found on the first run. Neither the reader nor the C was changed to reach it.
A case that is read is compared on the inputs of `branches.make_inputs` and on those of `states` below, in these builds:
    -O0 and -O2 with the flags of evaluate.py alone, by `branches.test_paths`, which also compares how often each line ran;
    the audited flags (-ffinite-math-only -fno-signed-zeros) and the IEEE build, by `ieee.compare`, and an IEEE build at -O0;
    the C made double, with our reading made double, by `double.check_reading`.
The sign of a zero is compared in every build but the audited one, where -fno-signed-zeros lets gcc give either zero. The
audited flags without that one ("signed") are a build of their own, where the sign is compared.
Run this file as a program for the numbers of each case.
"""
import copy
import functools
import hashlib
import math
import pathlib
import random
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE / "hllc"), str(HERE)]
try:
    import branches
    import double
    import ieee
    import wiring
    from creader import CFile
    from cvalues import Refused, narrow
    from evaluate import Compiled
finally:
    del sys.path[:2]

C = HERE / "examples" / "ordinary_c_cases.c"
SHA256 = "a61178c76665e8f946792d9112dd58c366a161bfac6aa15534f9bc8cd9622597"
AUDITED = ["-ffinite-math-only", "-fno-signed-zeros"]
SAMPLES = 1000      # random states of make_inputs, and again of `states`

INSIDE = "operator = inside an expression"
COMPOUND = "operator {} inside another assignment"
STRUCTS = "declaration of {}: a local array is read if it has doubles or floats and one size"
TARGET = "pointer {} is set to &"
REFUSED = {
    3: "write through a pointer in deposit, called inside an expression",
    5: COMPOUND.format("+="), 6: INSIDE, 7: INSIDE, 8: TARGET.format("normal"), 10: INSIDE, 11: INSIDE,
    12: COMPOUND.format("-="), 20: INSIDE, 24: "expression of kind StructRef used as a condition",
    29: TARGET.format("down"), 32: COMPOUND.format("*="), 34: STRUCTS.format("state"), 42: STRUCTS.format("jump"),
    43: ".plus.p = s->p in a list; only one name of a member", 45: TARGET.format("wall"), 46: STRUCTS.format("q"),
    48: "pointer argument that is neither a parameter nor &local", 60: COMPOUND.format("*="),
}
AGREES = [k for k in range(1, 61) if k not in REFUSED]
FREE_ZERO = [14, 17, 21, 23, 58]     # the audited build gives the other zero somewhere, because of -fno-signed-zeros
UNREACHABLE = {13: [0]}             # u > 0 and -u > 0
PLANTS = [      # (case, a piece of its C, what a wrong reading would take it for)
    (1, "common = pf = pc;", "pf = pc; common = pc;"),                      # the value of an assignment is not rounded
    (14, "!inside * v;", "inside ? 0.0f : v;"),                             # differs in the sign of zero alone
    (15, "smooth * l->v;", "(smooth ? l->v : 0.0f);"),                      # the same
    (23, "s->rho > 0.1 &&", "s->rho > 0.1f &&"),                            # differs at one float
    (49, "t.u += impulse;", "t.u += (float)impulse;"),
    (50, "0.1f * s->p;", "0.1 * s->p;"),
    (54, "1.0f - (float)decay;", "1.0 - decay;"),
    (59, ": (float)u;", ": u;"),
]
EDGES = [0.0, -0.0, 1.0, -1.0, 0.5, 2.0, -2.0, 0.1, 0.125, 1/3, 1 + 2.0**-23, 1 + 2.0**-24, 1 + 3*2.0**-24, 1 - 2.0**-25,
         16777217.0, -16777217.0, 1e-45, -1e-45, 1e-38, 1e30, -1e30]


def beside(x, up, single):
    return branches.beside(x, up, "float" if single else "double")


def states(names, floats, samples, seed=2918):
    """States over many orders of magnitude, then edges: equal left and right, either zero, tenths, halfway cases of float."""
    rng = random.Random(seed)

    def fit(n, x):
        return narrow(x) if n in floats else x

    def number(n, low, high):
        return fit(n, rng.choice((1, -1)) * rng.uniform(1, 10) * 10.0**rng.randint(low, high))

    def twin(n):
        return "r" + n[1:] if n.startswith("l") and "r" + n[1:] in names else None

    out = []
    for k in range(samples):        # a scale for each number, one for all of them, or very large and very small numbers
        low, high = [(-6, 6), (0, 0), (-3, 3), (-30, 30)][k % 4] if k % 2 else (s := rng.randint(-8, 8), s)
        out.append({n: number(n, low, high) for n in names})
    for k in range(samples // 2):
        env = {n: number(n, -2, 2) for n in names}
        for n in rng.sample(names, rng.randint(1, len(names))):
            x = rng.choice(EDGES)
            env[n] = fit(n, x)
            if rng.random() < 0.3 and math.isfinite(y := beside(env[n], rng.random() < 0.5, n in floats)):
                env[n] = y
        for n in names:
            if twin(n) and k % 3 == 0:
                env[twin(n)] = env[n] if k % 2 or rng.random() < 0.5 else beside(env[n], rng.random() < 0.5, True)
        out.append(env)
    for n in names:                 # each input at each edge, the others ordinary, and all inputs at the same edge
        out += [{**{m: number(m, 0, 0) for m in names}, n: fit(n, x)} for x in EDGES]
    out += [{n: fit(n, x) for n in names} for x in EDGES]
    return out


def bits(xs):
    return [ieee._kind(x) if x != x else branches.bits(x) for x in xs]


@functools.cache
def parsed(cflags=()):
    return CFile(str(C), cflags=list(cflags))


def read(k, cflags=AUDITED):
    f = parsed(tuple(cflags))
    return f, f.extract_paths(f"case_{k:02}")


def build(folder):
    """The builds of all cases that are read, made once: {name: the build}. Under "double" the copy in double, or Stopped."""
    f = parsed(tuple(AUDITED))
    code = Compiled(f, [f"case_{k:02}" for k in AGREES], [], str(folder / "first"))
    code.folder = str(folder / "first")
    audited = wiring.audited_flags({"build": None, "cfile": f})
    builds = {n: wiring.rebuilt(code, str(folder / n), flags)[0] for n, flags in
              (("audited", audited), ("signed", [*audited, "-fsigned-zeros"]), ("IEEE", ieee.ieee_flags(audited)),
               ("O0", [*ieee.ieee_flags(audited), "-O0"]))}
    try:
        builds["double"] = double.doubled(code, str(folder / "double"), audited)[0]
    except double.Stopped as e:
        builds["double"] = e
    return builds


def of_case(code, outputs):
    """The build with its outputs in the order of the reading."""
    code = copy.copy(code)
    code.outputs = outputs
    return code


def compare(k, made, samples=SAMPLES, mine=None):
    """The numbers of one case that is read, with every difference in "bad". mine: the C to read, if not the C compiled."""
    name, out = f"case_{k:02}", {"bad": []}
    plain = parsed()
    f = mine or plain
    r = f.extract_paths(name)
    first = branches.test_paths(plain, name, f.table, r["paths"], r["names"], {}, samples)
    out["bad"] += first["bad"]
    out |= {"inputs": first["inputs"], "not compared": first["skipped"]}

    f = mine or parsed(tuple(AUDITED))
    r = f.extract_paths(name)
    paths = r["paths"]
    builds = {n: of_case(made[n], paths[0].out_names) for n in ("audited", "signed", "IEEE", "O0")}
    floats = builds["IEEE"].floats[name]
    envs = first["envs"] + states(r["names"], floats, samples)
    out |= {"states": len(envs), "fields": len(paths[0].out), "zero sign, audited": 0, "inf or NaN": 0, "either zero": 0}
    hit = [0]*len(paths)
    for env in envs:
        got = {n: c.call(name, env) for n, c in builds.items()}
        reading = ieee.carry(f.table, paths, env)
        answer = ieee.compare(reading, got["audited"], got["IEEE"])
        ways = [bits(way) for _, way in reading.ways]
        for n, _ in reading.ways:
            hit[n] += 1
        out["inf or NaN"] += not reading.finite
        out["either zero"] += len(ways) > 1
        wrong = [] if answer.status == ieee.AGREES or answer.reason == ieee.cannot(reading) else [answer.reason]
        wrong += [f"{n} gives other bits" for n in ("IEEE", "O0") if bits(got[n]) not in ways]
        if reading.finite and bits(got["signed"]) not in ways:      # it still assumes that there is no inf and no NaN
            wrong.append("the audited build with signed zeros gives other bits")
        out["zero sign, audited"] += bits(got["audited"]) not in ways and not wrong
        if wrong:
            out["bad"].append(f"{wrong}: ours {[w for _, w in reading.ways]}, C {got}, at {env}")
    out["per path"] = hit

    if isinstance(made["double"], double.Stopped):
        out["double"] = f"no double copy: {made['double']}"
        return out
    twice = of_case(made["double"], paths[0].out_names)
    d = double.check_reading(f.table, paths, twice, name, envs, {}, samples)
    out["double"], out["double inputs"], out["double skipped"] = d.status, d.inputs, d.skipped
    out["double per path"] = d.in_double
    out["bad"] += d.mismatches
    mine = double.double_paths(f.table, paths)
    for env in envs:                # check_reading takes either zero, and leaves out inf and NaN
        reading, theirs = ieee.carry(f.table, mine, env), twice.call(name, env)
        if bits(theirs) not in [bits(way) for _, way in reading.ways]:
            out["bad"].append(f"in double: ours {reading.ways}, C {theirs}, at {env}")
    return out


def test_the_file_is_the_one_that_was_written():
    assert hashlib.sha256(C.read_bytes()).hexdigest() == SHA256
    assert len(AGREES) == 41 and len(REFUSED) == 19


@pytest.mark.parametrize("k", sorted(REFUSED), ids="case_{:02}".format)
def test_refused(k):
    for cflags in ([], AUDITED):
        with pytest.raises(Refused) as e:
            read(k, cflags)
        assert REFUSED[k] in str(e.value)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return build(tmp_path_factory.mktemp("cases"))


@pytest.mark.parametrize("k", AGREES, ids="case_{:02}".format)
def test_agrees(k, made):
    r = compare(k, made)
    assert not r["bad"], (len(r["bad"]), r["bad"][:3])
    assert r["states"] >= 2*SAMPLES
    assert [n for n, hits in enumerate(r["per path"]) if not hits] == UNREACHABLE.get(k, [])
    assert bool(r["zero sign, audited"]) == (k in FREE_ZERO)
    assert r["double"] == ieee.AGREES


def test_the_path_of_case_13_without_a_state_is_impossible():
    f = parsed()
    r = f.extract_paths("case_13")
    report = branches.test_paths(f, "case_13", f.table, r["paths"], r["names"], {}, 200)
    missing = [x for x in branches.not_hit(f.table, r["paths"], {}, report) if x["what"] == "path 1"]
    assert len(missing) == 1 and missing[0]["impossible"]


@pytest.mark.parametrize("k, right, wrong", PLANTS, ids=[f"case_{k:02}" for k, *_ in PLANTS])
def test_a_misreading_is_found(k, right, wrong, made, tmp_path):
    """The comparison can fail: our reading of a changed C, against the builds of the C as it is."""
    head, body = C.read_text().split(f"void case_{k:02}(")
    assert right in body
    other = tmp_path / C.name
    other.write_text(f"{head}void case_{k:02}({body.replace(right, wrong, 1)}")
    assert compare(k, made, 400, CFile(str(other), cflags=[]))["bad"]


if __name__ == "__main__":
    import tempfile
    import time
    import traceback
    with tempfile.TemporaryDirectory() as tmp:
        libraries = build(pathlib.Path(tmp))
        for case in map(int, sys.argv[1:] or AGREES):
            start = time.time()
            try:
                result = compare(case, libraries)
                print(f"case_{case:02} differences {len(result['bad'])}", {a: b for a, b in result.items() if a != "bad"},
                      f"{time.time() - start:.1f} s", *(x[:900] for x in result["bad"][:2]), sep="\n    ", flush=True)
            except Exception:
                print(f"case_{case:02} EXCEPTION", traceback.format_exc()[-1500:], flush=True)
