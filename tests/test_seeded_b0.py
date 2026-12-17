"""Synthetic tests of B0, the naive normalise-and-diff floor (research/next-paper/seeded-referee/b0/b0.py).

Built like tests/test_seeded_b1_author.py: a tmp bundle and reference dir from the twelve example pairs, written by that
module's `statement_file` (the statement-file format of the B1 brief; stage_b1.py stages common/ and examples/ only and
has no statement writer), b0.py run twice through its CLI. The other cases call b0's `compare` / `review` directly on
synthetic pairs. No pilot or main bundle is read. b0.py's sha256 is pinned in b0/README.md and checked here.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "research" / "next-paper"
SR = STUDIES / "seeded-referee"
SCRIPT = SR / "b0" / "b0.py"
README = SR / "b0" / "README.md"
EXAMPLES = sorted((SR / "b1" / "examples").glob("e*.json"))

# B0 on the twelve example pairs: (verdict, slot, lean_term). None: lean_term is long and is checked against key.site
# called directly (for the negation slot: the normalised statement).
TWELVE = {
    "e01": ("mismatch", "", ""),
    "e02": ("mismatch", "", ""),
    "e03": ("mismatch", "body", None),
    "e04": ("mismatch", "body", None),
    "e05": ("mismatch", "body", None),
    "e06": ("mismatch", "body", "(up1 + u0)"),
    "e07": ("mismatch", "body", "up1"),
    "e08": ("mismatch", "body", None),
    "e09": ("mismatch", "hypothesis", "lam < 1"),
    "e10": ("mismatch", "negation", None),
    "e11": ("mismatch", "body", "ℚ"),
    "e12": ("mismatch", "body", "3"),
}


def _study_modules() -> dict:
    out = {}
    for k, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if f and Path(f).resolve().is_relative_to(STUDIES):
            out[k] = m
    return out


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def M():
    """b0.py (with the key and b1's reader it loads) and the B1 author test's writer, loaded as a fresh process sees
    them: other test modules' study modules are set aside meanwhile and put back after (tests/test_seeded_draw.py)."""
    sys.dont_write_bytecode = True
    saved = _study_modules()
    for k in saved:
        del sys.modules[k]
    path = list(sys.path)
    names = ("seeded_b0_test", "seeded_b0_b1author_test", "seeded_b0_score_items_test")
    try:
        b0 = _load(names[0], SCRIPT)
        b0.AUTHOR = _load(names[1], Path(__file__).resolve().parent / "test_seeded_b1_author.py")
        b0.SCORE = _load(names[2], SR / "scoring" / "score_items.py")
        yield b0
    finally:
        for k in _study_modules():
            del sys.modules[k]
        for k in names:
            sys.modules.pop(k, None)
        sys.modules.update(saved)
        sys.path[:] = path


def examples() -> dict[str, dict]:
    return {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in EXAMPLES}


def ref_of(tag: str) -> str:
    return examples()[tag]["reference_statement"]


def run(bundle: Path, ref: Path, out: Path) -> bytes:
    subprocess.run([sys.executable, "-I", str(SCRIPT), str(bundle), "--reference", str(ref), "--out", str(out)],
                   check=True, timeout=600, capture_output=True)
    return out.read_bytes()


@pytest.fixture(scope="module")
def outputs(M, tmp_path_factory):
    root = tmp_path_factory.mktemp("b0")
    bundle, ref = M.AUTHOR.build(root)
    return [run(bundle, ref, root / f"b0_{i}.json") for i in (1, 2)]


# ---------------------------------------------------------------- the pin and the CLI


def test_b0_sha_pinned_in_readme():
    m = re.search(r"^B0_SHA = `([0-9a-f]{64})`", README.read_text(encoding="utf-8"), re.M)
    assert m, "b0/README.md has no B0_SHA line"
    assert hashlib.sha256(SCRIPT.read_bytes()).hexdigest() == m[1]


def test_deterministic(outputs):
    a, b = outputs
    assert a == b
    assert [u["tag"] for u in json.loads(a)["units"]] == [f"e{i:02d}" for i in range(1, 13)]


def test_output_is_b1_schema(outputs):
    rev = json.loads(outputs[0])
    assert list(rev) == ["units", "overall_notes"] and rev["overall_notes"] == []
    for u in rev["units"]:
        assert list(u) == ["tag", "spec", "kind", "encoding", "meaning", "verdict", "issues", "notes"]
        assert u["spec"] == f"common/specs/{u['tag']}.json" and u["kind"] == "monotone_under_cfl"
        assert u["verdict"] in ("match", "mismatch") and len(u["issues"]) <= 1
        for iss in u["issues"]:
            assert list(iss) == ["part", "severity", "what", "spec_quote", "lean_quote", "site"]
            assert list(iss["site"]) == ["slot", "lean_term"]


def test_twelve_examples(M, outputs):
    units = {u["tag"]: u for u in json.loads(outputs[0])["units"]}
    assert set(units) == set(TWELVE)
    for tag, ex in examples().items():
        u = units[tag]
        verdict, slot, term = TWELVE[tag]
        got_slot = u["issues"][0]["site"]["slot"] if u["issues"] else ""
        assert (u["verdict"], got_slot) == (verdict, slot), tag
        if not u["issues"]:
            assert u["notes"].startswith("No site: SiteError"), tag
            continue
        got_term = u["issues"][0]["site"]["lean_term"]
        ns, nr = M.K.normalise(ex["statement"]), M.K.normalise(ex["reference_statement"])
        want = ns if slot == "negation" else M.K.site(nr, ns)["planted_term"]
        assert got_term == want, tag
        if term is not None:
            assert got_term == term, tag


# ---------------------------------------------------------------- synthetic pairs


def test_identical_is_match(M):
    r = ref_of("e07")
    assert M.compare(r, r) == ("match", [], "")


def test_identical_after_normalise_is_match(M):
    r = ref_of("e07")
    s = "  " + r.replace("≤", "<=").replace(" → ", "  ->   ").replace("fun ", "fun  ") + "\n"
    assert s != r and "<=" in s and "->" in s
    assert M.compare(s, r) == ("match", [], "")


def numeral_changed() -> tuple[str, str]:
    r = ref_of("e01")
    assert r.count("(4 : ℝ)") == 2
    return r.replace("(4 : ℝ)", "(5 : ℝ)", 1), r


def test_one_numeral_in_body(M):
    s, r = numeral_changed()
    verdict, issues, notes = M.compare(s, r)
    assert verdict == "mismatch" and len(issues) == 1 and notes == ""
    want = M.K.site(M.K.normalise(r), M.K.normalise(s))
    assert want["slot"] == "body" and want["planted_term"] == "5"
    assert issues[0]["site"] == {"slot": want["slot"], "lean_term": want["planted_term"]}
    unit = {"tag": "x", "verdict": verdict, "issues": issues}
    assert M.K.catch(issues[0], want) and M.K.catch_unit(unit, want)
    # and through the scorer's own helpers, unchanged
    item = {"item_id": "x", "file_id": "x", "kind": "target", "stratum": "S1", "leading_neg": False, **want}
    rev, why = M.SCORE.parse_review(json.dumps({"units": [unit], "overall_notes": []}).encode())
    assert why is None
    got, dups, bad = M.SCORE.collect_units(rev)
    rec = M.SCORE.score_item(item, got["x"][0], None, M.K)
    assert rec["caught"] and rec["located_by_issue"] == [0] and not dups and bad == 0


def test_leading_negation_dropped(M):
    s = ref_of("e07")
    r = f"¬ ({s})"
    verdict, issues, notes = M.compare(s, r)
    assert verdict == "mismatch" and len(issues) == 1 and notes == ""
    assert issues[0]["site"] == {"slot": "negation", "lean_term": M.K.normalise(s)}
    assert M.K.site(M.K.normalise(r), M.K.normalise(s))["slot"] == "negation"


def test_two_part_edit_has_no_issue(M):
    s, r = numeral_changed()
    assert s.count("0 < lam") == 1
    s = s.replace("0 < lam", "1 < lam")
    with pytest.raises(M.K.SiteError):
        M.K.site(M.K.normalise(r), M.K.normalise(s))
    verdict, issues, notes = M.compare(s, r)
    assert verdict == "mismatch" and issues == [] and notes.startswith("No site: SiteError: the edit spans")


def test_unparseable_statement_has_no_issue(M):
    r = ref_of("e07")
    s = r + " ∧ ("
    verdict, issues, notes = M.compare(s, r)
    assert verdict == "mismatch" and issues == [] and notes.startswith("No site: ")


def test_unparseable_raises_parse_error(M):
    """The unparseable case above is a declared failure of the key's parser, caught by name."""
    r = ref_of("e07")
    with pytest.raises(M.K.T.ParseError):
        M.K.site(M.K.normalise(r), M.K.normalise(r + " ∧ ("))
    assert M.K.T.ParseError in M.SITE_FAILURES


def test_other_exception_propagates(M, monkeypatch):
    """No catch-all: a bug inside the key (here a KeyError) crashes compare instead of becoming a quiet mismatch."""
    def broken(base, plant):
        raise KeyError("a bug in the key")
    monkeypatch.setattr(M.K, "site", broken)
    s, r = numeral_changed()
    with pytest.raises(KeyError):
        M.compare(s, r)


def test_negation_first_then_nothing_else(M):
    s, r = numeral_changed()
    r = f"¬ ({r})"
    verdict, issues, notes = M.compare(s, r)
    assert verdict == "mismatch" and len(issues) == 1 and notes == ""
    assert issues[0]["site"]["slot"] == "negation"


def test_header_stripped(M, tmp_path):
    """Files in the B1 brief's layout (`statement_file` of tests/test_seeded_b1_author.py): the statement and the
    reference have different header lines and definition names, and the same statement, with a double space that the
    reader must keep (it strips the header and nothing else) and normalise removes."""
    body = ref_of("e07").replace(" → ", "  → ", 1)
    stmt_dir, ref_dir = tmp_path / "s", tmp_path / "r"
    stmt_dir.mkdir()
    ref_dir.mkdir()
    stmt = stmt_dir / "h01.lean"
    stmt.write_text(M.AUTHOR.statement_file("h01", "monotone_under_cfl", body), encoding="utf-8")
    ref = ref_dir / "h01.lean"
    ref.write_text(M.AUTHOR.statement_file("reference-h01", "monotone_under_cfl", ref_of("e07")), encoding="utf-8")
    assert stmt.read_text(encoding="utf-8").startswith("/-! # h01\nspec: common/specs/h01.json, claim kind")
    assert M.B1.read_file(stmt) == ("monotone_under_cfl", [body])
    u = M.review(stmt, ref_dir)
    assert (u["tag"], u["kind"], u["verdict"], u["issues"], u["notes"]) == ("h01", "monotone_under_cfl", "match", [], "")


# ---------------------------------------------------------------- the whole of part 1: definitions paired by role


KIND = "monotone_under_cfl"
DECOY = "-- 2. Its pieces (each occurs verbatim in part 1).\ndef decoy_statement_2 : Prop :=\n  False\n"


def part1_file(M, tag: str, defs: list[tuple[int, str]]) -> str:
    """A file in the header layout of `statement_file` (tests/test_seeded_b1_author.py) with the given (role, text)
    definitions in part 1, in the given order, then a part 2 whose `_statement_2` definition the reader must ignore."""
    name = tag.replace("-", "_")
    one = M.AUTHOR.statement_file(tag, KIND, defs[0][1])
    head = one[:one.index("def ")]
    body = "".join(f"def {name}_statement{'_2' if role == 2 else ''} : Prop :=\n  {text}\n" for role, text in defs)
    out = head + body + "\n" + DECOY
    if [r for r, _ in defs] == [1]:
        assert out.startswith(one)
    return out


def review_pair(M, tmp_path, stmt: list[tuple[int, str]], ref: list[tuple[int, str]]) -> dict:
    for d in ("s", "r"):
        (tmp_path / d).mkdir()
    (tmp_path / "s" / "p01.lean").write_text(part1_file(M, "p01", stmt), encoding="utf-8")
    (tmp_path / "r" / "p01.lean").write_text(part1_file(M, "reference-p01", ref), encoding="utf-8")
    assert M.B1.read_file(tmp_path / "s" / "p01.lean") == (KIND, [t for _, t in stmt])
    return M.review(tmp_path / "s" / "p01.lean", tmp_path / "r")


def test_role2_differs_issue_from_role2(M, tmp_path):
    one = ref_of("e07")
    s2, r2 = numeral_changed()
    u = review_pair(M, tmp_path, [(1, one), (2, s2)], [(1, one), (2, r2)])
    assert u["verdict"] == "mismatch" and len(u["issues"]) == 1
    want = M.K.site(M.K.normalise(r2), M.K.normalise(s2))
    assert u["issues"][0]["site"] == {"slot": "body", "lean_term": "5"} == {"slot": want["slot"],
                                                                           "lean_term": want["planted_term"]}
    assert u["notes"] == "Located in the second statement definition."


def test_statement_only_role2_no_issue(M, tmp_path):
    one = ref_of("e07")
    u = review_pair(M, tmp_path, [(1, one), (2, ref_of("e01"))], [(1, one)])
    assert (u["verdict"], u["issues"]) == ("mismatch", [])
    assert u["notes"] == "The statement has a second definition the reference lacks. The shared definitions are equal."


def test_statement_only_role2_role1_differs_issue_from_role1(M, tmp_path):
    s1, r1 = numeral_changed()
    u = review_pair(M, tmp_path, [(1, s1), (2, ref_of("e07"))], [(1, r1)])
    assert u["verdict"] == "mismatch" and u["notes"] == ""
    assert u["issues"] == M.compare(s1, r1)[1] and u["issues"][0]["site"] == {"slot": "body", "lean_term": "5"}


def test_reference_only_role2_no_issue(M, tmp_path):
    one = ref_of("e07")
    u = review_pair(M, tmp_path, [(1, one)], [(1, one), (2, ref_of("e01"))])
    assert (u["verdict"], u["issues"]) == ("mismatch", [])
    assert u["notes"] == "The reference has a second definition the statement lacks. The shared definitions are equal."


def test_both_roles_equal_after_normalise_is_match(M, tmp_path):
    """Equal after normalise, role by role; the statement lists role 2 first (pairing is by role, not position)."""
    one, two = ref_of("e07"), ref_of("e01")
    alias = lambda t: t.replace("≤", "<=").replace(" → ", "  -> ")  # noqa: E731
    assert alias(one) != one and alias(two) != two
    u = review_pair(M, tmp_path, [(2, alias(two)), (1, alias(one))], [(1, one), (2, two)])
    assert (u["verdict"], u["issues"], u["notes"]) == ("match", [], "")


def test_duplicate_role_is_unread(M, tmp_path):
    one = ref_of("e07")
    (tmp_path / "s").mkdir()
    (tmp_path / "s" / "p02.lean").write_text(part1_file(M, "p02", [(1, one)]).replace(
        "-- 1. The statement.\n", f"-- 1. The statement.\ndef other_statement : Prop :=\n  {one}\n"), encoding="utf-8")
    with pytest.raises(M.B1.Unknown, match="same role"):
        M.read_roles(tmp_path / "s" / "p02.lean")


def test_statement_without_header_is_mismatch(M, tmp_path):
    (tmp_path / "s").mkdir()
    (tmp_path / "r").mkdir()
    (tmp_path / "s" / "h02.lean").write_text("def h02_statement : Prop :=\n  True\n", encoding="utf-8")
    (tmp_path / "r" / "h02.lean").write_text(M.AUTHOR.statement_file("h02", "monotone_under_cfl", "True"))
    u = M.review(tmp_path / "s" / "h02.lean", tmp_path / "r")
    assert (u["verdict"], u["issues"], u["kind"]) == ("mismatch", [], "monotone_under_cfl")
    assert u["notes"] == "No statement read: No statement header."


def test_missing_reference_stops(M, tmp_path):
    (tmp_path / "h03.lean").write_text(M.AUTHOR.statement_file("h03", "monotone_under_cfl", "True"))
    with pytest.raises(SystemExit):
        M.review(tmp_path / "h03.lean", tmp_path / "nowhere")
