"""States in the order density, pressure, velocity, velocity, behind pointers with and without a length (PROPERTIES.md, "Both directions").

At direction 0 the speed function reaches up to q[2], and the control that calls it with the other direction needs q[3]. The file is made
from scratch_arguments/solver.c, whose states are density, velocity, velocity, pressure. Slow (minutes each): -k judge.
"""
import json
import os
import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import mapping  # noqa: E402
import reading  # noqa: E402
import test_judge as tj  # noqa: E402
import test_without_const as tw  # noqa: E402
sys.path[:] = before

INDEX = {"1": "2", "2": "3", "3": "1", "1 + dim": "2 + dim", "in": "1 + in", "it": "1 + it"}       # of a state; a flux keeps its order
STATE = re.compile(r"\b(ql|qr|q|w)\[(1 \+ dim|in|it|1|2|3)\]")
SIGN = ("(qr[1] - ql[1] + ml", "(ql[1] - qr[1] + ml")


def solver(folder, length, wrong=False):
    """length: "[4]" on every parameter that is a state to read, or "" for a pointer without one."""
    folder.mkdir()
    source = Path(HERE) / "scratch_arguments"
    parts = re.split(r"(static void copy\(.*?\n}\n)", (source / "solver.c").read_text(), flags=re.S)
    assert len(parts) == 3                                                              # copy moves a state as it is
    text = "".join(p if k == 1 else STATE.sub(lambda x: f"{x[1]}[{INDEX[x[2]]}]", p) for k, p in enumerate(parts))
    if wrong:
        assert text.count(SIGN[0]) == 1
        text = text.replace(*SIGN)
    if not length:
        text, n = re.subn(r"const float (ql|qr|q)\[4\]", r"const float *\1", text)
        assert n == 13
    (folder / "solver.c").write_text(text)
    m = json.loads((source / "map.json").read_text())
    m["state"] = {"[0]": "rho", "[1]": "p", "[2]": "u0", "[3]": "u1"}
    (folder / "map.json").write_text(json.dumps(m))
    return mapping.load(str(folder / "map.json"))


def verdicts(folder, length, d, wrong=False):
    folder.mkdir()
    m = solver(folder / "s", length, wrong)
    a, b = tw.part_a(folder, m, d), tw.part_b(folder, m, d)
    got = {**tj.short(a), **{n: v["verdict"] for n, v in b["verdicts"].items()}}
    print(f"\nlength {length or 'none'}, direction {d}, wrong {wrong}: {got}\nblocked: {a['blocked']}")
    return got, a


@pytest.mark.parametrize("length", ["[4]", ""], ids=["4", "none"])
def test_the_file_is_read(tmp_path, length):
    m = solver(tmp_path / "s", length)
    for d in (0, 1):
        S = reading.read(m, d)
        assert S["refused"] == {} and assumed(S["notes"]) == ({} if length else {"ql": "4", "qr": "4"})


def assumed(notes):
    """What a record says of the lengths it assumes: {parameter: number of elements}."""
    found = [x.removeprefix(reading.ASSUMED).split() for x in notes if x.startswith(reading.ASSUMED)]
    return {x[0]: x[-2] for x in found}


@pytest.mark.parametrize("d", [0, 1])
def test_judge_the_same_verdicts_without_a_length(tmp_path, d):
    (with_4, a), (without, b) = (verdicts(tmp_path / n, length, d) for n, length in (("with", "[4]"), ("without", "")))
    assert without == with_4 and a["blocked"] == b["blocked"] == []
    assert assumed(a["notes"]) == {} and assumed(b["notes"]) == {"ql": "4", "qr": "4"}
    assert {without[f"H{k}"] for k in range(1, 8)} == {"VERIFIED"} and "FAULT" not in without.values()


@pytest.mark.parametrize("d", [0, 1])
def test_judge_a_wrong_file_keeps_its_fault(tmp_path, d):
    """The pressures in S* are exchanged."""
    (with_4, _), (without, r) = (verdicts(tmp_path / n, length, d, True) for n, length in (("with", "[4]"), ("without", "")))
    assert without == with_4
    faults = tj.HLLC["sstar_sign_of_dp"][1].split()
    assert faults and {without[n] for n in faults} == {"FAULT"}
    assert all(r["verdicts"][n].get("witness") or any(x.get("witness") for x in r["verdicts"][n].get("paths", {}).values()) for n in faults)
