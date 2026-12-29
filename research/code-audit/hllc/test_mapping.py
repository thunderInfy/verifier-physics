"""The mapping loader: what it refuses."""
import copy
import json
import os
import shutil
import sys

import pytest

pytest.importorskip("pycparser")
HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(HERE, "examples")
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import mapping  # noqa: E402

sys.path[:] = before


def given(name):
    with open(os.path.join(EXAMPLES, name, "map.json")) as f:
        return json.load(f)


def tried(tmp_path, name, m):
    shutil.copytree(EXAMPLES, tmp_path / "x", dirs_exist_ok=True)
    path = tmp_path / "x" / name / "map.json"
    path.write_text(m if isinstance(m, str) else json.dumps(m))
    return mapping.load(str(path))


@pytest.mark.parametrize("name", ["struct", "plain", "floor", "adaptive"])
def test_loads(name):
    m = mapping.load(os.path.join(EXAMPLES, name, "map.json"))
    assert set(m["entry"]["out"].values()) == {"flux.rho", "flux.m0", "flux.m1", "flux.E"}
    assert m["sha256"]["mapping"] and len(m["sha256"]) >= 2


def put(m, path, value):
    *way, last = path
    for k in way:
        m = m[k]
    if value is None:
        del m[last]
    else:
        m[last] = value


A = ("entry", "arguments")
EST, SAM = ("pieces", "estimator"), ("pieces", "sampler")
REFUSED = [
    ("struct", ("formula",), "S* = ...", "unknown keys"),
    ("struct", ("tolerance",), 1e-6, "unknown keys"),
    ("struct", ("entry", "expected"), "VERIFIED", "unknown keys"),
    ("struct", (*EST, "skip"), [3], "unknown keys"),
    ("struct", ("pieces", "limiter"), {}, "unknown keys"),
    ("struct", ("g",), None, "missing keys"),
    ("struct", ("pieces", "sampler"), None, "missing keys"),
    ("struct", ("pieces", "sampler"), "none", "cannot be"),
    ("struct", ("g",), 1.6666, "as a string"),
    ("struct", ("g",), "1", "larger than 1"),
    ("struct", ("g",), "five thirds", "not a number"),
    ("struct", (*A, "ql"), "right", "used twice"),
    ("struct", (*A, "qr"), None, "no role for the arguments"),
    ("struct", (*A, "zz"), "other", "no argument"),
    ("struct", (*A, "at"), "SL", "cannot be"),
    ("struct", (*A, "at"), "other", "'position' is missing"),
    ("struct", (*A, "at"), "direction", "not an integer"),
    ("struct", (*A, "out"), "left", "no member"),
    ("struct", (*A, "ql"), "SL", "is a struct"),
    ("struct", ("entry", "function"), "faces", "no function"),
    ("struct", ("entry", "absent"), ["left"], "cannot be absent"),
    ("struct", ("entry", "absent"), ["position"], "listed as absent"),
    ("struct", ("state", "p"), None, "the components are"),
    ("struct", ("state", "p"), "rho", "used twice"),
    ("struct", ("state", "p"), "E", "the components are"),
    ("struct", ("state", "rho"), "pressure", "the components are"),
    ("struct", ("state",), {"r": "rho", "u[0]": "u0", "u[1]": "u1", "p": "p"}, "no member"),
    ("struct", ("state",), "none", '"none"'),
    ("struct", ("flux", "f[3]"), None, "the components are"),
    ("struct", ("directions",), [0, 0], "two different"),
    ("struct", ("directions",), "none", '"none"'),
    ("struct", (*EST, "arguments", "sl"), "SR", "used twice"),
    ("struct", (*EST, "arguments", "sm"), "other", "cannot be"),
    ("struct", (*SAM, "arguments", "sm"), "other", "'S\\*' is missing"),
    ("struct", (*SAM, "function"), "estimate", "no argument|two jobs"),
    ("struct", ("pieces", "vacuum_test", "returns"), None, "returns"),
    ("struct", ("pieces", "vacuum_test", "returns"), "2=vacuum", "returns"),
    ("struct", ("pieces", "vacuum_test"), "none", "no vacuum test"),
    ("plain", ("pieces", "state_to_flux"), None, "exactly when"),
    ("plain", (*A, "vl"), "left.w", "not complete"),
    ("plain", (*EST, "absent"), ["direction"], "not complete"),
    ("plain", (*SAM, "arguments", "sl"), "S*", "used twice"),
    ("floor", ("floors",), {}, "none"),
    ("floor", ("floors",), {"T": "1"}, "unknown keys"),
    ("floor", ("floors", "p"), "-1", "positive"),
    ("floor", ("sources",), "x.c", "list of strings"),
    ("floor", ("sources",), ["nothing.c"], "cannot read"),
]


@pytest.mark.parametrize("name,path,value,message", REFUSED, ids=[f"{i}-{'.'.join(r[1])}" for i, r in enumerate(REFUSED)])
def test_refused(tmp_path, name, path, value, message):
    m = copy.deepcopy(given(name))
    put(m, path, value)
    with pytest.raises(mapping.BadMapping, match=message):
        tried(tmp_path, name, m)


def test_a_key_given_twice_is_refused(tmp_path):
    text = json.dumps(given("struct")).replace('"g": "5/3"', '"g": "5/3", "g": "7/5"')
    with pytest.raises(mapping.BadMapping, match="there twice"):
        tried(tmp_path, "struct", text)
