"""C that never writes `const`, and a threshold that is taken for a floor.

The examples are judged with and without `const` on their pointer parameters: the reports must be equal. Slow (minutes each):
-k "part_a and floor", -k "part_a and struct", -k "part_a and adaptive", -k "part_b", -k "threshold".
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import test_judge as tj  # noqa: E402
sys.path[:] = before

CONST = re.compile(r"(?<!static )\bconst ")          # `static const` constants stay: the reader needs their values
NAMES = ("struct", "floor", "adaptive", "indices")


def strip(folder):
    """Removes `const` from every parameter of every .c and .h below the folder. How many there were."""
    n = 0
    for p in Path(folder).rglob("*.[ch]"):
        text, k = CONST.subn("", p.read_text())
        p.write_text(text)
        n += k
    return n


def loaded(folder, name, edits=(), change=None, const=False):
    path = tj.built(folder, name, edits, change)
    if not const:
        assert strip(folder) >= 13
    return mapping.load(path)


def part_a(folder, m, d):
    return judge.judge_direction(m, d, tempfile.mkdtemp(dir=folder))


def part_b(folder, m, d):
    verdicts, info, _ = jj.direction(m, d, str(folder), 60, 60)
    return {"verdicts": verdicts, **{k: v for k, v in info.items() if k not in ("commands", "slowest")}}


def plain(x):
    """The report without times and peaks of memory ("slowest": the three slowest steps with their seconds), and without the
    names of the temporary folders in the gcc commands (the flags stay)."""
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items() if k not in ("seconds", "cpu_seconds", "slowest", "peak_memory_mb")}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return re.sub(r"\btmp[a-z0-9_]{8}/", "", re.sub(r"/\S*?/(True|False)/", "", str(x)))


def test_plain_keeps_the_flags():
    made = [f"gcc -O2 -I/tmp/a/{x}/struct -c /tmp/a/{x}/struct/e.c -o /tmp/a/{x}/tmp{y}/d0/e.o"
            for x, y in (("True", "ks4owsla"), ("False", "ghg0r_sw"))]
    assert [plain(x) for x in made] == ["gcc -O2 -Istruct -c struct/e.c -o d0/e.o"] * 2
    assert plain(made[0]) != plain(made[1].replace("-O2", "-O3"))


def test_plain_drops_only_the_times():
    def report(slowest, verdict="VERIFIED", limit=60):
        return {"joining_facts": {"slowest": slowest, "time limit": limit}, "verdicts": {"H1": {"verdict": verdict, "seconds": slowest[0][1]}}}
    one, two = [["path 86: reading", 12.9]], [["path 8: (ii-a) empty", 2.7]]
    assert plain(report(one)) == plain(report(two))
    assert plain(report(one)) != plain(report(two, verdict="UNKNOWN"))
    assert plain(report(one)) != plain(report(two, limit=30))


def test_every_example_is_here():
    """`plain` passes numbers, and pointers without `const`, so there is nothing to remove."""
    folders = {p.name for p in Path(tj.EXAMPLES).iterdir()}
    assert folders == {*NAMES, "plain"}
    assert not CONST.search((Path(tj.EXAMPLES) / "plain" / "flux.c").read_text())


@pytest.mark.parametrize("d", [0, 1])
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("part", [part_a, part_b], ids=["part_a", "part_b"])
def test_same_report_without_const(tmp_path, part, name, d):
    got = []
    for const in (True, False):
        folder = tmp_path / str(const)
        folder.mkdir()
        got.append(plain(part(folder, loaded(folder, name, const=const), d)))
    assert got[0] == got[1]
    assert got[0]["remarks"] == []                                          # the floors of `floor` act as floors
    assert "VERIFIED" in json.dumps(got[0]["verdicts"])


# ---------------------------------------------------------------- refused, with the parameter named

START = "  float sr;\n  if (empties"


def starts(line):
    return [("face.c", START, f"  float sr;\n  {line}\n  if (empties")]


def swapped(m):
    a = m["entry"]["arguments"]
    a["ql"], a["out"] = a["out"], a["ql"]


ENERGY = "static float energy(const gas_state *q)\n{\n"
COPY = [("face.c", "    estimate(ql, qr,", "    gas_state a = *ql;\n    estimate(&a, qr,"),
        ("estimate.c", "  *sl = left;", "  *sl = left;\n  ql->p = right;")]
REFUSED = {                                                                # edits, change of the mapping, piece, message
    "an input written in the body": (starts("ql->p = qr->p;"), None, "entry", "ql is written"),
    "written two calls down": ([("face.c", ENERGY, ENERGY + "  q->rho = 1.0f;\n")], None, "entry", "ql is written"),
    "written on one branch": (starts("if (at > 1.0f) qr->p = 1.0f;"), None, "entry", "qr is written"),
    "an output never written": ([("estimate.c", "  *sm = (", "  left = (")], None, "estimator", "sm is only read"),
    "left and out exchanged": ([], swapped, "entry", "ql"),
    "a piece that writes its input": ([("estimate.c", "  *sl = left;", "  *sl = left;\n  ql->p = right;")], None, "entry",
                                      "ql is written"),
    "a piece that writes a copy": (COPY, None, "estimator", "ql is written"),
}


@pytest.mark.parametrize("row", list(REFUSED))
def test_refused_without_const(tmp_path, row):
    edits, change, piece, word = REFUSED[row]
    path = tj.built(tmp_path, "struct", edits, change)
    strip(tmp_path)
    for f in (mapping.load, judge.judge):                                   # so there is no verdict on anything
        with pytest.raises(mapping.BadMapping) as e:
            f(path)
        assert piece in str(e.value) and word in str(e.value), str(e.value)


def test_a_constant_without_const_is_refused(tmp_path):
    """`static const float gam` without its `const` could change, so no verdict rests on its value."""
    r = tj.judged(tmp_path, "plain", [("flux.c", "static const float gam", "static float gam")])
    assert "gam" in r["refused"]["entry"] and set(tj.short(r).values()) == {"UNKNOWN"}


# ---------------------------------------------------------------- planted mistakes are still found

def test_planted_mistake_of_part_a(tmp_path):
    edits, faults, _, _ = tj.HLLC["sstar_sign_of_dp"]
    got = []
    for const in (True, False):
        folder = tmp_path / str(const)
        folder.mkdir()
        got.append(tj.short(part_a(folder, loaded(folder, "struct", edits, const=const), 0)))
    assert got[0] == got[1] and {got[1][n] for n in faults.split()} == {"FAULT"}


def test_planted_swap_of_part_b(tmp_path):
    name, changes = own.SWAPS["outputs: SL and SR, after S* is computed"]
    got = []
    for const in (True, False):
        folder = tmp_path / str(const)
        folder.mkdir()
        path = own.solver(folder, own.c_file(name, *changes))
        if not const:
            assert strip(folder)
        out = part_b(folder, mapping.load(str(path)), 0)["verdicts"]
        got.append({c: (v["verdict"], v["reason"]) for c, v in out.items()})
    assert got[0] == got[1]
    assert got[1]["(ii-d)"][0] == "FAULT" and "SL and SR" in got[1]["(ii-d)"][1]


# ---------------------------------------------------------------- a threshold is not a floor

def thin(what="rho", op="<"):
    """Below THIN a side counts as empty, so the code takes the route of the vacuum."""
    return [("face.c", '#include "gas.h"\n', '#include "gas.h"\n\n#define THIN 0.01f\n'),
            ("face.c", "  if (qr->u[dim] - ql->u[dim] >=",
             f"  if (ql->{what} {op} THIN || qr->{what} {op} THIN) return 1;\n  if (qr->u[dim] - ql->u[dim] >=")]


def floors(**f):
    return lambda m: m.update(floors=f)


def remarks(folder, name, edits=(), change=None, d=0):
    m = loaded(folder, name, edits, change, const=True)
    S = reading.read(m, d)
    return sp.floor_remarks(S, judge.H.lab(S, tempfile.mkdtemp(dir=folder))["entry"])


def record_of(r):
    """The record judge.py writes, with this one direction in it."""
    return {"mapping": "mapping.json", "compiler": "gcc", "flags": [], "build": "", "directions": [r]}


def test_threshold_left_out_of_the_floors(tmp_path):
    r = tj.judged(tmp_path, "struct", thin())
    got = tj.short(r)
    assert got["V5"] == "FACT" and {got[n] for n in ("H2", "H3", "H6")} == {"FAULT"}
    assert all(got[n] == "UNKNOWN" for n in ("H1", "H4", "H5", "H7", "H10", "H11", "H13", "H15"))
    assert r["remarks"] == [] and "REMARK" not in judge.summary(record_of(r))
    named = [n for n, v in r["verdicts"].items() if any(x.startswith(judge.THIN_GAS) for x in v.get("notes", []))]
    assert named and {got[n] for n in named} == {"FAULT"}, {n: v.get("notes") for n, v in r["verdicts"].items()}
    assert "every kept witness has a rho below 0.01, " in judge.summary(record_of(r))


def test_the_constant_is_named_only_if_every_kept_witness_is_below_it():
    def row(*rho, verdict="FAULT"):
        return {"verdict": verdict, "witnesses": [{"WL": [x, "0", "0", "1"], "WR": ["1", "0", "0", "1/3"]} for x in rho]}
    rho, p = (0, judge.Q(1, 100)), (3, judge.Q(1, 2))
    below = judge.small_gas(row("1/200", "1e-05 (irrational)"), [rho])
    assert len(below) == 1 and "a rho below 0.01" in below[0] and "sample" in below[0]
    assert judge.small_gas(row("1/200", "1/100"), [rho]) == [] == judge.small_gas(row(), [rho])
    assert "a p below 0.5" in judge.small_gas(row("1"), [rho, p])[0]
    assert judge.small_gas(row("1/200", verdict="UNKNOWN"), [rho]) == []
    paths = {"a": row("1/200"), "b": row("1", verdict="UNKNOWN")}
    assert judge.small_gas({"verdict": "FAULT", "paths": paths}, [rho]) and not judge.small_gas(
        {"verdict": "FAULT", "paths": {**paths, "c": row("1")}}, [rho])


def test_threshold_listed_as_a_floor(tmp_path):
    """What the wrong mapping hides: the region leaves the verdicts and is seen only where "a floor acts". The remark says so."""
    r = tj.judged(tmp_path, "struct", thin(), floors(rho="0.01"))
    got = tj.short(r)
    assert {got[n] for n in ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H10", "H11", "H13", "H15", "V5")} == {"VERIFIED"}
    assert {r["verdicts"][n]["with_floors"]["verdict"] for n in ("H2", "H3", "H6", "V5")} == {"REFUTED"}
    assert len(r["remarks"]) == 1 and r["remarks"][0].startswith("floors.rho = 0.01 is not seen to act as a floor")
    assert "  REMARK: floors.rho" in judge.summary(record_of(r))


def test_threshold_in_part_b(tmp_path):
    seen = []
    for change in (None, floors(rho="0.01")):
        folder = tmp_path / str(len(seen))
        folder.mkdir()
        m = loaded(folder, "struct", thin(), change, const=True)
        x = part_b(folder, m, 0)
        assert not {"FAULT", "BLOCKED"} & {v["verdict"] for v in x["verdicts"].values()}         # a remark is no verdict
        shown = jj.show({"file": "", "gcc": "", "notes": [], "directions": {0: x}})
        assert ("  REMARK: floors.rho" in shown) == bool(x["remarks"])
        seen.append(len(x["remarks"]))
    assert seen == [0, 1]


FMAX = "a.rho = fmaxf(ql->rho, SMALL_RHO);"
ZERO = "".join(f"    out->f[{k}] = 0.0f;\n" for k in range(4))
FIXED = [thin()[0], ("face.c", "  if (empties(", f"  if (ql->rho <= THIN || qr->rho <= THIN) {{\n{ZERO}  }} else if (empties(")]
IFS = "a.rho = ql->rho;\n  if (a.rho < SMALL_RHO) a.rho = SMALL_RHO;"


@pytest.mark.parametrize("name,edits,change,said", [
    ("floor", (), None, []),
    ("floor", [("face.c", FMAX, IFS)], None, []),
    ("struct", thin("p"), floors(p="0.01"), ["floors.p"]),
    ("struct", (), floors(rho="0.01", p="0.01"), ["floors.rho", "floors.p"]),                  # the code has no such number
    ("floor", [("face.c", FMAX, FMAX.replace("SMALL_RHO", "2.0f * SMALL_RHO"))], None, []),    # below: raised to the same value
    ("floor", [("face.c", FMAX, "a.rho = ql->rho < SMALL_RHO ? 1.0f : ql->rho;")], None, ["floors.rho"]),
    ("struct", thin(op="<="), floors(rho="0.01"), ["floors.rho"]),                              # the vacuum's flux still depends on rho
    ("struct", FIXED, floors(rho="0.01"), []),                                                 # NOT seen, see floor_remarks
], ids=["floor", "floor with if", "threshold on p", "no such number", "larger floor", "another value", "not above", "fixed result"])
@pytest.mark.parametrize("d", [0, 1])
def test_remark(tmp_path, name, edits, change, said, d):
    assert [x.split(" = ")[0] for x in remarks(tmp_path, name, edits, change, d)] == said
