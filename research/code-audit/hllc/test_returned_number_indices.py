"""A piece that gets its direction as an index 1 or 2 and also returns a number that is used: examples/indices with three
functions replaced. The estimator gets the states and the index of the normal velocity. `put` gets both indices, writes the
flux through f and returns the total energy density, which the sampler needs in the star region. The entry gets 0 or 1.

Slow (minutes each): -k "correct and 0", -k "correct and 1", -k "not correct".
"""
import os
import sys
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import reading  # noqa: E402
import test_indices as ti  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

SPEEDS = """static void speeds(const float ql[4], const float qr[4], int in, float *sl, float *sm, float *sr)
{
  float rl = ql[0];
  float ul = ql[in];
  float pl = ql[3];
  float rr = qr[0];
  float ur = qr[in];
  float pr = qr[3];
  float al = sqrtf(GAMMA * pl / rl);
  float ar = sqrtf(GAMMA * pr / rr);
  float left = fminf(ul - al, ur - ar);
  float right = fmaxf(ul + al, ur + ar);
  /* before S* */
  float ml = rl * (left - ul);
  float mr = rr * (right - ur);
  *sl = left;
  *sr = right;
  *sm = (pr - pl + ml * ul - mr * ur) / (ml - mr);
}

"""
SAMPLE = """/* writes the flux of one state and returns its total energy density; in, it: where the normal and the transverse
   component are in the flux */
static float put(int in, int it, float rho, float un, float ut, float p, float f[4])
{
  float e = p / (GAMMA - 1.0f) + 0.5f * rho * (un * un + ut * ut);
  f[0] = rho * un;
  f[in] = rho * un * un + p;
  f[it] = rho * un * ut;
  f[3] = un * (e + p);
  return e;
}

static void star(const float q[4], int in, int it, float s, float sm, float f[4])
{
  float e = put(in, it, q[0], q[in], q[it], q[3], f);
  float m = q[0] * (s - q[in]);
  float rs = m / (s - sm);
  float es = rs * (e / q[0] + (sm - q[in]) * (sm + q[3] / m));
  f[0] += s * (rs - q[0]);
  f[in] += s * (rs * sm - q[0] * q[in]);
  f[it] += s * (rs * q[it] - q[0] * q[it]);
  f[3] += s * (es - e);
}

static void sample(const float ql[4], const float qr[4], int in, int it, float at, float sl, float sm, float sr,
                   float f[4])
{
  if (sl >= at) {
    put(in, it, ql[0], ql[in], ql[it], ql[3], f);
  } else if (sr <= at) {
    put(in, it, qr[0], qr[in], qr[it], qr[3], f);
  } else if (sm >= at) {
    star(ql, in, it, sl, sm, f);
  } else {
    star(qr, in, it, sr, sm, f);
  }
}

"""
CALL = "speeds(ql, qr, in, &sl, &sm, &sr);"
TEXT = (Path(ti.FOLDER) / "solver.c").read_text()


def part(first, after):
    return TEXT[TEXT.index(first):TEXT.index(after)]


def solver(folder, speeds=SPEEDS, sample=SAMPLE, call=CALL, change=lambda m: None):
    def mapped(m):
        P = m["pieces"]
        P["estimator"] = {"function": "speeds", "directions": [1, 2],
                          "arguments": {"ql": "left", "qr": "right", "in": "direction", "sl": "SL", "sm": "S*", "sr": "SR"}}
        P["state_to_flux"]["directions"] = [1, 2]
        P["state_to_flux"]["arguments"] = {"in": "direction", "it": "transverse", "rho": "state.rho", "un": "state.un",
                                           "ut": "state.ut", "p": "state.p", "f": "flux"}
        change(m)
    return ti.loaded(folder, [
        (part("static void speeds(", "static float energy("), speeds), (part("static float energy(", "/* in, it: where"), ""),
        (part("/* in, it: where", "/* k: where"), sample), (part("/* the flux of one state", "void face("), ""),
        (ti.PUT, "put(in, it, w.rho, w.un, w.ut, w.p, f);"), (part("speeds(ql[0]", "\n    sample(ql"), call)], mapped)


def edited(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


@pytest.mark.parametrize("axis", [0, 1])
def test_correct(tmp_path, axis):
    """Every verdict is that of the same solver with fixed axes and without a returned number (plain.c)."""
    got = ti.table(solver(tmp_path), axis)
    assert "FAULT" not in got["verdicts"].values() and "BLOCKED" not in got["verdicts"].values()
    assert got["verdicts"] == ti.plain(axis)["verdicts"]
    assert got["roles"] == [] and got["remarks"] == []


@pytest.mark.parametrize("axis", [0, 1])
def test_each_piece_is_read_with_its_indices_and_without_its_number(tmp_path, axis):
    m = solver(tmp_path)
    J, S = w.reading_of(m, axis, str(tmp_path)), reading.read(m, axis)
    assert S["refused"] == {}
    r = w._at(J, "state_to_flux", axis)
    assert r["fixed"] == {"in": 1 + axis, "it": 2 - axis} and r["returns"] == "float"
    assert w._at(J, "estimator", axis)["fixed"] == {"in": 1 + axis}


@pytest.mark.parametrize("axis", [0, 1])
def test_wrong_returned_number(tmp_path, axis):
    """The flux that put writes is right. The energy it returns lacks the transverse velocity."""
    wrong = edited(SAMPLE, "  return e;", "  return p / (GAMMA - 1.0f) + 0.5f * rho * (un * un);")
    got = ti.table(solver(tmp_path, sample=wrong), axis)["verdicts"]
    assert {"H3", "H4"} <= {n for n, v in got.items() if v == "FAULT"}, got


@pytest.mark.parametrize("axis", [0, 1])
def test_wrong_index(tmp_path, axis):
    """The estimator gets the index of the transverse velocity."""
    out = ti.wired(tmp_path, solver(tmp_path, call=edited(CALL, "in", "it")), axis)
    assert out["(i)"]["verdict"] == "FAULT" and "estimator" in out["(i)"]["reason"]


# a path that only the scan finds, as in test_paths.py
SLIVER = ("  if (pl < pr && pr < 1.000001f * pl && ur - ul > 0.7310f * (al + ar) && ur - ul < 0.7311f * (al + ar))\n"
          "    right = right + al;")


@pytest.mark.parametrize("axis", [0, 1])
def test_the_scan_with_1_and_2_at_the_entry(tmp_path, axis):
    """The scan of the estimator takes the axis, not the value of the direction argument."""
    m = solver(tmp_path, speeds=edited(SPEEDS, "  /* before S* */", SLIVER), change=ti.one_two)
    d = m["directions"][axis]
    J, S = w.reading_of(m, d, str(tmp_path)), reading.read(m, d)
    out = w.as_joined(J, jj.states_for(J, 60), S, True)
    print(out["verdict"], out["reason"])
    assert out["scan"]["missing"] and set(out["scan"]["hit"]) == set(out["scan"]["missing"])
    assert out["verdict"] == "TESTED" and not out["open"]
