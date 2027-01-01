"""A witness belongs to the direction it stands in: PROPERTIES.md, "What the second direction may take over", 1 January 2027.

The general test: every state that a row keeps with a compiled flux C is given to the compiled entry function of that direction
again, and C has to come out, all of it, bit for bit. The C files are our own.
"""
import os
import sys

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
import wiring as w  # noqa: E402
sys.path[:] = before

ONE, TWO, EST, H13, PLANTS = jj.SPEED_CHECKS
WRONG = ("ml = rl * (left", "ml = rr * (left")
CALL = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
RIGHT_STAR = """    if (dim == 1) {
      float ml = ql->rho * (sl - ql->u[dim]), mr = qr->rho * (sr - qr->u[dim]);
      sm = (qr->p - ql->p + ml * ql->u[dim] - mr * qr->u[dim]) / (ml - mr);
    }
"""
RIGHT_SPEEDS = """    if (dim == 1) {
      sl = ql->u[dim] - sqrtf(GAMMA * ql->p / ql->rho);
      sr = qr->u[dim] + sqrtf(GAMMA * qr->p / qr->rho);
      float ml = ql->rho * (sl - ql->u[dim]), mr = qr->rho * (sr - qr->u[dim]);
      sm = (qr->p - ql->p + ml * ql->u[dim] - mr * qr->u[dim]) / (ml - mr);
    }
"""
TURNED = [("left = ul - al;", "left = ul - ar;"), ("right = ur + ar;", "right = ur + al;")]
FILES = {  # estimate, changes in it, changes in the entry function, rows with a FAULT (direction 0, direction 1)
    "wrong S*": ("min/max", [WRONG], [], {ONE}, {ONE}),
    "a swap in the speeds": (own.P, own.SWAPS["speeds: aL and aR in SL, SR"][1], [], {EST}, {EST}),
    "SL and SR exchanged": (own.P, own.SWAPS["outputs: SL and SR, after S* is computed"][1], [], {ONE, TWO, EST}, {ONE, TWO, EST}),
    "0/0 at the speeds": ("Roe average", [], [], {H13}, {H13}),
    "wrong S*, put right by the entry function in direction 1": ("min/max", [WRONG], [(CALL, CALL + RIGHT_STAR)], {ONE}, set()),
    "a swap, put right by the entry function in direction 1": ("one-sided", TURNED, [(CALL, CALL + RIGHT_SPEEDS)], {EST}, set()),
}


def kept(row, at=""):
    """(where, a state with a compiled flux) for everything a row keeps. The plants are not about the C."""
    if isinstance(row, dict):
        if isinstance(row.get("inputs"), dict) and ("C" in row or "audited" in row):
            yield at, row["inputs"], row.get("C", row.get("audited"))      # a division by zero keeps the outputs of both builds
        for k, x in row.items():
            if k not in ("inputs", "plants"):
                yield from kept(x, f"{at}/{k}")
    elif isinstance(row, (list, tuple)):
        for i, x in enumerate(row):
            yield from kept(x, f"{at}[{i}]")


def replayed(J, rows):
    """How many states were given to the compiled entry function of this direction again. Each has to give its C."""
    n = 0
    for c, row in rows.items():
        for at, inputs, C in kept(row):
            now = J["gate"].see({k: float(v) for k, v in inputs.items()}).C
            assert [float(x).hex() for x in now] == [float(x).hex() for x in C], (c, at, inputs)
            n += 1
    return n


def both(folder, name):
    """[(J, S, rows)] of the speeds in direction 0 and then in direction 1, as the whole judge asks for them."""
    estimate, changes, face, *_ = FILES[name]
    m, known, out = mapping.load(str(own.solver(folder, own.c_file(estimate, *changes), face=face))), {}, []
    for d in (0, 1):
        (folder / str(d)).mkdir()
        J, S = w.reading_of(m, d, str(folder / str(d))), reading.read(m, d)
        out.append((J, S, jj.judge_speeds(J, S, jj.states_for(J, 60), known=known)[0]))
    return out


@pytest.mark.parametrize("name", list(FILES))
def test_every_witness_of_the_speeds(tmp_path, name):
    two = both(tmp_path, name)
    for d, (J, S, rows) in enumerate(two):
        for c in jj.SPEED_CHECKS:
            print(d, c, rows[c]["verdict"], rows[c]["reason"][:200])
        faults = {c for c, v in rows.items() if v["verdict"] == "FAULT"}
        assert faults == FILES[name][3 + d]
        assert all(rows[c]["witness"] for c in faults) and replayed(J, rows) >= len(faults)
        for c in set(FILES[name][3]) - faults:                           # the formulas are wrong, and no flux shows it
            assert rows[c]["verdict"] == "UNKNOWN" and "no state shows it in the compiled flux" in rows[c]["reason"]
            assert "witness" not in rows[c]
    assert [("same as" in rows[c]) for _, _, rows in two for c in (ONE, TWO, EST)] == [False] * 3 + [True] * 3


def test_the_inputs_are_those_of_the_direction(tmp_path):
    """The same state in the normal frame is another input: the normal velocity is u[0] in one direction and u[1] in the other."""
    (_, _, a), (_, _, b) = both(tmp_path, "wrong S*")
    x, y = a[ONE]["witness"], b[ONE]["witness"]
    assert (x["WL"], x["WR"]) == (y["WL"], y["WR"]) and x["inputs"] != y["inputs"]
    turned = {k.replace("u[0]", "u[*]").replace("u[1]", "u[0]").replace("u[*]", "u[1]"): v for k, v in x["inputs"].items()}
    assert turned == y["inputs"]


def test_a_proof_is_made_once(tmp_path, monkeypatch):
    """What the second direction takes over is every proof about the formulas, and it asks for each by name."""
    made = []
    for f in ("_prove_pair", "_shown_outside", "_sstar_paths"):
        monkeypatch.setattr(sp, f, lambda *a, real=getattr(sp, f), f=f: made.append(f) or real(*a))
    m, known, n = mapping.load(str(own.solver(tmp_path, own.c_file(own.P)))), {}, []
    for d in (0, 1):
        (tmp_path / str(d)).mkdir()
        J, S = w.reading_of(m, d, str(tmp_path / str(d))), reading.read(m, d)
        rows = jj.judge_speeds(J, S, jj.states_for(J, 60), known=known)[0]
        assert [rows[c]["verdict"] for c in (ONE, TWO, EST)] == ["VERIFIED"] * 3
        n.append(len(made))
    assert set(made) == {"_prove_pair", "_shown_outside", "_sstar_paths"} and n[0] == n[1]
    assert len(known["speed proofs"]) == 1


def test_other_formulas_are_proved_anew(tmp_path):
    """One accepted estimate in direction 0, another one in direction 1: nothing is taken over."""
    text = own.c_file("one-sided", (own.BEFORE, "  if (dim == 1) { left = fminf(ul - al, ur - ar); right = fmaxf(ul + al, ur + ar); }"))
    m, known, rows = mapping.load(str(own.solver(tmp_path, text))), {}, []
    for d in (0, 1):
        (tmp_path / str(d)).mkdir()
        J, S = w.reading_of(m, d, str(tmp_path / str(d))), reading.read(m, d)
        rows.append(jj.judge_speeds(J, S, jj.states_for(J, 60), known=known)[0])
    assert [r[EST]["verdict"] for r in rows] == ["VERIFIED"] * 2 and len(known["speed proofs"]) == 2
    assert '"one-sided"' in rows[0][EST]["reason"] and '"min/max"' in rows[1][EST]["reason"]
    assert not any("same as" in v for v in rows[1].values())


@pytest.mark.parametrize("name", ["right", "wrong S*"])
def test_a_first_direction_that_is_refused_leaves_nothing_to_take_over(tmp_path, monkeypatch, name):
    """A refused scratch parameter ends a direction before anything is proved. The next one is judged as if it were the only one."""
    monkeypatch.setattr(judge.scratch, "parameters", lambda m: ["one"])
    monkeypatch.setattr(judge.scratch, "notes", lambda *_: [])
    estimate, changes = (own.P, []) if name == "right" else FILES[name][:2]
    m = mapping.load(str(own.solver(tmp_path / "s", own.c_file(estimate, *changes))))

    def checked(m, S, build):
        if S["axis"] == 0:
            raise judge.Refused("a scratch value is used")
        return {}
    monkeypatch.setattr(judge.scratch, "check", checked)
    memory, rows = {"known": {}, "first": None}, []
    for n, (d, kept_here) in enumerate(((0, memory), (1, memory), (1, None))):
        (tmp_path / str(n)).mkdir()
        rows.append(judge.judge_direction(m, d, str(tmp_path / str(n)), kept_here))
        if n == 0:
            assert memory == {"known": {}, "first": None} and "a scratch value is used" in rows[0]["refused"]["scratch"]
            assert {v["verdict"] for v in rows[0]["verdicts"].values()} == {"UNKNOWN"}
    after, alone = ({(part, c): (v["verdict"], v["reason"]) for part in ("joining", "verdicts") for c, v in r[part].items()} for r in rows[1:])
    assert after == alone and "VERIFIED" in {v for v, _ in after.values()}
    assert (after["joining", ONE][0] == "FAULT") == (name == "wrong S*")


def test_proofs_of_the_second_direction_are_not_taken_over_by_a_third(tmp_path, monkeypatch):
    """Formulas A, B, A: what was proved for B is at hand when the third direction begins, and it is not for A."""
    m, known, first, met = mapping.load(str(own.solver(tmp_path / "s", own.c_file(own.P)))), {}, None, []
    signs = iter(["A", "B", "A", "A", None, None])
    stop = {"verdict": "UNKNOWN", "reason": "", "skipped inputs": 0}

    def wiring(J, *_):
        met.append(J["shared"].get("proofs"))
        J["shared"]["proofs"] = len(met)
        return {c: dict(stop) for c in jj.CHECKS if c not in jj.SPEED_CHECKS}
    monkeypatch.setattr(jj, "judge_speeds", lambda *_: ({c: dict(stop) for c in jj.SPEED_CHECKS}, next(signs)))
    monkeypatch.setattr(jj, "judge_wiring", wiring)
    for n in range(6):
        (tmp_path / str(n)).mkdir()
        of_speeds = jj.direction(m, 0, str(tmp_path / str(n)), 30, 30, known, first)[2]
        first = first or of_speeds
    assert met == [None, None, None, 3, None, None]



@pytest.mark.parametrize("name", ["wrong S*", "0/0 at the speeds"])
def test_every_witness_of_every_row(tmp_path, name):
    """The whole judge, as in a record: also the wiring and the properties, in both directions. The left star energy is wrong too."""
    estimate, changes, face, *_ = FILES[name]
    path = str(own.solver(tmp_path / "s", own.c_file(estimate, *changes), face=[*face, ("(sm + ql->p / m)", "(sm + qr->p / m)")]))
    m, out = mapping.load(path), jj.plain(judge.judge(path))
    for d in (0, 1):
        (tmp_path / str(d)).mkdir()
        x = out["directions"][d]
        assert x["direction"] == d
        J = w.reading_of(m, d, str(tmp_path / str(d)))
        for rows in (x["joining"], x["verdicts"]):
            faults = [c for c, v in rows.items() if v["verdict"] == "FAULT"]
            assert faults and replayed(J, {c: rows[c] for c in faults}) >= len(faults)
            replayed(J, rows)
