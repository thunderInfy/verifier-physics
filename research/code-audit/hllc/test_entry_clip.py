"""SL and SR clipped at zero in the entry function, between the estimator and the sampler: (i), (ii-b) and `proofs.roles`.

Three outcomes: it is proved that the sampler gets min(SL, 0) and max(SR, 0): FACT. A state shows that it gets something else
than these and than SL and SR themselves, and that the flux differs: FAULT. Neither: UNKNOWN."""
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import proofs  # noqa: E402
import reading  # noqa: E402
import reals as R  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

E = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
CALL = "sample(ql, qr, dim, at, sl, sm, sr, out);"
CLIP = "    if (sl > 0.0f) sl = 0.0f;\n    if (sr < 0.0f) sr = 0.0f;\n"


def after(*lines, call=CALL):
    """The changes of face.c that put these lines after the call of the estimator."""
    return [(E, E + "".join(f"    {x}\n" for x in lines)), *([(CALL, call)] if call != CALL else [])]


def joins(folder, face, states=40):
    """((i), (ii-b), the wiring plants, the messages of proofs.roles) of the solver with these changes of face.c."""
    m = mapping.load(str(own.solver(folder, own.c_file("min/max"), face=face)))
    J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    out = jj.judge_wiring(J, S, jj.states_for(J, states), True)
    said = proofs.roles(S)
    for c, v in out.items():
        print(c, v["verdict"], v["reason"])
    print("roles", said)
    a = out["(ii-a)"]                                # no difference; so few states need not reach every path
    assert a["verdict"] == "TESTED" or a["verdict"] == "UNKNOWN" and a["reason"].startswith("not hit and not shown empty: ")
    return out["(i)"], out["(ii-b)"], out["(iii) wiring"], said


NEW = "sample(ql, qr, dim, at, cl, sm, cr, out);"
FORMS = {
    "if": after("if (sl > 0.0f) sl = 0.0f;", "if (sr < 0.0f) sr = 0.0f;"),
    "if, >= and <=": after("if (sl >= 0.0f) sl = 0.0f;", "if (sr <= 0.0f) sr = 0.0f;"),
    "if, zero first": after("if (0 < sl) sl = 0;", "if (0 > sr) sr = 0;"),
    "if and else": after("float cl, cr;", "if (sl > 0.0f) cl = 0.0f; else cl = sl;", "if (sr >= 0.0f) cr = sr; else cr = 0.0f;", call=NEW),
    "?:": after("sl = sl > 0.0f ? 0.0f : sl;", "sr = sr >= 0.0f ? sr : 0.0f;"),
    "?: in new doubles": after("double cl = sl > 0 ? 0 : sl;", "double cr = sr < 0 ? 0 : sr;", call=NEW),
    "?: in the call": after(call="sample(ql, qr, dim, at, sl < 0.0f ? sl : 0.0f, sm, sr > 0.0f ? sr : 0.0f, out);"),
    "fminf and fmaxf": after("sl = fminf(sl, 0.0f);", "sr = fmaxf(sr, 0.0f);"),
    "fminf and fmaxf, zero first": after("sl = fminf(0.0f, sl);", "sr = fmaxf(0.0f, sr);"),
    "fmin and fmax": after("double cl = fmin(sl, 0.0);", "double cr = fmax(0.0, sr);", call=NEW),
    "fminf and if": after("sl = fminf(sl, 0.0f);", "if (sr < 0.0f) sr = 0.0f;"),
    "SL only": after("if (sl > 0.0f) sl = 0.0f;"),
    "SR only": after("sr = fmaxf(sr, 0.0f);"),
}


@pytest.mark.parametrize("name", list(FORMS))
def test_a_correct_clip_is_a_fact(tmp_path, name):
    one, two, plants, said = joins(tmp_path, FORMS[name])
    assert one["verdict"] == "FACT" and one["reason"].startswith('variant: clipped at zero. "face", the entry function, passes ')
    assert ("min(SL, 0) as the SL of the sampler" in one["reason"]) == (name != "SR only")
    assert ("max(SR, 0) as the SR of the sampler" in one["reason"]) == (name != "SL only")
    assert two["verdict"] == "TESTED" and two["reason"] == "bit for bit in both builds"
    assert plants["verdict"] == "TESTED", plants["reason"]
    assert said == []


FAULTS = {
    "bounds exchanged": (after("sl = fmaxf(sl, 0.0f);", "sr = fminf(sr, 0.0f);"), ("SL", "SR")),
    "bounds exchanged, SL only": (after("sl = fmaxf(sl, 0.0f);"), ("SL",)),
    "wrong test": (after("if (sl < 0.0f) sl = 0.0f;"), ("SL",)),
    "wrong test, SR": (after("if (sr > 0.0f) sr = 0.0f;"), ("SR",)),
    "clip of the other speed": (after("sl = fminf(sr, 0.0f);"), ("SL",)),
    "speeds exchanged by the clip": (after("float cl = fminf(sr, 0.0f);", "float cr = fmaxf(sl, 0.0f);", call=NEW), ("SL", "SR")),
    "clip at 0.1": (after("if (sl > 0.1f) sl = 0.1f;"), ("SL",)),
    "SL raised to uL": (after("sl = fmaxf(sl, ql->u[dim]);"), ("SL",)),
    "clip of S*": (after("if (sm > 0.0f) sm = 0.0f;"), ("S*",)),
    "clip of S* beside a correct one": (after("if (sl > 0.0f) sl = 0.0f;", "if (sm > 0.0f) sm = 0.0f;"), ("S*",)),
    "half the speed, then the clip": (after("sl = 0.5f * sl;", "if (sl > 0.0f) sl = 0.0f;"), ("SL",)),
}


@pytest.mark.parametrize("name", list(FAULTS))
def test_a_wrong_clip_is_a_fault(tmp_path, name):
    face, roles = FAULTS[name]
    one, two, _, said = joins(tmp_path, face)
    assert one["verdict"] == two["verdict"] == "FAULT"
    for x in ("SL", "S*", "SR"):
        assert (f"has the role {x}, but it gets" in two["reason"]) == (x in roles)
    assert two["witness"]["C"] != two["witness"]["intended"]
    assert said


OPEN = {
    "through a square root": after("sl = 0.5f * (sl - sqrtf(sl * sl));"),
    "through a cube": after("if (sl * sl * sl > 0.0f) sl = 0.0f;"),
    "at uL, which is never reached": after("if (sl > ql->u[dim]) sl = ql->u[dim];"),
    "on some paths only": after("if (ql->rho > qr->rho) {", "  if (sl > 0.0f) sl = 0.0f;", "  if (sr < 0.0f) sr = 0.0f;", "}"),
}


@pytest.mark.parametrize("name", list(OPEN))
def test_what_is_not_decided_is_unknown(tmp_path, name):
    """The first two are correct clips."""
    one, two, _, said = joins(tmp_path, OPEN[name])
    assert one["verdict"] == two["verdict"] == "UNKNOWN"
    assert two["reason"].startswith("agrees, but an argument is not settled: ")
    assert said and all("could not be checked" in x and "receives something else" not in x for x in said)
    assert ("on some paths only" in one["reason"]) == (name == "on some paths only")


@pytest.mark.parametrize("face,verdict", [(CLIP, "UNKNOWN"), ("    sl = fmaxf(sl, 0.0f);\n", "FAULT")], ids=["correct", "wrong"])
def test_a_proof_that_gives_up(tmp_path, monkeypatch, face, verdict):
    def gives_up(*args, **kw):
        raise R.Unproved("planted")
    monkeypatch.setattr(proofs.R, "impossible", lambda ctx, facts, extra=(), real=R.impossible:
                        real(ctx, facts, extra) if not planted(extra) else gives_up())
    one, two, _, said = joins(tmp_path, [(E, E + face)])
    assert one["verdict"] == two["verdict"] == verdict
    assert said and all("could not be checked" in x for x in said)


def planted(extra):
    """The question that only `proofs.clip` asks: the sign of a speed that is a free letter."""
    return any(x in (R.G["c21"], -R.G["c21"], R.G["c23"], -R.G["c23"]) for x, _ in extra)
