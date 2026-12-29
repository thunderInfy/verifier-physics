"""Our own speed estimators in C, for the tests of `judge_join.py`. Written from the formulas in PROPERTIES.md.

`c_file(name, *changes)` gives the text of `estimate.c` for the solver of `examples/struct/`; a change is (old, new), and
old must be there exactly once. `solver(folder, text, ...)` writes a whole solver with its mapping file.
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
STRUCT = os.path.join(HERE, "examples", "struct")

HEAD = """#include <math.h>
#include "gas.h"
%s
void estimate(const gas_state *ql, const gas_state *qr, int dim, float *sl, float *sm, float *sr)
{
  float rl = ql->rho, ul = ql->u[dim], pl = ql->p;
  float rr = qr->rho, ur = qr->u[dim], pr = qr->p;
  float al = sqrtf(GAMMA * pl / rl);
  float ar = sqrtf(GAMMA * pr / rr);
  float left, right, ml, mr;
%s
  /* before S* */
  ml = rl * (left - ul);
  mr = rr * (right - ur);
  *sm = (pr - pl + ml * ul - mr * ur) / (ml - mr);
  /* after S* */
  *sl = left;
  *sr = right;
}
"""
FACTOR = """
static float factor(float ps, float p)
{
  if (ps <= p) return 1.0f;
  return sqrtf(1.0f + (GAMMA + 1.0f) / (2.0f * GAMMA) * (ps / p - 1.0f));
}
"""
WEIGHT = """
static float weight(float p0, float r, float p)
{
  return sqrtf(2.0f / ((GAMMA + 1.0f) * r) / (p0 + (GAMMA - 1.0f) / (GAMMA + 1.0f) * p));
}
"""
FAN = """
static float fan(float ul, float pl, float al, float ur, float pr, float ar)
{
  float top = al + ar - 0.5f * (GAMMA - 1.0f) * (ur - ul);
  float z = (GAMMA - 1.0f) / (2.0f * GAMMA);
  return powf(top / (al / powf(pl, z) + ar / powf(pr, z)), 1.0f / z);
}
"""
TWO = """
static float shocks(float p0, float rl, float ul, float pl, float rr, float ur, float pr)
{
  float gl = weight(p0, rl, pl);
  float gr = weight(p0, rr, pr);
  return (gl * pl + gr * pr - (ur - ul)) / (gl + gr);
}
"""
LINEAR = "  float ps = 0.5f * (pl + pr) - 0.5f * (ur - ul) * (0.5f * (rl + rr)) * (0.5f * (al + ar));\n"
POSITIVE = "  if (ps < 0.0f) ps = 0.0f;\n"
OUTER = "  float fl = factor(ps, pl);\n  float fr = factor(ps, pr);\n  left = ul - al * fl;\n  right = ur + ar * fr;"
ADAPTIVE = """  float low = fminf(pl, pr);
  float high = fmaxf(pl, pr);
  if (!(high <= 2.0f * low && low <= ps && ps <= high)) {
    if (ps < low) {
      ps = fan(ul, pl, al, ur, pr, ar);
    } else {
      ps = shocks(ps, rl, ul, pl, rr, ur, pr);
    }
  }
"""
ROE = """  float wl = sqrtf(rl), wr = sqrtf(rr);
  float um = (wl * ul + wr * ur) / (wl + wr);
"""
ROE_A = """  float vl = ql->u[1 - dim], vr = qr->u[1 - dim];
  float vm = (wl * vl + wr * vr) / (wl + wr);
  float hl = al * al / (GAMMA - 1.0f) + 0.5f * (ul * ul + vl * vl);
  float hr = ar * ar / (GAMMA - 1.0f) + 0.5f * (ur * ur + vr * vr);
  float hm = (wl * hl + wr * hr) / (wl + wr);
  float am = sqrtf((GAMMA - 1.0f) * (hm - 0.5f * (um * um + vm * vm)));
"""

C = {  # name in textbook.py: (helpers, speeds)
    "pressure, linearised": (FACTOR, LINEAR + POSITIVE + OUTER),
    "pressure, two rarefactions": (FACTOR + FAN, "  float ps = fan(ul, pl, al, ur, pr, ar);\n" + OUTER),
    "pressure, two shocks": (FACTOR + WEIGHT + TWO, LINEAR + POSITIVE
                             + "  ps = shocks(ps, rl, ul, pl, rr, ur, pr);\n" + OUTER),
    "pressure, adaptive": (FACTOR + WEIGHT + TWO + FAN, LINEAR + ADAPTIVE + OUTER),
    "one-sided": ("", "  left = ul - al;\n  right = ur + ar;"),
    "min/max": ("", "  left = fminf(ul - al, ur - ar);\n  right = fmaxf(ul + al, ur + ar);"),
    "Roe average": ("", ROE + ROE_A + "  left = um - am;\n  right = um + am;"),
    "Einfeldt": ("", ROE + "  float half = (wl * al * al + wr * ar * ar) / (wl + wr);\n"
                 "  float d = sqrtf(half + 0.5f * wl * wr / ((wl + wr) * (wl + wr)) * (ur - ul) * (ur - ul));\n"
                 "  left = um - d;\n  right = um + d;"),
    "one-sided and Roe": ("", ROE + ROE_A + "  left = fminf(ul - al, um - am);\n  right = fmaxf(ur + ar, um + am);"),
    "one wave": ("", "  float s = fmaxf(fabsf(ul) + al, fabsf(ur) + ar);\n  left = -s;\n  right = s;"),
}
BEFORE, AFTER = "  /* before S* */", "  /* after S* */"
CLIP = "  if (left > 0.0f) left = 0.0f;\n  if (right < 0.0f) right = 0.0f;"
CLIP_WRONG = "  if (left < 0.0f) left = 0.0f;\n  if (right > 0.0f) right = 0.0f;"


def changed(text, *changes):
    for old, new in changes:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text


def c_file(name, *changes):
    return changed(HEAD % C[name], *changes)


def solver(folder, estimate, face=(), **more):
    """The solver of examples/struct/ with this estimator. face: changes in face.c. more: other keys of the mapping."""
    os.makedirs(folder, exist_ok=True)
    for name in ("gas.h", "face.c", "map.json"):
        shutil.copy(os.path.join(STRUCT, name), folder)
    with open(os.path.join(folder, "estimate.c"), "w") as f:
        f.write(estimate)
    if face:
        with open(os.path.join(folder, "face.c")) as f:
            text = changed(f.read(), *face)
        with open(os.path.join(folder, "face.c"), "w") as f:
            f.write(text)
    path = os.path.join(folder, "map.json")
    with open(path) as f:
        m = {**json.load(f), **more}
    with open(path, "w") as f:
        json.dump(m, f)
    return path


STATES = ("  float rl = ql->rho, ul = ql->u[dim], pl = ql->p;\n  float rr = qr->rho, ur = qr->u[dim], pr = qr->p;",
          "  float rl = qr->rho, ul = qr->u[dim], pl = qr->p;\n  float rr = ql->rho, ur = ql->u[dim], pr = ql->p;")
OUT = "  *sl = left;\n  *sr = right;"
TURN = "float t = left; left = right; right = t;"
SL, SR = "  left = ul - al * fl;", "  right = ur + ar * fr;"
P, F, S, A = "pressure, linearised", "pressure, two rarefactions", "pressure, two shocks", "pressure, adaptive"
WEIGHTS = "weight(p0, rl, pl)", "weight(p0, rr, pr)"
SWAPS = {  # the names of textbook.py: (estimate, changes in its C file)
    "outputs: SL and SR, after S* is computed": (P, [(OUT, "  *sl = right;\n  *sr = left;")]),
    "outputs: SL and SR, before S* is computed": (P, [(BEFORE, "  { %s }" % TURN)]),
    "outputs: S* and SR": (P, [(OUT, "  *sl = left;\n  *sr = *sm;\n  *sm = right;")]),
    "outputs: S* and SL": (P, [(OUT, "  *sl = *sm;\n  *sr = right;\n  *sm = left;")]),
    "outputs: SL and SR, before S*, only on paths with a shock": (P, [(BEFORE, "  if (fl > 1.0f || fr > 1.0f) { %s }" % TURN)]),
    "inputs: left and right state": (P, [STATES]),
    "speeds: qL and qR": (P, [(SL, "  left = ul - al * fr;"), (SR, "  right = ur + ar * fl;")]),
    "speeds: uL and uR in the pressure": (P, [("(ur - ul) * (0.5f * (rl + rr))", "(ul - ur) * (0.5f * (rl + rr))")]),
    "speeds: aL and aR in SL, SR": (P, [(SL, "  left = ul - ar * fl;"), (SR, "  right = ur + al * fr;")]),
    "speeds: left and right state in SL, SR": (P, [(SL, "  left = ur - ar * fr;"), (SR, "  right = ul + al * fl;")]),
    "speeds: uL and uR in SL, SR": (P, [(SL, "  left = ur - al * fl;"), (SR, "  right = ul + ar * fr;")]),
    "speeds: pL and pR in the test of q only": (P, [
        ("factor(float ps, float p)", "factor(float ps, float p, float against)"), ("if (ps <= p)", "if (ps <= against)"),
        ("factor(ps, pl)", "factor(ps, pl, pr)"), ("factor(ps, pr)", "factor(ps, pr, pl)")]),
    "two rarefactions: uL and uR in the pressure": (F, [("fan(ul, pl, al, ur, pr, ar)", "fan(ur, pl, al, ul, pr, ar)")]),
    "two rarefactions: pL and pR in the pressure": (F, [("fan(ul, pl, al, ur, pr, ar)", "fan(ul, pr, al, ur, pl, ar)")]),
    "two shocks: rhoL and rhoR in the weights": (S, [(WEIGHTS[0], "weight(p0, rr, pl)"), (WEIGHTS[1], "weight(p0, rl, pr)")]),
    "two shocks: pL and pR in the weights": (S, [(WEIGHTS[0], "weight(p0, rl, pr)"), (WEIGHTS[1], "weight(p0, rr, pl)")]),
    "adaptive: rarefaction and shock branch": (A, [("if (ps < low)", "if (!(ps < low))")]),
    "clip: bounds exchanged, S* before the clip": (P, [(AFTER, CLIP_WRONG)]),
    "clip: bounds exchanged, S* after the clip": (P, [(BEFORE, CLIP_WRONG)]),
}
HARMLESS = {  # swaps that change no speed, because the formula is symmetric
    "aL and aR in the linearised pressure": (P, [("0.5f * (al + ar)", "0.5f * (ar + al)")]),
    "rhoL and rhoR in the linearised pressure": (P, [("0.5f * (rl + rr)", "0.5f * (rr + rl)")]),
    "pL and pR in the linearised pressure": (P, [("0.5f * (pl + pr)", "0.5f * (pr + pl)")]),
    "both states in min/max": ("min/max", [("fminf(ul - al, ur - ar)", "fminf(ur - ar, ul - al)"),
                                           ("fmaxf(ul + al, ur + ar)", "fmaxf(ur + ar, ul + al)")]),
    "both states in the Roe average": ("Roe average", [("(wl * ul + wr * ur)", "(wr * ur + wl * ul)"),
                                                       ("(wl * hl + wr * hr)", "(wr * hr + wl * hl)")]),
    "both states in Einfeldt": ("Einfeldt", [("(wl * ul + wr * ur)", "(wr * ur + wl * ul)"),
                                             ("(ur - ul) * (ur - ul)", "(ul - ur) * (ul - ur)")]),
    "both states in one wave": ("one wave", [("fmaxf(fabsf(ul) + al, fabsf(ur) + ar)", "fmaxf(fabsf(ur) + ar, fabsf(ul) + al)")]),
}
SSTAR = "(pr - pl + ml * ul - mr * ur) / (ml - mr)"
OTHERS = {  # not a plain accepted estimate with the textbook S*
    "speeds not on the list": ("one-sided", [("left = ul - al;", "left = ul - 2.0f * al;"),
                                             ("right = ur + ar;", "right = ur + 2.0f * ar;")]),
    "S* of the linearised problem": ("one-sided", [
        (SSTAR, "0.5f * (ul + ur) - (pr - pl) / (2.0f * (0.5f * (rl + rr)) * (0.5f * (al + ar)))")]),
    "S* with one density exchanged": ("one-sided", [("ml = rl * (left", "ml = rr * (left")]),
    "mean of rho a": (P, [("(0.5f * (rl + rr)) * (0.5f * (al + ar))", "(0.5f * (rl * al + rr * ar))")]),
    "floor of p*": (P, [("if (ps < 0.0f) ps = 0.0f;", "if (ps < 0.001f) ps = 0.001f;")]),
    "adaptive with limit 3": (A, [("high <= 2.0f * low", "high <= 3.0f * low")]),
}
SIGN_ONLY = [("  if (sl >= at) {", "  if (at > at) {"), ("  } else if (sr <= at) {", "  } else if (at > at) {")]  # SL, SR not tested
