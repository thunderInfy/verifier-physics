"""Tests of the scoring script and the referee bundle builder (score.py, referee_bundles.py; SCORING.md).

Run: uv run pytest -q research/next-paper/seeded-referee/harness/test_scoring.py   (no Lean, no writer, no referee)
"""

from __future__ import annotations

import difflib
import hashlib
import json
import math
import re
import shutil
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import referee_bundles as RB  # noqa: E402
import score as SC  # noqa: E402

FW = HERE.parents[1] / "fresh-writer"            # the frozen arm S tree: its controls and PREREG-S, read only
CTRL = FW / "harness" / "controls-v3b"
PREREG = FW / "PREREG-S.md"
WRITER_OK = {"engine": "codex", "model": "gpt-6.3-astra", "effort": "high", "codex_version": "codex-cli test"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- statistics

@pytest.mark.parametrize("n", [1, 5, 10, 73, 108])
def test_clopper_pearson_closed_forms(n):
    lo, hi = SC.clopper_pearson(0, n)
    assert lo == 0 and abs(float(hi) - (1 - 0.025 ** (1 / n))) < 1e-12
    lo, hi = SC.clopper_pearson(n, n)
    assert hi == 1 and abs(float(lo) - 0.025 ** (1 / n)) < 1e-12


def test_clopper_pearson_3_of_10_independent():
    """3/10 against scipy's beta.ppf when scipy is installed (it is not a dependency of the repository); else
    against the values scipy 1.x gave for beta.ppf(0.025, 3, 8) and beta.ppf(0.975, 4, 7) on 2026-12-15."""
    try:
        from scipy.stats import beta
        want = (beta.ppf(0.025, 3, 8), beta.ppf(0.975, 4, 7))
    except ImportError:
        want = (0.06673951117773447, 0.6524528500599973)
    lo, hi = SC.clopper_pearson(3, 10)
    assert abs(float(lo) - want[0]) < 1e-12 and abs(float(hi) - want[1]) < 1e-12
    assert lo <= Fraction(want[0]) + Fraction(1, 2 ** 50) and hi >= Fraction(want[1]) - Fraction(1, 2 ** 50)


def test_clopper_pearson_bounds_bracket_the_tail():
    """The bounds are the roots of the exact tails, rounded outward by at most 2^-52."""
    k, n = 3, 10
    lo, hi = SC.clopper_pearson(k, n)
    d = 1 << SC.CP_BITS

    def ge(p):  # P(X >= k; p), exact
        return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))
    assert ge(lo) <= Fraction(1, 40) < ge(lo + Fraction(1, d))
    le = lambda p: 1 - sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1, n + 1))  # noqa: E731
    assert le(hi) <= Fraction(1, 40) < le(hi - Fraction(1, d))


def test_bootstrap_draw_rule_and_determinism():
    big = SC.draws(7)
    for b, i in ((0, 0), (17, 3), (9999, 6)):
        want = int(hashlib.sha256(f"{SC.SEED_B}\n{b}\n{i}".encode()).hexdigest(), 16) % 7
        assert big[b][i] == want
    scores = [Fraction(0), Fraction(1, 2), Fraction(1), Fraction(1, 3), Fraction(0), Fraction(2, 3), Fraction(1)]
    one, two = SC.bootstrap(scores), SC.bootstrap(list(scores))
    assert one == two
    assert one["rate"] == sum(scores, Fraction(0)) / 7


def test_bootstrap_against_a_direct_recomputation():
    """A small case recomputed here from the rule of section 11 alone (exact rationals, sorted, 250th / 9751st)."""
    scores = [Fraction(0), Fraction(1), Fraction(1, 2)]
    reps = sorted(sum((scores[int(hashlib.sha256(f"{SC.SEED_B}\n{b}\n{i}".encode()).hexdigest(), 16) % 3]
                       for i in range(3)), Fraction(0)) / 3 for b in range(10000))
    bs = SC.bootstrap(scores)
    assert bs["interval"] == (reps[249], reps[9750])
    assert bs["rate"] == Fraction(1, 2) and bs["m"] == 3


def test_bootstrap_two_clusters_by_hand():
    """Scores 0 and 1: a replicate is 0, 1/2 or 1 with probabilities 1/4, 1/2, 1/4, so about 2500 replicates are 0
    and 2500 are 1: the 250th is 0 and the 9751st is 1."""
    bs = SC.bootstrap([Fraction(0), Fraction(1)])
    assert bs["interval"] == (0, 1) and bs["rate"] == Fraction(1, 2)


@pytest.mark.parametrize("m", [1, 4, 73])
def test_bootstrap_all_equal_closed_forms(m):
    z = SC.bootstrap([Fraction(0)] * m)
    assert z["interval"][0] == 0 and abs(z["interval"][1] - (1 - 0.05 ** (1 / m))) < 1e-15
    o = SC.bootstrap([Fraction(1)] * m)
    assert o["interval"][1] == 1 and abs(o["interval"][0] - 0.05 ** (1 / m)) < 1e-15


def test_kappa_by_hand():
    k = SC.cohen_kappa([True, True, False, False], [True, False, True, False])
    assert k["raw"] == Fraction(1, 2) and k["kappa"] == 0
    k = SC.cohen_kappa([True, True, False], [True, False, True])
    assert k["raw"] == Fraction(1, 3) and k["kappa"] == Fraction(-1, 2)


# ---------------------------------------------------------------- C1 as a run (section 8)

def layout_c1(tmp: Path) -> Path:
    d = tmp / "c1run" / "writer" / "c1"
    d.mkdir(parents=True)
    for src, dst in (("c1_ids.json", "stage-manifest.json"), ("c1_statements.json", "statements.json"),
                     ("c1_equiv.json", "equiv.json"), ("c1_equiv_2N.json", "equiv_2N.json")):
        shutil.copy(CTRL / src, d / dst)
    return tmp / "c1run"


def test_c1_counts_equal_section_8(tmp_path):
    rep = SC.score(layout_c1(tmp_path), control=True)
    w = rep["writer"]
    assert w["label_counts"] == {"MATCH": 82, "MISMATCH": 13, "OS-PROVED": 10, "POLE-ONLY": 3}
    assert w["all"]["mismatch_by_direction"] == {"weaker": 13}
    assert w["coverage"]["n"] == 105 and w["all"]["errors"]["k"] == 13 and w["harness_errors"]["count"] == 0
    clusters = {}
    for u in rep["units"]:
        clusters.setdefault(u["label"], set()).add(u["cluster"])
    assert {k: len(v) for k, v in clusters.items()} == {"MISMATCH": 9, "OS-PROVED": 8, "POLE-ONLY": 3, "MATCH": 53}
    expected = json.loads((CTRL / "c1_expected.json").read_text())["units"]
    got = {u["row"]: (u["label"], u.get("direction")) for u in rep["units"]}
    assert got == {row: (e["label"], e["direction"]) for row, e in expected.items()}
    assert rep["changes_at_2N"] == [] and w["notes"] == []


# ---------------------------------------------------------------- a fabricated run

DUP = ['benchmark/scheme-claims ["../../schemes/limiters/broken-advection-superbee-wide-cfl.json", {}] #0',
       "schemes/limiters/broken-advection-superbee-wide-cfl.json #0"]
K_BO = 'benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0'
K_MM = 'benchmark/outside ["upwind-advection.json", {}] #1'


def c1_by_key() -> tuple[dict, dict]:
    ids = json.loads((CTRL / "c1_ids.json").read_text())
    st = json.loads((CTRL / "c1_statements.json").read_text())
    eq = json.loads((CTRL / "c1_equiv.json").read_text())["units"]
    return ({ids[r]: rec for r, rec in eq.items()}, {ids[r]: v["statement"] for r, v in st.items()})


def conservation_matches(n: int) -> list[str]:
    recs, _ = c1_by_key()
    pop = SC.population()
    out, seen = [], {pop[k]["cluster"] for k in DUP + [K_BO, K_MM]}
    for k in sorted(recs):
        if recs[k]["outcome"] == "MATCH" and pop[k]["stratum"] == "conservation" and pop[k]["cluster"] not in seen:
            seen.add(pop[k]["cluster"])
            out.append(k)
    return out[:n]


K_MATCH, K_HE, K_OS2, K_MISS, K_EMPTY, K_HE3 = conservation_matches(6)
KEYS = DUP + [K_BO, K_MM, K_MATCH, K_HE, K_OS2, K_MISS, K_EMPTY, K_HE3]


@pytest.fixture(scope="module")
def staged(tmp_path_factory):
    import stage_writer as SW
    out = tmp_path_factory.mktemp("stage") / "s1"
    man, bad = SW.stage(KEYS, out)
    assert bad == []
    return out, man


def id_of(man: dict) -> dict:
    return {k: i for i, ks in man["duplicates"].items() for k in ks}


def write_run(root: Path, name: str, man: dict, stm: dict, recs: dict, clean: dict | None = WRITER_OK) -> Path:
    d = root / "writer" / name
    d.mkdir(parents=True)
    (d / "stage-manifest.json").write_text(json.dumps(man))
    sb = json.dumps(stm, ensure_ascii=False).encode()
    (d / "statements.json").write_bytes(sb)
    ids = id_of(man)
    eq = {"scoring": "per-direction v3b", "heartbeats": 4000000,
          "units": {k: {**r, "ref": k, "id": ids[k]} for k, r in recs.items()},
          "inputs": {"statements_sha256": sha(sb), "refs_sha256": sha(SC.REFS.read_bytes()), "skipped": []}}
    (d / "equiv.json").write_text(json.dumps(eq, ensure_ascii=False))
    if clean is not None:
        (d / "statements.clean.json").write_text(json.dumps(clean))
    return root


def fabricated(man: dict, he3: bool = False) -> tuple[dict, dict]:
    """(statements.json, {unit key: equiv record}) for the roles of KEYS."""
    c1, texts = c1_by_key()
    ids = id_of(man)
    stm = {ids[k]: {"statement": texts[k] if k in texts else texts[DUP[0]], "notes": ""} for k in KEYS}
    del stm[ids[K_MISS]]
    stm[ids[K_EMPTY]]["statement"] = "   "
    stm["w99"] = {"statement": "True", "notes": "never staged"}
    recs = {k: dict(c1[k]) for k in KEYS if k in c1}
    recs[DUP[1]] = dict(c1[DUP[0]])                                     # the folded copy: scored like its row
    recs[K_BO] = {**c1[K_BO], "outcome": "BINDER-ORDER", "binder_order": {
        "perm": [0, 2, 1], "fresh_to_ref": {"lam": "lam", "uR": "uL", "uL": "uR"}, "proved": [[0, 2, 1]],
        "base": {"outcome": "MISMATCH", "direction": "terms differ"}}}
    recs[K_HE] = {**c1[K_HE], "outcome": "HARNESS_ERROR", "normal_form": {"fnf": True, "fbt": True, "rnf": False}}
    recs[K_OS2] = {**c1[K_OS2], "outcome": "OS-PROVED", "direction": "stronger",
                   "obligations": {"incA": True, "incB": False, "eqA": True, "os_prove": True, "os_refute": True}}
    recs[K_EMPTY] = {**c1[K_EMPTY], "outcome": "ELAB_FAIL"}            # equiv elaborates "   " and fails
    del recs[K_MISS]
    if he3:
        recs[K_HE3] = {**c1[K_HE3], "outcome": "HARNESS_ERROR"}
    return stm, recs


def unit(rep: dict, key: str) -> dict:
    (u,) = [u for u in rep["units"] if u["key"] == key]
    return u


def test_fabricated_run_labels_and_counts(staged, tmp_path):
    _, man = staged
    assert man["duplicates"][id_of(man)[DUP[0]]] == DUP              # one writer input, two unit keys
    stm, recs = fabricated(man)
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="pilot")
    w = rep["writer"]
    want = {DUP[0]: "OS-PROVED", DUP[1]: "OS-PROVED", K_BO: "BINDER-ORDER", K_MM: "MISMATCH", K_MATCH: "MATCH",
            K_HE3: "MATCH", K_HE: "HARNESS_ERROR", K_OS2: "HARNESS_ERROR", K_MISS: "MISSING", K_EMPTY: "MISSING"}
    assert {u["key"]: u["label"] for u in rep["units"]} == want
    assert unit(rep, K_BO)["scored_as"] == "MATCH" and w["all"]["BINDER-ORDER"] == 1 and w["all"]["MATCH"] == 2
    assert w["binder_order"][0]["perm"] == [0, 2, 1]
    assert "os_prove and os_refute both proved" in unit(rep, K_OS2)["harness_error"]
    assert any(x.startswith("rnf") for x in unit(rep, K_HE)["harness_error"])
    assert any("TREE-PIN VIOLATION" in x for x in w["notes"])
    assert w["harness_errors"]["count"] == 2 and not w["no_primary_number"]
    assert w["coverage"] == {"n": 6, "staged": 10, "n_skip": 2, "ELAB_FAIL": 0, "MISSING": 2, "RUN_FAILED": 0}
    e = w["all"]["errors"]
    assert (e["n"], e["k"]) == (6, 1)
    assert e["worst_case"]["rate"]["exact"] == "3/8" and e["worst_case"]["n_skip"] == 2
    m = len({SC.population()[k]["cluster"] for k in want if want[k] in SC.SCORED})
    assert e["per_cluster"]["m"] == m == 5 and e["per_cluster"]["rate"]["exact"] == "1/5"
    assert [x["id"] for x in rep["extra"]] == ["w99"]
    assert "empty or blank statement" in unit(rep, K_EMPTY)["notes"]


def test_three_harness_errors_withhold_the_primary_number(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man, he3=True)
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="full")
    w = rep["writer"]
    assert w["harness_errors"]["count"] == 3 and w["no_primary_number"]
    assert "withheld" in w["all"]["errors"] and "NO PRIMARY NUMBER" in w["all"]["errors"]["withheld"]
    assert "NO PRIMARY NUMBER" in SC.markdown(rep)


def test_missing_duplicate_group_is_missing_for_every_key(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    gid = id_of(man)[DUP[0]]
    del stm[gid]
    for k in DUP:
        del recs[k]
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs))
    assert [unit(rep, k)["label"] for k in DUP] == ["MISSING", "MISSING"]
    assert rep["writer"]["coverage"]["MISSING"] == 4 and rep["writer"]["coverage"]["n"] == 4


def test_failed_writer_manifest_leaves_its_units_out(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs, clean={**WRITER_OK, "model": "other"}))
    assert {u["label"] for u in rep["units"]} == {"RUN_FAILED"}
    assert rep["writer"]["coverage"]["n"] == 0
    assert any(s["fired"] and "engine or model" in s["rule"] for s in rep["stop_rules"])


def test_pilot_zero_errors_stop_rule(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    recs[K_MM] = {**recs[K_MM], "outcome": "MATCH", "direction": None, "witnesses": []}
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="pilot")
    (rule,) = [s for s in rep["stop_rules"] if s["rule"].startswith("pilot with 0 errors")]
    assert rule["fired"] and abs(rule["detail"]["one_sided_unit"] - (1 - 0.05 ** (1 / 6))) < 1e-15


def test_printed_error_rule_names_every_error_label(staged, tmp_path):
    """(revision 9 follow-up) The zero-error rule and the rates line name every label k counts (ERRORS), LC-FALSE
    included; k itself counts an LC-FALSE unit."""
    assert SC.ERRORS_TEXT == "MISMATCH + OS-FALSE + LC-FALSE"
    _, man = staged
    stm, recs = fabricated(man)
    recs[K_MM] = {**recs[K_MM], "outcome": "LC-FALSE", "direction": None}
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="pilot")
    (rule,) = [s for s in rep["stop_rules"] if s["rule"].startswith("pilot with 0 errors")]
    assert all(lab in rule["rule"] for lab in SC.ERRORS)
    assert f"({SC.ERRORS_TEXT})" in rule["rule"] and rule["detail"]["k"] >= 1 and not rule["fired"]
    assert f"Rates (k = {SC.ERRORS_TEXT};" in SC.markdown(rep)


def test_routes_and_reads(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    recs[K_MATCH] = {**recs[K_MATCH], "outcome": "UNDECIDED", "mix_point": None}      # narrowed branch
    recs[K_HE3] = {**recs[K_HE3], "outcome": "OS-UNDECIDED"}
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    rep = SC.score(root)
    assert unit(rep, K_MATCH)["label"] == "PENDING_READS" and unit(rep, K_MATCH)["narrowed"]
    (root / "reads.json").write_text(json.dumps({
        K_MATCH: {"label": "MISMATCH", "direction": "quantifier", "atom_a": "Q", "atom_b": "Q"},
        K_HE3: {"label": "OS-FALSE", "atom_a": "D", "atom_b": "D"},
        K_MM: {"atom_a": "H", "atom_b": "H", "replicated": True}}))
    rep = SC.score(root)
    w = rep["writer"]
    assert unit(rep, K_MATCH)["label"] == "MISMATCH" and unit(rep, K_MATCH)["narrowed"]
    assert unit(rep, K_HE3)["label"] == "OS-FALSE (read)"
    assert w["all"]["n"] == 4 and w["all"]["errors"]["k"] == 1            # neither read label is in n or k
    assert w["narrowed_branch"][0]["read_label"] == "MISMATCH"
    assert w["families"]["groups"]["H (replicated)"]["family"] is False   # one instance from one spec file


def test_scorer_refuses_to_write_inside_harness(tmp_path):
    assert SC.main(["--run", str(HERE / "controls-v3b")]) == 1
    with pytest.raises(SC.Refused):
        SC.write_outside_harness(HERE / "x.json", b"{}")
    # this tree reads the frozen arm S tree and never writes into it
    assert SC.main(["--run", str(CTRL)]) == 1
    for p in (FW / "runs" / "x" / "score.json", FW / "referee-prompt.md"):
        with pytest.raises(SC.Refused):
            SC.write_outside_harness(p, b"{}")
    assert RB.main(["--prompt"]) == 1                    # its default out is arm S's referee-prompt.md: refused


# ---------------------------------------------------------------- the referee brief (--prompt)

def test_prompt_diff_is_section_10s():
    text = PREREG.read_text()
    block = text.split("  ```diff\n", 1)[1].split("  ```\n", 1)[0]
    assert "\n".join(x[2:] for x in block.splitlines()) + "\n" == RB.DIFF


def test_prompt_is_deterministic_and_committed():
    a, b = RB.referee_prompt(), RB.referee_prompt()
    assert a == b == RB.PROMPT_OUT.read_bytes()


def test_prompt_changes_only_the_three_ranges_and_keeps_the_match_rule():
    old = RB.PROMPT_IN.read_text().split("\n")
    new = RB.referee_prompt().decode().split("\n")
    ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
    # 0-based: one line inserted after line 7 (revision 9, A'': common/functions.md), lines 12-13 and 21-22
    assert [(i1, i2) for _, i1, i2, _, _ in ops] == [(7, 7), (11, 13), (20, 22)]
    assert ops[0][0] == "insert" and ops[0][4] - ops[0][3] == 1
    para = RB.match_rule_paragraph(RB.referee_prompt().decode())
    assert para == RB.match_rule_paragraph(RB.PROMPT_IN.read_text())
    assert sha(" ".join(para.split("\n"))[len(RB.MATCH_RULE_HEAD):].encode()) == RB.MATCH_RULE_SHA256


def test_prompt_refuses_a_changed_input():
    text = RB.PROMPT_IN.read_text().replace("For each of the 29 units", "For each of the 30 units")
    with pytest.raises(SC.Refused):
        RB.apply_diff(text)
    with pytest.raises(SC.Refused):
        RB.check_match_rule(RB.match_rule_paragraph(RB.PROMPT_IN.read_text()).replace("iff", "if"))


# ---------------------------------------------------------------- the bundles

@pytest.fixture()
def bundled(staged, tmp_path):
    stage, man = staged
    stm, recs = fabricated(man)
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    cmds = RB.write_bundles(root, {"r1": stage}, tmp_path / "out")
    return root, tmp_path / "out", cmds, man


def staged_bytes(out: Path) -> dict:
    return {str(p.relative_to(out)): p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file()}


def test_bundles_map_round_trips(bundled):
    root, out, cmds, man = bundled
    mp = SC.load_map(root / "bundle-map.json")
    files = [f for b in mp["bundles"].values() for f in b["files"].values()]
    ids = id_of(man)
    bundled_ids = {ids[k] for k in (DUP[0], K_BO, K_MM, K_MATCH, K_HE3)}
    assert sorted(f["writer_id"] for f in files) == sorted(bundled_ids)             # each once
    (dup,) = [f for f in files if f["writer_id"] == ids[DUP[0]]]
    assert dup["unit_keys"] == DUP
    left = json.loads((root / "bundles.json").read_text())["not_bundled"]
    assert sorted(x["unit_key"] for x in left) == sorted([K_HE, K_OS2, K_MISS, K_EMPTY])
    for bid, b in mp["bundles"].items():
        assert re.fullmatch(r"r\d{6}", bid) and all(re.fullmatch(r"s\d{6}", f) for f in b["files"])
        for x in [bid, *b["files"]]:
            assert not RB.STAGE10.BUNDLE_ID.search(x.encode()) and not RB.stage_run.BUNDLE_ID.search(x.encode())
        lean = sorted(p.stem for p in (out / bid / "bundles" / "x" / "statements").glob("*.lean"))
        specs = sorted(p.stem for p in (out / bid / "common" / "specs").glob("*.json"))
        assert lean == specs == sorted(b["files"])
        assert sha((root / "briefs" / f"{bid}.md").read_bytes()) == b["brief_sha256"]
    # per bundle: a header, then per rater its command, save path and copy-in step (OPEN 34)
    assert len(cmds) == 7 * len(mp["bundles"]) and "--codex-model gpt-6.3-astra" in cmds[1]


def test_spawn_commands_give_save_path_and_copy_in(bundled):
    """OPEN 34: every printed spawn command is followed by its save path and its copy-in step; a run folder outside
    the repository (here, tmp) gets no --save-as."""
    root, out, cmds, _ = bundled
    mp = SC.load_map(root / "bundle-map.json")
    for i, bid in enumerate(sorted(mp["bundles"])):
        block = cmds[7 * i: 7 * i + 7]
        assert block[0].startswith(f"# bundle {bid}:")
        for j, rater in enumerate(SC.RATERS):
            cmd, save, copy = block[1 + 3 * j: 4 + 3 * j]
            assert cmd.startswith("office spawn --clean") and "--save-as" not in cmd
            assert save.startswith("#   save path: (none")
            dest = root / "referees" / bid / rater
            assert copy.startswith("#   copy-in") and f"{dest}/review.json" in copy and \
                f"{dest}/review.clean.json" in copy and f"git add -f {dest}" in copy


def test_spawn_commands_save_as_inside_repo(tmp_path):
    """OPEN 34: a run folder in the repository gets --save-as <run>/referees/<bid>/<rater>/review.json (repository
    path), and (v4) the copy-in's source is the office's state/clean/<id>/, never the clean worker's worktree.
    Nothing is written."""
    run = RB.ROOT / "research" / "next-paper" / "seeded-referee" / "runs" / "x"
    lines = RB.spawn_commands(tmp_path / "o", "r000001", run / "briefs" / "r000001.md", run)
    assert len(lines) == 6
    for j, rater in enumerate(SC.RATERS):
        cmd, save, copy = lines[3 * j: 3 * j + 3]
        sp = f"research/next-paper/seeded-referee/runs/x/referees/r000001/{rater}/review.json"
        assert cmd.endswith(f"--save-as {sp}") and RB.RATER_FLAGS[rater] in cmd
        assert save == f"#   save path: {sp}"
        assert "copy state/clean/<id>/review.json (<id> = the clean worker's id) and the public form of " \
            "state/clean/<id>/manifest.json" in copy and "git add -f" in copy
        assert "clean worker's worktree" not in copy and ".clean.json from" not in copy
    assert "--codex" in lines[0] and "--codex" not in lines[3]
    assert not run.exists()


def test_scoring_md_copy_in_source_is_state_clean():
    """(v4) SCORING.md's referee copy-in takes every file from the office's state/clean/<id>/ (the worktree route is
    dropped), with pilot 2's step E as the worked example: each source path, destination and sha256 as committed."""
    text = (HERE / "SCORING.md").read_text()
    sec = text.split("## Referee copy-in (OPEN 34)", 1)[1].split("\n## ", 1)[0]
    assert "That folder is the one\n   source of the copy-in" in sec and "copy in, from `state/clean/<id>/`" in sec
    assert "from the save path in the clean worker's worktree" not in sec and "If the\n     worktree copy" not in sec
    pilot2 = FW / "runs" / "pilot2"
    rows = re.findall(r"\| `state/clean/(w\d+)/([a-z.]+)`[^|]*\| `(referees/r453239/(codex|claude)/[a-z.]+)` \| "
                      r"`([0-9a-f]{64})`", sec)
    assert len(rows) == 6
    assert {(w, r) for w, _, _, r, _ in rows} == {("w1463", "codex"), ("w1464", "claude")}
    for _, src, dest, _, digest in rows:
        assert sha((pilot2 / dest).read_bytes()) == digest
        assert {"review.json": "review.json", "manifest.json": "review.clean.json",
                "audit.txt": "review.audit.txt"}[src] == dest.rsplit("/", 1)[1]
        if dest.endswith("review.clean.json"):
            m = json.loads((pilot2 / dest).read_text())
            assert m["output_sha256"] == sha((pilot2 / dest.replace(".clean.json", ".json")).read_bytes())


def test_popmap_is_v3c_and_byte_identical_to_v3b():
    """(v4) The comparator's population map: controls-v3c's, byte-identical to v3b's (the one arm S scored with)."""
    assert SC.POPMAP == FW / "harness" / "controls-v3c" / "population_map.json"
    assert sha(SC.POPMAP.read_bytes()) == SC.POPMAP_SHA256 == \
        "c40cd830d0aa0d2fc3da5bcfa46c3116998720a99167d3ca5d85041c196fd421"
    assert SC.POPMAP.read_bytes() == (FW / "harness" / "controls-v3b" / "population_map.json").read_bytes()


def test_controls_write_v4_and_compare_against_v3c():
    """(v4) This tree's control outputs go to its own controls-v4/; COMPARE.md's previous runs are arm S's v3c."""
    import c3
    import c4
    import controls
    assert controls.CTRL == c3.CTRL == c4.CTRL == HERE / "controls-v4"
    assert controls.PREV == FW / "harness" / "controls-v3c" and (controls.PREV / "c3_equiv.json").is_file()
    assert controls.PREV_NAME == {}
    c4_names = set(json.loads((controls.PREV / "c4_equiv.json").read_text())["units"])
    assert c4_names and not any(" rank 1" in k for k in c4_names)


@pytest.mark.parametrize("rec,src", [
    ({"outcome": "MISMATCH", "direction": "polarity"}, "(a)+(b)"),
    ({"outcome": "MISMATCH", "direction": "terms differ"}, "(b)"),
    ({"outcome": "MISMATCH", "direction": "quantifier"}, "(b)"),
    ({"outcome": "MISMATCH", "direction": "weaker"}, "(b)"),
    ({"outcome": "MATCH"}, "(a)"),
    ({"outcome": "OS-FALSE", "direction": "stronger"}, "(a)+(b)"),
])
def test_source_of_polarity(rec, src):
    """(v4, OPEN 36) A polarity MISMATCH rests on a witness point (pol_dom) and an EQ-battery obligation (pol_eq):
    (a)+(b), no longer (a) alone; the other labels keep their source."""
    assert SC.source_of(rec) == src


def test_bundles_under_size_and_free_of_labels_and_secrets(bundled):
    root, out, _, _ = bundled
    refs = json.loads(SC.REFS.read_text())["references"]
    mp = json.loads((root / "bundle-map.json").read_text())
    for bid in mp["bundles"]:
        data = staged_bytes(out / bid)
        brief = (root / "briefs" / f"{bid}.md").read_bytes()
        assert sum(map(len, data.values())) + len(brief) <= RB.SIZE_LIMIT
        text = "\n".join(d.decode() for d in data.values()) + brief.decode()
        for t in RB.LABEL_TOKENS + ["VERIFIED", "REFUTED", "w01", "r1/"]:
            assert t not in text
        for rel, d in data.items():
            if rel.startswith("bundles/"):
                # every store or reference text in a statement file is the writer's own statement (C1's texts)
                stmt = d.decode().split(" : Prop :=\n  ", 1)[1].split("\n", 1)[0]
                masked = d.decode()
                for s in RB.writer_spans(stmt):
                    masked = masked.replace(s, "\0")
                assert not any(r["statement"] in masked for r in refs.values())
            else:
                assert not any(r["statement"] in d.decode() for r in refs.values())


def test_bundles_are_deterministic(staged, bundled, tmp_path):
    root, out, _, _ = bundled
    stage, _ = staged
    before = {p: (root / p).read_bytes() for p in ("bundle-map.json", "bundles.json")}
    RB.write_bundles(root, {"r1": stage}, tmp_path / "out2")
    assert {p: (root / p).read_bytes() for p in before} == before
    assert staged_bytes(out) == staged_bytes(tmp_path / "out2")


def test_bundles_cut_in_shuffled_order(staged, tmp_path, monkeypatch):
    stage, man = staged
    stm, recs = fabricated(man)
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    one = RB.build(root, {"r1": stage})["bundles"][0]["bytes"]
    monkeypatch.setattr(RB, "SIZE_LIMIT", one - 1)
    res = RB.build(root, {"r1": stage})
    assert len(res["bundles"]) >= 2 and all(b["bytes"] <= RB.SIZE_LIMIT for b in res["bundles"])
    seq = [RB.order_key(u["run"], u["id"]) for b in res["bundles"] for u in b["members"]]
    assert seq == sorted(seq) and len(seq) == 5
    monkeypatch.setattr(RB, "SIZE_LIMIT", 30_000)                       # below common/ and the brief alone
    with pytest.raises(SC.Refused, match="alone exceeds"):
        RB.build(root, {"r1": stage})


def test_seeded_briefs_by_default_arm_s_by_parameter(bundled, staged, tmp_path):
    """The bundle briefs are made from the seeded-referee brief (sha256 as its PREREG section 11), byte for byte
    except the count and the table; arm S's brief only with arm_s=True."""
    root, _, _, _ = bundled
    seeded = (HERE.parent / "referee-prompt.md").read_bytes()
    assert sha(seeded) == RB.SEEDED_PROMPT_SHA256 == "6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516"
    assert RB.brief_prompt() == RB.seeded_prompt() == seeded
    site = seeded.decode().split("```\n\nEach issue's `site`", 1)[1].split("\n\n`verdict`", 1)[0]
    assert "List at most 3 issues per unit." in site
    mp = json.loads((root / "bundle-map.json").read_text())
    for bid, b in mp["bundles"].items():
        brief = (root / "briefs" / f"{bid}.md").read_bytes()
        n = len(b["files"])
        fill = sorted((fid, line.strip("| ").split(" | ")[2]) for fid in b["files"]
                      for line in brief.decode().splitlines() if line.startswith(f"| {fid} |"))
        assert brief == RB.bundle_brief(seeded.decode(), fill) and len(fill) == n
        assert ("Each issue's `site`" + site).encode() in brief and b'"site": {"slot"' in brief
        rest = [x for x in seeded.decode().splitlines() if "{N}" not in x and "29 units" not in x
                and not re.match(r"\| u\d\d \| common/specs/u\d\d\.json \|", x)]      # the count and the table
        lines = brief.decode().splitlines()
        assert all(x in lines for x in rest)
    assert json.loads((root / "bundles.json").read_text())["referee_prompt_sha256"] == RB.SEEDED_PROMPT_SHA256
    stage, man = staged
    stm, recs = fabricated(man)
    arm_s = RB.build(write_run(tmp_path / "run_s", "r1", man, stm, recs), {"r1": stage}, arm_s=True)
    assert all(b'"site"' not in b["brief"] and b"For each of the" in b["brief"] for b in arm_s["bundles"])
    assert sha(RB.brief_prompt(arm_s=True)) == sha(RB.PROMPT_OUT.read_bytes())


def test_seeded_brief_refused_on_another_sha(monkeypatch, tmp_path):
    p = tmp_path / "referee-prompt.md"
    p.write_bytes((HERE.parent / "referee-prompt.md").read_bytes() + b"\n")
    monkeypatch.setattr(RB, "SEEDED_PROMPT", p)
    with pytest.raises(SC.Refused, match="PREREG section 11"):
        RB.brief_prompt()


def test_scan_catches_leaks(bundled):
    root, out, _, _ = bundled
    bid = next(iter(json.loads((root / "bundle-map.json").read_text())["bundles"]))
    files = staged_bytes(out / bid)
    brief = (root / "briefs" / f"{bid}.md").read_bytes()
    ref = next(iter(json.loads(SC.REFS.read_text())["references"].values()))["statement"]
    spec = next(r for r in files if r.startswith("common/specs/"))
    for plant, what in ((ref, "store or reference"), ("MISMATCH", "label"), (" w03 ", "writer id"),
                        ("0 < lam", "forbidden"), ("decoy", "forbidden"), (" b10p ", "bundle id")):
        bad = dict(files)
        bad[spec] = files[spec] + plant.encode()
        hits = RB.scan_bundle(bad, brief, {}, [ref], ["r1"], [], set())
        assert any(what in h for h in hits), (plant, hits)
    # the writer's own text may hold "0 < lam" and a store text: exempt only inside its statement file's spans
    stmts = {r: files[r].decode().split(" : Prop :=\n  ", 1)[1].split("\n", 1)[0] for r in files
             if r.endswith(".lean")}
    assert any("0 < lam" in s for s in stmts.values())
    spans = {r: RB.writer_spans(s) for r, s in stmts.items()}
    assert RB.scan_bundle(files, brief, spans, sorted(stmts.values()), ["r1"], [], set()) == []
    assert RB.scan_bundle(files, brief, {}, sorted(stmts.values()), ["r1"], [], set()) != []


def test_builder_refuses_out_inside_repo(staged, tmp_path):
    stage, man = staged
    stm, recs = fabricated(man)
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    with pytest.raises(SC.Refused):
        RB.write_bundles(root, {"r1": stage}, HERE.parent / "runs-tmp")
    with pytest.raises(SC.Refused):
        RB.write_bundles(HERE / "controls-v3b", {"r1": stage}, tmp_path / "o")


# ---------------------------------------------------------------- common/functions.md in the bundles (rev 9, A'')

def test_rev9_stage_bundles_hold_functions_md(bundled):
    """A revision 9 stage holds common/functions.md; every bundle built from it holds the same bytes, the stager's
    plan (stage_writer.functions_md, sha256 e5af8885...), and the manifest records it."""
    import stage_writer as SW
    root, out, _, _ = bundled
    assert sha(SW.functions_md()) == "e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58"
    man = json.loads((root / "bundles.json").read_text())
    assert man["functions_md"]["present"] is True and man["functions_md"]["sha256"] == sha(SW.functions_md())
    for b in man["bundles"]:
        assert b["functions_md"] is True and b["staged_sha256"][RB.FUNCTIONS] == sha(SW.functions_md())
        assert (out / b["id"] / RB.FUNCTIONS).read_bytes() == SW.functions_md()


def copy_stage(stage: Path, dst: Path) -> Path:
    shutil.copytree(stage, dst)
    return dst


def test_stage_with_another_functions_md_is_refused(staged, tmp_path):
    stage, man = staged
    bad = copy_stage(stage, tmp_path / "stage" / "s1")
    p = bad / RB.FUNCTIONS
    p.write_bytes(p.read_bytes().replace(b"minmod", b"minmod2", 1))
    stm, recs = fabricated(man)
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    problems = RB.check_stage(SC.WriterRun(root / "writer" / "r1"), bad)
    assert problems == [f"{bad}: {RB.FUNCTIONS} is not the stager's (stage_writer.functions_md)"]
    with pytest.raises(SC.Refused, match="functions.md is not the stager's"):
        RB.build(root, {"r1": bad})


def test_pre_rev9_stage_gives_bundles_without_functions_md(staged, tmp_path):
    """A stage without common/functions.md (before revision 9, e.g. pilot 1): no file in any bundle, the build
    succeeds, and the rest of each bundle is byte-identical to the revision 9 build."""
    stage, man = staged
    old = copy_stage(stage, tmp_path / "stage" / "s1")
    (old / RB.FUNCTIONS).unlink()
    stm, recs = fabricated(man)
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    assert RB.check_stage(SC.WriterRun(root / "writer" / "r1"), old) == []
    RB.write_bundles(root, {"r1": old}, tmp_path / "out")
    bm = json.loads((root / "bundles.json").read_text())
    assert bm["functions_md"]["present"] is False and bm["functions_md"]["sha256"] is None
    root9 = write_run(tmp_path / "run9", "r1", man, stm, recs)
    RB.write_bundles(root9, {"r1": stage}, tmp_path / "out9")
    for b in bm["bundles"]:
        assert b["functions_md"] is False and RB.FUNCTIONS not in b["staged_sha256"]
        assert not (tmp_path / "out" / b["id"] / RB.FUNCTIONS).exists()
        with9 = staged_bytes(tmp_path / "out9" / b["id"])
        assert staged_bytes(tmp_path / "out" / b["id"]) == {k: v for k, v in with9.items() if k != RB.FUNCTIONS}


def test_scan_covers_functions_md(bundled):
    root, out, _, _ = bundled
    bid = next(iter(json.loads((root / "bundle-map.json").read_text())["bundles"]))
    files = staged_bytes(out / bid)
    brief = (root / "briefs" / f"{bid}.md").read_bytes()
    ref = next(iter(json.loads(SC.REFS.read_text())["references"].values()))["statement"]
    assert RB.FUNCTIONS in files
    for plant, what in ((ref, "store or reference"), ("MISMATCH", "label"), (" w03 ", "writer id"),
                        ("0 < lam", "forbidden")):
        bad = dict(files)
        bad[RB.FUNCTIONS] = files[RB.FUNCTIONS] + plant.encode()
        hits = RB.scan_bundle(bad, brief, {}, [ref], ["r1"], [], set())
        assert any(h.startswith(f"{RB.FUNCTIONS}: ") and what in h for h in hits), (plant, hits)


def test_referee_brief_names_functions_md_once():
    text = RB.referee_prompt().decode()
    (line,) = [x for x in text.split("\n") if "functions.md" in x]
    assert line == ("`/work/common/functions.md` gives the functions a spec may use, `abs`, `min` / `max` and "
                    "`minmod`, as the spec format defines them.")


# ---------------------------------------------------------------- referee scoring

def review(tags_verdicts: dict) -> str:
    return json.dumps({"units": [{"tag": t, "verdict": v} for t, v in tags_verdicts.items()], "overall_notes": []})


def put_review(root: Path, bid: str, rater: str, verdicts: dict, brief_sha: str, model: str | None = None,
               names=("review.clean.json",), sub: str | None = None):
    d = root / "referees" / bid / (sub or rater)
    d.mkdir(parents=True)
    (d / "review.json").write_text(review(verdicts))
    want = SC.RATER_SETTINGS[rater]
    for name in names:
        (d / name).write_text(json.dumps({**want, "model": model or want["model"], "brief_sha256": brief_sha}))
    return d


def _one_bundle(bundled):
    root, _, _, man = bundled
    (bid, b), = json.loads((root / "bundle-map.json").read_text())["bundles"].items()
    fid = {f["writer_id"]: x for x, f in b["files"].items()}
    ids = id_of(man)
    return root, bid, b, {k: fid[ids[k]] for k in (K_MM, K_MATCH, K_BO, DUP[0], K_HE3)}


def test_scorer_reads_either_manifest_name(bundled):
    """OPEN 34: review.clean.json (copy-in) or review.json.clean.json (the clean room's save-as name); with none the
    run is FAILED (no clean-room manifest), as before."""
    root, bid, b, f = _one_bundle(bundled)
    v = {f[K_MM]: "mismatch", f[K_MATCH]: "match"}
    put_review(root, bid, "codex", v, b["brief_sha256"], names=("review.json.clean.json",))
    put_review(root, bid, "claude", v, b["brief_sha256"])
    rep = SC.score(root)
    assert [x["failed"] for x in rep["referee_runs"]] == [[], []]
    assert [x["manifest"]["engine"] for x in rep["referee_runs"]] == ["codex", "claude"]
    assert rep["referee"]["codex"]["reviewed"] == rep["referee"]["claude"]["reviewed"] > 0
    assert SC.review_manifest(root / "referees" / bid / "codex")[0]["model"] == "gpt-6.3-astra"
    (root / "referees" / bid / "codex" / "review.json.clean.json").unlink()
    rep = SC.score(root)
    assert rep["referee_runs"][0]["failed"] == ["no clean-room manifest"]
    # both names with the same bytes: the first, no error
    d = root / "referees" / bid / "claude"
    (d / "review.json.clean.json").write_bytes((d / "review.clean.json").read_bytes())
    assert SC.review_manifest(d) == (json.loads((d / "review.clean.json").read_text()), None)


def test_conflicting_manifests_give_harness_error(bundled, tmp_path, capsys):
    """OPEN 34: both manifest names present with different bytes -> HARNESS_ERROR for that run; its verdicts are not
    used, nor a valid rerun's (no silent choice); the report and the printout say HARNESS_ERROR."""
    root, bid, b, f = _one_bundle(bundled)
    v = {f[K_MM]: "mismatch", f[K_MATCH]: "match"}
    d = put_review(root, bid, "codex", v, b["brief_sha256"], names=("review.clean.json", "review.json.clean.json"))
    (d / "review.json.clean.json").write_text(json.dumps({**SC.RATER_SETTINGS["codex"], "brief_sha256": "0" * 64}))
    put_review(root, bid, "codex", v, b["brief_sha256"], sub="codex-rerun")
    put_review(root, bid, "claude", v, b["brief_sha256"])
    man, err = SC.review_manifest(d)
    assert man is None and err.startswith("HARNESS_ERROR: review.clean.json") and "review.json.clean.json" in err
    rep = SC.score(root)
    runs = {(x["rater"], x["dir"]): x for x in rep["referee_runs"]}
    assert runs[("codex", "codex")]["harness_error"] and runs[("codex", "codex")]["failed"] == [err]
    assert ("codex", "codex-rerun") not in runs
    assert runs[("codex", None)]["failed"] == ["no valid run (HARNESS_ERROR)"]
    assert runs[("claude", "claude")]["failed"] == []
    assert rep["referee"]["codex"]["reviewed"] == 0 and rep["referee"]["claude"]["reviewed"] > 0
    assert "HARNESS_ERROR: review.clean.json" in SC.markdown(rep)
    capsys.readouterr()
    assert SC.main(["--run", str(root), "--json", str(tmp_path / "s.json"), "--md", str(tmp_path / "s.md")]) == 0
    assert f"REFEREE RUN HARNESS_ERROR: codex on {bid} (codex): HARNESS_ERROR" in capsys.readouterr().out


def test_review_pair_scores_by_hand(bundled):
    root, _, _, man = bundled
    mp = json.loads((root / "bundle-map.json").read_text())
    (bid, b), = mp["bundles"].items()
    fid = {f["writer_id"]: x for x, f in b["files"].items()}
    ids = id_of(man)
    f = lambda k: fid[ids[k]]  # noqa: E731
    put_review(root, bid, "codex", {f(K_MM): "mismatch", f(K_MATCH): "mismatch", f(K_BO): "match",
                                    f(DUP[0]): "unclear", f(K_HE3): "match"}, b["brief_sha256"])
    put_review(root, bid, "claude", {f(K_MM): "mismatch", f(K_MATCH): "match", f(K_BO): "mismatch",
                                     f(K_HE3): "match"}, b["brief_sha256"])
    rep = SC.score(root)
    r = rep["referee"]
    cx, cl = r["codex"], r["claude"]
    md = SC.markdown(rep).split("### claude")[0]
    assert "- excluding unclear+missing (sensitivity): 1/3 = 0.3333" in md          # false alarms 1/5, 2 unclear
    # catches, false alarms, OS-PROVED, LC-PROVED (revision 9), and one per catch breakdown
    assert md.count("excluding unclear+missing (sensitivity)") == 4 + sum(
        len(cx["catches"][p]) for p in ("by_stratum", "by_direction", "by_family"))
    assert (cx["catches"]["all"]["mismatch"], cx["catches"]["all"]["n"]) == (1, 1)
    fa = cx["false_alarms"]
    assert (fa["faithful"]["mismatch"], fa["faithful"]["n"], fa["faithful"]["unclear"]) == (1, 5, 2)
    assert (fa["MATCH"]["mismatch"], fa["OS-PROVED"]["mismatch"], fa["OS-PROVED"]["n"]) == (1, 0, 2)
    fa = cl["false_alarms"]
    assert (fa["faithful"]["mismatch"], fa["BINDER-ORDER"]["mismatch"], fa["faithful"]["missing"]) == (1, 1, 2)
    assert (cl["catches"]["all"]["mismatch"], cl["catches"]["all"]["n"]) == (1, 1)
    a = r["agreement"]
    assert a["n"] == 4 and a["raw"]["exact"] == "1/2" and a["kappa"]["exact"] == "0"


def _scored_pair(bundled):
    root, bid, b, f = _one_bundle(bundled)
    put_review(root, bid, "codex", {f[K_MM]: "mismatch", f[K_MATCH]: "mismatch", f[K_BO]: "match",
                                    f[DUP[0]]: "unclear", f[K_HE3]: "match"}, b["brief_sha256"])
    put_review(root, bid, "claude", {f[K_MM]: "mismatch", f[K_MATCH]: "match", f[K_BO]: "mismatch",
                                     f[K_HE3]: "match"}, b["brief_sha256"])
    return SC.score(root)


def test_false_alarm_header_names_exactly_the_counted_labels(bundled):
    """OPEN 35 (i): the score.md false-alarm header lists exactly the labels whose units the count takes (found
    label by label from referee_side, not from FAITHFUL), and its breakdown gives each of them."""
    labels = sorted(set(SC.SCORED) | set(SC.REFEREE_UNSCORED) | {"PENDING_READS", "MISSING", "HARNESS_ERROR"})
    counted = []
    for lab in labels:
        u = {"run": "r1", "id": "w01", "key": "k", "label": lab, "narrowed": False, "stratum": "positivity",
             "cluster": "c1"}
        r = SC.referee_side([u], {"bundles": {}}, {"codex": {("r1", "w01"): {"verdict": "mismatch"}}, "claude": {}})
        if r["codex"]["false_alarms"]["faithful"]["n"]:
            counted.append(lab)
    assert "LC-PROVED" in counted
    rep = _scored_pair(bundled)
    md = SC.markdown(rep)
    for rater in SC.RATERS:
        sec = md.split(f"### {rater}")[1].split("\n### ")[0]
        (line,) = [x for x in sec.split("\n") if x.startswith("False alarms (mismatch on ")]
        head = re.match(r"False alarms \(mismatch on (.*?)\): ", line).group(1)
        assert sorted(head.split(" / ")) == sorted(counted)
        fa = rep["referee"][rater]["false_alarms"]
        for lab in counted:
            assert f"{lab} {fa[lab]['mismatch']}/{fa[lab]['n']}" in line
        assert sum(fa[lab]["n"] for lab in counted) == fa["faithful"]["n"]


def test_agreement_line_labels_each_grain(bundled):
    """OPEN 35 (ii): the agreement line's per-unit rate is labelled per unit and its per-cluster rate per cluster;
    no "per cluster" label before the per-unit number."""
    rep = _scored_pair(bundled)
    a = rep["referee"]["agreement"]
    (line,) = [x for x in SC.markdown(rep).split("\n") if x.startswith("Agreement (")]
    pu, pc = a["per_cluster"]["per_unit"], a["per_cluster"]["per_cluster"]
    m = re.search(r"; agreement (\d+)/(\d+) = (\S+) \(exact 95% \[[^\]]*\], per unit\); per cluster (\S+) over "
                  r"m = (\d+) ", line)
    assert m, line
    assert (int(m.group(1)), int(m.group(2))) == (a["per_cluster"]["k"], a["n"])
    assert m.group(3) == SC.fmt(pu["rate"]["value"]) == SC.fmt(a["raw"]["value"])
    assert (m.group(4), int(m.group(5))) == (SC.fmt(pc["rate"]["value"]), pc["m"])
    assert line[:m.start()].count("per cluster") == 0 and line.count("per unit") == 1


def test_referee_sensitivity_rows_by_hand():
    # 10 targets: 6 caught, 2 unclear, 1 missing, 1 not flagged (the unclear and missing ones alone in one stratum);
    # 8 faithful: 6 MATCH (1 false alarm), 2 OS-PROVED (1 unclear, 1 match)
    verdicts = ["mismatch"] * 6 + ["match"] + ["unclear", "unclear", None]
    units, vs = [], {}
    for i, x in enumerate(verdicts):
        units.append({"run": "r1", "id": f"t{i}", "key": f"t{i}", "label": "MISMATCH", "narrowed": False,
                      "stratum": "refutation" if i >= 7 else "positivity", "cluster": f"c{i}"})
        vs[("r1", f"t{i}")] = {"verdict": x}
    for i, (lab, x) in enumerate([("MATCH", "mismatch")] + [("MATCH", "match")] * 5 +
                                 [("OS-PROVED", "unclear"), ("OS-PROVED", "match")]):
        units.append({"run": "r1", "id": f"f{i}", "key": f"f{i}", "label": lab, "narrowed": False,
                      "stratum": "positivity", "cluster": f"d{i}"})
        vs[("r1", f"f{i}")] = {"verdict": x}
    r = SC.referee_side(units, {"bundles": {}}, {"codex": vs, "claude": {}})["codex"]
    S = "sensitivity_excl_unclear_missing"

    def ex(x):
        return Fraction(x["per_unit"]["rate"]["exact"])
    ca, fa, op = r["catches"]["all"], r["false_alarms"]["faithful"], r["false_alarms"]["OS-PROVED"]
    assert (ca["unclear"], ca["missing"], ex(ca["rate"]), ex(ca[S])) == (2, 1, Fraction(6, 10), Fraction(6, 7))
    assert (ca[S]["k"], ca[S]["n"], ca[S]["dropped_unclear_missing"]) == (6, 7, 3)
    assert ca[S]["per_unit"]["cp95"] == [SC.num(x) for x in SC.clopper_pearson(6, 7)]
    assert (fa["unclear"], ex(fa["rate"]), ex(fa[S]), fa[S]["n"]) == (1, Fraction(1, 8), Fraction(1, 7), 7)
    assert fa[S]["per_unit"]["cp95"] == [SC.num(x) for x in SC.clopper_pearson(1, 7)]
    assert (ex(op["rate"]), ex(op[S]), op[S]["n"]) == (0, 0, 1)
    pos, ref = r["catches"]["by_stratum"]["positivity"], r["catches"]["by_stratum"]["refutation"]
    assert ex(pos["rate"]) == ex(pos[S]) == Fraction(6, 7)                 # nothing to drop: the two agree
    assert ex(ref["rate"]) == 0 and ref[S]["n"] == 0 and "no_rate" in ref[S] and "per_unit" not in ref[S]
    assert "excluding unclear+missing (sensitivity): 6/7 = 0.8571" in SC._sens_md(ca)
    assert "S - unclear - missing = 0: no rate" in SC._sens_md(ref)
    assert r["catches"]["all"]["rate"] == SC.rate([u for u in units if u["label"] == "MISMATCH"],
                                                  lambda u: vs[("r1", u["id"])]["verdict"] == "mismatch")
    cl = SC.referee_side(units, {"bundles": {}}, {"codex": vs, "claude": {}})["claude"]
    assert "no_rate" in cl["catches"]["all"][S] and "no_rate" in cl["false_alarms"]["faithful"][S]


def test_rater_model_mismatch_fails_the_run(bundled):
    root, _, _, man = bundled
    mp = json.loads((root / "bundle-map.json").read_text())
    (bid, b), = mp["bundles"].items()
    tags = {x: "match" for x in b["files"]}
    put_review(root, bid, "codex", tags, b["brief_sha256"])
    put_review(root, bid, "claude", tags, b["brief_sha256"], model="some-other-model")
    rep = SC.score(root)
    assert rep["referee"]["claude"]["reviewed"] == 0 and rep["referee"]["codex"]["reviewed"] == 6
    assert any(s["fired"] for s in rep["stop_rules"] if "engine or model" in s["rule"])


# ---------------------------------------------------------------- revision 9: the LC split and the normalizer counters
# Synthetic records on the fabricated run (scored there: DUP x2 OS-PROVED, K_BO, K_MM MISMATCH, K_MATCH, K_HE3 MATCH;
# n = 6). The controls may never take some of these paths, so each is tested here.

def lc(recs: dict, key: str, outcome: str, **extra) -> None:
    recs[key] = {**recs[key], "outcome": outcome, "direction": None, "witnesses": [], **extra}


LC_OBS = {"lc_incA": True, "lc_incB": True, "lc_eq": True, "lc_cover": True}


def test_lc_proved_is_faithful_in_its_own_row(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    lc(recs, K_MATCH, "LC-PROVED", obligations={**LC_OBS, "os_prove": True, "incA": True, "eqA": True,
                                                "incB": False})
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="pilot")
    w = rep["writer"]
    assert unit(rep, K_MATCH)["label"] == "LC-PROVED" and unit(rep, K_MATCH)["source"] == "(a)"
    a = w["all"]
    assert (a["n"], a["LC-PROVED"], a["MATCH"], a["errors"]["k"]) == (6, 1, 1, 1)
    s = a["errors_without_lc"]                       # the sensitivity: LC rows taken out of n
    assert (s["n"], s["k"], s["removed"]) == (5, 1, 1)
    assert w["lam_convention"]["LC-PROVED"] == 1 and w["lam_convention"]["every_lc_false_lam_le_0"] is None
    md = SC.markdown(rep)
    assert "| LC-PROVED |" in md and "without the LC rows (sensitivity): 1/5" in md


@pytest.mark.parametrize("lams, every", [(["0", "-1/100"], True), (["-1/100", "1/2"], False)])
def test_lc_false_is_an_error_with_its_witness(staged, tmp_path, lams, every):
    _, man = staged
    stm, recs = fabricated(man)
    want = dict(zip((K_MATCH, K_HE3), lams))
    for key, lam in want.items():
        lc(recs, key, "LC-FALSE", lc_witness={"lam": lam}, obligations={**LC_OBS, "os_refute": True})
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="pilot")
    w = rep["writer"]
    a = w["all"]
    assert (a["n"], a["LC-FALSE"], a["errors"]["k"], a["mismatch"]["k"]) == (6, 2, 3, 1)
    assert (a["errors_without_lc"]["n"], a["errors_without_lc"]["k"]) == (4, 1)
    lcs = w["lam_convention"]
    assert {x["key"]: x["lam"] for x in lcs["lc_false_witnesses"]} == want
    assert lcs["every_lc_false_lam_le_0"] is every
    assert f"every LC-FALSE witness has lam <= 0: **{every}**" in SC.markdown(rep)
    assert unit(rep, K_MATCH)["lc_witness"] == {"lam": lams[0]}


def test_lc_undecided_is_routed_and_counted_in_stop_rule_d(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    for key in (K_MATCH, K_HE3, K_MM, K_BO):
        lc(recs, key, "LC-UNDECIDED", next="located reads")
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs), phase="pilot")
    w = rep["writer"]
    assert {unit(rep, k)["label"] for k in (K_MATCH, K_HE3, K_MM, K_BO)} == {"PENDING_READS"}
    assert unit(rep, K_MATCH)["route"] == "LC-UNDECIDED" and w["routes"]["LC-UNDECIDED"] == 4
    assert w["all"]["n"] == 2 and w["lam_convention"]["LC-UNDECIDED route"] == 4
    (d,) = [s for s in rep["stop_rules"] if s["rule"].startswith("more than half of the pilot's units get")]
    assert d["detail"].startswith("4 of 10") and d["fired"] is False
    lc(recs, DUP[0], "LC-UNDECIDED")                  # the group's two keys: 6 of 10 routed, (d) fires
    recs[DUP[1]] = dict(recs[DUP[0]])
    rep = SC.score(write_run(tmp_path / "run2", "r1", man, stm, recs), phase="pilot")
    (d,) = [s for s in rep["stop_rules"] if s["rule"].startswith("more than half of the pilot's units get")]
    assert d["detail"].startswith("6 of 10") and d["fired"] is True


def lc_undecided_run(staged, tmp_path, reads: dict) -> Path:
    """The fabricated run with K_MATCH and K_HE3 on the LC-UNDECIDED route and these reads."""
    _, man = staged
    stm, recs = fabricated(man)
    for key in (K_MATCH, K_HE3):
        lc(recs, key, "LC-UNDECIDED", next="located reads")
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    (root / "reads.json").write_text(json.dumps(reads))
    return root


@pytest.mark.parametrize("lab", ["MATCH", "MISMATCH", "OS-PROVED", "OS-FALSE"])
def test_lc_undecided_read_outside_the_lc_labels_is_refused(staged, tmp_path, lab):
    """(revision 9, A'') An LC-UNDECIDED unit is read only as LC-PROVED, LC-FALSE, AMBIGUOUS or OUR_BUG."""
    root = lc_undecided_run(staged, tmp_path, {K_MATCH: {"label": lab, "direction": "terms differ"}})
    with pytest.raises(SC.Refused, match="an LC-UNDECIDED unit is read as LC-PROVED or LC-FALSE"):
        SC.score(root, phase="pilot")


def test_lc_undecided_reads_are_unscored_and_still_routed(staged, tmp_path):
    """(revision 9, A'') LC-PROVED / LC-FALSE reads give `(read)` labels: not in n, k or the LC share, unscored for
    the referees, counted in lc_summary and, as routed units, in stop rule (d)."""
    root = lc_undecided_run(staged, tmp_path, {K_MATCH: {"label": "LC-PROVED"}, K_HE3: {"label": "LC-FALSE"}})
    rep = SC.score(root, phase="pilot")
    w = rep["writer"]
    assert unit(rep, K_MATCH)["label"] == "LC-PROVED (read)" and unit(rep, K_HE3)["label"] == "LC-FALSE (read)"
    assert unit(rep, K_MATCH)["route"] == "LC-UNDECIDED" and unit(rep, K_MATCH)["source"] == "(d)"
    for lab in ("LC-PROVED (read)", "LC-FALSE (read)"):
        assert lab not in SC.SCORED and lab not in SC.ERRORS and lab in SC.REFEREE_UNSCORED
    a = w["all"]
    assert (a["n"], a["errors"]["k"], a["LC-PROVED"], a["LC-FALSE"]) == (4, 1, 0, 0)   # K_MM's MISMATCH only
    assert a["lc_share"]["exact"] == "0" and a["errors_without_lc"]["removed"] == 0
    lcs = w["lam_convention"]
    assert (lcs["LC-PROVED (read)"], lcs["LC-FALSE (read)"], lcs["LC-UNDECIDED route"]) == (1, 1, 2)
    assert (lcs["LC-PROVED"], lcs["LC-FALSE"], lcs["lc_false_witnesses"]) == (0, 0, [])
    assert w["routes"]["LC-UNDECIDED"] == 2
    (d,) = [s for s in rep["stop_rules"] if s["rule"].startswith("more than half of the pilot's units get")]
    assert d["detail"].startswith("2 of 10")
    assert "LC-PROVED (read) 1, LC-FALSE (read) 1" in SC.markdown(rep)


@pytest.mark.parametrize("route, lab", [("OS-UNDECIDED", "LC-PROVED"), ("OS-UNDECIDED", "LC-FALSE"),
                                        ("STRUCTURE_DIFFERS", "LC-PROVED"), ("UNDECIDED", "LC-FALSE")])
def test_lc_read_labels_are_refused_on_other_routes(staged, tmp_path, route, lab):
    _, man = staged
    stm, recs = fabricated(man)
    recs[K_HE3] = {**recs[K_HE3], "outcome": route, "direction": None}
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    (root / "reads.json").write_text(json.dumps({K_HE3: {"label": lab}}))
    with pytest.raises(SC.Refused, match=f"(an {route} unit is read as|only for an LC-UNDECIDED unit)"):
        SC.score(root)


def test_overstrong_reads_off_the_os_route_unchanged(staged, tmp_path):
    """An OS-PROVED / OS-FALSE read on STRUCTURE_DIFFERS stays allowed, as before A''."""
    _, man = staged
    stm, recs = fabricated(man)
    recs[K_HE3] = {**recs[K_HE3], "outcome": "STRUCTURE_DIFFERS", "direction": None}
    root = write_run(tmp_path / "run", "r1", man, stm, recs)
    (root / "reads.json").write_text(json.dumps({K_HE3: {"label": "OS-PROVED"}}))
    assert unit(SC.score(root), K_HE3)["label"] == "OS-PROVED (read)"


def test_lc_share_over_third_boundary(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    for key in (K_MATCH, K_HE3):                      # 2 of 6 scored: exactly 1/3, not over
        lc(recs, key, "LC-PROVED")
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs))
    a = rep["writer"]["all"]
    assert (a["LC-PROVED"], a["n"]) == (2, 6) and a["lc_share"]["exact"] == "1/3"
    assert a["lc_share_over_third"] is False
    lc(recs, K_MM, "LC-PROVED")                       # 3 of 6: over
    rep = SC.score(write_run(tmp_path / "run2", "r1", man, stm, recs))
    a = rep["writer"]["all"]
    assert a["lc_share"]["exact"] == "1/2" and a["lc_share_over_third"] is True
    assert "lc_share_over_third: **True**" in SC.markdown(rep)


def test_lc_unit_with_os_prove_and_os_refute_is_harness_error(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    lc(recs, K_MATCH, "LC-PROVED", obligations={**LC_OBS, "os_prove": True, "os_refute": True})
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs))
    u = unit(rep, K_MATCH)
    assert u["label"] == "HARNESS_ERROR" and "os_prove and os_refute both proved" in u["harness_error"]
    assert rep["writer"]["all"]["LC-PROVED"] == 0


def test_normalizer_counters(staged, tmp_path):
    _, man = staged
    stm, recs = fabricated(man)
    recs[K_MATCH] = {**recs[K_MATCH], "outcome": "STRUCTURE_DIFFERS", "direction": None,
                     "normalized": {"N1": False, "N2": False, "certified": None, "fallback": False}}
    recs[K_HE3] = {**recs[K_HE3], "outcome": "STRUCTURE_DIFFERS", "direction": None,
                   "normalized": {"N1": True, "N2": False, "certified": False, "fallback": True}}
    recs[K_MM] = {**recs[K_MM], "normalized": {"N1": False, "N2": True, "certified": True, "fallback": False}}
    rep = SC.score(write_run(tmp_path / "run", "r1", man, stm, recs))
    nz = rep["writer"]["normalizer"]
    # escapes: no rewrite and STRUCTURE_DIFFERS (K_MATCH); uncertified: rewritten, not certified (K_HE3, which is
    # STRUCTURE_DIFFERS too but not an escape: a normalizer fired)
    assert (nz["escapes"], nz["escape_units"]) == (1, [K_MATCH])
    assert (nz["uncertified"], nz["uncertified_units"]) == (1, [K_HE3])
    assert (nz["applied"], nz["certified"], nz["N1"], nz["N2"]) == (2, 1, 1, 1)
    md = SC.markdown(rep)
    assert "escapes 1" in md and "uncertified 1" in md
