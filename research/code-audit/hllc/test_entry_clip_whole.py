"""One whole solver with SL and SR clipped at zero in the entry function, the same with the clip as the last lines of the
estimator, and the same without a clip: every check and every property of the first two compared, path by path.

About 5 minutes of CPU: each version goes through the whole judge once, in one direction."""
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import branches as b  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

E = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
ENTRY = [(E, E + "    if (sl > 0.0f) sl = 0.0f;\n    if (sr < 0.0f) sr = 0.0f;\n")]
VERSIONS = {"entry": ([], ENTRY), "estimator": ([(own.AFTER, own.CLIP)], []), "plain": ([], [])}

# Not the same in the two versions. The clip is named where it sits.
MOVED = {"(i)": ("FACT", "VERIFIED"), "(ii-d)": ("VERIFIED", "FACT")}
# With the clip in the estimator, S* is not the textbook S* of the speeds that the estimator returns, and these proofs need
# that. The judge said so before the entry function could clip. With the clip in the entry function it is.
NEEDS_SSTAR = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H9 density", "H9 energy", "H10", "H11", "H12", "H13", "H14", "H15")
WHY = ("the proofs here need the identity for the clipped speeds", "it rests on H")
# path of the entry version: path of the estimator version. The clip cuts paths in the entry function, not in the estimator.
PATHS = {**{k: k for k in range(5)}, 9: 5, 17: 5, 14: 6, 18: 6, 19: 7, 20: 8}
EMPTY = {5, 6, 7, 8, 10, 11, 12, 13, 15, 16}

PLAIN = {
    "(i)": "VERIFIED", "(ii-a)": "TESTED", "(ii-b)": "TESTED", "(ii-c)(1)": "VERIFIED", "(ii-c)(2)": "VERIFIED",
    "(ii-d)": "VERIFIED", "H13 at the speeds": "TESTED", "(iii) wiring": "TESTED", "(iii) speeds": "TESTED",
}


def loaded(folder, name):
    estimate, face = VERSIONS[name]
    return mapping.load(str(own.solver(folder, own.c_file("min/max", *estimate), face=face)))


@pytest.fixture(scope="module")
def reports(tmp_path_factory):
    made = {}

    def get(name):
        if name not in made:
            d = tmp_path_factory.mktemp(name)
            made[name] = judge.judge_direction(loaded(d / "s", name), 0, str(d))
        return made[name]
    return get


def verdicts(r):
    return {k: v["verdict"] for k, v in {**r["joining"], **r["verdicts"]}.items()}


def test_every_verdict(reports):
    one, two = reports("entry"), reports("estimator")
    assert not one["blocked"] and not two["blocked"] and one["role_check"] == two["role_check"] == []
    a, c = verdicts(one), verdicts(two)
    for k in a:
        print(f"{k:20} {a[k]:9} {c[k]}")
    assert list(a) == list(c) and len(a) == len(one["joining"]) + len(one["verdicts"])
    assert {k: (a[k], c[k]) for k in a if a[k] != c[k]} == {**MOVED, **{k: ("VERIFIED", "UNKNOWN") for k in NEEDS_SSTAR}}
    for k in NEEDS_SSTAR:
        assert any(x in two["verdicts"][k]["reason"] for x in WHY), k
    assert one["joining"]["(i)"]["reason"].startswith("variant: clipped at zero. ")
    assert two["joining"]["(ii-d)"]["reason"].startswith("variant: clipped at zero. ")
    assert "entry paths [1] are shown empty over the reals" in one["joining"]["(ii-a)"]["reason"]


def test_every_path(reports):
    one, two = reports("entry"), reports("estimator")
    hit = [{str(k): n for k, n in r["join_check"]["hit"].items()} for r in (one, two)]
    assert one["join_check"]["differ"] == two["join_check"]["differ"] == 0
    for k in set(PATHS.values()):
        assert sum(hit[0][str(i)] for i, j in PATHS.items() if j == k) == hit[1][str(k)]
    compared = 0
    for name, r in one["verdicts"].items():
        got, other = [{str(k): v["verdict"] for k, v in x.get("paths", {}).items()} for x in (r, two["verdicts"][name])]
        for k, v in got.items():
            if k.isdigit() and int(k) in EMPTY:
                assert v in ("empty", "VERIFIED"), (name, k)
            elif k.isdigit():
                same = other[str(PATHS[int(k)])]
                assert v == same or name in NEEDS_SSTAR and (v, same) == ("VERIFIED", "UNKNOWN") and int(k) >= 5, (name, k)
                compared += 1
        assert {int(k) for k in got if k.isdigit()} - EMPTY == {i for i, j in PATHS.items() if str(j) in other}, name
    assert compared > 100
    # the one path of the estimator without a clip against the three that states reach with it
    for name in ("H8", "H8 (i)", "H8 (ii)"):
        got, other = one["verdicts"][name]["paths"], two["verdicts"][name]["paths"]
        assert {got[k]["verdict"] for k in got} == {other[k]["verdict"] for k in ("0.1", "0.2", "0.3")}


def test_the_compiled_versions_agree_bit_for_bit(tmp_path):
    a, c, p = [w.reading_of(loaded(tmp_path / n / "s", n), 0, str(tmp_path / n)) for n in VERSIONS]
    given, other, at_zero = jj.states_for(a), 0, 0
    where = next(n for n, r in a["m"]["entry"]["inputs"].items() if r == "position")
    for env, _, _ in given:
        for build in ("reading", "audited"):
            x, y, z = [[b.bits(v) for v in w.call(J, build, env)] for J in (a, c, p)]
            assert x == y, env
            other += x != z
            at_zero += x != z and env[where] == 0
    print(len(given), "states and positions; the clip changes the flux at", other, "calls,", at_zero, "of them at position 0")
    assert len(given) > 1000 and other > 0


def test_without_a_clip_nothing_changed(reports):
    r = reports("plain")
    got = verdicts(r)
    rows = {**r["joining"], **r["verdicts"]}
    said = [x["reason"] for v in rows.values() for x in (v, *v.get("paths", {}).values()) if "reason" in x]
    assert not r["blocked"] and len(said) >= len(rows) and not any("clipped" in x for x in said)
    assert r["joining"]["(ii-d)"]["clipped"] is False
    assert {k: got[k] for k in r["joining"]} == PLAIN
    facts = {"H8 (ii)", "H9 pressure", "V1 rho = 0", "V4"}
    assert {k: got[k] for k in r["verdicts"]} == {k: "FACT" if k in facts else "UNKNOWN" if k == "H5 estimate jumps" else "VERIFIED"
                                                  for k in r["verdicts"]}


SWAPPED = [("left = fminf(ul - al, ur - ar);", "left = ur - ar;"), ("right = fmaxf(ul + al, ur + ar);", "right = ul + al;")]


@pytest.mark.parametrize("estimate,empty", [([], [1]), (SWAPPED, [])], ids=["SL < SR", "SL > SR at some states"])
def test_only_a_path_that_no_state_reaches_is_shown_empty(tmp_path, estimate, empty):
    """SL > 0 and SR < 0. With the second estimator uL < -aL and uR > aR reach it, without vacuum."""
    m = mapping.load(str(own.solver(tmp_path / "s", own.c_file("min/max", *estimate), face=ENTRY)))
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    why = {k: w._empty(J, S, "entry", (), k, p, False) for k, p in enumerate(J["entry"]["paths"])}
    print(why)
    assert [k for k, x in why.items() if x is True] == empty
