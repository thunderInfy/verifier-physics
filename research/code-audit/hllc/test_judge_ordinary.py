"""The judge, both halves, on one correct HLLC solver written twice: examples/struct in the small C that we read first, and the
same formulas here in ordinary C: assignments as values, comparisons and logic as int values, local pointers, lists in braces and
whole structs copied. The verdicts must be the same. Then mistakes planted in the new forms: each must be a FAULT.

A test takes minutes. Groups to run side by side: -k same_verdicts, -k planted.
"""
import os
import sys
import tempfile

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

sys.path[:] = before

ESTIMATE = """#include <math.h>
#include "gas.h"

void estimate(const gas_state *ql, const gas_state *qr, int dim, float *sl, float *sm, float *sr)
{
  const gas_state *l = ql, *r = qr;
  const float a[2] = {sqrtf(GAMMA * l->p / l->rho), sqrtf(GAMMA * r->p / r->rho)};
  float left, right;
  *sl = left = fminf(l->u[dim] - a[0], r->u[dim] - a[1]);
  *sr = right = fmaxf(l->u[dim] + a[0], r->u[dim] + a[1]);
  float m[2] = {l->rho * (left - l->u[dim]), r->rho * (right - r->u[dim])};
  *sm = (r->p - l->p + m[0] * l->u[dim] - m[1] * r->u[dim]) / (m[0] - m[1]);
}
"""
FACE = """#include <math.h>
#include "gas.h"

static float energy(const gas_state *q)
{
  const gas_state w = *q;
  return w.p / (GAMMA - 1.0f) + 0.5f * w.rho * (w.u[0] * w.u[0] + w.u[1] * w.u[1]);
}

static void sample(const gas_state *ql, const gas_state *qr, int dim, float at, float sl, float sm, float sr,
                   gas_flux *out)
{
  int other = (dim + 1) % 2;
  int before = sl >= at, after = !before && sr <= at;
  int left = before || (!after && sm >= at);
  const gas_state *q = left ? ql : qr;
  float s, u, e, mass;
  gas_flux f = {0};
  s = left ? sl : sr;
  u = q->u[dim];
  e = energy(q);
  f.f[0] = mass = q->rho * u;
  f.f[1 + dim] = mass * u + q->p;
  f.f[1 + other] = mass * q->u[other];
  f.f[3] = u * (e + q->p);
  if (!before && !after) {
    gas_state star = *q;
    float m, es;
    m = q->rho * (s - u);
    star.rho = m / (s - sm);
    star.u[dim] = sm;
    es = star.rho * (e / q->rho + (sm - u) * (sm + q->p / m));
    f.f[0] += s * (star.rho - q->rho);
    f.f[1 + dim] += s * (star.rho * star.u[dim] - q->rho * u);
    f.f[1 + other] += s * (star.rho * star.u[other] - q->rho * q->u[other]);
    f.f[3] += s * (es - e);
  }
  *out = f;
}

static int empties(const gas_state *ql, const gas_state *qr, int dim)
{
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  return qr->u[dim] - ql->u[dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f);
}

static void vacuum(const gas_state *ql, const gas_state *qr, int dim, float at, gas_flux *out)
{
  int other = (dim + 1) % 2;
  float al = sqrtf(GAMMA * ql->p / ql->rho);
  float ar = sqrtf(GAMMA * qr->p / qr->rho);
  float ul = ql->u[dim], ur = qr->u[dim];
  float un, ut, mass;
  gas_state w;
  if (ul - al >= at) {
    w = *ql;
  } else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {
    float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);
    w = (gas_state){.p = ql->p * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f)), .rho = ql->rho * powf(a / al, 2.0f / (GAMMA - 1.0f))};
    w.u[dim] = at + a;
    w.u[other] = ql->u[other];
  } else if (ur + ar <= at) {
    w = *qr;
  } else if (ur - 2.0f * ar / (GAMMA - 1.0f) < at) {
    float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);
    w = (gas_state){.p = qr->p * powf(a / ar, 2.0f * GAMMA / (GAMMA - 1.0f)), .rho = qr->rho * powf(a / ar, 2.0f / (GAMMA - 1.0f))};
    w.u[dim] = at - a;
    w.u[other] = qr->u[other];
  } else {
    w = (gas_state){0};
  }
  un = w.u[dim];
  ut = w.u[other];
  out->f[0] = mass = w.rho * un;
  out->f[1 + dim] = mass * un + w.p;
  out->f[1 + other] = mass * ut;
  out->f[3] = un * (w.p / (GAMMA - 1.0f) + 0.5f * w.rho * (un * un + ut * ut) + w.p);
}

void face(const gas_state *ql, const gas_state *qr, int dim, float at, gas_flux *out)
{
  float sl, sm, sr;
  int empty = empties(ql, qr, dim);
  if (empty) {
    vacuum(ql, qr, dim, at, out);
  } else {
    estimate(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, out);
  }
}
"""
TEXT = {"estimate.c": ESTIMATE, "face.c": FACE}
OLD = {}
for _name in TEXT:
    with open(os.path.join(own.STRUCT, _name)) as _f:
        OLD[_name] = _f.read()


def solver(folder, text, edits=()):
    """The mapping of examples/struct on these C files, after the edits (file, old, new)."""
    path = own.solver(str(folder), text["estimate.c"])
    face = text["face.c"]
    for file, old, new in edits:
        assert file == "face.c", file
        face = own.changed(face, (old, new))
    with open(os.path.join(folder, "face.c"), "w") as f:
        f.write(face)
    return mapping.load(str(path))


def flux(folder, text, d, edits=()):
    """The table of judge.py for one direction."""
    m = solver(folder, text, edits)
    return judge.judge_direction(m, d, tempfile.mkdtemp(dir=folder))


def table(r):
    return {n: x["verdict"] for n, x in r["verdicts"].items()}


@pytest.mark.parametrize("d", [0, 1])
def test_same_verdicts_of_the_flux(tmp_path, d):
    old, new = (flux(tmp_path / n, t, d) for n, t in (("old", OLD), ("new", TEXT)))
    assert table(new) == table(old)
    assert "VERIFIED" in table(new).values() and "FAULT" not in table(new).values()
    assert new["refused"] == old["refused"] == {} and new["role_check"] == [] and new["blocked"] == old["blocked"] == []
    assert new["join_check"]["differ"] == 0 and new["join_check"]["compared"] > 1000


@pytest.mark.parametrize("d", [0, 1])
def test_same_verdicts_of_the_speeds_and_the_wiring(tmp_path, d):
    got = {}
    for n, t in (("old", OLD), ("new", TEXT)):
        m = solver(tmp_path / n, t)
        (tmp_path / n / "build").mkdir()
        out, info, _ = jj.direction(m, d, str(tmp_path / n / "build"))
        got[n] = {c: v["verdict"] for c, v in out.items()}
        print(n, info["not checked in double"], {c: v["reason"] for c, v in out.items()})
        assert not info["not checked in double"]
    assert got["new"] == got["old"] and set(got["new"].values()) <= {"VERIFIED", "TESTED"}


F = "face.c"
PLANTS = {  # name: (edits, the properties that must be FAULT)
    # the right state taken through the alias of the left one
    "pointer: both sides of the fan are the left state": (
        [(F, "const gas_state *q = left ? ql : qr;", "const gas_state *q = left ? ql : ql;")], "H3 H4 H5"),
    # the star state starts as a copy of the wrong side: only the transverse momentum of the right star is wrong
    "copy: the star state starts from the left state": (
        [(F, "gas_state star = *q;", "gas_state star = *ql;")], "H3 H4 H5 H6 H15"),
    # the sign of S* tested the wrong way round
    "logic: the side of the contact": (
        [(F, "(!after && sm >= at)", "(!after && sm < at)")], "H3 H5 H6 H10"),
    # the pressure is left out of the list, so it is zero
    "list: the pressure in the left fan is not named": (
        [(F, ".p = ql->p * powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f)), ", "")], "V1"),
    # the mass flux is the density: the chain gives it to both sides
    "chain: the mass flux without the velocity": (
        [(F, "f.f[0] = mass = q->rho * u;", "f.f[0] = mass = q->rho;")], "H1 H2 H3 H4 H5 H6 H10"),
}


@pytest.mark.parametrize("name", list(PLANTS))
def test_planted_mistake_in_a_new_form(tmp_path, name):
    edits, broken = PLANTS[name]
    r = flux(tmp_path, TEXT, 0, edits)
    got = table(r)
    print({n: v for n, v in got.items()})
    assert r["refused"] == {} and r["blocked"] == [] and r["join_check"]["differ"] == 0
    assert {n: got[n] for n in broken.split()} == dict.fromkeys(broken.split(), "FAULT")
    for n in broken.split():
        assert any(row.get("witness") for row in r["verdicts"][n]["paths"].values() if row["verdict"] == "FAULT"), n


def test_planted_mistake_in_the_speeds(tmp_path):
    """The right state through the alias of the left one, in the estimator: S* is wrong. The same mistake in the old style has the
    same verdicts."""
    said = {}
    for n, texts, *change in (("old", OLD, "qr->", "ql->"), ("new", TEXT, "*r = qr;", "*r = ql;")):
        new = texts["estimate.c"].replace(*change)
        assert new != texts["estimate.c"]
        m = solver(tmp_path / n, {**texts, "estimate.c": new})
        (tmp_path / n / "build").mkdir()
        said[n], _, _ = jj.direction(m, 0, str(tmp_path / n / "build"))
        print(n, {c: (v["verdict"], v["reason"]) for c, v in said[n].items()})
    one, two, estimate = jj.SPEED_CHECKS[:3]
    assert said["new"][one]["verdict"] == "FAULT" and said["new"][one]["witness"]
    assert "VERIFIED" not in (said["new"][two]["verdict"], said["new"][estimate]["verdict"])
    assert {c: v["verdict"] for c, v in said["new"].items()} == {c: v["verdict"] for c, v in said["old"].items()}
