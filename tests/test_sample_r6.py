"""Round 6 sealed sample: benchmark/claims_r6/sample_r6.py. Synthetic only: no network, no clone."""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r6"))
import sample_r6 as s  # noqa: E402


# ---------------------------------------------------------------- F2 regex

POSITIVE = [
    "The scheme is second-order accurate in time.",
    "We use a third order Runge-Kutta method.",
    "time integration is 4th-order accurate",
    "Explicit, first-order time stepping (forward Euler).",
    "second order in space and\nfirst order in time",           # across a line break
    "temporal discretisation: 2nd order",
    "classic RK4 integrator",
    "SSPRK33 is the default",
    "Runge–Kutta methods",
    "Heun's method",
    "Adams-Bashforth 2",
    "BDF2 for stiff problems",
    "BDF is available",
    "Crank-Nicolson",
    "leapfrog",
    "leap-frog scheme",
    "velocity Verlet",
    "an IMEX splitting",
    "ARK3 additive Runge-Kutta",
    "Rosenbrock-W methods",
    "low-storage schemes",
    "fifth-order WENO with a third-order SSP scheme",
    "Implicit 2nd-order",
]
NEGATIVE = [
    "The flux is second-order accurate in space.",
    "second-order accurate in space" + " x" * 50 + " time",         # time word more than 80 characters away
    "First order of business: install the package.",                  # no time word near
    "a higher order spatial reconstruction",
    "works with Python 3",
    "framework for networks",                                         # 'rk' inside a word
    "a park and a bark",
    "the PDF manual",                                                 # not BDF
    "stark contrast; sometimes higher-order",
    "zeroth order term",
    "second-order tensor",
]


@pytest.mark.parametrize("t", POSITIVE)
def test_doc_regex_positive(t):
    assert s.DOC_ORDER_RE.search(t), t


@pytest.mark.parametrize("t", NEGATIVE)
def test_doc_regex_negative(t):
    assert not s.DOC_ORDER_RE.search(t), t


def test_doc_matches_lines():
    text = "intro\n\nWe use SSPRK3.\nnothing\nsecond-order in\ntime\n"
    assert s.doc_matches(text) == [3, 5]


@pytest.mark.parametrize("path,want", [
    ("README.md", True), ("readme", True), ("README", True), ("sub/dir/ReadMe.rst", True), ("README.txt", True),
    ("README.jl", False), ("README.py", False), ("docs/src/index.md", True), ("Doc/guide.rst", True),
    ("a/documentation/x.tex", True), ("docs/make.jl", False), ("docs/conf.py", False), ("src/notes.md", False),
    ("docs/nb.ipynb", False), ("docsrc/x.md", False), ("CHANGELOG.md", False),
])
def test_is_doc_path(path, want):
    assert s.is_doc_path(path) is want


# ---------------------------------------------------------------- S3 exclusion set

def _write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


def test_build_excluded_fixture(tmp_path):
    root = str(tmp_path)
    files = {
        "benchmark/a/source_list.json": json.dumps({"pools": [{"repos": [{"full_name": "Org/Alpha.jl"},
                                                                         {"full_name": "org/beta"}]}]}),
        "benchmark/b/REPOS.md": "| # | repository |\n|---|---|\n| 1 | Gamma-Org/gamma_core | x |\n| x | no/row |\n",
        "benchmark/c/items.jsonl": json.dumps({"repo": "delta/Delta"}) + "\n" + "not json\n",
        "benchmark/d/notes.txt": "see https://github.com/Eps/eps.git and github.com/zeta/Zeta.\n",
        "benchmark/e/Eta__eta.jl__c1of2/x.json": "{}",
        "benchmark/f/bad.json": "{not json",
        "benchmark/g/paths.json": json.dumps({"examples/x.jl": 1, "repo": "not a name"}),
    }
    for rel, text in files.items():
        _write(root, rel, text)
    got = s.build_excluded(root, sorted(files))
    assert set(got) == {"org/alpha.jl", "org/beta", "gamma-org/gamma_core", "delta/delta", "eps/eps", "zeta/zeta",
                        "eta/eta.jl"}
    assert got["eta/eta.jl"] == ["dir-name benchmark/e/Eta__eta.jl__c1of2"]
    assert got["org/beta"] == ["json-field benchmark/a/source_list.json"]
    assert got["gamma-org/gamma_core"] == ["md-row benchmark/b/REPOS.md"]
    assert got["eps/eps"] == ["github-url benchmark/d/notes.txt"]


def test_norm_name():
    assert s.norm_name("Org/Repo.git") == "org/repo"
    assert s.norm_name("Org/Repo.") == "org/repo"
    assert s.norm_name("a/b/c") is None
    assert s.norm_name("nothing") is None
    assert s.norm_name("org/..") is None


def test_committed_excluded_prior_is_canonical_and_covers_round_lists():
    path = s.EXCLUDED_PRIOR
    data = open(path, "rb").read()
    doc = json.loads(data)
    assert s.canonical(doc) == data
    names = doc["names"]
    sl = json.load(open(os.path.join(ROOT, "benchmark/artifact_harvest/source_list.json")))
    for pool in sl["pools"]:
        for r in pool["repos"]:
            assert r["full_name"].lower() in names
    for row in s.MD_ROW_RE.finditer(open(os.path.join(ROOT, "benchmark/claims_r5/REPOS.md")).read()):
        assert row.group(1).lower() in names


# ---------------------------------------------------------------- S2 rank order, S5 quota

def _item(name, stars, lang="Python", fork=False):
    return {"full_name": name, "stars": stars, "language": lang, "fork": fork, "archived": False,
            "default_branch": "main"}


def _fake_fetch(items, per_page):
    calls = []

    def fetch(page):
        calls.append(page)
        return items[(page - 1) * per_page: page * per_page]
    return fetch, calls


def test_ranked_stream_ties_by_name_across_pages(monkeypatch):
    monkeypatch.setattr(s, "PER_PAGE", 3)
    # API order inside the tie at 5 stars is not by name and the tie straddles the page boundary
    items = [_item("z", 9), _item("m", 5), _item("b", 5), _item("c", 5), _item("a", 5), _item("y", 1)]
    fetch, calls = _fake_fetch(items, 3)
    got = [it["full_name"] for it in s.ranked_stream(fetch)]
    assert got == ["z", "a", "b", "c", "m", "y"]


def test_ranked_stream_lazy(monkeypatch):
    monkeypatch.setattr(s, "PER_PAGE", 2)
    items = [_item("a", 9), _item("b", 8), _item("c", 7), _item("d", 6), _item("e", 5)]
    fetch, calls = _fake_fetch(items, 2)
    g = s.ranked_stream(fetch)
    assert next(g)["full_name"] == "a"
    assert calls == [1]           # 'a' is above the page's lowest stars: released without page 2


def test_ranked_stream_cap_and_dedup(monkeypatch):
    monkeypatch.setattr(s, "PER_PAGE", 2)
    monkeypatch.setattr(s, "MAX_PAGE", 2)
    items = [_item("a", 9), _item("b", 8), _item("b", 8), _item("c", 7), _item("d", 6), _item("e", 5)]
    fetch, calls = _fake_fetch(items, 2)
    got = [it["full_name"] for it in s.ranked_stream(fetch)]
    assert got == ["a", "b", "c"] and calls == [1, 2]   # page 3 never asked (cap); duplicate "b" once


def test_pool_stream_merges_languages(monkeypatch):
    monkeypatch.setattr(s, "PER_PAGE", 10)
    c = [_item("c1", 50, "C"), _item("c2", 10, "C")]
    cpp = [_item("p1", 50, "C++"), _item("p2", 30, "C++")]
    f = [_item("a1", 50, "Fortran"), _item("c1", 50, "Fortran")]
    got = [it["full_name"] for it in s.pool_stream([_fake_fetch(x, 10)[0] for x in (c, cpp, f)])]
    assert got == ["a1", "c1", "p1", "p2", "c2"]


def test_examine_pool_quota_order_and_records():
    stream = [_item("r%d" % i, 100 - i) for i in range(1, 11)]
    pulled = []

    def gen():
        for it in stream:
            pulled.append(it["full_name"])
            yield it

    def examine(it, rank):
        n = int(it["full_name"][1:])
        if n % 3 == 0:
            return False, ("F2", "no match", {"x": n})
        if n == 4:
            return False, ("F1", "fork", {})
        return True, {"full_name": it["full_name"], "rank_in_pool": rank}
    inc, rej, short = s.examine_pool(gen(), 4, examine)
    assert [r["full_name"] for r in inc] == ["r1", "r2", "r5", "r7"]
    assert [r["rank_in_pool"] for r in inc] == [1, 2, 5, 7]
    assert [(r["full_name"], r["filter"]) for r in rej] == [("r3", "F2"), ("r4", "F1"), ("r6", "F2")]
    assert rej[0]["x"] == 3 and rej[0]["rank_in_pool"] == 3
    assert not short
    assert pulled == ["r1", "r2", "r3", "r4", "r5", "r6", "r7"]     # nothing pulled after the quota is met


def test_examine_pool_short():
    inc, rej, short = s.examine_pool(iter([_item("a", 1)]), 3, lambda it, r: (True, {"full_name": "a"}))
    assert short and len(inc) == 1 and rej == []


def test_interleave():
    got = s.interleave([("P", ["p1", "p2", "p3"]), ("J", ["j1"]), ("C", ["c1", "c2"])])
    assert [r["full_name"] for r in got] == ["p1", "j1", "c1", "p2", "c2", "p3"]
    assert [r["order"] for r in got] == [1, 2, 3, 4, 5, 6]
    assert got[4] == {"pool": "C", "full_name": "c2", "position_in_pool": 2, "order": 5}


# ---------------------------------------------------------------- --out refusal, canonical form, --verify

def test_refuses_out_inside_repo(capsys):
    rc = s.main(["--out", os.path.join(ROOT, "benchmark", "claims_r6", "SAMPLE_R6.json")])
    assert rc == 2
    assert "refused" in capsys.readouterr().err
    assert not os.path.exists(os.path.join(ROOT, "benchmark", "claims_r6", "SAMPLE_R6.json"))


def test_refuses_out_in_another_git_tree(tmp_path):
    import subprocess
    (tmp_path / "plain").mkdir()
    subprocess.run(["git", "init", "-q", str(tmp_path / "repo")], check=True)
    assert s.inside_repo(str(tmp_path / "repo" / "sub" / "x.json"))
    assert not s.inside_repo(str(tmp_path / "plain" / "sub" / "x.json"))
    assert s.inside_repo(os.path.join(ROOT, "x.json"))


def test_refuses_existing_out(tmp_path, capsys):
    out = tmp_path / "x.json"
    out.write_text("{}\n")
    assert s.main(["--out", str(out), "--clones", str(tmp_path / "clones")]) == 2
    assert out.read_text() == "{}\n"


def test_canonical_round_trip_and_verify(tmp_path, capsys):
    doc = {"b": [1, {"z": "é", "a": None}], "a": "x"}
    data = s.canonical(doc)
    assert data.endswith(b"\n") and data.decode("ascii")
    assert json.loads(data) == doc
    assert s.canonical(json.loads(data)) == data
    p = tmp_path / "S.json"
    p.write_bytes(data)
    ok, h, _ = s.verify(str(p))
    assert ok and h == hashlib.sha256(data).hexdigest()
    p.write_bytes(json.dumps(doc).encode())
    ok, _, what = s.verify(str(p))
    assert not ok and "canonical" in what
