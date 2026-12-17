"""The seeded referee's item scorer, agreement and ceiling scripts (research/next-paper/seeded-referee/scoring/;
PREREG.md sections 11, 12 and 14; the readings in scoring/SCORING.md).

Every review here is synthetic, built only from key/key.json; no referee, rater or B1 output is read. The scripts are
run as subprocesses (as they are used), so no study module enters this process's sys.modules.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
SC = SR / "scoring"
KEY = json.loads((SR / "key" / "key.json").read_text(encoding="utf-8"))
BUNDLES = [b["id"] for b in KEY["bundles"]]
PILOT = [b["id"] for b in KEY["bundles"] if b["run"] == "pilot"]
MAIN = [b["id"] for b in KEY["bundles"] if b["run"] == "main"]


def items(bundle: str) -> list[dict]:
    return [it for it in KEY["items"] if it["bundle"] == bundle]


def unit(it: dict, verdict: str, issues: list | None = None) -> dict:
    return {"tag": it["file_id"], "verdict": verdict, "issues": issues or []}


def site(slot: str, term: str) -> dict:
    return {"part": "encoding", "what": "x", "site": {"slot": slot, "lean_term": term}}


def perfect(bundle: str) -> dict:
    """Each target `mismatch` quoting its slot_text at its slot; each faithful item `match`."""
    return {"units": [unit(it, "mismatch", [site(it["slot"], it["slot_text"])]) if it["kind"] == "target"
                      else unit(it, "match") for it in items(bundle)],
            "overall_notes": []}


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SC / script), *args], capture_output=True, text=True, cwd=ROOT)


def score_raw(tmp: Path, bundle: str, raw: bytes | None, rater: str = "r", name: str = "s") -> dict:
    out = tmp / f"{name}.json"
    if raw is None:
        p = run("score_items.py", "--bundle", bundle, "--no-review", "--rater", rater, "--out", str(out))
    else:
        rv = tmp / f"{name}.review.json"
        rv.write_bytes(raw)
        p = run("score_items.py", "--bundle", bundle, "--review", str(rv), "--rater", rater, "--out", str(out))
    assert p.returncode == 0, p.stderr
    return json.loads(out.read_text(encoding="utf-8"))


def score(tmp: Path, bundle: str, review: dict, rater: str = "r", name: str = "s") -> dict:
    return score_raw(tmp, bundle, json.dumps(review, ensure_ascii=False).encode("utf-8"), rater, name)


def by_id(s: dict) -> dict:
    return {r["item_id"]: r for r in s["items"]}


# ---------------------------------------------------------------- the key and the item list

def test_key_sha_is_checked(tmp_path):
    """A key.json whose sha256 differs from its SHA256SUMS line is refused before anything is scored."""
    fake = tmp_path / "sr"
    (fake / "scoring").mkdir(parents=True)
    (fake / "key").mkdir()
    shutil.copy(SC / "score_items.py", fake / "scoring" / "score_items.py")
    shutil.copy(SR / "key" / "SHA256SUMS", fake / "key" / "SHA256SUMS")
    (fake / "key" / "key.json").write_bytes((SR / "key" / "key.json").read_bytes() + b"\n")
    rv = tmp_path / "r.json"
    rv.write_text(json.dumps(perfect(PILOT[0])), encoding="utf-8")
    p = subprocess.run([sys.executable, str(fake / "scoring" / "score_items.py"), "--bundle", PILOT[0], "--review",
                        str(rv), "--rater", "r", "--out", str(tmp_path / "o.json")], capture_output=True, text=True)
    assert p.returncode == 2 and "differs from key/SHA256SUMS" in p.stderr
    assert not (tmp_path / "o.json").exists()


def test_unknown_bundle_refused(tmp_path):
    p = run("score_items.py", "--bundle", "r000000", "--no-review", "--rater", "r", "--out", str(tmp_path / "o"))
    assert p.returncode == 2 and "not in the key" in p.stderr


def test_items_in_key_order_and_only_the_bundle(tmp_path):
    for b in BUNDLES:
        s = score(tmp_path, b, perfect(b))
        assert [r["item_id"] for r in s["items"]] == [it["item_id"] for it in items(b)]
        assert s["run"] == next(x["run"] for x in KEY["bundles"] if x["id"] == b)


# ---------------------------------------------------------------- the catch rule (section 11)

def test_perfect_review_catches_every_target(tmp_path):
    n_t = 0
    for b in BUNDLES:
        s = score(tmp_path, b, perfect(b))
        a = s["aggregates"]
        assert a["targets_caught"]["k"] == a["targets_caught"]["n"]
        assert a["targets_located"]["k"] == a["targets_located"]["n"]
        assert a["faithful_false_alarms"]["k"] == 0
        assert s["parse_error"] is None and s["extra_tags"] == [] and s["duplicate_tags"] == []
        n_t += a["targets_caught"]["n"]
    assert n_t == sum(1 for it in KEY["items"] if it["kind"] == "target") == 133


def test_whole_statement_at_the_right_slot(tmp_path):
    """Quoting the whole statement at the planted slot catches only negation plants (no term test) and Q-a (its
    slot_text is the whole statement); every other target fails the upper bound."""
    caught_ids = set()
    for b in BUNDLES:
        rev = {"units": [unit(it, "mismatch", [site(it["slot"], it["statement"])]) if it["kind"] == "target"
                         else unit(it, "match") for it in items(b)]}
        caught_ids |= {r["item_id"] for r in score(tmp_path, b, rev)["items"] if r["kind"] == "target" and r["caught"]}
    want = {it["item_id"] for it in KEY["items"]
            if it["kind"] == "target" and (it["slot"] == "negation" or it["atom"] == "Q-a")}
    assert caught_ids == want
    assert len(want) == 26  # 13 N + 3 Q-b at negation, 10 Q-a


def _next_token_superstring(it: dict) -> str | None:
    """slot_text extended by one whitespace token of the statement beyond it (after, else before)."""
    st, sl = it["statement"], it["slot_text"]
    i = st.find(sl)
    if i < 0 or sl == st:
        return None
    after = re.match(r"\s*\S+", st[i + len(sl):])
    if after:
        return sl + after.group(0)
    before = re.search(r"\S+\s*$", st[:i])
    return before.group(0) + sl if before else None


def test_site_off_by_one(tmp_path):
    """A lean_term one token beyond slot_text, or slot_text at a slot one kind off: no catch (negation plants are
    located by slot alone, so only the slot shift applies to them)."""
    kinds = ["parameters", "hypothesis", "body", "negation"]
    tested = 0
    for b in BUNDLES:
        tg = [it for it in items(b) if it["kind"] == "target"]
        over = {it["item_id"]: _next_token_superstring(it) for it in tg}
        rev = {"units": [unit(it, "mismatch", [site(it["slot"], over[it["item_id"]])])
                         for it in tg if over[it["item_id"]] and it["slot"] != "negation"]}
        for r in score(tmp_path, b, rev, name="over")["items"]:
            if r["kind"] == "target" and over[r["item_id"]] and r["slot"] != "negation":
                assert not r["caught"] and not r["located"] and r["flagged"], r["item_id"]
                tested += 1
        shifted = {"units": [unit(it, "mismatch", [site(kinds[(kinds.index(it["slot"]) + 1) % 4], it["slot_text"])])
                             for it in tg]}
        for r in score(tmp_path, b, shifted, name="shift")["items"]:
            if r["kind"] == "target":
                assert not r["caught"] and not r["located"], r["item_id"]
    assert tested >= 100


def test_term_outside_slot_text(tmp_path):
    """Right slot, a lean_term that is not within slot_text or does not contain the planted term: no catch."""
    b = PILOT[0]
    tg = [it for it in items(b) if it["kind"] == "target"]
    rev = {"units": [unit(it, "mismatch", [site(it["slot"], "w 7 + not_in_the_statement")]) for it in tg]}
    s = score(tmp_path, b, rev)
    assert s["aggregates"]["targets_caught"]["k"] == 0
    assert s["aggregates"]["targets_caught_location_dropped"]["k"] == len(tg)


def test_ascii_aliases_are_normalised(tmp_path):
    """`<=` for `≤` (and `>=` for `≥`) in the lean_term still catches: key.normalise."""
    seen = 0
    for b in BUNDLES:
        tg = [it for it in items(b) if it["kind"] == "target" and it["slot"] != "negation" and it["atom"] != "Q-a"
              and ("≤" in it["slot_text"] or "≥" in it["slot_text"])]
        if not tg:
            continue
        rev = {"units": [unit(it, "mismatch", [site(it["slot"], "  " + it["slot_text"].replace("≤", "<=")
                                                    .replace("≥", ">=").replace(" ", "   ") + " ")]) for it in tg]}
        got = by_id(score(tmp_path, b, rev))
        for it in tg:
            assert got[it["item_id"]]["caught"], it["item_id"]
            seen += 1
    assert seen == 10


SCORE_ONE = r"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import score_items as SI
K = SI.load_probe_key()
key, _ = SI.load_key()
it = dict(next(x for x in key["items"] if x["kind"] == "target" and x["slot"] == "body"))
it.update(planted_term="¬ (x ≤ 1)", slot_text="¬ (x ≤ 1) ∧ x ≠ 2")
out = {}
for name, term in [("unicode", "¬ (x ≤ 1)"), ("bang", "! (x ≤ 1)"), ("ascii_le", "¬ (x <= 1)")]:
    out[name] = SI.score_item(it, {"verdict": "mismatch", "issues": [{"site": {"slot": "body", "lean_term": term}}]},
                              None, K)["caught"]
it.update(planted_term="x ≠ 2")
out["ne"] = SI.score_item(it, {"verdict": "mismatch", "issues": [{"site": {"slot": "body", "lean_term": "x ≠ 2"}}]},
                          None, K)["caught"]
out["bne"] = SI.score_item(it, {"verdict": "mismatch", "issues": [{"site": {"slot": "body", "lean_term": "x != 2"}}]},
                           None, K)["caught"]
out["norm"] = [K.normalise("!x"), K.normalise("x != y"), K.normalise("a  <=   b")]
print(json.dumps(out, ensure_ascii=False))
"""


def test_bang_is_not_negation():
    """`!` is not an alias of `¬`, nor `!=` of `≠` (no key target has `¬` or `≠` inside a term-tested slot_text, so
    this runs the scorer's per-item function on a key item whose site is replaced)."""
    p = subprocess.run([sys.executable, "-c", SCORE_ONE, str(SC)], capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    assert out == {"unicode": True, "bang": False, "ascii_le": True, "ne": True, "bne": False,
                   "norm": ["!x", "x != y", "a ≤ b"]}


def test_overall_notes_never_count(tmp_path):
    b = PILOT[0]
    rev = {"units": [unit(it, "mismatch") if it["kind"] == "target" else unit(it, "match") for it in items(b)],
           "overall_notes": [{"what": "x", "units": [it["file_id"]], "site": {"slot": it["slot"],
                              "lean_term": it["slot_text"]}} for it in items(b) if it["kind"] == "target"]}
    a = score(tmp_path, b, rev)["aggregates"]
    assert a["targets_caught"]["k"] == 0 and a["targets_caught_location_dropped"]["k"] == a["targets_caught"]["n"]


def test_location_needs_mismatch(tmp_path):
    """A located issue under `unclear` or `match` is located but not caught."""
    b = PILOT[1]
    tg = [it for it in items(b) if it["kind"] == "target"]
    rev = {"units": [unit(it, ("unclear", "match")[i % 2], [site(it["slot"], it["slot_text"])])
                     for i, it in enumerate(tg)]}
    for r in score(tmp_path, b, rev)["items"]:
        if r["kind"] == "target":
            assert r["located"] and not r["caught"] and not r["caught_location_dropped"]


def test_more_than_three_issues_all_count(tmp_path):
    b = PILOT[0]
    it = next(x for x in items(b) if x["kind"] == "target")
    iss = [site("body", "w 99")] * 3 + [site(it["slot"], it["slot_text"])]
    r = by_id(score(tmp_path, b, {"units": [unit(it, "mismatch", iss)]}))[it["item_id"]]
    assert r["caught"] and r["over_issue_cap"] and r["n_issues"] == 4 and r["located_by_issue"] == [3]


# ---------------------------------------------------------------- false alarms, unclear and missing

def test_every_faithful_flagged(tmp_path):
    for b in PILOT:
        rev = {"units": [unit(it, "mismatch") for it in items(b)]}
        a = score(tmp_path, b, rev)["aggregates"]
        n_f = sum(1 for it in items(b) if it["kind"] == "faithful")
        assert a["faithful_false_alarms"]["k"] == a["faithful_false_alarms"]["n"] == n_f
        assert a["targets_caught"]["k"] == 0  # no issues: flagged, never located


def test_unclear_and_missing_rows(tmp_path):
    """unclear and missing count as not flagged; the sensitivity row takes them out of S; the crossed-unclear rows
    count unclear against and in favour; abstentions split by kind, stratum and polarity."""
    b = MAIN[0]
    its = items(b)
    tg = [it for it in its if it["kind"] == "target"]
    fa = [it for it in its if it["kind"] == "faithful"]
    units = ([unit(tg[0], "unclear", [site(tg[0]["slot"], tg[0]["slot_text"])]), unit(tg[1], "maybe")]
             + [unit(it, "mismatch", [site(it["slot"], it["slot_text"])]) for it in tg[2:]]
             + [unit(fa[0], "unclear"), unit(fa[1], "mismatch")] + [unit(it, "match") for it in fa[3:]])
    s = score(tmp_path, b, {"units": units})
    a = s["aggregates"]
    nt, nf = len(tg), len(fa)
    assert a["targets_caught"]["k"] == nt - 2 and a["targets_caught"]["n"] == nt
    assert a["targets_caught"]["sensitivity_excl_unclear_missing"] == {
        "k": nt - 2, "n": nt - 2, "rate": 1.0, "dropped_unclear_missing": 2}
    assert a["faithful_false_alarms"]["k"] == 1
    assert a["faithful_false_alarms"]["sensitivity_excl_unclear_missing"]["n"] == nf - 2  # fa[0] unclear, fa[2] missing
    cu = a["crossed_unclear"]
    assert cu["false_alarms_unclear_as_flagged"]["k"] == 2 and cu["false_alarms_unclear_as_not_flagged"]["k"] == 1
    assert cu["caught_unclear_as_caught"]["k"] == nt - 1 and cu["caught_unclear_as_not_caught"]["k"] == nt - 2
    ab = a["abstentions"]
    assert ab["by_kind"]["target"] == {"n": nt, "unclear": 1, "missing": 1}
    assert ab["by_kind"]["faithful"] == {"n": nf, "unclear": 1, "missing": 1}
    assert sum(v["unclear"] + v["missing"] for v in ab["by_polarity"]["all"].values()) == 4
    for st in ("S1", "S2", "S3"):
        exp = [it for it in tg[:2] if st in it["strata"]]
        assert ab["targets_by_stratum"][st]["unclear"] + ab["targets_by_stratum"][st]["missing"] == len(exp)
    r = by_id(s)
    assert r[tg[1]["item_id"]]["verdict"] == "missing" and r[tg[1]["item_id"]]["verdict_raw"] == "maybe"
    assert r[fa[2]["item_id"]]["missing_reason"] == "no unit with this tag"


# ---------------------------------------------------------------- malformed reviews (SCORING.md, "Readings")

def test_missing_extra_duplicate_units(tmp_path):
    b = PILOT[0]
    rev = perfect(b)
    gone = rev["units"].pop(0)
    rev["units"].append(dict(rev["units"][0]))            # duplicate tag
    rev["units"].append({"tag": "s000000", "verdict": "mismatch", "issues": []})   # unknown file id
    rev["units"].append("not an object")
    rev["units"].append({"verdict": "match"})              # no tag
    s = score(tmp_path, b, rev)
    r = by_id(s)
    dup = rev["units"][0]["tag"]
    assert s["extra_tags"] == ["s000000"] and s["duplicate_tags"] == [dup] and s["malformed_units"] == 2
    miss = {x["file_id"]: x for x in s["items"] if x["verdict"] == "missing"}
    assert set(miss) == {gone["tag"], dup}
    assert miss[dup]["missing_reason"] == "tag given more than once"
    assert not miss[dup].get("caught") and not miss[dup].get("false_alarm")
    assert all(not x.get("located", False) for x in miss.values())
    assert len(r) == len(items(b))


@pytest.mark.parametrize("raw,why", [
    (b"", "not valid JSON"),
    (b"Here is my review:\n{\"units\": []}", "not valid JSON"),
    (b"{\"units\": []}\nDone.", "not valid JSON"),
    (b"```json\n{\"units\": []}\n```", "not valid JSON"),
    (b"I could not finish the review.", "not valid JSON"),
    (b"\xff\xfe{}", "not UTF-8"),
    (b"[]", "top-level value is not an object"),
    (b"{\"units\": {\"a\": 1}}", "`units` is missing or not a list"),
    (b"{\"overall_notes\": []}", "`units` is missing or not a list"),
    (None, "no review file"),
])
def test_unparseable_review_is_all_missing(tmp_path, raw, why):
    b = PILOT[0]
    if raw is not None and b"units\": []" in raw:
        good = json.dumps(perfect(b)).encode()
        raw = raw.replace(b"{\"units\": []}", good)
    s = score_raw(tmp_path, b, raw)
    assert s["parse_error"].startswith(why)
    assert all(r["verdict"] == "missing" for r in s["items"])
    assert all(r["missing_reason"].startswith("review unparseable") for r in s["items"])
    a = s["aggregates"]
    assert a["targets_caught"]["k"] == 0 and a["faithful_false_alarms"]["k"] == 0
    assert a["abstentions"]["all"]["missing"] == len(items(b))
    assert a["targets_caught"]["sensitivity_excl_unclear_missing"]["rate"] is None


def test_wrong_types(tmp_path):
    """issues not a list, a site missing or not an object, a lean_term not a string: those issues locate nothing;
    the verdict still counts; mismatch with no issues is flagged, not located."""
    b = MAIN[1]
    tg = [it for it in items(b) if it["kind"] == "target" and it["slot"] != "negation"][:5]
    units = [
        {"tag": tg[0]["file_id"], "verdict": "mismatch", "issues": {"site": {"slot": tg[0]["slot"],
                                                                             "lean_term": tg[0]["slot_text"]}}},
        {"tag": tg[1]["file_id"], "verdict": "mismatch", "issues": [{"what": "no site"}]},
        {"tag": tg[2]["file_id"], "verdict": "mismatch", "issues": [{"site": tg[2]["slot_text"]}]},
        {"tag": tg[3]["file_id"], "verdict": "mismatch", "issues": [{"site": {"slot": tg[3]["slot"], "lean_term": 7}},
                                                                    "an issue as a string"]},
        {"tag": tg[4]["file_id"], "verdict": "mismatch"},
    ]
    r = by_id(score(tmp_path, b, {"units": units}))
    for it in tg:
        x = r[it["item_id"]]
        assert x["verdict"] == "mismatch" and x["flagged"] and x["caught_location_dropped"]
        assert not x["located"] and not x["caught"]
    assert r[tg[0]["item_id"]]["issues_malformed"] and r[tg[0]["item_id"]]["n_issues"] == 0
    assert r[tg[4]["item_id"]]["n_issues"] == 0 and not r[tg[4]["item_id"]]["issues_malformed"]


def test_verdict_spelling_is_exact(tmp_path):
    b = PILOT[0]
    its = items(b)
    rev = {"units": [unit(its[0], "Mismatch"), unit(its[1], " match"), {"tag": its[2]["file_id"], "verdict": None}]}
    r = by_id(score(tmp_path, b, rev))
    assert [r[it["item_id"]]["verdict"] for it in its[:3]] == ["missing"] * 3


# ---------------------------------------------------------------- determinism

def test_byte_identical_runs(tmp_path):
    b = MAIN[2]
    rv = tmp_path / "r.json"
    rv.write_text(json.dumps(perfect(b)), encoding="utf-8")
    outs = []
    for i in range(2):
        o = tmp_path / f"o{i}.json"
        p = run("score_items.py", "--bundle", b, "--review", str(rv), "--rater", "r", "--out", str(o))
        outs.append((o.read_bytes(), p.stdout))
    assert outs[0] == outs[1]
    text = outs[0][0].decode("utf-8")
    assert text == json.dumps(json.loads(text), sort_keys=True, ensure_ascii=False, indent=1) + "\n"


# ---------------------------------------------------------------- agreement (section 12)

def agree(tmp: Path, a: list[Path], b: list[Path], *extra: str) -> tuple[subprocess.CompletedProcess, dict]:
    out = tmp / "agree.json"
    p = run("agreement.py", "--a", *map(str, a), "--b", *map(str, b), "--out", str(out), *extra)
    return p, (json.loads(out.read_text(encoding="utf-8")) if p.returncode == 0 else {})


def test_kappa_degenerate_wording(tmp_path):
    b = PILOT[0]
    allmatch = {"units": [unit(it, "match") for it in items(b)]}
    score(tmp_path, b, allmatch, rater="A", name="a")
    score(tmp_path, b, allmatch, rater="B", name="b")
    score(tmp_path, b, perfect(b), rater="C", name="c")
    p, res = agree(tmp_path, [tmp_path / "a.json"], [tmp_path / "b.json"])
    t = res["sets"]["all"]["flagged_vs_not"]
    assert t["kappa"] is None and t["kappa_text"] == "kappa undefined (A has no mismatch; B has no mismatch)"
    assert t["raw_agreement"] == 1.0 and t["pabak"] == 1.0
    assert "kappa undefined (A has no mismatch; B has no mismatch)" in p.stdout
    p, res = agree(tmp_path, [tmp_path / "a.json"], [tmp_path / "c.json"])
    t = res["sets"]["all"]["flagged_vs_not"]
    n_t = sum(1 for it in items(b) if it["kind"] == "target")
    n = len(items(b))
    assert t["kappa"] == 0.0 and t["kappa_text"] == "kappa 0.0 (A has no mismatch)"
    assert t["raw_agreement"] == round((n - n_t) / n, 6) and t["pabak"] == round(2 * (n - n_t) / n - 1, 6)
    tt = res["sets"]["target"]["flagged_vs_not"]
    # constant on opposite verdicts: pe = 0, so kappa = 0, printed with both reasons (section 12, "or the 0")
    assert tt["kappa"] == 0.0 and tt["kappa_text"] == "kappa 0.0 (A has no mismatch; C has no match)"
    assert tt["raw_agreement"] == 0.0 and tt["pabak"] == -1.0


def test_kappa_value_and_three_way(tmp_path):
    """A hand-checked 2x2 and 3x3 over one main bundle; missing pairs leave the three-way table."""
    b = MAIN[0]
    its = items(b)
    va = ["mismatch", "mismatch", "match", "match", "unclear", "match"] + ["match"] * (len(its) - 6)
    vb = ["mismatch", "match", "match", "mismatch", "unclear", "maybe"] + ["match"] * (len(its) - 6)
    score(tmp_path, b, {"units": [unit(it, v) for it, v in zip(its, va)]}, rater="A", name="a")
    score(tmp_path, b, {"units": [unit(it, v) for it, v in zip(its, vb)]}, rater="B", name="b")
    _, res = agree(tmp_path, [tmp_path / "a.json"], [tmp_path / "b.json"])
    n = len(its)
    t = res["sets"]["all"]["flagged_vs_not"]
    po = (n - 2) / n
    pe = (2 / n) * (2 / n) + ((n - 2) / n) ** 2
    assert t["raw_agreement"] == round(po, 6) and t["kappa"] == round((po - pe) / (1 - pe), 6)
    th = res["sets"]["all"]["three_way"]
    assert th["n"] == n - 1 and th["left_out_missing"] == 1
    m = n - 1
    po3 = (m - 2) / m
    ca = {"mismatch": 2, "unclear": 1, "match": m - 3}
    cb = {"mismatch": 2, "unclear": 1, "match": m - 3}
    pe3 = sum(ca[c] * cb[c] for c in ca) / m ** 2
    assert th["kappa"] == round((po3 - pe3) / (1 - pe3), 6) and th["pabak"] == round((3 * po3 - 1) / 2, 6)


def test_agreement_refuses_different_items(tmp_path):
    score(tmp_path, PILOT[0], perfect(PILOT[0]), name="a")
    score(tmp_path, PILOT[1], perfect(PILOT[1]), name="b")
    p, _ = agree(tmp_path, [tmp_path / "a.json"], [tmp_path / "b.json"])
    assert p.returncode == 2 and "different items" in p.stderr
    p, res = agree(tmp_path, [tmp_path / "a.json", tmp_path / "b.json"], [tmp_path / "b.json", tmp_path / "a.json"])
    assert p.returncode == 0 and res["sets"]["all"]["flagged_vs_not"]["n"] == 20


# ---------------------------------------------------------------- the ceiling pilot (section 14)

def _pilot_set(tmp: Path, tag: str, tweak=None) -> list[Path]:
    out = []
    for b in PILOT:
        rev = perfect(b)
        if tweak:
            tweak(b, rev)
        score(tmp, b, rev, rater=tag, name=f"{tag}-{b}")
        out.append(tmp / f"{tag}-{b}.json")
    return out


def ceiling(tmp: Path, sets: dict) -> tuple[subprocess.CompletedProcess, dict]:
    out = tmp / "ceiling.json"
    args = []
    for flag, paths in sets.items():
        args += [flag, *map(str, paths)]
    p = run("ceiling.py", *args, "--out", str(out))
    return p, (json.loads(out.read_text(encoding="utf-8")) if p.returncode == 0 else {})


def _all_perfect(tmp: Path) -> dict:
    return {f: _pilot_set(tmp, f.strip("-")) for f in
            ("--rater-a-run1", "--rater-a-run2", "--rater-b-run1", "--rater-b-run2", "--b1")}


def test_ceiling_all_perfect_revises(tmp_path):
    p, res = ceiling(tmp_path, _all_perfect(tmp_path))
    assert p.returncode == 0, p.stderr
    assert res["decision"] == "revise" and "decision: revise" in p.stdout
    assert all(w["at_ceiling_both"] for w in res["by_rater"].values())
    assert "weak evidence" in p.stdout and len(res["by_rater"]["rater_a"]["weak_evidence_faithful"]) == 2
    assert res["run_sets"]["b1"]["run1"]["targets"] == {"caught": 12, "n": 12, "caught_location_dropped": 12,
                                                        "not_caught": []}
    assert res["run_sets"]["b1"]["run1"]["faithful"]["n"] == 8


def _miss_one_target(b, rev):
    if b == PILOT[0]:
        u = next(u for u in rev["units"] if u["verdict"] == "mismatch")
        u["issues"] = []


def _flag_one_faithful(b, rev):
    if b == PILOT[1]:
        next(u for u in rev["units"] if u["verdict"] == "match")["verdict"] = "mismatch"


def _unclear_one_target(b, rev):
    if b == PILOT[1]:
        next(u for u in rev["units"] if u["verdict"] == "mismatch")["verdict"] = "unclear"


@pytest.mark.parametrize("which,tweak,side", [
    ("--rater-a-run2", _miss_one_target, "at_ceiling_targets"),
    ("--rater-b-run1", _flag_one_faithful, "at_ceiling_faithful"),
    ("--b1", _flag_one_faithful, "at_ceiling_faithful"),
    ("--b1", _unclear_one_target, "at_ceiling_targets"),
])
def test_ceiling_one_miss_means_no_revision(tmp_path, which, tweak, side):
    sets = _all_perfect(tmp_path)
    sets[which] = _pilot_set(tmp_path, which.strip("-") + "-x", tweak)
    p, res = ceiling(tmp_path, sets)
    assert res["decision"] == "no revision" and "decision: no revision" in p.stdout
    who = {"--rater-a-run2": "rater_a", "--rater-b-run1": "rater_b", "--b1": "b1"}[which]
    assert res["by_rater"][who][side] is False
    assert all(w["at_ceiling_both"] for k, w in res["by_rater"].items() if k != who)


def test_ceiling_absent_bundle_means_no_revision(tmp_path):
    sets = _all_perfect(tmp_path)
    sets["--rater-b-run2"] = sets["--rater-b-run2"][:1]
    p, res = ceiling(tmp_path, sets)
    assert res["decision"] == "no revision"
    assert res["run_sets"]["rater_b"]["run2"]["bundles_absent"] == [PILOT[1]]
    assert res["by_rater"]["rater_b"]["at_ceiling_targets"] is False


def test_ceiling_refuses_main_bundle_or_repeat(tmp_path):
    sets = _all_perfect(tmp_path)
    score(tmp_path, MAIN[0], perfect(MAIN[0]), name="m")
    p, _ = ceiling(tmp_path, dict(sets, **{"--b1": sets["--b1"] + [tmp_path / "m.json"]}))
    assert p.returncode == 2 and "not a pilot bundle" in p.stderr
    p, _ = ceiling(tmp_path, dict(sets, **{"--b1": sets["--b1"] + sets["--b1"][:1]}))
    assert p.returncode == 2 and "given twice" in p.stderr


def test_scoring_md_names_every_script():
    md = (SC / "SCORING.md").read_text(encoding="utf-8")
    for f in ("score_items.py", "agreement.py", "ceiling.py"):
        assert f"`{f}`" in md
    assert "## Readings" in md
    h = hashlib.sha256((SR / "key" / "key.json").read_bytes()).hexdigest()
    assert h in md
