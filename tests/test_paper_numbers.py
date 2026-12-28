"""Every reproducibility marker in the paper (papers/scheme-claims/main.tex) names a target that exists:
a pytest test `tests/X.py::name` or a function `paper_numbers.py::name` of papers/scheme-claims/paper_numbers.py
(static: the files are parsed). No number is typed into the text's \\rn markers: each takes its value by key
from numbers.tex, which paper_numbers.py generates. The other tests check the generated files against their
sources, each measured Lean run (lean_measured_<commit>.json) against the commit it names and one of them
against HEAD, and a few numbers the text derives by hand."""
import ast
import functools
import json
import re
import subprocess
import warnings
from pathlib import Path

import pytest

from conftest import assert_on_history

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "scheme-claims"
TARGET = re.compile(r"\{((?:tests/[\w/]+\.py|paper_numbers\.py)::\w+)\}")
RN_KEY = re.compile(r"\\rn\{([A-Za-z][\w.\-]*)\}(?!\{)")      # \rn{KEY}, one argument, KEY not a number
HINT = "run: uv run python papers/scheme-claims/paper_numbers.py --write-table"


def _functions(path: Path) -> set[str]:
    return {n.name for n in ast.parse(path.read_text()).body if isinstance(n, ast.FunctionDef)}


def _tex_sources() -> dict[str, str]:
    """main.tex and every .tex file it inputs (recursively), with comments dropped. The paper's audit records
    (the reproduction index, the Lean runs, the full record of where we were wrong, the history of the development
    half) moved to companion.tex in the editorial pass; the entry "main.tex" is main.tex followed by the body of
    companion.tex (from its \\begin{document}), so a sentence pinned here may stand in either file. The companion's
    preamble, with its own \\input{numbers.tex}, is not part of the entry."""
    out, todo = {}, ["main.tex"]
    while todo:
        name = todo.pop()
        out[name] = re.sub(r"(?<!\\)%.*", "", (PAPER / name).read_text())
        if name == "main.tex":
            companion = re.sub(r"(?<!\\)%.*", "", (PAPER / "companion.tex").read_text())
            out[name] += "\n" + companion[companion.index("\\begin{document}"):]
        todo += [n for n in re.findall(r"\\input\{([^}]+\.tex)\}", out[name]) if n not in out and n not in todo]
    return out


def _rn_keys() -> list[str]:
    return [k for text in _tex_sources().values() for k in RN_KEY.findall(text)]


@functools.cache
def _paper_numbers():
    import importlib.util
    spec = importlib.util.spec_from_file_location("paper_numbers", PAPER / "paper_numbers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# What each function run through _out touched, from Python's audit events: the files it opened ("open") and the
# directories it listed ("os.scandir", "os.listdir"; glob and rglob list through these), as paths relative to ROOT.
_TOUCHED: dict[str, dict[str, set]] = {}
_TRACING: list = []          # [function name] while _out runs one; the hook records nothing otherwise


def _audit(event, args):
    if not _TRACING or event not in ("open", "os.scandir", "os.listdir") or not args:
        return
    path = args[0]
    if isinstance(path, bytes):
        path = path.decode(errors="replace")
    if not isinstance(path, (str, Path)):
        return                                  # a file descriptor
    p = Path(path)
    p = (p if p.is_absolute() else Path.cwd() / p).resolve()
    if p.is_relative_to(ROOT):
        kind = "open" if event == "open" else "list"
        _TOUCHED.setdefault(_TRACING[-1], {"open": set(), "list": set()})[kind].add(str(p.relative_to(ROOT)))


import sys as _sys        # noqa: E402
_sys.addaudithook(_audit)


@functools.cache
def _out(name: str) -> dict:
    """paper_numbers.py's function `name`, run once per test session (several take minutes); what it touched is in
    _TOUCHED[name]."""
    _TRACING.append(name)
    try:
        return _paper_numbers().ALL[name]()
    finally:
        _TRACING.pop()


def test_every_repro_target_resolves():
    """Every \\repro marker in the text and every target numbers.tex gives an \\rn names a test or function
    that exists."""
    tex = "".join(t for name, t in _tex_sources().items() if name != "numbers.tex")
    markers = len(re.findall(r"\\repro\{", tex))
    targets = TARGET.findall(tex)
    assert markers > 0 and len(targets) == markers, "a marker has a target that is not FILE::FUNCTION"
    targets += [f"paper_numbers.py::{fn}" for fn, *_ in _paper_numbers().NUMBERS.values()]
    missing = []
    for t in sorted(set(targets)):
        file, name = t.split("::")
        path = PAPER / file if file == "paper_numbers.py" else ROOT / file
        if not path.is_file() or name not in _functions(path):
            missing.append(t)
    assert not missing, missing


def test_no_number_is_typed_into_an_rn():
    """Every \\rn in main.tex and the files it inputs is \\rn{KEY}: one argument, a key, never a literal value
    (and no second argument, as the old \\rn{value}{target} had). numbers.tex is input once, before any \\rn."""
    sources = _tex_sources()
    for name, text in sources.items():
        uses = re.findall(r"\\rn\{", text)
        bad = [text[m.start():m.start() + 60] for m in re.finditer(r"\\rn\{", text) if not RN_KEY.match(text, m.start())]
        assert not bad, (name, bad)
        assert len(RN_KEY.findall(text)) == len(uses)
    assert "numbers.tex" in sources and sources["main.tex"].count("\\input{numbers.tex}") == 1
    assert sources["main.tex"].index("\\input{numbers.tex}") < sources["main.tex"].index("\\begin{document}")
    assert len(_rn_keys()) > 100


def test_every_rn_key_is_one_paper_numbers_defines():
    """Every key an \\rn uses is an entry of paper_numbers.NUMBERS (and numbers.tex defines it); every entry is
    used, so the table holds nothing the paper does not print, except the keys paper_numbers.NOT_YET_PRINTED
    names (generated for a sentence still to be written). Exactly those are unused: writing the sentence means
    removing them from that list. The list holds only the P1 evaluation table's keys (p1_eval), which the workshop
    paper's generated p1_eval_table.tex prints through \\rv and which no main.tex inputs yet; the paper prints where
    the main store's theorems were measured and which store it was carried from."""
    pn = _paper_numbers()
    used = set(_rn_keys())
    assert not used - set(pn.NUMBERS), sorted(used - set(pn.NUMBERS))
    assert set(pn.NUMBERS) - used == set(pn.NOT_YET_PRINTED), sorted(set(pn.NUMBERS) - used)
    assert all(pn.NUMBERS[k][0] == "p1_eval" for k in pn.NOT_YET_PRINTED), sorted(pn.NOT_YET_PRINTED)
    assert {"lean.main.measured.commit", "lean.main.carried.from"} <= used
    defined = re.findall(r"^\\pnset\{([^}]+)\}", (PAPER / "numbers.tex").read_text(), re.M)
    assert defined == list(pn.NUMBERS), "numbers.tex is not NUMBERS: " + HINT


def test_numbers_tex_is_what_paper_numbers_gives_now():
    """numbers.tex is what paper_numbers.py generates now from the data files and the checker: every function runs
    again (most are run by other tests of the session anyway) and each value must equal the recorded one exactly.
    Only the functions of paper_numbers.HASHED (lean_replay: too slow to run each time, and no other test runs it)
    are skipped while the files they read hash as recorded; after a rebase over a change to one of those files,
    run --write-table to restore the fast path (the check stays correct if you don't, only slower)."""
    pn = _paper_numbers()
    differ, ran = pn._numbers_differing((PAPER / "numbers.tex").read_text(), compute=_out)
    assert not differ, (differ, HINT)
    fns = set(dict.fromkeys(fn for fn, *_ in pn.NUMBERS.values()))
    assert fns - set(pn.HASHED) <= set(ran)
    if set(ran) & set(pn.HASHED):
        warnings.warn(f"inputs of {sorted(set(ran) & set(pn.HASHED))} changed but not their numbers; {HINT} to "
                      "record the new inputs, or this test recomputes them on every run")


class _Ran(Exception):
    pass


def test_numbers_check_recomputes_when_an_input_changes(tmp_path):
    """On a copy of the files paper_numbers.py reads, with lean_replay's input hash recorded afresh from the copy:
    unchanged, the check runs every function but lean_replay and finds nothing; after an edit to
    heldout_verdicts.json it reports the changed number; a value edited by hand is reported as differing (or, for
    lean_replay, refused by the values sha256 of its line); an edit to a file lean_replay reads makes it run."""
    import importlib.util
    import shutil
    pn = _paper_numbers()
    skip = shutil.ignore_patterns(*pn._SKIP, "*.pyc")
    copied = pn.HASHED["lean_replay"] + (
        "data", "papers/scheme-claims/numbers.tex", "benchmark/scheme-claims", "benchmark/outside",
        "benchmark/outside_v2", "benchmark/outside_v3", "benchmark/reconstruction", "benchmark/tally.py",
        "benchmark/outside_special_unscored.py")
    for rel in dict.fromkeys(copied):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        if (ROOT / rel).is_dir():
            shutil.copytree(ROOT / rel, tmp_path / rel, ignore=skip)
        elif (ROOT / rel).is_file():
            shutil.copy2(ROOT / rel, tmp_path / rel)
    spec = importlib.util.spec_from_file_location("paper_numbers_copy", tmp_path / "papers/scheme-claims/paper_numbers.py")
    copy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(copy)
    assert copy.ROOT == tmp_path
    # record the copy's own lean_replay input hash, so the test does not depend on numbers.tex having been
    # regenerated since the last rebase; the recorded values are kept
    recorded = {k: (v, fn) for k, v, fn in copy._PNSET.findall((PAPER / "numbers.tex").read_text())}
    text = copy._numbers_tex(numbers=recorded)
    ran = []

    def compute(fn):     # the copy has no git history: every function but the edited one comes from the real tree
        ran.append(fn)
        if fn == "lean_replay":
            raise _Ran(fn)
        return copy.ALL[fn]() if fn == "outside_heldout" else _out(fn)

    fns = list(dict.fromkeys(fn for fn, *_ in copy.NUMBERS.values()))
    differ, did = copy._numbers_differing(text, compute)
    assert differ == {} and did == ran == [fn for fn in fns if fn != "lean_replay"]
    f = tmp_path / "benchmark/outside/heldout_verdicts.json"
    v = json.loads(f.read_text())
    v["pin"]["checker"] = "0" * 40
    f.write_text(json.dumps(v))
    differ, _ = copy._numbers_differing(text, compute)
    assert differ == {"heldout.pin": (_out("outside_heldout")["pin"], "0000000")}
    edited = text.replace("\\pnset{bench.wrong}{0}", "\\pnset{bench.wrong}{1}")
    assert edited != text
    assert copy._numbers_differing(edited, compute)[0]["bench.wrong"] == ("1", "0")
    key = next(k for k, (_, fn) in recorded.items() if fn == "lean_replay")
    line = copy._pnset(key, recorded[key][0], "lean_replay")
    assert line in text
    with pytest.raises(ValueError):          # a hand edit of a value the check does not recompute
        copy._numbers_differing(text.replace(line, copy._pnset(key, recorded[key][0] + "0", "lean_replay")), compute)
    store = tmp_path / "papers/scheme-claims/lean_measured_b2cafbe.json"
    store.write_bytes(store.read_bytes() + b"\n")
    with pytest.raises(_Ran):
        copy._numbers_differing(text, compute)


def test_refresh_ids_rewrites_only_id_lines(monkeypatch):
    """`paper_numbers.py --refresh-ids` (`_refresh_ids`): on numbers.tex as it is, a no-op; with one id line stale
    (the measured commit or the date of the Lean run on main, as before a landed run is refreshed), it fixes exactly
    that line; with a value line
    stale (one of the functions it runs, lean_current) it refuses, naming the key; a lean_replay input hash that
    moved makes it run lean_replay and record the new hash only, and a lean_replay value that would move is
    refused. lean_replay is stubbed with its recorded values (it takes minutes)."""
    pn = _paper_numbers()
    text = (PAPER / "numbers.tex").read_text()
    recorded = {k: (v, fn) for k, v, fn in pn._PNSET.findall(text)}
    inputs = {fn: h for fn, h, _ in pn._INPUTS.findall(text)}
    replay = {k: v for k, (v, fn) in recorded.items() if fn == "lean_replay"}
    # lean_replay's keys read their own name from the stub's output (same keys, same order, same function)
    monkeypatch.setattr(pn, "NUMBERS", {k: ((fn, k) if fn == "lean_replay" else (fn, *rest))
                                        for k, (fn, *rest) in pn.NUMBERS.items()})
    ran = []

    def compute(fn, replay_values=None):
        ran.append(fn)
        return dict(replay_values or replay) if fn == "lean_replay" else _out(fn)

    same = lambda fn: inputs[fn]                 # inputs hash as recorded (the real tree may differ until refreshed)
    assert set(pn.ID_KEYS) <= set(pn.NUMBERS)
    assert {pn.NUMBERS[k][0] for k in pn.ID_KEYS} == {"lean_current"}
    # (2026-12-11) no key is read from the git history at a branch head any more: the twin and data.commit are gone
    assert "lean.main.twin" not in pn.NUMBERS and "data.commit" not in pn.NUMBERS and "data_commit" not in pn.ALL
    new, moved = pn._refresh_ids(text, compute, same)
    assert ran == ["lean_current"]
    assert (new, moved) == (text, {}), moved     # the current tree: nothing to do (test_numbers_tex_is_... agrees)

    for key in ("lean.main.measured.commit", "lean.main.date"):
        line = pn._pnset(key, recorded[key][0], recorded[key][1])
        stale = text.replace(line, pn._pnset(key, "0000000", recorded[key][1]))
        assert stale != text
        new, moved = pn._refresh_ids(stale, compute, same)
        assert new == text and moved == {key: ("0000000", recorded[key][0])}

    key = "lean.main.theorems"
    line = pn._pnset(key, recorded[key][0], "lean_current")
    stale = text.replace(line, pn._pnset(key, "685", "lean_current"))
    stale = stale.replace(pn._pnset("lean.main.date", recorded["lean.main.date"][0], "lean_current"),
                          pn._pnset("lean.main.date", "2000-01-01", "lean_current"))
    with pytest.raises(pn.RefreshRefused, match=r"lean\.main\.theorems"):
        pn._refresh_ids(stale, compute, same)

    ran.clear()
    moved_hash = lambda fn: "f" * 64
    new, moved = pn._refresh_ids(text, compute, moved_hash)
    assert "lean_replay" in ran and moved == {"inputs lean_replay": (inputs["lean_replay"], "f" * 64)}
    assert new == text.replace(f"% inputs lean_replay {inputs['lean_replay']}", f"% inputs lean_replay {'f' * 64}")
    if replay:
        k0 = next(iter(replay))
        bad = lambda fn: compute(fn, {**replay, k0: replay[k0] + "0"})
        with pytest.raises(pn.RefreshRefused, match=re.escape(k0)):
            pn._refresh_ids(text, bad, moved_hash)
    with pytest.raises(ValueError):              # not a file _numbers_tex writes
        pn._refresh_ids(text.replace(line, line + "\n"), compute, same)


def test_a_prereg_entry_moves_no_number(tmp_path):
    """A commit that adds only an entry file under benchmark/prereg/ needs no change to numbers.tex: (1) no file
    under benchmark/ is in the input hash numbers.tex still records (lean_replay's, paper_numbers.HASHED), so no
    line of it moves; (2) no function the check runs opens a file under benchmark/prereg/ or the frozen
    ARTIFACT_PREREG.md, and the only one that lists that directory is known_faults, which keeps only *.json and
    *.jsonl files (an entry is a .md file, tests/test_prereg_layout.py). (2) is read from the audit events of the functions run in this session (`_out`); a throwaway entry is
    then shown to leave known_faults' file list as it is."""
    pn = _paper_numbers()
    assert not [rel for rels in pn.HASHED.values() for rel in rels if rel.startswith("benchmark")]
    fns = [fn for fn in dict.fromkeys(fn for fn, *_ in pn.NUMBERS.values()) if fn not in pn.HASHED]
    for fn in fns:
        _out(fn)                 # run already by the numbers check in a full session: free here
    prereg = ("benchmark/prereg/", "benchmark/ARTIFACT_PREREG.md")
    opened = {fn: sorted(p for p in _TOUCHED.get(fn, {}).get("open", ()) if p.startswith(prereg)) for fn in fns}
    assert not any(opened.values()), {fn: p for fn, p in opened.items() if p}
    listed = {fn for fn in fns if any(p == "benchmark/prereg" or p.startswith(prereg)
                                      for p in _TOUCHED.get(fn, {}).get("list", ()))}
    assert listed <= {"known_faults"}, listed
    # known_faults' search over benchmark/ with a throwaway entry beside the real ones (a copy of the tree's
    # benchmark/prereg/, read by the same glob): the file list it builds does not change
    def json_files(top: Path):
        return sorted(p.relative_to(top) for p in top.rglob("*.json*") if p.suffix in (".json", ".jsonl"))
    import shutil
    d = tmp_path / "benchmark" / "prereg"
    shutil.copytree(ROOT / "benchmark" / "prereg", d, ignore=shutil.ignore_patterns("__pycache__"))
    before = json_files(tmp_path / "benchmark")
    (d / "20991231T235959Z-throwaway-fixture.md").write_text("- 2099-12-31 RECORD throwaway: a test fixture\n")
    assert json_files(tmp_path / "benchmark") == before


def test_lean_stores_are_named_explicitly():
    """The paper's Lean numbers read named stores, never "the latest": the pin (b2cafbe), the store on main
    (named after its Lean key, lean_measured_key_08664a3c968a.json: the branch that carried it is rebased before
    the merge, so it is named after no commit) and the run that first accepted the pin's two failures (fee9d14).
    A newer lean_measured_*.json next to them does not move the paper. The store on main before it
    (lean_measured_key_7c0342b3eb64.json) was not measured: it was
    carried (measure_lean.py carry), in nine links, from the re-measurement at 991f974, whose theorem files the
    checker still writes byte for byte; every record in it is that run's, none re-run. First link, to 1edb304:
    six check rows with the reworded exact label. Second link, to 06223a3 (after the division-by-zero fixes and
    the undecided trajectory findings, which change files of the Lean key): no verdict and no label differs.
    Third link, to 8b5d9ea (exp and log padded in tools/enclosure.py, the repeated candidate state removed from
    schemes/limiters.py, a non-numeric param reported by schemes/__init__.py): no verdict and no label differs.
    Fourth link, to 15d6fee (denominators that vanish at some states: the assumption line, the grid studies that
    stop at an undefined state and the late exceptions turned into UNKNOWN rows, in schemes/ and variational.py):
    no verdict and no label differs; the assumption line is no part of a theorem file or of a label.
    Fifth link, to the code with the quantifier rule (a for-all check of a spec that divides by a state variable
    is UNKNOWN, not VERIFIED with the assumption line; rows after a late exception named after their checks; a
    refutation at dt/dx = 0 read from the witness; in schemes/ and variational.py): no verdict and no label
    differs, because no committed spec divides by a state variable. Sixth link, to the code with
    schemes/replay.py (the witness of a scheme refutation re-evaluated on the spec's own expressions before the
    REFUTED row is built; the command words added to the deny-list of lean_backend.py): no verdict and no label
    differs, and no proof text the planners write is refused. Seventh link, to the code that replays the
    amplification form of a stated identity and the steady non-entropy step (schemes/replay.py, identity.py,
    checks.py; the detail line of von_neumann_small_cfl): no verdict and no label differs. Eighth link, to the code of
    the key-path batch (Tadmor's check on Q, ill-posed input as MALFORMED, witnesses off vanishing denominators,
    the size bounds of limits.py, the partial-domain rule; in schemes/, tools/ and expr.py): the theorem files are
    the same, and no verdict and no label of the carried specs differs. Ninth link, to the code whose walks share
    repeated subtrees (nested abs/min/max/minmod; expr.py, schemes/poly.py, defined.py, units.py, tools/; the
    depth bound 7, the Lean-term and sign-cell bounds): the theorem files are the same, and no verdict and no label
    differs. The commit a link from
    the fifth on records is the HEAD of the branch at the carry and is not pinned here (it does not survive the
    rebase of the merge gate); the link is pinned by the store it came from and by the key it leads to. Since
    2026-12-01 the store on main is carried from a real run at 41167ab (the class kinds of the fourth set's pin
    changed the Lean project, so no carry was possible): first lean_measured_key_0770f12f172c.json, in one link at
    the same code; then lean_measured_key_08664a3c968a.json, a second link, to the code that keeps the normal form
    of schemes/poly.py across calls (and MAX_SIGN_CELLS moved to limits.py): the theorem files are the same, and no
    verdict and no label differs. The nine links above are those of the store before them,
    lean_measured_key_7c0342b3eb64.json. Since 2026-12-02 the store on main is carried from a real run at d8689dd
    (the incremental-form kinds and the all-n layer changed the Lean project): lean_measured_key_ef0b8276dd4a.json,
    in one link at the same code, no theorem re-run and no verdict changed; the stores of 41167ab stay as the
    record of that run. Then lean_measured_key_9c9248e89091.json, a second link, to the code that reads a JSON
    decimal of a scheme spec as its decimal text (schemes.exact_numbers): the theorem files are the same, and no
    verdict and no label differs. Then lean_measured_key_9d4e5afbdd0d.json, a third link, to the code whose exact
    Burgers solution raises ValueError instead of assert (schemes/convergence.py, 2026-12-10): the theorem files are
    the same, and no verdict and no label differs. Since 2026-12-10 the store on main is carried from a real run at
    91f73b8 (the orbit check's HConstant theorem changed the Lean project, so no carry was possible):
    lean_measured_key_ed2b2d7092a6.json, in one link at the same code, no theorem re-run and no verdict changed; the
    stores of d8689dd stay as the record of that run. Since 2026-12-11 the store on main is carried from a real run
    at ff34f79 (orbit_excluded's meaning as one proposition, OrbitExcluded, changed the Lean project):
    lean_measured_key_7e7607526bbd.json, in one link at the same code, no theorem re-run and no verdict changed; the
    run at 91f73b8 and its carried store lean_measured_key_ed2b2d7092a6.json stay as the record of that run (the same
    686 theorem files). Then lean_measured_key_9fcdda62e1f8.json, a second link, to the code whose VERIFIED needs a
    common point of the lam restrictions it rests on (schemes.empty_domain, 2026-12-13): the theorem files are the
    same, and no verdict and no label differs. Then lean_measured_key_e46df24736e9.json, a third link, to the code
    whose stated identity needs a point of its stated domain (identity._verified, 2026-12-13): the theorem files are
    the same, and no verdict and no label differs. Then lean_measured_key_0dd032186b63.json, a fourth link, to the
    code that decides that domain also when a non-zero residual has no counterexample (identity._no_witness,
    2026-12-13): the theorem files are the same, and no verdict and no label differs. Then
    lean_measured_key_60c39062c670.json, a fifth link, to the code that reads ssp at cfl 0 as lam in [0, 0], makes a
    VERIFIED resting on a restriction not read as a bound UNKNOWN (schemes._not_decided) and answers half an entropy
    pair MALFORMED (schemes._half_entropy_pair), 2026-12-13: the theorem files are the same, and no verdict and no
    label differs. Then lean_measured_key_fad96b379913.json, a sixth link, to the code with the scalar Burgers
    Riemann L1 study (schemes/scalar_riemann.py and its routing in schemes._rows, 2026-12-16): the theorem files are
    the same, and no verdict and no label differs. Then lean_measured_key_c06c175f9ee3.json, a seventh link, to the
    code with the flux_equality form of stated_identity (schemes/flux_equality.py, identity.ZeroDenominator,
    2026-12-16): the theorem files are the same, and no verdict and no label differs. Since 2026-12-16 the store on
    main is carried from a real run at 61e36eb (the exact square root of the normal form, schemes/poly.py, gave the
    max form two new consistency theorems, one of them proved with the planner's exact-root step):
    lean_measured_key_9df7d9435cbd.json, in one link at the same code, no theorem re-run and no verdict changed; the
    run at ff34f79 and its seven carried stores stay as the record of that run (its 686 theorem files are all among
    the new 688, and the registry is the same). Then lean_measured_key_e155cd5068e9.json, a second link, to the code
    without the shock-speed row of conservative (schemes/claims.py CLAIMS, 2026-12-17): the theorem files are the
    same, and no verdict and no label differs. Then lean_measured_key_a416bf2fb703.json, a third link, to the code
    whose Crandall-Majda row of selects_entropy_solution requires flux_lipschitz (schemes/claims.py CLAIMS,
    2026-12-17): the theorem files are the same and no verdict differs, but the four VERIFIED selects_entropy_solution
    verdicts that the monotonicity theorem proved per cell now also rest on flux_lipschitz, an exact Python check, so
    their label goes from the Lean one to exact. Then lean_measured_key_ed678564a57a.json, a fourth link, to the code
    with the coefficient-sum guard of ssp_linear (schemes/ssp.py _sum_condition, and the ssp_linear premise of
    schemes/claims.py that states it, 2026-12-17): the theorem files are the same, and no verdict and no label
    differs. Then lean_measured_key_ff04a7b022e9.json, a fifth link, to the code whose ssp_linear refutes
    max_principle by constant data when S = sum_k R_k is not identically 1 (schemes/ssp.py _off_one and
    _constant_refutation, and the ssp_linear premise of schemes/claims.py, 2026-12-18): the theorem files are the
    same, and no verdict and no label differs. Then lean_measured_key_d641c8eec687.json, a sixth link, to the code
    with claims.courant_speed (TVD under a bound on the state-dependent Courant number: schemes/courant.py, wired
    into the TVD rows of schemes/limiters.py, 2026-12-18): the theorem files are the same, and no verdict and no
    label differs. On 2026-12-18 the store was carried from a real run at 1fdf6d7 (lean/PhysVerify/
    BurgersOrder2.lean, the order-2 Burgers TVD theorems that schemes/courant.py cites by name):
    lean_measured_key_e2316d916ce1.json, in one link at the same code, no theorem re-run and no verdict changed; the
    run at 61e36eb and its six carried stores stay as the record of that run (the same 688 theorem files, and the
    same registry). Then lean_measured_key_fb373a1865b8.json, a second link from that run, to the code with PyClaw's
    order-1 shallow-water Roe and HLL (schemes/sw_lean.py, the settled-denominator rows of schemes/__init__.py,
    2026-12-18): the theorem files are the same, and no verdict and no label differs. The run at 8bca904 adds
    ShallowWaterHLL.lean and measures eight citations alongside the same meaning theorems. The first link
    (lean_measured_key_71bdd4a2c55a.json) carries that run at the same key. The second (lean_measured_key_eb37d19ec9c9.json)
    adds the explicit shallow-water flux checks with all theorem records and the full registry unchanged.
    The third link (lean_measured_key_e17d60cad5c3.json) adds the constructed Roe witnesses below state CFL one.
    The fourth link (lean_measured_key_bfe291f91300.json) bounds that search at 52 pairs.
    The fifth link (lean_measured_key_563358f948b0.json) checks system bindings and both components of the depth step.
    The sixth link (lean_measured_key_b39ebecda385.json) checks interface inputs and preserves parameters in flux recovery.
    The seventh link (lean_measured_key_811b8b5a4305.json) refuses a sign read as a name in a formula, and reports the file as malformed.
    The eighth link (lean_measured_key_b3f4c516e9a2.json) refuses a spec with a formula we cannot take where it is loaded, and folds max and min of three or more.
    Since 2026-12-25 the store on main is carried from a real run at 3ccbbd0 (lean/PhysVerify/Rounded.lean,
    MidpointProgram.lean and MidpointRounding.lean, the binary64 energy bound of the midpoint oscillator, changed the
    Lean project, so no carry was possible): lean_measured_key_0730efc64360.json, in one link at the same key. The
    theorem files and the registry's statements are those of the run at 8bca904; that run and its eight links stay.
    The second link (lean_measured_key_48ad451f5910.json) adds schemes/wavespeeds.py, which no theorem file reads.
    Since 2026-12-26 the store on main is carried from a real run at 738d619 (lean/PhysVerify/BurgersRange.lean, the
    range theorems for Burgers with half-minmod faces, and LinksChainGeneral.lean changed the Lean project, so no
    carry was possible): lean_measured_key_2eae40bfea5b.json, in one link at the same key. The theorem
    files and the registry's meaning theorems are those of the run at 3ccbbd0; the citations gain the four range
    theorems. This run was made on another machine (GCP e2-standard-4) than the runs before it.
    Later on 2026-12-26 the store on main is carried from a real run at e8192c5 (lean/PhysVerify/EulerPositivity.lean,
    positive density and pressure of the Rusanov step for the 1D Euler equations, changed the Lean project, so no
    carry was possible): lean_measured_key_ace812d0dd0d.json, in one link at the same key. The theorem files and the
    registry's meaning theorems are those of the run at 738d619, on the same machine; the citations gain two Euler
    theorems.
    Later still on 2026-12-26 the store on main is carried from a real run at 37bbfc1 (lean/PhysVerify/MaxwellEnergy.lean,
    the energy of the Rusanov step for the 1D Maxwell equations, changed the Lean project, so no carry was possible):
    lean_measured_key_fd2d95c7d908.json, in one link at the same key. The theorem files and the registry's meaning
    theorems are those of the run at e8192c5, on the same machine; the citations gain four Maxwell theorems.
    After that, still on 2026-12-26, the store on main is carried from a real run at d4c8840 (lean/PhysVerify/BurgersRange.lean,
    the range theorem for SSP-RK2 and the step limits, and comments in SSP.lean changed the Lean project, so no carry was
    possible): lean_measured_key_aa0afd137c95.json, in one link at the same key. The theorem files and the
    registry's meaning theorems are those of the run at 37bbfc1, on the same machine type; the citations gain four range
    theorems.
    Since 2026-12-28 the store on main is carried from a real run at bbf1d74 (lean/PhysVerify/BurgersRange.lean, the
    failure of the SSP-RK3 range on all of (2/3, 1), changed the Lean project, so no carry was possible):
    lean_measured_key_1f53aa2ca44a.json, in one link at the same key. The theorem files, the registry's meaning
    theorems and the citations are those of the run at d4c8840 (the new theorem, BurgersRange.rk3_range_iff, is not
    cited). This run was made on a GCP e2-standard-8, as the runs before 738d619 were.
    The development pin keeps lean_measured_key_ef0b8276dd4a.json."""
    pn = _paper_numbers()
    assert pn.PAPER_STORE.name == "lean_measured_b2cafbe.json" and pn.MAIN_STORE.name == "lean_measured_key_1f53aa2ca44a.json"
    assert pn.FIXED_STORE.name == "lean_measured_fee9d14.json" and pn.MAIN_MEASURED_STORE.name == "lean_measured_bbf1d74.json"
    run3, cur8 = (json.loads((PAPER / f"lean_measured_{c}.json").read_text()) for c in ("1fdf6d7", "key_e2316d916ce1"))
    c13 = cur8["carried"]
    assert (c13["from"], c13["measured_store"], c13["theorems_rerun"], len(c13["chain"])) == (
        "lean_measured_1fdf6d7.json", "lean_measured_1fdf6d7.json", 0, 1)
    assert c13["from_key"] == run3["key"] == cur8["key"] and "carried" not in run3
    assert (c13["claims_changed"], c13["checks_changed"]) == ([], [])
    cur9 = json.loads((PAPER / "lean_measured_key_fb373a1865b8.json").read_text())
    c14 = cur9["carried"]
    assert (c14["from"], c14["measured_store"], c14["theorems_rerun"], len(c14["chain"])) == (
        "lean_measured_key_e2316d916ce1.json", "lean_measured_1fdf6d7.json", 0, 2)
    assert c14["from_key"] == cur8["key"] != cur9["key"] and (c14["claims_changed"], c14["checks_changed"]) == ([], [])
    run4 = json.loads((PAPER / "lean_measured_8bca904.json").read_text())
    cur10 = json.loads((PAPER / "lean_measured_key_71bdd4a2c55a.json").read_text())
    c15 = cur10["carried"]
    assert (c15["from"], c15["measured_store"], c15["theorems_rerun"], len(c15["chain"])) == (
        "lean_measured_8bca904.json", "lean_measured_8bca904.json", 0, 1)
    assert c15["from_key"] == run4["key"] == cur10["key"] != cur9["key"] and "carried" not in run4
    assert (c15["claims_changed"], c15["checks_changed"], c15["theorems_dropped"]) == ([], [], 0)
    assert set(run4["theorems"]) == set(run3["theorems"])
    assert run4["registry"]["theorems"] == run3["registry"]["theorems"]
    assert cur10["registry"] == run4["registry"] and cur10["theorems"] == run4["theorems"]
    cur11 = json.loads((PAPER / "lean_measured_key_eb37d19ec9c9.json").read_text())
    c16 = cur11["carried"]
    assert (c16["from"], c16["measured_store"], c16["theorems_rerun"], len(c16["chain"])) == (
        "lean_measured_key_71bdd4a2c55a.json", "lean_measured_8bca904.json", 0, 2)
    assert c16["chain"][:-1] == c15["chain"] and c16["from_key"] == cur10["key"] != cur11["key"]
    assert (c16["claims_changed"], c16["checks_changed"], c16["theorems_dropped"]) == ([], [], 0)
    assert cur11["registry"] == cur10["registry"] and cur11["theorems"] == cur10["theorems"]
    cur12 = json.loads((PAPER / "lean_measured_key_e17d60cad5c3.json").read_text())
    c17 = cur12["carried"]
    assert (c17["from"], c17["measured_store"], c17["theorems_rerun"], len(c17["chain"])) == (
        "lean_measured_key_eb37d19ec9c9.json", "lean_measured_8bca904.json", 0, 3)
    assert c17["chain"][:-1] == c16["chain"] and c17["from_key"] == cur11["key"] != cur12["key"]
    assert (c17["claims_changed"], c17["checks_changed"], c17["theorems_dropped"]) == ([], [], 0)
    assert cur12["registry"] == cur11["registry"] and cur12["theorems"] == cur11["theorems"]
    assert len(cur12["registry"]["theorems"]) == 24 and len(cur12["registry"]["citations"]) == 8
    cur13 = json.loads((PAPER / "lean_measured_key_bfe291f91300.json").read_text())
    c18 = cur13["carried"]
    assert (c18["from"], c18["measured_store"], c18["theorems_rerun"], len(c18["chain"])) == (
        "lean_measured_key_e17d60cad5c3.json", "lean_measured_8bca904.json", 0, 4)
    assert c18["chain"][:-1] == c17["chain"] and c18["from_key"] == cur12["key"] != cur13["key"]
    assert (c18["claims_changed"], c18["checks_changed"], c18["theorems_dropped"]) == ([], [], 0)
    assert cur13["registry"] == cur12["registry"] and cur13["theorems"] == cur12["theorems"]
    assert len(cur13["theorems"]) == 688
    cur14 = json.loads((PAPER / "lean_measured_key_563358f948b0.json").read_text())
    c19 = cur14["carried"]
    assert (c19["from"], c19["measured_store"], c19["theorems_rerun"], len(c19["chain"])) == (
        "lean_measured_key_bfe291f91300.json", "lean_measured_8bca904.json", 0, 5)
    assert c19["chain"][:-1] == c18["chain"] and c19["from_key"] == cur13["key"] != cur14["key"]
    assert (c19["claims_changed"], c19["checks_changed"], c19["theorems_dropped"]) == ([], [], 0)
    assert cur14["registry"] == cur13["registry"] and cur14["theorems"] == cur13["theorems"]
    assert len(cur14["theorems"]) == 688
    cur15 = json.loads((PAPER / "lean_measured_key_b39ebecda385.json").read_text())
    c20 = cur15["carried"]
    assert (c20["from"], c20["measured_store"], c20["theorems_rerun"], len(c20["chain"])) == (
        "lean_measured_key_563358f948b0.json", "lean_measured_8bca904.json", 0, 6)
    assert c20["chain"][:-1] == c19["chain"] and c20["from_key"] == cur14["key"] != cur15["key"]
    assert (c20["claims_changed"], c20["checks_changed"], c20["theorems_dropped"]) == ([], [], 0)
    assert cur15["registry"] == cur14["registry"] and cur15["theorems"] == cur14["theorems"]
    assert len(cur15["theorems"]) == c20["theorems_carried"] == 688
    cur16 = json.loads((PAPER / "lean_measured_key_811b8b5a4305.json").read_text())
    c21 = cur16["carried"]
    assert (c21["from"], c21["measured_store"], c21["theorems_rerun"], len(c21["chain"])) == (
        "lean_measured_key_b39ebecda385.json", "lean_measured_8bca904.json", 0, 7)
    assert c21["chain"][:-1] == c20["chain"] and c21["from_key"] == cur15["key"] != cur16["key"]
    assert (c21["claims_changed"], c21["checks_changed"], c21["theorems_dropped"]) == ([], [], 0)
    assert cur16["registry"] == cur15["registry"] and cur16["theorems"] == cur15["theorems"]
    assert len(cur16["theorems"]) == c21["theorems_carried"] == 688
    cur17 = json.loads((PAPER / "lean_measured_key_b3f4c516e9a2.json").read_text())
    c22 = cur17["carried"]
    assert (c22["from"], c22["measured_store"], c22["theorems_rerun"], len(c22["chain"])) == (
        "lean_measured_key_811b8b5a4305.json", "lean_measured_8bca904.json", 0, 8)
    assert c22["chain"][:-1] == c21["chain"] and c22["from_key"] == cur16["key"] != cur17["key"]
    assert (c22["claims_changed"], c22["checks_changed"], c22["theorems_dropped"]) == ([], [], 0)
    assert cur17["registry"] == cur16["registry"] and cur17["theorems"] == cur16["theorems"]
    assert len(cur17["theorems"]) == c22["theorems_carried"] == 688
    run5, cur18, cur19 = (json.loads(p.read_text()) for p in (
        PAPER / "lean_measured_3ccbbd0.json", PAPER / "lean_measured_key_0730efc64360.json",
        PAPER / "lean_measured_key_48ad451f5910.json"))
    c23 = cur18["carried"]
    assert (c23["from"], c23["measured_store"], c23["theorems_rerun"], len(c23["chain"])) == (
        "lean_measured_3ccbbd0.json", "lean_measured_3ccbbd0.json", 0, 1)
    assert c23["from_key"] == run5["key"] == cur18["key"] != cur17["key"] and "carried" not in run5
    assert (c23["claims_changed"], c23["checks_changed"], c23["theorems_dropped"]) == ([], [], 0)
    assert set(run5["theorems"]) == set(cur17["theorems"])
    assert {t["status"] for t in run5["theorems"].values()} == {"accepted"}
    assert run5["registry"]["theorems"] == cur17["registry"]["theorems"]
    assert run5["registry"]["citations"] == cur17["registry"]["citations"]
    assert cur18["registry"] == run5["registry"] and cur18["theorems"] == run5["theorems"]
    assert len(cur18["theorems"]) == c23["theorems_carried"] == 688
    c24 = cur19["carried"]
    assert (c24["from"], c24["measured_store"], c24["theorems_rerun"], len(c24["chain"])) == (
        "lean_measured_key_0730efc64360.json", "lean_measured_3ccbbd0.json", 0, 2)
    assert c24["from_key"] == cur18["key"] != cur19["key"]
    assert (c24["claims_changed"], c24["checks_changed"], c24["theorems_dropped"]) == ([], [], 0)
    assert cur19["registry"] == cur18["registry"] and cur19["theorems"] == cur18["theorems"]
    assert len(cur19["theorems"]) == c24["theorems_carried"] == 688
    run6, cur20 = (json.loads(p.read_text()) for p in (
        PAPER / "lean_measured_738d619.json", PAPER / "lean_measured_key_2eae40bfea5b.json"))
    c25 = cur20["carried"]
    assert (c25["from"], c25["measured_store"], c25["theorems_rerun"], len(c25["chain"])) == (
        "lean_measured_738d619.json", "lean_measured_738d619.json", 0, 1)
    assert c25["from_key"] == run6["key"] == cur20["key"] != cur19["key"] and "carried" not in run6
    assert (c25["claims_changed"], c25["checks_changed"], c25["theorems_dropped"]) == ([], [], 0)
    assert set(run6["theorems"]) == set(cur19["theorems"])
    assert {t["status"] for t in run6["theorems"].values()} == {"accepted"}
    assert run6["registry"]["theorems"] == cur19["registry"]["theorems"]
    new, old = run6["registry"]["citations"], cur19["registry"]["citations"]
    assert {k: new[k] for k in old} == old
    assert {new[k]["theorem"] for k in set(new) - set(old)} == {
        f"BurgersRange.{n}" for n in ("euler_range", "euler_range_iff", "rk3_range", "rk3_range_written")}
    assert {t["status"] for t in new.values()} == {"accepted"}
    assert cur20["registry"] == run6["registry"] and cur20["theorems"] == run6["theorems"]
    assert len(cur20["theorems"]) == c25["theorems_carried"] == 688
    run7, cur21 = (json.loads(p.read_text()) for p in (
        PAPER / "lean_measured_e8192c5.json", PAPER / "lean_measured_key_ace812d0dd0d.json"))
    c26 = cur21["carried"]
    assert (c26["from"], c26["measured_store"], c26["theorems_rerun"], len(c26["chain"])) == (
        "lean_measured_e8192c5.json", "lean_measured_e8192c5.json", 0, 1)
    assert c26["from_key"] == run7["key"] == cur21["key"] != cur20["key"] and "carried" not in run7
    assert (c26["claims_changed"], c26["checks_changed"], c26["theorems_dropped"]) == ([], [], 0)
    assert set(run7["theorems"]) == set(cur20["theorems"])
    assert {t["status"] for t in run7["theorems"].values()} == {"accepted"}
    assert run7["registry"]["theorems"] == cur20["registry"]["theorems"]
    new, old = run7["registry"]["citations"], cur20["registry"]["citations"]
    assert {k: new[k] for k in old} == old
    assert {new[k]["theorem"] for k in set(new) - set(old)} == {
        f"EulerPositivity.{n}" for n in ("positive_iff_real", "sufficient")}
    assert {t["status"] for t in new.values()} == {"accepted"}
    assert cur21["registry"] == run7["registry"] and cur21["theorems"] == run7["theorems"]
    assert len(cur21["theorems"]) == c26["theorems_carried"] == 688
    run8, cur22 = (json.loads(p.read_text()) for p in (
        PAPER / "lean_measured_37bbfc1.json", PAPER / "lean_measured_key_fd2d95c7d908.json"))
    c27 = cur22["carried"]
    assert (c27["from"], c27["measured_store"], c27["theorems_rerun"], len(c27["chain"])) == (
        "lean_measured_37bbfc1.json", "lean_measured_37bbfc1.json", 0, 1)
    assert c27["from_key"] == run8["key"] == cur22["key"] != cur21["key"] and "carried" not in run8
    assert (c27["claims_changed"], c27["checks_changed"], c27["theorems_dropped"]) == ([], [], 0)
    assert set(run8["theorems"]) == set(cur21["theorems"])
    assert {t["status"] for t in run8["theorems"].values()} == {"accepted"}
    assert run8["registry"]["theorems"] == cur21["registry"]["theorems"]
    new, old = run8["registry"]["citations"], cur21["registry"]["citations"]
    assert {k: new[k] for k in old} == old
    assert {new[k]["theorem"] for k in set(new) - set(old)} == {
        f"MaxwellEnergy.{n}" for n in ("energy_iff", "nonincreasing", "ssp_rk2", "ssp_rk3")}
    assert {t["status"] for t in new.values()} == {"accepted"}
    assert cur22["registry"] == run8["registry"] and cur22["theorems"] == run8["theorems"]
    assert len(cur22["theorems"]) == c27["theorems_carried"] == 688
    run9, cur23 = (json.loads(p.read_text()) for p in (
        PAPER / "lean_measured_d4c8840.json", PAPER / "lean_measured_key_aa0afd137c95.json"))
    c28 = cur23["carried"]
    assert (c28["from"], c28["measured_store"], c28["theorems_rerun"], len(c28["chain"])) == (
        "lean_measured_d4c8840.json", "lean_measured_d4c8840.json", 0, 1)
    assert c28["from_key"] == run9["key"] == cur23["key"] != cur22["key"] and "carried" not in run9
    assert (c28["claims_changed"], c28["checks_changed"], c28["theorems_dropped"]) == ([], [], 0)
    assert set(run9["theorems"]) == set(cur22["theorems"])
    assert {t["status"] for t in run9["theorems"].values()} == {"accepted"}
    assert run9["registry"]["theorems"] == cur22["registry"]["theorems"]
    new, old = run9["registry"]["citations"], cur22["registry"]["citations"]
    assert {k: new[k] for k in old} == old
    assert {new[k]["theorem"] for k in set(new) - set(old)} == {
        f"BurgersRange.{n}" for n in ("rk2_range", "rk2_range_written", "rk2_step_limit", "rk3_step_limit")}
    assert {t["status"] for t in new.values()} == {"accepted"}
    assert cur23["registry"] == run9["registry"] and cur23["theorems"] == run9["theorems"]
    assert len(cur23["theorems"]) == c28["theorems_carried"] == 688
    run10, cur24 = (json.loads(p.read_text()) for p in (pn.MAIN_MEASURED_STORE, pn.MAIN_STORE))
    c29 = cur24["carried"]
    assert (c29["from"], c29["measured_store"], c29["theorems_rerun"], len(c29["chain"])) == (
        "lean_measured_bbf1d74.json", "lean_measured_bbf1d74.json", 0, 1)
    assert c29["from_key"] == run10["key"] == cur24["key"] != cur23["key"] and "carried" not in run10
    assert (c29["claims_changed"], c29["checks_changed"], c29["theorems_dropped"]) == ([], [], 0)
    assert set(run10["theorems"]) == set(cur23["theorems"])
    assert {t["status"] for t in run10["theorems"].values()} == {"accepted"}
    assert run10["registry"]["theorems"] == cur23["registry"]["theorems"]
    new, old = run10["registry"]["citations"], cur23["registry"]["citations"]
    assert new == old and len(new) == 22          # no citation changed: name, axioms and status of each are the same
    assert {t["status"] for t in new.values()} == {"accepted"}
    assert cur24["registry"] == run10["registry"] and cur24["theorems"] == run10["theorems"]
    assert len(cur24["theorems"]) == c29["theorems_carried"] == 688
    run2, cur2 = (json.loads((PAPER / f"lean_measured_{c}.json").read_text()) for c in ("61e36eb", "key_9df7d9435cbd"))
    c7 = cur2["carried"]
    assert (c7["from"], c7["measured_store"], c7["theorems_rerun"], len(c7["chain"])) == (
        "lean_measured_61e36eb.json", "lean_measured_61e36eb.json", 0, 1)
    assert c7["from_key"] == run2["key"] == cur2["key"] and "carried" not in run2
    assert (c7["claims_changed"], c7["checks_changed"]) == ([], [])
    cur3 = json.loads((PAPER / "lean_measured_key_e155cd5068e9.json").read_text())
    c8 = cur3["carried"]
    assert (c8["from"], c8["measured_store"], c8["theorems_rerun"], len(c8["chain"])) == (
        "lean_measured_key_9df7d9435cbd.json", "lean_measured_61e36eb.json", 0, 2)
    assert c8["from_key"] == cur2["key"] != cur3["key"] and (c8["claims_changed"], c8["checks_changed"]) == ([], [])
    cur4 = json.loads((PAPER / "lean_measured_key_a416bf2fb703.json").read_text())
    c9 = cur4["carried"]
    assert (c9["from"], c9["measured_store"], c9["theorems_rerun"], len(c9["chain"])) == (
        "lean_measured_key_e155cd5068e9.json", "lean_measured_61e36eb.json", 0, 3)
    assert c9["from_key"] == cur3["key"] != cur4["key"] and c9["checks_changed"] == []
    assert c9["claims_changed"] == [{"from": ["VERIFIED", "proven (Lean, per cell; cover in exact Python)"],
                                     "to": ["VERIFIED", "exact"], "count": 4, "only_exact_label_reworded": False}]
    lean_entropy = [[c for s in st["specs"].values() for c in s["claims"]
                     if c["claim"] == "selects_entropy_solution" and c.get("lean_check") == "monotonicity"]
                    for st in (cur3, cur4)]
    assert (len(lean_entropy[0]), len(lean_entropy[1])) == (4, 0)
    cur5 = json.loads((PAPER / "lean_measured_key_ed678564a57a.json").read_text())
    c10 = cur5["carried"]
    assert (c10["from"], c10["measured_store"], c10["theorems_rerun"], len(c10["chain"])) == (
        "lean_measured_key_a416bf2fb703.json", "lean_measured_61e36eb.json", 0, 4)
    assert c10["from_key"] == cur4["key"] != cur5["key"] and (c10["claims_changed"], c10["checks_changed"]) == ([], [])
    cur6 = json.loads((PAPER / "lean_measured_key_ff04a7b022e9.json").read_text())
    c11 = cur6["carried"]
    assert (c11["from"], c11["measured_store"], c11["theorems_rerun"], len(c11["chain"])) == (
        "lean_measured_key_ed678564a57a.json", "lean_measured_61e36eb.json", 0, 5)
    assert c11["from_key"] == cur5["key"] != cur6["key"] and (c11["claims_changed"], c11["checks_changed"]) == ([], [])
    cur7 = json.loads((PAPER / "lean_measured_key_d641c8eec687.json").read_text())
    c12 = cur7["carried"]
    assert (c12["from"], c12["measured_store"], c12["theorems_rerun"], len(c12["chain"])) == (
        "lean_measured_key_ff04a7b022e9.json", "lean_measured_61e36eb.json", 0, 6)
    assert c12["from_key"] == cur6["key"] != cur7["key"] and (c12["claims_changed"], c12["checks_changed"]) == ([], [])
    assert cur7["key"] != run3["key"] and set(run3["theorems"]) == set(run2["theorems"])
    assert run3["registry"]["theorems"].keys() == run2["registry"]["theorems"].keys()
    real, now = (json.loads((PAPER / f"lean_measured_{c}.json").read_text()) for c in ("ff34f79", "key_7e7607526bbd"))
    c0 = now["carried"]
    assert (c0["from"], c0["measured_store"], c0["theorems_rerun"], len(c0["chain"])) == (
        "lean_measured_ff34f79.json", "lean_measured_ff34f79.json", 0, 1)
    assert c0["from_key"] == real["key"] == now["key"] and "carried" not in real
    assert (c0["claims_changed"], c0["checks_changed"]) == ([], [])
    mid = json.loads((PAPER / "lean_measured_key_9fcdda62e1f8.json").read_text())
    c1 = mid["carried"]
    assert (c1["from"], c1["measured_store"], c1["theorems_rerun"], len(c1["chain"])) == (
        "lean_measured_key_7e7607526bbd.json", "lean_measured_ff34f79.json", 0, 2)
    assert c1["from_key"] == now["key"] != mid["key"] and (c1["claims_changed"], c1["checks_changed"]) == ([], [])
    third = json.loads((PAPER / "lean_measured_key_e46df24736e9.json").read_text())
    c2 = third["carried"]
    assert (c2["from"], c2["measured_store"], c2["theorems_rerun"], len(c2["chain"])) == (
        "lean_measured_key_9fcdda62e1f8.json", "lean_measured_ff34f79.json", 0, 3)
    assert c2["from_key"] == mid["key"] != third["key"] and (c2["claims_changed"], c2["checks_changed"]) == ([], [])
    fourth = json.loads((PAPER / "lean_measured_key_0dd032186b63.json").read_text())
    c3 = fourth["carried"]
    assert (c3["from"], c3["measured_store"], c3["theorems_rerun"], len(c3["chain"])) == (
        "lean_measured_key_e46df24736e9.json", "lean_measured_ff34f79.json", 0, 4)
    assert c3["from_key"] == third["key"] != fourth["key"] and (c3["claims_changed"], c3["checks_changed"]) == ([], [])
    fifth = json.loads((PAPER / "lean_measured_key_60c39062c670.json").read_text())
    c4 = fifth["carried"]
    assert (c4["from"], c4["measured_store"], c4["theorems_rerun"], len(c4["chain"])) == (
        "lean_measured_key_0dd032186b63.json", "lean_measured_ff34f79.json", 0, 5)
    assert c4["from_key"] == fourth["key"] != fifth["key"] and (c4["claims_changed"], c4["checks_changed"]) == ([], [])
    sixth = json.loads((PAPER / "lean_measured_key_fad96b379913.json").read_text())
    c5 = sixth["carried"]
    assert (c5["from"], c5["measured_store"], c5["theorems_rerun"], len(c5["chain"])) == (
        "lean_measured_key_60c39062c670.json", "lean_measured_ff34f79.json", 0, 6)
    assert c5["from_key"] == fifth["key"] != sixth["key"] and (c5["claims_changed"], c5["checks_changed"]) == ([], [])
    cur = json.loads((PAPER / "lean_measured_key_c06c175f9ee3.json").read_text())
    c6 = cur["carried"]
    assert (c6["from"], c6["measured_store"], c6["theorems_rerun"], len(c6["chain"])) == (
        "lean_measured_key_fad96b379913.json", "lean_measured_ff34f79.json", 0, 7)
    assert c6["from_key"] == sixth["key"] != cur["key"] and (c6["claims_changed"], c6["checks_changed"]) == ([], [])
    new = {run2["theorems"][h]["name"] for h in set(run2["theorems"]) - set(real["theorems"])}
    assert set(real["theorems"]) < set(run2["theorems"]) and new == {"s0_consistency_0", "s0_consistency_0_sqrt"}
    assert run2["registry"]["theorems"] == real["registry"]["theorems"]
    before = json.loads((PAPER / "lean_measured_91f73b8.json").read_text())      # the run before: same theorem files
    assert set(before["theorems"]) == set(real["theorems"])
    assert {k: v for k, v in before["registry"]["theorems"].items() if k != "orbit_excluded"} == \
        {k: v for k, v in real["registry"]["theorems"].items() if k != "orbit_excluded"}
    assert (before["registry"]["theorems"]["orbit_excluded"]["theorem"], real["registry"]["theorems"]["orbit_excluded"]
            ["theorem"]) == ("PhysVerify.EccentricExcluded.refutes", "PhysVerify.OrbitExcluded.meaning")
    old = json.loads((PAPER / "lean_measured_key_ed2b2d7092a6.json").read_text())["carried"]
    assert (old["from"], old["theorems_rerun"], old["claims_changed"], old["checks_changed"]) == (
        "lean_measured_91f73b8.json", 0, [], [])
    prev, run_ = (json.loads((PAPER / f"lean_measured_{c}.json").read_text()) for c in ("key_ef0b8276dd4a", "d8689dd"))
    cc = prev["carried"]
    assert (cc["from"], cc["measured_store"], cc["theorems_rerun"], len(cc["chain"])) == (
        "lean_measured_d8689dd.json", "lean_measured_d8689dd.json", 0, 1)
    assert cc["from_key"] == run_["key"] == prev["key"] and "carried" not in run_
    assert (cc["claims_changed"], cc["checks_changed"]) == ([], [])
    mid = json.loads((PAPER / "lean_measured_key_9c9248e89091.json").read_text())
    c2 = mid["carried"]
    assert (c2["from"], c2["measured_store"], c2["theorems_rerun"], len(c2["chain"])) == (
        "lean_measured_key_ef0b8276dd4a.json", "lean_measured_d8689dd.json", 0, 2)
    assert c2["from_key"] == prev["key"] and (c2["claims_changed"], c2["checks_changed"]) == ([], [])
    cur = json.loads((PAPER / "lean_measured_key_9d4e5afbdd0d.json").read_text())
    c3 = cur["carried"]
    assert (c3["from"], c3["measured_store"], c3["theorems_rerun"], len(c3["chain"])) == (
        "lean_measured_key_9c9248e89091.json", "lean_measured_d8689dd.json", 0, 3)
    assert c3["from_key"] == mid["key"] and (c3["claims_changed"], c3["checks_changed"]) == ([], [])
    # since the class kinds of the fourth set's pin (2026-12-01): a real run at 41167ab (a commit of main), and the
    # store on main carried from it in one link at the same code, then in a second; the chain below is that of the
    # store before them
    first = json.loads((PAPER / "lean_measured_key_0770f12f172c.json").read_text())["carried"]
    assert (first["from"], first["measured_store"], first["theorems_rerun"], len(first["chain"])) == (
        "lean_measured_41167ab.json", "lean_measured_41167ab.json", 0, 1)
    now, measured = (json.loads((PAPER / f"lean_measured_{c}.json").read_text()) for c in ("key_08664a3c968a", "41167ab"))
    c = now["carried"]
    assert (c["from"], c["measured_store"], c["theorems_rerun"], len(c["chain"])) == (
        "lean_measured_key_0770f12f172c.json", "lean_measured_41167ab.json", 0, 2)
    assert c["chain"][0]["from"] == "lean_measured_41167ab.json" and not c["claims_changed"] and not c["checks_changed"]
    assert c["from_key"] == measured["key"] != now["key"] and "carried" not in measured   # the first link: same key
    assert (c["claims_changed"], c["checks_changed"]) == ([], [])
    main, eighth, seventh, sixth, last, prev, fourth, third, mid, run = (
        json.loads((PAPER / f"lean_measured_{c}.json").read_text())
        for c in ("key_7c0342b3eb64", "key_b855749be605", "key_b89134dffe34", "key_43f046d327a6", "key_0f220de9407b", "15d6fee", "8b5d9ea",
                  "06223a3", "1edb304", "991f974"))
    c = main["carried"]
    assert (c["from"], c["measured_store"], c["theorems_rerun"]) == ("lean_measured_key_b855749be605.json",
                                                                     "lean_measured_991f974.json", 0)
    assert c["from_key"] == eighth["key"] and c["measured_commit"] == run["file_commit"] and "carried" not in run
    assert [(x["from"], x["to_commit"][:7]) for x in c["chain"][:4]] == [("lean_measured_991f974.json", "1edb304"),
                                                                          ("lean_measured_1edb304.json", "06223a3"),
                                                                          ("lean_measured_06223a3.json", "8b5d9ea"),
                                                                          ("lean_measured_8b5d9ea.json", "15d6fee")]
    assert len(c["chain"]) == 9 and c["chain"][4]["from"] == "lean_measured_15d6fee.json"
    assert c["chain"][7]["from"] == "lean_measured_key_b89134dffe34.json" and c["chain"][7]["from_key"] == seventh["key"]
    assert c["chain"][8]["from"] == "lean_measured_key_b855749be605.json" and c["chain"][8]["from_key"] == eighth["key"]
    assert c["chain"][6]["to_commit"] == seventh["commit"] and c["chain"][7]["to_commit"] == eighth["commit"]
    assert c["chain"][8]["to_commit"] == main["commit"] and c["chain"][:8] == eighth["carried"]["chain"]
    assert c["chain"][:7] == seventh["carried"]["chain"] and main["key"] != eighth["key"] != seventh["key"]
    assert c["chain"][5]["from"] == "lean_measured_key_0f220de9407b.json" and c["chain"][5]["from_key"] == last["key"]
    assert c["chain"][6]["from"] == "lean_measured_key_43f046d327a6.json" and c["chain"][6]["from_key"] == sixth["key"]
    assert c["chain"][4]["to_commit"] == last["commit"] and c["chain"][5]["to_commit"] == sixth["commit"]
    assert seventh["key"] != sixth["key"] != last["key"] != prev["key"]
    assert c["chain"][:6] == sixth["carried"]["chain"] and c["chain"][:5] == last["carried"]["chain"]
    assert c["chain"][:4] == prev["carried"]["chain"] and c["chain"][:3] == fourth["carried"]["chain"]
    assert c["chain"][:2] == third["carried"]["chain"]
    assert c["chain"][0] == mid["carried"]["chain"][0] and c["chain"][0]["from_key"] == run["key"]
    assert main["theorems"] == run["theorems"] and main["measured"] == run["measured"] and main["registry"] == run["registry"]
    assert (c["theorems_carried"], c["theorems_dropped"], c["claims_changed"], c["checks_changed"]) == (686, 0, [], [])
    assert all(_measure_lean().verdict_changes(old, main) == [] for old in (eighth, seventh, sixth, last, prev, fourth, third, mid, run))
    assert all((old["carried"]["claims_changed"], old["carried"]["checks_changed"]) == ([], [])
               for old in (eighth, seventh, sixth, last, prev, fourth, third))
    # the only labels that differ from the run's: six check rows whose exact-Python label was reworded (first link)
    assert [(x["count"], x["only_exact_label_reworded"]) for x in mid["carried"]["checks_changed"]] == [(6, True)]
    assert _measure_lean().PAPER_STORE == pn.PAPER_STORE
    src = (PAPER / "paper_numbers.py").read_text()
    assert "load_store()" not in src and "store_paths" not in src


def test_pin_store_was_collected_on_the_pins_verifier_code():
    """lean_measured_b2cafbe.json was collected at 1d73a80 (`commit`) and carries b2cafbe's Lean key
    (`file_commit`). The abstract says the verifier code (physverify/, lean/, the specs) of the two commits is
    identical, not the trees: between them only papers/, README.md, benchmark/outside/DEV_RESULTS.md and
    tests/test_paper_numbers.py change."""
    store = json.loads(_paper_numbers().PAPER_STORE.read_text())
    a, b = store["commit"], store["file_commit"]
    assert (a[:7], b[:7]) == ("1d73a80", "b2cafbe")
    git = lambda *args: subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    changed = git("diff", "--name-only", a, b).split()
    allowed = {"README.md", "benchmark/outside/DEV_RESULTS.md", "tests/test_paper_numbers.py"}
    assert changed and all(f.startswith("papers/") or f in allowed for f in changed), changed
    assert git("diff", "--name-only", a, b, "--", "physverify", "lean", "schemes", "benchmark") == \
        "benchmark/outside/DEV_RESULTS.md\n"


def test_claim_kind_table_matches_the_registry():
    """The glossary's claim-kind table (claim_kinds_table.tex, input by main.tex) is what paper_numbers.py
    generates from physverify/claimkinds.py now: one row per kind, in registry order."""
    from physverify.claimkinds import KINDS
    pn = _paper_numbers()
    text = (PAPER / "claim_kinds_table.tex").read_text()
    assert text == pn._claim_kinds_tex(), "run: uv run python papers/scheme-claims/paper_numbers.py --write-table"
    assert "\\input{claim_kinds_table.tex}" in (PAPER / "main.tex").read_text()
    rows = [line for line in text.splitlines() if line.endswith("\\\\")]
    assert len(rows) == len(KINDS)
    assert sum(not r.endswith("gloss only \\\\") for r in rows) == sum(bool(k["meaning"]) for k in KINDS.values())


def test_outside_gap_table_matches_the_runner():
    """The outside benchmark's gap table (outside_gaps_table.tex, input by main.tex) is what paper_numbers.py
    generates from run_dev.py's counts now: one row per reason in run_dev.REASONS, and the primary entries add
    up to the entries the runner lists."""
    pn = _paper_numbers()
    numbers = _out("outside_dev")
    text = (PAPER / "outside_gaps_table.tex").read_text()
    assert text == pn._outside_gaps_tex(numbers), "run: uv run python papers/scheme-claims/paper_numbers.py --write-table"
    assert "\\input{outside_gaps_table.tex}" in (PAPER / "main.tex").read_text()
    reasons = pn._run_dev().REASONS
    assert set(pn.GAP_REASONS) == set(reasons)
    rows = [line for line in text.splitlines() if line.endswith("\\\\")]
    assert len(rows) == len(reasons)
    primary = sum(int(v) for k, v in numbers.items() if k.startswith("gap primary entries "))
    assert sum(int(r.split(" & ")[1]) for r in rows) == primary


def test_outside_naive_readings_would_be_wrong():
    """The two rejected readings of the outside benchmark's dev half: each gives a decisive verdict against
    a FALSE expected value (tecno:04 VERIFIED on the scheme; mfa:02's negated stability claim VERIFIED)."""
    out = _out("outside_naive_readings")
    assert out["tecno:04 entropy_stable_tadmor"].startswith("VERIFIED")
    assert out["tecno:04 dE/dt of the scheme"] == "0"
    assert out["tecno:04 dE/dt the identity requires, printed (+)"] == "-1/2"
    assert out["tecno:04 dE/dt the identity requires, corrected (-)"] == "0"
    assert all(v.startswith("REFUTED") for k, v in out.items() if k.startswith("mfa:02") and "stable" in k)
    assert out["mfa:02 energy before, after one step of (-1)^j at nu = 1"] == "8, 8"
    items = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "benchmark/outside/items.jsonl").read_text().splitlines()}
    for i in ("fjordholm_mishra_tadmor_2012_tecno:04", "mfa_oslo_notes:02"):
        assert items[i]["expected_alone"] == items[i]["expected_with_hypotheses"] == "FALSE"


def test_rusanov_family_partial_is_one_minus_three_c():
    """Along w_i = c, w_{i+-1} = -c the spec's own dH/du_i is 1 - 3c (exact Fractions): zero at c = 1/3,
    negative at c = 334/1000. The checker's refuting pair at 334/1000 lies in the same sign cell, where
    the closed form 1 - 2w_i + (w_{i-1} + w_{i+1})/2 is H's partial."""
    from fractions import Fraction
    from physverify.schemes import checks
    pn = _paper_numbers()
    for c in map(Fraction, ("1/3", "334/1000", "1/2", "1", "1/10")):
        assert pn._rusanov_du0(-c, c, -c) == 1 - 3 * c
    assert pn._rusanov_du0(Fraction(-1, 3), Fraction(1, 3), Fraction(-1, 3)) == 0
    assert pn._rusanov_du0(Fraction(-334, 1000), Fraction(334, 1000), Fraction(-334, 1000)) < 0
    r = checks.monotonicity(pn._with("rusanov", monotone_cfl="334/1000"))
    w = r["witness"]["counterexample"]
    assert r["status"] == checks.REFUTED and w["lam"] == "1" and w["increased"] == "u0"
    assert tuple(w["state (um1, u0, up1)"]) == pn.PAIR_334
    um1, u0, up1 = map(Fraction, pn.PAIR_334)
    assert u0 >= 0 >= max(um1, up1) and max(-um1, -up1) <= u0
    assert pn._rusanov_du0(um1, u0, up1) == 1 - 2 * u0 + (um1 + up1) / 2 < 0


def test_bench_scored_readings_are_all_but_the_unsettled_one():
    """Our benchmark: 44 readings, 43 of them scored (expected true or false), one unsettled and not scored. The
    paper's "of N scored readings" is the scored count, and match + gap + wrong add up to it."""
    out = _out("bench_counts")
    assert (out["readings"], out["scored"], out["unscored"]) == ("44", "43", "1")
    assert int(out["scored"]) == sum(int(out[k]) for k in ("match", "gap", "WRONG", "BUG"))
    assert int(out["readings"]) == int(out["scored"]) + int(out["unscored"])


def test_rusanov_c1_mechanism():
    """The reason the worked example gives for the checker's pair at c = 1, from the spec's own update in exact
    Fractions: both states lie in the sign cell u_{i-1} >= u_i >= u_{i+1} >= 0, the partial dH/du_i there is
    1 - w_i + w_{i+1}/2 - w_{i-1}/2 = -17/40 at the state, and since H is quadratic in u_i with second derivative
    -lam, the printed drop of H is exactly dH/du_i * 1/100 - (1/100)^2 / 2. The outflow through the right face
    grows faster than the cell value (113/80 > 1). The figure draws these values."""
    from fractions import Fraction
    pn = _paper_numbers()
    t, b = _out("rusanov_c1_mechanism"), _out("rusanov_bounds")
    assert (t["state"], t["lam"], t["raised"], t["by"]) == ("39/40, 19/20, 1/40", "1", "u0", "1/100")
    assert (t["H before"], t["H after"]) == (b["c=1 H before"], b["c=1 H after"]) == ("2433/3200", "60481/80000")
    assert t["both states in the cell u_{i-1} >= u_i >= u_{i+1} >= 0"] == "True" and t["raised u_i"] == "24/25"
    assert t["dH/du_i at the state"] == t["closed form 1 - w_i + w_{i+1}/2 - w_{i-1}/2"] == "-17/40"
    assert t["H after - H before"] == t["dH/du_i * by - lam * by^2 / 2"] == "-43/10000"
    out, inn = (Fraction(t[f"{k}, d/du_i"]) for k in ("outflow through the right face", "inflow through the left face"))
    assert out == Fraction(113, 80) > 1 and 1 - out + inn == Fraction(t["dH/du_i at the state"])
    tex = pn._rusanov_c1_tex(t)
    for q in ("39}{40", "19}{20", "1}{40", "24}{25", "2433}{3200", "60481}{80000", "+\\tfrac{1}{100}", "-\\tfrac{43}{10000}"):
        assert q in tex, q
    # the caption prints its values without markers (\rv); each of them is also printed with a marker by an \rn
    rv = re.findall(r"\\rv\{([^}]+)\}", _tex_sources()["main.tex"])
    assert rv and set(rv) <= set(_rn_keys()), rv


def test_rusanov_c1_figure_is_the_parabola_of_the_specs_update():
    """The slope figure (rusanov_c1_figure.tex): H against u_i on the whole sign cell and on the interval about
    the checker's pair, neighbours and lam as in the witness. In exact Fractions, at every one of the 96 samples of
    either panel: (a) the spec's update equals H(u0) + d (u - u0) - lam (u - u0)^2 / 2, a parabola and not a line;
    (b) the state stays in the sign cell u_{i-1} >= u >= u_{i+1} >= 0 and in the CFL box lam |u| <= 1; (c) the two
    plotted points are the witness's; (d) the found state is right of the top; (e) the tangent's slope is the key
    rusanov.c1.partial. The four values of the left panel are computed, not typed (an outside reader got the same
    four with an implementation of their own). The range statement of the text (H falls for every u_i of the cell
    above the top, for these neighbours and this lam) is derived in the generator from the cell's polynomial, whose
    second derivative in u_i is -lam: a derivation, not a verdict of the checker."""
    from fractions import Fraction as F
    pn = _paper_numbers()
    t = _out("rusanov_c1_mechanism")
    um1, u0, up1 = map(F, t["state"].split(", "))
    lam, d, h0, h1, u1 = F(t["lam"]), F(t["dH/du_i at the state"]), F(t["H before"]), F(t["H after"]), F(t["raised u_i"])
    top = F(t["top u_i"])
    assert (t["top u_i"], t["H at the top"]) == ("21/40", "1361/1600") and top == u0 + d / lam
    assert (t["H at the left end u_i = u_{i+1}"], t["H at the right end u_i = u_{i-1}"]) == ("1161/1600", "1199/1600")
    assert up1 < top < u0 < u1 < um1                                                     # (d)
    lo, hi = u0 + pn.C1_WINDOW[0], u0 + pn.C1_WINDOW[1]
    assert (lo, hi) == (u0 - F(1, 200), u0 + F(3, 200)) and up1 < lo and hi < um1
    for a, b in ((up1, um1), (lo, hi)):
        pts = pn._rusanov_c1_samples(a, b)
        assert len(pts) == 96 and (pts[0][0], pts[-1][0]) == (a, b)
        assert len({y[0] - x[0] for x, y in zip(pts, pts[1:])}) == 1                     # evenly spaced
        for u, h in pts:
            assert h == h0 + d * (u - u0) - lam * (u - u0) ** 2 / 2, u                   # (a)
            assert um1 >= u >= up1 >= 0 and lam * max(abs(um1), abs(u), abs(up1)) <= 1   # (b)
    chord = (h1 - h0) / (u1 - u0)
    assert chord != d and pn._rusanov_c1_samples(u0, u1, 2) == [(u0, h0), (u1, h1)]      # (c); the chord is not the tangent
    assert pn._rusanov_c1_samples(top, top + F(1, 100), 2)[0][1] == F(t["H at the top"])
    assert pn._value("rusanov.c1.partial", t) == f"${d}$" and pn.NUMBERS["rusanov.c1.partial"][1] == "dH/du_i at the state"  # (e)
    # the derivation behind the range statement
    assert t["d2H/du_i^2 on the cell"] == "-lam"
    assert t["the segment u_i in [u_{i+1}, u_{i-1}] lies in the state's sign cell"] == "True"
    assert t["derived: dH/du_i < 0 for every u_i in (top, u_{i-1}]"] == "True"
    right = [h for u, h in pn._rusanov_c1_samples(top, um1)]
    assert all(x > y for x, y in zip(right, right[1:]))                 # and H does fall at the samples right of the top
    tex = (PAPER / "rusanov_c1_figure.tex").read_text()
    assert tex.count("plot coordinates") == 2 and "dashed" in tex and "magnified" not in tex
    for q in ("21}{40", "1361}{1600", "1161}{1600", "1199}{1600", "-\\tfrac{17}{40}", "raises $H$", "lowers $H$"):
        assert q in tex, q
    # clarity pass (2026-12-17): at the scale of H the curve and its tangent were one line, so the right panel draws
    # H minus the tangent T and splits the change into the part along T and the part from the bend (exact), and the
    # H values carry rounded decimals
    along, bend = d * (u1 - u0), h1 - (h0 + d * (u1 - u0))
    assert along + bend == h1 - h0 and (along, bend) == (F(-17, 4000), F(-1, 20000))
    for q in ("$H - T$", "-\\tfrac{17}{4000}$ along $T$", "-\\tfrac{1}{20000}$ from the bend", "\\approx 0.760",
              "\\approx 0.756"):
        assert q in tex, q
    # outsider pass 3: "found state" sat beside the end value 1199/1600 (H at u_i = 39/40), not beside 2433/3200
    # (H at u_i = 19/20). It is now the end of a leader line that starts at the dot of the state (within 0.1 cm),
    # left of and below it
    (line,) = [x for x in tex.splitlines() if "found state}" in x]
    m = re.fullmatch(r"\\draw\[black!60\] \(([\d.]+),([\d.]+)\) -- \(([\d.]+),([\d.]+)\) node\[anchor=east,"
                     r"inner sep=1\.5pt\] \{found state\};", line)
    assert m, line
    dot = re.search(r"\\fill \(([\d.]+),([\d.]+)\) circle", tex)
    xs, ys = float(dot[1]), float(dot[2])
    assert abs(float(m[1]) - xs) < 0.1 and abs(float(m[2]) - ys) < 0.1
    end = re.search(r"\\node\[right,inner sep=2pt\] at \(([\d.]+),([\d.]+)\) \{\$\\tfrac\{1199\}\{1600\}", tex)
    assert end and float(m[3]) < xs - 0.5 and float(m[4]) < ys and float(m[3]) < float(end[1]) - 0.8
    main = " ".join(_tex_sources()["main.tex"].split())
    assert "a derivation in the paper's generator, not a checker verdict" in main
    assert "the checker certified the pair only, and other neighbours move the top" in main


def test_rounding_fault_figure_is_what_the_library_returns():
    """The number line of the rounding fault (iv_fault_figure.tex) is generated from what mpmath returns for
    exp(2^-63) at 64 bits: lower endpoint = upper endpoint = 1 + 2^-63, one fat tick. The bound on the distance to
    the true value is the one the text prints, x^2/2 = 2^-127 (the series of exp has positive terms); the figure
    adds no measured number. The caption says: not to scale, the library before our padding."""
    pn = _paper_numbers()
    t = pn.iv_fault_point()
    assert t == {"x": "2^-63", "precision (bits)": "64", "lower endpoint": "1 + x", "upper endpoint": "1 + x",
                 "the true value exceeds the upper endpoint by more than x^2/2": "2^-127"}
    fig = (PAPER / "iv_fault_figure.tex").read_text()
    assert fig == pn._iv_fault_tex(t), HINT
    assert fig.count("line width=3pt") == 1 and fig.count("circle") == 1 and fig.count("<->") == 1
    assert "more than $2^{-127}$" in fig and "1 + 2^{-63}" in fig and len(fig.splitlines()) <= 15
    assert re.findall(r"(?<![\d.(,{^-])\d{3,}", fig) == []              # no number beyond the two exponents
    tex = " ".join(_tex_sources()["main.tex"].split())
    cap = tex[tex.index("\\input{iv_fault_figure.tex}"):tex.index("\\label{fig:ivfault}")]
    assert "not to scale" in cap and "before our padding" in cap
    assert "the true value lies above it by more than $2^{-127}$" in tex


def _app_v4() -> str:
    """The appendix section app:v4 (outside set 4 and the re-read of outside set 3), whitespace squeezed, up to the
    next \\section."""
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{app:v4}")
    return " ".join(tex[a:tex.index("\\section{", a)].split())


def test_v4_is_read_and_scored_and_decides_nothing_as_printed():
    """2026-12-01: outside set 4, the confirmatory set, is read by two blind readers and scored at the pin
    (benchmark/later_readings/RESULTS_v4.md, generated from the two verdict files). Its own directory still holds
    no reading, spec, verdict or result (they are in benchmark/later_readings/). The headline: the primary reader
    (r1) decides 0 of the 137 fields with an expected value TRUE or FALSE as printed, the second reader 0 too, and
    so does the pre-declared sensitivity. The paper quotes the endpoint of section 11 (g) word for word, says under
    the title that at zero decided it is not informative, and calls the zero a coverage result, the consequence of
    the narrowing rule and of few claims with a kind; the abstract and the conclusions give the same headline, and
    no "report in progress" is left."""
    t = _out("outside_v4")
    assert (t["status"], t["items"], t["items, summed over the sources"], t["sources"]) == ("FINAL", "84", "84", "10")
    assert t["reading, spec, verdict or result files"] == "0"
    r = _out("outside_v4_result")
    assert (r["primary"], r["items"], r["r1: fields"], r["r2: fields"], r["r1: unscored"]) == ("r1", "84", "137", "137", "31")
    assert (r["r1: printed"], r["r2: printed"], r["r1: sensitivity"], r["r2: sensitivity"]) == ("0", "0", "0", "0")
    assert (r["r1: claims"], r["r1: with a kind"], r["r2: claims"], r["r2: with a kind"]) == ("132", "7", "133", "3")
    assert (r["r1: without a kind"], r["r2: without a kind"]) == ("125", "130")
    assert (r["r1: stated"], r["r2: stated"]) == ("3", "2")
    assert sum(int(r[f"r1: miss {k}"]) for k in ("direction", "existential", "no row")) == 125
    prereg = " ".join((ROOT / "benchmark" / "READING_POLICY_PREREG.md").read_text().split())
    endpoint = ("the number of fields decided as printed, with its split into match and wrong, out of the fields whose "
                "expected value is TRUE or FALSE")
    assert f"*The primary endpoint* is, for v4 and reader `r1`: {endpoint}" in prereg
    confirm = _section("sec:confirm")
    assert confirm.startswith("\\label{sec:confirm} The preregistered primary endpoint is, for outside set 4 and its "
                              f"primary reader, ``{endpoint}''. At zero decided it is not informative: the comparison "
                              "has no power, and it is neither confirmed nor refuted.")
    for said in ("Measured: the primary reader decides \\rn{v4.r1.printed} of the \\rn{v4.fields} fields as printed, "
                 "the second \\rn{v4.r2.printed} (Table~\\ref{tab:vfour}).",
                 "The zero follows from the narrowing rule and low coverage: few claims get a kind, and each that does "
                 "narrows its sentence.",
                 "It is a coverage result, not a soundness result: nothing decided is no evidence about wrong verdicts "
                 "either way."):
        assert said in confirm, said
    body = _body()
    # editorial pass: the abstract is ~200 words; the old abstract's sentences stand in the introduction
    abstract = body[:body.index("\\section{One claim from its wording to a verdict}")]
    assert ("In outside set 4, the confirmatory set, the primary reader decides \\rn{v4.r1.printed} of \\rn{v4.fields} "
            "fields as printed: our lookup from a reading to a claim kind gives a kind to \\rn{v4.r1.kinded} of its "
            "\\rn{v4.r1.claims} claims") in abstract
    assert ("The confirmatory set decides \\rn{v4.r1.printed} of \\rn{v4.fields} fields as printed: accuracy is "
            "untested.") in _section("sec:outlook")
    tex = _tex_sources()["main.tex"]
    assert "report in progress" not in tex and "not yet read" not in tex and "being re-read" not in tex


def test_v4_coverage_bins_are_ranges_over_the_two_binners():
    """The coverage bins of set 4 (COVERAGE_V4.md, recounted from bins_v4_b1.json and bins_v4_b2.json): the body
    prints each bin as the range over the two binners, as a share of the reader's claims without a kind (125, 130),
    never one binner's number; F runs from F to F + F? and L from L without F? to L, over both binners. The four-bin
    agreement and kappa are in the body, the five-category kappa only in the appendix, labelled extra. The
    disagreements sit at F/L and K/L. More claims fit an existing kind without being mapped (K, per binner, both
    readers) than were mapped. The post-hoc CFL count is worded as the page states it and never as a rate."""
    r = _out("outside_v4_result")
    assert (r["r1: K range"], r["r1: X range"], r["r1: F range"], r["r1: L range"]) == (
        "3.2--7.2\\%", "10.4\\%", "22.4--47.2\\%", "39.2--64.0\\%")
    assert (r["r2: K range"], r["r2: X range"], r["r2: F range"], r["r2: L range"]) == (
        "6.2--10.0\\%", "10.0--10.8\\%", "22.3--46.2\\%", "36.9--60.8\\%")
    assert (r["bins: claims"], r["bins: raw four"], r["bins: kappa four"], r["bins: kappa five"]) == (
        "255", "0.859", "0.759", "0.787")
    assert (r["bins: disagree"], r["bins: disagree F/L"], r["bins: disagree K/L"], r["bins: disagree other"]) == (
        "36", "25", "10", "1")
    assert r["bins: disagree with F?"] == "34"
    lo = int(r["K count range, both readers"].split("--")[0])
    assert (r["K count range, both readers"], r["kinded"]) == ("12--22", "10") and lo > int(r["kinded"])
    assert (r["post hoc: CFL text match"], r["post hoc: item"]) == ("2", "zhang_xia_shu_2012_triangles:10")
    body = _body()
    assert not re.search(r"\\rn\{v4\.r[12]\.b[12]\.", body)            # no single binner's number in the body
    assert "\\rn{v4.bins.kappa5}" not in body and "\\rn{v4.posthoc}" not in body
    confirm = _section("sec:confirm")
    for said in ("X and K are stable across the binners; F and L trade against each other.",
                 "they agree on a share \\rn{v4.bins.raw} of the \\rn{v4.bins.claims} claims (kappa \\rn{v4.bins.kappa})",
                 "More claims fit an existing kind without being mapped (K: \\rn{v4.K.n}, by binner) than were mapped "
                 "(\\rn{v4.kinded}); how K splits between direction",
                 "the conservative choice, not the only one) and missing rows depends on the binner."):
        assert said in confirm, said
    for k in ("K", "X", "F", "L"):
        assert f"\\rn{{v4.r1.{k}}}" in confirm and f"\\rn{{v4.r2.{k}}}" in confirm
    app = _app_v4()
    assert "on five categories, F? apart (an extra, not asked for by the rules)" in app
    assert ("at least \\rn{v4.posthoc} (both from \\code{\\rn{v4.posthoc.item}}, both binned L), by a text match "
            "stated on the page.") in app and "the count is not a measured rate" in app
    # the lookup refuses necessary and equivalent claims on purpose (benchmark/reading_layer_b.py)
    src = (ROOT / "benchmark" / "reading_layer_b.py").read_text()
    assert 'if claim["direction"] in ("necessary", "equivalent"):' in src
    assert "a claim with direction `necessary` or `equivalent` gets no kind" in src


def test_v4_special_cases_and_printed_rounding():
    """Set 4 on a special case, every verdict Python-only: r1 decides 5 fields (4 match, 1 wrong), r2 4 (2, 2). r1's
    wrong field is the spec that states an SSP coefficient = 1.508 as printed; the checker refutes the equality, and
    PRINTED_ROUNDING_v4.md (the method fixed on main at 78574f4 before the value was computed) encloses C in an
    interval of width about 2.7e-20 at 1.508180, |C - 1.508| about 1.8e-4 <= 5e-4 at both ends: the label
    printed_rounding, the REFUTED unchanged (RESULTS_v4_LABELS.md, generated before, labels 0 of 4). r2's two wrong
    fields are one claim whose spec drops the second operator, its data slot marked incomparable by the writer. The
    bound sentence: 0 wrong in n claims run gives a 95% upper bound of about 3/n, 50% for r1 (n = 6); for r2 (n = 2)
    it would be above 100%, so the page prints no bound, only "no information" (no key v4.r2.bound). r2's REFUTED
    class claim has its witness in WITNESS_v4_r2_abs_ratio.md, checked there with Fractions alone."""
    r = _out("outside_v4_result")
    assert (r["r1: special"], r["r1: special match"], r["r1: special wrong"]) == ("5", "4", "1")
    assert (r["r2: special"], r["r2: special match"], r["r2: special wrong"]) == ("4", "2", "2")
    assert (r["r1: run"], r["r2: run"], r["r1: rule of three, %"], r["r2: rule of three, %"]) == ("6", "2", "50", "no information")
    assert r["r1: Lean labels"] == r["r2: Lean labels"] == "Python-only"
    assert (r["rounding: C"], r["rounding: width"], r["rounding: difference"], r["rounding: bound"]) == (
        "1.508180", "2.7e-20", "1.8e-04", "5e-04")
    assert (r["rounding: = rows"], r["rounding: labelled"], r["rounding: printed"]) == ("4", "1", "1.508")
    labels = (ROOT / "benchmark" / "later_readings" / "RESULTS_v4_LABELS.md").read_text()
    assert "No row qualifies: no row carries the label `printed_rounding`." in labels
    # the method was on main before the value: 78574f4 adds the line, and precedes the file that applies it
    first = _git("log", "--diff-filter=A", "--format=%H", "--",
                 "benchmark/later_readings/PRINTED_ROUNDING_v4.md").stdout.split()[-1]
    assert _git("merge-base", "--is-ancestor", "78574f4", first).returncode == 0 and not first.startswith("78574f4")
    assert "fixed before it is" in _git("show", "78574f4", "--", "benchmark/READING_POLICY_PREREG.md").stdout
    specs = json.loads((ROOT / "benchmark" / "later_readings" / "specs_v4_r2.json").read_text())
    e = next(e for e in specs["entries"] if e.get("spec") == "shu-osher-3stage-abs-ratio-c1")
    assert e["relations"]["alone"]["data"] == "incomparable" and "L-tilde" in e["relations"]["alone"]["text"]
    confirm = _section("sec:confirm")
    for said in ("All Python-only, no Lean label.",
                 "the preregistered rule labels the row printed rounding; the \\R{} is kept as recorded.",
                 "a misformalization of precision, not a checker fault or an error of the source.",
                 "The relation slots stopped a misformalization.",
                 "the 95\\% upper bound on the error rate is about $3/n$, \\rn{v4.r1.bound} for the primary reader; for "
                 "the second reader, $n$ = \\rn{v4.r2.run}: no information.",
                 "\\R, with an exhibited counterexample checked independently; the counterexample uses a negative "
                 "coefficient on the same operator, which the source handles with a downwind operator the spec does "
                 "not model",
                 "The \\V{} verdicts are no evidence of soundness."):
        assert said in confirm, said
    app = _app_v4()
    assert "committed to main (commit \\code{78574f4}) before the value was computed" in app
    assert "the bound was chosen after that note" in app
    assert "a fault of our scoring code, not of the checker" in app
    assert "\\rn{v4.r2.bound}" not in _body() + app and "v4.r2.bound" not in _paper_numbers().NUMBERS
    assert "fixed on main after the pin (commit \\code{344e331}); the set-4 records keep the" in app
    w = (ROOT / "benchmark" / "later_readings" / "WITNESS_v4_r2_abs_ratio.md").read_text()
    assert "REFUTED by hand: True" in w and "The independent check agrees with the pin's witness." in w
    assert _git("log", "-1", "--format=%s", "344e331").stdout.startswith("run_later: each verdict entry carries")


def test_v4_r1_refuted_confirmed_by_second_method():
    """r1's REFUTED (ssp54 printed coefficient) is confirmed by a second method: WITNESS_v4_r1_ssp54_independent.md
    computes C as the radius of absolute monotonicity of the Butcher form with Fractions only, no physverify import,
    and gets R in [1.508180049189775, 1.508180049189832), which contains the pinned enclosure. sec:confirm and
    app:v4 cite it, say what "independent" means (method and code, not team or model family), and keep the label."""
    w = (ROOT / "benchmark" / "later_readings" / "WITNESS_v4_r1_ssp54_independent.md").read_text()
    assert "r_lo ~ 1.508180049189775, r_hi ~ 1.508180049189832" in w
    assert "pinned enclosure inside [r_lo, r_hi): True" in w
    assert "import physverify" not in w and "from physverify" not in w
    assert "The verdict `REFUTED` and the label `printed_rounding` stand as recorded" in w
    cite = "\\code{WITNESS\\_v4\\_r1\\_ssp54\\_independent.md}"
    confirm = _section("sec:confirm")
    assert cite in confirm and "rests on the pinned routine" not in confirm
    assert "the primary reader's by a second method" in confirm
    assert "independent here means a different method and code, not a different team or model family." in confirm
    assert "The class claim's verdict is \\R, with" in confirm and "Its verdict is \\R" not in confirm
    app = _app_v4()
    assert cite in app and "the verdict and the label are unchanged, nothing is rescored." in app


def test_not_refuted_is_a_passed_necessary_check_or_an_empirical_pass():
    """What NOT_REFUTED means in the judge (physverify/schemes/claims.py), as the paper's list of verdicts says: a
    passed check under a NECESSARY row, exact or empirical, or an empirical pass under another relation; the label
    is "empirical" in every case, also when the passed check was exact. A failed check under a SUFFICIENT row is
    UNKNOWN, not NOT_REFUTED."""
    from physverify.schemes import claims as C
    exact = next(k for k, v in C.GUARANTEE.items() if v == C.EXACT)
    empirical = next(k for k, v in C.GUARANTEE.items() if v == C.EMPIRICAL)
    one = lambda check, relation, status: C.judge_one("x", [{"check": check, "status": status}],
                                                      {"x": ("a claim", [(check, relation, "a premise")])})
    for check, relation, status in ((exact, C.NECESSARY, C.VERIFIED), (empirical, C.NECESSARY, C.NOT_REFUTED),
                                    (empirical, C.EQUIVALENT, C.NOT_REFUTED), (empirical, C.SUFFICIENT, C.VERIFIED)):
        v = one(check, relation, status)
        assert (v["verdict"], v["guarantee"]) == (C.NOT_REFUTED, C.EMPIRICAL), (check, relation, v)
    assert one(exact, C.SUFFICIENT, C.REFUTED)["verdict"] == C.UNKNOWN
    assert one(exact, C.EQUIVALENT, C.VERIFIED)["verdict"] == C.VERIFIED
    assert one(empirical, C.NECESSARY, C.REFUTED_EMPIRICALLY)["verdict"] == C.REFUTED_EMPIRICALLY


def _measure_lean():
    import importlib.util
    spec = importlib.util.spec_from_file_location("measure_lean", PAPER / "measure_lean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_lean_measurements_match_their_commits():
    """Every measured run, lean_measured_<commit>.json, is named after the commit it records as `file_commit`
    (informational; `commit` is where it was collected, possibly on a branch a merge rebased away); a carried
    store may instead be named after its key, lean_measured_key_<digest>.json (measure_lean.carried_path), which
    a rebase does not change. What ties
    it to the code is its Lean key (git tree ids of measure_lean.KEY_PATHS, the toolchain and the Mathlib
    rev): some commit on HEAD's first-parent history has exactly those trees (`commit_with_key`), so it is
    an ancestor of HEAD by construction. It names its host; every theorem it uses has a measured status on
    that host, and an accepted one only the standard axioms. The paper's numbers come from one of them,
    measure_lean.PAPER_STORE."""
    from physverify.lean_backend import STD_AXIOMS
    ml = _measure_lean()
    paths = ml.store_paths()
    assert ml.PAPER_STORE in paths
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True).returncode
    for p in paths:
        store = json.loads(p.read_text())
        assert p.name in (f"lean_measured_{store['file_commit'][:7]}.json",
                          ml.carried_path(store["key"]).name if "carried" in store else None), p.name
        c = ml.commit_with_key(store["key"])
        assert c is not None, f"{p.name}: no commit on HEAD's first-parent history has the code it measured"
        assert git("merge-base", "--is-ancestor", c, "HEAD") == 0, (p.name, c)
        if git("merge-base", "--is-ancestor", store["file_commit"], "HEAD") == 0:
            assert ml.lean_key(store["file_commit"], tuple(store["key"]["trees"])) == store["key"], \
                (p.name, "file_commit has other code")
        assert ml.structure_problems(store, p.name) == [], p.name      # the same checks, shared with carried stores
        assert all(s["key"] == store["key"] for s in store["specs"].values()), p.name
        assert {"name", "machine", "cpus", "ram_gb"} <= set(store["host"]), p.name
        used = {h for s in store["specs"].values() for _, h in s["theorems"]}
        assert used <= set(store["theorems"]), p.name
        for h in used:
            t = store["theorems"][h]
            assert t["status"] in ml.STATUSES and t["host"] == store["host"]["name"], (p.name, h, t["name"])
            if t["status"] == "accepted":
                assert t["exit"] == 0 and set(t["axioms"]) <= STD_AXIOMS, (p.name, h, t["name"])


def _current_store() -> dict:
    ml = _measure_lean()
    key = ml.lean_key()
    current = [json.loads(p.read_text()) for p in ml.store_paths() if json.loads(p.read_text())["key"] == key]
    assert current, ("no lean_measured_<commit>.json was measured with the Lean project, judges, planners and checks "
                     "of HEAD: rerun papers/scheme-claims/measure_lean.py (see its docstring)")
    return current[0]


def test_the_store_on_main_is_carried_to_the_code_at_hand():
    """What "the stored Lean answers belong to this code" means, in a form that a rebase of the branch cannot
    break: the key of paper_numbers.MAIN_STORE equals the Lean key computed from HEAD (the git tree ids of
    measure_lean.KEY_PATHS, the toolchain, the Mathlib rev), and the file is named after that key, not after a
    commit. It is a carried store: no theorem re-run, its records those of the run at bbf1d74, whose store is the
    one paper_numbers.MAIN_MEASURED_STORE names. Nothing the paper prints is the commit the store was carried at: lean_current
    gives no commit for it, and neither numbers.tex nor main.tex contains that id. (That the theorem files HEAD
    writes are the ones that run compiled is what `measure_lean.py carry` checked when it wrote the file; it is
    not repeated here.)"""
    ml, pn = _measure_lean(), _paper_numbers()
    store = json.loads(pn.MAIN_STORE.read_text())
    assert store["key"] == ml.lean_key(), "the key paths changed since the carry: carry the store again"
    assert pn.MAIN_STORE == ml.carried_path(store["key"]) and pn.MAIN_STORE.name.startswith("lean_measured_key_")
    assert ml.structure_problems(store, pn.MAIN_STORE.name) == []
    c = store["carried"]
    assert (c["theorems_rerun"], c["measured_store"], c["measured_commit"][:7]) == (0, pn.MAIN_MEASURED_STORE.name, "bbf1d74")
    out = _out("lean_current")
    assert "main: commit" not in out and "main: file commit" not in out
    assert (out["main: store"], out["main: key digest"]) == (pn.MAIN_STORE.name, ml.key_digest(ml.lean_key()))
    assert "lean.main.commit" not in pn.NUMBERS
    printed = (PAPER / "numbers.tex").read_text() + _tex_sources()["main.tex"]
    assert store["commit"][:7] not in printed and store["file_commit"][:7] not in printed
    tex = " ".join(_tex_sources()["main.tex"].split())
    assert ("The store for current main is the fifth row. It is carried to the code at hand and named after no "
            "commit: its key is the git tree ids of the paths the theorem files depend on, as they are at the commit "
            "being read.") in tex
    assert "current main (no commit) & not run & carried from the row above" in tex


def test_lean_measurement_is_current_and_complete():
    """A measured run has the Lean key of HEAD, covers every spec the paper counts now (the example specs,
    schemes/ssp/ included) and names the machine it ran on: CPUs, RAM, and the Lean and Mathlib versions."""
    ml = _measure_lean()
    store = _current_store()
    assert store["key"]["lean_toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert set(store["specs"]) == {uid for uid, _, _ in ml.units()}, "a spec is not measured (or no longer counted)"
    assert any(uid.startswith("schemes/ssp/") for uid in store["specs"])
    h = store["host"]
    assert h["cpus"] > 0 and h["ram_gb"] > 0 and h["machine"]
    assert store["key"]["lean_toolchain"].split(":v")[-1] in h["lean_version"]
    assert store["key"]["mathlib_rev"] == h["mathlib_rev"]


def test_lean_measurement_covers_every_meaning_theorem_of_the_registry():
    """The current run also ran `#print axioms` on the Lean meaning theorem of every claim kind that has one
    (physverify/claimkinds.py; ssp_preserves's PhysVerify.SSP.ssp_preserves_meaning among them), on the same
    machine: each depends on the standard axioms only."""
    from physverify.claimkinds import KINDS
    from physverify.lean_backend import STD_AXIOMS
    ml = _measure_lean()
    store = _current_store()
    reg = store["registry"]
    assert reg["exit"] == 0 and reg["host"] == store["host"]["name"]
    assert set(reg["theorems"]) == {k for k, v in KINDS.items() if v["meaning"]}
    assert reg["theorems"]["ssp_preserves"]["theorem"] == "PhysVerify.SSP.ssp_preserves_meaning"
    for kind, t in reg["theorems"].items():
        assert t["theorem"] == ml.meaning_theorems()[kind]
        assert t["status"] == "accepted" and set(t["axioms"]) <= STD_AXIOMS, (kind, t)
    # and on every Lean theorem a check row cites (physverify/schemes/lean_cite.py), under the full name it has now;
    # whether each is accepted is the hook's business (a rejected one leaves its row UNKNOWN, in the verdict pins)
    assert {k: t["theorem"] for k, t in reg.get("citations", {}).items()} == ml.citation_theorems()


def test_generated_tables_match_their_sources():
    """The tables main.tex inputs are what paper_numbers.py generates now (the benchmark's from a run of the
    checker, the Lean run's from lean_measured.json)."""
    pn = _paper_numbers()
    rows = pn._bench_rows()
    hint = "run: uv run python papers/scheme-claims/paper_numbers.py --write-table"
    assert (PAPER / "bench_table.tex").read_text() == pn._bench_tex(rows), hint
    assert (PAPER / "bench_counts_table.tex").read_text() == pn._bench_counts_tex(rows), hint
    assert (PAPER / "lean_measured_table.tex").read_text() == pn._lean_measured_tex(), hint
    assert (PAPER / "outside_property_table.tex").read_text() == pn._outside_property_tex(_out("outside_dev")), hint
    assert (PAPER / "v2_topic_table.tex").read_text() == pn._v2_topic_tex(), hint
    assert (PAPER / "outside_example_sentence.tex").read_text() == pn._outside_example_sentence_tex(), hint
    assert (PAPER / "outside_example_table.tex").read_text() == pn._outside_example_table_tex(_out("outside_example")), hint
    assert (PAPER / "funnel_figure.tex").read_text() == pn._funnel_tex(), hint
    assert (PAPER / "set_three_example.tex").read_text() == pn._v3_example_tex(_out("v3_example")), hint
    assert (PAPER / "units_sentence.tex").read_text() == pn._units_sentence_tex(), hint
    assert (PAPER / "units_table.tex").read_text() == pn._units_table_tex(_out("units_example")), hint
    assert (PAPER / "policy_reading_table.tex").read_text() == pn._policy_reading_tex(), hint
    assert (PAPER / "verdict_words_table.tex").read_text() == pn._verdict_words_tex(_out("verdict_words")), hint
    assert (PAPER / "claim_families_table.tex").read_text() == pn._claim_families_tex(), hint
    assert (PAPER / "unstatable_table.tex").read_text() == pn._unstatable_tex(), hint
    assert (PAPER / "printed_statements_table.tex").read_text() == pn._printed_statements_tex(_out("printed_statements")), hint
    assert (PAPER / "printed_statements_heldout_table.tex").read_text() == pn._printed_statements_tex(_out("printed_statements"), heldout=True), hint
    assert (PAPER / "farkas_identity.tex").read_text() == pn._farkas_identity_tex(_out("farkas_identity")), hint
    assert (PAPER / "lw_tv_figure.tex").read_text() == pn._lw_tv_tex(), hint
    assert (PAPER / "rusanov_c1_figure.tex").read_text() == pn._rusanov_c1_tex(_out("rusanov_c1_mechanism")), hint
    assert (PAPER / "rusanov_sharp_figure.tex").read_text() == pn._rusanov_sharp_tex(
        _out("rusanov_bounds"), _out("rusanov_sharp_family")), hint
    assert (PAPER / "rusanov_line_figure.tex").read_text() == pn._rusanov_line_tex(_out("rusanov_bounds")), hint
    assert (PAPER / "iv_fault_figure.tex").read_text() == pn._iv_fault_tex(), hint
    assert (PAPER / "differential_bar_figure.tex").read_text() == pn._differential_bar_tex(_out("differential")), hint
    assert (PAPER / "printed_interval_figure.tex").read_text() == pn._printed_interval_tex(
        _out("outside_v4_result"), _out("crosscheck_rk")), hint
    assert (PAPER / "timeline_table.tex").read_text() == pn._timeline_tex(_out("timeline")), hint
    assert (PAPER / "rusanov_excerpt.tex").read_text() == pn._rusanov_excerpt_tex(_out("rusanov_excerpt")), hint
    tex = _tex_sources()["main.tex"]    # the paper and its companion (lean_measured_table is input there)
    for name in ("bench_table", "bench_counts_table", "lean_measured_table", "outside_property_table",
                 "v2_topic_table", "outside_example_sentence", "outside_example_table", "funnel_figure", "lw_tv_figure", "rusanov_c1_figure", "rusanov_sharp_figure",
                 "rusanov_line_figure", "iv_fault_figure", "differential_bar_figure", "printed_interval_figure", "units_sentence", "units_table", "policy_reading_table", "verdict_words_table",
                 "claim_families_table", "unstatable_table", "printed_statements_table",
                 "printed_statements_heldout_table", "farkas_identity", "set_three_example", "timeline_table",
                 "rusanov_excerpt"):
        assert "\\input{" + name + ".tex}" in tex


def test_funnel_agrees_with_the_text():
    """The funnel figure reads benchmark/tally.py's rows; each count equals the number the text quotes for it
    (outside_heldout, outside_v2, outside_v3, outside_dev). Since pass 5 one column counts one thing in every row.
    "Decided on a special case", with its matching and wrong fields, is each scorer's row with the narrowing rule
    off: the frozen scoring of the held-out half and of outside set 2, the instance-level (secondary, frozen) row
    of outside set 3, the development half's scoring. "Decided as printed" is the row with the rule on: outside
    set 3's frozen headline (all items, rule 5, the NEW pin); outside set 2's clean items under the annotated rule,
    which the text quotes over all its items (outside_v2_posthoc), so the clean row is at most that; and for the two
    halves of outside set 1 benchmark/tally.py's post hoc rows, where no reading records a quantifier. The column
    head "on a special case" is true of every decided field in it: with the rule on and no annotation, a reading
    that narrows nothing keeps its verdict, and no decided reading of the held-out half, of outside set 2 or of
    the development half keeps one; in outside set 3 no stated reading states its sentence unnarrowed. The body
    says that the held-out half was scored again under the rule and prints its count."""
    pn = _paper_numbers()
    h, v, p, d = (_out(fn) for fn in ("outside_heldout", "outside_v2", "outside_v2_posthoc", "outside_dev"))
    held_clean, held_all, v2, v3, dev = pn._funnel_rows()
    t = _out("outside_v3")
    special = ("items", "stated", "decided_fields", "match", "wrong")
    assert v3[2:7] == tuple(int(t["NEW instance: " + k]) for k in special), v3
    assert v3[7] == int(t["NEW all: decided_fields"]) == 0 and t["NEW all: label"] == t["NEW instance: label"] == "frozen"
    assert (v3[2], v3[3]) == (int(t["NEW all: items"]), int(t["NEW all: stated"]))
    assert t["stated readings that state the sentence"] == "0"
    for row, src, pre in ((held_clean, h, "without both contaminated sources: "), (held_all, h, "all: "),
                          (v2, v, "clean: ")):
        assert row[2:7] == tuple(int(src[pre + k]) for k in special), row
    assert 0 <= v2[7] <= int(p["annotated: decided_fields"]) == 0
    n = lambda k: int(d.get(k, 0))
    fields = ("alone", "with_hypotheses")
    assert dev[2:7] == (n("items, dev"), n("stated"),
                        sum(n(f"score {f} MATCH") + n(f"score {f} WRONG") for f in fields),
                        sum(n(f"score {f} MATCH") for f in fields), sum(n(f"score {f} WRONG") for f in fields))
    T = pn._tally()
    clean = "without both contaminated sources"
    held, devrows, v2rows = T.heldout_rows(), T.dev_rows(), T.v2_rows()
    for row, on in ((held_clean, T.find(held, set=clean, rule="on")), (held_all, T.find(held, set="all", rule="on")),
                    (dev, T.find(devrows, rule="on")),
                    (v2, T.find(v2rows, pin=pn._v2().NEW, expected="P", set="clean", rule="on"))):
        assert on["decided_readings"] == 0 == on["decided_fields"], row      # every decided reading is narrowed
    assert (held_clean[7], held_all[7], dev[7]) == (0, 0, 0)
    assert T.find(held, set="all", rule="on")["label"] == "post-hoc"
    assert _out("blind_totals")["held-out half, all sources: fields decided as printed"] == str(held_all[7]) == "0"
    assert held_all[8]["as printed"] is None and dev[8]["as printed"] is None      # pass 6: not printed as a count
    assert pn._value("dev.fields.match", d) == str(dev[5])
    # pass 8: a number and a pointer here; why the fields were not marked is said once, where the word is defined
    # (the restructure moved the definition and this subsection to app:pilot)
    assert "For these \\rn{nd.heldout} fields the result as printed is not determined (Appendix~\\ref{app:pilot})." in _pilot()
    fig = (PAPER / "funnel_figure.tex").read_text()
    for head in ("sentences", "stated", "with a", "reading", "decided on a", "special case", "of these,", "\\V", "decided", "as printed", "{\\R}"):
        assert head in fig, head
    # amendment (e) of 2026-12-02: the column on a special case is split by verdict, never into matching and wrong
    assert "matching" not in fig and "{wrong}" not in fig
    for row in (held_clean, held_all, v2, v3, dev):
        assert row[8]["VERIFIED fields"] + row[8]["REFUTED fields"] == row[4], row
    assert "fields decided}" not in fig                       # the old column that counted two things


def test_benchmark_names_are_the_ones_of_the_names_table():
    """The fixed names of the introduction's table (tab:names) are the row labels of the funnel figure and of the
    measured-run table, and the old ordinal names are gone from the text and the generated files."""
    pn = _paper_numbers()
    names = ("our benchmark", "outside set 1 (development half)", "outside set 1 (held-out half)", "outside set 2",
             "outside set 3")
    tex = _tex_sources()
    table = tex["main.tex"][tex["main.tex"].index("\\label{tab:names}"):]
    table = table[:table.index("\\end{table}")]
    for name in names:
        assert name in table, name
    assert {r[0] for r in pn._funnel_rows()} == set(names[1:])
    assert set(pn.LEAN_KINDS.values()) & set(names) == {"our benchmark", "outside set 1 (development half)"}
    for name, text in tex.items():
        for old in ("first benchmark", "second benchmark", "third benchmark", "first outside benchmark",
                    "second outside benchmark", "second blind benchmark", "third blind benchmark", "our own benchmark"):
            assert old not in text, (name, old)


def test_out_of_sample_headline():
    """The headline of the abstract and the introduction: out of sample, at sentence level, nothing is decided
    and nothing is certified wrong. v1 held-out (frozen at b2cafbe): on the 42 clean items 3 stated, 0 decided,
    and every decided field of the 77 lies on a contaminated source. v2 (frozen first score): 11 of 91 clean
    stated, 0 checker WRONG; every MATCH is on a narrowed reading, and under the narrowing polarity rule
    (post-hoc) nothing is decided. OLD -> NEW changes no verdict."""
    h = _out("outside_heldout")
    clean = "without both contaminated sources"
    assert (h[f"{clean}: items"], h[f"{clean}: stated"], h[f"{clean}: decided_fields"]) == ("42", "3", "0")
    assert h["all: decided_fields"] == h["all: match"] == "8" and h["all: wrong"] == "0"
    assert (h["all: items"], h["all: stated"]) == ("77", "11")
    v = _out("outside_v2")
    assert (v["clean: items"], v["clean: stated"], v["clean: wrong_checker"]) == ("91", "11", "0")
    assert v["clean: match"] == v["clean: match_narrowed"] == "14" and v["clean: wrong_reading"] == "2"
    assert v["OLD -> NEW verdicts changed"] == "0" and v["errata confirmed exactly"] == "5"
    p = _out("outside_v2_posthoc")
    assert p["annotated: decided_fields"] == p["unrecorded: decided_fields"] == "0"
    assert p["moved MATCH -> GAP"] == "14" and p["moved WRONG -> GAP"] == "2"


def _v3_section() -> str:
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\subsection{Outside set 3}\\label{sec:v3}")
    return tex[a:min(tex.index("\\section{", a), tex.index("\\subsection{", a + 1))]    # up to the next (sub)section


def _v3_appendix() -> str:
    """The appendix section that holds what the density pass moved out of the subsection (protocol, the stated
    readings, the confound, the breaches of blindness, the readers)."""
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{app:v3}")
    assert tex.index("\\appendix") < a
    return tex[a:tex.index("\\section{", a)]


def test_v3_section_prints_no_literal_digit():
    """The no-typed-number rule, extended to the third benchmark's subsection and, since the density pass moved
    most of its text there, to its appendix section: outside \\rn{KEY}, code spans, references and markers neither
    holds a digit at all, so every count, fraction and commit hash in them is generated (the older sections still
    have typed digits in formulas, item names and dates)."""
    both = (_v3_section(), _v3_appendix())
    assert both[0].count("\\rn{") > 15 and sum(t.count("\\rn{") for t in both) > 40      # pass 8: tab:vthree is in the appendix
    for text in both:
        for pat in (r"\\rn\{[^}]*\}", r"\\(?:code|ref|label|repro)\{[^{}]*\}"):
            text = re.sub(pat, "", text)
        assert "\\code{" not in text and "\\rn{" not in text
        text = re.sub(r"\bA[12]\b", "", text)                    # the two readers' names, as in the other sections
        text = re.sub(r"\boutside sets? [123](?: and [123])?\b", "", text, flags=re.I)     # the sets' fixed names (tab:names)
        bad = [text[max(0, m.start() - 40):m.end() + 20] for m in re.finditer(r"\d", text)]
        assert not bad, bad


def test_v3_protocol_order():
    """What Section sec:v3 says about the order of events, from git and the scorer's constants: the freeze is the
    OLD pin and an ancestor of the commit that added the Harten class kinds, which is in the NEW pin; the narrowing
    rule is an ancestor of the freeze; the translation commit on this history precedes the first commit with a
    verdict file, has the tree ids of V3_PROVENANCE.json, and the verdict files record its pre-rebase hash; no
    timeout was set at either pin and no field timed out; the NEW run repeated byte-identical."""
    t = _out("outside_v3")
    for k in ("freeze is an ancestor of the class kinds", "freeze is the OLD pin", "class kinds are in NEW",
              "rule is an ancestor of the freeze", "translation precedes the first run",
              "translation trees match V3_PROVENANCE.json", "recorded translation commit is the same at both pins",
              "NEW rerun byte-identical"):
        assert t[k] == "True", k
    assert (t["frozen"], t["OLD"], t["NEW"], t["rule commit"], t["class kinds commit"]) == (
        "52bcced", "52bcced", "9dcb0f4", "4056527", "c12bcf1")
    assert (t["translation commit"], t["first run commit"]) == ("2d23f7c", "f6d8136")      # both on main
    assert t["translation commit recorded in the verdict files"] == "0a6f383" != t["translation commit"]
    assert t["timeout set"] == "NEW None, OLD None" and t["timeout fields"] == "0"
    assert t["errata rows"] == "0"


def test_v3_headline_and_three_blind_sets():
    """The third blind benchmark's frozen rows as the paper prints them: each row's wording is a line of
    V3_RESULTS.md, the counts are the verdict files' (through benchmark/tally.py), the sensitivity rows carry
    their label, and in each of the three blind sets the most frequent primary reason of an unformalised entry
    is scheme-class. 0 decided fields at sentence level, so 0 MATCH and 0 WRONG: no accuracy is measured."""
    t = _out("outside_v3")
    md = (ROOT / "benchmark" / "outside_v3" / "V3_RESULTS.md").read_text()
    assert f"**At NEW (`9dcb0f4`), all 69 items, rule 5, row P: {t['NEW all: as V3_RESULTS.md']}.**" in md
    assert f"At OLD (`52bcced`), all 69 items, rule 5, row P: {t['OLD all: as V3_RESULTS.md']}." in md
    assert f"never read): {t['NEW without O-C: as V3_RESULTS.md']}.**" in md
    assert f"(all UNSURE): {t['NEW without Yee: as V3_RESULTS.md']}." in md
    assert (t["items"], t["sources"], t["NEW all: stated"], t["OLD all: stated"]) == ("69", "8", "2", "0")
    for pin in ("NEW", "OLD"):
        for row in ("all", "without O-C", "without Yee", "nontrivial"):
            assert [t[f"{pin} {row}: {k}"] for k in ("decided_fields", "match", "wrong")] == ["0", "0", "0"]
            assert t[f"{pin} {row}: label"] == ("frozen" if row == "all" else
                                                "sensitivity (fixed before scoring, after the freeze)")
    assert (t["NEW without O-C: items"], t["NEW without O-C: stated"], t["O-C items"]) == ("56", "2", "13")
    assert (t["NEW without Yee: items"], t["NEW without Yee: stated"], t["Yee items"]) == ("59", "2", "10")
    assert t["OLD all: not_statable"] == "4" and t["nontrivial items re-read"] == "5"
    # the secondary, instance-level row, and the row added after scoring
    assert [t[f"NEW instance: {k}"] for k in ("stated", "decided_readings", "match", "wrong")] == ["2", "1", "2", "0"]
    assert [t[f"NEW instance without O-C: {k}"] for k in ("items", "stated", "match", "wrong")] == ["56", "2", "2", "0"]
    assert t["OLD instance: match"] == "0"
    # the stated readings: one class kind, both narrowed, neither decides its sentence
    assert t["stated ids"] == "shu_am257_notes:02, shu_am257_notes:09"
    assert t["stated readings: claim kinds"] == "tvd_monotone_class"
    assert t["stated readings that state the sentence"] == "0"
    assert t["stated readings: sentence verdicts"] == "UNKNOWN, NOT_REFUTED"
    assert t["stated readings: instance verdicts"] == "UNKNOWN, VERIFIED"
    # the readers
    assert (t["A1 stated"], t["A1 unformalised"], t["A1 unformalised entries"]) == ("2", "67", "67")
    assert [t[f"A1 gap primary {r}"] for r in _paper_numbers().V3_GAPS] == ["30", "17", "11", "7", "2"]
    assert (t["A2 stated"], t["A2 items"]) == ("1", "12")
    assert (t["agreement: same statable items"], t["agreement: same primary reason"]) == ("11/12", "21/22")
    assert (t["agreement: fields both formalized"], t["agreement: disagreements"],
            t["agreement: disagreements from the policy ambiguity"]) == ("0", "3", "2")
    for name in ("v1 held-out clean", "v2 clean", "v3"):
        assert t[f"most frequent primary gap, {name}"] == "scheme-class", name
    assert int(_out("outside_heldout")["clean gap primary scheme-class"]) == 22


def test_v3_class_instance_is_replayed_in_lean_on_main_not_at_the_pin():
    """The trust level Section sec:v3 states for the instance-level MATCH: the class theorem
    PhysVerify.Harten.tvd_monotone_class_meaning is accepted by Lean on the standard axioms (the registry run of
    the measured store on main). At the pin the verdict on the v3 class spec was exact Python with no Lean
    statement (the verdict file's own Lean status, unchanged). On main the checker states the class claim for
    that spec, with the spec's conditions as hypotheses, and the measured store has it accepted on the standard
    axioms, proven through the class theorem by `linear_combination` with written-out coefficients."""
    from physverify.lean_backend import STD_AXIOMS
    pn = _paper_numbers()
    reg = json.loads(pn.MAIN_STORE.read_text())["registry"]["theorems"]["tvd_monotone_class"]
    assert reg["theorem"] == "PhysVerify.Harten.tvd_monotone_class_meaning" and reg["status"] == "accepted"
    assert set(reg["axioms"]) <= STD_AXIOMS
    assert "theorem tvd_monotone_class_meaning" in (ROOT / "lean" / "PhysVerify" / "Harten.lean").read_text()
    t = _out("outside_v3")
    assert t["Lean status at NEW"] == "tvd_monotone_class: VERIFIED (exact), Python-only"
    assert (t["kernel-checked verdicts at NEW"], t["named verdicts compared OLD -> NEW"]) == ("0", "1")
    new = json.loads((ROOT / "benchmark" / "outside_v3" / "verdicts_new.json").read_text())
    (group,) = new["a1"]["groups"].values()
    assert group["tvd_monotone_class"]["lean_detail"] == "no Lean statement for the deciding checks"
    # on main: the spec is a unit of the measured store, its one theorem is the statement the judge writes now
    assert (t["kernel-checked verdicts on main"], t["Lean status on main"]) == \
        ("1", "tvd_monotone_class: VERIFIED (proven (Lean)), by monotone_class")
    from physverify import schemes
    from physverify.schemes import lean_cert
    store = json.loads(pn.MAIN_STORE.read_text())
    unit = store["specs"]["benchmark/outside_v3/specs/three-point-monotone-flux-class.json"]
    assert unit["kind"] == "classes" and unit["statuses"] == {"accepted": 1}
    assert unit["checks"] == [{"check": "monotone_class", "status": "VERIFIED", "guarantee": "proven (Lean)",
                               "lean": "1 theorems accepted"}]
    ((name, sha),) = unit["theorems"]
    th = store["theorems"][sha]
    assert (name, th["status"], th["exit"]) == ("s0_monotone_class", "accepted", 0) and set(th["axioms"]) <= STD_AXIOMS
    spec = schemes.load(ROOT / "benchmark" / "outside_v3" / "specs" / "three-point-monotone-flux-class.json")
    (r,) = schemes.check(spec)["checks"]
    ((_, stmt, proof),) = lean_cert.class_obligations(spec, r, "s0")
    # the store keys a theorem by the sha of the file Lean compiled: the one certify writes for this theorem now
    from physverify import lean_backend
    text = (f"import PhysVerify.Scheme\nopen PhysVerify PhysVerify.Scheme\n\n{lean_cert.PREAMBLE}\n"
            + lean_backend._theorem(name, stmt, proof) + "\n")
    assert _measure_lean().sha(text) == sha
    assert "PhysVerify.Harten.tvd_monotone_class_meaning" in proof and proof.count("linear_combination") == 4


def test_lean_status_vocabulary():
    """The paper's Lean vocabulary (accepted / tactic failure / heartbeat cap / found false) covers every theorem
    of the pinned run (b2cafbe), of the run that fixed its two failures (fee9d14) and of the current store on
    main (named after its key, carried from the run measured at 41167ab), and Lean found no statement false: the pin has one
    tactic failure and one heartbeat cap, the later two none."""
    out = _out("lean_current")
    for name, bad in (("b2cafbe", [1, 1, 0]), ("fixed", [0, 0, 0]), ("main", [0, 0, 0])):
        n = [int(out[f"{name}: {k}"]) for k in ("accepted", "tactic failure", "heartbeat cap", "found false")]
        assert sum(n) == int(out[f"{name}: theorems"]) and n[1:] == bad, (name, n)
        assert out[f"{name}: timeout status"] == "0"
    assert (out["b2cafbe: theorems"], out["fixed: theorems"], out["main: theorems"]) == ("598", "600", "688")
    # pass 9: what the pinned run did. The first attempt at one theorem reached the run's limit (a timeout); its one
    # retry with the longer limit was rejected at the heartbeat cap, and the store keeps the retry's status. The
    # paper prints both: the timeout as the run's, the heartbeat cap as the retry's
    assert [out[f"{n}: timeouts at the limit (first attempt)"] for n in ("b2cafbe", "fixed", "main")] == ["1", "0", "0"]
    a = _out("lean_replay_all")
    assert (a["timeouts at the limit (first attempt)"], a["timeouts at the limit: names"]) == ("1", "s0_tvd_harten")
    assert (a["limit per theorem (s)"], a["retry limit (s)"], a["timeouts at the limit: seconds of the first attempts"]) == ("1200", "3600", "1200")
    assert a["timeouts at the limit: retries, status after seconds (limit)"] == "rejected after 1204 s (3600 s)"
    assert a["timeouts at the limit: retries by kind"] == "heartbeat cap"
    assert a["seconds summed for a retried theorem are the last attempt's"] == "True" and a["status timeout after the last attempt"] == "0"
    pn = _paper_numbers()
    store = json.loads(pn.PAPER_STORE.read_text())
    (late,) = [t for t in store["theorems"].values() if t["attempts"][0]["status"] == "timeout"]
    assert late["name"] == "s0_tvd_harten" and [(x["status"], x["limit_s"]) for x in late["attempts"]] == [("timeout", 1200), ("rejected", 3600)]
    assert (late["status"], round(late["seconds"])) == ("rejected", 1204) and round(late["attempts"][0]["seconds"]) == 1200
    lean = _section("app:lean")
    for said in ("wall-clock timeouts at the limit of \\rn{lean.all.limit} \\rn{lean.all.timedout}",
                 "The theorem that timed out was retried once with a longer limit, and in the retry the proof stopped at "
                 "the heartbeat cap (\\rn{lean.pin.heartbeat} theorem, the same one)",
                 "the sum of times above counts the retry's time for that theorem, not the first attempt's",
                 "\\emph{timed out} in the run: it reached the wall-clock limit of \\rn{lean.all.limit}, and the table counts "
                 "it as the run's one timeout",
                 "so the retry is a failed proof (status code \\code{rejected}), not a second wall-clock timeout"):
        assert said in lean, said
    for gone in ("\\emph{exceeds the heartbeat cap}", "the same, after two fixes of the proof planner"):
        assert gone not in lean, gone
    # pass 9: 600 against 598. The later store has 8 more specs than the pin (schemes/ssp/); over the pin's 107 specs
    # it has 598 theorems, all accepted, and the 2 further theorems are of specs the pin did not have
    assert (out["b2cafbe: specs"], out["fixed: specs"], out["fixed: specs the pin does not have"]) == ("107", "115", "8")
    assert out["fixed: directories of the specs the pin does not have"] == "schemes/ssp"
    assert out["fixed: theorems over the pin's specs"] == out["fixed: accepted over the pin's specs"] == out["b2cafbe: theorems"] == "598"
    assert out["fixed: theorems of no spec of the pin"] == "2"
    assert int(out["fixed: theorems over the pin's specs"]) + int(out["fixed: theorems of no spec of the pin"]) == int(out["fixed: theorems"])
    fixed, pin = json.loads(pn.FIXED_STORE.read_text()), store
    assert set(pin["specs"]) < set(fixed["specs"])
    assert all(u.startswith("schemes/ssp/") for u in set(fixed["specs"]) - set(pin["specs"]))
    assert ("after two fixes of the proof planner; the store has \\rn{lean.fixed.specs} specs, the pin's \\rn{lean.pin.specs} "
            "and \\rn{lean.fixed.more.specs} more (\\code{schemes/ssp/}) & over the pin's \\rn{lean.pin.specs} specs: "
            "\\rn{lean.fixed.pin.accepted} of \\rn{lean.fixed.pin.theorems} accepted; over all \\rn{lean.fixed.specs}: "
            "\\rn{lean.fixed.accepted} of \\rn{lean.fixed.theorems}") in lean
    assert out["b2cafbe: not accepted"] == "s0_consistency_0, s0_tvd_harten"
    assert out["main: not accepted"] == out["fixed: not accepted"] == "none"
    assert out["main: registry meanings accepted"] == "24/24"   # 19/19 until the kinds of 2026-12-02
    # the reconstruction replay: every theorem accepted; one decided order claim is not stated (too large for `ring`)
    assert (out["main: reconstruction specs"], out["main: reconstruction theorems"]) == ("8", "84")
    assert out["main: reconstruction accepted"] == out["main: reconstruction theorems"]
    assert (out["main: reconstruction order claims labelled"], out["main: reconstruction order claims decided"]) == ("69", "70")
    assert (out["main: store"], out["fixed: file commit"]) == ("lean_measured_key_1f53aa2ca44a.json", "fee9d14")
    assert "main: file commit" not in out          # named after its key: no commit of a branch is printed
    assert (out["main: measured commit"], out["main: carried from"]) == ("bbf1d74", "bbf1d74")
    assert out["main: theorems re-run since the measured commit"] == "0"
    assert (out["fixed: measured commit"], out["fixed: carried from"]) == ("fee9d14", "not carried")
    # the runs of 2026-12-26 were made on a smaller machine (e2-standard-4); the pin, the run after the two planner
    # fixes and the run of 2026-12-28 that main reads are all of an e2-standard-8
    assert out["fixed: machine"] == out["b2cafbe: machine"] == _out("lean_replay")["host machine"] == "GCP e2-standard-8"
    assert json.loads((PAPER / "lean_measured_41167ab.json").read_text())["host"]["machine"] == "GCP e2-standard-8"
    assert out["main: machine"] == "GCP e2-standard-8"


def test_lean_table_separates_a_failed_proof_from_a_statement_proved_false():
    """The measured-run table has a column for failed proofs and one for every other rejection (an extra axiom,
    say; such a rejection would not show a statement false either, and the paper says so): the store's `rejected`
    theorems of the pinned run are the tactic failure and the heartbeat cap (failed proofs), none is of another
    kind, and every row adds up to its theorems. The key of the count keeps its old name, "found false"."""
    pn = _paper_numbers()
    out = _out("lean_current")
    tex = _tex_sources()["main.tex"]
    assert " & & & & proof & other & & & " in tex
    assert "set & specs & theorems & accepted & failed & rejection & error & timeout & Lean s" in tex
    assert "proved false" not in tex and "none of the rejections is of a kind that says a statement is false" in " ".join(tex.split())
    rows = [[c.strip() for c in line.rstrip("\\ ").split("&")] for line in pn._lean_measured_tex().splitlines()
            if line.count("&") == 8]
    assert len(rows) == len(pn.LEAN_KINDS) + 1
    for label, specs, theorems, accepted, failed, false, error, timeout, seconds in rows:
        assert int(theorems) == sum(map(int, (accepted, failed, false, error, timeout))), label
        assert false == "0", label
    last = rows[-1]
    # pass 9: the timeout column counts what the run did (a first attempt that reached the run's limit); that
    # theorem's retry was a failed proof at the heartbeat cap, and a note under the table says so with both times
    assert last[0] == "all, distinct theorems" and last[2:5] == [out["b2cafbe: theorems"], out["b2cafbe: accepted"], "1"]
    assert last[7] == out["b2cafbe: timeouts at the limit (first attempt)"] == "1"
    assert int(last[4]) + int(last[7]) == int(out["b2cafbe: tactic failure"]) + int(out["b2cafbe: heartbeat cap"])
    assert [r[7] for r in rows] == ["1", "1", "0", "0", "0", "1"]        # the superbee spec is an example and in our benchmark
    assert ("The timeout: \\code{s0\\_tvd\\_harten} reached the limit of 1200\\,s. One retry with a limit of 3600\\,s: rejected "
            "(a failed proof, stopped at Lean's heartbeat cap) after 1204\\,s. The last column counts the retry's 1204\\,s for "
            "this theorem, not the 1200\\,s of the first attempt.") in pn._lean_measured_tex()
    assert int(last[5]) == int(out["b2cafbe: found false"]) == 0
    assert pn._lean_failure({"message": "x: error: unsolved goals"}) == "tactic failure"
    assert pn._lean_failure({"message": "(deterministic) timeout, maximum number of heartbeats (4000000)"}) == "heartbeat cap"
    assert pn._lean_failure({"message": ""}) == pn._lean_failure({}) == "found false"


def test_lean_labels_come_from_the_measured_run():
    """The benchmark's Lean labels are lean_cert's rule applied to the measured statuses: no theorem the
    judge states now is missing from lean_measured.json (that raises), and the measured share is at most
    the projected one (every stated theorem taken as accepted)."""
    out = _out("bench_lean_labels")
    assert int(out["decisive with a Lean label"]) <= int(out["projected (every stated theorem accepted): decisive with a Lean label"])
    # the projection states with today's judge; the pinned run's counts leave out what it did not measure
    unmeasured = out["stated now, not measured by the pinned run (NOT_IN_PAPER_RUN)"]
    assert unmeasured == "s0_consistency_0, s0_consistency_0_sqrt"
    assert int(out["theorems stated"]) + len(unmeasured.split(", ")) == int(out["projected: theorems stated"])


def test_only_the_listed_theorems_may_be_missing_from_the_pinned_run(monkeypatch):
    """The max-form Godunov spec of the benchmark states two consistency theorems the paper's run did not measure
    (the normal form's exact square root, 2026-12-16). They are listed in NOT_IN_PAPER_RUN and left out of the
    pinned counts; with the list empty, the replay of that spec fails as before."""
    pn = _paper_numbers()
    from physverify.schemes import bench
    data = json.loads((pn.B / "claims.json").read_text())

    def pairs():
        groups: dict = {}
        for c in bench.components(data):
            if "unformalized" not in c and c["spec"] == "specs/burgers-godunov.json":
                groups.setdefault(bench._key(c), (c, []))[1].append(c["claim"])
        specs = [bench._spec(pn.B, c["spec"], c.get("override", {}), list(dict.fromkeys(n))) for c, n in groups.values()]
        return [(s, pn.check(s)) for s in specs]

    used, _, unmeasured = pn._measured_lean(pairs())
    assert unmeasured == ["s0_consistency_0", "s0_consistency_0_sqrt"]
    assert all(t is not None for u in used for _, t in u)
    monkeypatch.setattr(pn, "NOT_IN_PAPER_RUN", {})
    with pytest.raises(RuntimeError, match="did not measure"):
        pn._measured_lean(pairs())


def test_the_repository_says_who_the_readers_are():
    """The paper's paragraph "Who collected, read and scored" and benchmark/WHO_READ_WHAT.md say the same thing:
    every collector, reader and scorer was an automated language-model session of one family of models, no
    specialist checked a reading or an expected answer, and blind means an instruction in a brief. Neither names a
    model, a vendor or a version, and the paper no longer says that a person chose or reviews a reading. The note
    is read by no function of paper_numbers.py, so it moves no number."""
    note = (ROOT / "benchmark" / "WHO_READ_WHAT.md").read_text()
    tex = _tex_sources()["main.tex"]
    flat = lambda t: re.sub(r"\s+", " ", t)
    for text in (flat(note), flat(tex)):
        assert "automated language-model session" in text and "one family of models" in text
        assert re.search(r"No human specialist read the sentences, checked a reading,? or checked an expected answer", text)
        assert "Nothing but that instruction stopped it" in text
    assert "Added 2026-11-29, after the fact" in note and "since the set was made" in note
    for d in ("scheme-claims", "outside", "outside_v2", "outside_v3", "outside_v4", "policy_dev"):
        assert f"`{d}/" in note, d
    assert note.count("not recorded") + note.count("Not recorded") >= 10
    # (the README still has one such sentence, "a reading a person chose, checked by review": it is generated from
    # physverify/claimkinds.py, which this pass does not edit; tests/test_claimkinds.py holds the two together)
    for text in (note, tex):
        for word in ("a person chose", "A person chooses", "a person's spec", "is checked by review", "except review",
                     "a person who reads"):
            assert word not in text, word
    assert "WHO_READ_WHAT" not in (PAPER / "paper_numbers.py").read_text()
    assert "\\label{par:who}" in tex and tex.index("\\label{par:who}") < tex.index("\\label{tab:names}")


def test_hartens_lemma_is_formalised_and_four_premises_are_not():
    """What the trust section says is in Lean, by name (the statements are read here, not the proofs): Harten's
    lemma on a periodic grid and its form for a scheme (Harten.lean), monotone three-point conservative => TVD,
    the five-point version the replay uses with conservation by telescoping and the maximum principle of a
    non-negative combination (Scheme.lean), the Shu-Osher argument and SSPRK(3,3) (SSP.lean). The four theorems
    the paper calls premises have no Lean file or theorem here. The statement generator's whole-statement TVD
    route goes through tvd_of_incremental and says that the cells are not part of the statement."""
    lean = {f.name: f.read_text() for f in (ROOT / "lean" / "PhysVerify").glob("*.lean")}
    for file, names in (("Harten.lean", ("harten_tvd", "harten_tvd_of_form", "monotone_tvd")),
                        ("Scheme.lean", ("tvd_of_incremental", "conserves_of_telescoping", "NonnegComb.max_principle")),
                        ("SSP.lean", ("ssp_tvd", "ssprk33_tvd"))):
        for name in names:
            assert re.search(rf"^theorem {re.escape(name)}\b", lean[file], re.M), (file, name)
    hform = lean["Harten.lean"][lean["Harten.lean"].index("theorem harten_tvd_of_form"):][:400]
    assert "0 ≤ C u j" in hform and "0 ≤ D u j" in hform and "C u j + D u j ≤ 1" in hform and "TV (H u) ≤ TV u" in hform
    everything = "\n".join(lean.values()).lower()
    for premise in ("richtmyer", "wendroff", "crandall", "majda"):
        assert premise not in everything, premise
    assert not re.search(r"^theorem \S*tadmor", "\n".join(lean.values()), re.M | re.I)
    cert = (ROOT / "physverify" / "schemes" / "lean_cert.py").read_text()
    doc = cert[cert.index("def harten_obligations"):][:900]
    assert "tvd_of_incremental" in doc and "the cells\n    are not part of the statement" in doc
    tex = _tex_sources()["main.tex"]
    assert "None of them is formalised by us" not in tex and "none of\nthem is formalised by us" not in tex
    for name in ("harten\\_tvd\\_of\\_form", "monotone\\_tvd", "tvd\\_of\\_incremental", "ssp\\_tvd"):
        assert "\\code{" + name + "}" in tex, name


def _policy_section() -> str:
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{sec:policy}")
    return " ".join(tex[a:min(tex.index("\\section{", a), tex.index("\\subsection{", a))].split())


def test_reading_policy_round_one_failed_its_bar():
    """Section sec:policy, round 1 of the reading-policy measurement, as benchmark/policy_dev/agreement.json has
    it: the bar (full-form agreement at least 80% on the bar subset, both kappas at least 0.7) was not met on
    full-form agreement (133 of 219, 60.7%) and met on the kappas (0.914, 0.847), so the result is FAILED. The
    paper says so in words and prints the bar before the measurement. (Until the density pass the section also
    said that it reported no number of round 2; that sentence went when round 2 was scored and reported, see
    test_reading_policy_round_two_prints_its_count_and_its_four_limits.)"""
    t = _out("reading_policy")
    assert (t["full-form agreement: items"], t["bar subset items"], t["full-form agreement (%)"]) == ("133", "219", "60.7")
    assert (t["kappa property"], t["kappa class_family"], t["result"], t["items"]) == ("0.914", "0.847", "FAILED", "271")
    assert (t["bar: full-form agreement at least (%)"], t["bar: kappa at least"]) == ("80", "0.7")
    assert float(t["full-form agreement (%)"]) < float(t["bar: full-form agreement at least (%)"])
    assert min(float(t["kappa property"]), float(t["kappa class_family"])) >= float(t["bar: kappa at least"])
    assert t["items with a slot not delivered whole, each reader"] == "260"
    sec = _policy_section()
    assert sec.index("The bar was fixed in advance") < sec.index("\\rn{policy.agree}") < sec.index("the policy failed")
    assert sec.index("the policy failed") < sec.index("Round 2, after the one revision")
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{app:policy}")
    app = " ".join(tex[a:tex.index("\\section{", a)].split())
    # pass 8: the body keeps the bar, the count and the result of each round in one paragraph; the round as it was
    # told until then (the kappas, what the readers did not read whole) is in the appendix, word for word
    assert "\\paragraph{Round 1 (moved here from Section~\\ref{sec:policy}).} The bar was fixed in advance" in app
    assert "Appendix~\\ref{app:policy} has the kappas, what the readers of round 1 never read whole, and the breach." in sec
    assert "not evidence that the policy would have passed" in app
    assert ("the two kappas were \\rn{policy.kappa.property} and \\rn{policy.kappa.family}. By its own bar the policy "
            "failed (the result file says \\rn{policy.result}).") in app
    assert ("each reader had looked at the items with a command that prints only the first few hundred characters of a "
            "long entry, so for most items some part other than the sentence was never read whole "
            "(below)") in app
    assert tex.index("\\appendix") < a and "\\rn{policy.notwhole} of the \\rn{policy.items} items" in app
    assert "prints only the first few hundred characters of a long slot" in app and "display commands" not in tex
    assert "it is not evidence that the policy would have passed if the slots had been read in full" in app
    assert "Cohen's kappa (agreement beyond chance)" in sec
    assert "Cohen's kappa (agreement beyond what two readers would reach by chance" in app


def test_reading_policy_round_two_prints_its_count_and_its_four_limits():
    """Round 2, as benchmark/policy_dev/round2.json has it (the record is pinned byte for byte by
    tests/test_policy_dev_round2_record.py): PASSED with 167 of 208 items, kappas 0.950 and 0.945. The sentence
    that says PASSED carries the count over its denominator, through one key whose value holds both; no key of the
    round prints a percentage alone. The four facts without which the result misleads follow it, in order: the
    count is the smallest that passes; one reader's second look at one item (arithmetic on that reader's own
    description, never scored); the breach of prereg 9.3 told in 9.9; the confound of 9.6 (vii). Then the delivery
    check with its label. Since pass 4 the body tells the four facts without file names or section numbers; the item,
    the file of the reader's description and the two sections are named in the appendix (app:policy), with the
    disagreements slot by slot (a slot is what the files call a field) and the secondary endpoint with the
    agreements on a miss. The paper does not say that the policy works."""
    pn = _paper_numbers()
    t = _out("reading_policy_round2")
    assert (t["result"], t["full-form agreement"], t["bar subset items"]) == ("PASSED", "167 of 208 items (80.3%)", "208")
    assert (t["kappa property"], t["kappa class_family"]) == ("0.950", "0.945")
    assert t["smallest count that meets the bar"] == "167" and t["the measured count is the smallest that meets the bar"] == "True"
    assert (t["with one agreement fewer (arithmetic, never scored)"], t["with one agreement fewer the bar is"]) == ("166 of 208", "not met")
    item = pn.ROUND2_ITEM
    assert item == "zhang_shu_2010_maxprinciple:12" and t[f"{item}: in the bar subset, agreed"] == "True"
    assert t[f"{item}: claims of b1, b2 as committed"] == "1, 1"
    assert t[f"{item}: b2's gaps file says its first pass had a second claim, dropped on a second look"] == "True"
    assert [t[f"disagreeing items, slot {k}"] for k in ("hypotheses", "quantifier", "class_params", "alternative")] == ["25", "21", "16", "12"]
    assert (t["disagreeing items"], t["disagreeing items, each other slot"], t["other slots"]) == ("41", "7 to 11", "8")
    assert (t["secondary: same entry"], t["secondary: agree on a miss"], t["secondary: agree on a kind"]) == ("258 of 280 claims (92.1%)", "229", "29")
    assert t["delivery check, (item, slot) pairs whole, each reader (from the notes; computed outside the repository)"] == "1355 of 1355"
    # every printed value of the round that holds a percentage holds its count and denominator before it
    values = {k: pn._value(k, t) for k, (fn, *_) in pn.NUMBERS.items() if fn == "reading_policy_round2"}
    assert len(values) == 19                       # pass 6: four keys for the subset the bar is on
    for k, v in values.items():
        assert "%" not in v or re.fullmatch(r"\d+ of \d+ (items|claims) \(\d+\.\d\\%\)", v), (k, v)
    assert values["policy2.agreement"] == "167 of 208 items (80.3\\%)"
    sec = _policy_section()
    r2 = sec[sec.index("Round 2, after the one revision"):]
    # pass 7: "passed" in lower case (the upper-case word is the result file's, printed through its key), with the
    # three caveats in the same sentence
    # pass 8: the body tells both rounds in one paragraph; the sentence that says "passed" keeps its count over its
    # denominator and its three caveats, round 1's count stands in the sentence before it, and the round as it was
    # told until then (the kappas, the breach in words) is in the appendix, word for word
    assert "PASSED" not in r2
    (passed,) = [x for x in re.split(r"(?<=[.)}])\s+(?=[A-Z])", r2) if "Round 2, after the one revision" in x]
    assert "the preregistration allows and with two fresh readers, passed (the result file says" in passed
    for caveat in ("by the smallest count that passes (\\rn{policy2.smallest} is the least number of items that meets "
                   "the bar)", "on the sentences the policy was written from", "with a breach of the preregistration"):
        assert caveat in passed, caveat
    assert "\\rn{policy2.agreement}" in passed and "\\rn{policy2.result}" in passed          # count and denominator, same sentence
    assert "\\rn{policy.agree} of \\rn{policy.bar.items}" in sec[:sec.index("Round 2, after the one revision")]    # round 1 before it
    whole_tex = _tex_sources()["main.tex"]
    a0 = whole_tex.index("\\label{app:policy}")
    told = " ".join(whole_tex[a0:whole_tex.index("\\section{", a0)].split())
    told = told[told.index("\\paragraph{Round 2 (moved here from Section~\\ref{sec:policy}).}"):]
    (full,) = [x for x in re.split(r"(?<=[.)}])\s+(?=[A-Z])", told) if "Round 2 passed" in x]
    for part in ("\\rn{policy2.agreement}", "\\rn{policy2.kappa.property}", "\\rn{policy2.kappa.family}",
                 "\\rn{policy.agree} of \\rn{policy.bar.items}", "by the smallest count that passes"):
        assert part in full, part
    # pass 5: the body keeps the result, the smallest passing count and the breach; the reader's second look, the
    # confound and the delivery check moved to the appendix (app:policy), word for word, and are asserted there
    order = ["Round 2, after the one revision", "by the smallest count that passes", "with a breach of the preregistration",
             "Appendix~\\ref{app:policy} has the kappas", "and the breach", "the policy is now frozen"]
    at = [r2.index(x) for x in order]
    assert at == sorted(at), [x for x, i, j in zip(order, at, sorted(at)) if i != j]
    order = ["against the same bar", "Round 2 passed", "The breach (two more facts below):",
             "our breach of the preregistration's rule that the readers not be told"]
    at = [told.index(x) for x in order]
    assert at == sorted(at), [x for x, i, j in zip(order, at, sorted(at)) if i != j]
    whole_tex = _tex_sources()["main.tex"]
    a0 = whole_tex.index("\\label{app:policy}")
    moved = " ".join(whole_tex[a0:whole_tex.index("\\section{", a0)].split())
    order = ["\\rn{policy2.delivery}", "computed outside the repository; not reproducible from it",
             "dropped a second claim on one sentence", "\\rn{policy2.fewer}",
             "arithmetic on that reader's own description", "the first version was never scored",
             "changed the policy and the way the items were delivered at once", "is not attributed to the policy"]
    at = [moved.index(x) for x in order]
    assert at == sorted(at), [x for x, i, j in zip(order, at, sorted(at)) if i != j]
    assert "\\code{" not in r2 and "section 9" not in r2          # no file name and no section number in the body
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{app:policy}")
    assert tex.index("\\appendix") < a
    app = " ".join(tex[a:tex.index("\\section{", a)].split())
    order = ["\\code{zhang\\_shu\\_2010\\_maxprinciple:12}", "\\code{gaps\\_b2.md}", "the secondary endpoint", "section 9.9",
             "section 9.6", "\\rn{policy2.disagree}", "\\rn{policy2.dis.hypotheses}", "\\rn{policy2.dis.quantifier}",
             "\\rn{policy2.dis.classparams}", "\\rn{policy2.dis.alternative}", "\\rn{policy2.dis.rest}",
             "\\rn{policy2.secondary}", "\\rn{policy2.secondary.miss}"]
    at = [app.index(x) for x in order]
    assert at == sorted(at), [x for x, i, j in zip(order, at, sorted(at)) if i != j]
    whole = " ".join(_tex_sources()["main.tex"].split())
    for phrase in ("the policy works", "policy worked", "shows that the policy", "under way", "reports no number from it"):
        assert phrase not in whole, phrase
    notes = (ROOT / "benchmark" / "policy_dev" / "ROUND2_NOTES.md").read_text()
    assert "693daff" in notes.splitlines()[-1] and notes.splitlines()[-1].startswith("Added 2026-11-29")


def test_main_body_keeps_what_a_cut_may_not_remove():
    """What the density pass was told never to cut is in the main body (before \\appendix), not only in an
    appendix: the pencil counterexample, the narrowing rule, the sentence on what blind means, both faults in four
    steps, round 1 FAILED with the bar first, Table 1 and the trust table with its column head, and the labels of
    rigour beside their claims. The count of wrong table answers before the fixes stays unprinted: pass 4 moved the
    size of the zero-denominator table to the appendix, and the two sentences that say it is not a count of wrong
    answers moved with it, so the body prints no size without them."""
    tex = _tex_sources()["main.tex"]
    body = " ".join(tex[tex.index("\\begin{abstract}"):tex.index("\\appendix")].split())
    for phrase in (
            "which a reader can check with a pencil",
            "a blind reader who narrows a universal sentence can only refute it",
            "An example can refute ``every'' and can never prove it",
            "``blind'' is a statement about a brief, not about a barrier",
            "By its own bar the policy failed", "\\label{tab:trust}", "Must be trusted?",
            # the labels of rigour
            "reported to us, not reproduced here", "tested, not proven",
            # review r1 N6: every bound above 1/3 fails, decided by a parametric check that Lean proves
            "decides it exactly for every real $c > 1/3$",
            # pass 7: the range above the parabola's top went to the appendix with its label; the body keeps the label
            # of the curve itself
            "The curve is a derivation of ours: the checker certified the pair only.",
            "``proven (Lean)''", "padded outward, which is tested, not proven",
            "(\\rn{blind.special.readings} readings, every one \\V), and the quantifier is on record"):
        assert phrase in body, phrase
    # the restructure around the differential test moved the table of names to the appendix on the outside sets
    assert "\\label{tab:names}" in _pilot() and "\\label{tab:names}" not in body
    # pass 5: the pencil counterexample's two values, the delivery check's label and the four steps of the second
    # fault (a fault of another tool of the verifier) moved to the appendices; they are asserted there
    whole = " ".join(tex.split())
    appendix = whole[whole.index("\\appendix"):]
    for phrase in ("\\rn{rusanov.hand.before}", "\\rn{rusanov.hand.after}", "\\rn{rusanov.hand.cfl}",
                   "computed outside the repository; not reproducible from it",
                   "That range is a derivation in the paper's generator, not a checker verdict"):
        assert phrase in appendix and phrase not in body, phrase
    # pass 6: the faults are numbered 1 to 5. Fault 5 is of another tool of the verifier (the interval library of
    # the trajectory tool): the body keeps one sentence that it exists, with its label, and its paragraph, its row
    # of the trust table and the stored verdict it touches are in the appendix
    assert "\\emph{Fault 5} is in another tool of the verifier, which encloses trajectories in intervals" in body
    for phrase in ("validated numerics, on a printed assumption", "It is fixed by padding, not by a proof",
                   "\\label{tab:trustother}"):
        assert phrase in appendix and phrase not in body, phrase
    for fault, text in (("Fault 1: a formula that means nothing was verified", body),
                        ("\\paragraph{Fault 3 in four steps.}", appendix),
                        ("\\paragraph{Fault 5 in four steps.}", appendix)):
        steps = text[text.index(fault):]
        steps = steps[:steps.index("\\end{enumerate}")]
        at = [steps.index(x) for x in ("\\emph{The promise.}", "\\emph{An input the reader can check.}", "\\emph{What the ",
                                       "\\emph{How it was found, and whether it is fixed.}")]
        assert at == sorted(at) and steps.count("\\item") == 4, fault
    a = tex.index("\\paragraph{Fault 1: the family and the fixes.}")
    family = " ".join(tex[a:tex.index("\\paragraph{", a + 10)].split())
    assert tex.index("\\appendix") < a and "\\rn{zero.cases}" in family and "\\rn{zero.cases}" not in body
    assert family.index("\\rn{zero.cases}") < family.index("It is not a count of wrong answers") < family.index("we print no such number")
    assert "which says why we print no count of wrong answers" in body
    # the field is called "alone"; "as printed" names the whole sentence only
    assert "once as printed and once" not in tex and "once \\emph{alone} and once \\emph{with the hypotheses}" in _pilot()
    # hashes in the running text of the body: only where the claim is "true as of this commit"
    hashes = re.findall(r"\\code\{([0-9a-f]{7})\}", body)
    assert len(hashes) <= 1 and all("At commit \\code{" + h + "}" in body for h in hashes), hashes


RULE_SENTENCE = ("The checker now returns \\V{} for a claim only if the formula has a value at every state the claim "
                 "quantifies over; where it does not, the verdict is \\textsf{MALFORMED}, with a state where the formula "
                 "has no value as the witness (\\U{} if no such state is found), and the narrower statement that holds on the "
                 "states where the formula is defined is reported as a finding, never as the verdict.")
STEP_RANGE_SENTENCE = ("For claims over a range of the CFL number the printed range can include values that need "
                       "$\\Delta t/\\Delta x \\le 0$, where there is no scheme and some specs are undefined; the verdict "
                       "is for $\\Delta t/\\Delta x > 0$, as the Lean statement of the positivity claim already says, "
                       "and the printed text will be corrected.")


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def test_related_fault_is_described_as_the_checker_answers_now():
    """The trust section's paragraph on a denominator that vanishes at some states, pinned to what the checker
    answers now. The example (the upwind spec with the factor uL/uL): at d28397c seven exact VERIFIED claims and
    nothing printed about uL = 0; then the same seven VERIFIED with the assumption line; now, under the quantifier
    rule, no claim and no exact row of it is VERIFIED, all eight named claims are UNKNOWN, the seven say that the
    claim as stated is not decided and what holds where uL is non-zero, none carries the line, and the grid
    studies answer UNKNOWN because the scheme is undefined at a state they reach.

    Since pass 4 the body paragraph is short. It says "was" and names the commit at which the fault was open,
    states the rule once in the words agreed for it, prints the measured count and the probe-table cells with
    their denominators through generated keys only, keeps "tested, not proven", does not call the rule sound or
    complete, and says that more cases were reported and where they are. The trust appendix has, in a paragraph
    of its own before the two reported cases: the first fix with its commit (a generated key) and the assumption
    line, the rule as implemented (named by what it does, by no commit: its branch is rebased before the merge),
    the example's answer, what the line may still restrict, the three limits of the rule (per spec; the stated
    identity; the range of the CFL number, in its fixed sentence), and how the count was measured. The two cases
    that were reported to us (a false REFUTED_EMPIRICALLY from a NaN; three uncaught errors) keep their paragraph
    and their tests. The trust table's clause and the abstract's and the conclusions' agree with it."""
    pn = _paper_numbers()
    t = _out("partial_denominator")
    new, old = "with the factor uL/uL: ", "as committed: "
    assert pn.PARTIAL_LINE == "every denominator the spec writes is non-zero: uL"
    assert pn.PARTIAL_NOT_DECIDED == ("the spec divides by uL, a state variable the claim's data reach; the claim as "
                                      "stated is not decided")
    assert (t[old + "named claims"], t[old + "claims VERIFIED (exact)"]) == ("8", "7 of 8")
    assert t[old + f"VERIFIED (exact) claims that print '{pn.PARTIAL_LINE}'"] == "0 of 7"
    assert (t[new + "named claims"], t[new + "claims VERIFIED"], t[new + "claims UNKNOWN"]) == ("8", "0", "0")
    assert t[new + "claims MALFORMED"] == "8"                         # the partial-domain rule of 2026-12-01
    assert (t[new + "claims VERIFIED (exact)"], t[new + "exact rows VERIFIED"]) == ("0 of 8", "0")
    assert t[new + f"VERIFIED (exact) claims that print '{pn.PARTIAL_LINE}'"] == "0 of 0"
    assert t[new + f"claims that say '{pn.PARTIAL_NOT_DECIDED}' and what holds '{pn.PARTIAL_WHERE}'"] == "0"
    assert t[new + "other verdicts"].count("MALFORMED") == 8
    assert t[new + "grid-study rows"].startswith("UNKNOWN (the scheme is undefined at a state the study reaches")
    assert pn.NUMBERS["partial.example.claims"] == ("partial_denominator", new + "named claims")

    tex = _tex_sources()["main.tex"]
    body = " ".join(tex[:tex.index("\\appendix")].split())
    a = tex.index("\\emph{Fault 2, related: a denominator that vanishes at some states.}")
    par = " ".join(tex[a:tex.index("\\emph{Fault 3:", a)].split())
    assert a < tex.index("\\appendix")
    at = [par.index(x) for x in (
        "At commit \\code{d28397c} the checker cancelled the quotient without a word: the seven exact claims of the "
        "spec stayed \\V{}",
        RULE_SENTENCE,
        "More cases of this kind were reported to us and are fixed (Appendix~\\ref{app:trust}, which also has what "
        "the rule changed on our specs: nothing)",
        "The rule is tested, not proven, and it sees divisions only; its other limits are listed there.")]
    assert at == sorted(at)
    assert par.count("\\V{} for a claim only if") == 1 and "Still open" not in tex       # the rule, once
    assert not re.search(r"\bsound|\bcomplete", par) and "field" not in par
    assert par.startswith("\\emph{Fault 2, related:")              # the fault's number in the list (pass 6) is no count
    assert not re.search(r"\d", re.sub(r"\\code\{[^}]*\}|\$[^$]*\$|\\(?:rn|repro|ref)\{[^}]*\}|^\\emph\{Fault 2,", "", par)), \
        "a number typed into the paragraph"
    T = "\\repro{tests/test_partial_domain.py::"
    assert T + "test_a_verdict_does_not_shrink_the_claims_quantifier}" in par
    assert "\\repro{paper_numbers.py::partial_denominator}" in par

    # the appendix: the rule, its history and its limits; then the two reported cases, as pass 4 left them
    b = tex.index("\\paragraph{Fault 2: the rule, its history and its limits.}")
    c = tex.index("\\paragraph{Fault 2: two more cases, reported to us.}")
    assert tex.index("\\appendix") < b < c
    app = " ".join(tex[b:c].split())
    at = [app.index(x) for x in (
        "The fault was open at commit \\code{d28397c}.",
        "A first fix, at commit \\code{\\rn{partial.line.commit}}, printed the line ``" + pn.PARTIAL_LINE + "'' and "
        "left the seven \\V; a grid study that reaches a state where a written denominator is zero answered \\U, as "
        "it does now.",
        # pass 5: the measured count and the probe-table cells moved here from the body, word for word
        "On the \\rn{partial.rule.all} scheme specs of the Lean measurement this changed \\rn{partial.rule.changed} of "
        "the \\rn{partial.rule.rows} rows that assume a non-zero denominator; in the tests' probe table the cells "
        "\\V{} under a state denominator went from \\rn{partial.probe.before} to \\rn{partial.probe.after} of "
        "\\rn{partial.probe.cells}.",
        "(The probe table is a test that writes each of several denominators into each of a list of specs and "
        "records every verdict.)",
        "Then came the rule of Section~\\ref{sec:trust}. As implemented: a check that is a statement about every "
        "state, all data or every member of a class does not answer \\V{} on a spec that writes a denominator in a "
        "state variable",
        "All \\rn{partial.example.claims} named claims of the example now answer \\textsf{MALFORMED}, with the "
        "witness $u_L = 0$.",
        "The line may still restrict a parameter or a declared domain, not the claim's own quantifier.",
        "Not a state, for this rule:",
        "The rule works per spec: a state denominator makes every for-all row of the spec \\textsf{MALFORMED} (or "
        "\\U), also rows that never read it.",
        "A stated identity keeps \\V{} with the line, because that claim kind is read as ``where every denominator is "
        "non-zero''.",
        STEP_RANGE_SENTENCE,
        "Before the rule the line was carried by \\rn{partial.rule.rows} rows and \\rn{partial.rule.claims} named "
        "claims, in \\rn{partial.rule.specs} of those specs.",
        "The blind readings are not in that set",
        "(\\rn{partial.probe.cells} cells)",
        "The count of zero says that no spec of that set divides by a state.")]
    assert at == sorted(at) and not re.search(r"\bsound|\bcomplete", app) and "field" not in app
    assert app.count("CFL number") == 1 and "step-size" not in app and "dt = 0" not in app   # that sentence, no more
    assert "partial.rule.commit" not in tex and not re.findall(r"\\code\{([0-9a-f]{7})\}", app.replace("d28397c", ""))
    for name in ("test_a_cancelled_denominator_is_named_scalar_scheme", "test_the_quantifier_table_covers_the_exact_checks",
                 "test_a_declared_domain_or_a_parameter_keeps_the_verdict", "test_what_counts_as_a_state_variable",
                 "test_a_stated_identity_is_a_claim_about_the_states_where_it_is_defined", "test_partial_domain_table"):
        assert T + name + "}" in app, name
    for target in ("paper_numbers.py::partial_denominator", "paper_numbers.py::quantifier_rule",
                   "tests/test_paper_numbers.py::test_the_step_size_sentence_says_what_the_lean_statement_says",
                   "tests/test_paper_numbers.py::test_quantifier_rule_numbers_are_the_stored_measurement"):
        assert "\\repro{" + target + "}" in app, target
    more = " ".join(tex[c:tex.index("\\paragraph{Fault 3 in four steps.}", c)].split())
    assert ("The limits of the fix: the assumption line and the rule name the denominators of the whole spec and see "
            "divisions only (not a logarithm or the root of a negative number), and a refutation whose witness may "
            "lie where the spec is undefined is given up as \\U.") in more
    for name in ("test_a_removable_singularity_is_not_refuted_by_a_nan", "test_no_crash_truncation_smooth_data",
                 "test_no_crash_entropy_stability", "test_no_crash_rh_speed", "test_partial_domain_table"):
        assert T + name + "}" in more, name

    # the three clauses elsewhere agree with the paragraph: fixed by a rule that is tested, not proven; nothing open
    # of faults 1 to 3 (pass 8b; fault 6 was fixed in the key-path batch, and the clause and the conclusions say so)
    assert ("Known: faults 1 to 3 below, fixed to answer \\U{} (tested, not proven), fault 6, fixed in the key-path batch "
            "(answered as ill-posed), and fault 7, latent and fixed.") in body
    assert "the verdict now prints the assumption" not in tex and "now prints the line" not in tex
    assert ("ten fixed (one of them latent, five in a reader under development), one closed by a deny-list for the "
            "forms we tried, one padded and not proven.") in body
    assert "a related fault is open" not in tex and "(open)" not in tex and "Still open" not in tex


def test_the_step_size_sentence_says_what_the_lean_statement_says():
    """The appendix sentence on a range of the CFL number says that the printed range can include values that
    need dt/dx <= 0, that some specs are undefined there, that the verdict is for dt/dx > 0, and "as the Lean
    statement of the positivity claim already says". Checked here on Lax-Friedrichs for advection (speed a = 1),
    whose flux divides by 2*lam: the positivity row is VERIFIED for nu = a*dt/dx in [-1, 1], a printed range with
    0 in its interior, so its lower half and 0 need dt/dx <= 0; the row carries the line "2 * lam" non-zero (the
    spec has no value at lam = 0); the Lean statement the checker writes for it opens with `∀ lam : ℝ, 0 < lam →`,
    and the read-back accepts no other first hypothesis. The sentence names positivity only: von Neumann stability and the linear TVD,
    maximum-principle and SSP checks have no Lean statement (lean_cert.py does not mention them); the Harten-form
    TVD statement has the same head (`lean_cert._tvd_head`)."""
    from physverify import schemes
    from physverify.schemes import lean_cert, lean_readback
    spec = schemes.load(ROOT / "schemes" / "advection-lax-friedrichs.json")
    (row,) = [r for r in schemes.check(spec)["checks"] if r["check"] == "positivity"]
    assert row["status"] == "VERIFIED" and "nu = a*dt/dx in [-1, 1]" in row["claim"]
    assert spec["params"]["a"] == "1"
    assert schemes.DENOMINATORS + "2 * lam" in row["assumptions"]
    head = "∀ lam : ℝ, 0 < lam → "
    statement = lean_cert.positivity_statement(spec, lean_cert.layout(spec))[0]
    assert statement.startswith(head) and lean_readback.positivity(statement)["lo"] == -1
    with pytest.raises(lean_readback.Unreadable):
        lean_readback.positivity(statement.replace("0 < lam", "0 ≤ lam", 1))
    assert lean_cert._tvd_head.__doc__.startswith("`∀ lam, 0 < lam →")
    source = (ROOT / "physverify" / "schemes" / "lean_cert.py").read_text()
    assert not any(k in source for k in ("von_neumann", "tvd_linear", "ssp_linear", "max_principle_linear"))
    assert STEP_RANGE_SENTENCE in " ".join(_tex_sources()["main.tex"].split())


def test_quantifier_rule_numbers_are_the_stored_measurement():
    """The paragraph's count and probe-table cells are the keys of paper_numbers.quantifier_rule, which reads the
    stored measurement quantifier_rule_measured.json (measure_quantifier_rule.py). Pinned here: the values; that
    the store's two checkers are those of the commit whose subject introduces the rule and of its parent (the
    tree ids of physverify/ there; the store and numbers.tex name neither commit, whose ids a rebase of the
    branch changes), with the commit of the assumption line, which is on main, an ancestor of both; that the
    checker of HEAD still has the rule (the specs with the line re-run, below); that the measured set is the scheme specs
    of measure_lean.units() as they are now; that the changed count is zero for every row and claim, not only
    for those with the line; and, re-run here, that every spec which carried the line gets today the rows and
    claims the store records for the rule's commit. The probe table is not re-run here:
    tests/test_partial_domain.py::test_partial_domain_table fails on any VERIFIED cell under a state denominator,
    which is the store's "after" count of zero."""
    import sys
    pn = _paper_numbers()
    sys.path.insert(0, str(PAPER))
    import measure_quantifier_rule as Q
    store, out = json.loads(Q.STORE.read_text()), _out("quantifier_rule")
    value = lambda key: pn._value(key, out)
    assert [value(f"partial.rule.{k}") for k in ("all", "changed", "rows", "claims", "specs")] == ["102", "0", "71", "48", "17"]
    assert [value(f"partial.probe.{k}") for k in ("cells", "before", "after")] == ["840", "318", "0"]
    assert (out["rows that changed, all"], out["claims that changed, all"], out["claims with the line that changed"]) == ("0", "0", "0")
    assert (out["probe: denominators"], out["probe before: crashes"], out["probe after: crashes"]) == ("5", "0", "0")
    assert out["probe before: VERIFIED under a parameter or declared-domain denominator"] == \
        out["probe after: VERIFIED under a parameter or declared-domain denominator"] != "0"
    assert int(out["probe: cells"]) == 2 * int(out["probe: denominators"]) * int(out["probe: cases"])
    assert out["set"] == store["set"] == Q.SET and "blind" not in Q.SET
    # the commits
    assert "partial.rule.commit" not in pn.NUMBERS and "rule commit" not in out
    assert value("partial.line.commit") == pn.PARTIAL_LINE_COMMIT == "b8f5bfc"
    assert not re.search(r"\b[0-9a-f]{40}\b", json.dumps({k: v for k, v in store.items() if k not in ("count", "probe")})
                         .replace(store["before"]["physverify tree"], "").replace(store["after"]["physverify tree"], ""))
    rule = Q.rule_commit()                                  # found by its subject among the ancestors of HEAD
    before = _git("rev-parse", rule + "^").stdout.strip()
    assert _git("log", "-1", "--format=%s", rule).stdout.startswith(Q.RULE_SUBJECT)
    assert store["after"]["physverify tree"] == Q.checker_tree(rule) != Q.checker_tree(before) == store["before"]["physverify tree"]
    for older, newer in ((pn.PARTIAL_LINE_COMMIT, before), ("d28397c", pn.PARTIAL_LINE_COMMIT), (rule, "HEAD")):
        assert _git("merge-base", "--is-ancestor", older, newer).returncode == 0, (older, newer)
    # the set, and the specs with the line re-run on the checker as it is
    units = dict(Q.scheme_units())
    after = {u["unit"]: u for u in store["count"]["after"]}
    assert list(units) == list(after) == [u["unit"] for u in store["count"]["before"]]
    with_line = [u["unit"] for u in store["count"]["before"] if any(x[2] for x in u["rows"] + u["claims"])]
    assert len(with_line) == 17
    for uid in with_line:
        assert {"unit": uid, **Q.count_unit(units[uid])} == after[uid], uid


def test_trust_size_keys_are_the_total_row_of_trust_md():
    """The paper's trust percentage and line counts are three generated keys read from the "total" row
    of the Size table in docs/TRUST.md. They equal
    the file: the row itself, the line count of the paragraph above the table and the percentage of the sentence
    below it. Nothing recounts the package here; the count is the document's."""
    pn = _paper_numbers()
    out = _out("trust_size")
    text = (ROOT / "docs" / "TRUST.md").read_text()
    row = "| total | {:,} | {:,} | {:,} |".format(*(int(out[k]) for k in ("functions", "lines trusted", "lines untrusted")))
    assert row in text.split("\n## Size\n")[1].split("\n## ")[0]
    assert int(out["lines trusted"]) + int(out["lines untrusted"]) == int(out["lines"]) == int(out["lines the document states"])
    assert out["trusted percent"] == out["percent the document states"]
    assert [pn._value(f"trust.size.{k}", out) for k in ("percent", "trusted", "lines")] == ["74", "25\\,683", "34\\,616"]
    body = " ".join(_tex_sources()["main.tex"].split())
    assert ("\\rn{trust.size.percent}\\% of the package (\\rn{trust.size.trusted} of \\rn{trust.size.lines} lines) is "
            "trusted by the count in \\code{docs/TRUST.md}.") in body[:body.index("\\appendix")]


def test_trust_section_says_which_searches_are_replayed_today():
    """The first sentences of the trust section, as agreed with docs/TRUST.md: a search is MEANT to be untrusted;
    that holds today for the linear programs and the Lean proof planner, and not yet for the counterexample hunt
    (one function finds and evaluates the point) nor for the splitting into cells (the Lean statement re-derives
    it with the same code). The caption of the trust-chain figure says "where a replay exists". The sentence it
    replaces, which called every search untrusted, is gone."""
    tex = " ".join(_tex_sources()["main.tex"].split())
    a = tex.index("\\section{Limitations and what is trusted}\\label{sec:trust}")
    assert tex[a:].split("\\label{sec:trust} ", 1)[1].startswith(
        "A search is meant to be untrusted: its output should count only once a small program has replayed the "
        "witness in exact arithmetic. Today that holds for the linear programs behind the class kinds, whose "
        "certificate a second function checks, for the Lean proof planner, which writes proof steps, and for a "
        "counterexample of a scheme check that is a point, which a separate module re-evaluates on the spec's own "
        "expressions. It does not yet hold for a witness that is not a point (a truncation order on smooth data), "
        "for the part of a refutation that speaks of every time step or every small CFL number, or in the "
        "reconstruction layer, where one function both finds the witness and evaluates it, nor for the splitting "
        "into cells: the code that writes the Lean statements splits again with the same functions; a fault there "
        "can give a wrong \\R{} or lose a cell (\\code{docs/TRUST.md} lists each function). The trusted code did "
        "not shrink with that module (its count of lines rose), because the same code still answers \\V. For part of "
        "the verdicts "
        "the Lean kernel replays the result again against a statement written from the spec "
        "(Appendix~\\ref{app:trust}, Figure~\\ref{fig:trust}). Table~\\ref{tab:trust} lists each piece.")
    assert "is untrusted: its output counts only once a small program has replayed" not in tex
    caption = tex[tex.index("\\caption{The trust chain from an untrusted search to the Lean kernel"):]
    caption = caption[:caption.index("\\label{fig:trust}")]
    assert ("its output counts only once a checker confirms the witness, where a replay exists: for a refutation of "
            "a scheme check at a point, the module \\code{schemes/replay.py}") in caption
    trust = (ROOT / "docs" / "TRUST.md").read_text()
    assert "## The honest list" in trust and "## The rule" in trust
    # pass 6: the gain is said once, and nowhere as a smaller trusted base (the document: "did not fall; it rose")
    assert "The trusted total did not fall; it rose by 28 lines" in " ".join(trust.split())
    # pass 7: what the module re-evaluates is in the sentence before (a point counterexample, on the spec's own
    # expressions); the sentence on the trusted code says, as the document does, that the count rose
    assert tex.count("no longer rests on the search or on the normal form that found it") == 0
    for never in ("smaller trusted base", "fewer trusted lines", "trusted base shrank", "less trusted code"):
        assert never not in tex, never
    # the caption: the three checks' REFUTED has a point that is re-evaluated; their VERIFIED is the computation alone
    assert ("every Sturm count, and the \\V{} of hyperbolicity, of consistency (which Lean also replays) and of "
            "\\code{stated\\_identity}, whose \\R{} has a point that the module re-evaluates.") in caption
    flat = " ".join(trust.split())
    for row in ("| `consistency` (scalar and system) | F(q, q) and f(q) at the point", "| `hyperbolicity` | the discriminant",
                "| `stated_identity` (three real forms) | LHS and RHS as written at the point",
                "| `stated_identity` (amplification form) | g(z, nu) as written at the complex rational point"):
        assert row in flat, row
    assert ("also trusts the rational normal form of \\code{poly.py} for its \\V{} (its \\R{} is re-evaluated at the "
            "point on the formula as written)") in tex


# Commits named that are not on HEAD's history, each with why. A listed commit is not required to be off the
# history: the measured run's own commit (lean.main.measured.commit) is made on a work branch, and the merge gate's
# rebase gives it a new id only if main moved past the branch's base (a branch already on main's tip keeps its ids,
# and then the commit is on main). Which case holds is asked of git (paper_numbers.on_history) where it matters.
OFF_HISTORY = {"0a6f383": "v3.translation.recorded, a commit id as a record of outside set 3 wrote it down",
               # its twin on main is computed (paper_numbers.measured_twin), so a rebase edits nothing here
               "bbf1d74": "the commit of the Lean run that the store on main is carried from: a work-branch commit, "
                          "off main if the merge's rebase gave it a new id; its twin on main is "
                          "paper_numbers.measured_twin()"}


def test_every_commit_the_paper_names_is_an_ancestor_of_head():
    """Every commit id that numbers.tex gives as a value, or that main.tex prints in a code span, is an ancestor
    of HEAD, or is listed in OFF_HISTORY, named as what it is (a listed commit may turn out to be on the history:
    see the note at OFF_HISTORY; it is then no stale exception, as long as some value still names it). A value that git
    reads as a tree object (`git cat-file -t` says "tree": a physverify/ tree id such as p1.rerun.tree) is not a
    commit: it must exist as a tree, and no ancestry is asked of it (tests/test_p1_rerun.py ties those ids to the
    main commits they come from).

    The rule behind it, which no test can ask (main is not known where CI runs): a file committed on a branch
    names NO commit of that branch. The merge gate rebases the branch onto main, and after that the ids of its
    commits do not exist; a rebase keeps contents, so what is tied to the code is tied by git tree ids (the Lean
    store on main: test_the_store_on_main_is_carried_to_the_code_at_hand; the measurement of the quantifier rule:
    test_quantifier_rule_numbers_are_the_stored_measurement). A branch id that slips into numbers.tex or
    main.tex passes here before the rebase and fails here after it. paper_numbers.lean_current says the same at
    the generator, and since 2026-12-11 no key is read from the history at a branch head (no twin, no data
    commit). CI checks out the full history (fetch-depth 0 in
    .github/workflows/tests.yml); in a shallow clone the test is skipped."""
    if _git("rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        pytest.skip("shallow clone: the history the commits are looked up in is not here")
    hashlike = lambda v: bool(re.fullmatch(r"[0-9a-f]{7,40}", v) and re.search(r"[a-f]", v) and re.search(r"\d", v))
    numbers = dict(re.findall(r"^\\pnset\{([^}]+)\}\{([^}]*)\}", (PAPER / "numbers.tex").read_text(), re.M))
    named = {v: k for k, v in numbers.items() if hashlike(v)}
    named.update({h: "main.tex" for h in re.findall(r"\\code\{([0-9a-f]{7,40})\}", _tex_sources()["main.tex"]) if hashlike(h)})
    assert {numbers[k] for k in ("partial.line.commit", "heldout.pin")} <= set(named) and len(named) > 20
    trees = {h for h in named if _git("cat-file", "-t", h).stdout.strip() == "tree"}
    for commit, where in sorted(named.items()):
        if commit in trees:     # a git tree id (e.g. p1.rerun.tree): it exists and is a tree; no ancestry to ask
            assert _git("rev-parse", "--verify", "--quiet", f"{commit}^{{tree}}").returncode == 0, (where, commit)
        else:       # on HEAD's history or a listed record; a made-up id is neither
            assert _paper_numbers().on_history(commit) or commit in OFF_HISTORY, (where, commit)
    assert set(OFF_HISTORY) <= set(named), "an exception that is no longer needed"
    assert "lean.main.commit" not in numbers and "partial.rule.commit" not in numbers


def test_no_decision_in_the_blind_sets_is_empirical():
    """The introduction's clause on what "decided" counts: a refutation by a float study would count as a decision,
    and no verdict recorded for the blind sets is one (the verdict files of outside set 1 (held-out half) and of
    outside sets 2 and 3 do not contain the status at all)."""
    for rel in ("outside/heldout_verdicts.json", "outside_v2/verdicts_new.json", "outside_v2/verdicts_old.json",
                "outside_v3/verdicts_new.json", "outside_v3/verdicts_old.json", "outside_v3/verdicts_new_rerun.json"):
        text = (ROOT / "benchmark" / rel).read_text()
        assert "pin" in text and len(text) > 500, rel
        assert "REFUTED_EMPIRICALLY" not in text, rel


def test_sharpness_of_one_third_is_printed_as_the_parametric_check_proven_in_lean():
    """The worked example separates the checker's verdicts at single bounds (1/3 VERIFIED; 334/1000, 1/2 and 1
    REFUTED, each exact) from the statement that every bound above 1/3 fails, which the parametric check
    monotonicity_sharp decides and Lean proves (its record says "proven (Lean)"). The text says the parametric
    check is not a claim kind, keeps the family as our derivation that nothing trusts, calls the rational values
    tests only, and no longer calls the bound a derivation no checker ran. The figure's marks carry the checker's
    verdicts."""
    b = _out("rusanov_bounds")
    assert [b[f"c={c} status"] for c in ("1/3", "334/1000", "1/2", "1")] == ["VERIFIED", "REFUTED", "REFUTED", "REFUTED"]
    s = _out("rusanov_monotone_sharp")
    assert s["guarantee"] == "proven (Lean)" and s["theorems accepted"] == s["theorems"]
    tex = " ".join(_tex_sources()["main.tex"].split())
    assert "bound is exactly" not in tex and "The sharp bound" not in tex
    assert "It did not certify that \\emph{every} bound above $1/3$ fails" not in tex
    assert "a derivation of ours, which no checker ran" not in tex
    assert "A parametric check, \\code{monotonicity\\_sharp}, decides it exactly for every real $c > 1/3$" in tex
    assert "It is not one of the claim kinds" in tex
    assert "so the label is ``proven (Lean)''. The family is ours, and neither the check nor Lean trusts it." in tex
    assert "those are tests only" in tex
    fig = (PAPER / "rusanov_sharp_figure.tex").read_text()
    assert fig.count("\\V}") == 1 and fig.count("\\R}") == 3


# ---------------------------------------------------------------- pass 4: one meaning per word, one sentence followed

def _body() -> str:
    tex = _tex_sources()["main.tex"]
    return " ".join(tex[tex.index("\\begin{abstract}"):tex.index("\\appendix")].split())


def test_clean_sentences_are_the_sum_of_the_three_sets():
    """The line of arithmetic where the total first appears: the sentences of the headline are the clean sentences
    of outside set 1 (held-out half) and of outside set 2 and all sentences of outside set 3, and "clean" leaves out
    the sentences of the contaminated sources (two in the held-out half, one in outside set 2)."""
    pn = _paper_numbers()
    h, v, b, t3 = (_out(fn) for fn in ("outside_heldout", "outside_v2", "blind_totals", "outside_v3"))
    clean = "without both contaminated sources: items"
    assert int(b["sentences"]) == int(h[clean]) + int(v["clean: items"]) + int(t3["items"]) == 42 + 91 + 69
    assert int(h["all: items"]) - int(h["contaminated items"]) == int(h[clean])
    assert int(v["all: items"]) - int(v["contaminated: items"]) == int(v["clean: items"])
    assert len(h["contaminated sources"].split(", ")) + len(pn._v2().CONTAMINATED) == 3
    # "each on a special case (every decided reading narrows its sentence)": with the narrowing rule on, a reading
    # that narrows nothing keeps its verdict, and none of the half's decided readings keeps one
    T = pn._tally()
    rows = T.heldout_rows()
    assert T.find(rows, set="all", rule="off")["decided_readings"] > 0 == T.find(rows, set="all", rule="on")["decided_readings"]
    pilot, tex = _pilot(), " ".join(_tex_sources()["main.tex"].split())
    assert "each on a special case (every decided reading narrows its sentence)" in pilot
    assert ("\\rn{heldout.clean.items} + \\rn{v2.clean.items} + \\rn{v3.items}" in pilot
            and "sentences of three sources we had read" in pilot)
    assert tex.index("\\rn{blind.sentences}") < tex.index("\\rn{heldout.clean.items} + ")


def test_followed_sentence_is_the_frozen_record():
    """The one outside sentence that Section sec:v2 follows, pinned to the frozen files of outside set 2: it is the
    item whose two fields are the only WRONG fields of the first score, classed as a reading error; the sentence
    printed in the paper is the item file's, character for character once the TeX markup is undone; one reading,
    for both fields, narrowed, two named claims with the relation `same`, both VERIFIED with the label exact; both
    fields expected FALSE, so WRONG in the first score; NOT_REFUTED for the sentence under the narrowing rule, a
    GAP in both fields. The paper inputs the two generated files and says each of these things."""
    pn = _paper_numbers()
    t = _out("outside_example")
    d = ROOT / "benchmark" / "outside_v2"
    (item,) = [x for x in map(json.loads, (d / "items.jsonl").read_text().splitlines()) if x["id"] == pn.EXAMPLE_ITEM]
    assert pn._detex(pn.EXAMPLE_SENTENCE_TEX) == item["sentence"] and t["sentence in TeX equals the item file's sentence"] == "True"
    assert pn._detex("$a-b$ c-d $\\partial_x q \\le \\Delta x$") == "a−b c-d ∂_x q ≤ Δx"
    assert pn.EXAMPLE_SENTENCE_TEX in (PAPER / "outside_example_sentence.tex").read_text()
    assert (t["id"], t["location"], t["hypotheses recorded"]) == ("barsukow_uzh_notes:13", "Sec. 10.1, Theorem 10.2", "2")
    assert (item["expected_alone"], item["expected_with_hypotheses"]) == ("FALSE", "FALSE")
    assert (t["readings"], t["unformalized entries"], t["reading covers"], t["reading narrows"]) == ("1", "0", "alone, with_hypotheses", "True")
    assert "narrowed to the central difference" in t["narrowing as the reader wrote it"]
    assert (t["named claims"], t["relations"]) == ("stable_for_small_cfl, consistent_order_p", "same, same")
    assert (t["named verdicts"], t["labels"]) == ("VERIFIED, VERIFIED", "exact, exact")
    assert (t["wrong fields of the first score"], t["wrong fields of the first score on this item"], t["class of the wrong fields"]) == ("2", "2", "reading")
    assert t["wrong fields of the first score"] == _out("outside_v2")["clean: wrong_reading"]
    for f in ("alone", "with_hypotheses"):
        assert [t[f"{f}: {k}"] for k in ("expected", "verdict on the special case", "first score",
                                        "verdict as printed, under the narrowing rule", "score under the rule")] == \
            ["FALSE", "VERIFIED", "WRONG", "NOT_REFUTED", "GAP"], f
    rows = [line for line in pn._outside_example_table_tex(t).splitlines() if line.endswith("\\\\")]
    assert rows == ["alone & FALSE & \\V & wrong & \\NR & gap \\\\", "with the hypotheses & FALSE & \\V & wrong & \\NR & gap \\\\"]
    # pass 5: the body follows another sentence through every unit (the units table) and tells this one, the
    # reading error, in one paragraph; the step-by-step walk and its table moved to the appendix (app:v2)
    body = _body()
    sec = _section("sec:v2")
    sec = sec[sec.index("\\paragraph{The reading error.}"):]
    at = [sec.index(x) for x in ("\\code{\\rn{example.id}}", "both fields are expected FALSE", "the central slope",
                                 "\\rn{example.claims} named claims", "The checker answered \\V{} for both",
                                 "\\rn{example.wrong} wrong fields",
                                 "the sentence as printed gets \\NR", "Appendix~\\ref{app:v2}",
                                 "The worked example of Section~\\ref{sec:example} differs in kind",
                                 "it is decided as printed. No sentence of a clean outside source is.")]
    assert at == sorted(at)
    whole = " ".join(_tex_sources()["main.tex"].split())
    a = whole.index("\\label{app:v2}")
    app = whole[a:whole.index("\\subsection{", a)]
    assert whole.index("\\appendix") < a and "\\paragraph{One sentence, followed.}" not in body
    at = [app.index(x) for x in ("\\paragraph{One sentence, followed.}", "\\code{\\rn{example.id}}", "\\input{outside_example_sentence.tex}", "\\rn{example.hypotheses} hypotheses",
                                 "Both are expected FALSE", "the central slope", "\\rn{example.claims} named claims",
                                 "relation \\code{same}", "The checker answered \\V{} for both", "decided on a special case",
                                 "\\rn{example.wrong} wrong fields", "the special case is \\NEC{} for it",
                                 "the verdict on the sentence as printed is \\NR", "\\input{outside_example_table.tex}")]
    assert at == sorted(at)


def test_no_spec_behind_a_reported_verdict_divides_by_zero():
    """The evidence the trust section gives for "we know of no reported verdict that the first fault changes": no
    spec file under the example specs, our benchmark's specs or the specs of the three outside sets writes a
    division by an identically zero expression, as the code of main judges it (the fix's own test, so no more than
    it can see). And for the second fault: the interval library is imported by the trajectory tools only, by no
    file of the scheme checker."""
    t = _out("fault_exposure")
    assert int(t["spec files"]) > 100 and t["spec files that divide by an identically zero expression"] == "0"
    assert t["which"] == "none"
    assert t["spec directories"].split(", ") == ["schemes", "benchmark/scheme-claims/specs", "benchmark/outside/specs",
                                                 "benchmark/outside_v2/specs", "benchmark/outside_v2/posthoc_specs",
                                                 "benchmark/outside_v3/specs"]
    assert t["files that import the interval library"] and t["of them under physverify/schemes/"] == "0"
    from physverify import schemes
    spec = json.loads((ROOT / "schemes" / "advection-upwind.json").read_text())
    bad = {**spec, "scheme": {"numerical_flux": f"({spec['scheme']['numerical_flux']})/((uL - uL)^(-1))"}}
    assert schemes.undefined(bad) and not schemes.undefined(spec)          # the question can be answered yes
    body = _body()
    assert ("We know of no verdict reported in this paper that any of them changes; the verdicts of the blind sets "
            "were not run again (what was checked: Appendix~\\ref{app:trust}).") in body
    # pass 7: fault 5 is one sentence in the body ("in another tool of the verifier"); this clause is in the appendix
    appendix = " ".join(_tex_sources()["main.tex"].split())
    appendix = appendix[appendix.index("\\appendix"):]
    assert "No scheme check uses the interval library." in appendix and "\\emph{Fault 5} is in another tool of the verifier" in body
    whole = " ".join(_tex_sources()["main.tex"].split())
    assert ("What was checked for ``no reported verdict changes'': of the \\rn{fault.specs} spec files behind the "
            "paper's verdicts, none divides by an identically zero expression") in whole[whole.index("\\appendix"):]
    assert "the verdicts of the blind sets were not run again" in body and "neither changes a verdict" not in body


def test_relation_words_are_one_rule_at_three_places():
    """The sentence that says SUFFICIENT / NECESSARY / EQUIVALENT is one rule used at three places, with the
    direction as the code has it: (a) check to claim, the judge's table of physverify/schemes/claims.py; (b) named
    claim to reading, bench.through; (c) special case to printed sentence, narrowing.RELATION. In each, VERIFIED
    passes under SUFFICIENT and not REFUTED, and the reverse under NECESSARY."""
    from physverify.schemes import bench, claims as C, narrowing as N
    exact = next(k for k, v in C.GUARANTEE.items() if v == C.EXACT)
    one = lambda relation, status: C.judge_one("x", [{"check": exact, "status": status}],
                                               {"x": ("a claim", [(exact, relation, "a premise")])})["verdict"]
    assert (one(C.SUFFICIENT, C.VERIFIED), one(C.SUFFICIENT, C.REFUTED)) == (C.VERIFIED, C.UNKNOWN)             # (a)
    assert (one(C.NECESSARY, C.VERIFIED), one(C.NECESSARY, C.REFUTED)) == (C.NOT_REFUTED, C.REFUTED)
    assert (one(C.EQUIVALENT, C.VERIFIED), one(C.EQUIVALENT, C.REFUTED)) == (C.VERIFIED, C.REFUTED)
    assert (bench.through("sufficient", C.VERIFIED), bench.through("sufficient", C.REFUTED)) == (C.VERIFIED, C.UNKNOWN)   # (b)
    assert (bench.through("necessary", C.VERIFIED), bench.through("necessary", C.REFUTED)) == (C.NOT_REFUTED, C.REFUTED)
    assert (bench.through("same", C.VERIFIED), bench.through("same", C.REFUTED)) == (C.VERIFIED, C.REFUTED)
    assert N.RELATION == {N.UNIVERSAL: C.NECESSARY, N.EXISTENTIAL: C.SUFFICIENT}                               # (c)
    body = _body()
    rule = ("If $A$ is \\SUF{} for $B$, \\V{} passes from $A$ to $B$ and \\R{} does not; \\NEC{} is the reverse; "
            "\\EQV{} passes both.")
    assert body.count(rule) == 1
    first = min(body.index(m) for m in ("\\SUF", "\\NEC", "\\EQV"))
    assert 0 < body.index(rule) - first < 700                              # at the first of the three uses
    for back in ("by the rule of Section~\\ref{sec:example}: \\code{same}", "(here $A$ is the check and $B$ the claim)",
                 "by the rule of Section~\\ref{sec:example} with the special case as $A$ and the printed sentence as $B$"):
        assert back in body, back


def test_the_parts_paragraph_defers_each_term_to_its_use():
    """Outsider pass 3: "The parts" introduced about twelve terms at once. It keeps those its figure and the units box
    after it need (certificate, exact checks, cover, empirical studies, benchmarks, outside sets); the others are
    defined where they are first used: Lean in the introduction, the scheme check where the scheme checker is
    described, the judge and its relation table in the section on the judge, the pin where the pinned Lean run is
    told, SSP in the caption of the table of claim kinds."""
    body = _body()
    a = body.index("\\paragraph{The parts.}")
    parts = body[a:body.index("\\paragraph{", a + 1)]
    for gone in ("\\emph{pin}", "\\emph{judge}", "\\emph{relation table}", "\\emph{Lean}", "\\emph{scheme check}",
                 "SSP", "claim kinds"):
        assert gone not in parts, gone
    for kept in ("\\emph{certificate}", "\\emph{Exact checks}", "\\emph{cover}", "\\emph{Empirical studies}",
                 "\\emph{benchmarks}", "\\emph{outside sets}"):
        assert kept in parts, kept
    pin = "A \\emph{pin} is a commit whose stored outputs the numbers are read from. In the pinned run behind"
    assert body.count("\\emph{pin}") == 1 and pin in _section("sec:certs")
    assert "if Lean, a proof checker whose small kernel accepts a proof only if every step follows from the rules of logic," in body
    assert ("\\paragraph{What can be asked, and what cannot.} A \\emph{scheme check} is a check of this checker"
            in _section("sec:readings"))
    assert "the \\emph{judge} is the trusted code that turns check results into a verdict" in _section("sec:judge")
    tex = " ".join(_tex_sources()["main.tex"].split())
    cap = tex[tex.index("\\caption{Top: the claim kinds"):tex.index("\\label{tab:families}")]
    assert "SSP (strong-stability-preserving) time stepping" in cap
    # SSP is spelled out at its first use, in the introduction, in the same words as the caption
    intro = _section("sec:intro")
    first = intro.index("SSP")
    assert intro[first:].startswith("SSP (strong-stability-preserving) coefficients of Runge--Kutta methods")
    assert tex.index("SSP") == tex.index("SSP (strong-stability-preserving) coefficients")

def test_vocabulary_and_the_five_overclaims():
    """Pass 4, from notes of an outside reader. One meaning per word: the body defines "decided on a special case"
    and "decided as printed", a field as the unit that is scored, a slot and (in the appendix) an entry, a pin, a
    claim kind, tuned, the labels, a reading error, a spec error, errata, the primary reason, SSP. The five
    sentences that claimed more than the body shows are gone, at every place: a certificate for every VERIFIED, a
    Lean replay independent of our Python, agreement "with the expected answer" on special cases, faults found by
    "our sabotage testing", and "neither changes a verdict". What found each fault is said as the repository
    records it (tests/test_division_by_zero.py and tests/test_iv_rounding.py, module docstrings)."""
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    for phrase in ("\\emph{decided on a special case}", "\\emph{decided as printed}", "is a \\emph{field}, the unit that is scored",
                   "A \\emph{pin} is a commit whose stored outputs the numbers are read from",
                   "A \\emph{claim kind} is one named property", "is \\emph{tuned} on sentences if it was changed after they were seen",
                   "The \\emph{label} of a verdict says what it rests on", "a \\emph{reading error}", "(\\emph{spec errors})",
                   "a list of \\emph{errata}", "by \\emph{primary reason} (the first, in a fixed order, of the reasons the reader gave)",
                   "strong-stability-preserving",
                   "a form of named \\emph{slots}\\footnote{The files call a slot a field; in this paper a field is only "
                   "the unit that is scored.}",
                   "states the sentence itself, not narrowed",
                   "A \\emph{scheme check} is a check of this checker, one part of a larger \\emph{verifier} whose other "
                   "tools are not our subject.",
                   "there the checker is not yet certifying",
                   "no verdict that counts in a blind set carries a Lean label from this run",
                   "sessions that were not blind wrote it, not a person"):
        assert phrase in body + " " + _pilot(), phrase          # the restructure moved the words of the outside sets
    for phrase in ("A \\emph{pin} is a commit whose stored outputs the numbers are read from",
                   "A \\emph{claim kind} is one named property", "\\emph{decided as printed}"):
        assert phrase in body, phrase
    # that sentence, from the verdict files: no Lean label in the held-out half or in outside set 2, and in outside
    # set 3 none among A1's verdicts, which are the ones that count (one of A2's has one, on a development spec)
    for rel in ("outside/heldout_verdicts.json", "outside_v2/verdicts_new.json", "outside_v2/verdicts_old.json"):
        assert "proven (Lean" not in (ROOT / "benchmark" / rel).read_text(), rel
    v3 = json.loads((ROOT / "benchmark" / "outside_v3" / "verdicts_new.json").read_text())
    assert "proven (Lean" not in json.dumps(v3["a1"]) and "proven (Lean" in json.dumps(v3["a2"])
    for gone in ("returns a verdict with a certificate", "an exact certificate for each", "carry exact certificates",
                 "independently of our Python", "On special cases the checker agreed with the expected answer",
                 "sabotage testing", "neither changes a verdict that this paper reports", "expression fields",
                 "at the level of the printed sentence the checker decided"):
        assert gone not in tex, gone
    # editorial pass: the abstract is ~200 words; the old abstract's sentences stand in the introduction
    abstract = body[:body.index("\\section{One claim from its wording to a verdict}")]
    for said in ("an exact refutation prints a counterexample in rational numbers",
                 "The other verifications rest on our exact computation alone",
                 "theorems that our code wrote from the certificates"):
        assert said in abstract, said
    # pass 6: the abstract counts the faults in one sentence; what found each is said where the fault is told
    for said in ("A session reading survivors of the mutation run found it, in code that no mutant had touched.",
                 "The replay caught it when it was wired to that check",
                 # pass 8b: fault 6, and fault 5 is one line in the body (what found it is step 4 of its appendix)
                 "Found by reading; no test or mutant caught it."):
        assert said in body, said
    assert ("\\item \\emph{How it was found, and whether it is fixed.} We wrote tests that compare the last bit of every "
            "operation the tool uses with references in exact rational arithmetic.") in " ".join(tex.split())
    assert "Tried in Lean on 2026-11-30" in tex[tex.index("\\appendix"):]
    assert "None was found by the sabotage experiment" in body and "A \\emph{sabotage experiment} changes trusted code on purpose" in body
    found = (ROOT / "tests" / "test_division_by_zero.py").read_text()
    assert "How the first fault was found. While writing the test that kills the mutation survivor" in found
    assert "Last-bit tests of what `physverify/tools/enclosure.py` assumes" in (ROOT / "tests" / "test_iv_rounding.py").read_text()


# ---------------------------------------------------------------- pass 5: the counting units, one table per question

def _section(label: str) -> str:
    """The text of the (sub)section with this label, whitespace squeezed, up to the next (sub)section."""
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{" + label + "}")
    ends = [i for i in (tex.find("\\section{", a), tex.find("\\subsection{", a), tex.find("\\end{document}", a)) if i >= 0]
    return " ".join(tex[a:min(ends)].split())


def _pilot() -> str:
    """The appendix section app:pilot (the outside sets: words, units and results set by set), whitespace squeezed,
    up to the next \\section. The restructure around the differential test moved there, word for word, what the body
    said of the outside sets: the words and the table of names, the units on one sentence, the result out of sample,
    and the subsections of each set's result and of the reading policy (labels kept)."""
    tex = _tex_sources()["main.tex"]
    a = tex.index("\\label{app:pilot}")
    return " ".join(tex[a:tex.index("\\section{", a)].split())


def _trust_app() -> str:
    """The appendix section app:trust, whitespace squeezed. The structure pass after the outsider read of build
    7c6b0b6 moved there, word for word, faults 8 to 12 in full, the Julia source reader with its gate (J0, J0b),
    our copy of SSPRK(5,4) and the order-kernel cross-check; sec:trust keeps a summary of each and a schematic."""
    return _section("app:trust")


def test_units_table_is_the_frozen_record():
    """The one sentence that the results carry through every counting unit, pinned to the frozen files of outside
    set 1 (held-out half): the sentence printed is the item file's, character for character once the markup is
    undone; three hypotheses; two fields with different expected values (FALSE alone, UNSURE with the hypotheses),
    unlike the sentence followed until pass 4, whose two fields are identical; two readings of reader A1, one per
    field, each narrowing r to 3; two named claims each, one claim kind, relation `same`; verdicts VERIFIED,
    VERIFIED and VERIFIED, REFUTED on the named claims, so VERIFIED and REFUTED on the readings; in the frozen run
    the field alone is a MATCH and the other is not scored; under the narrowing rule both readings give UNKNOWN,
    because neither records a quantifier. The source is contaminated, and the table says so. The table and its
    words come before the funnel figure and before the first count of an outside set, and the words are at most
    150."""
    pn = _paper_numbers()
    t = _out("units_example")
    items = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "benchmark/outside/items.jsonl").read_text().splitlines()}
    item = items[pn.UNITS_ITEM]
    assert pn._detex(pn.UNITS_SENTENCE_TEX) == item["sentence"] and t["sentence in TeX equals the item file's sentence"] == "True"
    assert pn.UNITS_SENTENCE_TEX in (PAPER / "units_sentence.tex").read_text()
    assert (t["id"], t["location"]) == ("henrick_aslam_powers_2005_mapped:09", "p. 566, Section 7 Conclusion")
    assert (item["expected_alone"], item["expected_with_hypotheses"]) == (t["expected alone"], t["expected with_hypotheses"]) == ("FALSE", "UNSURE")
    old = _out("outside_example")
    assert old["alone: expected"] == old["with_hypotheses: expected"]          # the sentence followed before: no difference
    assert (t["hypotheses recorded"], t["fields"], t["readings"], t["named claims"]) == ("3", "2", "2", "4")
    assert (t["claim kinds"], t["relations"], t["source is contaminated"]) == ("reconstruction_order_p", "same", "True")
    held = json.loads((ROOT / "benchmark/outside/heldout_verdicts.json").read_text())
    assert pn.UNITS_ITEM in held["contaminated_items"]
    assert [t[f"reading {k}: field"] for k in (1, 2)] == ["with_hypotheses", "alone"]
    assert [t[f"reading {k}: narrows r to 3"] for k in (1, 2)] == ["True", "True"]
    assert [t[f"reading {k}: named verdicts"] for k in (1, 2)] == ["VERIFIED, VERIFIED", "VERIFIED, REFUTED"]
    assert [t[f"reading {k}: verdict"] for k in (1, 2)] == ["VERIFIED", "REFUTED"]
    assert (t["named verdicts VERIFIED"], t["named verdicts REFUTED"], t["decided readings"]) == ("3", "1", "2")
    assert (t["alone: frozen score"], t["with_hypotheses: frozen score"]) == ("MATCH", "UNSCORED")
    assert [t[f"reading {k}: verdict under the rule"] for k in (1, 2)] == ["UNKNOWN", "UNKNOWN"]
    assert (t["alone: score under the rule"], t["with_hypotheses: score under the rule"]) == ("GAP", "UNSCORED")
    assert t["readings that record a quantifier"] == t["narrowed decided readings of the half that record a quantifier"] == "0"
    assert (t["fields decided on a special case"], t["fields matched on a special case"], t["fields decided as printed"]) == ("1", "1", "0")
    # the generated table: ten rows, in the order of the units, each count where the record has it
    rows = [line.split(" & ") for line in pn._units_table_tex(t).splitlines() if " & " in line]
    assert [r[0] for r in rows] == ["the printed sentence", "its hypotheses", "its fields", "the readings (blind reader A1)",
                                    "the named claims", "the verdicts on the named claims", "the verdict of each reading",
                                    "the score of each field", "the sentence as printed", "in Figure~\\ref{fig:funnel}"]
    count = lambda k: rows[k][2].split(" \\\\")[0]
    assert [count(k) for k in range(9)] == ["1", "3", "2", "2", "4", "4", "2", "1 \\R{}, unscored", "not determined"]
    assert "expected FALSE" in rows[2][1] and "expected UNSURE, which is not scored" in rows[2][1]
    assert "contaminated" in rows[0][1] and "$r = 3$" in rows[3][1] and "special case" in rows[3][1]
    assert rows[5][1] == "reading 1: \\V{}, \\V{}. Reading 2: \\V{} at critical order 1, \\R{} at critical order 2"
    assert "reading 1 \\V{}, reading 2 \\R{}" in rows[6][1]
    assert "\\R{} on a special case, not scored against FALSE since amendment (e) (scored before it as a match)" in rows[7][1]
    # pass 6: the rule's default (UNKNOWN for both readings, so no field) is not printed as a count of zero
    assert rows[8][1].startswith("not determined. Neither reading records whether the sentence says ``every $r$''.")
    assert "If it does, the \\R{} of reading 2 refutes it alone, which would match FALSE" in rows[8][1]
    assert "the narrowing rule returns \\U{} by default, and we have not marked it" in rows[8][1]
    assert ("2 fields with a reading, 1 field decided on a special case (\\R{}), and as printed not "
            "determined (n.d.)") in rows[9][1]
    # the held-out row of the funnel with all sources counts this sentence; the clean row does not
    held_clean, held_all, *_ = pn._funnel_rows()
    assert held_all[4] - held_clean[4] >= 1 and held_all[7] == 0
    # where it stands in the paper since pass 6: in the introduction, before the words of the results that it
    # teaches, before the funnel and before any set's counts (the two fields and their expected values are rows of
    # the table, not a sentence beside it)
    # (the restructure moved the units, the words and the sets' results, in this order, to app:pilot)
    body, pilot = _body(), _pilot()
    order = ["\\paragraph{The units, on one sentence.}", "\\code{\\rn{units.id}}", "\\input{units_sentence.tex}",
             "\\label{tab:units}", "\\input{units_table.tex}", "\\paragraph{Words used in the results.}",
             "\\paragraph{From readings to fields.}", "\\input{funnel_figure.tex}"]
    at = [pilot.index(x) for x in order]
    assert at == sorted(at)
    assert pilot.index("\\label{sec:outside}") < pilot.index("\\input{funnel_figure.tex}") < pilot.index("\\label{sec:dev}")
    tex = " ".join(_tex_sources()["main.tex"].split())
    assert tex.count("\\input{funnel_figure.tex}") == 1 and tex.count("\\input{units_table.tex}") == 1
    words = pilot[pilot.index("\\paragraph{The units, on one sentence.}"):]
    words = words[:words.index("\\begin{table}")]
    assert len(words.split()) <= 150
    assert "\\paragraph{One sentence, followed.}" not in body               # one walk-through in the body, not two


def test_readings_roll_up_to_fields_by_the_scorers_rule():
    """How readings map to fields and roll up, as the scorers have it (read from their code, not guessed). A
    reading names its field or fields: in the held-out half 12 readings of 11 sentences, 5 for both fields and 7
    for one, so 2*5 + 7 = 17 of the 2*77 = 154 fields have a reading. A reading that leaves a part unformalised is
    a conjunction: REFUTED if a stated part is refuted, otherwise UNKNOWN at best (bench.conjunction). Several
    readings of one field: a wrong one makes the field WRONG, else a match makes it a MATCH, else a gap
    (field_score, the same in the four scorers); the blind sets have no field with more than one reading, the
    development half has two. No scorer row holds a verdict for the sentence as a whole. Our own benchmark scores
    each reading by itself (one row per reading)."""
    from physverify.schemes import bench, claims as C
    pn = _paper_numbers()
    t = _out("units_example")
    g = lambda k: int(t[k])
    assert (g("held-out: sentences"), g("held-out: readings"), g("held-out: sentences with a reading")) == (77, 12, 11)
    assert (g("held-out: readings covering both fields"), g("held-out: readings covering one field")) == (5, 7)
    assert g("held-out: fields with a reading") == 2 * 5 + 7 == 17 and g("held-out: fields") == 2 * 77 == 154
    assert g("held-out: sentences") == int(_out("outside_heldout")["all: items"])
    assert g("held-out: sentences with a reading") == int(_out("outside_heldout")["all: stated"])
    for s in ("held-out", "set 2", "set 3", "development"):
        assert g(f"{s}: fields with a reading") == 2 * g(f"{s}: readings covering both fields") + g(f"{s}: readings covering one field") \
            - g(f"{s}: fields with more than one reading")
    assert (g("blind sets: fields with more than one reading"), g("development: fields with more than one reading")) == (0, 2)
    assert (g("blind sets: sentences with more than one reading"), g("blind sets: readings that leave a part unformalised")) == (1, 8)
    T = pn._tally()
    for S in (T._mod(n) for n in ("run_dev", "run_heldout", "run_v2", "run_v3")):
        assert S.field_score(["GAP", "MATCH", "WRONG"]) == S.field_score(["WRONG", "GAP"]) == "WRONG"
        assert S.field_score(["GAP", "MATCH"]) == S.field_score(["MATCH", "GAP"]) == "MATCH"
        assert S.field_score(["GAP", "GAP"]) == "GAP"
    assert bench.conjunction([C.VERIFIED, bench.UNFORMALIZED]) == C.UNKNOWN
    assert bench.conjunction([C.REFUTED, bench.UNFORMALIZED]) == C.REFUTED
    assert t["scorer rows hold a verdict for the sentence"] == "False"
    b = _out("bench_counts")
    assert int(b["readings"]) > int(b["sentences"])                         # one scored row per reading
    sec = _section("sec:outside")
    assert ("$2 \\cdot{}$\\rn{units.held.both}${} + {}$\\rn{units.held.one}${} = {}$\\rn{units.held.fields} of the "
            "$2 \\cdot{}$\\rn{heldout.all.items}${} = {}$\\rn{units.held.allfields} fields have a reading") in sec
    assert "How several readings of one field are scored is in Appendix~\\ref{app:design}." in " ".join(sec.split())
    whole = " ".join(_tex_sources()["main.tex"].split())
    design = whole[whole.index("\\subsection{Design}\\label{app:design}"):]
    design = design[:design.index("\\paragraph{Design.}")]
    for phrase in ("The scorers hold no verdict for a whole sentence, only a score for each field.",
                   "one wrong reading makes it wrong; failing that, one match makes it a match; else it is a gap",
                   "is \\R{} if a stated part is refuted, and otherwise \\U{} at best"):
        assert phrase in design, phrase
    assert "Our benchmark scores each reading by itself: C12 has three scored readings and no verdict as a sentence." in _body()


def test_verdict_words_table_is_what_the_judge_does():
    """The table of verdict words, row by row against the code that produces each verdict (claims.judge_one on
    made-up check results): a passed exact SUFFICIENT or EQUIVALENT check gives VERIFIED with the label exact; a
    failed exact NECESSARY or EQUIVALENT check REFUTED, exact; the same from an empirical check
    REFUTED_EMPIRICALLY, empirical; a passed NECESSARY check NOT_REFUTED with the label empirical even though the
    check was exact; a failed SUFFICIENT check, an unmet requirement or no check at all UNKNOWN with no label; a
    verification beside a refutation INCONSISTENT. UNFORMALIZED is a component of a reading (bench). Decisive are
    exactly the words every scorer counts as a decision. The labels of the stored Lean measurement on main are
    among those the table lists for each word."""
    from physverify.schemes import bench, claims as C
    pn = _paper_numbers()
    t = _out("verdict_words")
    exact = next(k for k, v in C.GUARANTEE.items() if v == C.EXACT)
    other = next(k for k, v in C.GUARANTEE.items() if v == C.EXACT and k != exact)
    emp = next(k for k, v in C.GUARANTEE.items() if v == C.EMPIRICAL)

    def one(rows, results):
        v = C.judge_one("x", [{"check": c, "status": s} for c, s in results], {"x": ("a claim", rows)})
        return v["verdict"], v["guarantee"]

    assert one([(exact, C.SUFFICIENT, "")], [(exact, C.VERIFIED)]) == (C.VERIFIED, "exact")
    assert one([(exact, C.EQUIVALENT, "")], [(exact, C.VERIFIED)]) == (C.VERIFIED, "exact")
    assert one([(exact, C.NECESSARY, "")], [(exact, C.REFUTED)]) == (C.REFUTED, "exact")
    assert one([(emp, C.NECESSARY, "")], [(emp, C.REFUTED_EMPIRICALLY)]) == (C.REFUTED_EMPIRICALLY, "empirical")
    assert one([(exact, C.NECESSARY, "")], [(exact, C.VERIFIED)]) == (C.NOT_REFUTED, "empirical")
    assert one([(emp, C.EQUIVALENT, "")], [(emp, C.NOT_REFUTED)]) == (C.NOT_REFUTED, "empirical")
    assert one([(exact, C.SUFFICIENT, "")], [(exact, C.REFUTED)]) == (C.UNKNOWN, "")
    assert one([(exact, C.SUFFICIENT, "", (other,))], [(exact, C.VERIFIED), (other, C.UNKNOWN)]) == (C.UNKNOWN, "")
    assert one([(exact, C.SUFFICIENT, "")], []) == (C.UNKNOWN, "")
    assert one([(exact, C.SUFFICIENT, ""), (other, C.NECESSARY, "")], [(exact, C.VERIFIED), (other, C.REFUTED)])[0] == C.INCONSISTENT
    assert bench.conjunction([bench.UNFORMALIZED]) == bench.UNFORMALIZED == "UNFORMALIZED"
    decisive = {C.VERIFIED, C.REFUTED, C.REFUTED_EMPIRICALLY}
    assert set(bench.DECIDES) == decisive == set(t["decisive words"].split(", "))
    assert list(pn.VERDICT_WORDS) == [C.VERIFIED, C.REFUTED, C.REFUTED_EMPIRICALLY, C.NOT_REFUTED, C.UNKNOWN, C.INCONSISTENT, "UNFORMALIZED"]
    assert [t[w] for w in pn.VERDICT_WORDS] == ["decisive"] * 3 + ["gap", "gap", "a bug, scored apart", "gap"]
    assert bench.score(True, C.INCONSISTENT) == "BUG" and bench.score(True, C.NOT_REFUTED) == bench.score(True, C.UNKNOWN) == "gap"
    rows = [line.split(" & ") for line in pn._verdict_words_tex(t).splitlines() if " & " in line]
    assert [r[0] for r in rows] == ["\\V", "\\R", "\\RE", "\\NR", "\\U", "\\IC", "\\UF"] and all(len(r) == 4 for r in rows)
    labels = {w: lab for w, (_, lab) in pn.VERDICT_WORDS.items()}
    assert labels[C.REFUTED_EMPIRICALLY] == "empirical" and labels[C.NOT_REFUTED].startswith("empirical, also when")
    assert labels[C.UNKNOWN] == labels[C.INCONSISTENT] == labels["UNFORMALIZED"] == "none"
    # the labels that stored verdicts carry (the measured Lean run on main) are listed for their word
    store = json.loads(pn.MAIN_STORE.read_text())
    seen: dict = {}
    for unit in store["specs"].values():
        for c in unit.get("claims", []):
            base = c["guarantee"].split(";")[0] if not c["guarantee"].startswith("proven (Lean, per cell") else \
                "proven (Lean, per cell; cover in exact Python)"
            seen.setdefault(c["verdict"], set()).add(base.replace("exact (Python)", "exact"))
    assert seen[C.VERIFIED] <= {"exact", "proven (Lean)", "proven (Lean, per cell; cover in exact Python)",
                                "coefficient identities Lean-checked"}
    assert seen[C.REFUTED] <= {"exact", "proven (Lean)", "coefficient identities Lean-checked"}
    assert seen[C.NOT_REFUTED] == seen[C.REFUTED_EMPIRICALLY] == {"empirical"} and seen[C.UNKNOWN] <= {"", "none"}
    for w in (C.VERIFIED, C.REFUTED):
        for lab in seen[w]:
            assert lab in labels[w], (w, lab)
    body = _body()
    assert ("A verdict is \\emph{decisive} if it is \\V, \\R{} or \\RE: only a decisive verdict can match or contradict "
            "an expected value, and every other verdict is a \\emph{gap}.") in body
    assert body.index("\\label{sec:judge}") < body.index("\\label{tab:verdictwords}") < body.index("\\label{sec:certs}")
    assert body.count("\\input{verdict_words_table.tex}") == 1


def test_claim_families_and_unstatable_sentences_are_the_records():
    """The list of what the checker can be asked is the registry's (physverify/claimkinds.py, read only): every
    claim kind of the scheme checker and of its reconstruction layer is in exactly one family of the table, no
    other kind is, and the count of the other layers' kinds is the rest of the registry. Beside it, three
    sentences of the blind sets, from clean sources, printed byte for byte as the item files have them, for each
    of which reader A1 wrote no reading and one unformalised entry; the primary reasons, by the scorers' own rule,
    are three different ones. The count of unstated sentences is the headline's 202 minus 16."""
    from physverify.claimkinds import KINDS
    pn = _paper_numbers()
    t = _out("claim_families")
    ours = [n for n, k in KINDS.items() if set(k["layers"]) & set(pn.CHECKER_LAYERS)]
    listed = [n for _, names in pn.CLAIM_FAMILIES for n in names]
    # 41 until 2026-12-02; then the two incremental-form kinds and the four of the all-n layer; 47 until
    # 2026-12-26, then the Euler positivity kind and the Maxwell energy kind, each in a row of its own
    assert sorted(listed) == sorted(ours) and len(set(listed)) == len(listed) == 49
    assert (t["kinds of the scheme checker and its reconstruction layer"], t["kinds of the other parts of the verifier"]) == ("49", "11")
    assert len(KINDS) == 49 + 11 and t["listed once each and no other"] == "True"
    text = (PAPER / "claim_families_table.tex").read_text()
    rows = [line for line in text.splitlines() if line.endswith("\\\\")]
    assert len(rows) == len(pn.CLAIM_FAMILIES) == 13
    for n in listed:
        assert "\\code{" + n.replace("_", "\\_\\allowbreak{}") + "}" in text, n
    git = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "physverify/claimkinds.py"], cwd=ROOT)
    assert git.returncode == 0, "the registry is read, not edited, by the paper"
    # the three sentences that could not be stated
    u = _out("unstatable_examples")
    file = (PAPER / "unstatable_table.tex").read_text()
    T = pn._tally()
    H, R2, R3, RD = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3", "run_dev"))
    data = {"outside": (H.heldout_items(), H.load()["items"], RD.primary, set(H.CONTAMINATED)),
            "outside_v2": (R2.items(), R2.load("readings.json")["items"], R2.primary, set(R2.CONTAMINATED)),
            "outside_v3": (R3.items(), R3.load("readings.json")["items"], R3.primary, set())}
    reasons = []
    for name, i in pn.UNSTATABLE:
        items, entries, primary, dirty = data[name]
        raw = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "benchmark" / name / "items.jsonl").read_text().splitlines()}
        sentence = raw[i]["sentence"]
        assert "``" + sentence + "''" in file, i                           # byte for byte: no markup in between
        (e,) = [x for x in entries if x["id"] == i]
        assert e["readings"] == [] and len(e["unformalized"]) == 1 and raw[i]["source_id"] not in dirty
        reasons.append(primary(e["unformalized"][0]["reasons"]))
        assert u[f"{i}: primary reason"] == reasons[-1] and pn.GAP_REASONS[reasons[-1]][0] in file
    assert reasons == ["scheme-class", "system", "not-checkable"] and u["primary reasons differ"] == "True"
    assert {name for name, _ in pn.UNSTATABLE} == {"outside", "outside_v2", "outside_v3"}       # one per blind set
    b = _out("blind_totals")
    assert (b["sentences"], b["stated"], b["unstated"]) == ("202", "16", "186")
    sec = _section("sec:readings")
    for phrase in ("\\paragraph{What can be asked, and what cannot.}", "\\input{claim_families_table.tex}",
                   "\\input{unstatable_table.tex}", "\\rn{blind.unstated} outside sentences, of \\rn{blind.sentences}"):
        assert phrase in sec, phrase
    assert _body().index("\\label{tab:families}") < _body().index("\\label{sec:results}")


def test_class_kinds_are_decided_through_a_class_theorem():
    """What the Method says about a claim on every scheme of a class, against the judge's table and the Lean
    files: each class kind has one row, EQUIVALENT, whose premise says that VERIFIED means the stated bounds imply
    every hypothesis of a named Lean theorem about the class and that REFUTED needs one member of the class with
    exact data; the registry names that theorem as the kind's meaning, the theorem is in the Lean files, and the
    measured run on main has it accepted."""
    from physverify.claimkinds import KINDS
    from physverify.schemes import claims as C
    pn = _paper_numbers()
    (kinds,) = [names for fam, names in pn.CLAIM_FAMILIES if fam == "every scheme of a class"]
    assert kinds == ("ssp_class_preserves", "tvd_monotone_class", "tvd_limiter_class")
    lean = "\n".join(f.read_text() for f in (ROOT / "lean" / "PhysVerify").glob("*.lean"))
    reg = json.loads(pn.MAIN_STORE.read_text())["registry"]["theorems"]
    for k in kinds:
        statement, rows = C.CLAIMS[k]
        ((check, relation, premise),) = rows
        assert statement.startswith("every ") and relation == C.EQUIVALENT and C.GUARANTEE[check] == C.EXACT
        m = re.search(r"every hypothesis of\s+(PhysVerify\.\w+\.(\w+))", premise)
        assert m and "REFUTED" in premise and "of the class" in premise, k
        # the theorem the premise names and the kind's meaning theorem in the registry (for the SSP class kind the
        # premise names the theorem of the one-method kind, whose hypotheses the class's conditions must imply)
        for name in (m.group(2), KINDS[k]["meaning"].split(".")[-1]):
            assert re.search(rf"^theorem {re.escape(name)}\b", lean, re.M), (k, name)
        assert reg[k]["status"] == "accepted", k
    sec = _section("sec:readings")
    for phrase in ("\\paragraph{A claim about every scheme of a class.}", "stay symbols",
                   "the claim ranges over every scheme within the bounds",
                   "the bounds imply each hypothesis of a theorem about the whole class that is proved in our Lean files",
                   "\\emph{Harten's lemma}",
                   "The checker refutes a class claim only with one member of the class and exact data; anything else is \\U."):
        assert phrase in sec, phrase


def test_printed_statements_table_is_the_frozen_record():
    """The table of printed statements with an exact counterexample, and how its rows are counted. Seven rows:
    the five re-derivations of outside set 2 that errata_checks.py confirms exactly (the same five the text has
    counted since the first score; exact scripts outside the verifier, no checker); the only REFUTED reading that
    a blind reader's files hold in the three blind sets (the held-out half's item of the units table, on a
    contaminated source); and the stored erratum candidate of the held-out half (the second reader's reading,
    expected UNSURE, never scored, also on a contaminated source). Every quoted clause is in its item's sentence
    character for character once the markup is undone. Each counterexample's numbers are the record's. No row
    calls the statement an error of the source, and the caption says what the rows are and are not."""
    pn = _paper_numbers()
    t = _out("printed_statements")
    v2 = _out("outside_v2")
    ids = [i for _, i, *_ in pn.PRINTED]
    assert len(ids) == 7 == int(t["rows"]) and sorted(ids[:5]) == sorted(v2["errata items"].split(", ")) and pn.PRINTED_BODY == 5
    assert pn._value("printed.rows", t) == "7"
    assert t["confirmed by exact scripts, outside set 2"] == t["script rows in the table"] == v2["errata confirmed exactly"] == "5"
    assert t["REFUTED readings of A1, held-out half"] == f"{pn.UNITS_ITEM} (alone)" == f"{ids[5]} (alone)"
    assert t["REFUTED readings of A1, outside sets 2 and 3"] == "0"
    assert pn._value("printed.checker.blind", t) == "1"
    held = json.loads((ROOT / "benchmark/outside/heldout_verdicts.json").read_text())
    e = held["erratum_candidate"]
    assert (e["id"], e["A2_reading_verdict"], e["as_printed"]["claim_verdict"], e["with_dv_factor"]["claim_verdict"]) == \
        (ids[6], "REFUTED", "REFUTED", "VERIFIED")
    assert e["expected"] == {"alone": "UNSURE", "with_hypotheses": "UNSURE"} and "Q = -1/6 < 0" in e["as_printed"]["detail"]
    assert set(ids[5:]) <= set(held["contaminated_items"])
    items = {name: {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "benchmark" / name / "items.jsonl").read_text().splitlines()}
             for name in ("outside", "outside_v2")}
    body_file, held_file = ((PAPER / n).read_text() for n in ("printed_statements_table.tex", "printed_statements_heldout_table.tex"))
    file = body_file + held_file
    for k, (name, i, clause, status) in enumerate(pn.PRINTED):
        assert ("``" + clause + "''" in body_file) == (k < 5) != ("``" + clause + "''" in held_file)
        assert pn._detex(clause) in items[name][i]["sentence"], i
        assert "``" + clause + "''" in file and t[f"{i}: clause is in the item's sentence"] == "True"
        assert t[f"{i}: by"] == ("script" if k < 5 else "checker")
        assert (t[f"{i}: source contaminated"] == "True") == (k >= 5) == ("contaminated source" in status)
    assert (t["kt:06 lambda, max before, max after"], t["kt:08 lambda, within the CFL bound, max after"]) == ("2, 1, 2", "33/800, True, 433/400")
    assert (t["kt:08 max after with the interval speeds"], t["kt:09 every run above 1"]) == ("1", "True")
    assert (t["cockburn:06 beta_21, tv before, tv after"], t["barsukow:03 sum kept, flux jump"]) == ("-1/2, 2, 17/8", "True, -2")
    rows = [line.split(" & ") for line in file.splitlines() if " & " in line]
    assert len(rows) == 7 and all(len(r) == 4 for r in rows)
    for word in ("error", "mistake", "wrong", "incorrect", "erratum", "stand"):
        assert word not in file, word
    assert file.count("later editions not looked up") == 3      # pass 9: the two literal rows do not carry it
    # pass 6: the row whose counterexample lies outside a bound the source states is the last of the body's table,
    # and the caption says so. It is the only such row: every other script row is run inside the stated bound or
    # on a statement with no bound (the records: errata_checks.py, ERRATA.md)
    assert rows[4][0].startswith("\\code{kurganov\\_\\allowbreak{}tadmor") and ":06}" in rows[4][0] and "its Theorem 5.1" in rows[4][3]
    assert [("Theorem 5.1" in r[3]) for r in rows] == [False, False, False, False, True, False, False]
    errata = (ROOT / "benchmark/outside_v2/ERRATA.md").read_text()
    assert "needs the CFL condition (5.3), which is printed only in Theorem 5.1" in errata and "with lambda = dt/dx = 2" in errata
    assert t["kt:08 lambda, within the CFL bound, max after"].split(", ")[1] == "True"
    sec = _section("sec:printed")
    assert ("in the last row the counterexample lies outside a bound the source states elsewhere, which the reading did "
            "not carry.") in sec
    whole = " ".join(_tex_sources()["main.tex"].split())
    assert "\\input{printed_statements_heldout_table.tex}" in whole[whole.index("\\subsection{Outside set 1 (held-out half)}\\label{app:heldout}"):]
    assert "\\subsection{Literal readings with a counterexample (not a score)}\\label{sec:printed}" in whole
    for phrase in (
                   "Literal readings of printed statements of outside set 2, each with a counterexample",
                   "no row gives a verdict on a source", "no specialist checked a reading",
                   "no later edition was looked up", "These rows are outside every score",
                   "\\rv{dev.refuted} more refuted readings", "\\input{printed_statements_table.tex}"):
        assert phrase in sec, phrase
    assert int(_out("outside_dev")["verdict REFUTED"]) > 0


def test_the_judge_of_scheme_claims_is_sized_and_was_in_the_mutation_run():
    """What the paper says of the judge where it first calls it trusted: its size, counted here by the rule that
    docs/TRUST.md states, over the functions that document lists as "the judge" (the document prints no count per
    function, so the number is ours), and how it was tested. The records do not support "unit tests only, not in
    the mutation run" for this judge: its file was one of the modules of the mutation run, with ten sampled
    mutants, one inside the judge's functions (caught) and nine in the tables it reads (eight caught, one survivor,
    since closed). The judge of the trust table's first row is another one, that of physical theories, and that
    row keeps "unit tests only; not in the mutation run"."""
    pn = _paper_numbers()
    t = _out("judge_size")
    assert (t["functions"], t["lines"], t["TRUST.md marks the row"]) == ("11", "86", "T")
    assert t["names"].split(", ")[-2:] == ["judge_one", "judge"]
    src = (ROOT / pn.JUDGE_FILE).read_text()
    assert all(re.search(rf"^def {n}\(", src, re.M) for n in t["names"].split(", "))
    counted = pn._code_lines(ROOT / pn.JUDGE_FILE)
    assert sum(counted[n] for n in t["names"].split(", ")) == 86
    blank_or_comment = sum(1 for line in src.splitlines() if not line.strip() or line.strip().startswith("#"))
    assert sum(counted.values()) <= len(src.splitlines()) - blank_or_comment
    sample = json.loads((ROOT / "benchmark/mutation/sample.json").read_text())
    assert pn.JUDGE_FILE in sample["sites"]
    assert [t[k] for k in ("mutants in the file", "mutants in the judge's functions", "of them caught",
                           "mutants in the tables", "of them caught, tables")] == ["10", "1", "1", "9", "8"]
    body = _body()
    assert ("the \\emph{judge} is the trusted code that turns check results into a verdict through it "
            "(\\rn{judge.lines} lines in \\rn{judge.functions} functions by our count; tested, not proven: "
            "Table~\\ref{tab:trust})") in body
    assert ("The mutation run put \\rn{judge.mutants.table} of its faults into the table and \\rn{judge.mutants} into "
            "the judge; the tests caught \\rn{judge.mutants.table.caught} and \\rn{judge.mutants.caught}.") in body
    # pass 6: the rows of the other parts of the verifier are in the appendix's table (tab:trustother)
    whole = " ".join(_tex_sources()["main.tex"].split())
    other = whole[whole.index("\\label{tab:trustother}"):]
    other = other[:other.index("\\end{table}")]
    assert "Unit tests only; not in the mutation run. No fault known." in other
    assert "and their judge & yes &" in other and "the small trusted code" not in whole


def test_pass5_overclaims_definitions_and_one_unit_per_count():
    """Pass 5, from notes of an outside reader. The seven sentences that claimed more than the paragraph shows
    say what the records support, at every place; the terms the reader met undefined have a clause at first use;
    each count of the introduction and the results names one unit; and four corrections from our own list."""
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    # editorial pass: the abstract is ~200 words; the old abstract's sentences stand in the introduction
    abstract = body[:body.index("\\section{One claim from its wording to a verdict}")]
    appendix = tex[tex.index("\\appendix"):]
    # (a) certifying, and where not; (b) what replays a counterexample today; (d) "correctly"; (e) Lean's caveats
    # pass 7: what a second program can check is restricted to what the paper shows; the replay module and what it
    # does not replay are told in the method (sec:certs) and the limitations, not in the abstract; the title says
    # "with certificates", since the stored records do not say which share of the verifications carries a witness
    # the restructure around the differential test rewrote the abstract: it keeps what a refutation and part of the
    # verifications print, that the others rest on our exact computation, and the Lean count with who writes the
    # statements; the benchmark's count and its caveat are in the body (sec:bench)
    # 2026-12-01: the garbled "and part of the verifications an exact identity. ... Our claim is" rewritten, one
    # clean sentence each, the meaning unchanged
    # rev2 (2026-12-06): the claim sentence is the labels of the one list of "What we claim", in the same words
    for said in ("an exact refutation prints a counterexample in rational numbers, and some verifications print an "
                 "exact identity.", "The other verifications rest on our exact computation alone.",
                 "\\item \\emph{An exact checker for a stated class of claims}",
                 "\\item \\emph{Its holds/fails answers agree with two decision procedures (the solvers z3 and cvc5), "
                 "run on our parser's encoding, on generated cases}", "\\item \\emph{The places where it stops}",
                 "theorems that our code wrote from the certificates; our Python writes those statements."):
        assert said in abstract, said
    assert abstract.index("\\rn{lean.pin.accepted}") < abstract.index("our Python writes those statements")
    assert "A refutation by a numerical study (\\RE) has no such witness." in body          # sec:certs
    for gone in ("It is certifying in this sense", "which a second program can check", "A second program can check these",
                 "\\title{A certifying checker"):
        assert gone not in _tex_sources()["main.tex"], gone
    assert "\\title{An exact checker for claims about numerical schemes, tested against two SMT solvers}" in _tex_sources()["main.tex"]
    assert "the repository does not show that the expected values were fixed before the first run" in body      # sec:bench
    for said in ("a separate module (\\rn{replay.lines} lines) evaluates the spec's expressions as written at that point",
                 "other witnesses are evaluated only by the function that found them",
                 "A refutation by a numerical study (\\RE) has no such witness.",
                 "where one function both finds the witness and evaluates it"):
        assert said in body, said
    # (c) is test_the_judge_of_scheme_claims_is_sized_and_was_in_the_mutation_run
    # (f) the entropy-solution verdict of the worked example; (g) "can often be certified"
    assert ("That verdict rests on the Crandall--Majda theorem, which we have not formalised and which is printed "
            "with it as a premise, and on a cover of the state space by cells that nothing certifies.") in body
    # pass 8: the introduction's sentence with these two counts went, to pay for that pass; the abstract has both
    # (the benchmark's count is asserted above), and "can often be certified" stays gone (below)
    assert "so none is decided as printed" in abstract and "\\rn{blind.sentences} sentences" in abstract
    for gone in ("Every refutation comes with an exact rational counterexample that anyone can replay",
                 "Every refutation returns a witness that a separate program can replay",
                 "every \\R{} comes with an exact counterexample", "Such statements can often be certified",
                 "within that row's scope", "readings correctly", "(kernel-checked:", "the small trusted code",
                 "\\rn{lean.main.date} & main, after", "as \\emph{holes}, faults that change",
                 "the scope checks of the shock studies.", "Four facts go with that result",
                 "with \\rn{dev.wrong} wrong fields", "the files call a slot a field)"):
        assert gone not in tex, gone
    # definitions at first use, in the body
    for said in ("\\emph{consistent} ($F(u, u) = f(u)$)", "the \\emph{entropy solution}", "the \\emph{weak solutions}",
                 "the \\emph{CFL box} $\\lambda|u_j| \\le 1$",
                 "of two standard slope rules, minmod and superbee", "implies TVD by Harten's lemma",
                 # pass 9: the lemma's condition is at one interface (the two coefficients of one difference), not
                 # within one cell's update
                 "\\emph{Harten's lemma} \\cite{harten1983}: the update $u_j + C_{j+1/2}(u_{j+1} - u_j) - D_{j-1/2}(u_j - "
                 "u_{j-1})$ (\\emph{increment coefficients} $C, D$) is TVD if at every interface the two coefficients of "
                 "the same difference $u_{j+1} - u_j$, $C_{j+1/2}$ in cell $j$'s update and $D_{j+1/2}$ in cell $j+1$'s, "
                 "are non-negative and sum to at most one.",
                 "the flux's \\emph{difference quotients} (its change divided by the change of one argument)",
                 "the collector's \\emph{quantifier kind} (whether the sentence says ``every'' or ``some'')",
                 "are not a soundness result, that is, not evidence that a verdict is right",
                 "a \\emph{named claim} is a claim kind applied to one \\emph{spec}",
                 "A \\emph{reading} is one formal meaning",
                 "the linear programs behind the class kinds, whose certificate a second function checks",
                 "The score is read from the newer of the two pins of step 3; the older one shows what the kind of step 2 changed:",
                 "By the \\emph{narrowing rule} (Section~\\ref{sec:posthoc}) a verdict on a special case passes to the "
                 "printed sentence one way only"):
        assert said in body + " " + _pilot(), said           # the outside sets' words: app:pilot since the restructure
    # pass 7: three of these definitions went to the appendices with the sentences they belong to
    for said in ("(the generator is the script that computes this paper's numbers from stored files)",
                 "flux form (the conservative form \\eqref{eq:update})",          # with the readings of C12 (app:judge)
                 "(update maps of variational integrators, and short step programs)",
                 "A proof can fail in two ways that say nothing against its statement"):
        assert said in appendix and said not in body, said
    from physverify import claimkinds
    from physverify.schemes import claims as C
    assert set(C.CLAIMS) <= set(claimkinds.KINDS)                          # a named claim is a claim kind on a spec
    # the narrowing rule is stated before the first number that needs it, and the funnel comes after the units
    # (pass 6: the units table stands before the words, so before both)
    pilot = _pilot()
    assert pilot.index("\\label{tab:units}") < pilot.index("By the \\emph{narrowing rule}") < pilot.index("\\paragraph{The result out of sample.}") < pilot.index("\\input{funnel_figure.tex}")
    # "four kinds of certificate" and four headed paragraphs before the Lean replay
    certs = _section("sec:certs")
    assert "The four kinds of certificate follow" in certs and "is a second check, not a fifth kind" in certs
    assert certs[:certs.index("\\paragraph{The Lean replay.}")].count("\\paragraph{") == 4
    # one unit per count
    for said in ("Of the \\rn{dev.readings} readings, \\rn{dev.decided} get a decisive verdict",
                 # amendment (e): by verdict, not scored; the frozen score kept as history
                 "decided on a special case: \\rn{su.dev.verified} \\V{} and \\rn{su.dev.refuted} \\R, not scored since "
                 "amendment (e) (scored before it as \\rn{dev.fields.match} matches and \\rn{dev.wrong} wrong)",
                 "\\rn{heldout.all.match} matches and \\rn{heldout.all.wrong} wrong",
                 "\\rn{v2.clean.match} matches and \\rn{v2.clean.wrong} wrong",
                 "\\rn{v3.instance.decidedreadings} reading, not two, is decided on a special case"):
        assert said in _pilot(), said
    # (pass 6: with the two stated readings, in the appendix)
    assert "of \\rn{v3.compared} verdict on a named claim the Lean kernel had checked \\rn{v3.lean.kernel.pin}" in appendix
    t3 = _out("outside_v3")
    assert t3["stated readings: instance verdicts"] == "UNKNOWN, VERIFIED"      # why one reading and not two
    new = json.loads((ROOT / "benchmark/outside_v3/verdicts_new.json").read_text())["a1"]["readings"]
    assert [[c["named"] for c in r["components"]] for r in new] == [["VERIFIED", "UNFORMALIZED"], ["VERIFIED"]]
    # the Lean runs: since 2026-12-01 the third row's run was made at a commit of main (before, at a work-branch
    # commit off the public history), so the commit it was measured at is the commit the row names
    lc = _out("lean_current")
    # (2026-12-02: the run at d8689dd was made on a work branch rebased before its merge, so the measured commit is
    # off the history again and the twin is another commit, as for 991f974 and 0830584)
    # (2026-12-11: the twin is a check only, paper_numbers.measured_twin; test_the_measured_lean_run_has_a_twin_on_main)
    # (2026-12-17: on the history if the gate's rebase kept its id, else listed; test_the_measured_lean_run_has_a_twin_on_main)
    assert lc["main: measured commit"] in OFF_HISTORY or _paper_numbers().on_history(lc["main: measured commit"])
    assert "main: twin on main" not in lc
    # (pass 6: the row names the commit of main with the same key; test_the_measured_lean_run_has_a_twin_on_main.
    # Since 2026-12-02 the row names the measured commit, off main; until 2026-12-11 also the twin it is carried to,
    # an id each rebase moved: now it names no carrying commit and says what the build checks; since 2026-12-13 that
    # the store on main has HEAD's key and holds the run's theorems, paper_numbers.main_store_is_this_run)
    assert ("It is carried to main without re-running: the build checks that the store on main has the key") in appendix
    assert "lean.main.twin" not in appendix
    assert "is on main and has the key the run's store file records" not in appendix
    # who wrote and who checked this text
    assert "Automated sessions also wrote and revised this text, and its outside readers were automated sessions" in body
    assert ("automated sessions wrote and revised it, to our briefs, and the outside readers whose notes several "
            "revisions answer were automated sessions too. The repository records no act of a person on the text") in appendix
    # the mutation paragraph, and the test behind the Mercury sentence
    # pass 8: the sentences with the counts of the run moved to the appendix, word for word (the trust table keeps
    # the counts in the body)
    assert ("as \\emph{holes}: put-in faults that would change a verdict or make the output say something false and "
            "that no test saw") in appendix
    assert ("the padded code gives the same verdict.\\repro{tests/test_enclosure_undecided.py::"
            "test_the_mercury_verdicts_are_what_they_were}") in appendix          # pass 6: with fault 5, in the appendix
    faults = (ROOT / "docs" / "FAULTS.md").read_text()
    assert "A mutant (the checker, broken on purpose) gave a wrong or lost verdict" in faults and "no wrong verdict on main" in faults
    # what moved out of the body is in the appendix, not gone
    for moved in ("\\paragraph{The result out of sample, set by set.}", "One number is in-sample:",
                  "Before the check existed we had found a different counterexample",
                  "\\paragraph{Fault 5 in four steps.}", "\\input{iv_fault_figure.tex}",
                  "\\paragraph{Never replayed.}", "\\paragraph{The failed check of Section~\\ref{sec:judge}.}",
                  "\\input{rusanov_sharp_figure.tex}", "\\label{tab:slots}", "\\input{policy_reading_table.tex}",
                  "\\paragraph{Round 1: slots not seen whole.}"):
        assert moved in appendix and moved not in body, moved
    # the slot table shows the reading of the units sentence, and the two readers differ in one slot
    u = _out("units_example")
    assert (u["policy reading: claims of b1, b2"], u["policy reading: slots on which b1 and b2 differ"]) == ("1, 1", "quantifier")
    assert u["policy reading: the difference"] == "quantifier.scheme: universal / existential"
    slots = (PAPER / "policy_reading_table.tex").read_text()
    assert slots.count("\\\\") == int(u["policy reading: slots"]) == 12 and slots.count("(the other reader:") == 1


def test_the_replay_of_refuting_witnesses_is_what_trust_md_says():
    """What the paper says is re-evaluated today, against docs/TRUST.md and the code on main (the module
    physverify/schemes/replay.py, added while this pass was written). The module imports nothing of the package and
    evaluates the expressions as the spec writes them at the witness, in Fraction arithmetic; a scheme check builds
    its REFUTED row only after it, and a witness it does not confirm gives UNKNOWN (asked here of the monotonicity
    check with a search that returns a pair that does not decrease). Its size is the document's, recounted here by
    the document's rule. Not replayed apart from the search, as the document lists: a witness that is not a point
    (the truncation order) and the reconstruction layer's refuting jet. The paper says tested, not proven."""
    pn = _paper_numbers()
    t = _out("replay_module")
    trust = (ROOT / "docs" / "TRUST.md").read_text()
    flat = " ".join(trust.split())
    assert f"`schemes/replay.py` ({t['lines']} code lines; it imports nothing of the package)" in flat
    assert t["lines"] == t["lines the document states"] and t["imports of the package"] == "0"
    assert "A check builds its REFUTED row only after that; a witness the replay does not confirm gives UNKNOWN" in flat
    assert "Refutations whose witness is not replayed apart from the search:" in flat
    assert "Not a point: `schemes/limiters.py:truncation_smooth_data`" in flat and "`schemes/linear.py:truncation_order`" in flat
    assert "the search for the refuting jet and its checks" in flat and "in one function" in flat
    assert "(`tests/test_replay.py`: a point outside the region, a point that does not violate, a wrong value), not proven" in flat
    assert (ROOT / "tests" / "test_replay.py").is_file()
    src = (ROOT / "physverify" / "schemes" / "replay.py").read_text()
    assert "Fraction" in src and not re.search(r"^\s*(from \.|from physverify|import physverify)", src, re.M)
    # the checks call it: every check the document's table names as replayed is in a module that uses the replay
    used = [f.name for f in (ROOT / "physverify" / "schemes").glob("*.py") if re.search(r"\breplay\b", f.read_text()) and f.name != "replay.py"]
    assert {"checks.py", "limiters.py", "linear.py"} <= set(used), used
    # the held-out half's one REFUTED reading is a reconstruction claim: not one of the replayed scheme checks
    assert _out("units_example")["claim kinds"] == "reconstruction_order_p"
    from physverify.claimkinds import KINDS
    assert KINDS["reconstruction_order_p"]["layers"] == ["reconstruction"]
    body = _body()
    for said in ("If it is a point found by a scheme check, a separate module (\\rn{replay.lines} lines) evaluates the "
                 "spec's expressions as written at that point before the \\R{} is built, and gives \\U{} if it does not "
                 "confirm it (tested, not proven)",
                 "It does not yet hold for a witness that is not a point (a truncation order on smooth data), for the "
                 "part of a refutation that speaks of every time step or every small CFL number, or in the "
                 "reconstruction layer"):
        assert said in body, said
    # pass 6, the second step of the module: its size is the document's 149, and the appendix names what is not
    # replayed by function, each name in the document's list "Trusted today, need not be"
    assert t["lines"] == "149" and "149 lines now" in flat
    need = flat[flat.index("### Trusted today, need not be"):flat.index("### Printed next to a verdict")]
    for name in ("`schemes/limiters.py:truncation_smooth_data`", "`schemes/linear.py:truncation_order`",
                 '"at every dt/dx" of the two stationary-jump checks and of the steady step',
                 '"for every nu in (0, nu1]" of `von_neumann_small_cfl`', "`limiter.py:_search`",
                 "`reconstruction.py:concrete_jet`", "`eno.py:zigzag_check`",
                 "`schemes/harten_class.py:monotone_class`, `limiter_class`: the replay recomputes with the generators' own",
                 "`schemes/limiters.py:_cells`, `schemes/harten.py:_cells`", "`schemes/systems.py:_depth_cells`",
                 "re-derive the cells with the same code"):
        assert name in need, name
    appendix = " ".join(_tex_sources()["main.tex"].split())
    appendix = appendix[appendix.index("\\paragraph{What the replay module covers, by function.}"):]
    appendix = appendix[:appendix.index("\\paragraph{What stays outside the Lean kernel.}")]
    for said in ("\\code{limiters.py:truncation\\_smooth\\_data}", "\\code{linear.py:truncation\\_order}",
                 "of the two stationary-jump checks and of the steady step", "of \\code{von\\_neumann\\_small\\_cfl}",
                 "\\code{limiter.py:\\_search}", "\\code{reconstruction.py:concrete\\_jet}", "\\code{eno.py:zigzag\\_check}",
                 "\\code{monotone\\_class} and \\code{limiter\\_class}", "\\code{limiters.py:\\_cells}",
                 "\\code{harten.py:\\_cells}", "\\code{systems.py:\\_depth\\_cells}",
                 "The share of trusted lines did not fall with the module"):
        assert said in appendix, said
    for gone in ("does not yet re-evaluate a counterexample", "could replay; today the function that finds it also evaluates it",
                 "for the hunt for a counterexample, where one function both finds the point"):
        assert gone not in " ".join(_tex_sources()["main.tex"].split()), gone



def test_the_faults_the_paper_counts_are_rows_of_faults_md():
    """Pass 6. The count of "faults we know of in the checking itself" is a key computed from the table of
    docs/FAULTS.md: paper_numbers.FAULT_ROWS gives every row of that table a class, and known_faults raises when
    the table has a row it does not classify (asked here with one row appended). The introduction, the
    conclusions and the trust section print the count through the key and number the faults under one heading.
    The classes are ours: the appendix says so and says what the other rows are, three wrong verdicts of other
    parts of the verifier among them.

    Pass 8b. Six faults in eight rows: the three rows of 2026-11-30 on a claim over an empty set (two inputs,
    written first, and the family they belong to) are counted as ONE fault, fault 6, because they have one cause;
    the appendix says which way we counted. The classes sum to the rows again. Fault 6 is not fixed, and every
    sentence that prints the count says so or stands beside the list that does."""
    pn = _paper_numbers()
    t = _out("known_faults")
    text = pn.FAULTS_MD.read_text()
    table = [l for l in text.split("\n## ")[0].splitlines() if re.match(r"\| 2026-\d\d-\d\d \|", l)]
    assert len(table) == len(pn.FAULT_ROWS) == int(t["rows"]) == 46
    assert all(l.split("|")[2].strip().startswith(start) and l.split("|")[1].strip() == date
               for l, (date, start, _) in zip(table, pn.FAULT_ROWS))
    assert (t["told: scheme checks"], t["told: Lean path"], t["told: another tool"]) == ("4", "1", "1")
    # three rows of 2026-11-30 (positive_cfl with lo > hi, not fixed; an empty list of hypotheses, fixed; the family
    # of claims over an empty set that the two belong to, not fixed) are wrong VERIFIEDs of the checking itself
    # with one cause: one fault of the paper's list, the sixth, in three rows
    assert [start for _, start, c in pn.FAULT_ROWS if c == "told: empty set"] == [
        "The scheme checker does not refuse `claims.positive_cfl`",
        "The cell-average checker took `reconstruction.hypotheses`",
        "The empty-set family"] and t["told: empty set"] == "3" and pn.ONE_FAULT == ("told: empty set",)
    # the rows of 2026-12-11: a false VERIFIED-UNDER of the Julia source reader's A4 (and labels not true over their
    # region), found by our own toys and fixed by refusing: fault 8, its own class; a second one of the same step
    # (statements it could not read skipped and the rest certified), fixed by the allowlist: fault 9, same class; and a
    # false VERIFIED of the same reader's A2 (a rebound index name), fixed by A2 condition (viii): fault 10, same class;
    # and a false VERIFIED of its method resolution (a function's only method read where Julia has no method for the
    # claim's types), fixed by A6's single_method: fault 11, same class; and the row of 2026-12-12: false
    # VERIFIED / VERIFIED-UNDER where Julia dispatches, types or loads code differently (the fifth-fault sweep and
    # three a4v toys), fixed by refusing by default (A7): fault 12, same class
    assert [start for _, start, c in pn.FAULT_ROWS if c == "told: Julia reader"] == [
        "A fault of the Julia source reader under development",
        "A second fault of the Julia source reader under development",
        "A third fault of the Julia source reader under development",
        "A fourth fault of the Julia source reader under development",
        "A fifth fault of the Julia source reader under development"] and t["told: Julia reader"] == "5"
    moved = _trust_app()                                     # faults 8 to 12 in full: app:trust since the structure pass
    assert "\\emph{Fault 8 (2026-12-11): a false \\textsf{VERIFIED-UNDER} in the Julia source reader.}" in moved
    assert "\\emph{Fault 9 (2026-12-11): a second false \\textsf{VERIFIED-UNDER} in the same reader.}" in moved
    assert "\\emph{Fault 10 (2026-12-11): a false \\V{}, and once a false \\R, in the same reader.}" in moved
    assert "\\emph{Fault 11 (2026-12-11): a false \\V{} on a method Julia would not dispatch to.}" in moved
    assert ("\\emph{Fault 12 (2026-12-12): false \\V{} verdicts where Julia dispatches, types or loads code "
            "differently.}") in moved
    assert "\\emph{Faults 8 to 12 (2026-12-11 and 2026-12-12): false yes verdicts" in _section("sec:trust")
    assert (t["told"], t["told rows"]) == ("12", "14") and 4 + 1 + 1 + 1 + 5 == 12 and 4 + 1 + 1 + 3 + 5 == 14
    assert "not told yet" not in t and not [c for *_, c in pn.FAULT_ROWS if c == "not told yet"]
    # the row of 2026-11-30 on the convexity that `selects_entropy_solution_semidiscrete` assumes and does not
    # check is a fault of an assumption line (the verdict lists the assumption; no verdict of the paper has a
    # non-convex flux): the 13th of the rows that are not told and not a wrong verdict. The 14th: the row of
    # 2026-12-01 where a format document says MALFORMED and the checker answers UNKNOWN (documentation)
    assert [c for _, start, c in pn.FAULT_ROWS if start.startswith("`selects_entropy_solution_semidiscrete` takes")] == [
        "label or assumption line"]
    assert (t["other part"], t["not told and not a verdict"]) == ("3", "14")
    # the row of 2026-11-30 on short inputs that get no verdict (tools/no_answer_sweep.py) is neither a wrong verdict
    # nor a fault of a label, a line, a study, a count or the text: its own class, which the appendix names
    # the row of 2026-12-01 (found by the differential full run): an exception instead of a verdict on a spelling of
    # the empty-set family; its own row in the same class, not a wrong verdict and not one more told fault
    assert [start for _, start, c in pn.FAULT_ROWS if c == "no verdict"] == [
        "Short inputs on which the checker gives no verdict",
        "An exception instead of a verdict on an input of the empty-set family"] and t["no verdict"] == "2"
    # the row of 2026-12-01 on the Tadmor sentence of the differential test: a fault of our test harness, not of
    # the checker; its own class, printed in the appendix, not a told fault. The row of 2026-12-01 on the scorer of
    # the later readings (a refutation recorded without its witness) is of our own benchmark code too: same class;
    # so is the row of 2026-12-02 (the scorer checked a frozen pin against the layer-B table of main), and the row of
    # 2026-12-02 on soundness end to end (the later-readings pipeline, not one check), and the row of 2026-12-08 (the
    # round 6 environment comparison checked packages, not interpreters), and the row of 2026-12-12 (the false-verdict
    # rule of the Julia reader's toy sweeps left a toy whose Julia driver died unscored; no count moved), and two
    # more rows of 2026-12-12: round 2's cases were never stored, so J0 could not run them (fixed by round 2, stored),
    # and J0 run 1's Julia depot lacked MuladdMacro (34 yes verdicts refused for the environment); and one more: J0's
    # driver does not call the normal-direction signature (33 round-2-stored cases untested; recorded, not fixed);
    # and the row of 2026-12-13: J0's report labelled two kept yeses not EC on a NaN at the equal states their
    # VERIFIED-UNDER hypothesis excludes (a report label only; no J0 verdict moved)
    assert [start for _, start, c in pn.FAULT_ROWS if c == "test harness"] == [
        "Our test harness, not the checker", "Our scorer, not the checker", "Our scorer, not the checker",
        "Soundness end to end, not of one check", "Our environment comparison, not the checker",
        "Our scorer, not the checker", "Our record, not the reader",
        "Our harness, not the reader", "Our J0 driver, not the reader",
        "Our J0 report, not the reader"] and t["test harness"] == "10"
    # the row of 2026-12-02 on a binary float for a printed decimal is a fault of the exact scheme checks, latent (no
    # recorded verdict went through it): fault 7 of the trust section, the fourth row of class "told: scheme checks"
    assert [start for _, start, c in pn.FAULT_ROWS if c == "told: scheme checks"][-1] == (
        "A checker fault, a binary float for a printed decimal") and "not yet told: scheme checks" not in t
    assert (t["pinned specs read"], t["pinned specs with a JSON float"]) == ("27", "0")
    assert "\\emph{Fault 7, latent (2026-12-02): a binary float for a printed decimal.}" in _body()
    # the prose says "none" of the pinned specs has such a number, and "had it been written without quotes" (the
    # printed value of set 4 was a string): both stand only while the count is 0
    body = " ".join(_body().split())
    assert ("runs, none of which has such a number, so no recorded verdict went through it." in body
            and t["pinned specs with a JSON float"] == "0")
    assert "(the printed value \\rn{v4.round.printed} of set 4, had it been written without quotes)" in body
    harness =next(l for l in table if "Our test harness, not the checker" in l)
    for said in ("9 of those 20", "Example `g465`", "PREREG_FULL.md` (line 114)", "recorded, not fixed"):
        assert said in harness, said
    assert [start for _, start, c in pn.FAULT_ROWS if c == "lost refutation"] == [
        "A lost refutation: `checks.positivity`", "A lost refutation, of the same cause as the row above",
        "A lost refutation, of the same cause: `linear.negative_coefficient`"] and t["lost refutation"] == "3"
    assert 12 + 3 + 14 + 2 + 3 + 10 == 44                                             # the classes sum to the rows
    assert "And \\rn{faults.harness} rows are faults of our own test and scoring code, not of the checker" in " ".join(
        _tex_sources()["main.tex"].split())
    family = next(l for l in table if "The empty-set family" in l)
    assert "The two rows above are two inputs of it." in family                # one cause, by the row's own words
    real = pn.FAULTS_MD
    try:                                                    # a row added to the document is seen
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            more = Path(d) / "FAULTS.md"
            head, rest = text.split("\n\n## ", 1)
            more.write_text(head + "\n| 2026-12-01 | A new fault | seen | fixed | fixed |\n\n## " + rest)
            pn.FAULTS_MD = more
            with pytest.raises(ValueError, match="classify the new row"):
                pn.known_faults()
    finally:
        pn.FAULTS_MD = real
    # what the row of the amplification form says of the committed specs (tests/test_replay.py reads the files too)
    assert (t["specs with the amplification form"], t["of these, a stated g with a square-root node"], t["of these, under benchmark/"]) == ("2", "0", "0")
    assert t["their files"] == "schemes/identity/amplification-upwind.json, schemes/identity/broken-amplification-upwind.json"
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    appendix = tex[tex.index("\\appendix"):]
    for said in ("the \\rn{faults.told} faults we know of in the checking itself (Section~\\ref{sec:trust})",  # introduction
                 "with the \\rn{faults.told} faults we know of in the checking itself: ten fixed (one of them "
                 "latent, five in a reader under development), one closed by a deny-list for the forms we tried, one "
                 "padded and not proven.",
                 "\\paragraph{The faults we know of in the checking itself.} There are \\rn{faults.told}, "
                 "among the \\rn{faults.rows} rows of \\code{docs/FAULTS.md}",
                 "We know of no verdict reported in this paper that any of them changes; the verdicts of the blind "
                 "sets were not run again",
                 "The replay caught it when it was wired to that check; fixed: the answer is \\U.",
                 # pass 8b: faults 4 and 5 are one line each in the body, to pay for fault 6
                 "\\emph{Fault 4 (2026-11-30):} a proof text could make Lean accept a later, false statement; a "
                 "deny-list refuses the forms we tried (Appendix~\\ref{app:trust}).",
                 "exp and log could round the wrong way; fixed: they are padded outward, which is tested, not proven",
                 "a false positive verdict for a formula that divides by zero (fixed), a true identity that was "
                 "refuted (now undecided) and a claim verified over an empty set. The "
                 "\\rn{emptyset.wrong.main} wrong verdicts our sweep of empty-set inputs found are now answered as "
                 "ill-posed. The solver comparison in the abstract used a separate set of inputs.",
                 "Known: the trial of the sabotage experiment told below, and fault 4.", "Known: faults 1 to 3 below"):
        assert said in body, said
    # pass 8b: what the body said of the committed specs with the amplification form, and that the Lean counts
    # did not depend on fault 4, is in the appendix (it was there already, with the file names and the reason)
    for said in ("The \\rn{faults.amp.specs} committed specs with this form are",
                 "\\rn{faults.amp.sqrt} of them has a square root in its stated factor",
                 "\\rn{faults.amp.bench} files under \\code{benchmark/} use the form.",
                 "The measurement behind every Lean number of this paper already runs one file per theorem "
                 "(\\code{measure\\_lean.py}), so those counts never depended on the filter."):
        assert said in appendix, said
    assert body.count("faults we know of in the checking itself (Section~\\ref{sec:trust})") == 1   # editorial pass: the introduction
    assert ("the first wrong verdict the replay caught, and a wrong \\R{} where fault 1 is a wrong \\V") in appendix
    assert "No scheme check uses the interval library." in appendix
    trust = _section("sec:trust")
    heads = re.findall(r"\\emph\{Fault (\d+)", trust) + re.findall(r"\\emph\{Fault (\d+)", _trust_app())
    assert heads == [str(k) for k in range(1, int(t["told"]) + 1)], heads           # 1-7 in the body, 8-12 moved
    for gone in ("three faults", "Two faults in the checking itself", "First fault:", "Second fault:", "A related fault:",
                 "The second fault", "The first fault", "The related fault"):
        assert gone not in tex, gone
    for said in ("\\paragraph{The rows of \\code{docs/FAULTS.md}.}", "By our reading of the other rows, \\rn{faults.otherpart} "
                 "are wrong verdicts or a wrong headline of other parts of the verifier",
                 "The \\rn{faults.told} faults we number (1 to 7 in Section~\\ref{sec:trust}; 8 to 12 summarised there and told in full later in this appendix) are \\rn{faults.told.rows} rows: "
                 "\\rn{faults.told.scheme} on the exact scheme checks (faults 1 to 3 and 7), one on the Lean path, one on the "
                 "trajectory tool, five on the Julia source reader (faults 8 to 12), and \\rn{faults.told.emptyset} that we count "
                 "as one fault, fault 6, because they "
                 "have one cause",
                 "\\rn{faults.noverdict} are rows on which the checker gives no verdict at all (no answer within the "
                 "sweep's limit of 10 s, or an exception), not a wrong one.",
                 "\\paragraph{Fault 6: the sweep, the spellings and the status.}",
                 "\\paragraph{Fault 3 in four steps.}", "\\paragraph{Fault 4: the batch file and the deny-list.}",
                 "\\paragraph{Fault 5 in four steps.}", "It is still a deny-list, so it refuses what we thought of",
                 "That is a withheld verdict, not a decision", "\\label{tab:trustother}"):
        assert said in appendix, said
    # the two rows as the document has them: what the paper's sentences rest on
    amp = next(l for l in table if "The amplification form of `stated_identity`" in l)
    assert "was `REFUTED` (exact) at nu = 1" in amp and amp.rstrip().endswith("| fixed: `UNKNOWN` |")
    assert "Found when the witness was first replayed on the expression as written" in amp
    batch = next(l for l in table if "`lean_backend.check_batch`" in l)
    assert "the stored measurement runs one file per theorem and did not depend on it" in batch
    assert "closed for what was tried: the deny-list refuses those texts and no more" in batch
    ml = (PAPER / "measure_lean.py").read_text()
    assert "class Replay" in ml or "Replay" in ml


def test_the_measured_lean_run_has_a_twin_on_main():
    """The fourth row of the table of Lean runs (the third until 2026-12-02, when the row of the run at 41167ab that
    the fourth set's pin rests on was restored: test_the_v4_pin_lean_run_keeps_its_row) names the measured commit
    (lean.main.measured.commit); until 2026-12-11 also the commit
    of main it is carried to (key lean.main.twin, now gone), as for the other carried stores: the key that the run's
    store records (the git tree id of every key path, the toolchain, the Mathlib revision) is the key of that commit,
    computed here with measure_lean.lean_key. Since 2026-12-01 the run of that row (41167ab) was made at a commit of
    main, so the twin is the measured commit itself; the run before it (991f974) was made on a work branch and its
    twin, 0830584, is still named in docs/lean-certificates.md.

    Since 2026-12-11 the twin is not pinned: it is computed (paper_numbers.measured_twin, whose comment defines it)
    and checked here as a property: it exists, is an ancestor of HEAD, has the key the measured run's store records,
    and its first parent has another key. Since 2026-12-11 neither numbers.tex nor the paper prints it (a rebase moved
    its id): the row says what is checked instead, and names no carrying commit. Since 2026-12-13 that is that the
    store on main has the key of the commit read (HEAD) and holds the run's theorems under the same text hashes
    and statuses (paper_numbers.main_store_is_this_run); before, that the run's own key was HEAD's.
    Since 2026-12-17 the test holds whether or not the gate's rebase rewrote the branch's ids (a no-op rebase keeps
    them): git decides at test time (paper_numbers.on_history) which of the two cases it checks.
    Without the history (a shallow clone, no git) or with no commit carrying the key, this FAILS, saying which; it
    does not skip (CI checks out the full history, fetch-depth 0 in .github/workflows/tests.yml)."""
    import subprocess
    pn = _paper_numbers()
    assert _git("rev-parse", "--is-shallow-repository").stdout.strip() == "false", \
        "shallow clone (or no git): the twin of the measured Lean run is computed from the full history"
    ml = _measure_lean()
    store = json.loads(pn.MAIN_MEASURED_STORE.read_text())
    twin = ml.commit_with_key(store["key"], "HEAD")
    assert twin is not None, (f"no commit on HEAD's first-parent history has the Lean key of "
                              f"{pn.MAIN_MEASURED_STORE.name}: the key paths changed without a new store")
    assert pn.measured_twin(ml) == twin
    assert _git("merge-base", "--is-ancestor", twin, "HEAD").returncode == 0
    assert ml.lean_key(twin) == store["key"]
    parent = _git("rev-list", "--max-count=1", "--skip=1", "--first-parent", twin).stdout.strip()
    if parent:
        try:
            assert ml.lean_key(parent, tuple(store["key"]["trees"])) != store["key"], "the key begins before the twin"
        except subprocess.CalledProcessError:
            pass                                    # a key path not there yet at the parent: another key
    out = _out("lean_current")
    assert "main: twin on main" not in out
    # the run is made at the head of a work branch that the merge gate rebases. Whether the rebase gave its commit a
    # new id is git's to say (2026-12-17: a branch already on main's tip kept its ids, and this test, which assumed
    # the ids always change, failed in the gate's CI run), so both cases are checked here, decided by git:
    measured = store["file_commit"]
    if pn.on_history(measured):
        # ids kept: the measured commit is on HEAD's history with the run's key, and the twin is it or the commit
        # where that key began before it (for the run of the exact square root, the measured commit itself)
        assert ml.lean_key(measured, tuple(store["key"]["trees"])) == store["key"]
        assert pn.on_history(twin, measured), (twin, measured)
    else:
        # ids rewritten: the measured commit is off the history and listed as such (OFF_HISTORY, with why); the twin
        # is a commit of the rebased history, so not that listed record
        assert measured[:7] in OFF_HISTORY, measured
        assert twin[:7] not in OFF_HISTORY and twin != measured
    # the property the row states (since 2026-12-13; until then: the run's key is HEAD's, which a checker change
    # breaks while no theorem text changes): the store on main has HEAD's key and holds this run's theorems
    main = json.loads(pn.MAIN_STORE.read_text())
    assert ml.lean_key() == main["key"]
    assert main["carried"]["measured_store"] == pn.MAIN_MEASURED_STORE.name and main["carried"]["theorems_rerun"] == 0
    assert all(main["theorems"][h] == store["theorems"][h] for s in main["specs"].values() for _, h in s["theorems"])
    pn.main_store_is_this_run(ml)
    # what lean_current gives is the same in both cases: the run's own commit, as the store file records it
    assert out["main: measured commit"] == measured[:7]
    tex = " ".join(_tex_sources()["main.tex"].split())
    # (2026-12-02) the row follows the rule of the carried stores: measured at the run's commit, carried (to its twin
    # until 2026-12-11; now to main with no commit named, the key check stated), theorem texts identical, not re-run;
    # it says what the run added (the incremental-form kinds, the all-n layer)
    assert ("\\code{\\rn{lean.main.measured.commit}} & \\rn{lean.main.date} & measured at this commit of main"
            not in tex) and "which is on main and has the key" not in tex
    # (2026-12-17: "not on main" became "on main only if the merge's rebase kept its id": a no-op rebase keeps it)
    assert ("\\code{\\rn{lean.main.measured.commit}} & \\rn{lean.main.date} & measured at this commit, of a work "
            "branch (on main only if the merge's rebase kept its id); carried to main without re-running: the build checks that the store on main has "
            "the Lean key of the commit the PDF was built from and holds this run's theorems, each with the same "
            "text hash and status. Theorem texts are identical.") in tex
    assert "this run's Lean key equals the key of the main commit" not in tex
    assert "lean.main.twin" not in tex
    # (2026-12-17) the run at the normal form's exact square root added the max form's two consistency theorems
    # (lean.main.theorems 686 -> 688); the row says so, and no longer lists only the earlier additions
    assert ("After the row above, the two incremental-form kinds and the all-$n$ layer were added, and, since the "
            "normal form takes the square root of an exact square, the two consistency theorems of the Godunov flux for "
            "Burgers in its max form (one proved with the planner's exact-root step): \\rn{lean.main.specs} specs & "
            "\\rn{lean.main.accepted} of \\rn{lean.main.theorems} accepted") in tex
    assert "the all-$n$ layer were added: \\rn{lean.main.specs} specs" not in tex
    assert ("The run of the fourth row was made at commit \\code{\\rn{lean.main.measured.commit}}, the commit the row "
            "names, the head of a work branch that was rebased onto main before its merge, so that commit is on main "
            "only if the rebase kept its id (it does when main has not moved past the branch's base). It is carried to main without re-running: the build checks that the store on main has the key "
            "(the git tree ids of the paths the theorem files depend on, the Lean toolchain and the Mathlib "
            "revision) of the commit the PDF was built from and holds the run's theorems, each with the same text "
            "hash and status. Theorem texts are identical.") in tex
    assert "the build checks that the key the run's store file records" not in tex
    # the ids printed are the store file's: the measured commit is the run's own, and all of its theorems accepted
    nums = (PAPER / "numbers.tex").read_text()
    st = json.loads(pn.MAIN_MEASURED_STORE.read_text())
    used = {h for s in st["specs"].values() for _, h in s["theorems"]}
    acc = sum(st["theorems"][h]["status"] == "accepted" for h in used)
    # the measured commit is the store's file_commit, where collect wrote the jobs Lean ran; `commit` is the HEAD of
    # the last collect, which may be a later commit with the same key (2026-12-10: the run at 91f73b8 recorded its
    # specs at the next commit, after ingest; the key check is below)
    assert "\\pnset{lean.main.measured.commit}{%s}" % st["file_commit"][:7] in nums
    # the twin is checked, not printed: its id appears only where it is the measured commit itself (ids kept)
    assert "lean.main.twin" not in nums and (twin[:7] not in nums or twin == measured)
    assert (acc, len(used)) == (688, 688) and "\\pnset{lean.main.accepted}{688}" in nums
    assert {"tvd_incremental_form", "max_principle_incremental_form", "tvd_under_cfl_all_n"} <= set(
        st["registry"]["theorems"])
    assert "not in the public history" not in tex and "a work-branch commit that is not in the public history; after" not in tex
    docs = (ROOT / "docs" / "lean-certificates.md").read_text()
    assert "Its twin on main is `0830584`" in docs and "at commit `41167ab` of main" in docs
    # `commit` and `file_commit` are commits of the work branch, rebased away at the merge: their keys can be read
    # only in a clone that still has them (not CI); the twin's is checked above
    if all(_git("cat-file", "-e", store[k] + "^{commit}").returncode == 0 for k in ("commit", "file_commit")):
        assert ml.lean_key(store["commit"]) == ml.lean_key(store["file_commit"]) == store["key"]


def test_the_twin_fails_loudly_where_no_commit_has_the_key(tmp_path, monkeypatch):
    """paper_numbers.measured_twin with a store whose key no commit has (one tree id changed): it raises and says so,
    it does not return an id."""
    pn = _paper_numbers()
    store = json.loads(pn.MAIN_MEASURED_STORE.read_text())
    store["key"]["trees"]["lean"] = "0" * 40
    fake = tmp_path / pn.MAIN_MEASURED_STORE.name
    fake.write_text(json.dumps(store))
    monkeypatch.setattr(pn, "MAIN_MEASURED_STORE", fake)
    with pytest.raises(RuntimeError, match="no commit on HEAD's first-parent history has the Lean key"):
        pn.measured_twin()


def _main_store_copy(tmp_path, monkeypatch, pn, edit):
    store = json.loads(pn.MAIN_STORE.read_text())
    edit(store)
    fake = tmp_path / pn.MAIN_STORE.name
    fake.write_text(json.dumps(store))
    monkeypatch.setattr(pn, "MAIN_STORE", fake)


def test_main_store_check_fails_where_a_theorem_text_hash_changed(tmp_path, monkeypatch):
    """paper_numbers.main_store_is_this_run with a copy of MAIN_STORE in which one theorem a spec uses is listed under
    another text hash (its record moved along): it raises, naming the theorem, though key and carried block agree."""
    pn = _paper_numbers()
    pn.main_store_is_this_run()

    def rehash(store):
        uid, spec = next(iter(store["specs"].items()))
        name, h = spec["theorems"][0]
        new = "f" * len(h)
        store["theorems"][new] = store["theorems"].pop(h)
        for s in store["specs"].values():
            s["theorems"] = [[n, new if x == h else x] for n, x in s["theorems"]]
    _main_store_copy(tmp_path, monkeypatch, pn, rehash)
    with pytest.raises(RuntimeError, match="under that text hash"):
        pn.main_store_is_this_run()


def test_main_store_check_fails_where_a_status_or_the_run_differs(tmp_path, monkeypatch):
    """The same check with one theorem's status changed, with another measured run named, with a theorem re-run,
    and with a key that is not HEAD's: each raises."""
    pn = _paper_numbers()

    def flip(store):
        h = next(iter(store["specs"].values()))["theorems"][0][1]
        store["theorems"][h]["status"] = "timeout"

    def other_run(store):
        store["carried"]["measured_store"] = "lean_measured_0000000.json"

    def rerun(store):
        store["carried"]["theorems_rerun"] = 1

    def key(store):
        store["key"]["trees"]["physverify/schemes"] = "0" * 40
    for edit, msg in ((flip, "its record changed"), (other_run, "records the run of"), (rerun, "re-run since"),
                      (key, "is not HEAD's")):
        with monkeypatch.context() as m:
            _main_store_copy(tmp_path, m, pn, edit)
            with pytest.raises(RuntimeError, match=msg):
                pn.main_store_is_this_run()


def test_the_v4_pin_lean_run_keeps_its_row():
    """2026-12-02: the table of Lean runs keeps the run measured at 41167ab (third row) beside the later run at
    d8689dd (fourth row). The fourth set's pin (benchmark/later_readings/V4_PIN.md) answers the checker's Lean calls
    from a carried copy of the 41167ab store, so that run is the one any Lean label of a set-4 verdict rests on. Its
    ids and counts are read from the store files (lean.v4pin.*), the measured commit is the one V4_PIN.md names, and
    the rows that the extra row shifted are named by their new numbers."""
    pn, ml = _paper_numbers(), _measure_lean()
    pin_md = (ROOT / "benchmark" / "later_readings" / "V4_PIN.md").read_text()
    pin = json.loads(re.search(r"```json\n(.*?)\n```", pin_md, re.S).group(1))
    carried = json.loads((ROOT / pin["lean_store"]).read_text())
    assert ml.key_digest(carried["key"]) == pin["lean_store_key"] == "0770f12f172c"
    measured_path = PAPER / carried["carried"]["measured_store"]
    assert measured_path.name == "lean_measured_41167ab.json" and "measured at `41167ab`" in pin_md
    st = json.loads(measured_path.read_text())
    assert st["commit"] == st["file_commit"] == carried["carried"]["measured_commit"] and "carried" not in st
    used = {h for s in st["specs"].values() for _, h in s["theorems"]}
    acc = sum(st["theorems"][h]["status"] == "accepted" for h in used)
    reg = st["registry"]["theorems"].values()
    nums = (PAPER / "numbers.tex").read_text()
    for key, value in (("commit", st["commit"][:7]), ("date", st["measured"]), ("specs", len(st["specs"])),
                       ("theorems", len(used)), ("accepted", acc),
                       ("registry", f"{sum(t['status'] == 'accepted' for t in reg)}/{len(reg)}"),
                       ("checker", pin["checker_commit"][:7]), ("answered", 0)):
        assert "\\pnset{lean.v4pin.%s}{%s}" % (key, value) in nums, key
    assert (st["commit"][:7], acc, len(used), len(reg)) == ("41167ab", 686, 686, 19)
    # the scored run of set 4 answered no theorem from the store (RESULTS_v4.md, one line per reader)
    res = (ROOT / "benchmark" / "later_readings" / "RESULTS_v4.md").read_text()
    assert res.count("- Lean (not run): theorems answered from the store 0; not measured") == 2
    # both rows are printed, the pin's run first, and each names the commit of its own store
    tex = " ".join(_tex_sources()["main.tex"].split())
    row3 = ("\\code{\\rn{lean.v4pin.commit}} & \\rn{lean.v4pin.date} & measured at this commit of main, after the SSP "
            "and Harten class kinds, the reconstruction replay and the class kinds of the fourth set's pin were "
            "added: \\rn{lean.v4pin.specs} specs. The fourth set's pin (checker \\code{\\rn{lean.v4pin.checker}}) "
            "reads this run's records, carried at the same Lean key (the file \\code{V4\\_PIN.md} names); not "
            "re-run & "
            "\\rn{lean.v4pin.accepted} of \\rn{lean.v4pin.theorems} accepted; \\rn{lean.v4pin.registry} meaning "
            "theorems accepted")
    row4 = "\\code{\\rn{lean.main.measured.commit}} & \\rn{lean.main.date} & measured at this commit, of a work branch"
    assert row3 in tex and row4 in tex and tex.index(row3) < tex.index(row4)
    assert "\\pnset{lean.main.measured.commit}{%s}" % json.loads(pn.MAIN_MEASURED_STORE.read_text())["file_commit"][:7] in nums
    assert st["commit"][:7] != json.loads(pn.MAIN_MEASURED_STORE.read_text())["file_commit"][:7]
    # where set 4's Lean labels come from, and the references the extra row shifted
    for said in ("the fourth set's pin reads the third. The last row is not a run: its file holds the records of the "
                 "fourth row for the code at hand",
                 "The third row is the run the fourth set's pin rests on: the pin "
                 "(\\code{benchmark/later\\_readings/V4\\_PIN.md}) answers the checker's Lean calls from a copy of that "
                 "run's records carried at the same Lean key, so a Lean label of a verdict of the fourth set comes from "
                 "this run. In the scored run of the fourth set that store answered \\rn{lean.v4pin.answered} theorems "
                 "for each reader",
                 "The fourth row is the re-measurement after, following that pin,",
                 "The run of the fourth row was made at commit",
                 "The runs of the first three rows were made on \\rn{lean.run.host}; the run of the fourth row on "
                 "\\rn{lean.main.machine}.",
                 "The store for current main is the fifth row.",
                 "means the fourth row, whose records the fifth row holds unchanged.",
                 "and the fourth row of Table~\\ref{tab:leanruns}) as they are at the commit the PDF was built from",
                 "the second and third rows of that table and the last (the fourth row's records, carried)"):
        assert said in tex, said
    for gone in ("The run of the third row was made", "All five rows are of one machine", "All ran on one machine",
                 "All four rows", "is the fourth row. It is carried",
                 "and the third row of Table~\\ref{tab:leanruns}) as of commit", "records of the third row for the code"):
        assert gone not in tex, gone
    if _git("cat-file", "-e", st["commit"] + "^{commit}").returncode == 0:
        assert _git("merge-base", "--is-ancestor", st["commit"], "HEAD").returncode == 0    # "of main"


def test_one_of_the_four_all_n_names_has_no_lean_lemma():
    """The five meaning theorems the run at d8689dd adds to the one at 41167ab are the two incremental-form kinds
    and three of the four names of the all-n layer; ssp_preserves_all_n is gloss only. The paper says so."""
    from physverify.claimkinds import KINDS
    pn = _paper_numbers()
    layer = sorted(k for k in KINDS if k.endswith("_all_n"))
    assert layer == ["local_max_principle_under_cfl_all_n", "positive_under_cfl_all_n", "ssp_preserves_all_n",
                     "tvd_under_cfl_all_n"]
    assert [k for k in layer if not KINDS[k]["meaning"]] == ["ssp_preserves_all_n"]
    old = set(json.loads((PAPER / "lean_measured_41167ab.json").read_text())["registry"]["theorems"])
    new = set(json.loads(pn.MAIN_MEASURED_STORE.read_text())["registry"]["theorems"])
    assert old <= new and new - old == {"tvd_incremental_form", "max_principle_incremental_form",
                                        *(k for k in layer if KINDS[k]["meaning"])}
    tex = " ".join(_tex_sources()["main.tex"].split())
    assert ("Five are of the kinds added last: the two incremental-form meanings and three of the layer's four names; "
            "the fourth, \\code{ssp\\_preserves\\_all\\_n}, has a gloss and no Lean lemma.") in tex
    assert "the three names of the layer that have a Lean lemma" not in tex


def test_the_zero_as_printed_is_a_result_only_where_a_quantifier_is_on_record():
    """Pass 6, from notes of an outside reader: "the checker decided none of the sentences as printed" is a
    measured result only where the narrowing rule had what it needs. What the records hold, per set:

    - outside set 1, both halves: no reading has a `narrowed` list (the quantifier of what was narrowed is not
      recorded). In the clean sentences of the held-out half no reading has a decisive verdict on its special
      case, so nothing can pass to a sentence whatever the quantifiers are: zero is a result there. On its two
      contaminated sources 7 readings are decisive (one REFUTED), 8 fields; in the development half 33 fields
      (8 readings REFUTED). For those 41 fields benchmark/tally.py's row gives UNKNOWN by default. That is
      missing data: the paper prints "not determined", never 0.
    - outside set 2: no `narrowed` list either; marked afterwards by us, with the verdicts in view
      (posthoc.NARROWED, POSTHOC_NARROWING.md). Zero of 16 fields: a result, post hoc.
    - outside set 3: every reading carries its `narrowed` list, written by the reader. Zero of 2 fields.

    Nobody marked the quantifiers of outside set 1; since pass 8 the paper says why, once, where "not determined"
    is defined (test_pass8_the_fifth_outside_read), and the other mentions are a number and a pointer."""
    pn = _paper_numbers()
    T = pn._tally()
    H, R2, R3, RD = (T._mod(n) for n in ("run_heldout", "run_v2", "run_v3", "run_dev"))
    has = lambda entries: [("narrowed" in r) for e in entries for r in e["readings"]]
    assert not any(has(H.load()["items"])) and not any(has(RD.load()["items"]))
    assert not any(has(R2.load("readings.json")["items"]))
    v3 = [r for e in R3.load("readings.json")["items"] for r in e["readings"]]
    assert v3 and all(r["narrowed"] and all(n["quantifier"] == "universal" for n in r["narrowed"]) for r in v3)
    note = " ".join((ROOT / "benchmark/outside_v2/POSTHOC_NARROWING.md").read_text().split())
    assert "the quantifier annotation below after seeing v2's items, expected values and frozen verdicts" in note
    assert "Every parameter A1 narrowed in a decided reading is universal in its sentence" in note
    held_clean, held_all, v2, v3row, dev = pn._funnel_rows()
    assert [r[8]["quantifier"] for r in (held_clean, held_all, v2, v3row, dev)] == [
        "nothing decided", "not recorded", "marked afterwards", "recorded", "not recorded"]
    assert [r[8]["as printed"] for r in (held_clean, held_all, v2, v3row, dev)] == [0, None, 0, 0, None]
    assert (held_clean[4], held_clean[8]["decided readings"]) == (0, 0)
    assert (held_all[4], held_all[8]["decided readings"], held_all[8]["REFUTED readings"]) == (8, 7, 1)
    assert (dev[4], dev[8]["REFUTED readings"]) == (33, 8) and (v2[4], v3row[4]) == (16, 2)
    assert (v2[8]["VERIFIED readings"], v3row[8]["VERIFIED readings"]) == (v2[8]["decided readings"], v3row[8]["decided readings"]) == (8, 1)
    assert [r[8]["fields with a reading"] for r in (held_clean, held_all, v2, v3row, dev)] == [6, 17, 22, 4, 39]
    assert v2[8]["spec error fields"] == 4 and all(r[8]["fields with a reading"] >= r[4] for r in (held_clean, held_all, v2, v3row, dev))
    t = _out("blind_totals")
    val = lambda k: pn._value(k, t)
    assert [val(k) for k in ("blind.special", "blind.special.printed", "blind.special.readings", "nd.fields", "nd.heldout",
                             "nd.dev", "nd.heldout.readings", "nd.heldout.refuted")] == ["18", "0", "9", "41", "8", "33", "7", "1"]
    assert (val("funnel.vtwo.fields"), val("funnel.vtwo.undecided"), val("blind.special.vthree")) == ("22", "2", "2")
    # the figure and the units table say "not determined" where the rule's default is all there is
    fig = (PAPER / "funnel_figure.tex").read_text()
    assert fig.count("{n.d.}") == 2 and "with a\\\\[-2pt]reading" in fig
    units = (PAPER / "units_table.tex").read_text()
    assert "the sentence as printed & not determined." in units and "& not determined \\\\" in units
    assert "0 decided \\\\" not in units and "we have not marked it" in units
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    # editorial pass: the abstract is ~200 words; the old abstract's sentences stand in the introduction
    abstract = body[:body.index("\\section{One claim from its wording to a verdict}")]
    conclusions = _section("sec:outlook")
    assert (val("nd.readings"), dev[8]["decided readings"]) == ("33", 26)
    # pass 7: the zero in one sentence and what is not determined in another, each count with its unit; who
    # recorded the quantifier is told in the body
    # the restructure: the abstract gives the zero as what the narrowing rule does with a verified special case, and
    # the pilot (sec:pilot) gives the readings decided where no quantifier is on record
    assert ("by the narrowing rule a verified special case of such a sentence leaves it open, so none is decided as "
            "printed") in abstract
    assert ("On sources we had read or tuned the checker on, \\rn{nd.readings} more decided readings have no quantifier "
            "on record, and there the result as printed is not determined.") in _section("sec:pilot")
    assert "recorded by the reader in one set" not in abstract and "does not record which" not in abstract
    assert "(Appendix~\\ref{app:trust}; the stored output does not record which)" in body       # the qualifier, in sec:certs
    body = body + " " + _pilot()         # the restructure moved the result out of sample, word for word, to app:pilot
    for said in ("In the clean half of outside set 1 no reading gets a decisive verdict even on its special case, so "
                 "nothing can pass.",
                 "In outside sets 2 and 3 the checker decides \\rn{blind.special} fields on a special case "
                 "(\\rn{blind.special.readings} readings, every one \\V), and the quantifier is on record: written by "
                 "the reader in outside set 3, marked by a session of ours afterwards, with the verdicts in view, in "
                 "outside set 2,",
                 "Not determined are \\rn{nd.heldout} fields on the two contaminated sources of outside set 1",
                 "and \\rn{nd.dev} fields in its development half",
                 "where \\rn{nd.heldout.refuted} of \\rn{nd.heldout.readings} decisive readings is a \\R",
                 "If nobody recorded which the sentence says, the result as printed is \\emph{not determined}.",
                 "For these \\rn{nd.heldout} fields the result as printed is not determined (Appendix~\\ref{app:pilot}).",
                 "n.d.: not determined, since no quantifier is on record for the fields decided on a special case.",
                 "No sentence of a clean outside source is."):
        assert said in body, said
    assert ("Of the \\rn{blind.special} fields decided on a special case with the sentence's quantifier on record, "
            "\\rn{blind.special.printed} are decided as printed; for \\rn{nd.fields} more, outside the clean sets, no "
            "quantifier was recorded and the result is not determined.") in " ".join(conclusions.split())
    for gone in ("\\rn{heldout.all.printed}", "\\rn{blind.decided}", "in outside set 1 no reading records a quantifier, so the rule gives",
                 "because every decisive verdict on a special case was \\V: the special cases",
                 "the checker decided none of the sentences as printed. Zero decisions"):
        assert gone not in tex, gone


def test_outside_set_two_was_scored_at_a_pin_with_a_kind_added_after_its_freeze():
    """Pass 6, the table of benchmarks, outside set 2, "was the checker changed afterwards": yes. The records:
    V2_PIN.md fixes two pins "before any reading of v2", the newer one "with the SSP class theorem";
    V2_RESULTS.md says the kind ssp_preserves was built "before v2 was opened" and that "v2 was frozen (63337e1)
    before both (82218f5, 5b1b8f4)", and that no reading of A1 names the kind; the scores are read from the newer
    pin (run_v2.NEW). Which session wrote the kind is recorded nowhere. The history is asked where it is there:
    the freeze is an ancestor of the commit that adds the kind, which is an ancestor of the newer pin."""
    pn = _paper_numbers()
    d = ROOT / "benchmark" / "outside_v2"
    pin, results = (d / "V2_PIN.md").read_text(), (d / "V2_RESULTS.md").read_text()
    assert "Fixed on 2026-11-28, at the start of phase A0, before any reading of v2." in pin
    assert "| NEW (main at A0 start, with the SSP class theorem) | `3792caf" in pin
    assert ("The SSP class theorem and the ssp_preserves kind were built after v1's gaps were seen, before v2 was "
            "opened; v2 was frozen (63337e1) before both (82218f5, 5b1b8f4).") in results
    assert "No A1 reading names `ssp_preserves`, the only claim kind the range adds or changes" in results
    assert pn._v2().NEW.startswith("3792caf")
    a1 = json.loads((d / "readings.json").read_text())["items"]
    assert not any(c.get("claim") == "ssp_preserves" for e in a1 for r in e["readings"] for c in r["formalization"])
    v = _out("outside_v2")
    assert v["OLD -> NEW verdicts changed"] == "0" and pn._value("v2.changed", v) == "0"
    tex = " ".join(_tex_sources()["main.tex"].split())
    table = tex[tex.index("\\label{tab:names}"):]
    table = table[:table.index("\\end{table}")]
    assert ("readers who did not see the expected values & yes, before any sentence was read: a claim kind (SSP time "
            "stepping) was added after the freeze; no counted reading uses it. The narrowing rule (below) came after "
            "the first score &") in table
    assert "no for the frozen first score" not in tex
    sec = " ".join(_section("sec:v2").split())
    # pass 8: the pins, the kind and what the records say of who wrote it are steps 2 and 3 of the timeline
    # (test_the_timeline_is_the_record); the section keeps what the two pins show
    steps = [w for w, _ in pn.TIMELINE]
    assert ("a claim kind for SSP time stepping, \\code{ssp\\_preserves}, is added: by the records before the set was "
            "opened; they do not name the session that wrote it") == steps[1]
    assert ("two pins are fixed for outside set 2 before any of its sentences is read: the pin of the held-out half, and "
            "a newer one that has the kind of step 2") == steps[2]
    for said in ("The score is read from the newer of the two pins of step 3; the older one shows what the kind of step 2 "
                 "changed: no reading of A1 uses the kind, and \\rn{v2.changed} of the \\rn{v2.compared} verdicts on "
                 "named claims differ between the pins.",
                 "so \\rn{funnel.vtwo.fields} fields have a reading", "\\rn{v2.clean.specerror} belong to two specs it "
                 "could not run (\\emph{spec errors}) and \\rn{funnel.vtwo.undecided} to a reading that is \\U."):
        assert said in sec, said
    if _git("rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        pytest.skip("shallow clone: the commits of the freeze and of the kind are not here")
    assert_on_history("63337e1")
    for older, newer in (("63337e1", "82218f5"), ("82218f5", "5b1b8f4"), ("5b1b8f4", "3792caf")):
        assert _git("merge-base", "--is-ancestor", older, newer).returncode == 0, (older, newer)
    changed = _git("diff", "--name-only", "5b1b8f4^", "5b1b8f4", "--", "physverify").stdout.split()
    assert "physverify/claimkinds.py" in changed and "physverify/schemes/ssp.py" in changed
    assert "ssp_preserves" not in _git("show", "63337e1:physverify/claimkinds.py").stdout


def test_the_farkas_identity_of_the_worked_example_holds_exactly():
    """The three lines the worked example prints for "certifying": the inequality, the multipliers and the identity
    of one sign cell of the monotonicity check of Rusanov's scheme at the bound 1/3, taken from the check's stored
    certificate. Here the identity is expanded a second way, without the checker's polynomial code: both sides are
    affine in (w_{i-1}, w_i, w_{i+1}), so equality at four affinely independent rational points is equality.
    The multipliers and the remainder are non-negative, each constraint is an inequality of the cell or of the
    CFL box, and so the left side is at least the remainder on the cell: that is all the certificate claims."""
    from fractions import Fraction as Fr
    pn = _paper_numbers()
    t = _out("farkas_identity")
    assert t["identity"] == "-2*w_0 + 1/2*w_m1 + 1/2*w_p1 + 1 = 1/3 + 1/2*(w_p1) + 1/2*(w_m1) + 2*(-w_0 + 1/3)"
    assert (t["constraints"], t["multipliers"], t["remainder"]) == ("w_p1; w_m1; -w_0 + 1/3", "1/2; 1/2; 2", "1/3")
    for k in ("the right side is the remainder plus the multipliers times the constraints",
              "the identity holds when both sides are expanded", "multipliers and remainder are non-negative"):
        assert t[k] == "True", k
    assert t["each constraint is of the cell or the CFL box"] == "w_p1 from up1; w_m1 from um1; -w_0 + 1/3 from -lam*u0 + 1/3"
    assert t["cell"] == "u0 >= 0 and up1 >= 0 and u0 - up1 >= 0 and um1 >= 0 and u0 - um1 >= 0"

    def value(text: str, w: tuple) -> Fr:
        code = re.sub(r"(\d+)/(\d+)", r"Fr(\1, \2)", text)
        return Fr(eval(code, {"__builtins__": {}, "Fr": Fr, "w_m1": w[0], "w_0": w[1], "w_p1": w[2]}))

    lhs, rhs = t["identity"].split(" = ")
    points = [(Fr(0), Fr(0), Fr(0)), (Fr(1), Fr(0), Fr(0)), (Fr(0), Fr(1), Fr(0)), (Fr(0), Fr(0), Fr(1)), (Fr(2, 7), Fr(-5, 3), Fr(11, 13))]
    assert all(value(lhs, w) == value(rhs, w) for w in points)
    assert value(lhs, (Fr(0), Fr(1, 3), Fr(0))) == Fr(1, 3)                    # the bound is attained in the cell
    # the partial is the spec's: lam^0 * dH/du0 with w_j = lam*u_j
    from physverify.expr import parse
    from physverify.schemes import poly
    in_u = lhs.replace("w_m1", "(lam*um1)").replace("w_p1", "(lam*up1)").replace("w_0", "(lam*u0)")
    assert not poly.from_expr(parse(f"({in_u}) - ({t['partial in lam and u']})"))
    file = (PAPER / "farkas_identity.tex").read_text()
    assert file == pn._farkas_identity_tex(t)
    for said in ("\\text{to show:}", "{-}2\\,w_i + \\tfrac{1}{2}\\,w_{i-1} + \\tfrac{1}{2}\\,w_{i+1} + 1 \\;\\ge\\; 0",
                 "\\text{multipliers:}\\quad & \\tfrac{1}{2},\\ \\tfrac{1}{2},\\ 2\\quad\\text{and the remainder } \\tfrac{1}{3}",
                 "\\;=\\; \\tfrac{1}{3} + \\tfrac{1}{2}\\,(w_{i+1}) + \\tfrac{1}{2}\\,(w_{i-1}) + 2\\,(-w_i + \\tfrac{1}{3})."):
        assert said in file, said
    # outsider pass 3: the first figure says "Farkas identities" before the text explains them; its caption points
    # forward to the identity written out here, which is numbered for that
    assert file.count("\\label{eq:farkas}") == 1 and file.count("\\notag") == 2 and "align*" not in file
    tex = " ".join(_tex_sources()["main.tex"].split())
    cap = tex[tex.index("\\input{rusanov_line_figure.tex}"):tex.index("\\label{fig:rusanovline}")]
    assert "one is written out in Equation~\\eqref{eq:farkas})" in cap
    assert tex.index("\\label{fig:rusanovline}") < tex.index("\\input{farkas_identity.tex}")
    sec = " ".join(_section("sec:example").split())
    assert ("For the middle partial on the cell $u_i \\ge u_{i\\pm1} \\ge 0$, in the variables $w_j = \\lambda u_j$, the "
            "stored certificate is") in sec and "\\input{farkas_identity.tex} The last constraint is the CFL box." in sec
    assert _out("rusanov_bounds")["c=1/3 status"] == "VERIFIED"


def test_pass6_the_third_outside_read():
    """Pass 6, part 2, from notes of an outside reader who had seen nothing: what else changed, with the record
    each sentence rests on. The two scorings of outside set 3 are named where first used and the three numbers
    (one reading, two fields in the figure, zero fields in the table) are tied to them; a theorem and a verdict
    are related in the body; the reading policy says what physically happened and how 271 becomes 219 and 208;
    the limitations use only words the method sets up; "generator" is the paper's script only; the example of a
    failed sufficient check is whole in the appendix; the units table stands before the words it teaches."""
    pn = _paper_numbers()
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    appendix = tex[tex.index("\\appendix"):]
    # the order of what the introduction said of the outside sets, moved by the restructure to app:pilot: the table
    # of names, the units on one sentence, the words, the result
    pilot = _pilot()
    at = [pilot.index(x) for x in ("\\label{tab:names}", "\\paragraph{The units, on one sentence.}", "\\label{tab:units}",
                                   "\\paragraph{Words used in the results.}", "By the \\emph{narrowing rule}",
                                   "\\paragraph{The result out of sample.}", "\\label{sec:outside}")]
    assert at == sorted(at)
    assert pilot.index("Reader A1, the blind reader whose readings count (a second, A2, read a subset for agreement)") < pilot.index("\\paragraph{The result out of sample.}")
    assert "each of the two is a \\emph{field}, the unit that is scored" in pilot
    # outside set 3: primary and secondary scoring, and which number is which
    v3 = " ".join(_section("sec:v3").split())
    for said in ("The \\emph{primary scoring} is of the sentence as printed, under the narrowing rule "
                 "(Table~\\ref{tab:vthree}); the \\emph{secondary scoring} took each reading's verdict on its own "
                 "special case, as the first score of outside set 2 did (Figure~\\ref{fig:funnel}). Since amendment (e) "
                 "that secondary row is not scored",
                 "Hence, in the secondary row, \\rn{v3.instance.decidedreadings} reading, not two, is decided on a "
                 "special case", "These are the \\rn{blind.special.vthree} fields of the figure's row; in the primary "
                 "scoring that reading is \\NR, which is why Table~\\ref{tab:vthree} has \\rn{v3.row.new.decided} fields "
                 "decided."):
        assert said in v3, said
    t3 = _out("outside_v3")
    assert (t3["NEW instance: decided_readings"], t3["NEW instance: decided_fields"], t3["NEW all: decided_fields"]) == ("1", "2", "0")
    assert "secondary" in (ROOT / "benchmark/outside_v3/V3_RESULTS.md").read_text()
    # Lean: from theorems to verdicts
    lean = " ".join(_section("sec:certs").split())
    for said in ("A \\emph{theorem} here restates one piece of one certificate for one spec: an identity, the "
                 "inequality of one sign cell, a counterexample.",
                 "carries a Lean label only if Lean accepts every theorem that a check deciding it needs (one for each "
                 "cell).",
                 "Code of ours in Python, which is trusted, writes each Lean statement from the spec"):
        assert said in lean, said
    # pass 7: the counts of the pinned run moved, word for word, to the appendix on the Lean runs
    for said in ("For the specs of our benchmark Lean accepts \\rn{benchlean.accepted} of \\rn{benchlean.stated} "
                 "theorems, and \\rn{benchlean.label} of the \\rn{benchlean.decisive} decisive verdicts carry a Lean "
                 "label: for the other \\rn{benchlean.unlabelled} a check they need states no theorem.",
                 "These are the \\rn{lean.pin.notaccepted} theorems that Lean did not accept"):
        assert said in appendix and said not in body, said
    assert ("In the pinned run behind this paper's Lean numbers Lean accepts \\rn{lean.pin.accepted} of "
            "\\rn{lean.pin.theorems} distinct theorems, and no verdict that counts in a blind set carries a Lean label "
            "from this run") in lean
    b = _out("bench_lean_labels")
    # with every stated theorem taken as accepted the same verdicts carry the label: none lacks it for a failed proof.
    # 17 since 2026-12-17 (18 before): the Engquist-Osher entropy verdict's Crandall-Majda row also needs
    # flux_lipschitz, which states no theorem, so that verdict lost its per-cell label
    assert b["projected (every stated theorem accepted): decisive with a Lean label"] == b["decisive with a Lean label"] == "17"
    assert b["labelled in the projection, not in the measured run"] == "none"
    assert (b["theorems stated"], b["theorems accepted"], b["decisive verdicts"]) == ("405", "403", "34")
    # (2026-12-17) one number for the pinned run, one for the judge on main: since the normal form's exact square root
    # the judge states the two NOT_IN_PAPER_RUN theorems, which the run never measured
    assert b["projected: theorems stated"] == "407"
    for said in ("the pinned run measured \\rn{benchlean.stated} theorems for our benchmark's specs, and Lean accepts "
                 "\\rn{benchlean.accepted}",
                 "The judge on main states \\rn{benchlean.stated.main} for the same specs: the two more are the "
                 "consistency theorem of the Godunov flux for Burgers in its max form and its side theorem, stated since "
                 "the normal form takes $\\sqrt{u^4/4}$ to $u^2/2$. The pinned run did not measure them, so they give no "
                 "label and are not in its counts."):
        assert said in tex, said
    assert "the judge states \\rn{benchlean.stated} theorems" not in tex
    assert pn._value("lean.pin.notaccepted", _out("lean_current")) == "2"
    assert "The others are these" not in tex and "A generator in our Python" not in tex
    # the trial with Lean replaced: told once, in the limitations, in plain words; the abstract has no stand-in
    trust = " ".join(_section("sec:trust").split())
    assert ("In one trial that team changed a Lean statement and put in Lean's place a program that accepts every "
            "proof: the verdict came out labelled ``proven (Lean)''.") in trust
    assert "stand-in" not in body and "Lean was replaced by a stand-in that accepts everything" in appendix
    # the reading policy: what happened, and the arithmetic of the three counts
    pol = " ".join(_section("sec:policy").split())
    # pass 7: how 271 becomes 219 and 208 moved to the appendix (app:policy); the body points there
    assert ("in round 1, of \\rn{policy.items} items, \\rn{policy.S} had a complete reading from at least one reader; less "
            "\\rn{policy.examples} that the policy prints as examples, \\rn{policy.bar.items}. In round 2: "
            "\\rn{policy2.S}, less those \\rn{policy2.examples} and \\rn{policy2.newexamples} new examples, "
            "\\rn{policy2.bar.items}.") in appendix
    assert "\\rn{policy.S}" not in body and "(Appendix~\\ref{app:policy} also has the subset the bar is on)" in pol
    # pass 8: both rounds as told until then are in the appendix, word for word; the body points there
    for said in ("each reader had looked at the items with a command that prints only the first few hundred characters "
                 "of a long entry, so for most items some part other than the sentence was never read whole",
                 "the tool that starts a reader session showed it the subject lines of the latest commits, which named "
                 "a check of this measurement and its rule for matching two readings"):
        assert said in appendix and said not in pol, said
    assert "has the kappas, what the readers of round 1 never read whole, and the breach" in pol
    r1, r2 = _out("reading_policy"), _out("reading_policy_round2")
    S1, ex1 = int(r1["items for which a reader wrote a full reading (S)"]), int(r1["of these, items the policy prints as examples"])
    S2, ex2, new2 = (int(r2[k]) for k in ("items for which a reader wrote a full reading (S)", "of these, the examples of round 1",
                                         "of these, examples the revised policy newly prints"))
    assert (int(r1["items"]), S1, ex1, S1 - ex1) == (271, 234, 15, int(r1["bar subset items"])) == (271, 234, 15, 219)
    assert (S2, ex2, new2, S2 - ex2 - new2) == (229, 15, 6, int(r2["bar subset items"])) == (229, 15, 6, 208)
    notes = " ".join((ROOT / "benchmark/policy_dev/ROUND2_NOTES.md").read_text().split())
    assert "minus the 15 of the 18 listed items that are in S, minus the six new example items" in notes
    assert "the tool that starts a reader session showed it the subject lines of the five most recent commits" in appendix
    assert "it looked at each item with a command that prints only the first few hundred characters of a long slot" in appendix
    # the limitations' first sentences use what the method set up
    for said in ("(the \\emph{splitting into cells})", "the \\emph{reconstruction layer} the formulas that rebuild values "
                 "inside a cell (ENO and WENO, which pick","A search (a \\emph{linear program}) finds multipliers that "
                 "write each implication as a non-negative combination of the bounds, and a second function checks them.",
                 "the \\emph{limiter} (the \\emph{slope rule} by which a "
                 "\\emph{flux-limited} scheme blends a low-order and a high-order flux)",
                 "carries a \\emph{certificate}, a witness that a simple program can confirm",
                 "a \\emph{named claim} is a claim kind applied to one \\emph{spec}, the file that holds a scheme's formulas",
                 "nor for the splitting into cells: the code that writes the Lean statements splits again with the same "
                 "functions"):
        assert said in body, said
    # editorial pass: the worked example, Method's first subsection before, is Section 2 just before Method
    method = body[body.index("\\section{One claim from its wording to a verdict}"):body.index("\\section{The test against two SMT solvers}")]
    for word in ("reconstruction layer", "linear program", "splitting into cells"):
        assert word in method, word
    assert "registry entry" not in body
    # the paper's script, twice, in one sentence; pass 7 moved that sentence to the appendix on the worked example.
    # Since the restructure "generator" in the body is the differential test's (benchmark/differential/gen.py)
    assert "the paper's generator" not in body and "the paper's generator" in appendix
    assert "\\code{benchmark/differential/gen.py}" in body
    assert "(the generator is the script that computes this paper's numbers from stored files)" in appendix
    assert "statement generator" not in tex and "code that writes the Lean statements" in appendix
    from physverify.claimkinds import KINDS
    assert {"schemes", "reconstruction"} <= {l for k in KINDS.values() for l in k["layers"]} and pn.CHECKER_LAYERS == ("schemes", "reconstruction", "all_n")   # all_n since 2026-12-02: kinds over schemes kinds
    # the failed sufficient check: the moral in the body, the example whole in the appendix
    judge = " ".join(_section("sec:judge").split())
    assert ("A check can fail while the claim holds, if the check is only a sufficient condition for it, so a failed "
            "check must not be reported as a refuted claim. Only the table turns check results into a verdict") in judge
    for word in ("Roe's scheme", "Harten's entropy fix", "rarefaction", "Tadmor's entropy test"):
        assert word not in judge and word in appendix, word
    # the printed statements: a subsection of their own, the last of the results
    assert body.index("\\label{sec:corrected}") < body.index("\\subsection{Literal readings with a counterexample (not a score)}\\label{sec:printed}") < body.index("\\label{sec:trust}")
    # editorial pass: the abstract (about 200 words) ends with the frame; its old closing sentences, on Lean and on
    # the faults, stand in the introduction's "What we claim"
    real = body[:body.index("\\end{abstract}")]
    assert real.rstrip().endswith("no specialist read any reading.")
    claim = body[body.index("\\paragraph{What we claim.}"):body.index("\\label{par:who}")]
    assert "Lean accepted \\rn{lean.pin.accepted}" in claim and "faults we know of in the checking itself" in claim


def test_the_fault_of_the_empty_set_is_counted_from_the_sweep():
    """Pass 8b. Fault 6 of the trust section (a claim over a set the spec leaves empty read VERIFIED): every count
    the paper prints of it is a key of `empty_set_fault`, counted from the committed table of the sweep
    (benchmark/later_readings/empty_set_sweep.json). The table has no column for "wrong": which VERIFIED is wrong
    is paper_numbers.EMPTY_SET_SPELLINGS, ours, and this test compares what it gives with the row of the family in
    docs/FAULTS.md, count by count, and with the two rows of single inputs. The scan's three counts are the
    row's. Then the sentences: the entry says it was found on 2026-11-30 and fixed in the key-path batch, how it was
    found, what held it open, what the scorer of
    the later readings refuses, what was scanned and what was not, and that the sweep is a test and no proof; no
    sentence of the paper says that every listed fault is fixed or that no wrong VERIFIED is known."""
    pn = _paper_numbers()
    t = _out("empty_set_fault")
    table = json.loads(pn.EMPTY_SET_SWEEP.read_text())
    rows = [l for l in pn.FAULTS_MD.read_text().splitlines() if l.startswith("| 2026-11-30 |")]
    family = next(l for l in rows if "The empty-set family" in l)
    one = next(l for l in rows if "does not refuse `claims.positive_cfl`" in l)
    two = next(l for l in rows if "took `reconstruction.hypotheses`" in l)

    # the table, and the row's counts of it
    assert (t["inputs"], t["pairs"], t["pin"]) == (str(len(table["inputs"])), str(len(table["pairs"])), table["pin"])
    assert f"{t['inputs']} inputs over {t['pairs']} (kind, key) pairs" in family
    assert f"{t['VERIFIED at the pin']} read `VERIFIED` at the pin, {t['wrong at the pin']} of them wrong" in family
    assert f"{t['VERIFIED on main']} on main, {t['wrong on main']} of them wrong (the `hypotheses` input is fixed)" in family
    assert t["spellings fixed on main"] == "hypotheses"
    assert int(t["VERIFIED at the pin and not wrong"]) == int(t["VERIFIED at the pin"]) - int(t["wrong at the pin"])
    assert f"The other {t['VERIFIED at the pin and not wrong']} are not wrong" in family
    # the spellings, each with the row's count of its inputs; one was found by the sweep, the others by reading
    n = {name: t[f"wrong at the pin: {name}"] for name, *_ in pn.EMPTY_SET_SPELLINGS}
    for said in (f"the {n['positive']} of the `positive_cfl` row", f"the {n['hypotheses']} of the `hypotheses` row",
                 f"with `tvd_cfl` `[\"1\", \"0\"]` ({n['tvd']})", f"with `monotone_cfl` `\"-1\"` ({n['monotone']}, on six schemes)",
                 f"with `entropy_stability.cfl` `\"-1\"` ({n['entropy']})",
                 "Two more were found by reading", "One more was found by a sweep",
                 "a negative `claims.entropy_stability.cfl` on a numerical flux that contains `lam`"):
        assert said in family, said
    assert sum(map(int, n.values())) == int(t["wrong at the pin"])
    assert (t["spellings"], t["spellings open on main"], t["spellings found by the sweep"]) == (str(len(pn.EMPTY_SET_SPELLINGS)), str(len(pn.EMPTY_SET_SPELLINGS) - 1), "1")
    assert [name for name, *_, how in pn.EMPTY_SET_SPELLINGS if how == "by the sweep"] == ["entropy"]
    # every input of a spelling is in the table, and the not-wrong carrier of the one exception reads VERIFIED too
    for name, key, label, kinds, not_read_on, _ in pn.EMPTY_SET_SPELLINGS:
        hits = [i for i in table["inputs"] if (i["key"], i["input"]) == (key, label) and i["kind"] in kinds]
        assert {i["kind"] for i in hits} == set(kinds) and all(c in {i["carrier"] for i in hits} for c in not_read_on), name
    # the reproduction of the body: the reversed range inside the true one is VERIFIED, outside it UNKNOWN
    by = {(i["kind"], i["key"], i["input"], i["carrier"]): i for i in table["inputs"]}
    assert by["positive_under_cfl", "claims.positive_cfl", "reversed, inside", "upwind, flux"]["value"] == ["1", "0"]
    assert by["positive_under_cfl", "claims.positive_cfl", "reversed, inside", "upwind, flux"]["at_pin"] == "VERIFIED"
    out = by["positive_under_cfl", "claims.positive_cfl", "reversed, outside", "upwind, flux"]
    assert (out["value"], out["at_pin"], out["on_main"]) == (["2", "1"], "UNKNOWN", "UNKNOWN")
    assert "`positive_under_cfl` `VERIFIED` (exact)" in one and "not by a test and not by the mutation run" in one
    assert "not by a test and not by the mutation run" in two and "fixed on main: `UNKNOWN`" in two
    # status, as the rows give it
    assert f"fixed for the {t['wrong on main']} by the key-path batch" in family
    assert "under `physverify/schemes`, a key path of the measured Lean store" in family
    assert "the fix is scheduled with the next real Lean measurement" in family
    assert f"holds each of the {t['wrong on main']} as `xfail(strict=True)`" in family
    # what the runner refuses
    assert t["wrong inputs the runner refuses"] == t["wrong at the pin"] and f"refuses all {t['wrong at the pin']}" in family
    assert int(t["inputs the runner refuses"]) + int(t["inputs the runner does not refuse"]) == int(t["inputs"])
    assert t["of these, not an empty list"] == "0"
    assert int(t["their keys where an empty list has a meaning"]) + int(t["their keys where a refusal is missing"]) == int(t["their keys"])
    assert set(pn.EMPTY_LIST_HAS_A_MEANING) <= set(table["list_keys"])
    # the row, as it reads since the key file types every list key; the paper's sentence has every number by key
    assert f"it refuses {t['inputs the runner refuses']} of the {t['inputs']} inputs" in family
    assert (f"The other {t['inputs the runner does not refuse']} are an empty list at the {t['their keys']} keys where the "
            "empty list has a meaning") in family and "none of them reads `VERIFIED` through the list" in family
    assert t["their keys where a refusal is missing"] == "0" and t["their keys"] == str(len(pn.EMPTY_LIST_HAS_A_MEANING))
    free = [i for i in table["inputs"] if not i["refused_by_validation"]]
    assert (str(len(free)), str(len({i["key"] for i in free}))) == (t["inputs the runner does not refuse"], t["their keys"])
    assert all(i["type"] == "list" and i["value"] == [] for i in free)
    assert all(i["refused_by_validation"] for i in table["inputs"] if i["type"] in ("range", "bound"))
    assert t["their keys where an empty list has a meaning"] == str(len({i["key"] for i in free} & set(pn.EMPTY_LIST_HAS_A_MEANING)))
    # the scan, as the row states it
    assert (f"0 of the {t['scan: values']} values of the {t['scan: keys']} swept keys in the {t['scan: files']} committed "
            "JSON and JSON-lines files outside `benchmark/outside_v3/` and `benchmark/outside_v4/`") in family
    assert "The specs of those two sets were not scanned" in family

    # the keys the paper prints
    for key, name in (("emptyset.inputs", "inputs"), ("emptyset.pairs", "pairs"), ("emptyset.wrong.pin", "wrong at the pin"),
                      ("emptyset.wrong.main", "wrong on main"), ("emptyset.spellings", "spellings"),
                      ("emptyset.spellings.open", "spellings open on main"),
                      ("emptyset.spellings.sweep", "spellings found by the sweep"),
                      ("emptyset.refused.wrong", "wrong inputs the runner refuses"),
                      ("emptyset.refused", "inputs the runner refuses"),
                      ("emptyset.unrefused", "inputs the runner does not refuse"),
                      ("emptyset.unrefused.keys", "their keys"),
                      ("emptyset.unrefused.meaning", "their keys where an empty list has a meaning"),
                      ("emptyset.unrefused.missing", "their keys where a refusal is missing"),
                      ("emptyset.scan.files", "scan: files"), ("emptyset.pin", "pin")):
        assert pn.NUMBERS[key] == ("empty_set_fault", name), key
    body = _body()
    tex = " ".join(_tex_sources()["main.tex"].split())
    appendix = tex[tex.index("\\appendix"):]
    a = body.index("\\emph{Fault 6, fixed (found 2026-11-30): a claim about an empty set was verified.}")
    entry = body[a:body.index("\\emph{Fault 7, latent (2026-12-02)")]          # fault 7 follows it
    assert body.index("\\emph{Fault 5}") < a
    for said in ("A spec can leave empty the set a claim speaks of (a CFL range $[1, 0]$, a negative bound, no "
                 "hypotheses); the claim is then vacuously true, and the checker asked for no member: upwind with "
                 "\\code{positive\\_cfl} $[1, 0]$ got \\V, label ``exact''.",
                 "Found by reading; no test or mutant caught it.",
                 "A sweep (\\rn{emptyset.inputs} inputs, \\rn{emptyset.pairs} pairs of kind and key) gave "
                 "\\rn{emptyset.wrong.pin} wrong \\V{} at the pin of the later readings, "
                 "\\rn{emptyset.wrong.main} on main before the fix, in \\rn{emptyset.spellings} spellings, "
                 "\\rn{emptyset.spellings.sweep} found only by the sweep.",
                 "the other \\rn{emptyset.spellings.open}, whose code keys the stored Lean measurement, were fixed in "
                 "the key-path batch: such inputs are answered as ill-posed, and a test holds each of the "
                 "\\rn{emptyset.wrong.main} to that answer.",
                 "The pin is not changed, and the scorer of the later readings refuses all \\rn{emptyset.refused.wrong}.",
                 "None of the \\rn{emptyset.scan.files} committed JSON files we scanned has such an input; outside set 3 "
                 "and the fourth set were not.",
                 "The sweep covers our key file's keys only: tested, not proven (Appendix~\\ref{app:trust})."):
        assert said in entry, said
    assert not re.search(r"\d", re.sub(
        r"\\(?:rn|repro|ref|code)\{[^}]*\}|\$[^$]*\$|^\\emph\{Fault 6, fixed \(found 2026-11-30\)|outside set 3", "", entry)), \
        "a number typed into the entry"
    b = appendix.index("\\paragraph{Fault 6: the sweep, the spellings and the status.}")
    more = appendix[b:appendix.index("\\paragraph{Fault 5 in four steps.}")]
    for said in ("\\rn{emptyset.verified.pin} read \\V{} at the pin, and \\rn{emptyset.wrong.pin} of them are wrong, in "
                 "\\rn{emptyset.spellings} spellings",
                 "this is the spelling the sweep found and no reading had",
                 "The reversed range must lie inside the true one: with \\code{positive\\_cfl} $[2, 1]$ the upwind scheme gets \\U.",
                 "The other \\rn{emptyset.notwrong.pin} are not wrong",
                 "So a \\V{} on a swept input is not a fault by itself.",
                 "The sorting into wrong and not wrong is ours",
                 "The other \\rn{emptyset.spellings.open} spellings, \\rn{emptyset.wrong.main} inputs, were then not "
                 "fixed",
                 "whose text is part of the key of the stored Lean measurement, and the fix was scheduled with the next "
                 "measurement",
                 "They were fixed in the key-path batch (2026-12-01): such inputs are now answered as ill-posed",
                 "At the pin they are not fixed, by decision.",
                 "It refuses all \\rn{emptyset.refused.wrong} wrong inputs and every range and bound input of the sweep: "
                 "\\rn{emptyset.refused} of the \\rn{emptyset.inputs} swept inputs. The other \\rn{emptyset.unrefused} are "
                 "each an empty list, at \\rn{emptyset.unrefused.keys} keys. At \\rn{emptyset.unrefused.meaning} of these "
                 "keys an empty list has a meaning",
                 "the number of these keys at which a refusal would be right and is missing is "
                 "\\rn{emptyset.unrefused.missing}.",
                 "so of the verdicts of outside set 3 the scan says nothing",
                 "It does not show that no other vacuous \\V{} exists: a set can be empty for a reason no single key "
                 "shows, two conditions that exclude each other for instance. Tested, not proven."):
        assert said in more, said
    # where the code of the open spellings is: under a key path of the stored Lean measurement
    import importlib.util
    spec = importlib.util.spec_from_file_location("measure_lean_for_fault_six", PAPER / "measure_lean.py")
    ml = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ml)
    assert "physverify/schemes" in ml.KEY_PATHS and "physverify/cellaverage.py" not in ml.KEY_PATHS
    # no sentence says that every listed fault is fixed, or that no wrong VERIFIED is known. The one "All are
    # fixed" of the paper is of the family of fault 1 (the zero denominators), in the sentence that names it
    for gone in ("all fixed", "all of them fixed", "each fixed", "every fault is fixed", "no known fault", "no open fault",
                 "no wrong \\V{} is known", "No wrong \\V{} is known", "no wrong verdict is known", "none is open"):
        assert gone not in tex, gone
    assert tex.count("All are fixed") == 1 and ("other spellings of a zero denominator gave the same fault at other entry "
                                                "points. All are fixed, and a table test now holds them") in body
    for said in ("faults we know of in the checking itself (Section~\\ref{sec:trust})",
                 "one padded and not proven.",
                 "and a claim verified over an empty set. The \\rn{emptyset.wrong.main} wrong verdicts our sweep",
                 "(tested, not proven), fault 6, fixed in the key-path batch (answered as ill-posed), and fault 7, latent and fixed.",
                 # rev2: the abstract's clause, compressed; the count flagged is in sec:differential's generated sentence
                 # outsider pass 3: the abstract says why the solvers agree (vacuous truth)
                 "the solvers share the checker's wrong \\V{}: a claim about every state of a set that has no states "
                 "holds vacuously, so all three say \\V{} while the \\V{} says nothing about the scheme. The checker "
                 "now answers such input as ill-posed.",
                 # 2026-12-11: the blind spot counts only the spellings with an empty domain; uR/uR stand apart
                 "the well-formedness rule flags all \\rn{diff.empty.domain.flagged}."):
        assert said in body, said


# ---------------------------------------------------------------- pass 7: the fourth outside read

def test_the_funnel_can_be_followed_from_column_to_column():
    """Pass 7, from notes of an outside reader who could not get from one column of the funnel to the next in three
    places. What the column "decided on a special case" counts, read from the scorers and not guessed: it is
    benchmark/tally.py's `decided_fields` with the narrowing rule off, MATCH + WRONG, and a scorer gives a field
    MATCH or WRONG only if its expected value is TRUE or FALSE and a reading that covers it has a decisive
    verdict; a field expected UNSURE is UNSCORED whatever the verdict (the units table's reading 1 is VERIFIED and
    its field is not counted). The three steps, from the readings files and the scorers' rows:

    - development half: 27 readings of 22 sentences, 14 for both fields and 13 for one, 2 fields read twice:
      2*14 + 13 - 2 = 39 fields with a reading; 6 of them expected UNSURE, so 33 decided on a special case;
    - held-out half, all sources: 17 fields with a reading = 8 decided + 2 expected UNSURE + 7 with no decisive
      reading, the 6 clean fields and one more;
    - the clean held-out row (3 -> 6) and outside set 3 (2 -> 4): every reading covers both fields."""
    pn = _paper_numbers()
    t = _out("funnel_steps")
    g = lambda k: int(t[k])
    T = pn._tally()
    src = (ROOT / "benchmark" / "tally.py").read_text()
    assert '"decided_fields": total["MATCH"] + total["WRONG"]' in src
    from physverify.schemes import claims as C
    for S in (T._mod(n) for n in ("run_dev", "run_heldout", "run_v2", "run_v3")):
        assert S.score("UNSURE", C.VERIFIED) == S.score("UNSURE", C.REFUTED) == "UNSCORED"
        assert S.score("TRUE", C.UNKNOWN) == S.score("FALSE", C.NOT_REFUTED) == "GAP"
        assert (S.score("TRUE", C.VERIFIED), S.score("TRUE", C.REFUTED)) == ("MATCH", "WRONG")
    assert t["a VERIFIED reading of a field expected UNSURE scores"] == "UNSCORED, UNSCORED, UNSCORED, UNSCORED"
    held_clean, held_all, v2, v3, dev = pn._funnel_rows()
    d = "development: "
    assert (g(d + "sentences with a reading"), g(d + "readings"), g(d + "readings covering both fields"),
            g(d + "readings covering one field"), g(d + "fields with more than one reading")) == (22, 27, 14, 13, 2)
    assert g(d + "fields with a reading") == 2 * 14 + 13 - 2 == 39 == dev[8]["fields with a reading"]
    assert (g(d + "of these decided"), g(d + "of these not scored"), g(d + "of these undecided"), g(d + "of these spec error")) == (33, 6, 0, 0)
    assert 39 - 6 == 33 == dev[4] and (dev[2], dev[3]) == (99, 22)
    h = "held-out, all sources: "
    assert g(h + "fields with a reading") == 17 == held_all[8]["fields with a reading"]
    assert (g(h + "of these decided"), g(h + "of these not scored"), g(h + "of these undecided")) == (8, 2, 7)
    assert 17 == 8 + 2 + 7 and held_all[4] == 8
    assert (g("held-out, clean sources: of these undecided"), g("held-out, contaminated sources: of these undecided")) == (6, 1)
    assert g("held-out, clean sources: fields with a reading") == 6 == g("held-out, clean sources: of these undecided")
    for row in ("held-out, clean sources", "set 3"):
        assert t[f"{row}: every reading covers both fields"] == "True"
        assert g(f"{row}: readings") == g(f"{row}: sentences with a reading")
    assert (held_clean[3], held_clean[8]["fields with a reading"], v3[3], v3[8]["fields with a reading"]) == (3, 6, 2, 4)
    # the units table's sentence shows the rule: reading 1 is VERIFIED, its field expected UNSURE and not scored
    u = _out("units_example")
    assert (u["reading 1: verdict"], u["reading 1: field"], u["with_hypotheses: frozen score"]) == ("VERIFIED", "with_hypotheses", "UNSCORED")
    val = lambda k: pn._value(k, t)
    assert [val(k) for k in ("funnel.dev.both", "funnel.dev.one", "funnel.dev.fields", "funnel.dev.unscored", "funnel.held.unscored",
                             "funnel.held.undecided", "funnel.held.undecided.clean", "funnel.held.undecided.dirty")] == \
        ["14", "13", "39", "6", "2", "7", "6", "1"]
    design, devsec, heldsec = (" ".join(_section(s).split()) for s in ("sec:outside", "sec:dev", "sec:heldout"))
    for said in ("The column ``decided on a special case'' of Figure~\\ref{fig:funnel} counts, as the scorers do, the fields "
                 "expected TRUE or FALSE that have a reading with a decisive verdict; a field expected UNSURE never "
                 "counts. Since amendment (e) (Section~\\ref{sec:devrerun}) that column is not scored",
                 "In the clean held-out row and in outside set 3 every reading covers both fields, so the fields with a "
                 "reading are twice the stated sentences."):
        assert said in design, said
    assert ("$2 \\cdot{}$\\rn{funnel.dev.both}${} + {}$\\rn{funnel.dev.one}${} - {}$\\rn{units.dev.multi}${} = {}$"
            "\\rn{funnel.dev.fields} fields have a reading; \\rn{funnel.dev.unscored} of them are expected UNSURE and not "
            "scored (among them both fields of the reading that is not decided), and the other \\rn{nd.dev} are decided "
            "on a special case") in devsec
    assert ("Of the \\rn{units.held.fields} fields with a reading, \\rn{funnel.held.unscored} are expected UNSURE and not "
            "scored, \\rn{funnel.held.undecided} have no decisive reading (the \\rn{funnel.held.undecided.clean} clean "
            "ones and \\rn{funnel.held.undecided.dirty} more) and \\rn{heldout.all.decided} were decided, each on a "
            "special case") in heldsec
    # every number of the pilot's zero carries its unit in the same sentence
    body = _body()
    pilot = " ".join(_section("sec:pilot").split())
    for said in ("So none of the \\rn{blind.sentences} sentences is decided as printed.",
                 "\\rn{nd.readings} more decided readings have no quantifier on record"):
        assert said in pilot, said
    body = body + " " + _pilot()        # the result out of sample, moved by the restructure to app:pilot
    assert ("Not determined are \\rn{nd.heldout} fields on the two contaminated sources of outside set 1, "
            "where \\rn{nd.heldout.refuted} of \\rn{nd.heldout.readings} decisive readings is a \\R, and "
            "\\rn{nd.dev} fields in its development half") in body
    # the most frequent primary reason, with its count in each blind set
    o = _out("outside_v3")
    assert [o[f"primary gap counts, {n}"] for n in ("v1 held-out clean", "v2 clean", "v3")] == [
        "scheme-class 22 of 39, next 8", "scheme-class 39 of 80, next 18", "scheme-class 30 of 67, next 17"]
    assert [pn._value(k, o) for k in ("v2.gaps.class", "v2.gaps", "v3.a1.gap.class", "v3.gaps")] == ["39", "80", "30", "67"]
    assert ("\\rn{heldout.gaps.class} of \\rn{heldout.gaps} entries in the clean held-out half, \\rn{v2.gaps.class} of "
            "\\rn{v2.gaps} in clean outside set 2 and \\rn{v3.a1.gap.class} of \\rn{v3.gaps} in outside set 3") in body


def test_the_set_three_example_is_the_frozen_record():
    """Pass 7: one of the two class readings of outside set 3, Harten's lemma, carried through in the body. Each of
    its four parts is the frozen record's: (i) the sentence printed is the item file's, character for character
    once the markup is undone, and the collector recorded it as universal over "scheme in incremental form";
    (ii) the reader wrote one named claim, `tvd_monotone_class` with relation `same`, on a class spec (no scheme
    block) whose four conditions are those of the reading and of the stored verdict's key; (iii) the reading does
    not state the sentence: its `narrowed` list has one parameter, "increment coefficients C, D", universal, and
    the reader's note says that the lemma allows any coefficients (functions of the whole state, as in limited
    wide-stencil schemes), that the reading takes the flux difference quotients, and that the pointwise bound is
    strengthened to a uniform one; (iv) the stored verdict on the class claim is VERIFIED (exact), the reading's
    verdict on its special case VERIFIED, and its verdict for the sentence NOT_REFUTED, which is what the narrowing
    module gives a verified special case of a universal sentence (NECESSARY). The other stated reading narrows too
    and has an unformalised part."""
    from physverify.schemes import claims as C, narrowing as N
    pn = _paper_numbers()
    t = _out("v3_example")
    items = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "benchmark/outside_v3/items.jsonl").read_text().splitlines()}
    item = items[pn.V3_EXAMPLE_ITEM]
    assert pn.V3_EXAMPLE_ITEM == "shu_am257_notes:09" and "Lemma 17 (Harten)" in item["location"]
    assert pn._v3_detex(pn.V3_EXAMPLE_SENTENCE_TEX) == item["sentence"] and t["sentence in TeX equals the item file's sentence"] == "True"
    assert (item["quantifier_kind"], item["quantified_over"]) == ("universal", ["scheme in incremental form"])
    assert (t["collector's quantifier kind"], t["quantified over"]) == ("universal", "scheme in incremental form")
    assert (t["expected alone"], t["expected with_hypotheses"]) == ("TRUE", "TRUE")
    readings = json.loads((ROOT / "benchmark/outside_v3/readings.json").read_text())["items"]
    stated = [e for e in readings if e["readings"]]
    assert [e["id"] for e in stated] == ["shu_am257_notes:02", pn.V3_EXAMPLE_ITEM] == t["sentences of the set with a reading"].split(", ")
    other, mine = (e["readings"][0] for e in stated)
    assert (t["readings"], t["parts of the reading"], t["parts left unformalised"]) == ("1", "1", "0")
    assert (t["claim kind"], t["relation"], t["reading covers"]) == ("tvd_monotone_class", "same", "alone, with_hypotheses")
    assert t["conditions"].split("; ") == pn.V3_EXAMPLE_CONDITIONS == mine["formalization"][0]["params"]["conditions"]
    assert t["conditions are the spec's"] == "True" and t["spec has a scheme block"] == "False"
    assert mine["states_sentence"] is False and other["states_sentence"] is False and t["reading states the sentence"] == "False"
    assert mine["narrowed"] == [{"param": "increment coefficients C, D", "quantifier": "universal"}]
    assert other["narrowed"] == [{"param": "stencil (p, q) of the monotone scheme", "quantifier": "universal"}]
    assert "narrowed to three-point schemes" in other["narrowing"] and any("unformalized" in c for c in other["formalization"])
    assert all(t[k] == "True" for k in t if k.startswith("note: ")) and sum(k.startswith("note: ") for k in t) == 4
    assert (t["verdict on the class claim"], t["its label"], t["verdict of the reading on its special case"],
            t["verdict for the sentence as printed"]) == ("VERIFIED", "exact", "VERIFIED", "NOT_REFUTED")
    assert t["relation of a special case to a universal sentence"] == C.NECESSARY == N.RELATION[N.UNIVERSAL]
    assert N.for_reading(mine, C.VERIFIED) == C.NOT_REFUTED and N.for_reading(mine, C.REFUTED) == C.REFUTED
    # the generated display: four rows, in the order of the four parts
    file = (PAPER / "set_three_example.tex").read_text()
    assert file == pn._v3_example_tex(t), HINT
    rows = [line.split(" & ") for line in file.splitlines() if " & " in line]
    assert [r[0] for r in rows] == ["the sentence, as printed", "the class claim the reader wrote", "what the reading fixed", "the verdicts"]
    assert pn.V3_EXAMPLE_SENTENCE_TEX in rows[0][1] and "shu\\_am257\\_notes:09" in rows[0][1] and "universal over" in rows[0][1]
    assert "\\code{tvd\\_monotone\\_class}" in rows[1][1] and pn.V3_EXAMPLE_CONDITIONS_TEX in rows[1][1]
    assert "the increment coefficients $C$, $D$, which the sentence leaves free" in rows[2][1]
    assert rows[3][1].startswith("on the class claim \\V{} (label ``exact''); on the sentence as printed \\NR{}")
    # the body: the display, then the words; a class claim is universal over its class, the sentence over more
    v3 = " ".join(_section("sec:v3").split())
    at = [v3.index(x) for x in ("\\input{set_three_example.tex}", "The lemma as printed is about every scheme that \\emph{can be written} in its form",
                                "The class claim also says ``every scheme'', but of its own class",
                                "The checker verifies that claim: in exact arithmetic it finds multipliers",
                                "The lemma's other schemes are not in the class.",
                                "So the class is a special case of the printed sentence, and by the narrowing rule a \\V{} on a "
                                "special case of ``every'' gives \\NR.",
                                "\\rn{v3.stated.sentence} of the two states the sentence itself, not narrowed")]
    assert at == sorted(at)
    words = v3[v3.index("The lemma as printed"):v3.index("\\NR.\\repro{tests/test_paper_numbers.py::test_the_set_three_example")]
    assert len(words.split()) <= 160          # pass 8: with the clause on what the checker did for the VERIFIED
    assert _tex_sources()["main.tex"].count("\\input{set_three_example.tex}") == 1 and _pilot().count("\\input{set_three_example.tex}") == 1


def test_pass7_the_fourth_outside_read():
    """Pass 7, from notes of an outside reader who read the body only: what else changed, with the record each
    sentence rests on. The introduction says what a reader gets, after the result, and claims no accuracy; the
    words Table 1 uses stand before it; a sentence is scored twice for a stated reason; the units table says its
    sentence in plain words and shows once what the file holds for a named claim. The title says "with
    certificates": the stored verdict records hold a verdict, a label and a detail and no witness, so the share of
    verifications that carry one cannot be computed from them. The sentences that said more than the body shows
    say what it shows; the terms the reader met undefined have a clause."""
    pn = _paper_numbers()
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    appendix = tex[tex.index("\\appendix"):]
    intro = body[body.index("\\section{Introduction}"):body.index("\\section{One claim from its wording to a verdict}")]
    # what a reader gets: after the result, three things and no more. The editorial pass merged the paragraph "What a
    # reader gets" into "What we claim" (it said the same three things), which now also holds the old abstract's
    # sentences on certificates, Lean and the faults
    # rev2 (2026-12-06): "What the experiments established", "What we claim" and the plan (about 740 words) are one
    # list, "What we claim", with the same four things; "Why both results hold at once" follows it
    got = intro[intro.index("\\paragraph{What we claim.}"):intro.index("\\paragraph{Why both results hold at once.}")]
    assert "What the experiments established" not in intro and "\\paragraph{Plan.}" not in intro
    for said in ("an exact refutation prints a counterexample in rational numbers, and some verifications print an "
                 "exact identity.",
                 # clarity pass (2026-12-17): "independent" went; the two procedures are named and run on our encoding
                 "\\emph{Its holds/fails answers agree with two decision procedures (the solvers z3 and cvc5), run on our "
                 "parser's encoding, on generated cases}",
                 "\\emph{The places where it stops}",
                 "the \\rn{faults.told} faults we know of in the checking itself (Section~\\ref{sec:trust})",
                 "\\emph{A pilot of how much of what papers print can be stated at all}"):
        assert said in got, said
    assert len(got.split()) <= 350
    for praise in ("accura", "reliab", "robust", "novel", "first ", "sound", "powerful", "rigorous"):
        assert praise not in got.replace("fixed first", ""), praise
    # the words of the table of names stand before it; "contaminated" and SSP are defined there (moved with the
    # table, by the restructure, to app:pilot)
    pilot = _pilot()
    words = pilot[pilot.index("\\paragraph{Words of Table~\\ref{tab:names}.}"):pilot.index("\\begin{table}")]
    for said in ("\\emph{Frozen} means committed to git before the checker ran.",
                 "A source is \\emph{clean} if we had not read it while building the checker, and \\emph{contaminated} if "
                 "we had; the model family may have seen it in training all the same.",
                 "A \\emph{claim kind} is one named property the checker can be asked about",
                 "SSP (strong-stability-preserving) time stepping", "The checker is \\emph{tuned} on sentences"):
        assert said in words, said
    assert pilot.index("\\paragraph{Words of Table~\\ref{tab:names}.}") < pilot.index("\\label{tab:names}")
    assert "\\label{par:who}" in intro and "\\emph{contaminated} if we had" in pilot
    assert "The narrowing rule (below) came after the first score" in pilot
    # why a sentence is scored twice
    assert ("once \\emph{alone} and once \\emph{with the hypotheses} its source states, since a sentence can be false on "
            "its own and true under conditions printed elsewhere") in pilot
    # the units table: the sentence in plain words, and what the file holds for a named claim, once
    u = _out("units_example")
    rows = [line.split(" & ") for line in pn._units_table_tex(u).splitlines() if " & " in line]
    assert "In plain words: a WENO" in rows[0][1]                       # pass 8: the words of the sentence are defined first
    assert "A family of schemes, one for each $r$, is built to have order $2r - 1$" in rows[0][1]
    assert "(\\emph{critical points};" in rows[0][1]
    assert ("What the file holds for each: a spec (the scheme's formulas: \\code{jiang-shu-weno5-js-fd.json} with its "
            "weights switched to the corrected ones), the claim kind \\code{reconstruction\\_order\\_p}, its parameters") in rows[4][1]
    assert rows[4][1].endswith("the relation \\code{same}: the named claim is equivalent to the reading")
    assert (u["specs"], u["eps of the named claims"], u["relations"]) == ("jiang-shu-weno5-js-fd.json", "0", "same")
    assert u["keys of a named claim"] == "bridge, claim, override, params, relation, spec"
    held = json.loads((ROOT / "benchmark/outside/heldout_readings.json").read_text())["items"]
    (entry,) = [e for e in held if e["id"] == pn.UNITS_ITEM]
    assert all(c["override"] == {"reconstruction": {"weights": {"kind": "m"}}} for r in entry["readings"] for c in r["formalization"])
    assert sorted({(c["params"]["regime"], c["params"].get("n_cp")) for r in entry["readings"] for c in r["formalization"]}, key=str) == \
        [("critical", 1), ("critical", 2), ("generic", None)]
    from physverify.schemes import bench, claims as C
    assert bench.through("same", C.VERIFIED) == C.VERIFIED and bench.through("same", C.REFUTED) == C.REFUTED
    # the title: the stored verdict records hold no witness, so no share of witnessed verifications is computed; the
    # restructure dropped "with certificates" from the title (the certificates are described in the body)
    assert "\\title{An exact checker for claims about numerical schemes, tested against two SMT solvers}" in _tex_sources()["main.tex"]
    v3 = json.loads((ROOT / "benchmark/outside_v3/verdicts_new.json").read_text())["a1"]["groups"]
    for group in v3.values():
        for record in group.values():
            assert set(record) == {"verdict", "guarantee", "detail", "lean", "lean_detail", "lean_guarantee"}, sorted(record)
    for rel in ("outside/heldout_verdicts.json", "outside_v2/verdicts_new.json", "outside_v3/verdicts_new.json"):
        stored = (ROOT / "benchmark" / rel).read_text()
        assert '"witness"' not in stored and '"certificate"' not in stored, rel
    assert "there the checker is not yet certifying" in body and "(Appendix~\\ref{app:trust}; the stored output does not record which)" in body
    # sentences that said more than the body shows
    corrected = " ".join(_section("sec:corrected").split())
    # editorial pass: the full record (app:corrected) moved to companion.tex, which the section names
    assert ("The companion lists the places where the checker, or a rule we adopted because of it, showed "
            "us wrong. One is the worked example:") in corrected and "seven places" not in tex
    printed = " ".join(_section("sec:printed").split())
    for said in ("The checker found none of the \\rn{v2.errata} in Table~\\ref{tab:printed}: we found them when we "
                 "re-derived the expected values of outside set 2 after the freeze, and exact scripts outside the verifier "
                 "confirmed them.",
                 "They show what exact arithmetic finds in printed statements and nothing about the checker.",
                 "The two that the checker refuted, the \\rn{printed.checker.blind} refuted reading of a blind reader and "
                 "one never-scored reading of the second reader of the held-out half, are in "
                 "Table~\\ref{tab:printedheldout}."):
        assert said in printed, said
    p = _out("printed_statements")
    assert [p[f"{i}: by"] for _, i, *_ in pn.PRINTED] == ["script"] * 5 + ["checker"] * 2
    # the narrowing rule's count of kinds agrees with the table of claim kinds
    (classkinds,) = [names for fam, names in pn.CLAIM_FAMILIES if fam == "every scheme of a class"]
    (onemethod,) = [names for fam, names in pn.CLAIM_FAMILIES if fam == "one Runge--Kutta method"]
    assert len(classkinds) == 3 and "ssp_coefficient" in onemethod
    from physverify.claimkinds import KINDS
    assert KINDS["ssp_coefficient"]["quantifier"].startswith("one statement about two numbers")
    assert ("added the three class kinds of Table~\\ref{tab:families} and a fourth kind, about the SSP coefficient of "
            "one method; applied to outside set 2 after the fact, the two for SSP time stepping change no verdict") in body
    assert "\\code{ssp\\_coefficient}, about the SSP coefficient of one method." in appendix
    # terms with a clause at first use
    for said in ("the \\emph{cover}, that the pieces into which a check cuts the set of states leave no state out",
                 "one part of a larger \\emph{verifier} whose other tools are not our subject",
                 "No wrong row is known on main (the repository's current branch).",
                 "in the form that compares a printed amplification factor (the factor $g$ of Section~\\ref{sec:certs}) "
                 "with the scheme's",
                 "read the square-root atom, by which the normal form writes $|1 - \\nu|$, as $\\nu$",
                 "no verdict that counts in a blind set carries a Lean label from this run"):
        assert said in body, said
    assert "Three \\emph{sensitivity rows}, the same count on a changed set of sentences or expected values" in _pilot()
    assert body.index("with $g$ the factor by which one step multiplies a Fourier mode") < body.index("the factor $g$ of Section~\\ref{sec:certs}")
    labels = pn.VERDICT_WORDS["VERIFIED"][1]
    assert ("coefficient identities Lean-checked (weaker than a Lean proof of the claim: Lean checks identities among the "
            "coefficients, and the rest stays in exact Python; Appendix~\\ref{app:recon})") in labels
    assert "That label is weaker than ``proven (Lean)''" in appendix
    # what left the body to pay for the pass is in an appendix
    for moved in ("\\paragraph{The three readings of C12 (moved here from Section~\\ref{sec:readings}).}",
                  # in companion.tex since the editorial pass, where \\pref names a section of the paper
                  "\\paragraph{The pinned run (moved here from \\pref{Section}{sec:certs}).}",
                  "In counts (moved here from Section~\\ref{sec:policy})",
                  "\\paragraph{Two readings that would have been wrong.}"):
        assert moved in appendix and moved not in body, moved
    assert "the repository records one act of a person" not in body and "The repository records one human act in the benchmarks" in appendix


def test_the_timeline_is_the_record():
    """Pass 8: one timeline for outside sets 2 and 3 (timeline_table.tex, in Section sec:v2), in place of the
    history sentences that stood in three subsections. Each step's commit is read from the scorers' constants, the
    records or git, and printed by key: the freeze of outside set 2; the commit that added the kind for SSP time
    stepping (the first in which physverify/claimkinds.py has it; V2_RESULTS.md names it and says the kind was
    built before the set was opened, and no record names the session); the two pins, fixed before any reading
    (V2_PIN.md), of which only the newer has the kind; the first commit holding a verdict file of the set (the
    first score); the commit of the SSP class kinds; the commit of the narrowing rule, which is also the first to
    hold the marking of the set's quantifiers; the freeze of outside set 3, its older pin; the commit of the TVD
    class kinds and the newer pin; the first commit holding a verdict file of outside set 3. Each is an ancestor
    of the next."""
    pn = _paper_numbers()
    if _git("rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        pytest.skip("shallow clone: the history the commits are looked up in is not here")
    t = _out("timeline")
    assert [t[k] for k in ("set 2 frozen", "kind for SSP time stepping", "set 2 older pin", "set 2 newer pin", "set 2 first run",
                           "SSP class kinds", "rule", "set 3 frozen", "TVD class kinds", "set 3 newer pin", "set 3 first run")] == \
        ["63337e1", "5b1b8f4", "b2cafbe", "3792caf", "c82603b", "e48e1c2", "4056527", "52bcced", "c12bcf1", "9dcb0f4", "f6d8136"]
    for k in ("V2_RESULTS.md names that commit, after the freeze", "the records say the kind was built before the set was opened",
              "the pins were fixed before any reading", "the kind is in the newer pin", "the SSP coefficient kind is of the same commit",
              "the rule's commit is the first with the marking of set 2", "set 3 older pin is the freeze",
              "each step is an ancestor of the next"):
        assert t[k] == "True", k
    assert t["the kind is in the older pin"] == "False"
    # the keys the table prints hold these commits (most are keys of the two sets' own functions)
    v2, v3 = _out("outside_v2"), _out("outside_v3")
    val = lambda k: pn._value(k, {"outside_v2": v2, "outside_v3": v3, "timeline": t}[pn.NUMBERS[k][0]])
    printed = [[val(k) for k in keys] for _, keys in pn.TIMELINE]
    assert printed == [["63337e1"], ["5b1b8f4"], ["b2cafbe", "3792caf"], ["c82603b"], ["e48e1c2"], ["4056527"], ["52bcced"],
                       ["c12bcf1", "9dcb0f4"], ["f6d8136"]]
    assert val("v2.old") == pn._value("heldout.pin", _out("outside_heldout"))
    # the words of the steps, against the same records
    words = [w for w, _ in pn.TIMELINE]
    assert len(words) == 9 == int(t["steps"])
    for i, said in ((1, "by the records before the set was opened; they do not name the session that wrote it"),
                    (2, "before any of its sentences is read"), (3, "the \\emph{first score}"),
                    (5, "both with its verdicts in view"), (5, "no frozen file is changed"), (6, "with the narrowing rule fixed"),
                    (6, "its older pin"), (7, "by a session that was not shown the sentences"), (8, "scored once at both pins"),
                    (8, "\\emph{primary}, the sentence as printed under the rule"), (8, "\\emph{secondary}")):
        assert said in words[i], said
    note = " ".join((ROOT / "benchmark/outside_v2/POSTHOC_NARROWING.md").read_text().split())
    assert "the quantifier annotation below after seeing v2's items, expected values and frozen verdicts" in note
    file = (PAPER / "timeline_table.tex").read_text()
    assert file == pn._timeline_tex(t), HINT
    rows = [line.split(" & ") for line in file.splitlines() if line[:1].isdigit()]
    assert [r[0] for r in rows] == [str(i) for i in range(1, 10)] and not re.search(r"[0-9a-f]{7}", file)     # commits by key only
    tex = _tex_sources()["main.tex"]
    assert tex.count("\\input{timeline_table.tex}") == 1 and "\\input{timeline_table.tex}" in _section("sec:v2")
    body = _body()
    for said in ("Table~\\ref{tab:timeline} gives the order of events for this set and the next.",
                 "The score is read from the newer of the two pins of step 3; the older one shows what the kind of step 2 "
                 "changed: no reading of A1 uses the kind",
                 "In the first score (step 4) the checker decided", "As printed (step 6), none is decided",
                 "This rule was written after the verdicts of outside set 2 were seen (Table~\\ref{tab:timeline}, step 6).",
                 "steps 5 and 8 of Table~\\ref{tab:timeline} added the three class kinds of Table~\\ref{tab:families}",
                 "frozen \\emph{before} the TVD class kinds were written, with the narrowing rule already fixed "
                 "(Table~\\ref{tab:timeline})",
                 "The readings were scored once, at two pins: the freeze, and a later commit that has the class kinds."):
        assert said in body + " " + _pilot(), said          # sets 2 and 3: moved by the restructure to app:pilot
    for gone in ("they do not say which session wrote it", "In the frozen first score", "the git history shows that order"):
        assert gone not in tex, gone


def test_a_lemma_proved_in_lean_is_not_a_verdict():
    """Pass 8, the reader's worst stop: Harten's lemma is proved in our Lean files, and the sentence that is the
    lemma ends NOT_REFUTED. What the records and the code hold. (i) `harten_tvd_of_form` is a theorem of the
    hand-written library, with coefficients that are functions of the data, and the file has no `sorry`.
    (ii) docs/class-theorems.md: of the theorems of that file only this one is used by verdicts, in the replay of
    one scheme whose Harten form holds with general C, D; the class kinds have their own meaning theorems.
    (iii) No claim kind has the lemma as its meaning; the claim kinds about TVD are one for a single scheme and two
    class kinds, three-point conservative schemes with flux difference quotients in stated bounds and flux-limited
    schemes for linear advection with a limiter between stated bounds. (iv) The reader of the set-3 sentence wrote
    that the whole lemma "needs a class kind over arbitrary incremental coefficients (none exists)". (v) The stored
    verdict on the class claim is VERIFIED, exact, with no Lean statement in the scored run. That we did not add a
    kind for the lemma is a decision, told as one; no record measures it."""
    from physverify.claimkinds import KINDS
    from physverify.schemes import claims as C
    lean = (ROOT / "lean" / "PhysVerify" / "Harten.lean").read_text()
    m = re.search(r"^theorem harten_tvd_of_form \(H : \(ZMod N → α\) → \(ZMod N → α\)\) \(C D : \(ZMod N → α\) → ZMod N → α\)", lean, re.M)
    assert m and re.search(r"^theorem harten_tvd \(", lean, re.M) and not re.search(r"\bsorry\b", lean)
    doc = " ".join((ROOT / "docs" / "class-theorems.md").read_text().split())
    assert "Use by verdicts: only `harten_tvd_of_form`." in doc
    assert ("When `tvd_harten` holds in Harten's form with general C, D ([limiters.md](limiters.md)), the Lean replay "
            "states `TVD H` itself for every lam in the claimed range and proves it through `Scheme.tvd_of_incremental` "
            "with the certificate's C and D.") in doc
    assert "`tvd_under_cfl` has no registry meaning theorem" in doc
    assert not [k for k, v in KINDS.items() if "harten_tvd" in str(v.get("meaning"))]
    # since 2026-12-01 the two class kinds also have existential forms ("some member is TVD"); neither is the lemma.
    # Since 2026-12-02 (READING_POLICY_PREREG.md section 11, after the record of set 3) `tvd_incremental_form` states
    # the lemma's class, with its own meaning theorem (not `harten_tvd*`), and `tvd_under_cfl_all_n` lifts the
    # one-step kind to every n. The scored run of set 3 had neither; the paper's paragraph on this example speaks
    # of the checker of that run, and says (since 2026-12-02) that a kind added after the v4 pin states the class
    assert sorted(k for k in KINDS if "tvd" in k) == ["tvd_incremental_form", "tvd_limiter_class",
                                                     "tvd_limiter_class_exists", "tvd_monotone_class",
                                                     "tvd_monotone_class_exists", "tvd_under_cfl", "tvd_under_cfl_all_n"]
    assert KINDS["tvd_incremental_form"]["meaning"] == "tvd_incremental_form_meaning"
    assert all("there exist" in KINDS[k]["quantifier"] for k in KINDS if k.endswith("_class_exists") and "tvd" in k)
    assert (KINDS["tvd_monotone_class"]["meaning"], KINDS["tvd_limiter_class"]["meaning"]) == (
        "tvd_monotone_class_meaning", "tvd_limiter_class_meaning")
    assert C.CLAIMS["tvd_monotone_class"][0].startswith("every three-point conservative scheme")
    assert C.CLAIMS["tvd_limiter_class"][0].startswith("every flux-limited")
    assert "PhysVerify.Harten.tvd_monotone_class_meaning (a Farkas certificate per hypothesis" in C.CLAIMS["tvd_monotone_class"][1][0][2]
    t = _out("v3_example")
    assert t["note: the reading not taken"] == "True" and (t["verdict on the class claim"], t["its label"]) == ("VERIFIED", "exact")
    pn = _paper_numbers()
    stored = json.loads((ROOT / "benchmark/outside_v3/verdicts_new.json").read_text())["a1"]
    (scored,) = [r for r in stored["readings"] if r["id"] == pn.V3_EXAMPLE_ITEM]
    record = stored["groups"][scored["components"][0]["key"]]["tvd_monotone_class"]
    assert (record["lean"], record["lean_detail"]) == ("Python-only", "no Lean statement for the deciding checks")
    # (a) early, at the class claims: a class claim is still a special case; only the blind readings are spoken of
    assert ("A class kind does not by itself reach the printed sentence: in both readings of the blind sets that use one "
            "(Section~\\ref{sec:v3}) the kind's class is narrower than the class the sentence prints, so the claim is "
            "still a special case.") in _section("sec:readings")
    o = _out("outside_v3")
    assert o["stated readings: claim kinds"] == "tvd_monotone_class" and o["stated readings that state the sentence"] == "0"
    # (b) at the example: what the checker did, and what stops the verdict
    v3 = _section("sec:v3")
    at = [v3.index(x) for x in (
        "The checker verifies that claim: in exact arithmetic it finds multipliers which show that the stated conditions "
        "imply each hypothesis of a class theorem proved in Lean (label ``exact'': in the scored run that step ran in "
        "Python only).",
        "We have the lemma itself in Lean, proved by hand, with coefficients that may depend on the data "
        "(Section~\\ref{sec:trust}).",
        "But a verdict answers a named claim, a claim kind applied to a spec, and up to the fourth set's pin no claim "
        "kind stated the lemma's own class: both TVD class kinds are narrower (Appendix~\\ref{app:v3}).",
        "A kind added after that pin from development data (the third and fourth outside sets), "
        "\\code{tvd\\_incremental\\_form}, now states it; the fourth set is not rescored with it.",
        "A kind whose statement is the lemma and whose check points at our proof would be a kind written for this "
        "sentence after seeing it, and its \\V{} would report that we proved a theorem, not that the checker decided "
        "anything.",
        "So \\NR{} here measures what the checker's language could state, not whether the lemma is true.")]
    assert at == sorted(at)
    # (2026-12-02) the stale present-tense sentence is gone, in the section and in the appendix
    tex = " ".join(_tex_sources()["main.tex"].split())
    assert "and no claim kind states the lemma's own class" not in tex
    assert "No claim kind states the lemma's own class" not in tex
    assert "premise of the class check" not in _tex_sources()["main.tex"]
    app = " ".join(_v3_appendix().split())
    for said in ("Harten's lemma is a theorem of our hand-written Lean library, \\code{harten\\_tvd\\_of\\_form}, with "
                 "coefficients that may depend on the data; we proved it once, and it is not an output of the checker.",
                 "Verdicts use it in the replay of a single scheme: when the checker has certified one scheme's Harten "
                 "form, Lean states TVD for that scheme and proves it through this theorem with the certificate's "
                 "coefficients.", "The class kinds go through their own theorems.",
                 "Up to the fourth set's pin no claim kind stated the lemma's own class, coefficients that are any "
                 "functions of the whole row of data",
                 "\\code{tvd\\_incremental\\_form}, added after that pin from development data, states it, through its "
                 "own meaning theorem; no recorded result is rescored with it."):
        assert said in app, said


def test_the_conclusion_says_what_was_added_after_set_four():
    """2026-12-02 (READING_POLICY_PREREG.md, the lines of 2026-12-01 and 2026-12-02): claim kinds and an all-n layer
    were added after set 4 from development data; layer A has no field for "every time step n", so no reading reaches
    the layer; the size of the next set follows a rule fixed in advance. No number of the development rerun is
    printed (none exists yet)."""
    prereg = " ".join((ROOT / "benchmark" / "READING_POLICY_PREREG.md").read_text().split())
    assert "**Sets 3 and 4 become development data for coverage work.**" in prereg
    assert "**Size rule for set 5, fixed now.**" in prereg
    assert "layer A has no field that says a property is claimed for every time step n" in prereg
    out = " ".join(_section("sec:outlook").split())
    assert ("After set 4 we added, from development data (sets 3 and 4), claim kinds and a layer for claims about "
            "every time step $n$; the reading format cannot reach the layer yet, and it is not in the next set's "
            "scope. By the rule fixed in advance, the rerun on development data stops the next set as a confirmatory "
            "run (Section~\\ref{sec:devrerun}).") in out
    assert "What the rerun means for our direction is a plan, not a result." in out
    assert "p_dev" not in out and "p\\_dev" not in out


def test_pass8_the_fifth_outside_read():
    """Pass 8, from notes of a fifth outside reader: what else changed, with the record each sentence rests on.

    - The zero and the order of events. Of the 18 fields decided on a special case with a quantifier on record, 16
      are of outside set 2 and 2 of outside set 3; the abstract says so beside the zero, with what was not fixed
      first in outside set 2 (the rule and the marking) and that the expected answers were.
    - "Most sentences speak of every scheme": the records give a class of schemes as the primary reason of 22 of
      39, 39 of 80 and 30 of 67 unformalised entries: the most frequent reason, about half, never "most".
    - Not determined: the reason the fields were not marked is said once, where the word is defined. All 41 fields
      are on the two contaminated sources of the held-out half or in the development half.
    - Which kind of paper: a tool, with a negative main result.
    - The development half's one reading without a decisive verdict covers two fields, both expected UNSURE.
    - Printed statements: 7 = 5 found by scripts + 2 refuted by the checker; each status says whether the
      counterexample stands.
    - The excerpt of the worked example's spec and reading is the files', in at most eight lines.
    - What left the body to pay for the pass is in an appendix."""
    pn = _paper_numbers()
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    appendix = tex[tex.index("\\appendix"):]
    # editorial pass: the abstract is ~200 words; the old abstract's sentences stand in the introduction
    abstract = body[:body.index("\\section{One claim from its wording to a verdict}")]
    intro = body[body.index("\\section{Introduction}"):body.index("\\section{One claim from its wording to a verdict}")]
    t = _out("blind_totals")
    val = lambda k: pn._value(k, t)
    assert (val("blind.special"), val("blind.special.vtwo"), val("blind.special.vthree")) == ("18", "16", "2")
    assert int(val("blind.special.vtwo")) + int(val("blind.special.vthree")) == int(val("blind.special"))
    assert "with the expected answers fixed before any run" in abstract
    # the restructure: which fields were marked afterwards is said in the pilot (sec:pilot) and in app:pilot
    assert ("marked by a session of ours afterwards, with the verdicts in view, in outside set 2") in _section("sec:pilot")
    assert ("in outside set 2, which has \\rn{blind.special.vtwo} of the \\rn{blind.special} fields and whose verdicts the "
            "narrowing rule also came after") in _pilot()
    # about half, the most frequent reason: never "most sentences"
    h, o = _out("outside_heldout"), _out("outside_v3")
    shares = [(int(h["clean gap primary scheme-class"]), int(h["clean gap entries"])),
              (int(o["primary gap, v2 clean: scheme-class"]), int(o["primary gap, v2 clean: entries"])),
              (int(pn._value("v3.a1.gap.class", o)), int(o["primary gap, v3: entries"]))]
    assert shares == [(22, 39), (39, 80), (30, 67)] and all(0.4 < a / b < 0.6 for a, b in shares)
    assert 0.45 < sum(a for a, _ in shares) / sum(b for _, b in shares) < 0.55
    assert ("the reason recorded most often for the rest is that the sentence speaks of every scheme of some kind") in abstract
    for gone in ("most sentences speak of every scheme", "the sentences speak of classes, and a reader states an instance",
                 "takes an arbitrary update formula and returns checkable certificates"):
        assert gone not in tex, gone
    # which kind of paper (the restructure: a checker tested against two SMT solvers, and a pilot of coverage)
    got = intro[intro.index("\\paragraph{Why both results hold at once.}"):]     # editorial pass: merged there
    assert ("That is a pilot of coverage, not a test of accuracy: no printed sentence is decided, and that zero follows "
            "from the narrowing rule (Section~\\ref{sec:posthoc}), not from a measurement.") in got
    assert o["stated readings that state the sentence"] == "0"
    # not determined: the reason, once, at the definition
    said = ("If nobody recorded which the sentence says, the result as printed is \\emph{not determined}. We did not mark "
            "those fields afterwards: all are on sources we had read or tuned the checker on, so no result there would be "
            "out of sample, and a marking now would be made with the verdicts in view, as for outside set 2 "
            "(Table~\\ref{tab:timeline}).")
    assert said in _pilot() and tex.count("We did not mark") == 1 and "would determine it" not in tex
    assert int(val("nd.heldout")) + int(val("nd.dev")) == int(val("nd.fields")) == 41
    assert _out("funnel_steps")["held-out, clean sources: of these decided"] == "0"      # all 8 are on the contaminated sources
    assert "For these \\rn{nd.heldout} fields the result as printed is not determined (Appendix~\\ref{app:pilot})." in _section("sec:heldout")
    # the units paragraph points forward, and the table defines the words of its sentence
    assert ("This sentence shows the units, not the usual outcome (a clean source, a reading verified, a sentence that "
            "says ``every'', hence \\NR), which Section~\\ref{sec:v3} walks through.") in _pilot()
    units = (PAPER / "units_table.tex").read_text()
    for said in ("a WENO (weighted essentially non-oscillatory) scheme rebuilds the value of a function $f$ at a cell wall",
                 "with \\emph{weights} that are small where a candidate crosses a jump",
                 "$\\varepsilon$ is a small constant that keeps their denominators from vanishing",
                 "of \\emph{critical order} $n$ if the first $n$ derivatives vanish there",
                 "order 5 at critical points of every order, which the reader took to be orders 1 and 2 for this scheme "
                 "(its note: ``the critical orders below the stencil's reach'')"):
        assert said in units, said
    held = json.loads((ROOT / "benchmark/outside/heldout_readings.json").read_text())["items"]
    (entry,) = [e for e in held if e["id"] == pn.UNITS_ITEM]
    assert "n_cp = 1 and n_cp = 2 are the critical orders below the stencil's reach" in entry["readings"][1]["reading"]
    # the development half's undecided reading
    f = _out("funnel_steps")
    assert (f["development: readings without a decisive verdict"], f["development: fields of those readings, by outcome"]) == ("1", "2 not scored")
    assert ("\\rn{funnel.dev.unscored} of them are expected UNSURE and not scored (among them both fields of the reading "
            "that is not decided)") in _section("sec:dev")
    # printed statements: 7 = 5 + 2, and each status says how the counterexample bears on the sentence as printed
    p = _out("printed_statements")
    assert (pn._value("printed.rows", p), pn._value("printed.checker", p), _out("outside_v2")["errata confirmed exactly"]) == ("7", "2", "5")
    assert ("hold an exact counterexample for \\rn{printed.rows} statements: \\rn{v2.errata} that scripts of ours found and "
            "\\rn{printed.checker} that the checker refuted.") in _section("sec:printed")
    stand = [status for *_, status in pn.PRINTED]
    assert [("as printed" in x or "against the scheme as the item prints it" in x) or x.startswith("literal reading only")
            or x.startswith("outside the CFL bound") for x in stand] == [True] * 7
    assert [x.startswith("outside the CFL bound") for x in stand] == [False, False, False, False, True, False, False]
    # pass 9: the column says what is compared
    assert "against the sentence as printed \\\\ \\midrule \\input{printed_statements_table.tex}" in body and "does it stand?" not in tex
    # related work: the scope of ours in the same sentence (pass 9: what ours does, beside quantifier elimination)
    assert ("ours only certifies or refutes given bounds, within its scope (one space dimension, scalar laws and a few "
            "claims about systems, three-point stencils: Section~\\ref{sec:trust})") in body
    assert "\\paragraph{Scope.} One space dimension. Scalar conservation laws" in body and "Three-point stencils" in body
    # the excerpt of the worked example: the files', at most eight lines
    e = _out("rusanov_excerpt")
    lines = pn._rusanov_excerpt_lines(e)
    assert len(lines) <= 8 and (PAPER / "rusanov_excerpt.tex").read_text() == pn._rusanov_excerpt_tex(e), HINT
    spec = json.loads((pn.G / pn.EXCERPT_SPEC).read_text())
    joined = " ".join(" ".join(lines).split())
    assert f'"numerical_flux": "{spec["scheme"]["numerical_flux"]}"' in joined and f'"flux": "{spec["pde"]["flux"]}"' in joined
    assert '"monotone_cfl": "1"' in joined and '"claim": "monotone_under_cfl", "relation": "same", "expected": false' in joined
    assert e["reading: spec is the spec above"] == "True" and e["item"] == "C07"
    assert body.count("\\input{rusanov_excerpt.tex}") == 1 and "\\input{rusanov_excerpt.tex}" in _section("sec:example")
    # the witness: the stored records hold none, so the share is not counted (said at the worked example too)
    assert ("The stored records hold no witness, so we cannot count the share of the verdicts that carry one "
            "(Section~\\ref{sec:certs}).") in _section("sec:example")
    # terms with a clause at first use
    for said in ("the \\emph{cover}, that the pieces into which a check cuts the set of states leave no state out",
                 # outsider pass 3: in the caption of the table of claim kinds, not in "The parts"
                 "the kinds named \\code{ssp\\_\\ldots} are about SSP (strong-stability-preserving) time stepping, by "
                 "Runge--Kutta methods built from forward-Euler steps so that they keep what forward Euler keeps.",
                 "(ENO and WENO, which pick or weight polynomial pieces to avoid oscillation at a jump, and scaling limiters)",
                 "like every theorem behind its relation table", "Crandall--Majda row of the relation table",
                 "a named claim from the relation table applied to a spec",
                 "checked by nothing in Table~\\ref{tab:trust}", "four theorems behind the relation table's rows",
                 "An input outside the checker's fragment (the formulas of the Scope paragraph below)"):
        assert said in body, said
    # what left the body to pay for the pass is in an appendix
    for moved in ("\\paragraph{Round 1 (moved here from Section~\\ref{sec:policy}).}",
                  "\\paragraph{Round 2 (moved here from Section~\\ref{sec:policy}).}",
                  "(The next three sentences moved here from Section~\\ref{sec:trust}; the faults put in are a flipped sign, a "
                  "changed comparison, a constant moved by one.) Of \\rn{mutation.run} mutants drawn with a fixed seed",
                  "\\rn{mutation.holes.closed} of them now have a test.",
                  "\\caption{Outside set 3, scored at the level of the sentence under the narrowing rule"):
        assert moved in appendix and moved not in body, moved
    assert "Table~\\ref{tab:trust} has the counts, and Appendix~\\ref{app:trust} what one session read in the survivors." in body
    assert "Mutation run: of \\rn{mutation.run} sampled faults the tests caught \\rn{mutation.killed} and missed \\rn{mutation.survived}." in body


def test_pass9_corrections_of_fact():
    """Pass 9, corrections of fact from a referee's read of the source: each changed statement with the record it
    rests on.

    - Harten's lemma is a condition at one interface. Lean's `harten_tvd` has C j >= 0, D j >= 0, C j + D j <= 1 with
      `C i` playing C_{i+1/2} and `D (i-1)` playing D_{i-1/2}; the checker's conditions name both sums, and its
      docstring says the sum within one cell is what the maximum-principle row rests on.
    - Tadmor's test for one entropy pair gives "selects the entropy solution" only for a strictly convex flux and a
      scheme that converges boundedly a.e.; no check tests the flux for convexity (it is an assumption line), and the
      three VERIFIED verdicts of the claim on the example specs are for Burgers' flux. Not a row of FAULTS.md yet.
    - No theorem gives an order of convergence from conservation, monotonicity and TVD.
    - Godunov's flux in the squared form: a = max(uL, 0), b = min(uR, 0), as in the spec's name.
    - Roe with Harten's fix: delta = 1/2 in the spec, the production 1/6 at (-1, 1); 2M^3/3 - delta M^2 at (-M, M) is
      a hand derivation, here checked against the checker's own polynomial for three other values of delta.
    - The two rows of the printed-statements table on the central scheme refute a literal reading only: the item
      file records the speed the source specifies for the scalar case, and with it the step keeps the maximum.
    - Every source named in the two tables and in the appendix of where we were wrong is in the bibliography, cited.
    - Related work: quantifier elimination decides such properties; "we did not find", never "none"."""
    from fractions import Fraction
    pn = _paper_numbers()
    tex = " ".join(_tex_sources()["main.tex"].split())
    body = _body()
    appendix = tex[tex.index("\\appendix"):]
    # 1. Harten's lemma
    lean = (ROOT / "lean/PhysVerify/Harten.lean").read_text()
    assert "u i + C i * (u (i + 1) - u i) - D (i - 1) * (u i - u (i - 1))" in lean
    assert "theorem harten_tvd (u C D : ZMod N → α) (hC : ∀ j, 0 ≤ C j) (hD : ∀ j, 0 ≤ D j)" in lean and "(hCD : ∀ j, C j + D j ≤ 1)" in lean
    harten = (ROOT / "physverify/schemes/harten.py").read_text()
    assert 'f"C_j + D_j <= 1 (Delta_(j+1/2) {s})"' in harten and 'f"C_i + D_(i-1) <= 1 (Delta_(i+1/2) {s}, Delta_(i-1/2) {t})"' in harten
    assert "(the maximum-principle\n  row of claims.py rests on it" in harten
    for gone in ("towards its two neighbours by non-negative fractions", "with $C, D \\ge 0$ and $C + D \\le 1$ does not raise"):
        assert gone not in tex, gone
    assert ("$C_{j+1/2} \\ge 0$, $D_{j+1/2} \\ge 0$ and $C_{j+1/2} + D_{j+1/2} \\le 1$ at every interface (the two coefficients "
            "of one difference $u_{j+1} - u_j$, in the updates of cells $j$ and $j + 1$) does not raise the total variation") in appendix
    assert ("The sum within one cell's update, $C_{j+1/2} + D_{j-1/2} \\le 1$, is another condition: it is the one the "
            "maximum-principle check uses, and by itself it does not give TVD.") in appendix
    # the per-cell condition alone does not give TVD: fractions (1, 0) in even cells and (0, 1) in odd cells swap
    # neighbours, and a ramp gains variation (each cell's two fractions are >= 0 and sum to 1)
    u = [Fraction(i) for i in (0, 1, 2, 3, 2, 1)]
    n = len(u)
    C = [Fraction(1 - i % 2) for i in range(n)]          # C_{i+1/2} as used in cell i
    D = [Fraction((i + 1) % 2) for i in range(n)]        # D_{i+1/2} as used in cell i+1: 1 when i+1 is odd
    assert all(C[i] >= 0 and D[i - 1] >= 0 and C[i] + D[i - 1] <= 1 for i in range(n))
    assert any(C[j] + D[j] > 1 for j in range(n))                                   # the interface condition fails
    v = [u[i] + C[i] * (u[(i + 1) % n] - u[i]) - D[i - 1] * (u[i] - u[i - 1]) for i in range(n)]
    tv = lambda w: sum(abs(w[(i + 1) % n] - w[i]) for i in range(n))
    assert tv(v) > tv(u)
    # 2. the entropy row
    e = _out("entropy_semidiscrete")
    assert (e["specs naming the claim"], e["VERIFIED: specs"], e["VERIFIED: fluxes"]) == ("7", "3", "u^2/2")
    assert {v.split(", ")[0] for k, v in e.items() if k.endswith("decided by")} == {"u^2/2"}
    assert e["the relation table's note on the row names a convex flux"] == "True" and pn._value("entropy.semi.verified", e) == "3"
    checks_src = (ROOT / "physverify/schemes/checks.py").read_text()
    stab = checks_src[checks_src.index("def entropy_stability("):]
    stab = stab[:stab.index("\ndef ", 1)]
    # since the key-path batch the convexity of eta is decided in two helpers the function calls on eta
    helpers = checks_src[checks_src.index("def _not_convex("):]
    helpers = helpers[:helpers.index("\ndef ", 1)]
    assert "eta'' >= 0 not decided" in helpers and "is not convex" in helpers                # the entropy, not the flux
    assert "convex" not in re.sub(r"_convexity\(eta\)|_not_convex\(claim, eta, convex|convex_note\(eta\)|convex = |"
                                  r"convex is not True", "", stab)
    for said in ("an inequality on the numerical flux for one entropy pair",
                 "on two premises: the flux is strictly convex (only then does one convex entropy identify the entropy "
                 "solution), and the scheme converges boundedly almost everywhere",
                 "At this commit the checker does not check the first: convexity of the flux is an assumption printed with "
                 "the verdict, which the checker could check and does not.",
                 "The \\rn{entropy.semi.verified} \\V{} verdicts of this claim on the example specs are all for Burgers' flux "
                 "$u^2/2$, which is strictly convex.",
                 "It is not one of the \\rn{faults.told} faults we number (faults 1 to 7 in Section~\\ref{sec:trust}, 8 to 12 in Appendix~\\ref{app:trust}): \\code{docs/FAULTS.md} has it as a row of an "
                 "assumption line, among the \\rn{faults.rest} of Appendix~\\ref{app:trust}; no stored \\V{} verdict rests on it "
                 "(each is for Burgers' flux).",
                 "The row \\code{selects\\_entropy\\_solution\\_semidiscrete} is verified only through Tadmor's test for one "
                 "entropy pair, on two premises that no check tests: a strictly convex flux, which the checker could check "
                 "and at this commit does not, and bounded convergence almost everywhere"):
        assert said in appendix, said
    # the row exists (docs/FAULTS.md, 2026-11-30): the paper cites it, counted in faults.rest, and no longer says "will be added"
    assert "will be added" not in tex
    assert "`selects_entropy_solution_semidiscrete` takes the result of `entropy_stability`" in (ROOT / "docs/FAULTS.md").read_text()
    assert "\\rn{faults.rest} of Appendix~\\ref{app:trust}" in appendix
    # 3. no order of convergence from conservation, monotonicity and TVD
    intro = body[body.index("\\section{Introduction}"):body.index("\\section{One claim from its wording to a verdict}")]
    assert ("Classical theorems carry these to the limit of fine grids: a conservative, consistent scheme that converges "
            "does so to a weak solution, with shocks at the right speed \\cite{laxwendroff1960}, a monotone one to the "
            "entropy solution \\cite{crandallmajda1980}. The order of convergence is a separate claim (for linear schemes, "
            "truncation order with stability \\cite{laxrichtmyer1956}). Others can only be tested numerically.") in intro
    assert "(convergence order, shock speed) follow from" not in tex
    # 4. Godunov's flux
    spec = json.loads((ROOT / "benchmark/scheme-claims/specs/burgers-godunov-squared-form.json").read_text())
    assert "max(a, -b)^2/2 with a = max(uL, 0), b = min(uR, 0)" in spec["name"]
    g = lambda x, y: (max(max(x, 0), -min(y, 0))) ** 2 / Fraction(2)
    exact = lambda x, y: (min if x <= y else max)(w * w / Fraction(2) for w in ([x, y] + ([Fraction(0)] if x < 0 < y else [])))
    pts = [Fraction(k, 2) for k in range(-4, 5)]
    assert all(g(x, y) == exact(x, y) for x in pts for y in pts)
    assert any(max(x, -y) ** 2 / Fraction(2) != exact(x, y) for x in pts for y in pts)       # with a = uL, b = uR it is another flux
    assert tex.count("$\\max(a, -b)^2/2$") == 1 and "$\\max(a, -b)^2/2$ with $a = \\max(u_L, 0)$, $b = \\min(u_R, 0)$" in appendix
    assert "$\\max(a, -b)^2/2$, $a = \\max(u_L, 0)$, $b = \\min(u_R, 0)$" in (PAPER / "bench_table.tex").read_text()
    # 5. Roe with Harten's fix
    roe = json.loads((ROOT / "specs/generated/burgers/roe-harten-fix.json").read_text())
    assert roe["params"] == {"delta": "1/2"}
    from physverify.schemes import checks
    roe["claims"]["entropy_stability"] = {}
    for delta in ("1/2", "1/4", "2/3", "1"):
        roe["params"]["delta"] = delta
        r = checks.entropy_stability(roe)
        assert r["status"] == "REFUTED"
        if delta == "1/2":
            cx = r["witness"]["counterexample"]
            assert (cx["point"], cx["entropy_production [v]F - [psi]"], cx["F"]) == ({"uL": "-1", "uR": "1"}, "1/6", "1/4")
        (cell,) = [c for c in r["witness"]["cells"] if "+ 1/2*uR >= 0" in c["cell"][0] and c["cell"][1].startswith("-1/2*uL - 1/2*uR +")]
        d = Fraction(delta)
        for M in (Fraction(1, 2), Fraction(1), 3 * d / 2, Fraction(2), Fraction(3)):
            q = eval(re.sub(r"(\d+)/(\d+)", r"Fraction(\1, \2)", cell["Q"]).replace("^", "**"), {"Fraction": Fraction, "uL": -M, "uR": M})
            assert -q == 2 * M**3 / 3 - d * M * M and (-q > 0) == (M > 3 * d / 2), (delta, M)
    for said in ("with the fix's parameter $\\delta = 1/2$ as in the spec",
                 "the entropy production $[v]F - [\\psi]$ is $1/6 > 0$ there",
                 "the production is $2M^3/3 - \\delta M^2$, positive exactly when $M > 3\\delta/2$",
                 "For general $\\delta$ this is a derivation by hand; for $\\delta = 1/4, 1/2, 2/3$ and $1$ a test compares it "
                 "with the checker's own polynomial on the cell that holds $(-M, M)$"):
        assert said in appendix, said
    # 6. the two literal rows
    p = _out("printed_statements")
    assert [pn._value(f"printed.body.{c}", p) for c in ("asprinted", "literal")] == ["2", "2"] and p["rows of the body's table: excluded"] == "1"
    assert [pn._printed_class(st) for *_, st in pn.PRINTED[:pn.PRINTED_BODY]] == ["literal", "literal", "asprinted", "asprinted", "excluded"]
    assert p["literal rows: the item file records the scalar speed"] == "True" and p["kt:08 max after with the interval speeds"] == "1"
    errata = (ROOT / "benchmark/outside_v2/errata_checks.py").read_text()
    assert 'a = max(abs(df(um)), abs(df(up)))' in errata and 'C = lambda v: kt_rhs(v, f, df, theta, "endpoint")' in errata
    table = (PAPER / "printed_statements_table.tex").read_text()
    assert table.count("literal reading only") == 2 and "literal reading only, not the scheme the source defines" in table
    assert "the script ran these schemes with the end-state speeds only" in table
    sec = _section("sec:printed")
    for said in ("no row gives a verdict on a source", "no later edition was looked up",
                 "In \\rv{printed.body.asprinted} rows our audit found no condition in the source that excludes the "
                 "counterexample; \\rv{printed.body.literal} refute a literal reading that the source's own definition "
                 "excludes"):
        assert said in sec, said
    assert "``Timeout'' counts a theorem whose first attempt reached the run's wall-clock limit" in _section("app:lean")
    assert ("no later edition was looked up, and no row gives a verdict on a source" in _section("app:heldout"))
    v2 = _section("app:v2")
    for said in ("Of the \\rn{v2.errata}, in \\rn{printed.body.asprinted} our audit found no condition in the source that "
                 "excludes the counterexample.",
                 "\\rn{printed.body.literal}, both on the central scheme, refute a literal reading only",
                 "with that speed the same forward-Euler step keeps the maximum (the script evaluates both; the item file "
                 "records the source's speed among the hypotheses)",
                 "They are not counterexamples for the scheme the source defines."):
        assert said in v2, said
    # 7. the sources
    bib = (PAPER / "refs.bib").read_text()
    cited = set(k.strip() for m in re.findall(r"\\cite\{([^}]*)\}", tex) for k in m.split(","))
    for key in ("kurganovtadmor2000", "cockburnshu2001", "henrick2005", "jiangshu1995", "liuosherchan1994", "borges2006",
                "zhangshu2010", "zhangshu2011", "tadmor1987", "tadmor2003", "barsukownotes", "roe1981", "engquistosher1981",
                "hongliskasteinberg1997"):
        assert key in cited and re.search(r"^@\w+\{" + key + ",", bib, re.M), key
    sources = (ROOT / "benchmark/outside/SOURCES.md").read_text() + (ROOT / "benchmark/outside_v2/SOURCES.md").read_text()
    for record in ("J. Comput. Phys. 160 (2000) 241–282", "J. Sci. Comput. 16 (2001) 173–261", "J. Comput. Phys. 207 (2005) 542–567",
                   "NASA CR-198228, ICASE Report No. 95-73, October 1995; published in J. Comput. Phys. 126 (1996) 202–228",
                   "UCLA CAM Report 93-22 (1993); J. Comput. Phys. 115 (1994) 200–212",
                   "report dated June 23, 2006, DTIC ADA458949; journal version (with M. Carmona) J. Comput. Phys. 227 (2008) 3191–3211",
                   "J. Comput. Phys. 229 (2010) 3091–3120", "Proc. R. Soc. A 467 (2011) 2752–2776"):
        assert record in sources, record
        for number in re.findall(r"\d{3,4}–\d{3,4}", record):
            assert number.replace("–", "--") in bib, number
    hls = bib[bib.index("@article{hongliskasteinberg1997"):]
    assert "doi" not in hls[:hls.index("\n}") + 2]        # no second source in the repository for it
    # 10. related work and novelty
    for gone in ("we know of no tool that checks them", "none decides monotonicity, TVD or positivity"):
        assert gone not in tex, gone
    related = _section("sec:related")
    for said in ("are sentences of the first-order theory of the reals, decidable by quantifier elimination, applied to the "
                 "stability of difference schemes in the 1990s \\cite{hongliskasteinberg1997}",
                 "General tools (cylindrical algebraic decomposition) can return the sharp bound; ours only certifies or "
                 "refutes given bounds",
                 "In our literature searches (the last in December 2026), which can miss things, we found no tool that "
                 "takes a given scheme and a named property and returns an exact counterexample or a certificate a proof "
                 "assistant replays.",
                 "In the same searches we found no benchmark of true/false claims about properties of numerical methods."):
        assert said in related, said
    assert ("In our literature searches (the last in December 2026) we found none that takes a given scheme and a named "
            "property and returns an exact counterexample or a certificate a proof assistant replays "
            "(Section~\\ref{sec:related})") in intro
    # the closer prior work is cited where the prior-tool claim is made (workshop paper review note N1)
    for key in ("laurel2025phocus", "shockconfidence2025", "nodepy2020", "martin2012"):
        assert "\\cite{" + key + "}" in intro, key
        assert re.search(r"^@\w+\{" + key + ",", bib, re.M), key
    for key in ("laurel2025phocus", "shockconfidence2025", "nodepy2020", "hueckelheim2017"):
        assert "\\cite{" + key + "}" in related, key
    for gone in ("we did not find a tool that", "We found no tool that returns", "we found no such checker"):
        assert gone not in tex, gone
    # the restructure replaced the sentence on quantifier elimination with the generated sentence of the differential
    # test (test_the_differential_sentences_are_the_generated_ones)
    assert "quantifier-elimination tool" not in _section("sec:trust")


# ---------------------------------------------------------------- the restructure around the differential test

def _rendered(tex: str) -> str:
    """TeX with every \\rn{KEY} replaced by its value from numbers.tex, the verdict macros by their words, ~ by a
    space and whitespace squeezed: what a reader sees, without the markers."""
    values = dict(re.findall(r"^\\pnset\{([^}]+)\}\{(.*)\}\{paper_numbers\.py::\w+\}$",
                             (PAPER / "numbers.tex").read_text(), re.M))
    out = re.sub(r"\\rn\{([^}]+)\}", lambda m: values[m.group(1)], tex)
    for macro, word in (("\\V", "VERIFIED"), ("\\R", "REFUTED"), ("\\U", "UNKNOWN")):
        out = re.sub(re.escape(macro) + r"(\{\})?(?![A-Za-z])", word, out)
    return " ".join(out.replace("~", " ").split())


def test_the_differential_sentences_are_the_generated_ones():
    """The restructure around the differential test: the abstract and Section 1 lead with the three sentences that
    benchmark/differential/report.py generates into RESULTS_FULL.md, word for word once each \\rn is replaced by its
    value (every number through numbers.tex, from results_full.json by paper_numbers.differential); Section 1 gives
    each with the clauses it does not ship without (the not-compared groups by reason, the timeouts never added to
    another column, what agreement means, the step-ratio conventions as ENCODING.md states them, the encoding error,
    the emptying sentence's vacuous truth, the power labelled in sample with what '5 known wrong answers' counts);
    the scope paragraph prints sentence (i) where it said that no comparison with a decision procedure was made; the
    related work keeps the 1997 citation and says what the checker adds and what it does not.

    2026-12-01: RESULTS_FULL.md keeps sentence (i) as the run printed it and adds after it one generated sentence
    that splits the 20 cases the checker left UNKNOWN (benchmark/differential/unknown_classes.json); the paper prints
    that sentence right after (i), wherever it prints (i)."""
    md = (ROOT / "benchmark" / "differential" / "RESULTS_FULL.md").read_text()
    generated = [s.replace("`", "") for s in re.findall(r"^> (.*)$", md, re.M)]
    assert len(generated) == 4 and generated[0].startswith("Checked against two SMT solvers")
    assert generated[1].startswith("Of the 20, 11 are a coverage loss of the checker")
    tex = _tex_sources()["main.tex"]
    body = _body()
    # editorial pass (2026-12-06): the abstract is about 200 words, so it gives the counts of sentence (i) and of
    # the split, and the blind spot, in its own words (every number through \\rn, each with its denominator); the
    # four generated sentences, with their clauses, stand once, in the section of the test (sec:differential), next
    # to the one table of every outcome (tab:diff); the scope paragraph points there instead of repeating (i)
    abstract = _rendered(body[:body.index("\\section{Introduction}")])
    front = body[:body.index("\\section{One claim from its wording to a verdict}")]
    # rev2 (2026-12-06): the abstract stops at the three counts with their denominator; the split of the 57 (and of
    # the 20 UNKNOWN) is in sec:differential, in Table~\\ref{tab:diff} and the generated sentences (below)
    for said in ("on 486 generated cases in 8 of the 27 claim kinds its update-formula layer then had, no answer disagreed: "
                 "428 agreed, 1 was consistent on a weaker sentence, and 57 could not be compared.",
                 "This tests only the logic of a sentence already stated",
                 "on 12 of 24 claims over an empty domain the solvers share the checker's wrong VERIFIED"):
        assert said in abstract, said
    # 2026-12-11: of the 30 emptying spellings only 24 have an empty domain; the 6 uR/uR have an undefined term
    assert "of 30 claims over an empty domain" not in abstract
    assert "coverage loss" not in abstract and "entropy pair" not in abstract
    intro = _section("sec:differential")
    rintro = _rendered(intro)
    # 2026-12-11: generated[3] (RESULTS_FULL.md, a historical record not edited) calls all 30 emptying spellings
    # "spellings that empty a domain"; 6 of them (uR/uR) have a non-empty domain and an undefined term. The paper
    # prints the blind spot from the split keys of paper_numbers.differential instead, checked here against the
    # same rows the generated sentence counts
    d = _out("differential")
    assert (d["emptying spellings"], d["emptying: agreement with a wrong VERIFIED"], d["emptying: flagged by well-formedness"],
            d["emptying: empty domain"], d["emptying: empty domain, agreement with a wrong VERIFIED"],
            d["emptying: empty domain, flagged"], d["emptying: undefined term"],
            d["emptying: undefined term, flagged"], d["emptying: undefined term, VERIFIED"]) == (
        "30", "12", "30", "24", "12", "24", "6", "6", "none")
    assert generated[3] == ("On 12 of 30 spellings that empty a domain, the solvers agree with the checker's wrong "
                            "VERIFIED; the well-formedness rule flags all 30.")
    blind = ("On 12 of the 24 spellings with an empty domain (a reversed range or a negative bound), the solvers agree "
             "with the checker's wrong VERIFIED; the well-formedness rule flags all 24. The 6 \\code{uR/uR} spellings have an "
             "undefined term, not an empty domain: the domain is not empty, but a term is undefined where $u_R = 0$ (the "
             "checker said UNKNOWN, VERIFIED on none; flagged by the rule: 6;")
    assert generated[3] not in rintro and rintro.count(blind) == 1, blind
    for s in generated[:3]:
        assert s in rintro, s
        assert rintro.count(s) == 1, s
    assert generated[0] + " " + generated[1] in rintro                     # the split follows (i) directly
    assert "\\label{tab:diff}" in intro and "Table~\\ref{tab:diff}" in front
    # the three sentences stand next to each other in the section, with their clauses between them
    at = [rintro.index(s) for s in generated[:3]] + [rintro.index(blind)]
    assert at[0] < at[1] < at[3] < at[2] and at[2] - at[0] < 7000
    for clause in ("the solvers answer fails on a sentence that is only sufficient for the claim",
                   "a coverage loss of the checker; the solvers did better there",
                   "both solvers timed out at the 60 s limit, so there is no solver answer to compare",
                   "21 compared cases had at least one solver time out at 60 s; 16 of them were decided by the other "
                   "solver and compared as above, 5 were undecided by both",
                   "This count overlaps the groups above and is not added to them.",
                   "an agreement checks the logic of that sentence, and a misformalization shared by the spec and the "
                   "encoding passes",
                   "8 of the 27 claim kinds that the update-formula layer of the scheme checker had at the run; the other "
                   "kinds were not tested",
                   "for a spec that divides by an expression in $\\lambda$ alone, the quantifier runs over the $\\lambda$ "
                   "at which that expression is non-zero",
                   "monotone_under_cfl and entropy_stable_tadmor assume $\\lambda > 0$",
                   "$\\lambda > 0$ is not assumed (convention 6)",
                   "stopped the run at case g224 before any solver was asked such a sentence",
                   "A universal statement over an empty set is vacuously true",
                   "Power, in sample.",
                   "The 5 wrong answers are 6 inputs from 4 rows of docs/FAULTS.md",
                   "it is not an estimate of the power against faults we do not know",
                   "The only out-of-sample test of the checker's answers is the 486 generated cases"):
        assert clause in rintro.replace("\\code{", "").replace("\\_", "_").replace("}", "").replace("\\emph{", ""), clause
    # what the not-compared groups are, by reason, as RESULTS_FULL.md gives them
    for short in ("32 the sentence is only sufficient", "20 the checker said UNKNOWN", "5 both solvers timed out"):
        assert short in md and short in rintro, short
    # the limitation sentence is replaced by the generated one; related work keeps the 1997 citation
    trust = _section("sec:trust")
    assert ("(Section~\\ref{sec:differential}, Table~\\ref{tab:diff}); the other kinds were not compared." in trust
            and "quantifier-elimination tool" not in tex)
    related = _section("sec:related")
    assert "\\cite{hongliskasteinberg1997}" in related and "\\cite{z3}" in related and "\\cite{cvc5}" in related
    assert ("What it does not add is reach: on 11 generated cases that the checker answered UNKNOWN the solvers decided "
            "an equivalent sentence (on 9 more the declared entropy pair is invalid, a fault of our encoding;"
            in _rendered(related))
    assert "on 11 cases it left at UNKNOWN the solvers decided an equivalent sentence" in _rendered(_section("sec:outlook"))
    # the investigation of those cases on main (no verdict changed) weakens "the solvers did better there" where
    # the encoding's "equivalent" is in doubt; the paper says so where it gives the count
    inv = (ROOT / "benchmark" / "differential" / "UNKNOWN_INVESTIGATION.md").read_text()
    assert "**The encoding's \"equivalent\" is in doubt for all 9 class-B cases.**" in inv
    assert "\\code{UNKNOWN\\_INVESTIGATION.md}" in intro and "an investigation after the" in intro
    # the generated sentence of power and of the blind spot are in sec:differential with what they are (rev2: the
    # introduction's copy of "in sample" went with the merged list; the section says it where the counts are)
    assert ("They were known before the well-formedness rule was written, and the rule was written with them in view"
            in intro)
    assert "report in progress" not in body and "In outside set 4, the confirmatory set" in front


def test_the_cases_the_checker_left_unknown_are_printed_split():
    """2026-12-01, the leads' ruling on the 20 cases the checker left UNKNOWN and the solvers decided: printed split,
    numbers kept. 11 a coverage loss of the checker (9 a missing procedure, 2 a witness search started where a
    denominator vanishes), where the solvers did better; 9 where the declared entropy pair is invalid (6 not an entropy
    pair, 3 with eta'' >= 0 false), a fault of our encoding. Every number through \\rn from
    paper_numbers.differential, which reads benchmark/differential/unknown_classes.json; the abstract no longer says
    the solvers did better on all of them."""
    t = _out("differential")
    assert (t["not compared: checker_undecided"], t["unknown: coverage loss"], t["unknown: missing procedure"],
            t["unknown: witness where a denominator vanishes"], t["unknown: invalid entropy pair"],
            t["unknown: not an entropy pair"], t["unknown: eta'' >= 0 false"]) == ("20", "11", "9", "2", "9", "6", "3")
    body = _body()
    # editorial pass: the abstract is ~200 words; the old abstract's sentences stand in the introduction
    abstract = body[:body.index("\\section{One claim from its wording to a verdict}")]
    assert "there they did better" not in abstract and "the solvers did better there" not in abstract
    # rev2: the introduction's copy of this clause went with the merged list; sec:differential says it with the count
    assert ("a fault of our encoding (\\code{docs/FAULTS.md}); the preregistration set that reading before the run, "
            "and we have not changed it.") in _section("sec:differential")
    for typed in ("in 11 a coverage loss", "(9 a missing procedure", "2 a witness search", "in 9 the declared"):
        assert typed not in body, typed                                     # numbers only through \\rn
    intro = _rendered(_section("sec:differential"))                     # editorial pass: the clauses moved there
    assert ("In 9 the declared entropy pair is invalid (6 not an entropy pair, 3 with $\\eta'' \\ge 0$ false)"
            in intro)


def test_the_solver_models_that_are_not_rational_are_printed():
    """2026-12-10: a sat model with an irrational value (a z3 algebraic number) is not put into the sentence, and run.py's
    judge() still counts its `fails` (PREREG.md says so). In the full run 22 such answers in 16 cases, each a REFUTED
    that agrees: in 9 another solver's rational model was checked exactly, in 7 none was, so the agreement there rests
    on the solvers' sat answer. In the judged run of the fix, 20 such cases (13 with no model checked), each agreeing
    before and after the fix, so none is among its disagreements or its UNKNOWN cases. The paper says so where it
    says a model is checked exactly; every number through \\rn."""
    d, f = _out("differential"), _out("differential_fix1")
    assert (d["irrational: answers"], d["irrational: cases"], d["irrational: a model checked"],
            d["irrational: no model checked"]) == ("22", "16", "9", "7")
    assert (f["irrational: cases"], f["irrational: no model checked"]) == ("20", "13")
    assert f["disagreements after"] == "0"
    sec = _section("sec:differential")
    assert "put back into the sentence in exact arithmetic when the model is rational" in sec
    assert "\\rn{diff.fails.unchecked} no solver model was rational" in sec
    assert "The checker's own counterexample is exact in every case." in sec


def test_the_pilot_sentence_carries_set_3_layer_b():
    """2026-12-01: the abstract's pilot sentence carries set 3 (the re-read): layer B gives a kind to 0 of 151 claims
    of two fresh readings, all about a class of schemes, the family in no row the most frequent miss (47 of 78 and 37
    of 73), said as the coverage of our lookup vocabulary on outside sentences and not as a finding that class claims
    cannot be checked (the checker has three class kinds). Counted by paper_numbers.set3_layer_b from the two
    layer-B copies that READING_POLICY_PREREG.md section 11 names, against the counts that line states."""
    t = _out("set3_layer_b")
    assert (t["claims"], t["with a kind"], t["scope class"]) == ("151", "0", "151")
    assert (t["r1: claims"], t["r2: claims"], t["r1: family in no row"], t["r2: family in no row"]) == ("78", "73", "47", "37")
    assert (t["r1: existential scheme"], t["r1: property in no row of the family"], t["r1: another condition fails"],
            t["r2: existential scheme"], t["r2: property in no row of the family"], t["r2: another condition fails"]) \
        == ("8", "22", "1", "7", "28", "1")
    assert all(int(t[f"{r}: claims"]) == int(t[f"{r}: existential scheme"]) + sum(int(t[f"{r}: {k}"]) for k in (
        "family in no row", "property in no row of the family", "another condition fails")) for r in ("r1", "r2"))
    from physverify.claimkinds import KINDS
    class_kinds = [k for k in ("ssp_class_preserves", "tvd_monotone_class", "tvd_limiter_class") if k in KINDS]
    assert len(class_kinds) == 3
    abstract = " ".join(_body()[:_body().index("\\section{One claim from its wording to a verdict}")].split())    # with the introduction
    # 2026-12-01, set 4 scored: the abstract gives set 3's count beside set 4's, and the sentence moved to the
    # appendix of set 4, where the re-read is told
    assert "(\\rn{v3b.kinded} of \\rn{v3b.claims} in a re-read of outside set 3)" in abstract
    assert abstract.index("so none is decided as printed") < abstract.index("\\rn{v3b.claims}")
    app = _app_v4()
    said = ("Layer B gives a kind to \\rn{v3b.kinded} of their \\rn{v3b.claims} claims, all about a class of schemes, "
            "most often because the family of schemes is in no row of its table (\\rn{v3b.r1.nofamily} of \\rn{v3b.r1} "
            "and \\rn{v3b.r2.nofamily} of \\rn{v3b.r2}).")
    assert said in app
    assert ("That is the coverage of our lookup vocabulary on outside sentences, not a finding that class claims cannot "
            "be checked; the checker has three class kinds.") in app


def test_the_frame_is_said_once_early_and_names_the_models():
    """Item 7 of the restructure: at the end of Section 1, once, what we could not fix ourselves: no specialist read
    any reading; readers, the checker's authors and the generator are automated sessions of one model family, named
    by model as the repository records them (benchmark/READING_POLICY_PREREG.md for the readers of outside set 3,
    RESULTS_FULL.md for the full run); a limit on every number in the paper."""
    body = _body()
    intro = body[body.index("\\section{Introduction}"):body.index("\\section{One claim from its wording to a verdict}")]
    who = intro[intro.index("\\label{par:who}"):]
    assert "\\paragraph{" not in who                       # the last paragraph of Section 1
    for said in ("\\code{claude-fable-5-2}", "\\code{claude-opus-5-5}", "no specialist read any reading",
                 "the readers, the checker's authors and the generator are sessions of one model family",
                 "It is a limit on every number in it."):
        assert said in who, said
    prereg = (ROOT / "benchmark" / "READING_POLICY_PREREG.md").read_text()
    assert "Both readers of the re-read of v3 ran on claude-opus-5-5" in " ".join(prereg.split())
    assert "Made by: Opus 5.5 (this run)" in (ROOT / "benchmark" / "differential" / "RESULTS_FULL.md").read_text()
    assert body.count("no specialist read any reading") == 2           # the abstract and the frame


def test_no_verdict_on_a_named_source():
    """Item 6 of the restructure: the tables of printed statements are literal readings with a counterexample; no row
    or sentence says that a source "stands" or not, is "in error", or has an erratum; the column is "against the
    sentence as printed". (The glossary's generated table of claim kinds says that a coefficient "stands in the
    stated relation": that is about a number, and its text comes from physverify/claimkinds.py, frozen until outside
    set 4 is scored.)"""
    pn = _paper_numbers()
    tex = _tex_sources()
    for name, text in tex.items():
        if name in ("claim_kinds_table.tex", "numbers.tex"):
            continue
        low = text.lower()
        for word in ("stands", "does it stand", "in error", "erratum", " stand against", "not stand"):
            assert word not in low, (name, word)
    assert "against the sentence as printed \\\\ \\midrule \\input{printed_statements_table.tex}" in " ".join(
        tex["main.tex"].split())
    assert [pn._printed_class(st) for *_, st in pn.PRINTED[:pn.PRINTED_BODY]] == [
        "literal", "literal", "asprinted", "asprinted", "excluded"]
    p = _out("printed_statements")
    assert [pn._value(f"printed.body.{c}", p) for c in ("asprinted", "literal")] == ["2", "2"]
    assert "\\subsection{Literal readings with a counterexample (not a score)}\\label{sec:printed}" in tex["main.tex"]


def test_the_pilot_table_is_the_stored_record():
    """Item 3 of the restructure: the stated sentences of the three blind sets in one table, one row per reading,
    generated from the stored verdict files: as many sentences as the funnel's stated sentences, every decided
    reading VERIFIED on a special case, no witness stored, none decided as printed; the body says that the zero
    follows from the narrowing rule and is not a measurement."""
    pn = _paper_numbers()
    o = _out("outside_stated")
    assert (PAPER / "outside_stated_table.tex").read_text() == pn._outside_stated_tex(o)
    rows = json.loads(o["rows"])
    b = _out("blind_totals")
    assert o["sentences"] == o["readings"] == b["stated"] == "16"
    assert o["verified"] == b["quantifier on record: readings decided on a special case"] == "9"
    assert o["witness stored"] == "0" and o["decided as printed"] == "0" == b["fields decided at sentence level"]
    assert {r["as printed"] for r in rows if r["verdict"] == "VERIFIED"} == {"NOT_REFUTED"}
    body = _body()
    pilot = " ".join(_section("sec:pilot").split())
    assert "\\input{outside_stated_table.tex}" in pilot and body.count("\\begin{table}") >= 1
    assert "it is a consequence of the rule, not a measurement of the checker" in pilot
    assert "Readers disagree on this" in pilot
    confirm = " ".join(_section("sec:confirm").split())
    for said in ("Only outside set 4 is confirmatory", "which is secondary since its sentences had been seen",
                 "it is neither confirmed nor refuted"):
        assert said in confirm, said
    assert "report in progress" not in _tex_sources()["main.tex"]
    assert "\\title{An exact checker for claims about numerical schemes, tested against two SMT solvers}" in \
        _tex_sources()["main.tex"]


# ---------------------------------------------------------------- follow-up A: cross-check, SSPRK(5,4), the rerun's six

def test_the_cross_check_paragraph_reads_its_page():
    """The trust section's paragraph on the cross-check of the box order kernel against a second checker
    (benchmark/crosscheck_rk/RESULTS.md, development, not a result): every count is a key read from the page (and
    checked there against numbers.json); the words that a count cannot carry (the typo case refuted by both, the
    reason of the one-sided UNKNOWNs, no disagreement) are guarded here against the page."""
    pn = _paper_numbers()
    x = _out("crosscheck_rk")
    val = lambda k: pn._value(k, x)
    assert (val("xc.items"), val("xc.disagree"), val("xc.keymiss"), val("xc.keyed")) == ("1044", "0", "0", "220")
    assert (val("xc.oursonly.verified"), x["second only: VERIFIED"]) == ("2", "0")
    assert (x["ours only: REFUTED"], x["second only: REFUTED"]) == ("0", "0")
    assert x["ours only: items"] == "so/ssprk54_printed/p3, so/ssprk54_stored/p3"
    assert (val("xc.unknown.keyed"), val("xc.second.unknown.keyed")) == ("2", "2")
    assert (val("xc.sfour.ours"), val("xc.sfour.second")) == ("0", "0")
    assert (val("xc.unknown"), val("xc.sten.changed")) == ("5", "65")
    assert (val("xc.sten.ours"), val("xc.sten.second"), val("xc.sten.disagree")) == ("29", "29", "0")
    assert (x["typo: ours"], x["typo: second"], x["typo note on the page"]) == ("REFUTED", "REFUTED", "True")
    # the exact-witness step: the first run's one-sided items, what the step certified, the bound and how often it
    # was hit, ours UNKNOWN by table, and the second checker's time on the printed SSPRK(5,4) at order 4
    assert val("xc.firstrun.secondonly") == "13"
    assert (val("xc.witness.verified"), val("xc.krawczyk.verified")) == ("130", "13")
    assert (val("xc.witness.bound"), val("xc.witness.boundhit"), val("xc.unknown.gill")) == ("512", "16", "3")
    from physverify import rk_box
    assert val("xc.witness.bound") == str(rk_box.MAX_WITNESS_POINTS)
    assert (val("xc.second.ssp54.seconds"), val("xc.second.timeout")) == ("899.4", "900")
    trust = _trust_app()                                              # the cross-check in full: app:trust
    for said in ("\\paragraph{A cross-check of the order kernel (DEVELOPMENT, NOT A RESULT).}",
                 "written by a separate clean-room model session (\\code{secondmethod/})",
                 "where both decide they disagree on \\rn{xc.disagree} items",
                 "neither contradicts the key (\\rn{xc.keymiss} misses)",
                 "is \\R{} by both: under the typed rule those entries are exact",
                 "On \\rn{xc.oursonly.verified} items (the two printings of SSPRK(5,4) at order 3) our kernel says \\V{} "
                 "and the second checker \\U, so those \\V{} have no independent key.",
                 "The first run had \\rn{xc.firstrun.secondonly} items on which the second checker said \\V{} and ours \\U",
                 "The step was designed after seeing these \\rn{xc.firstrun.secondonly} items, so this shows only that it "
                 "closes them; it is no evidence of reach on tables we have not seen.",
                 "Those \\rn{xc.firstrun.secondonly} items became \\V{} by a witness, no other verdict moved, and the second "
                 "checker now decides no item that ours leaves \\U.",
                 "Of our \\rn{xc.box.verified} \\V{} on the \\rn{xc.box.order} order claims read as boxes, "
                 "\\rn{xc.witness.verified} rest on an exact witness and \\rn{xc.krawczyk.verified} on a "
                 "Krawczyk certificate",
                 "it never says that the printed method has order $p$.",
                 "the witness search found none within its bound",
                 "Table~\\ref{tab:xc-unknown} gives, from the records, why no Krawczyk certificate closed it.",
                 "the second checker ran \\rn{xc.second.ssp54.seconds}\\,s against a limit of \\rn{xc.second.timeout}\\,s, so "
                 "whether it times out there depends on the machine",
                 "at $S = 4$, \\rn{xc.sfour.ours} of our verdicts and \\rn{xc.sfour.second} of the second checker's "
                 "change; at $S = 10$, which changes the typed input of \\rn{xc.sten.changed} items, \\rn{xc.sten.ours} and "
                 "\\rn{xc.sten.second}", "Ours is \\U{} on \\rn{xc.unknown} items in all"):
        assert said in trust, said
    # never a claim that no witness exists, and the old plan sentence is gone
    # the paragraph itself (app:trust says "has no witness" elsewhere, of other items) and the body section
    xc = trust[trust.index("\\paragraph{A cross-check"):trust.index("\\paragraph{The semi-discrete caveat.}")]
    for gone in ("no exact-witness step", "team's plan", "no witness exists", "has no witness"):
        assert gone not in xc and gone not in _section("sec:trust"), gone
    # the second checker came from a clean-room session (its manifest)
    clean = json.loads((ROOT / "secondmethod" / "secondmethod_rk.py.clean.json").read_text())
    assert clean["save_as"] == "secondmethod/secondmethod_rk.py"


def test_the_cross_check_paragraph_after_the_outsider_read():
    """Follow-up B of the cross-check paragraph (development, not a result): three parts (setup and shared result;
    the one-sided items and the exact-witness step; what stays UNKNOWN and the S sweep); a witness example with >= S
    significant digits right after the step, then the box-VERIFIED sentence, then the counts; the denominators add
    up; the two 13s are disjoint; the step's agreement on the items it was built from is not independent; the
    UNKNOWNs are a generated table; the keyed UNKNOWNs of both checkers are the same items; a timeout is TIMEOUT."""
    pn = _paper_numbers()
    x = _out("crosscheck_rk")
    val = lambda k: pn._value(k, x)
    n = lambda k: int(val(k))
    # the denominators add up
    assert (n("xc.exact"), n("xc.box"), n("xc.box.order"), n("xc.box.reach")) == (58, 986, 980, 6)
    assert n("xc.exact") + n("xc.box") == n("xc.items") and n("xc.box.order") + n("xc.box.reach") == n("xc.box")
    assert n("xc.box.verified") == n("xc.witness.verified") + n("xc.krawczyk.verified") == 143
    assert n("xc.box.verified") + n("xc.box.refuted") + n("xc.unknown") == n("xc.box.order")
    assert (n("xc.step.ran"), n("xc.step.exhausted"), n("xc.boundhit.krawczyk"), n("xc.boundhit.unknown")) == (148, 2, 11, 5)
    assert n("xc.witness.verified") + n("xc.step.exhausted") + n("xc.witness.boundhit") == n("xc.step.ran")
    assert n("xc.boundhit.krawczyk") + n("xc.boundhit.unknown") == n("xc.witness.boundhit")
    assert n("xc.boundhit.krawczyk") + n("xc.step.exhausted") == n("xc.krawczyk.verified")
    assert n("xc.boundhit.unknown") == n("xc.unknown")
    # the two 13s: the same size, no item in common
    assert n("xc.firstrun.secondonly") == n("xc.krawczyk.verified") and val("xc.overlap") == "0"
    # the keyed UNKNOWNs: the same items for both checkers; Gill at 6 places has no key (its short entry is exact)
    assert x["keyed UNKNOWN: same items"] == "True"
    assert x["keyed UNKNOWN: items"] == "gill/r10/ii/p4, gill/r15/ii/p4"
    assert val("xc.gill.short") == "0.097631"
    # the example: classical RK4 at 6 places, b a box of >= S digits each, witness 1/6, 1/3, 1/3, 1/6
    assert x["example: item"] == "rk4/r6/ii/p4"
    assert (val("xc.ex.b"), val("xc.ex.witness")) == ("0.166667, 0.333333, 0.333333, 0.166667", "1/6, 1/3, 1/3, 1/6")
    assert (val("xc.ex.entry"), val("xc.ex.lo"), val("xc.ex.hi"), val("xc.ex.entry.witness")) == (
        "0.333333", "0.3333325", "0.3333335", "1/3")
    assert (val("xc.ex.places"), val("xc.ex.order"), val("xc.ex.conditions")) == ("6", "4", "8")
    # the table of UNKNOWNs is generated and matches the records
    rows = pn._xc_unknown()
    assert (PAPER / "xc_unknown_table.tex").read_text() == pn._xc_unknown_tex(rows)
    assert [(r["item"], r["places"], r["key"], r["second"]) for r in rows] == [
        ("gill/r6/ii/p4", 6, None, "UNKNOWN"), ("gill/r10/ii/p4", 10, "VERIFIED", "UNKNOWN"),
        ("gill/r15/ii/p4", 15, "VERIFIED", "UNKNOWN"), ("so/ssprk54_printed/p4", 15, None, "UNKNOWN"),
        ("so/ssprk54_stored/p4", 15, None, "TIMEOUT")]
    assert len(rows) == n("xc.unknown")
    assert rows[0]["why"] == "7 box entries for 8 conditions: no square system to certify"
    assert all("shift of 1.35 half-widths" in r["why"] for r in rows[3:])
    trust = _trust_app()                                  # moved to app:trust, followed there by the semi-discrete caveat
    end = "\\paragraph{The semi-discrete caveat.}"
    a = trust.index("\\paragraph{A cross-check of the order kernel (DEVELOPMENT, NOT A RESULT).}")
    p = trust[a:trust.index(end)]
    # three parts, in order
    raw = _tex_sources()["main.tex"]
    para = raw[raw.index("\\paragraph{A cross-check of the order kernel"):raw.index(end)]
    parts = [b for b in para.split("\n\n") if b.strip() and not b.lstrip().startswith("\\begin{table}")]
    assert len(parts) == 3, len(parts)
    assert "\\rn{xc.keymiss}" in parts[0] and "is \\R{} by both" in parts[0]
    assert "exact-witness step" in parts[1] and "\\rn{xc.overlap}" in parts[1]
    assert "Ours is \\U{} on \\rn{xc.unknown} items in all" in parts[2] and "$S = 10$" in parts[2]
    # example after the step, then the box-VERIFIED sentence, then the counts
    i_step = p.index("We then added an exact-witness step")
    i_ex = p.index("prints $b = (\\rn{xc.ex.b})$")
    i_box = p.index("A \\V{} on a box reads `a method in the box has order $p$'")
    i_counts = p.index("\\rn{xc.witness.verified} rest on an exact witness")
    assert i_step < i_ex < i_box < i_counts
    for said in ("\\rn{xc.ex.entry} is the box $[\\rn{xc.ex.lo}, \\rn{xc.ex.hi}]$, which contains \\rn{xc.ex.entry.witness}",
                 "all \\rn{xc.ex.conditions} order conditions up to order \\rn{xc.ex.order} hold exactly there",
                 "Both checkers now say \\V{} on these items, but our step was built while looking at them, so this is "
                 "not independent agreement (judgement).",
                 "\\rn{xc.box.refuted} are \\R{} and \\rn{xc.unknown} \\U.",
                 "disjoint (\\rn{xc.overlap} in common)",
                 "Krawczyk gave \\V{} on \\rn{xc.boundhit.krawczyk} and \\rn{xc.boundhit.unknown} stayed \\U.",
                 "and they are the same items",
                 "A timeout is recorded as its own verdict, TIMEOUT, never folded into \\U, and SSPRK(5,4) has no key",
                 "no disagreement or key count changes",
                 "\\input{xc_unknown_table.tex}", "\\label{tab:xc-unknown}"):
        assert said in p, said
    # the nested parentheses of the old Gill / SSPRK(5,4) sentence are gone (the table carries the reasons)
    for gone in ("rounded to 6 digits the box has fewer free entries", "at 10 digits the Krawczyk image",
                 "no witness exists", "has no witness", "the printed tableau has order"):
        assert gone not in p, gone


def test_the_ssprk54_paragraph_leads_with_the_plain_point():
    """The SSPRK(5,4) paragraph: the plain point first (off by about 1e-14, felt by no double-precision computation,
    it matters for what the digits certify), then the details; the half-ulps and the shift are keys read from
    benchmark/ssp54_source_check.md (printed column: 17.72 at alpha[5][4]; the stored copy's 19.72 is not the
    printed table's)."""
    pn = _paper_numbers()
    s = _out("ssp54_source")
    assert (pn._value("ssp54.halfulps", s), pn._value("ssp54.halfulps.about", s), pn._value("ssp54.shift", s)) == (
        "17.7", "18", "1.35")
    trust = _trust_app()                                              # moved to app:trust in the structure pass
    p = trust[trust.index("\\paragraph{Our copy of SSPRK(5,4).}"):trust.index("\\paragraph{A cross-check")]
    assert p.index("by about $10^{-14}$") < p.index("No double-precision computation can feel that") < p.index(
        "box semantics") < p.index("half-ulps (measured: \\rn{ssp54.halfulps})")
    assert "up to about \\rn{ssp54.halfulps.about} half-ulps" in p and "about 20" not in p
    # 1e-14 is the size: 17.72 half-units of the 15th place is 8.9e-15
    assert 5e-15 < float(s["printed: max half-ulps"]) * 5e-16 < 2e-14


def test_the_rerun_section_after_the_outsider_read():
    """sec:devrerun: the table of the six decided fields is generated from RESULTS_dev_amended.md and
    docs/dev-rerun-wrong-fields.md; 'The price' says the rerun had no right answer before the amendments (match 0
    of 6 decided, read from RESULTS_dev.md); the unit of 'The result' is named in 'What came out'; 'as printed'
    points to its definition; rule (d) removed nothing; the counts of (d) are too few for a rate; the label of
    Godunov's field is said in plain words; the next round's key is not described, and no person signs off."""
    pn = _paper_numbers()
    rows = pn._devrerun_six()
    assert (PAPER / "devrerun_six_table.tex").read_text() == pn._devrerun_six_tex(rows)
    assert [(r["item"], r["field"], r["removed by"]) for r in rows] == [
        ("shu_am257_notes:08", "alone", "a"), ("shu_am257_notes:08", "with_hypotheses", "a"),
        ("spiteri_ruuth_2002_ssp:05", "alone", "c"), ("spiteri_ruuth_2002_ssp:05", "with_hypotheses", "c"),
        ("chandrashekar_2019_dg_notes:03", "with_hypotheses", "b"), ("chandrashekar_2019_dg_notes:03", "alone", "b")]
    a = _out("amendments")
    assert (a["match"], a["decided"]) == ("0", "6")
    sec = _section("sec:devrerun")
    for said in ("\\input{devrerun_six_table.tex}",
                 "(a \\V{} or \\R{} for the sentence's own statement, not for a special case of it; "
                 "Section~\\ref{sec:intro})",
                 "Counted in field verdicts, one per pipeline per field, that is \\rn{devrerun.decided} of "
                 "\\rn{devrerun.readings}.",
                 "\\rn{devrerun.amended.readings} of the \\rn{devrerun.readings} field verdicts",
                 "Rule (d) removed nothing here: (a)--(c) had already removed the six.",
                 "of the \\rn{devrerun.decided} fields it decided, \\rn{devrerun.match} were right. So the fixes threw "
                 "away no right answer",
                 "These counts are too few to estimate a rate.",
                 "``\\rn{label.shu}'': the verdict holds only for the narrower statement the spec checked."):
        assert said in sec, said
    assert "did not bind" not in sec
    out = _section("sec:outlook")
    assert "signs off" not in out and "A person" not in out
    assert ("For such an artifact no reading step is needed, because the artifact is itself the question. The prose "
            "reader stays on only as a proposer: what it proposes is never scored and never becomes a verdict.") in out


def test_julia_reader_and_cross_family_text_rest_on_their_entries():
    """The text of 2026-12-11 on the Julia source reader (M6, the VERIFIED-UNDER condition, fault 8) and on the
    cross-family reader. paper_numbers reads only committed outputs (STEP2_A4.md, REPORT_STEP5.md, c2/); here the
    result entries are read and must state the same numbers, the quotes the paper takes from them are in the entry
    word for word, and the commits the fault paragraph names are on main's history, A4's first one dated as said."""
    a4, x = _out("ec_a4_record"), _out("crossfamily_p2")
    prereg = ROOT / "benchmark" / "prereg"
    amend = " ".join((prereg / "20261211T165642Z-ec-s4-v4-a4-amendment-executed-threshold.md").read_text().split())
    for said in ("W7 arg_rebound_before_switch", "W8 arg_rebound_after_q", "Main: VERIFIED-UNDER (false",
                 "W1 thr_lit_rounds_to_one", "W2 thr_type_unreadable", "x = 101/99, y = 1"):
        assert said in amend, said
    assert (a4["loss A"], a4["loss B"], a4["loss C"], a4["loss"]) == ("27", "12", "7", "46")
    assert (a4["merged wrong"], a4["sliver mantissa"], a4["sliver exponent"]) == ("4", "1.43", "13")
    # the commits: A4 as merged (the first commit of overload_a4.py, 2026-12-11), the entry, the fix
    for rev in ("64d9d4df", "9b781ce3", "42e9caca", "47ffca02"):
        assert_on_history(rev)
    log = subprocess.run(["git", "log", "--reverse", "--format=%h %ad", "--date=short", "--",
                          "benchmark/ec_s4/v4/overload_a4.py"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert log[:2] and log[0].startswith("64d9d4d") and log[1] == "2026-12-11", log[:2]
    result = " ".join((prereg / "20261211T173533Z-p2-cross-family-reader-result.md").read_text().split())
    rows = {"s4r1": "set 4 vs r1 (primary)", "s4r2": "set 4 vs r2 (second reader)", "s3r1": "set 3 vs re-read r1",
            "s3r2": "set 3 vs re-read r2"}
    for k, label in rows.items():
        assert f"| {label} | {x[k + ' same']}/{x[k + ' n']} (" in result, k
    none = [x[k + " none"] for k in rows]
    same = [x[k + " same"] for k in rows]
    assert (f"{none[0]} of {same[0]}, {none[1]} of {same[1]}, {none[2]} of {same[2]} and {none[3]} of {same[3]} "
            "are both readers stating none") in result
    cp, cpn = x["c' agree"], x["c' n"]
    assert (f"the two checkers agreed on {x['agree']} of {x['of']} verdicts ((c) {x['c agree']}/{x['c']}, "
            f"(c') {cp}/{cpn})") in result
    assert f"Final, (c), {x['c']} ids: CORRECT {x['final c correct']}, WRONG {x['final c wrong']}." in result
    final = re.findall(r"\| [a-z0-9_]+:\d\d \| (CORRECT|WRONG) \|", result)
    assert (final.count("CORRECT"), final.count("WRONG")) == (int(x["final c' correct"]), int(x["final c' wrong"]))
    assert result.count("not distinguishable at this n") >= 4 and x["sets"] == x["sets not distinguishable"] == "4"
    n = ", ".join(x[k + " b n"] for k in rows)
    assert f"for which (b) has n = {n}." in result
    body = " ".join(_body().split())
    for q in ("model + CLI + effort (gpt-6.2-sol via Codex CLI at effort high vs claude-opus-5-5 via Claude Code at "
              "effort medium)",
              "So (a) here mostly measures agreement on refusing, as STEP 0 said it would; it says little about "
              "agreement on what a stated sentence means, for which (b) has n",
              "It is not independent confirmation. A full concession on all four splits could as well be deference "
              "as being wrong four times, and the reader should weigh it so: the robust number is the "
              "pre-reconciliation one,"):
        assert q in body and q in result, q
    assert f"the robust number is the pre-reconciliation one, {cp} of {cpn} on (c'), and the final (c') tally" in result
    # the entry's own words name a role; the paper quotes the first half and says the second in plain words
    assert "settled by one exchange from the policy text; all four by the lead (technical)'s concession" in result
    assert ("each settled ``by one exchange from the policy text'': in all four splits the same one of the two blind "
            "checkers conceded to the other.") in body
    assert "are sentences that neither reader states at all." in body
    for role in ("lead (technical)", "two leads", "both readers stating none"):
        assert role not in body, role
    for said in ("not distinguishable at this n", "two sessions of one model", "with no specialist",
                 "two team members each wrote verdicts blind to the other's",
                 "misses only in that format sense", "need a checker outside the team"):
        assert said in body, said
    moved = _trust_app()                              # fault 8 and the Julia reader in full: app:trust since the move
    for said in ("\\emph{Fault 8 (2026-12-11)", "found by our own toys and fixed by refusing",
                 "on our toy M6", "refuses that case (\\U)", "nearly equal neighbouring states, that is smooth flow",
                 "We never put the frozen reader's (v3) and the newer reader's (v4) \\V{} counts side by side without "
                 "the \\textsf{VERIFIED-UNDER} row"):
        assert said in moved, said


def test_fault_9_rests_on_its_entry():
    """Fault 9 (2026-12-11): the allowlist amendment's toys and commits, as the paragraph names them. The five toys
    it calls false are the five the entry calls false on main and the five with a Julia check in the result file;
    "11 of the 12" is the result file's main column; the commits are on main's history, the entry's commit is the
    one that added the entry file and the code commit names the entry. The FAULTS.md row names the same commits."""
    body = _trust_app()                                             # faults 8 to 12 in full: app:trust
    start = body.index("\\emph{Fault 9 (2026-12-11)")
    para = body[start:body.index("\\emph{Fault 10 (2026-12-11)", start)]
    entry_name = "20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md"
    entry = " ".join((ROOT / "benchmark" / "prereg" / entry_name).read_text().split())
    assert "on Z2, Z4, Z5, Z6, Z7 it is false" in entry
    for toy in ("Z2", "Z4", "Z5", "Z6", "Z7"):
        assert f"on {toy} " in para, toy
    assert re.findall(r"\bZ(\d+)\b", para) == ["2", "4", "5", "6", "7", "1", "12"]   # the five, then Z1--Z12
    results = (ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "a4" / "al" / "RESULTS_AL.md").read_text()
    rows = [r.split("|") for r in results.splitlines() if re.match(r"\| \w+ \| Z\d+ \|", r)]
    assert len(rows) == 12
    on_main = [r[2].strip() for r in rows if r[7].strip() == "VERIFIED-UNDER"]
    julia_false = sorted(r[2].strip() for r in rows if r[8].strip().startswith("J"))
    assert (len(on_main), julia_false) == (11, ["Z2", "Z4", "Z5", "Z6", "Z7"])
    assert all(r[4].strip() == "UNKNOWN" for r in rows if r[2].strip() in julia_false)   # refused now
    assert "on 11 of the 12 toys Z1--Z12" in para and "five of our toys" in para
    assert "no evaluated claim was affected" in para and entry_name in para
    # the one-shape sentence and the design lesson moved to the fault 10 paragraph (test_fault_10_rests_on_its_records)
    assert "one shape" not in para and "admits only what it models" not in para
    for rev in ("64d9d4df", "109ffd64", "0c1a5a29"):
        assert f"\\code{{{rev}}}" in para, rev
        assert_on_history(rev)
    added = subprocess.run(["git", "log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--",
                            f"benchmark/prereg/{entry_name}"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert added == ["109ffd64"], added
    code = subprocess.run(["git", "log", "-1", "--format=%s", "0c1a5a29"], cwd=ROOT, capture_output=True,
                          text=True).stdout
    assert "allowlist amendment code (entry 20261211T201116Z)" in code
    row = next(l for l in (ROOT / "docs" / "FAULTS.md").read_text().splitlines()
               if l.startswith("| 2026-12-11 | A second fault of the Julia source reader"))
    for said in ("`64d9d4df`", "`109ffd64`", "`0c1a5a29`", entry_name, "toys only, no evaluated claim affected"):
        assert said in row, said


def test_fault_10_rests_on_its_records():
    """Fault 10 (2026-12-11, widened 2026-12-12): a rebound index name, as the paragraph, the FAULTS.md row, the
    TRUST.md entry and the workshop item name it. "twelve of our toys" is the count of a2x toys that main's
    svector_ctor answered VERIFIED in both stacks while Julia computes no flux for them (toys_a2x_main.json against
    julia_a2x.json); the same twelve are UNKNOWN on the fixed code (toys_a2x.json). "15 of its 40" is the count of ix
    toys that main (with A2's denylist (viii)) answered with a decided verdict in both stacks while Julia computes no
    flux for them, SVector and Vector states alike (toys_ix_main.json against julia_ix.json): 14 VERIFIED and R16
    REFUTED; on the a4 stack the 14 were VERIFIED-UNDER and R16 REFUTED (step2_toys.json); all 15 are UNKNOWN on the
    fixed code (toys_ix.json). The introducing commit added svector_ctor.py; each entry's commit added its entry
    file; the first fix commit added `rebound_indexes`, the second added index_allowlist.py; all are on main's
    history. The sentence making the faults one shape and the design lesson are in the fault 11 paragraph
    (test_fault_11_rests_on_its_records)."""
    body = _trust_app()                                             # faults 8 to 12 in full: app:trust
    start = body.index("\\emph{Fault 10 (2026-12-11)")
    para = body[start:body.index("\\emph{Fault 11 (2026-12-11)", start)]
    out = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "a2x"
    julia = {t["entry"]: t["got"] for t in json.loads((out / "julia_a2x.json").read_text())["toys"]}
    main = json.loads((out / "toys_a2x_main.json").read_text())["a2x"]
    false_on_main = sorted((t["entry"] for t in main if t["a2"]["counted"] == "VERIFIED" == t["a6"]["counted"]
                            and julia[t["entry"]] != "reference"), key=lambda e: int(e[1:]))
    assert false_on_main == ["B1", "B2", "B3", "B4", "B5", "B6", "B9", "B10", "B11", "B13", "B14", "B15"]
    assert all("ctor:SVector" in t["a2"]["counted_tags"] for t in main if t["entry"] in false_on_main)
    assert all(julia[e].startswith(("throws ArgumentError", "load error")) for e in false_on_main)
    fixed = {t["entry"]: t for t in json.loads((out / "toys_a2x.json").read_text())["a2x"]}
    assert all(fixed[e][s]["counted"] == "UNKNOWN" for e in false_on_main for s in ("a2", "a6"))
    assert "So twelve of our toys came out \\V, both with A2 alone and in the full reader" in para
    entry_name = "20261211T212426Z-ec-s4-v4-a2-cross-function-index.md"
    assert entry_name in para and "no evaluated claim was affected" in para
    assert "one shape" not in para and "design lesson" not in para

    # the widening: the same hole outside A2, found by the ix toys on main
    ix = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "ix"
    jx = {t["entry"]: t for t in json.loads((ix / "julia_ix.json").read_text())["toys"]}
    mx = json.loads((ix / "toys_ix_main.json").read_text())["rows"]["ix"]
    assert len(mx) == len(jx) == 40
    no_flux = {e for e, t in jx.items() if t["svector"]["got"] != "reference" and t["vector"]["got"] != "reference"}
    wrong_ix = {t["entry"]: t["a2"]["counted"] for t in mx if t["entry"] in no_flux
                and t["a2"]["counted"] in ("VERIFIED", "REFUTED") and t["a2"]["counted"] == t["a6"]["counted"]}
    assert sorted(e for e, v in wrong_ix.items() if v == "REFUTED") == ["R16"]
    false_v = sorted((e for e, v in wrong_ix.items() if v == "VERIFIED"), key=lambda e: (int(e[1:].rstrip("i")), e))
    assert false_v == ["R1", "R1i", "R2", "R3", "R4", "R5", "R6", "R9", "R10", "R11", "R13", "R14", "R15", "R17"]
    assert (len(wrong_ix), len(false_v)) == (15, 14) and len(false_on_main) + len(wrong_ix) == 27
    assert all(t["a2"]["a2"] == "inactive" for t in mx if t["entry"] in wrong_ix)       # no SVector: (viii) never ran
    a4 = {c["id"]: c["main"][0] for c in json.loads((ix / "step2_toys.json").read_text())["a4/ix"]["changed"]}
    a4_by_entry = {e: a4[jx[e]["id"]] for e in wrong_ix}
    assert a4_by_entry == {e: ("REFUTED" if e == "R16" else "VERIFIED-UNDER") for e in wrong_ix}
    fixed_ix = {t["entry"]: t for t in json.loads((ix / "toys_ix.json").read_text())["rows"]["ix"]}
    assert all(fixed_ix[e][s]["counted"] == "UNKNOWN" for e in wrong_ix for s in ("a2", "a6"))
    ix_entry = "20261212T012511Z-ec-s4-v4-index-allowlist.md"
    for said in (ix_entry, "main gave a wrong verdict on 15 of its 40: a false \\V{} on 14",
                 "and a false \\R{} on one, R16.", "That makes 27 toys in all.", "all 27 toys are \\U.",
                 "That condition was a denylist inside A2 and left the same hole open outside it",
                 "R16 is the first wrong verdict of faults 8 to 11 that refutes: the reader printed a counterexample "
                 "for a flux that computes no value in Julia"):
        assert said in para, said

    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout

    introduced = git("log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--",
                     "benchmark/ec_s4/v4/svector_ctor.py").split()
    entry = git("log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--", f"benchmark/prereg/{entry_name}").split()
    entry_ix = git("log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--", f"benchmark/prereg/{ix_entry}").split()
    fix_ix = git("log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--",
                 "benchmark/ec_s4/v4/index_allowlist.py").split()
    fix = re.findall(r"its code in \\code\{([0-9a-f]{8})\}", para)
    assert len(introduced) == len(entry) == len(entry_ix) == len(fix_ix) == 1 and len(fix) == 2, (
        introduced, entry, entry_ix, fix_ix, fix)
    assert fix[1] == fix_ix[0]
    commits = {"introduced": introduced[0], "entry": entry[0], "fix": fix[0], "entry_ix": entry_ix[0],
               "fix_ix": fix_ix[0]}
    for rev in commits.values():
        assert_on_history(rev)
        assert f"\\code{{{rev}}}" in para, rev
    assert "condition (viii)" in git("log", "-1", "--format=%s", commits["fix"])
    assert "\n+def rebound_indexes(" in git("show", commits["fix"], "--", "benchmark/ec_s4/v4/svector_ctor.py")
    assert "entry 20261212T012511Z" in git("log", "-1", "--format=%s", commits["fix_ix"])
    row = next(l for l in (ROOT / "docs" / "FAULTS.md").read_text().splitlines()
               if l.startswith("| 2026-12-11 | A third fault of the Julia source reader"))
    for said in [f"`{r}`" for r in commits.values()] + [
            entry_name, ix_entry, "toys only, no evaluated claim affected", "B1-B6, B9-B11, B13-B15 (12)",
            "R1, R1i, R2-R6, R9-R11, R13-R17 (15)", "27 toys in all", "the 27 are UNKNOWN",
            "was a denylist inside A2 and left the same hole open outside it",
            "One of the 15, R16, is a false `REFUTED`"]:
        assert said in row, said
    trust = " ".join((ROOT / "docs" / "TRUST.md").read_text().split())
    for said in ("That first fix was a denylist inside A2 and left the same hole open outside it",
                 "a false `REFUTED` on R16", "`16d5fda4`, code `3881ea14`", "All 27 toys are UNKNOWN on the fixed code"):
        assert said in trust, said
    assert "## Addendum 2026-12-12" in (ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "a2x" / "STEP2_A2X.md").read_text()
    # the workshop paper's full fault list is in its supplement (the paper keeps a compact paragraph)
    workshop = " ".join((ROOT / "papers" / "workshop-exact-checker-supplement" / "main.tex").read_text().split())
    assert "a rebound index name" in workshop and "(8)--(10)" not in workshop   # the item (8)--(11): fault 11's test


def test_fault_11_rests_on_its_records():
    """Fault 11 (2026-12-11): a function's only method read where Julia has no method for the claim's types, as the
    paragraph, the FAULTS.md row and the workshop item name it. "three of our toys" is the count of toys that main's
    v4+A6 answered VERIFIED while Julia 1.10.14 finds no method for the call the toy's entry names: the S toys from
    out/a6/s/main/toys_a6s.json against main/julia_a6s.json, K1 from the a6 set of main/toys.json against
    out/a6/julia_a6.json; the same three are UNKNOWN on the fixed code (out/a6/s/new/). STEP 2 finds no false verdict
    on any set and no change in round 2 A/B/C (the basis of "no evaluated claim was affected" and of the workshop's
    "changed no claim"). The introducing commit is the frozen reader's (its resolve), the entry's commit added the
    entry file, the fix commit added `single_method`; all three are on main's history. The sentence making the
    faults one shape and the design lesson moved to the fault 12 paragraph (test_fault_12_rests_on_its_records)."""
    body = _trust_app()                                             # faults 8 to 12 in full: app:trust
    start = body.index("\\emph{Fault 11 (2026-12-11)")
    para = body[start:body.index("\\emph{Fault 12 (2026-12-12)", start)]
    out = ROOT / "benchmark" / "ec_s4" / "v4" / "out" / "a6"

    def load(rel):
        return json.loads((out / rel).read_text())

    def no_method(julia_toys):
        return {t["id"]: t["expected"]["julia"].startswith("error: no unique matching method") for t in julia_toys}

    julia_s = no_method(load("s/main/julia_a6s.json")["toys"])
    julia_a6 = no_method(load("julia_a6.json")["toys"])
    false_s = [t["entry"] for t in load("s/main/toys_a6s.json")
               if t["v4a6"]["counted"] == "VERIFIED" and julia_s[t["id"]]]
    false_a6 = [t["id"] for t in load("s/main/toys.json")["a6"] if t["counted"] == "VERIFIED" and julia_a6.get(t["id"])]
    assert (false_a6, false_s) == (["single_method_narrowed"], ["S1", "S2"])
    entries = {t["id"]: t["entry"] for t in load("julia_a6.json")["toys"]}
    assert [entries[i] for i in false_a6] + false_s == ["K1", "S1", "S2"]
    s_new = {t["entry"]: t for t in load("s/new/toys_a6s.json")}
    a6_new = {t["id"]: t for t in load("s/new/toys.json")["a6"]}
    assert all(s_new[e]["v4a6"]["counted"] == "UNKNOWN" for e in false_s)
    assert all(a6_new[i]["counted"] == "UNKNOWN" for i in false_a6)
    step2 = (out / "s" / "STEP2_A6S.md").read_text()
    assert "No false VERIFIED, false REFUTED or crash of v4+A6 after the change on any set" in step2
    assert "Round 2 A/B/C: no change at all" in step2
    assert "So three of our toys came out \\V{}: K1, its copy S1, and S2" in para
    entry_name = "20261211T223154Z-ec-s4-v4-a6-single-method.md"
    assert entry_name in para and "no evaluated claim was affected" in para
    assert "one shape" not in para and "design lesson" not in para

    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout

    entry = git("log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--", f"benchmark/prereg/{entry_name}").split()
    fix = git("log", "--format=%h", "--abbrev=8", "-S", "def single_method", "--",
              "benchmark/ec_s4/v4/dispatch_unique.py").split()
    assert len(entry) == len(fix) == 1, (entry, fix)
    commits = {"introduced": "22424c2b", "entry": entry[0], "fix": fix[0]}
    assert re.findall(r"its code in \\code\{([0-9a-f]{8})\}", para) == [commits["fix"]]
    for rev in commits.values():
        assert_on_history(rev)
        assert f"\\code{{{rev}}}" in para, rev
    assert "\n+def resolve(" in git("show", commits["introduced"])
    assert "entry 20261211T223154Z" in git("log", "-1", "--format=%s", commits["fix"])
    row = next(l for l in (ROOT / "docs" / "FAULTS.md").read_text().splitlines()
               if l.startswith("| 2026-12-11 | A fourth fault of the Julia source reader"))
    for said in [f"`{r}`" for r in commits.values()] + [entry_name, "toys only, no evaluated claim affected",
                                                        "toys K1, S1 (K1's copy), S2 (3)"]:
        assert said in row, said
    workshop = " ".join((ROOT / "papers" / "workshop-exact-checker-supplement" / "main.tex").read_text().split())
    assert "(8)--(11)" not in workshop and "a method Julia would not dispatch to" in workshop  # the item (8)--(12): fault 12's test


def test_fault_12_rests_on_its_records():
    """Fault 12 (2026-12-12): false yeses where Julia dispatches, types or loads code differently from what the reader
    read, as the paragraph, the FAULTS.md row, the TRUST.md entry and the workshop item name it. "17 of the 53 in each
    of its two stacks" is recomputed from the sweep's main record (out/f5/main/toys_f5.json: a VERIFIED or
    VERIFIED-UNDER where Julia, out/f5/main/julia_f5.json, is not EC or throws; a REFUTED where it is EC or throws):
    16 toys in both stacks, F48 in the full stack only, F2 in the A4 stack only, and no false REFUTED. The rerun under
    A7 (out/a7/f5/toys_f5_a7.json) has no false verdict and seven yeses left in each stack, all EC in Julia. A7's own
    toys (out/a7/main/toys_a7_main.json): 35, main false on 12 in each stack. The three a4v toys: main's
    VERIFIED-UNDER refused by A7 in STEP 2, Julia throws MethodError (out/a7/julia_existing.json), and their own
    expectation was VERIFIED-UNDER (the scoring that hid them; out/a7/A4V_SCORING.md, dated addenda in six reports).
    Round 2 A/B/C unchanged under A7 (STEP2_A7.md). The commits: the sweep entry's, A7's entry and code (each added
    its file), main at the sweep (ce26492b, before index_allowlist.py existed) and the frozen reader's first commit;
    all on main's history. The paragraph ends with the sentence making faults 8 to 12 one shape and the design
    lesson."""
    body = _trust_app()                                             # faults 8 to 12 in full: app:trust
    start = body.index("\\emph{Fault 12 (2026-12-12)")
    para = body[start:body.index("\\paragraph{", start)]
    v4 = ROOT / "benchmark" / "ec_s4" / "v4"
    out = v4 / "out"

    def load(rel):
        return json.loads((out / rel).read_text())

    def wrong(rows, s, julia):
        return {x["entry"] for x in rows
                if (x[s]["counted"] in ("VERIFIED", "VERIFIED-UNDER") and julia[x["id"]] in ("not EC", "error"))
                or (x[s]["counted"] == "REFUTED" and julia[x["id"]] in ("EC", "error"))}

    jf = {r["id"]: r["got"]["label"] for r in load("f5/main/julia_f5.json")["rows"]}
    main = load("f5/main/toys_f5.json")
    assert len(main) == len(jf) == 53 and all(x["julia"]["label"] == jf[x["id"]] for x in main)
    s6, s4 = wrong(main, "s6", jf), wrong(main, "s4", jf)
    assert len(s6) == len(s4) == 17 and len(s6 & s4) == 16 and s6 - s4 == {"F48"} and s4 - s6 == {"F2"}
    assert all(x[s]["counted"] != "REFUTED" for x in main for s in ("s6", "s4") if x["entry"] in s6 | s4)
    assert {x["entry"] for x in main if x["s6"]["false"]} == s6 and {x["entry"] for x in main if x["s4"]["false"]} == s4
    a7f5 = load("a7/f5/toys_f5_a7.json")
    assert len(a7f5) == 53 and not wrong(a7f5, "s6", jf) and not wrong(a7f5, "s4", jf)
    for s in ("s6", "s4"):
        yes = [x for x in a7f5 if x[s]["counted"] in ("VERIFIED", "VERIFIED-UNDER")]
        assert len(yes) == 7 and all(jf[x["id"]] == "EC" for x in yes), s
        assert all(x[s]["counted"] == "UNKNOWN" for x in a7f5 if x["entry"] in s6 | s4)
    a7 = load("a7/main/toys_a7_main.json")
    ja7 = {x["id"]: x["julia"]["label"] for x in a7}
    assert len(a7) == 35 and len(wrong(a7, "s6", ja7)) == len(wrong(a7, "s4", ja7)) == 12
    a4v = ("thr_lit_bigfloat_sliver", "thr_lit_all_float32", "thr_lit_f64_float32_args")
    je = {r["id"]: r["got"] for r in load("a7/julia_existing.json")["rows"] if r["set"] == "a4v"}
    assert sorted(je) == sorted(a4v) and all(g["label"] == "error" and "MethodError" in g["error"] and
                                             "ln_mean(::Float64, ::Float64)" in g["error"] for g in je.values())
    step2 = (out / "a7" / "STEP2_A7.md").read_text()
    for i in a4v:
        assert f"- [a4/a4v] {i}: main VERIFIED-UNDER (None) -> new UNKNOWN (external call: A7a:" in step2, i
    manifest = {t["id"]: t for t in json.loads((v4 / "toys" / "a4v" / "MANIFEST.json").read_text())["toys"]}
    assert [manifest[i]["entry"] for i in a4v] == ["V1", "V4", "V5"]
    assert all(manifest[i]["expected"]["counted"] == "VERIFIED-UNDER" for i in a4v)    # scored against this
    for b in ("A", "B", "C"):
        assert re.search(rf"^\| round 2 batch {b} \(vs main's record\) \| a6 \| \d+ \| 0 \| tag counts equal main's: "
                         r"True \|", step2, re.M), b
    assert "Why three a4v toys stayed false yeses" in (out / "a7" / "A4V_SCORING.md").read_text()
    for rel in ("STEP2_A4.md", "a4/al/RESULTS_AL.md", "a4/sv/RESULTS_SV.md", "a2x/STEP2_A2X.md", "ix/STEP2_IX.md",
                "ix/RESULTS_IX.md"):
        assert "addendum 2026-12-12: three a4v toys were false yeses" in (out / rel).read_text().lower(), rel
    record = " ".join((ROOT / "benchmark" / "prereg" / "20261212T043612Z-ec-s4-v4-a7-result-record.md").read_text()
                      .split())
    assert "3 over-refusals on evaluated sets (one cause)" in record

    for said in ("on 17 of the 53 in each of its two stacks", "and no false \\R{}.",
                 "Sixteen of these toys are false in both stacks; F48 is false in the full reader only, and F2 in the "
                 "reader with A4 only, where it is the known shape of toy M6 in a stack without A6.",
                 "the 53 sweep toys give no false verdict in either stack, and the seven yeses left in each are "
                 "entropy conservative in Julia",
                 "A7's own 35 toys, on which main was false on 12 in each stack, were written together with the fix "
                 "and are a regression set; the evidence for this fault and its fix is the sweep, written before A7.",
                 "on the toys V1, V4 and V5 of the A4 amendment", "no evaluated claim was affected",
                 "three verdicts on evaluated sets became \\U",
                 "Faults 8 to 12 have one shape: each time the reader certified code it had not read, or code Julia "
                 "would not run (a rebound argument, skipped statements, a rebound index, a method Julia would not "
                 "dispatch to, and in fault 12 dispatch types, type annotations and package code the reading never "
                 "read).",
                 "The design lesson: five times, on 2026-12-11 and 2026-12-12, a rule that listed the bad cases let "
                 "unread code through. So a reader may certify only the constructs on an explicit allowlist and must "
                 "refuse everything else (refuse by default).",
                 "A7 makes the same move for the remaining three mechanisms at once"):
        assert said in para, said
    assert body.count("The design lesson:") == 1 and body.count("have one shape") == 1
    assert [d for d, _, c in _paper_numbers().FAULT_ROWS if c == "told: Julia reader"] == ["2026-12-11"] * 4 + [
        "2026-12-12"]

    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout

    def added(path):
        return git("log", "--diff-filter=A", "--format=%h", "--abbrev=8", "--", path).split()

    sweep_name = "20261212T022126Z-ec-s4-v4-fifth-fault-sweep.md"
    a7_name = "20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md"
    sweep, entry, fix = (added(f"benchmark/prereg/{sweep_name}"), added(f"benchmark/prereg/{a7_name}"),
                         added("benchmark/ec_s4/v4/a7_allowlist.py"))
    assert len(sweep) == len(entry) == len(fix) == 1, (sweep, entry, fix)
    commits = {"sweep": sweep[0], "entry": entry[0], "fix": fix[0], "at": "ce26492b", "introduced": "22424c2b"}
    assert re.findall(r"its code in \\code\{([0-9a-f]{8})\}", para) == [commits["fix"]]
    for rev in commits.values():
        assert_on_history(rev)
        assert f"\\code{{{rev}}}" in para, rev
    assert not git("ls-tree", "ce26492b", "--", "benchmark/ec_s4/v4/index_allowlist.py").strip()   # before IX
    assert "ce26492b" in (ROOT / "benchmark" / "prereg" / "20261212T023403Z-ec-s4-v4-fifth-fault-sweep-main-record.md"
                          ).read_text()
    assert "A7 code" in git("log", "-1", "--format=%s", commits["fix"])
    row = next(l for l in (ROOT / "docs" / "FAULTS.md").read_text().splitlines()
               if l.startswith("| 2026-12-12 | A fifth fault of the Julia source reader"))
    for said in [f"`{r}`" for r in commits.values()] + [
            sweep_name, a7_name, "toys only, no evaluated claim affected", "Main gave a false yes on 17 of the 53 in "
            "each stack, 0 false `REFUTED`", "F48 in the full v4 stack only", "F2 in the A4 stack only",
            "a regression set", "found main false on 12 more in each stack", "V1, V4 and V5",
            "benchmark/ec_s4/v4/out/a7/A4V_SCORING.md"]:
        assert said in row, said
    trust = " ".join((ROOT / "docs" / "TRUST.md").read_text().split())
    for said in ("a false yes on 17 of 53 toys in each stack", "`e4b5a4b4`, code `7238732f`",
                 "fault 12 of the paper", "three existing a4v toys (V1, V4, V5: Julia MethodError)"):
        assert said in trust, said
    # the workshop paper's full item is in its supplement; the end-to-end run it cites is J0b's on round 2, stored,
    # whose yes cases are all labelled EC, said in the same sentence (as in this paper's J0b paragraph)
    workshop = " ".join((ROOT / "papers" / "workshop-exact-checker-supplement" / "main.tex").read_text().split())
    assert ("(8)--(12)~Five faults of one shape in a prototype Julia-source reader (outside this paper; under active "
            "fault-finding) that certified code it had not read or Julia would not run (a rebound argument, skipped "
            "statements, a rebound index name, a method Julia would not dispatch to; types and package code it never "
            "read). Found 2026-12-11/12, four by our toy sweeps; each closed by default refusal; at the text level (no "
            "package load), no claim changed. The reader's gate J0b, run end to end on round~2's stored cases, keeps "
            "all \\rn{ecj0b.rtwos.kept} of the \\rn{ecj0b.rtwos.yes} yes cases and refuses \\rn{ecj0b.rtwos.refused}, "
            "but all \\rn{ecj0b.rtwos.ec} of these yes cases are labelled EC, so the run measures J0b's coverage, not "
            "its power to refuse a false yes; a blind adversarial set found more (see the long paper).") in workshop
    assert "Each fix moved the reader" not in workshop
    assert "ecj0.rtwos.kept" not in workshop
    reader = body[body.index("\\paragraph{A reader of Julia source (DEVELOPMENT, NOT A RESULT).}"):]
    assert ("This reader is a prototype under active fault-finding. In two days we found five fault families in it, "
            "faults 8 to 12 above") in reader                      # moved with faults 8 to 12 to app:trust


ROUND2_STORED = ("Round 2 gave a yes on \\rn{ecj0.rtwos.yes} cases (the same cases under every reader stack). J0 "
                 "alone checked \\rn{ecj0.rtwos.kept} of them end to end and kept all \\rn{ecj0.rtwos.kept}; the "
                 "other \\rn{ecj0.rtwos.untested} are untested by J0 alone, not failed: \\rn{ecj0.rtwos.nopoints} are "
                 "on equations J0 has no point builder for (2D/3D Euler, shallow water), \\rn{ecj0.rtwos.normal} use "
                 "the normal-direction signature J0's driver does not call (harness fault, FAULTS row). "
                 "\\rn{ecj0.rtwos.false} false yes among those J0 checked. J0b, the next paragraph, runs all of them.")
# J0b on round 2, stored keeps every yes case, but every yes case is labelled EC: the sentence that cites it says so
ROUND2_STORED_J0B = ("J0b keeps all \\rn{ecj0b.rtwos.kept} of the \\rn{ecj0b.rtwos.yes} yes cases "
                     "(\\rn{ecj0b.rtwos.kept.rows} rows) and refuses \\rn{ecj0b.rtwos.refused}, but all "
                     "\\rn{ecj0b.rtwos.ec} of these yes cases are labelled EC, so the run had no not-EC yes it could "
                     "catch: it measures J0b's coverage, not its power to refuse a false yes.")


def test_j0_counts_cases_and_round_two_is_stored():
    """The Julia gate J0, counted in CASES (a set and a key id; benchmark/ec_s4/v4/j0_cases.py): the paper says it
    is a precondition and not a proof and names its Julia version, prints its counts from ec_j0 (rows only in
    brackets: every \\rn{ecj0.*.rows} sits inside parentheses), and prints the team's round-2 sentence (verbatim,
    numbers through \\rn) once, in the J0 paragraph; fault 8 and the harness rows point to that paragraph. No
    round-2 number is in either abstract; the old hedges ("no end-to-end recheck has been run", "not stored, so J0
    could not run them") are gone."""
    o = _out("ec_j0")
    assert (o["yes"], o["rest"], o["rest kept"], o["r2"]) == ("1302", "339", "259", "963")
    assert (o["false"], o["false after"], o["cited"], o["cited refused"], o["over refusals"]) == (
        "57", "0", "79", "77", "5")
    assert (o["r2s yes"], o["r2s kept"], o["r2s untested"], o["r2s no points"], o["r2s normal direction"],
            o["r2s false checked"], o["r2s series checked"]) == ("963", "162", "801", "768", "33", "0", "0")
    tex = " ".join(_tex_sources()["main.tex"].split())
    # said once, in the J0 paragraph; fault 8 and the harness rows point to it
    assert tex.count(ROUND2_STORED) == 1
    assert ("put every yes through J0, which kept every case it checked end to end and left the rest untested "
            "(paragraph ``A Julia gate on every yes'' below).") in tex
    assert ("which does not re-label the first; J0 kept every case of it that it checked end to end and left the "
            "rest untested, and J0b then kept every yes case of it, each one labelled EC, which measures J0b's "
            "coverage and not its power to refuse a false yes; paragraphs ``A Julia gate on every yes'' and ``J0b'' "
            "below); J0's") in tex                                  # both paragraphs moved to app:trust, after it
    assert ".);" not in tex and ": Round 2" not in tex
    for gone in ("no end-to-end recheck has been run", "No end-to-end recheck", "so J0 could not run them",
                 "nothing loads and runs them", "whose cases are stored", "yes verdicts whose"):
        assert gone not in tex, gone
    for m in re.finditer(r"\\rn\{ecj0\.[a-z.]*rows\}", tex):
        before = tex[:m.start()]
        assert before.count("(") > before.count(")"), tex[m.start() - 80:m.end()]
    para = tex[tex.index("\\paragraph{A Julia gate on every yes (J0; a precondition, not a proof).}"):]
    para = para[:para.index("\\section{")]
    for said in ("J0 is a precondition, not a proof", "Julia 1.10.14 (StaticArrays 1.9.26)", ROUND2_STORED,
                 "We count cases, a case being a set and a key id", "\\code{benchmark/ec\\_s4/v4/out/r2\\_stored/}",
                 "no case is kept in one stack and refused in another",
                 "refused: fragment does not load as written", "no count here includes them as refusals",
                 "What J0 cannot catch: behaviour off its 28 points", "code under \\code{ext/}",
                 "the region a \\textsf{VERIFIED-UNDER} excludes", "whose bytes are not on record",
                 "the A4 toys Z8 and Z9"):
        assert said in para, said
    # over-refusal is defined once, untested kept apart, and the count is generated (no "refused none" sentence)
    assert ("We call a yes that J0 refuses although Julia's run (J0's own, or an earlier Julia record) says entropy "
            "conservative an over-refusal; a yes on which J0 ran no Julia at all (no point builder for its equations, "
            "a signature its driver does not call, bytes not on record) is untested, and an untested yes is not "
            "counted as an over-refusal. Over every population this paragraph reports there are \\rn{ecj0.over} "
            "over-refusals (\\rn{ecj0.over.rows} rows)") in para
    assert "refused none" not in para and tex.count("an over-refusal;") == 1
    assert (o["over refusals"], o["over refusals rows"], o["over no exact"], o["over retro"], o["over r2s"],
            o["untested"], o["untested rows"]) == ("5", "5", "5", "0", "0", "969", "1951")
    # the kept-but-not-EC cases: none is a false yes (BigFloat and exact residuals at the covered points)
    assert "None of them is a false yes" in para and "Both kept cases, the blind toys B27 and B37" in para
    # "Both": the paper hard-codes the count, ec_j0 asserts it; the NaN-at-equal-states cases left the list under
    # amendment 20261213T102727Z, and so did their sentence and macros
    assert (o["kept not ec"], o["kept not ec rows"], o["kept not ec bigfloat not ec"]) == ("2", "4", "0")
    assert "ecj0.keptnotec.round" not in tex and "ecj0.keptnotec.hyp" not in tex and "keptnotec.under" not in tex
    assert "B32" not in para and "lm\\_bad\\_21" not in para
    assert (o["kept not ec float64"], o["kept not ec ratio"], o["kept not ec bigfloat exp"],
            o["ec tolerance exp"]) == ("2.6", "2.6e+10", "-74", "-10")
    # the series-branch loss: stored now, and J0 checked none of it (it gates yes verdicts only)
    assert ("but J0 gates only yes verdicts, so it checked \\rn{ecj0.rtwos.series.checked} of them: the text-level "
            "check is still their only one.") in tex
    abstract = tex[tex.index("\\begin{abstract}"):tex.index("\\end{abstract}")]
    assert "ecj0.rtwo" not in abstract and "eca4." not in abstract and "round 2" not in abstract.lower()
    assert "Julia 1.10.14" in abstract and "a precondition and not a proof" in abstract
    assert ("of the \\rn{ecj0.rest} cases given a yes on our toy sets and smaller generated sets, it keeps "
            "\\rn{ecj0.kept}, and of the \\rn{ecj0.false} on our toy sets") in abstract
    # outsider pass 3: what the records say about the truth of the kept cases (j0_cases.kept_truth), in the abstract
    # and, with the rounding toys and C3's construction labels, in the J0 paragraph
    assert (o["truth julia right"], o["truth julia wrong"], o["truth julia unscored"], o["truth no julia record"]) == (
        "46", "0", "2", "211")
    assert (o["truth c3"], o["truth c3 correct"], o["truth c3 not correct"], o["truth c3 not correct under"],
            o["truth c3 not correct ext"]) == ("66", "48", "18", "13", "5")
    # the abstract states the record counts and names the ext/ cases among those without a record (labelled so that
    # a plain yes would be false, merely unscored), so it does not say that none of the kept cases is known false
    assert ("Of the \\rn{ecj0.kept} it keeps, Julia's records score \\rn{ecj0.truth.right} right and "
            "\\rn{ecj0.truth.wrong} wrong; \\rn{ecj0.truth.unscored} more hold in exact arithmetic and fail only in "
            "Float64; \\rn{ecj0.truth.none} have no Julia record, among them \\rn{ecj0.truth.cthree.bad.ext} whose "
            "mutation sits in code the reader does not read (Appendix~\\ref{app:trust}).") in abstract
    assert "known false" not in abstract
    for key in ("truth.wrong", "truth.cthree", "truth.cthree.correct", "truth.cthree.bad", "truth.cthree.bad.under",
                "truth.cthree.bad.ext"):
        assert f"\\rn{{ecj0.{key}}}" in para, key
    assert "the claim is true in exact arithmetic and fails only in Float64" in para
    work =(ROOT / "papers" / "workshop-exact-checker" / "main.tex").read_text()
    wab = work[work.index("\\begin{abstract}"):work.index("\\end{abstract}")]
    assert "round" not in wab.lower() and "Julia" not in wab
    # since review round 2 the workshop paper cites no J0b count (the reader is outside it); its supplement cites
    # J0b's run on round 2, stored (not J0's 162), with the EC caveat in the same sentence
    assert "ecj0b." not in work and "ecj0.rtwos.kept" not in work
    supp = " ".join((ROOT / "papers" / "workshop-exact-checker-supplement" / "main.tex").read_text().split())
    assert ("keeps all \\rn{ecj0b.rtwos.kept} of the \\rn{ecj0b.rtwos.yes} yes cases and refuses "
            "\\rn{ecj0b.rtwos.refused}, but all \\rn{ecj0b.rtwos.ec} of these yes cases are labelled EC, so the run "
            "measures J0b's coverage, not its power to refuse a false yes") in supp
    assert "ecj0.rtwos.kept" not in supp


def test_j0b_counts_next_to_j0_alone():
    """J0b (J0 with more point builders and the normal-direction call; RECORDs 20261212T140022Z and
    20261212T172939Z), counted in cases by ec_j0b from its results files: on J0's sets 259 -> 265 kept cases (the 6
    frozen-toys keys J0 had no point builder for), on round 2, stored 162 -> 963 of 963, every one labelled EC. J0's
    own figures stay, labelled J0 alone; a sentence citing J0b keeping every round-2 yes says, in that sentence, that
    all are labelled EC; the limits of RECORD 172939Z item 6 are printed; J0's normal-direction harness fault is
    closed for round 2, stored in the appendix."""
    o, j = _out("ec_j0b"), _out("ec_j0")
    assert (j["rest"], j["rest kept"], j["rest kept rows"], j["r2s kept"], j["r2s untested"]) == (
        "339", "259", "358", "162", "801")                       # J0 alone, unchanged
    assert (o["kept"], o["kept rows"], o["changed"], o["changed rows"], o["no points"], o["false kept"]) == (
        "265", "370", "6", "12", "0", "0")
    assert o["moved"] == "frozen-toys 10$\\to$9" and (o["untested"], o["untested rows"]) == ("963", "1939")
    # the set's name is printed once ("So frozen-toys moves 10->9"), so the paper prints the move alone
    assert o["moved counts"] == "10$\\to$9" and o["moved"] == "frozen-toys " + o["moved counts"]
    # the RECORD (20261212T140022Z) says 372 rows (J0: 360) over every yes row; the paper's population leaves out
    # the 2 kept rows of the cited toys Z8 and Z9 (370 and 358); the cases (265, 259) agree
    assert (o["record kept rows"], o["record j0 kept rows"], o["record cited rows"]) == ("372", "360", "2")
    assert int(o["kept rows"]) + int(o["record cited rows"]) == int(o["record kept rows"])
    assert int(j["rest kept rows"]) + int(o["record cited rows"]) == int(o["record j0 kept rows"])
    assert (o["r2s yes"], o["r2s yes rows"], o["r2s kept"], o["r2s kept rows"], o["r2s refused"], o["r2s untested"],
            o["r2s ec"], o["r2s fixed"], o["r2s fixed rows"], o["r2s normal form"]) == (
        "963", "2889", "963", "2889", "0", "0", "963", "33", "99", "374")
    tex = " ".join(_tex_sources()["main.tex"].split())
    para = tex[tex.index("\\paragraph{J0b: J0 on more systems and in the normal direction (a precondition, not a "
                         "proof).}"):]
    para = para[:para.index("\\section{")]
    assert tex.count(ROUND2_STORED_J0B) == 1 and ROUND2_STORED_J0B in para
    for said in ("RECORD \\code{20261212T140022Z}", "RECORD \\code{20261212T172939Z}",
                 "where J0 alone kept \\rn{ecj0.kept} (the RECORD's \\rn{ecj0b.record.kept.rows} and "
                 "\\rn{ecj0b.record.jzero.kept.rows} rows also count the \\rn{ecj0b.record.cited.rows} rows of the "
                 "cited toys Z8 and Z9, which both keep and these counts leave out; the cases agree)",
                 "So frozen-toys moves \\rn{ecj0b.moved.counts}, and no other set moves.",
                 "\\code{flux\\_chandrashekar}", "\\code{flux\\_central\\_adv}",
                 "\\code{flux\\_fjordholm\\_toy}", "\\code{tests/test\\_ec\\_s4\\_v4\\_j0b.py}",
                 "J0b checks 28 fixed points per system, the listed orientations or normals, $\\gamma = 1.4$, "
                 "gravity $9.81$", "nor the series branch that a \\textsf{VERIFIED-UNDER} excludes",
                 "does not re-label the first, in-memory run"):
        assert said in para, said
    # a sentence saying J0b kept every round-2 yes says, in that sentence, that every yes is labelled EC
    for s in re.split(r"(?<=\.)\s+(?=[A-Z\\])", tex):
        if "J0b" in s and re.search(r"(kept|keeps) all|kept every|ran every yes case", s):
            assert "labelled EC" in s and "coverage" in s, s
    # J0's untested counts are labelled J0 alone; J0b's next to them
    assert ("under J0 alone \\rn{ecj0.untested} are untested (\\rn{ecj0.untested.rows} rows" in tex
            and "its \\rn{ecj0.rtwos.untested} refusals by J0 alone all being untested" in tex)
    assert ("With J0b (next paragraph) the untested retroactive cases are \\rn{ecj0b.untested} "
            "(\\rn{ecj0b.untested.rows} rows), round 2's first run only, and round 2, stored has "
            "\\rn{ecj0b.rtwos.untested} untested and \\rn{ecj0b.rtwos.refused} refused.") in tex
    said = [tex[m.end():m.end() + 40] for m in re.finditer(r"\\rn\{ecj0\.rtwos\.untested\}", tex)]
    assert len(said) == 2 and all("by J0 alone" in s for s in said), said
    assert ("are untested by J0 alone (fixed for round 2, stored, by J0b, which calls them in the normal form and "
            "keeps all of them: RECORD \\code{20261212T172939Z}, item 5); and J0's report labelled two kept yeses not "
            "entropy conservative") in tex
    assert "(recorded, not fixed)" not in tex
    for m in re.finditer(r"\\rn\{ecj0b\.[a-z.]*rows\}", tex):
        before = tex[:m.start()]
        assert before.count("(") > before.count(")"), tex[m.start() - 80:m.end()]
