"""Tests of the audit tool on our own small example. Run from the repository root (about a minute):

    uv run --with pycparser pytest -q research/code-audit/test_audit.py
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(HERE, "examples")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

pytest.importorskip("pycparser")

import audit  # noqa: E402
import creader  # noqa: E402
import lean_witness  # noqa: E402
import plants  # noqa: E402
import repro  # noqa: E402

SHALLOW = os.path.join(EXAMPLES, "shallow.c")


def read(path):
    with open(path) as f:
        return f.read()


MAPPING = json.loads(read(os.path.join(EXAMPLES, "shallow.json")))
PLANTS = {p["name"]: p for p in json.loads(read(os.path.join(EXAMPLES, "plants.json")))}


def verdicts(result):
    return {k: v["verdict"] for k, v in result["properties"].items()}


def planted(tmp_path, name):
    path = tmp_path / "planted.c"
    path.write_text(plants.plant(read(SHALLOW), PLANTS[name]))
    return str(path)


@pytest.fixture(scope="module")
def good():
    return audit.audit(SHALLOW, MAPPING, samples=200)


def test_good_file_is_verified_and_extraction_is_bit_equal(good):
    assert verdicts(good) == {"a": "DERIVED", "b": "VERIFIED", "c": "VERIFIED", "d": "VERIFIED", "e": "VERIFIED"}
    assert good["extraction test"]["agrees"]


@pytest.mark.parametrize("name, refuted", [
    ("pressure left out of the flux", {"b"}),
    ("the lower speed stated twice", {"b", "c"}),
    ("right update without its second wave clipped", {"c", "e"}),
    ("left update uses the right clip", {"c", "e"}),
    ("0 added to the sound speed", set()),
])
def test_planted_faults(tmp_path, name, refuted):
    r = audit.audit(planted(tmp_path, name), MAPPING, samples=200)
    assert {k for k, v in verdicts(r).items() if v == "REFUTED"} == refuted
    assert r["extraction test"]["agrees"]
    for k in refuted:
        assert r["properties"][k]["recheck"]["agrees"]


def test_a_plant_that_does_not_fit_is_an_error():
    with pytest.raises(ValueError, match="occurs 0 times"):
        plants.plant("double x;", {"name": "p", "replace": [["y", "z", 1]]})


@pytest.mark.parametrize("old, new, message", [
    ("out->fh = u->m;", "if (u->m > 0) out->fh = u->m; else out->fh = u->m;", "If"),
    ("double v = u->m / u->h;\n  out->fh = u->m;", "double v = 1 / 2;\n  out->fh = u->m;", "integer arithmetic"),
    ("sqrt(p->g * u->h)", "pow(p->g * u->h, 0.5)", "pow"),
    ("out->fh = u->m;", "", "never sets"),
    ("out->fh = u->m;", "double w; out->fh = w;", "before it is set"),
])
def test_what_is_not_understood_is_refused_by_name(tmp_path, old, new, message):
    text = read(SHALLOW)
    assert old in text
    path = tmp_path / "x.c"
    path.write_text(text.replace(old, new, 1))
    c = creader.CFile(str(path))
    with pytest.raises(creader.Refused, match=message):
        for fn in ("sw_flux", "sw_speeds"):
            c.extract(fn)


def test_a_failure_gets_a_lean_statement_and_a_running_c_program(tmp_path):
    path = planted(tmp_path, "sound speed with a factor 1/2 under the root")
    r = audit.audit(path, MAPPING, samples=200)
    hit = r["properties"]["b"]["witness"]
    model = audit.Model(path, MAPPING)

    lean = lean_witness.write(model, dict(hit), "b", r["sha256"])
    assert "theorem not_b : ¬ ∀ p u, Admissible p u → (jac p u).charpoly = ∏ i, (X - C (mu p u i))" in lean
    assert "deriv (fun t => flux p (Function.update u j t) i) (u j)" in lean
    assert "sorry" not in lean and "native_decide" not in lean and "axiom " not in lean

    mapping = tmp_path / "m.json"
    mapping.write_text(json.dumps(MAPPING))
    runs = {"file": path, "mapping": str(mapping), "steps": 200, "controls": [
        {"name": "the same file at another state", "file": path, "mapping": str(mapping), "state": {"h": "4", "m": "0", "g": "1"}}]}
    source, binary = tmp_path / "r.c", tmp_path / "r"
    source.write_text(repro.write(runs, str(tmp_path), r, "b"))
    subprocess.run(["gcc", "-O2", "-ffp-contract=off", "-w", str(source), "-o", str(binary), "-lm"], check=True)
    out = subprocess.run([str(binary)], check=True, capture_output=True, text=True).stdout
    assert "state_valid 1, parameters_valid 1" in out and "OUR driver" in out
    line = next(x for x in out.splitlines() if "det(xI - A)" in x)
    det, product = float(line.split("det(xI - A) = ")[1].split()[0]), float(line.rsplit("= ", 1)[1])
    assert abs(det - float(F(hit["det(xI-A)"]))) < 1e-6 and abs(product - float(F(hit["product"]))) < 1e-6
    assert abs(det - product) > 1e-3


# arrays, plain doubles and -D options in a mapping -----------------------------------------------------------------

ARRAYS = os.path.join(EXAMPLES, "shallow_arrays.c")


def arrays(**change):
    with open(ARRAYS[:-1] + "json") as f:
        return {**json.load(f), **change}


def test_arrays_doubles_and_options_give_the_verdicts_of_the_struct_file(good):
    r = audit.audit(ARRAYS, arrays(), samples=400)
    t = r["extraction test"]
    assert verdicts(r) == verdicts(good) and t["bit-equal"] == t["numbers compared"] > 3000
    assert r["defines"] == ["HALF=0.5"]


def test_another_option_is_another_verdict():
    r = audit.audit(ARRAYS, arrays(defines=["HALF=0.25"]), samples=200)
    assert r["defines"] == ["HALF=0.25"] and "REFUTED" in verdicts(r).values()


@pytest.mark.parametrize("change, message", [
    ({"defines": []}, "HALF"),
    ({"components": {}}, "sw_flux: parameter g is not a pointer to a struct"),
    ({"roles": {"u": "state", "g": "parameters", "l": "left"}}, "outer: parameter r is not a pointer to a struct"),
    ({"components": {"u": ["h"], "g": ["g"], "l": ["h", "m"], "r": ["h", "m"]}}, "parameter u has 2 values, the mapping names"),
    ({"components": {"u": ["h", "h"], "g": ["g"], "l": ["h", "m"], "r": ["h", "m"]}}, "parameter u has 2 values, the mapping names"),
    ({"components": {"u": ["h", "m"], "g": ["g"], "l": ["h", "m"], "r": ["h", "q"]}}, "the right state has components"),
    ({"components": {"u": ["h", "m"], "g": ["h"], "l": ["h", "m"], "r": ["h", "m"]}}, "in the state and in the parameters"),
], ids=["no option", "no components", "no role", "too few", "twice", "other names", "state as parameter"])
def test_a_mapping_of_arrays_that_does_not_fit_is_refused(change, message):
    with pytest.raises(creader.Refused, match=message):
        audit.Model(ARRAYS, arrays(**change))


def test_components_in_the_wrong_order_are_seen():
    """r[0] is named m and r[1] is named h: the formulas still fit the compiled code, but not the scheme."""
    names = {**arrays()["components"], "r": ["m", "h"]}
    assert "VERIFIED" not in [verdicts(audit.audit(ARRAYS, arrays(components=names), samples=200))[k] for k in "de"]


def test_structs_that_are_not_in_the_mapping_are_not_guessed(tmp_path):
    path = tmp_path / "s.c"
    with open(os.path.join(EXAMPLES, "shallow.c")) as f:
        path.write_text(f.read())
    with pytest.raises(creader.Refused, match="outer depends on inputs with no role in the mapping"):
        audit.Model(str(path), {**MAPPING, "roles": {"u": "state", "p": "parameters", "l": "left"}})


def test_no_program_is_written_for_arrays_or_options():
    with pytest.raises(creader.Refused, match="only for struct parameters"):
        repro.wrappers(audit.Model(ARRAYS, arrays()), 0)
