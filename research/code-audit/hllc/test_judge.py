"""judge.py on C solvers of our own: correct ones (examples/), the same with one planted mistake, and wrong mappings.

A planted mistake is a change of the text of examples/struct. The lists are those of the table "Planted mistakes" in
PROPERTIES.md: every FAULT property the table names must come out FAULT, except where `unknown` says why it cannot.

The whole file takes about 40 minutes. Groups to run side by side: -k test_correct, -k "test_plant and not vacuum",
-k "test_plant and vacuum", -k "not test_correct and not test_plant".
"""
import json
import os
import re
import shutil
import sys
import tempfile
import time

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(HERE, "examples")
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge  # noqa: E402
import mapping  # noqa: E402
import proofs  # noqa: E402
import records  # noqa: E402

sys.path[:] = before


def built(folder, name, edits=(), change=None):
    """The path of the mapping of an example after the edits (file, old text, new text) and a change of the mapping."""
    shutil.copytree(EXAMPLES, folder, dirs_exist_ok=True)
    for file, old, new in edits:
        path = os.path.join(folder, name, file)
        with open(path) as f:
            text = f.read()
        assert text.count(old) == 1, (old, text.count(old))
        with open(path, "w") as f:
            f.write(text.replace(old, new))
    path = os.path.join(folder, name, "map.json")
    with open(path) as f:
        m = json.load(f)
    if change:
        change(m)
        with open(path, "w") as f:
            json.dump(m, f)
    return path


def judged(folder, name, edits=(), change=None, d=0):
    """The verdicts for one direction."""
    m = mapping.load(built(folder, name, edits, change))
    build = tempfile.mkdtemp(dir=folder)
    return judge.judge_direction(m, m["directions"][d] if m["directions"] else None, build)


def short(r):
    return {n: x["verdict"] for n, x in r["verdicts"].items()}


# ---------------------------------------------------------------- planted mistakes

E, F = "estimate.c", "face.c"
SUM = "(qr->p - ql->p + ml * ql->u[dim] - mr * qr->u[dim]) / (ml - mr)"


def both(old, new):
    """One change on the left and on the right star state."""
    return [(F, old, new), (F, mirrored(old), mirrored(new))]


def mirrored(s):
    s = re.sub(r"\bq([lr])\b", lambda m: "q" + "rl"["lr".index(m[1])], s)
    s = re.sub(r"\bs([lr])\b", lambda m: "s" + "rl"["lr".index(m[1])], s)
    s = re.sub(r"\bu([lr])\b", lambda m: "u" + "rl"["lr".index(m[1])], s)
    s = re.sub(r"\be([lr])\b", lambda m: "e" + "rl"["lr".index(m[1])], s)
    return re.sub(r"\bf([lr])([0-3nt])\b", lambda m: "f" + "rl"["lr".index(m[1])] + m[2], s)


# SL twice as far from u: at equal states the speeds are then u - 2a and u + a, one of the wider pairs textbook.py tries
WIDE = [(E, "fminf(ql->u[dim] - al, qr->u[dim] - ar)", "fminf(ql->u[dim] - 2.0f * al, qr->u[dim] - 2.0f * ar)")]
# the same on the right, u + 6a, with g = 7/5: no pair of speeds tried shows the density mistake at g = 5/3 and u != 0
RIGHT = [(E, "fmaxf(ql->u[dim] + al, qr->u[dim] + ar)", "fmaxf(ql->u[dim] + 6.0f * al, qr->u[dim] + 6.0f * ar)"),
         ("gas.h", "(5.0f / 3.0f)", "(7.0f / 5.0f)"), ("map.json", '"g": "5/3"', '"g": "7/5"')]
HOLDS = "with SL = u - a and SR = u + a this mistake keeps the upwind derivative; see the row _wide"
UNUSED = "at equal states S* is 0/0, but SL = SR = u there, so the code returns F_L or F_R and never uses it"
# name: (edits, FAULT properties that fail, FACT properties that fail, {property: why it stays UNKNOWN})
HLLC = {
    "sstar_sign_of_dp": ([(E, "(qr->p - ql->p +", "(ql->p - qr->p +")], "H3 H4 H5 H10", "", {}),
    "sstar_plus_in_denominator": (
        [(E, "/ (ml - mr)", "/ (ml + mr)")], "H2 H3 H4 H5 H6 H7 H10 H13 H15", "H9 H12", {}),
    "sstar_densities_swapped": (
        [(E, "ql->rho * (left", "qr->rho * (left"), (E, "qr->rho * (right", "ql->rho * (right")], "H3 H4 H5", "", {}),
    "sstar_no_dp": ([(E, "(qr->p - ql->p + ", "(")], "H3 H4 H5 H10", "", {"H10": HOLDS}),
    "sstar_no_dp_wide": ([(E, "(qr->p - ql->p + ", "("), *WIDE], "H3 H4 H5 H10", "", {}),
    "sstar_1e-12": ([(E, "/ (ml - mr)", "/ (ml - mr + 1e-12f)")], "H2 H3 H4 H6 H10", "H12",
                    dict.fromkeys("H2 H3 H4 H6 H10 H12".split(), "too small for rule 6")),
    "star_energy_no_p": (both("(sm + ql->p / m)", "sm"), "H3 H4 H5", "", {}),
    "star_energy_other_p": (both("(sm - ul) * (sm + ql->p / m)", "(sm - ul) * (sm + qr->p / m)"), "H3 H4 H5", "H9", {}),
    "star_density_unchanged": (
        both("float rs = m / (sl - sm);", "float rs = ql->rho;"), "H3 H4 H5 H10", "", {"H10": HOLDS}),
    "star_density_unchanged_wide": (
        [*both("float rs = m / (sl - sm);", "float rs = ql->rho;"), *RIGHT], "H3 H4 H5 H10", "", {}),
    "star_no_transverse": (
        both("(rs * ql->u[other] - ql->rho * ql->u[other])", "(0.0f - ql->rho * ql->u[other])"),
        "H2 H3 H4 H5 H6 H10 H15", "", {}),
    "star_other_transverse": (
        both("(rs * ql->u[other] - ql->rho * ql->u[other])", "(rs * qr->u[other] - ql->rho * ql->u[other])"),
        "H3 H4 H5 H6 H15", "H9", {}),
    "star_flux_sstar_for_sk": (
        both("fl0 + sl * (", "fl0 + sm * (") + both("fln + sl * (", "fln + sm * (") + both("flt + sl * (", "flt + sm * (")
        + both("fl3 + sl * (", "fl3 + sm * ("), "H3 H4 H5 H10", "", {}),
    "region_sstar_reversed": ([(F, "} else if (sm >= at) {", "} else if (sm < at) {")], "H3 H5 H6 H10", "", {}),
    "region_no_sr_test": ([(F, "} else if (sr <= at) {", "} else if (sr <= at && sr > at) {")], "H3 H7 H10", "", {}),
    "region_sstar_strict": ([(F, "} else if (sm >= at) {", "} else if (sm > at) {")], "", "", {}),
    "flux_no_p_in_energy": (both("ul * (el + ql->p)", "ul * el"), "H1 H2 H3 H4 H5 H6 H10", "", {}),
    "energy_no_transverse": (
        [(F, "(q->u[0] * q->u[0] + q->u[1] * q->u[1])", "q->u[0] * q->u[0]")], "H1 H2 H3 H4 H6 H10 H11 H15", "H9", {}),
    "energy_g_7/5": ([(F, "return q->p / (GAMMA - 1.0f)", "return q->p / 0.4f")], "H1 H2 H3 H4 H6 H10", "", {}),
    "flux_density_floor": (
        both("float fl0 = ql->rho * ul;", "float fl0 = fmaxf(ql->rho, 1e-3f) * ul;"), "H1 H2 H3 H4 H5 H6 H10", "H12", {}),
    "sound_speed_no_g": (
        [(E, "sqrtf(GAMMA * ql->p / ql->rho)", "sqrtf(ql->p / ql->rho)"),
         (E, "sqrtf(GAMMA * qr->p / qr->rho)", "sqrtf(qr->p / qr->rho)")], "H8 H10", "", {}),
    "speeds_max_in_sl": ([(E, "fminf(ql->u[dim] - al", "fmaxf(ql->u[dim] - al")], "H13 H15", "H9 H12 H14", {}),
    "speeds_one_sided": (
        [(E, "fminf(ql->u[dim] - al, qr->u[dim] - ar)", "ql->u[dim] - al"),
         (E, "fmaxf(ql->u[dim] + al, qr->u[dim] + ar)", "qr->u[dim] + ar")], "", "H14", {}),
    "speeds_no_sound": (
        [(E, "fminf(ql->u[dim] - al, qr->u[dim] - ar)", "fminf(ql->u[dim], qr->u[dim])"),
         (E, "fmaxf(ql->u[dim] + al, qr->u[dim] + ar)", "fmaxf(ql->u[dim], qr->u[dim])")],
        "H2 H8 H10 H13 H15", "H9 H12 H14", {"H2": UNUSED, "H10": UNUSED}),
    "sstar_both_signs": (
        [(E, SUM, "(ql->p - qr->p - ml * ql->u[dim] + mr * qr->u[dim]) / (mr - ml)")], "", "", {}),
}
FAN = "float a = (2.0f * al + (GAMMA - 1.0f) * (ul - at)) / (GAMMA + 1.0f);"
VACUUM = {
    "fan_of_the_other_side": (
        [(F, FAN, "float a = (2.0f * ar - (GAMMA - 1.0f) * (ur - at)) / (GAMMA + 1.0f);")], "V1", "", {}),
    "fan_sound_speed_sign": ([(F, FAN, FAN.replace("al + (", "al - ("))], "V1", "", {}),
    "fan_velocity_sign": ([(F, "un = at + a;", "un = at - a;")], "V1", "", {}),
    "fan_right_velocity_sign": ([(F, "un = at - a;", "un = at + a;")], "V1 V2", "", {}),
    "fan_g_minus_1": ([(F, FAN, FAN.replace("GAMMA + 1.0f", "GAMMA - 1.0f"))], "V1", "", {}),
    "fan_other_transverse": (
        [(F, "un = at + a;\n    ut = ql->u[other];", "un = at + a;\n    ut = qr->u[other];")], "V1", "", {}),
    "fan_exponent_of_p": (
        [(F, "powf(a / al, 2.0f * GAMMA / (GAMMA - 1.0f))", "powf(a / al, 2.0f / (GAMMA - 1.0f))")], "V1", "", {}),
    "edge_no_factor_2": ([(F, "(ul + 2.0f * al / (GAMMA - 1.0f) > at)", "(ul + al / (GAMMA - 1.0f) > at)")], "V1", "", {}),
    "no_fan_test": ([(F, "} else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {", "} else if (ul > ul + al) {")], "V1", "", {}),
    "no_head_test": ([(F, "if (ul - al >= at) {", "if (ul > ul + al) {")], "V1", "", {}),
    "test_no_factor_2": ([(F, ">= 2.0f * (al + ar) / (GAMMA - 1.0f)", ">= (al + ar) / (GAMMA - 1.0f)")], "", "V5", {}),
    "test_strict": ([(F, ">= 2.0f * (al + ar)", "> 2.0f * (al + ar)")], "V1", "V5", {}),
}
# FAULT properties that the table does not name. It leaves V2 out where only one side is wrong, because its mirror test has
# other states; a wrong fan can have a negative sound speed, so no power; and it ran no H property on a wrong vacuum test,
# which gives the vacuum flux to states without vacuum. With a floor in the mass flux only, the energy flux does not follow a
# shift of the transverse velocity.
MORE = {**dict.fromkeys(("fan_sound_speed_sign", "fan_velocity_sign", "fan_g_minus_1", "fan_other_transverse",
                         "fan_exponent_of_p", "edge_no_factor_2", "no_fan_test", "no_head_test"), "V2"),
        "fan_of_the_other_side": "V3", "test_no_factor_2": "H3", "flux_density_floor": "H15"}
PLANTS = [("hllc", n) for n in HLLC] + [("vacuum", n) for n in VACUUM]


@pytest.mark.parametrize("group,name", PLANTS, ids=[f"{g}-{n}" for g, n in PLANTS])
def test_plant(tmp_path, group, name):
    edits, faults, facts, unknown = (HLLC if group == "hllc" else VACUUM)[name]
    r = judged(tmp_path, "struct", edits)
    got = short(r)
    want = {n: "UNKNOWN" if n in unknown else "FAULT" for n in (faults + " " + MORE.get(name, "")).split()}
    assert {n: got[n] for n in want} == want
    for h in facts.split():
        assert ("UNKNOWN" if h in unknown else "FACT") in [got[n] for n in got if n.split()[0] == h], (h, got)
    assert {n for n in got if got[n] == "FAULT"} == {n for n in want if want[n] == "FAULT"}, got
    for n in want:
        for row in r["verdicts"][n]["paths"].values():
            assert row["verdict"] != "FAULT" or row["witness"]


# ---------------------------------------------------------------- correct code

# What is not VERIFIED. Every other property must be.
SEARCHED = {"H5 estimate jumps": "UNKNOWN", "H8 (ii)": "FACT", "H9 pressure": "FACT", "V1 rho = 0": "FACT", "V4": "FACT"}
CORRECT = {"struct": SEARCHED, "plain": {**SEARCHED, "V1 rho = 0": "UNKNOWN"}, "floor": SEARCHED,
           "adaptive": {**SEARCHED, "H8 (ii)": "UNKNOWN"}}


@pytest.mark.parametrize("name,d", [(n, d) for n in CORRECT for d in (0, 1) if n != "plain" or d == 0])
def test_correct(tmp_path, name, d):
    r = judged(tmp_path, name, d=d)
    said = {n: x.get("without_the_block", x["verdict"]) for n, x in r["verdicts"].items()}
    assert {n: v for n, v in said.items() if v != "VERIFIED"} == CORRECT[name]
    # adaptive has 128 paths, and the proofs that some are empty have a time limit: on a slow machine one may stay open, and
    # then, and only then, nothing is VERIFIED
    assert bool(r["blocked"]) == ("VERIFIED" not in short(r).values())
    assert not r["blocked"] or name == "adaptive" and all(x.startswith("(ii-a): not hit") for x in r["blocked"])
    assert {n.split()[0] for n in r["verdicts"]} == set(judge.TITLES)
    assert r["direction"] == (None if name == "plain" else d) and r["role_check"] == [] and r["refused"] == {}
    assert r["join_check"]["differ"] == 0 and r["join_check"]["compared"] > 1000
    assert bool(r["roles_not_checked"]) == (name == "plain")
    entry = set(r["paths"]["entry"])
    assert entry and all(x["conditions"] for x in r["paths"]["entry"].values())
    for n in ("H1", "H2", "H3", "H6", "H12", "H13", "H15", "V1", "V3", "V5"):    # nothing is dropped
        assert entry <= set(r["verdicts"][n]["paths"]), n
    assert (len(r["paths"]["estimator"]) > 100) == (name == "adaptive")
    floors = {n: x["with_floors"]["verdict"] for n, x in r["verdicts"].items() if "with_floors" in x}
    assert bool(floors) == (name == "floor")
    if floors:
        assert {floors[n] for n in ("H1", "H2", "H3", "V1")} == {"REFUTED"}
        assert "VERIFIED" not in floors.values()


# ---------------------------------------------------------------- wrong mappings

def exchange(piece):
    """Left and right exchanged in the roles of the entry function or of one piece."""
    def change(m):
        F = m["entry"] if piece == "entry" else m["pieces"][piece]
        for a, role in F["arguments"].items():
            if role.split(".")[0] in ("left", "right"):
                F["arguments"][a] = role.replace("left", "x").replace("right", "left").replace("x", "right")
    return change


def everywhere(m):
    for piece in ("entry", *m["pieces"]):
        exchange(piece)(m)


@pytest.mark.parametrize("piece", ["entry", "estimator", "sampler", "vacuum_test", "vacuum_solution"])
def test_left_and_right_exchanged(tmp_path, piece):
    r = judged(tmp_path, "struct", change=exchange(piece))
    assert r["role_check"]
    assert "VERIFIED" not in short(r).values()


def test_left_and_right_exchanged_everywhere(tmp_path):
    """The roles agree with each other, so only the formulas can show it."""
    got = short(judged(tmp_path, "struct", change=everywhere))
    assert {got[n] for n in ("H3", "H4", "H6", "H10", "V1")} == {"FAULT"}           # H1 and H2 cannot: at equal states
    assert {n for n in got if got[n] == "VERIFIED"} == {"H3 outside G", "H8", "H8 (i)"}  # true: the estimate is symmetric


# ---------------------------------------------------------------- pieces that are missing or refused

NO_VACUUM = [("face.c", """  if (empties(ql, qr, dim)) {
    vacuum(ql, qr, dim, at, out);
  } else {
    estimate(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, out);
  }
""", """  estimate(ql, qr, dim, &sl, &sm, &sr);
  sample(ql, qr, dim, at, sl, sm, sr, out);
""")]


def without_vacuum(m):
    m["pieces"]["vacuum_test"] = m["pieces"]["vacuum_solution"] = "none"


def test_not_correct_without_a_vacuum_route(tmp_path):
    got = short(judged(tmp_path, "struct", NO_VACUUM, without_vacuum))
    assert got["V1"] == "FAULT" and got["V2"] == got["V3"] == "not applicable"
    assert {n for n in got if got[n] == "FAULT"} == {"V1"}
    assert got["H3"] == "VERIFIED"


LOOP = ("  float al = sqrtf(GAMMA * ql->p / ql->rho);", "  float al = 0.0f;\n  while (al * al * ql->rho < GAMMA * ql->p) al += 1.0f;")


def test_a_refused_estimator(tmp_path):
    r = judged(tmp_path, "struct", [("estimate.c", *LOOP)])
    assert set(r["refused"]) >= {"estimator"}
    for n, x in r["verdicts"].items():
        assert x["verdict"] == "UNKNOWN" and "not audited" in x["reason"] or n.startswith("V"), (n, x)
    assert set(judge.TITLES) <= {n.split()[0] for n in r["verdicts"]}


def test_a_refused_entry_function(tmp_path):
    r = judged(tmp_path, "struct", [("face.c", "  float sr;\n  if (empties", "  float sr;\n  while (at > 1.0f) at -= 1.0f;\n  if (empties")])
    assert "entry" in r["refused"]
    assert all(x["verdict"] == "UNKNOWN" and x["reason"].startswith("not audited") for x in r["verdicts"].values())
    assert set(r["verdicts"]) == set(judge.TITLES)


def test_a_refused_file(tmp_path):
    path = built(tmp_path, "struct", change=lambda m: m.update(cflags=["-ffast-math"]))
    r = judge.judge(path)
    assert "not_audited" in r
    assert {x["verdict"] for x in r["directions"][0]["verdicts"].values()} == {"UNKNOWN"}


# ---------------------------------------------------------------- limits, failures and the record

def test_time_limit():
    def spin():
        while True:
            pass
    t = time.process_time()
    result, message = judge.limited(1, spin)
    assert result is None and message.startswith("time limit of 1 s") and time.process_time() - t < 30
    assert judge.limited(1, lambda: 5) == (5, None)


def test_a_failure_stops_one_property_only(tmp_path, monkeypatch):
    def fails(*_):
        raise RuntimeError("on purpose")

    def late(*_):
        raise proofs.Late("time limit on purpose")
    monkeypatch.setattr(proofs, "h6", fails)
    monkeypatch.setattr(proofs, "h13", late)
    monkeypatch.setattr(judge.H, "h1", fails)
    r = judged(tmp_path, "struct")
    x = r["verdicts"]
    assert x["H6"]["verdict"] == "UNKNOWN" and "RuntimeError: on purpose" in x["H6"]["reason"]
    assert x["H13"]["verdict"] == "UNKNOWN" and "time limit on purpose" in x["H13"]["reason"]
    assert any("on purpose" in n for n in x["H1"]["notes"])
    assert x["H3"]["verdict"] == x["H15"]["verdict"] == x["V1"]["verdict"] == "VERIFIED"


def test_the_record(tmp_path, monkeypatch, capsys):
    path = built(tmp_path, "struct")
    monkeypatch.setattr(judge, "judge_direction", lambda m, d, build, *_: {"direction": d, "verdicts": {}})
    judge.main([path, str(tmp_path / "out.json")])
    with open(tmp_path / "out.json") as f:
        r = json.load(f)
    assert r["complete"] is True and records.read(tmp_path / "out.json") == r
    assert re.fullmatch("[0-9a-f]{40}( with changes)?", r["judge_commit"])
    assert "gcc" in r["compiler"] and r["limits_in_seconds"] == judge.LIMITS and r["flags"]
    assert {os.path.basename(k) for k in r["sha256"]} >= {"mapping", "face.c", "estimate.c", "gas.h"}
    assert all(re.fullmatch("[0-9a-f]{64}", v) for v in r["sha256"].values())
    assert [x["direction"] for x in r["directions"]] == [0, 1]
    assert "direction 1" in capsys.readouterr().out


if __name__ == "__main__":  # a report of every plant: python test_judge.py [text in the name ...]
    for g, n in PLANTS:
        if not sys.argv[1:] or any(a in f"{g}-{n}" for a in sys.argv[1:]):
            edits, faults, facts, _ = (HLLC if g == "hllc" else VACUUM)[n]
            t = time.time()
            with tempfile.TemporaryDirectory() as folder:
                r = judged(folder, "struct", edits)
            got, want = short(r), (faults + " " + MORE.get(n, "")).split()
            print(f"{g}-{n} {time.time() - t:.0f} s  sstar {r['sstar']['textbook']}",
                  "\n   named and FAULT:", *(x for x in want if got[x] == "FAULT"),
                  "\n   NAMED, NOT FAULT:", *(f"{x}={got[x]}" for x in want if got[x] != "FAULT"),
                  "\n   FAULT, not named:", *(x for x in got if got[x] == "FAULT" and x not in want),
                  f"\n   FACT (named {facts}):", *(x for x in got if got[x] == "FACT"),
                  "\n   UNKNOWN:", *(x for x in got if got[x] == "UNKNOWN"),
                  "\n   check:", r["join_check"]["differ"], r["role_check"], r["roles_not_checked"], flush=True)
