"""Round 7 anuga COMPUTED-TRANSCRIBED groundwork (benchmark/claims_r7/anuga_ct/): the wheel-vs-commit check, the
helper list and coverage record, and the mutation-control harness on its toy. No anuga code is transcribed or run
here; tests that need the anuga checkout / venv in the scratch area skip when it is absent (CI has none)."""
import json
import os
import shutil
import subprocess
import sys
import zipfile

import pytest

from anuga_r7_replay import RECORDED_GCC, assert_replay, live_gcc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = os.path.join(ROOT, "benchmark", "claims_r7", "anuga_ct")
sys.path.insert(0, CT)

import helpers_r7 as H  # noqa: E402
import mutation_harness as M  # noqa: E402
import wheel_check as W  # noqa: E402

SCRATCH = "/tmp/w0708/r7_anuga"
WHEEL = os.path.join(SCRATCH, "dl", W.WHEEL_NAME)
SRC = os.path.join(SCRATCH, "src")
HAVE_SCRATCH = os.path.isfile(WHEEL) and os.path.isdir(os.path.join(SRC, ".git"))
HAVE_GCC = shutil.which("gcc") is not None

TEMPLATE = '__version__ = "@VERSION@"\n__git_sha__ = "@GIT_SHA@"\n'
TREE = {
    "anuga/__init__.py": "from .mod import f\n",
    "anuga/mod.py": "def f():\n    return 1\n",
    "anuga/_version.py.in": TEMPLATE,
    "anuga/data/table.csv": "a,b\n1,2\n",
    "anuga/sub/meson.build": ("inc_dir = include_directories('../utils')\n"
                              "extra = ['helper.c']\n"
                              "py3.extension_module('foo_ext',\n  sources: ['foo_ext.pyx'] + extra,\n"
                              "  include_directories: inc_dir,\n  install: true,\n)\n"),
    "anuga/sub/foo_ext.pyx": 'cdef extern from "foo.c":\n  int foo(int n)\n',
    "anuga/sub/foo.c": '#include "math.h"\n#include "bar.h"\nint foo(int n) { return n; }\n',
    "anuga/sub/helper.c": "int helper(void) { return 0; }\n",
    "anuga/utils/bar.h": "#define BAR 1\n",
}


def make_tree(tmp_path, files):
    root = tmp_path / "tree"
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return str(root)


def make_wheel(tmp_path, overrides=None, extra=None):
    members = {k: v for k, v in TREE.items() if k.endswith((".py", ".csv"))}
    members["anuga/_version.py"] = TEMPLATE.replace("@VERSION@", "1.0").replace("@GIT_SHA@", "ab" * 20)
    members["anuga/sub/foo_ext.cpython-312-x86_64-linux-gnu.so"] = "\x7fELF not really"
    members["pkg-1.0.dist-info/RECORD"] = "x\n"
    members.update(overrides or {})
    members.update(extra or {})
    p = tmp_path / "pkg-1.0-cp312-cp312-linux_x86_64.whl"
    with zipfile.ZipFile(p, "w") as z:
        for k, v in members.items():
            z.writestr(k, v)
    return str(p)


# ---------------------------------------------------------------- wheel_check


def test_wheel_check_equal(tmp_path):
    doc = W.build(make_wheel(tmp_path), W.DirTree(make_tree(tmp_path, TREE)), "0" * 40)
    s = doc["summary"]
    assert s["python_files"] == 3 and s["python_equal"] == 2
    assert s["python_differs"] == []
    assert s["python_missing_upstream"] == ["anuga/_version.py"]
    assert s["python_missing_upstream_explained_by_template"] == ["anuga/_version.py"]
    gen = next(r for r in doc["python"] if r["path"] == "anuga/_version.py")["generated"]
    assert gen["equal_after_substitution"] and gen["values"] == {"VERSION": "1.0", "GIT_SHA": "ab" * 20}
    assert doc["build_commit"]["build_commit"] == "ab" * 20 and doc["build_commit"]["trees_equal"] is None
    assert s["data_equal"] == s["data_files"] == 1
    (so,) = doc["compiled"]
    assert so["module"] == "foo_ext" and so["meson_build"] == "anuga/sub/meson.build"
    assert [f["path"] for f in so["sources"]] == ["anuga/sub/foo.c", "anuga/sub/foo_ext.pyx", "anuga/sub/helper.c",
                                                  "anuga/utils/bar.h"]
    assert so["external_includes"] == ["math.h"]
    assert s["outside_package"] == 1
    md = W.render_md(doc)
    assert "Python files that differ: 0" in md and "anuga/utils/bar.h" in md


def test_wheel_check_one_differing_file(tmp_path):
    wheel = make_wheel(tmp_path, overrides={"anuga/mod.py": "def f():\n    return 2\n"},
                       extra={"anuga/new.py": "x = 1\n"})
    doc = W.build(wheel, W.DirTree(make_tree(tmp_path, TREE)), "0" * 40)
    s = doc["summary"]
    assert s["python_differs"] == ["anuga/mod.py"]
    assert s["python_missing_upstream"] == ["anuga/_version.py", "anuga/new.py"]
    assert s["python_missing_upstream_explained_by_template"] == ["anuga/_version.py"]
    md = W.render_md(doc)
    assert "Python files that differ: 1 (`anuga/mod.py`)" in md


def test_wheel_check_template_mismatch_is_not_explained(tmp_path):
    wheel = make_wheel(tmp_path, overrides={"anuga/_version.py": "__version__ = '1.0'\n"})
    doc = W.build(wheel, W.DirTree(make_tree(tmp_path, TREE)), "0" * 40)
    assert doc["summary"]["python_missing_upstream_explained_by_template"] == []


def test_wheel_check_git_tree(tmp_path):
    root = make_tree(tmp_path, TREE)
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    for c in (["init", "-q"], ["add", "-A"], ["-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "t"]):
        subprocess.run(["git", "-C", root, *c], check=True, env=env)
    head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with open(os.path.join(root, "anuga", "mod.py"), "w") as fh:  # the checkout is not what is read
        fh.write("changed\n")
    doc = W.build(make_wheel(tmp_path), W.GitTree(root, head), head)
    assert doc["summary"]["python_differs"] == []


def test_wheel_check_committed_render():
    assert W.main(["--check"]) == 0
    with open(W.OUT_JSON) as fh:
        doc = json.load(fh)
    s = doc["summary"]
    assert doc["record_commit"] == W.RECORD_COMMIT
    assert s["python_differs"] == [] and s["python_files"] == s["python_equal"] + len(s["python_missing_upstream"])
    assert s["python_missing_upstream"] == s["python_missing_upstream_explained_by_template"]
    assert doc["build_commit"]["trees_equal"] is True


@pytest.mark.skipif(not HAVE_SCRATCH, reason="anuga wheel / record-commit clone not in the scratch area")
def test_wheel_check_fresh_build_matches():
    assert W.main(["--check", "--wheel", WHEEL, "--tree", SRC]) == 0


# ---------------------------------------------------------------- helper list


def test_helpers_json_schema():
    with open(H.OUT_JSON) as fh:
        doc = json.load(fh)
    assert doc["coverage_build"]["compiler"] == RECORDED_GCC
    assert doc["schema"] == H.SCHEMA and doc["record_commit"] == H.RECORD_COMMIT
    keys = {"python_function", "module", "pyx", "pyx_call", "c_helper", "c_source", "called_from", "traces",
            "writes", "writes_state", "float_args_seen", "branch_arcs", "branch_lines", "lines_instrumented"}
    for h in doc["helpers"]:
        assert keys <= set(h), h["c_helper"]
        assert h["c_source"].startswith(H.C_REL + ":") and h["c_source"].count("-") == 1
        assert isinstance(h["branch_arcs"], int) and h["branch_arcs"] >= 2
        assert h["c_helper"] in H.SIGS
    state = sorted(h["c_helper"] for h in doc["helpers"] if h["writes_state"])
    assert state == ["_saxpy_centroid_values", "_update"]
    assert {h["c_helper"] for h in doc["helpers"]} >= {"_update", "_saxpy_centroid_values",
                                                       "_backup_centroid_values"}
    assert list(doc["python_state_ops"]) == [
        "anuga/abstract_2d_finite_volumes/generic_domain.py:2415 (saxpy_conserved_quantities)"]
    assert doc["python_state_ops"][next(iter(doc["python_state_ops"]))]["traces"] == [
        "trace_rk3_order1.json", "trace_rk3_order2.json"]
    cov = doc["demo_coverage"]["per_helper"]
    for name in ("_update", "_saxpy_centroid_values", "_backup_centroid_values"):
        c = cov[name]
        assert 0 <= c["branch_arcs_taken"] <= c["branch_arcs"] and c["lines_executed"] <= c["lines_instrumented"]


def test_helpers_check_against_traces():
    assert H.main(["--check"]) == 0


def test_traces_hold_no_output_values():
    # the committed traces keep only a hash of the stepped state, never its values (outcome information)
    for name, t in H.load_traces(H.TRACES).items():
        assert set(t["demo"]) == {"lambda", "dt", "y0", "y1_sha256"}, name


def test_c_function_ranges_and_pyx_wrappers():
    c = "anuga_int _a(anuga_int N,\n  double* x) {\n  if (N) {\n    x[0] = 1;\n  }\n  return 0;\n}\n\n" \
        "anuga_int _b(anuga_int N) {\n  return 0;\n}\n"
    assert H.c_function_ranges(c) == {"_a": (1, 7), "_b": (9, 11)}
    pyx = 'cdef extern from "q.c":\n  int64_t _a(keyint N, double* x) nogil\n\ndef a(object q):\n' \
          '  with nogil:\n    err = _a(N, &x[0])\n\ndef b():\n  pass\n'
    w = H.pyx_wrappers(pyx)
    assert w["a"] == {"line": 4, "calls": ["_a"], "call_line": 6} and w["b"]["calls"] == []


@pytest.mark.skipif(not (HAVE_SCRATCH and HAVE_GCC and shutil.which("gcov")), reason="needs the scratch clone + gcc")
def test_helpers_fresh_build_matches(tmp_path):
    with open(H.OUT_JSON) as fh:
        recorded = json.load(fh)
    fresh = H.build(SRC, str(tmp_path / "cov"), H.TRACES, H.DEMO_INPUTS)
    assert_replay(recorded, fresh, live_gcc(), H.dumps)


def test_helpers_replay_only_allows_package_revision():
    live = "gcc (Ubuntu 13.3.0-6ubuntu2~24.04.17) 13.3.0"

    def doc(compiler):
        return {"coverage_build": {"compiler": compiler, "commands": ["gcc"]}, "wall_seconds": 1}

    recorded = doc(RECORDED_GCC)
    with pytest.warns(UserWarning) as drift:
        assert_replay(recorded, doc(live), live, H.dumps)
    assert RECORDED_GCC in str(drift[0].message) and live in str(drift[0].message)
    with pytest.raises(AssertionError):  # wrong historical record
        assert_replay(doc(live), doc(live), live, H.dumps)
    with pytest.raises(AssertionError):  # stale fresh banner
        assert_replay(recorded, doc(RECORDED_GCC), live, H.dumps)
    for invalid in ("", live.replace("13.3.0", "13.4.0"), live.replace("24.04", "24.10"), live + " extra"):
        with pytest.raises(AssertionError):
            assert_replay(recorded, doc(invalid), invalid, H.dumps)
    with pytest.raises(AssertionError):
        assert_replay(recorded, {**doc(live), "wall_seconds": 2}, live, H.dumps)


# ---------------------------------------------------------------- mutation harness


def py_ref(src):
    return M.py_function(src, "toy_axpy", M.TOY_SIG)


def test_mutants_one_per_kind_and_all_differ():
    ms = M.mutants(M.TOY_PY)
    assert [m["kind"] for m in ms] == list(M.KINDS)
    for m in ms:
        assert m["source"] and m["source"] != M.TOY_PY
        compile(m["source"], "<m>", "exec")
    every = M.mutants(M.TOY_PY, every_site=True)
    assert sum(m["kind"] == "index" for m in every) == 3


def test_mutant_kinds_on_constants():
    src = "def h(n, x):\n    for k in range(n):\n        x[k] = 0.5 * x[k] - 2.0\n    return 0\n"
    ms = {m["kind"]: m for m in M.mutants(src)}
    assert "0.5 * x[k] - 2.0 -> 0.5 * x[k] + 2.0" in ms["sign"]["change"]
    assert "0.5 -> 1.5" in ms["coefficient"]["change"]  # a literal, not range(n) or the return value
    assert M.mutants("def h(n):\n    return n\n")[0]["source"] is None  # no site: reported, not invented


def test_harness_python_reference_catches_every_mutant():
    ref = py_ref(M.TOY_PY)
    assert M.compare(ref, py_ref(M.TOY_PY), M.TOY_INPUTS)["verdict"] == "PASS"
    assert M.compare(ref, py_ref(M.TOY_PY_EQUIV), M.TOY_INPUTS)["verdict"] == "PASS"
    for m in M.mutants(M.TOY_PY, every_site=True):
        assert M.compare(ref, py_ref(m["source"]), M.TOY_INPUTS)["verdict"] == "FAIL", m["change"]


def test_harness_bitwise_sees_signed_zero_and_raises():
    def ref(a):
        a["y"][0] = 0.0
        return 0

    def neg(a):
        a["y"][0] = -0.0
        return 0

    def boom(a):
        raise ZeroDivisionError("x")
    inp = [{"y": [1.0]}]
    assert M.compare(ref, neg, inp)["verdict"] == "FAIL"
    assert "raised ZeroDivisionError" in M.compare(ref, boom, inp)["why"]


@pytest.mark.skipif(not HAVE_GCC, reason="needs gcc")
def test_harness_c_toy_reference_passes_and_every_mutant_fails():
    doc = M.demo()
    assert doc["faithful_passes"] and doc["every_mutant_fails"]
    assert sum(r["kind"] is not None for r in doc["rows"]) == 5


@pytest.mark.skipif(not HAVE_GCC, reason="needs gcc")
def test_mutation_demo_committed_matches():
    assert M.main(["--check"]) == 0
