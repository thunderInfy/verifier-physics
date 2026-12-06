"""benchmark/adapters_r5/make_adapter_inputs.py and pack_output.py on a tiny synthetic git repository (no population
repository is read)."""
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
A5 = ROOT / "benchmark/adapters_r5"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load("make_adapter_inputs_t", A5 / "make_adapter_inputs.py")
P = _load("pack_output_t", A5 / "pack_output.py")

FILES = {
    "pkg/__init__.py": "",
    "pkg/stepper.py": "def advance(u, dt):\n    return u\n",
    "pkg/core.c": "int f(void) { return 0; }\n",
    "pkg/tests/test_stepper.py": "def test_x():\n    pass\n",
    "tests/test_top.py": "x = 1\n",
    "test/helper.jl": "x = 1\n",
    "examples/run.py": "print(1)\n",
    "docs/conf.py": "project = 'x'\n",
    "doc/api.md": "# api\n",
    "benchmark/bench.py": "pass\n",
    "Benchmarks/b.jl": "x = 1\n",
    ".github/scripts/ci.py": "pass\n",
    "README.md": "# readme\n",
    "setup.cfg": "[metadata]\n",
    "src/Pkg.jl": "module Pkg\nend\n",
    "data/mesh.msh": "1 2 3\n",
}


def make_repo(d: Path) -> str:
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_AUTHOR_DATE="2026-01-01T00:00:00Z",
               GIT_COMMITTER_DATE="2026-01-01T00:00:00Z", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    d.mkdir(parents=True)
    for p, t in FILES.items():
        (d / p).parent.mkdir(parents=True, exist_ok=True)
        (d / p).write_text(t)
    os.symlink("stepper.py", d / "pkg/link.py")
    for cmd in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "x"]):
        subprocess.run(["git", "-C", str(d), *cmd], check=True, env=env)
    return subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()


@pytest.fixture()
def repo(tmp_path):
    d = tmp_path / "clones" / "own__fake"
    return d, make_repo(d)


def test_subtree_rule(repo):
    d, commit = repo
    h, files, stats = M.read_subtree(str(d), commit)
    assert sorted(files) == ["pkg/__init__.py", "pkg/core.c", "pkg/stepper.py", "src/Pkg.jl"]
    ex = stats["excluded"]
    assert ex["directory tests/"]["files"] == 2 and ex["directory test/"]["files"] == 1
    assert ex["directory examples/"]["files"] == 1 and ex["directory docs/"]["files"] == 1
    assert ex["directory doc/"]["files"] == 1 and ex["directory benchmark/"]["files"] == 1
    assert ex["directory benchmarks/"]["files"] == 1 and ex["hidden directory"]["files"] == 1
    assert ex["not a source extension"]["files"] == 3 and ex["symbolic link"]["files"] == 1
    assert stats["tracked_blobs"] == len(FILES) + 1
    # the tree sha256 is population.py's rule R1 over every tracked file
    pop = M._population_mod()
    h2, _, _, _ = pop.read_archive(str(d.parent), "own/fake", commit, {".py"}, 1 << 62)
    assert h == h2


def test_folder_deterministic_and_manifest(repo, tmp_path):
    d, commit = repo
    h, files, _ = M.read_subtree(str(d), commit)
    fn = "Fake.Integrator(order=2) / step!"
    outs = []
    for k in (1, 2):
        out = tmp_path / f"out{k}"
        man = M.write_folder(out, "own/fake", commit, h, files, fn, ["python"])
        outs.append(out)
        assert (out / "FUNCTION.txt").read_bytes() == fn.encode()
        assert man["src_files"] == 4 and man["tree_sha256"] == h and man["record_commit"] == commit
        listed = {f["path"]: f for f in man["files"]}
        for root, _, names in os.walk(out):
            for n in names:
                rel = (Path(root) / n).relative_to(out).as_posix()
                if rel == "MANIFEST.json":
                    continue
                b = (Path(root) / n).read_bytes()
                assert listed[rel]["sha256"] == hashlib.sha256(b).hexdigest() and listed[rel]["bytes"] == len(b)
        assert set(listed) == {"src/pkg/__init__.py", "src/pkg/core.c", "src/pkg/stepper.py", "src/src/Pkg.jl",
                               "adapter_template.py", "CONTRACT.md", "pack_output.py", "FUNCTION.txt"}
        assert M.check_folder(out) == []
        text = (out / "MANIFEST.json").read_text()
        assert str(tmp_path) not in text
    a = {p.relative_to(outs[0]).as_posix(): p.read_bytes() for p in outs[0].rglob("*") if p.is_file()}
    b = {p.relative_to(outs[1]).as_posix(): p.read_bytes() for p in outs[1].rglob("*") if p.is_file()}
    assert a == b
    (outs[0] / "src/pkg/stepper.py").write_text("changed\n")
    assert M.check_folder(outs[0]) == ["src/pkg/stepper.py"]
    (outs[1] / "extra.txt").write_text("x")
    assert M.check_folder(outs[1]) == ["extra.txt"]


def test_template_languages_and_rewrite(repo, tmp_path):
    d, commit = repo
    h, files, _ = M.read_subtree(str(d), commit)
    assert M.template_languages(files) == ["julia", "python"]
    assert M.template_languages({"a.jl": b""}) == ["julia"] and M.template_languages({"a.c": b""}) == ["julia", "python"]
    man = M.write_folder(tmp_path / "jl", "own/fake", commit, h, files, "f", ["julia"])
    names = {f["path"] for f in man["files"]}
    assert "adapter_template.jl" in names and "adapter_template.py" not in names
    smoke = tmp_path / "smoke.json"
    smoke.write_text(json.dumps({"adapter_sha256": "x", "result": {"status": "fail", "traceback": "Boom\n  at x",
                                                                    "stage": "call"}}))
    tb = M.traceback_of(str(smoke))
    assert tb == "Boom\n  at x"
    man = M.write_folder(tmp_path / "rw", "own/fake", commit, h, files, "f", ["python"], traceback=tb)
    assert man["rewrite"] and (tmp_path / "rw/TRACEBACK.txt").read_text() == tb
    smoke.write_text(json.dumps({"result": {"status": "pass", "traceback": None}}))
    with pytest.raises(SystemExit):
        M.traceback_of(str(smoke))
    with pytest.raises(SystemExit):
        M.write_folder(tmp_path / "rw", "own/fake", commit, h, files, "f", ["python"])  # not empty
    with pytest.raises(SystemExit):
        M.write_folder(tmp_path / "empty_fn", "own/fake", commit, h, files, "  ", ["python"])


def test_build_refuses_tree_mismatch(repo, tmp_path, monkeypatch):
    d, commit = repo
    monkeypatch.setattr(M, "archives", lambda: {"own/fake": {"commit": commit, "tree_sha256": "0" * 64}})
    with pytest.raises(SystemExit, match="tree sha256"):
        M.build(str(d.parent), "own/fake", "f", tmp_path / "o")
    assert not (tmp_path / "o").exists()
    h, _, _ = M.read_subtree(str(d), commit)
    monkeypatch.setattr(M, "archives", lambda: {"own/fake": {"commit": commit, "tree_sha256": h}})
    man = M.build(str(d.parent), "own/fake", "f", tmp_path / "o")
    assert man["src_files"] == 4


def test_population_languages():
    langs = M.repo_languages()
    assert len(langs) == 19 and all(len(v) == 1 for v in langs.values())
    c = M.candidates_outside("vavrines/Kinetic.jl")
    assert c["in_scope"] == 2 and c["outside"] == 2


def test_excluded_dir_of():
    assert M.excluded_dir_of("pkg/Tests/sub/a.py") == "pkg/Tests"
    assert M.excluded_dir_of(".ci/a.jl") == ".ci"
    assert M.excluded_dir_of("pkg/test_x.py") is None and M.excluded_dir_of("a.py") is None
    for p in ("pkg/Tests/sub/a.py", ".ci/a.jl", "pkg/test_x.py", "x/examples/y/z.jl"):
        assert (M.excluded_dir_of(p) is None) == (M.excluded_reason(p) is None)


def test_excluded_candidates_synthetic():
    pop = {"candidates": [
        {"repo": "o/r", "in_scope": True, "qualname": "Mod.step", "path": "src/mod.py", "line": 3},
        {"repo": "o/r", "in_scope": True, "qualname": "Demo.run", "path": "examples/d/demo.py", "line": 9},
        {"repo": "o/r", "in_scope": False, "qualname": "Gone", "path": "test/g.py", "line": 1}]}
    r = M.excluded_candidates(pop)["repositories"]["o/r"]
    assert r["in_scope"] == 2 and r["outside"] == 1 and r["kept_names"] == ["Mod", "step"]
    assert r["outside_candidates"] == [{"qualname": "Demo.run", "path": "examples/d/demo.py", "line": 9,
                                        "dir": "examples"}]


def test_excluded_candidates_file_is_fresh_and_matches_subtree_sizes():
    """EXCLUDED_CANDIDATES.json is what `make_adapter_inputs.py excluded` writes from population.json, and its counts
    are SUBTREE_SIZES.json's 'cands cut' (the figures the s15 ADAPTER RULES line quotes)."""
    doc = M.excluded_candidates()
    assert M.EXCLUDED_JSON.read_text(encoding="utf-8") == M.render_excluded(doc)
    sizes = json.loads((A5 / "SUBTREE_SIZES.json").read_text())["repositories"]
    assert set(sizes) == set(doc["repositories"])
    for repo, s in sizes.items():
        r = doc["repositories"][repo]
        assert (r["outside"], r["in_scope"]) == (s["candidates"]["outside"], s["candidates"]["in_scope"]), repo
        assert sorted({c["path"] for c in r["outside_candidates"]}) == s["candidates"]["outside_paths"], repo
    got = {k: (doc["repositories"][k]["outside"], doc["repositories"][k]["in_scope"])
           for k in ("vavrines/Kinetic.jl", "GeoscienceAustralia/anuga_core", "trixi-framework/Trixi.jl")}
    assert got == {"vavrines/Kinetic.jl": (2, 2), "GeoscienceAustralia/anuga_core": (85, 111),
                   "trixi-framework/Trixi.jl": (46, 205)}


def test_templates_are_neutral():
    """The templates and the contract name no repository, package or scheme of the population."""
    arch = json.loads((ROOT / "benchmark/stepmap/population_archives.json").read_text())["archives"]
    names = {r.split("/")[1].removesuffix(".jl").lower() for r in arch} | {r.split("/")[0].lower() for r in arch}
    words = names | {"ssprk", "rk4", "heun", "carpenter", "kennedy", "rungekutta", "lsrk", "2n", "3sstar"}
    for f in (A5 / "templates/adapter_template.py", A5 / "templates/adapter_template.jl", A5 / "CONTRACT.md",
              A5 / "ADAPTER_WRITER_BRIEF.md", A5 / "REWRITE_BRIEF.md"):
        low = f.read_text().lower()
        import re
        toks = set(re.findall(r"[a-z0-9_]+", low))
        assert not (toks & words), (f.name, toks & words)


# ------------------------------------------------------------------ pack_output.py

def _res(**kw):
    r = {"schema": P.SCHEMA, "function": "F", "status": "RESOLVED", "reason": None,
         "step_site": {"path": "pkg/stepper.py", "line": 2}, "language": "python",
         "call_path": [{"path": "pkg/stepper.py", "line": 1, "what": "def advance"}],
         "adapter_file": "adapter.py", "no_adapter_reason": None, "contract": "state",
         "choices": [{"what": "resolution", "value": "pkg/stepper.py:2", "cite": "pkg/stepper.py:1",
                      "why_not_forced": "only one candidate"}], "notes": None}
    r.update(kw)
    return r


def test_pack_rules(repo, tmp_path):
    d, commit = repo
    h, files, _ = M.read_subtree(str(d), commit)
    inp = tmp_path / "in"
    M.write_folder(inp, "own/fake", commit, h, files, "F", ["python"])
    src = str(inp / "src")
    assert P.problems(_res(), "F", src, "x") == []
    assert P.problems(_res(), "G", src, "x") == ["function must be FUNCTION.txt verbatim"]
    assert any("past the end" in p for p in P.problems(_res(step_site={"path": "pkg/stepper.py", "line": 9}),
                                                         "F", src, "x"))
    assert any("not a file" in p for p in P.problems(_res(step_site={"path": "pkg/nope.py", "line": 1}),
                                                       "F", src, "x"))
    assert any("missing" in p for p in P.problems(_res(), "F", src, None))
    assert any("resolution" in p for p in P.problems(_res(choices=[]), "F", src, "x"))
    nr = _res(status="NOT REACHED", reason="no such API", step_site=None, language=None, adapter_file=None,
              contract=None, call_path=[], choices=[])
    assert P.problems(nr, "F", src, None) == []
    assert P.problems({**nr, "reason": ""}, "F", src, None) == ["NOT REACHED needs a non-empty reason"]
    assert any("no adapter file" in p for p in P.problems(nr, "F", src, "x"))
    comp = _res(step_site={"path": "pkg/core.c", "line": 1}, language="c", adapter_file=None,
                no_adapter_reason="compiled", contract=None)
    assert P.problems(comp, "F", src, None) == []
    assert P.problems({**comp, "language": "julia"}, "F", src, None) != []
    nofix = _res(adapter_file=None, no_adapter_reason="no fixed-dt entry", contract=None)
    assert P.problems(nofix, "F", src, None) == []
    assert any("keys differ" in p for p in P.problems({**_res(), "order": 3}, "F", src, "x"))
    # pack end to end, from a work folder
    work = tmp_path / "work"
    work.mkdir()
    (work / "resolution.json").write_text(json.dumps(_res()))
    (work / "adapter.py").write_text("CONTRACT = 'state'\n")
    assert P.pack(str(inp), str(work), str(work / "adapter_r5.json")) == []
    doc = json.loads((work / "adapter_r5.json").read_text())
    assert doc["adapter"]["source"] == "CONTRACT = 'state'\n" and doc["resolution"]["status"] == "RESOLVED"
    assert doc["inputs_manifest_sha256"] == hashlib.sha256((inp / "MANIFEST.json").read_bytes()).hexdigest()
    (work / "resolution.json").write_text(json.dumps(_res(contract="both")))
    os.remove(work / "adapter_r5.json")
    assert P.pack(str(inp), str(work), str(work / "adapter_r5.json")) != []
    assert not (work / "adapter_r5.json").exists()
