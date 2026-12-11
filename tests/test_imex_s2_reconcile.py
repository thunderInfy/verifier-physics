"""benchmark/imex_s2/reconcile_triage.py on SYNTHETIC writer outputs (built here, in a tmp dir): every branch of the
registered disagreement rule, the unresolved cases, agreement, the LIMIT line, each control's hit rule, schema
violations and determinism. The real outputs are tested only when both exist (skipped otherwise)."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "imex_s2"
REAL_OUT = DIR / "triage" / "out"


def _load():
    spec = importlib.util.spec_from_file_location("imex_s2_reconcile_triage", DIR / "reconcile_triage.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _load()
CTX = R.load_context()
KEY_IDS = sorted(i for i, m in CTX["id_map"].items() if "key" in m)
KEY_OF = {i: m["key"] for i, m in CTX["id_map"].items() if "key" in m}


def _answer(i, classes, cite=None, note="synthetic"):
    return {"id": i, "classes": list(classes), "cite": cite if cite is not None else ["unstated"] * len(classes),
            "note": note}


def _write(tmp, w1=None, w2=None, raw=None):
    """Both writers answer ['order'] for every item unless overridden (id -> classes or full answer dict)."""
    for w, over in (("w1", w1 or {}), ("w2", w2 or {})):
        if raw and w in raw:
            (tmp / f"triage_out_{w}.json").write_text(raw[w])
            continue
        rows = []
        for i in sorted(CTX["id_map"]):
            o = over.get(i, ["order"])
            rows.append(o if isinstance(o, dict) else _answer(i, o))
        (tmp / f"triage_out_{w}.json").write_text(json.dumps(rows, indent=1))
    return tmp


def _rec(res, i):
    return next(r for r in res["keys"] if r["id"] == i)


# ------------------------------------------------------------------ the rule, pair by pair

@pytest.mark.parametrize("c1,c2,branch,classes,out_writer", [
    (["order"], ["order"], "agree", ["order"], None),
    (["L-stable"], ["L-stable"], "agree", ["L-stable"], None),
    (["OUT: multistep"], ["order"], "out", ["OUT: multistep"], "w1"),
    (["order"], ["OUT: rosenbrock_w"], "out", ["OUT: rosenbrock_w"], "w2"),
    (["OUT: multistep"], ["OUT: solver_tolerance"], "out", ["OUT: multistep"], "w1"),   # first writer's reason
    (["OUT: parametrised_family"], ["OUT: parametrised_family"], "out", ["OUT: parametrised_family"], "w1"),
    (["OUT: multistep", "order"], ["order"], "out", ["OUT: multistep"], "w1"),           # OUT inside a split
    (["order", "A-stable"], ["OUT: not_a_tableau_claim"], "out", ["OUT: not_a_tableau_claim"], "w2"),
    (["A-stable"], ["L-stable"], "stricter", ["L-stable"], None),
    (["L-stable"], ["A-stable"], "stricter", ["L-stable"], None),
    (["order"], ["IMEX order"], "stricter", ["IMEX order"], None),
    (["IMEX order"], ["order"], "stricter", ["IMEX order"], None),
    (["order"], ["same-abscissae"], "unordered", ["OUT: triage_disagreement"], None),
    (["A-stable"], ["order"], "unordered", ["OUT: triage_disagreement"], None),
    (["L-stable"], ["IMEX order"], "unordered", ["OUT: triage_disagreement"], None),
    (["order", "L-stable"], ["L-stable", "order"], "agree", ["order", "L-stable"], None),  # same split, any order
])
def test_rule_branches(c1, c2, branch, classes, out_writer):
    r = R.reconcile_pair(c1, c2)
    assert r["status"] == "reconciled"
    assert r["branch"] == branch and r["classes"] == classes
    assert r.get("out_writer") == out_writer


@pytest.mark.parametrize("c1,c2,case", [
    (["order", "A-stable"], ["order", "L-stable"], "split_differs"),
    (["order"], ["order", "A-stable"], "split_differs"),
    (["IMEX order", "same-abscissae"], ["order"], "split_differs"),
    (["OUT: multistep", "OUT: solver_tolerance"], ["order"], "several_out_reasons"),
    (["order"], ["OUT: multistep", "OUT: rosenbrock_w"], "several_out_reasons"),
])
def test_unresolved_cases_get_no_verdict(c1, c2, case):
    r = R.reconcile_pair(c1, c2)
    assert r["status"] == "unresolved" and r["case"] == case and r["classes"] is None


def test_first_out_writer_with_one_reason_beats_other_writer_with_several():
    r = R.reconcile_pair(["OUT: multistep"], ["OUT: rosenbrock_w", "OUT: solver_tolerance"])
    assert r["status"] == "reconciled" and r["classes"] == ["OUT: multistep"]


def test_rule_tables_match_the_entry():
    entry = (ROOT / R.ENTRY).read_text()
    assert ("order | A-stable | L-stable | IMEX order | same-abscissae | OUT: multistep | OUT: rosenbrock_w | "
            "OUT: solver_tolerance | OUT: parametrised_family | OUT: not_a_tableau_claim | "
            "OUT: triage_disagreement") in entry
    assert " | ".join(R.CLASSES) in entry
    assert "L-stable over A-stable; IMEX order over order" in entry
    assert set(R.STRICTER.values()) == {"L-stable", "IMEX order"}


# ------------------------------------------------------------------ end to end

def test_build_end_to_end(tmp_path):
    a, b, c, d, e, f = KEY_IDS[:6]
    _write(tmp_path,
           w1={a: ["A-stable"], b: ["OUT: multistep"], c: ["order"], d: ["order", "A-stable"], e: ["order", "L-stable"],
               f: ["OUT: multistep", "OUT: solver_tolerance"]},
           w2={a: ["L-stable"], b: ["order"], c: ["same-abscissae"], d: ["A-stable", "order"], e: ["order"]})
    res = R.build(tmp_path)
    assert res["counts"]["keys"] == 74 and len(res["keys"]) == 74
    assert {r["key"] for r in res["keys"]} == set(KEY_OF.values())
    assert not any(r["id"] in ("T001", "T002", "T025") for r in res["keys"])
    assert _rec(res, a)["classes"] == ["L-stable"] and _rec(res, a)["branch"] == "stricter"
    assert _rec(res, b)["classes"] == ["OUT: multistep"] and _rec(res, b)["out_writer"] == "w1"
    assert _rec(res, c)["classes"] == ["OUT: triage_disagreement"]
    assert _rec(res, d)["classes"] == ["order", "A-stable"] and _rec(res, d)["agree"]
    assert _rec(res, e)["status"] == "unresolved" and _rec(res, e)["classes"] is None
    assert _rec(res, f)["status"] == "unresolved"
    assert [u["id"] for u in res["unresolved"]] == [x["id"] for x in res["keys"] if x["status"] == "unresolved"]
    assert {u["case"] for u in res["unresolved"]} == {"split_differs", "several_out_reasons"}
    cnt = res["counts"]
    assert cnt["unresolved"] == 2 and cnt["reconciled"] == 72
    assert cnt["out_keys"] == 2                      # b (multistep) and c (triage_disagreement)
    assert cnt["in_scope_keys"] == 70 and cnt["in_scope_claims"] == 71   # d is one key, two claims
    # agreement: same class set; a, b, c, e, f disagree; d agrees (order ignored)
    assert res["agreement"]["pooled"] == {"k": 69, "n": 74}
    assert sum(v["n"] for v in res["agreement"]["by_repo"].values()) == 74
    assert sum(v["agree"] for v in res["agreement"]["by_repo"].values()) == 69
    assert res["keys"] == sorted(res["keys"], key=lambda r: R.key_sort(r["key"]))


def test_limit_line(tmp_path):
    hi = [i for i in KEY_IDS if (CTX["items"][i]["stated_order"] or 0) > 3]
    none = [i for i in KEY_IDS if CTX["items"][i]["stated_order"] is None]
    low = [i for i in KEY_IDS if CTX["items"][i]["stated_order"] == 3]
    assert hi and none and low
    over = {hi[0]: ["IMEX order"], none[0]: ["IMEX order", "same-abscissae"], low[0]: ["IMEX order"]}
    w2 = dict(over)
    w2[hi[1]] = ["IMEX order"]       # w1 says order, w2 IMEX order -> IMEX order (stricter) -> LIMIT
    if len(hi) > 2:
        w2[hi[2]] = ["OUT: multistep"]
        over[hi[2]] = ["IMEX order"]   # OUT dominates: not LIMIT
    res = R.build(_write(tmp_path, w1=over, w2=w2))
    assert res["limit"]["keys"] == sorted([KEY_OF[hi[0]], KEY_OF[hi[1]]], key=R.key_sort)
    assert res["limit"]["count"] == 2
    assert res["limit"]["undetermined"] == [KEY_OF[none[0]]]
    md = R.render_md(res)
    assert "LIMIT (IMEX order > 3): 2 keys" in md


# ------------------------------------------------------------------ controls

@pytest.mark.parametrize("cid,classes,hit", [
    ("T001", ["order"], True),
    ("T001", ["order", "A-stable"], False),
    ("T001", ["OUT: multistep", "order"], False),
    ("T001", ["IMEX order"], False),
    ("T002", ["order"], False),
    ("T002", ["OUT: multistep", "order"], True),
    ("T002", ["OUT: multistep"], True),
    ("T002", ["OUT: rosenbrock_w"], False),
    ("T025", ["L-stable"], True),
    ("T025", ["order", "A-stable", "L-stable"], True),
    ("T025", ["A-stable"], False),
    ("T025", ["L-stable", "OUT: not_a_tableau_claim"], False),
])
def test_control_hit_rules(tmp_path, cid, classes, hit):
    res = R.build(_write(tmp_path, w1={cid: classes}, w2={cid: ["OUT: not_a_tableau_claim"]}))
    row = next(c for c in res["controls"] if c["id"] == cid)
    assert row["w1"] == {"classes": classes, "hit": hit}
    assert row["w2"]["hit"] is False
    assert all(r["id"] != cid for r in res["keys"])


def test_hit_rule_texts_are_the_key_texts():
    key = json.loads((DIR / "triage_controls_key.json").read_text())
    assert {c["name"]: c["hit_rule"] for c in key["controls"]} == {n: t for n, (t, _) in R.HIT_RULES.items()}
    assert {c["id"] for c in key["controls"]} == {"T001", "T002", "T025"}


# ------------------------------------------------------------------ schema

def _err(tmp_path, **kw):
    _write(tmp_path, **kw)
    with pytest.raises(R.TriageError) as e:
        R.build(tmp_path)
    return str(e.value)


def _valid_rows():
    return [_answer(i, ["order"]) for i in sorted(CTX["id_map"])]


@pytest.mark.parametrize("answer,needle", [
    ({"id": "T003", "classes": ["order"], "cite": ["unstated"]}, "fields"),
    ({"id": "T003", "classes": ["order"], "cite": ["unstated"], "note": "x", "extra": 1}, "fields"),
    (_answer("T003", []), "non-empty"),
    (_answer("T003", ["Order"]), "not in the registered list"),
    (_answer("T003", ["OUT: triage_disagreement"]), "no writer may set"),
    (_answer("T003", ["order", "OUT: triage_disagreement"]), "no writer may set"),
    (_answer("T003", ["order", "order"]), "listed twice"),
    (_answer("T003", ["order", "A-stable"], cite=["unstated"]), "same length"),
    (_answer("T003", ["order"], note=""), "does not say why"),
    (_answer("T003", ["order"], note=3), "note is not a string"),
    (_answer("T003", ["order"], cite=["no such words in any quote"]), "neither"),
    (_answer("T003", ["order"], cite=["docs/src/no_such_file.md:3"]), "neither"),
    (_answer("T025", ["L-stable"], cite=["framework/doc/content/source/timeintegrators/LStableDirk2.md:40"]),
     "neither"),
])
def test_schema_violations_name_writer_and_id(tmp_path, answer, needle):
    msg = _err(tmp_path, w2={answer["id"]: answer})
    assert needle in msg and "writer w2" in msg and f"id {answer['id']}" in msg


def test_missing_duplicate_unknown_ids(tmp_path):
    rows = _valid_rows()
    assert "ids missing: ['T077']" in _err(tmp_path, raw={"w1": json.dumps(rows[:-1])})
    assert "more than once" in _err(tmp_path, raw={"w1": json.dumps(rows + [rows[0]])})
    assert "not an item id" in _err(tmp_path, raw={"w1": json.dumps(rows + [_answer("T078", ["order"])])})
    assert "not valid JSON" in _err(tmp_path, raw={"w1": "[{"})
    assert "not a list" in _err(tmp_path, raw={"w1": json.dumps({"T003": ["order"]})})
    _write(tmp_path)
    (tmp_path / "triage_out_w2.json").unlink()
    with pytest.raises(R.TriageError, match="writer w2"):
        R.build(tmp_path)


def test_valid_cites_accepted(tmp_path):
    ev = CTX["items"]["T003"]["evidence"][0]
    words = " ".join(ev["quote"].split()[:3])
    path_cite = f"{ev['file']}:{ev['lines'][0]}"
    moose = "framework/doc/content/source/timeintegrators/LStableDirk2.md:22"
    res = R.build(_write(tmp_path, w1={
        "T003": _answer("T003", ["order", "A-stable"], cite=[path_cite, "  " + words.replace(" ", "\n ") + " "]),
        "T025": _answer("T025", ["L-stable", "order"], cite=[moose, "The method is L-stable:"]),
    }))
    assert _rec(res, "T003")["w1"]["cite"][0] == path_cite


# ------------------------------------------------------------------ determinism and the CLI

def test_deterministic_and_write_only_with_flag(tmp_path, capsys):
    a, b = KEY_IDS[:2]
    _write(tmp_path, w1={a: ["A-stable"], b: ["order", "L-stable"]}, w2={a: ["L-stable"], b: ["order"]})
    r1, r2 = R.build(tmp_path), R.build(tmp_path)
    assert R.dump_json(r1) == R.dump_json(r2) and R.render_md(r1) == R.render_md(r2)
    assert R.main(["--out-dir", str(tmp_path)]) == 0
    assert capsys.readouterr().out == R.render_md(r1)
    assert not (tmp_path / "RECONCILED.json").exists() and not (tmp_path / "RECONCILED.md").exists()
    assert R.main(["--out-dir", str(tmp_path), "--write"]) == 0
    j1, m1 = (tmp_path / "RECONCILED.json").read_bytes(), (tmp_path / "RECONCILED.md").read_bytes()
    assert R.main(["--out-dir", str(tmp_path), "--write"]) == 0
    assert (tmp_path / "RECONCILED.json").read_bytes() == j1 and (tmp_path / "RECONCILED.md").read_bytes() == m1
    assert json.loads(j1) == json.loads(R.dump_json(r1))
    assert str(tmp_path) not in j1.decode() and str(tmp_path) not in m1.decode()


def test_cli_error_exit(tmp_path, capsys):
    _write(tmp_path, w1={"T003": _answer("T003", ["OUT: triage_disagreement"])})
    assert R.main(["--out-dir", str(tmp_path)]) == 1
    assert "writer w1, id T003" in capsys.readouterr().err


# ------------------------------------------------------------------ the real outputs, once committed

def test_real_outputs():
    assert all((REAL_OUT / f"triage_out_{w}.json").is_file() for w in R.WRITERS), "triage outputs are committed"
    res = R.build(REAL_OUT)
    assert res["counts"]["keys"] == 74
    for name, text in (("RECONCILED.json", R.dump_json(res)), ("RECONCILED.md", R.render_md(res))):
        p = REAL_OUT / name
        assert p.is_file(), f"{name} is committed on main"
        assert p.read_text() == text, f"{name} is not what the script writes from the committed outputs"
