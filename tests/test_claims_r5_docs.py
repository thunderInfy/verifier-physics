"""Round 5 stage A docs bundles (benchmark/ARTIFACT_PREREG.md s15, 15.A3): make_docs.py, check_evidence.py,
WRITER_BRIEF.md and run_writers.sh. Synthetic fixtures in tests/fixtures/claims_r5/; no network, no git clone."""

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
R5 = ROOT / "benchmark" / "claims_r5"
FIX = ROOT / "tests" / "fixtures" / "claims_r5"
FAKE = FIX / "fakerepo"
BUNDLE = FIX / "bundle"


def _load(name):
    spec = importlib.util.spec_from_file_location(f"r5_{name}", R5 / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


md = _load("make_docs")
ce = _load("check_evidence")


def _files(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def _build(tmp: Path, name="b"):
    out = tmp / name
    man = md.build_bundle("fake/fake", "0" * 40, "1" * 64, _files(FAKE), out)
    return out, man


def _tree_hashes(d: Path) -> dict:
    return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(d.rglob("*")) if p.is_file()}


def _all_text(d: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(d.rglob("*")) if p.is_file())


# ---------------------------------------------------------------------------------------------- make_docs

def test_build_is_deterministic(tmp_path):
    a, man_a = _build(tmp_path, "a")
    b, man_b = _build(tmp_path, "b")
    assert _tree_hashes(a) == _tree_hashes(b)
    assert man_a == man_b
    assert man_a["files"], "the fixture bundle is not empty"


def test_manifest_lists_every_file_with_its_hash(tmp_path):
    out, man = _build(tmp_path)
    on_disk = _tree_hashes(out)
    assert on_disk.pop("MANIFEST.json")
    assert on_disk == {f["path"]: f["sha256"] for f in man["files"]}
    assert all(f["bytes"] == (out / f["path"]).stat().st_size for f in man["files"])
    assert man["total_bytes"] == sum(f["bytes"] for f in man["files"])
    assert man["commit"] == "0" * 40 and man["tree_sha256"] == "1" * 64
    assert man["docstring_languages"] == ["Julia", "Python"]


def test_definition_blocks_removed_call_only_kept(tmp_path):
    out, man = _build(tmp_path)
    text = _all_text(out)
    for gone in ("DEFINITION_SENTINEL_README", "SHORTFORM_SENTINEL", "INDENTED_SENTINEL", "DOCTEST_SENTINEL",
                 "LOOP_DEF_SENTINEL", "RST_CLASS_SENTINEL", "TEX_SENTINEL", "JL_DOCSTRING_DEF_SENTINEL",
                 "PY_DOCSTRING_DEF_SENTINEL"):
        assert gone not in text, gone
    readme = (out / "README.md").read_text()
    assert "sol = solve(prob, SSPRK33(); dt = 0.1)" in readme
    assert "for each stage in the method the solver updates the state" in readme     # indented prose stays
    assert readme.count(md.MARKER) == 2
    ts = (out / "docs/src/time_stepping.md").read_text()
    assert "u1 = fake.step(u0, 0.1)" in ts
    assert "step!(integrator)   # LOOP_SENTINEL" in ts       # a call-only loop is kept (loops are not definitions)
    assert ts.count(md.MARKER) == 3
    assert "pkg.mod.advance(u, 0.1)" in (out / "docs/api.rst").read_text()
    tex = (out / "docs/notes.tex").read_text()
    assert "call heun(u, 0.1)" in tex and md.MARKER in tex
    rows = {f["path"]: f for f in man["files"]}
    # kept: the call-only fence and the indented prose paragraph (an indented block that defines nothing)
    assert rows["README.md"]["stripped_blocks"] == 2 and rows["README.md"]["kept_code_blocks"] == 2


def test_docstring_bodies_never_present(tmp_path):
    out, _ = _build(tmp_path)
    text = _all_text(out)
    for body in ("JL_BODY_SENTINEL", "JL_SHORT_BODY_SENTINEL", "PY_BODY_SENTINEL", "PY_METHOD_BODY_SENTINEL",
                 "NESTED_SENTINEL", "not a docstring"):
        assert body not in text, body
    py = (out / "_docstrings/pkg/mod.py.md").read_text()
    assert "signature: def advance(u, dt=0.1, *, order: int=3) -> float:" in py
    assert "[docstring: pkg.mod.Integrator.step (pkg/mod.py, line 21)]" in py
    assert "signature: class Integrator(object):" in py
    assert "_undocumented" not in py
    jl = (out / "_docstrings/src/FakeSteppers.jl.md").read_text()
    assert "signature: struct SSPRK33 end" in jl
    assert "signature: function step!(integrator)" in jl
    assert "signature: rate(x)" in jl and "Short docstring." in jl


def test_notebook_markdown_cells_only(tmp_path):
    out, _ = _build(tmp_path)
    nb = (out / "docs/tour.ipynb.md").read_text()
    assert "We use `advance` with a fixed step." in nb and "The method is explicit." in nb
    assert "NOTEBOOK_CODE_SENTINEL" not in nb


def test_autodoc_directives_replaced_or_marked(tmp_path):
    out, man = _build(tmp_path)
    idx = (out / "docs/src/index.md").read_text()
    assert "[docstring: SSPRK33 (src/FakeSteppers.jl, line 14)]" in idx
    assert "The three-stage strong-stability-preserving Runge-Kutta method." in idx
    assert "NotDocumentedAnywhere" not in idx and idx.count(md.MARKER) >= 2       # missing name + @autodocs
    api = (out / "docs/api.rst").read_text()
    assert "[docstring: pkg.mod.advance (pkg/mod.py, line 4)]" in api
    assert "nothing_here" not in api
    rows = {f["path"]: f for f in man["files"]}
    assert rows["docs/api.rst"]["directives_replaced"] == 1 and rows["docs/api.rst"]["directives_marked"] == 1


def test_bundle_excludes_test_example_benchmark_hidden_paths(tmp_path):
    out, man = _build(tmp_path)
    assert "EXCLUDED_SENTINEL" not in _all_text(out)
    for f in man["files"]:
        assert md.excluded(f["source"]) is None
        assert "test" not in f["path"].lower()
    assert sum(man["excluded_counts"].values()) == 5


def test_excluded_rule():
    assert md.excluded("test/a.jl") and md.excluded("src/tests/x.py") and md.excluded("docs/src/testing.md")
    assert md.excluded("examples/a.md") and md.excluded("benchmarks/a.md") and md.excluded("benchmark/a.py")
    assert md.excluded("docs/.github/a.md") and md.excluded("pkg/latest_notes.md")
    assert md.excluded("docs/src/index.md") is None and md.excluded("README.md") is None


def test_strip_rule_on_snippets():
    assert md.defines(["function rhs!(du, u, p, t)", "end"])
    assert md.defines(["def f(x):", "    return x"])
    assert md.defines(["f(u, p, t) = -u"])
    assert md.defines(["subroutine heun(u, dt)"])
    assert md.defines(["struct Foo", "end"])
    assert md.defines([">>> def g(u):"])
    assert md.defines(["for k in range(3):", "    def h(u):", "        return u"])
    # loops and blocks are not definitions: call-only usage loops name the time-stepping API
    assert not md.defines(["for i in 1:10", "    step!(integrator)", "end"])
    assert not md.defines(["for t in domain.evolve(yieldstep=1, finaltime=10):", "    domain.write_time()"])
    assert not md.defines(["while t < T:", "    u = stepper.step(u, dt)"])
    assert not md.defines(["x = begin", "  1", "end"])
    assert not md.defines(["let", "  integrator = init(prob, SSPRK33())", "end"])
    assert not md.defines(["solve(prob) do sol", "end"])
    assert not md.defines(["do i = 1, n", "  call heun(u, dt)", "end do"])
    assert not [n for n, _, _ in md.DEF_PATTERNS if re.search(r"loop|begin|let|do block|end of", n)]
    assert not md.defines(["solve(prob, SSPRK33(); dt=0.1)"])
    assert not md.defines(["using FakeSteppers", "sol = solve(prob, SSPRK33(), dt = 0.1)"])
    assert not md.defines(["for each stage in the method the solver updates the state"])
    assert not md.defines(["let us now look at the stepper"])
    assert not md.defines(["type the command below"])


def test_unfenced_definition_with_body_removed_signature_kept():
    st = md.Stats()
    text = "Example:\n\ndef F(a):\n    return a  # BODY\nF(7)\n\nfunction g(x)\nreturns the volume\n"
    got = md.strip_rst(text, st)
    assert "BODY" not in got and "F(7)" in got
    assert "function g(x)" in got and "returns the volume" in got
    assert st.stripped == 1


def test_math_fence_kept():
    st = md.Stats()
    got = md.strip_markdown("```math\nf(u) = u^2\n```\n", st)
    assert "f(u) = u^2" in got and st.stripped == 0


def test_cap_keeps_priority_order(tmp_path, monkeypatch):
    monkeypatch.setattr(md, "CAP_BYTES", 1500)
    out, man = _build(tmp_path)
    assert man["total_bytes"] <= 1500
    assert man["dropped_for_cap"]
    kept = {f["path"] for f in man["files"]}
    assert "README.md" in kept
    tiers_kept = [f["tier"] for f in man["files"]]
    assert min(d["tier"] for d in man["dropped_for_cap"]) >= min(tiers_kept)


def test_cap_tiers_apply_time_keyword_to_docstrings():
    """D5 order: README; docs index; keyword doc pages (path, then heading); keyword docstring files (path, qualified
    name or docstring text); other doc pages; other docstring files."""
    assert md.tier_of("readme", "README.md", "") == 0
    assert md.tier_of("doc", "docs/index.md", "") == 1
    assert md.tier_of("doc", "docs/timestepping.md", "") == 2
    assert md.tier_of("doc", "docs/guide.md", "# Time integration\n") == 3
    assert md.tier_of("python", "pkg/core.py", "", ["pkg.core.advance"], ["Advance the solution in time."]) == 4
    assert md.tier_of("python", "pkg/solver.py", "", ["pkg.solver.f"], ["Nothing."]) == 4
    assert md.tier_of("doc", "docs/guide.md", "# Install\n") == 5
    assert md.tier_of("python", "pkg/core.py", "", ["pkg.core.f"], ["Read a mesh."]) == 6


def test_redaction_mechanism(monkeypatch):
    """D7 on a synthetic word (the real list is given only as digests)."""
    word = "zqxwv"
    monkeypatch.setattr(md, "REDACT", (("zq", 5, hashlib.sha256(word.encode()).hexdigest()),))
    got, n = md.redact("A ZqXwV credit, prefixzqxwvsuffix, and zqxw alone.")
    assert n == 2 and got == f"A {md.REDACTED} credit, prefix{md.REDACTED}suffix, and zqxw alone."
    assert md.redact("nothing here") == ("nothing here", 0)


def test_repos_table_matches_repos_md():
    rows = md.repos_table()
    assert len(rows) == 26
    assert len({r["repo"] for r in rows}) == 26


# ---------------------------------------------------------------------------------------------- check_evidence

def _claim(**ev):
    item = {"file": "docs/page.md", "lines": [3, 4], "quote": "SSPRK33 is third order", "fields": ["order"]}
    item.update(ev)
    return {"doc_evidence": [item]}


def test_check_evidence_passes():
    assert ce.check_evidence(_claim(), BUNDLE) == []
    assert ce.check_evidence(_claim(quote="  The method   SSPRK33\nis "), BUNDLE) == []
    assert ce.check_evidence({"doc_evidence": []}, BUNDLE) == []


@pytest.mark.parametrize("claim, kind", [
    ({"doc_evidence": "x"}, ce.NOT_A_LIST),
    ({"doc_evidence": ["x"]}, ce.NOT_AN_OBJECT),
    (_claim(file=None), ce.BAD_FILE),
    (_claim(file="../bundle/docs/page.md"), ce.BAD_FILE),
    (_claim(file="/etc/hostname"), ce.BAD_FILE),
    (_claim(file="MANIFEST.json"), ce.BAD_FILE),
    (_claim(file="docs/other.md"), ce.NO_FILE),
    (_claim(lines=[4, 3]), ce.BAD_LINES),
    (_claim(lines=[0, 1]), ce.BAD_LINES),
    (_claim(lines="3-4"), ce.BAD_LINES),
    (_claim(lines=[3, 6]), ce.LINES_OUT),
    (_claim(quote=""), ce.BAD_QUOTE),
    (_claim(quote="x" * 201), ce.QUOTE_TOO_LONG),
    (_claim(quote="fourth order"), ce.QUOTE_NOT_FOUND),
    (_claim(quote="Last line", lines=[3, 4]), ce.QUOTE_NOT_FOUND),
])
def test_check_evidence_problem_kinds(claim, kind):
    problems = ce.check_evidence(claim, BUNDLE)
    assert len(problems) == 1 and kind in problems[0], problems


def test_check_evidence_import_has_no_side_effects():
    """Top level holds only the docstring, imports, constants and function definitions."""
    import ast
    tree = ast.parse((R5 / "check_evidence.py").read_text())
    for st in tree.body:
        if isinstance(st, ast.Expr):
            assert isinstance(st.value, ast.Constant), ast.unparse(st)
        elif isinstance(st, ast.Assign):
            assert isinstance(st.value, (ast.Constant, ast.Tuple)), ast.unparse(st)
        else:
            assert isinstance(st, (ast.Import, ast.ImportFrom, ast.FunctionDef)), ast.unparse(st)


# ---------------------------------------------------------------------------------------------- brief and driver

def test_writer_brief_copies_15a1_and_reading_rules_verbatim():
    prereg = (ROOT / "benchmark" / "ARTIFACT_PREREG.md").read_text(encoding="utf-8").split("\n")
    start = next(i for i, l in enumerate(prereg) if l.startswith("- 15.A1 CLAIM LANGUAGE v0."))
    end = next(i for i, l in enumerate(prereg) if l.startswith("  - R5-3."))
    block = "\n".join(prereg[start:end + 1])
    brief = (R5 / "WRITER_BRIEF.md").read_text(encoding="utf-8")
    assert block in brief
    for word in ("pyGIMLi", "round 4", "round-4", "our results", "ORDER-BELOW", "CANDIDATE"):
        assert word not in brief, word


SCOPE_BULLET = (
    "Claim only a function, type or method that the package documents as its own: one its API reference or "
    "docstrings document, or one that examples import or call from the package. Do not claim a function that a "
    "tutorial, example or notebook defines itself for illustration. If the docs describe no time-stepping method the "
    "package provides, write `[]`."
)


def test_writer_brief_scope_bullet_docs_checkable():
    """The scope bullet (claim only what the package documents as its own, never a function a tutorial defines for
    illustration) is present word for word (line breaks read as spaces), sits under 'What to write' before the
    verbatim protocol passages, and does not mention the source, which writers never see."""
    brief = (R5 / "WRITER_BRIEF.md").read_text(encoding="utf-8")
    flat = " ".join(brief.split())
    assert SCOPE_BULLET in flat
    at = flat.index(SCOPE_BULLET)
    assert flat.index("## What to write") < at < flat.index("- 15.A1 CLAIM LANGUAGE v0.")
    assert "source" not in SCOPE_BULLET
    # the verbatim 15.A1 / R5-1..R5-3 block is still copied unchanged
    test_writer_brief_copies_15a1_and_reading_rules_verbatim()


def test_brief_keys_match_check_evidence():
    brief = (R5 / "WRITER_BRIEF.md").read_text(encoding="utf-8")
    for key in ('"file"', '"lines"', '"quote"', '"fields"', '"kind"', '"text"'):
        assert key in brief


def test_brief_example_claim_loads():
    """The one complete example claim in WRITER_BRIEF.md has exactly the loader's shape (schema only: its file is
    invented, so the quote check is skipped explicitly)."""
    import re
    import sys
    sys.path.insert(0, str(R5))
    import claims_v0
    brief = (R5 / "WRITER_BRIEF.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```json\n(.*?)```", brief, re.S)
    assert len(blocks) == 1
    cf = claims_v0.parse([json.loads(blocks[0])], evidence_checker=None)
    assert len(cf.claims) == 1 and cf.claims[0].doc_evidence[0].fields


def test_run_writers_refuses_bad_arguments():
    sh = shutil.which("sh")
    run = lambda *a: subprocess.run([sh, str(R5 / "run_writers.sh"), *a], cwd=ROOT, capture_output=True, text=True)
    assert run().returncode == 2
    assert run("CliMA/ClimaTimeSteppers.jl", "3").returncode == 2
    assert run("nobody/nothing", "1").returncode == 2
    # --dev: never a population repository, and only with a dev bundle
    r = run("--dev", "CliMA/ClimaTimeSteppers.jl", "1")
    assert r.returncode == 2 and "population repository" in r.stderr
    r = run("--dev", "nobody/nothing", "1")
    assert r.returncode == 2 and "no bundle" in r.stderr
    assert run("--dev", "xgcm/xgcm", "3").returncode == 2


DEV = R5 / "dev" / "docs" / "xgcm__xgcm"


@pytest.mark.skipif(not DEV.exists(), reason="dev bundle not built")
def test_dev_bundle_is_labelled_and_not_population():
    man = json.loads((DEV / "MANIFEST.json").read_text(encoding="utf-8"))
    assert man["repo"] == "xgcm/xgcm" and man["dev"] == md.DEV_LABEL
    assert man["repo"] not in {r["repo"] for r in md.repos_table()}
    on_disk = _tree_hashes(DEV)
    on_disk.pop("MANIFEST.json")
    assert on_disk == {f["path"]: f["sha256"] for f in man["files"]}
    with pytest.raises(SystemExit, match="population repository"):
        md.build_dev("/nonexistent", "CliMA/ClimaTimeSteppers.jl", "0" * 40, Path("/nonexistent"))


# ---------------------------------------------------------------------------------------------- committed bundles

DOCS = R5 / "docs"


@pytest.mark.skipif(not DOCS.exists(), reason="bundles not built yet")
def test_committed_bundles_match_their_manifests():
    rows = md.repos_table()
    assert sorted(p.name for p in DOCS.iterdir()) == sorted(md.bundle_dir_name(r["repo"]) for r in rows)
    by_repo = {r["repo"]: r for r in rows}
    for d in sorted(DOCS.iterdir()):
        man = json.loads((d / "MANIFEST.json").read_text(encoding="utf-8"))
        row = by_repo[man["repo"]]
        assert (man["commit"], man["tree_sha256"]) == (row["commit"], row["tree_sha256"])
        on_disk = _tree_hashes(d)
        on_disk.pop("MANIFEST.json")
        assert on_disk == {f["path"]: f["sha256"] for f in man["files"]}, d.name
        assert man["total_bytes"] <= md.CAP_BYTES
        for f in man["files"]:
            assert md.excluded(f["source"]) is None, f["path"]
