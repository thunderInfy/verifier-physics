"""Round 5 stage B driver (benchmark/claims_r5/run_r5.py), on fixtures, synthetic manifests and the DEV halfheun
dry-run adapter only. No population adapter (benchmark/adapters_r5/adapters/) is imported, probed or run here: the
probe is replaced by a function returning a synthetic harvest record, except in the DEV test, which probes the fake
repository's adapter under sb.sh and skips where bwrap or /tmp/w0708 is missing (CI)."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "claims_r5"))

import run_r5 as RR  # noqa: E402
import claims_v0 as C  # noqa: E402
import domain  # noqa: E402
from domain import classify as ORIG_CLASSIFY  # noqa: E402
import report_r5 as RP  # noqa: E402
import verdict_r5 as V  # noqa: E402
from synthetic import claim_obj  # noqa: E402

MF = RR.MF
HAVE_SB = shutil.which("bwrap") is not None and os.path.isdir("/tmp/w0708") and os.path.exists(RR.H.PY)
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
DEV_DIR = ROOT / "benchmark/adapters_r5/dev/dry_run/attempt1"
DEV = "dev/halfheun"
CLASSES = {DEV: "in-scope", RP.TRIXI: "in-scope", RP.PYGIMLI: "in-scope"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], check=True, env=ENV, capture_output=True,
                          text=True).stdout.strip()


def commit(root, msg):
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)


# ---------------------------------------------------------------- synthetic harvest records and claims

def syn(config, auto, nonauto, top=4):
    """A harvest configuration record (the dict _probe_config returns) of an ACCEPTED map whose autonomous order is
    `auto` and non-autonomous order `nonauto`, both decided exactly (order + 1 fails)."""
    def lab(q, p):
        return "VERIFIED" if q <= p else "COMPUTED-OUTSIDE-BOUND"
    return {"config": config, "verdict": "ACCEPTED", "flag": None, "table_kind": "COMPUTED",
            "A": [["0"]], "b": ["1"], "c": ["0"],
            "rk_round2": {"table_kind": "COMPUTED", "stage_times": ["CONSISTENT"],
                          "orders": {str(q): {"autonomous": lab(q, auto), "nonautonomous": lab(q, nonauto)}
                                     for q in range(1, top + 1)},
                          "nonautonomous_exact_order": nonauto, "nonautonomous_within_bound_order": nonauto},
            "layer2": {"status": "not run", "detail": "synthetic"}}


def cl(repo, **over):
    return C.parse_claim(0, claim_obj(repo=repo, **over))


def controls(o3=(3, 1), negative=None):
    """controls.json 'configs': the positive order=3 configuration and the given negative-control ones."""
    out = {RP.O3_CONFIG: {"label": "POSITIVE", "map": RR.PYGIMLI_MAP, "repo": RP.PYGIMLI,
                          "result": syn(RP.O3_CONFIG, *o3)}}
    for lab, config, auto, nonauto in negative or ():
        mid = RR.NEGATIVE_MAPS[lab][0]
        out[config] = {"label": lab, "map": mid, "repo": mid.split(":")[0], "result": syn(config, auto, nonauto)}
    return out


# ---------------------------------------------------------------- 1. pins

def test_pins_table_is_the_prereg_lines():
    """Every sha256 in the six pin lines is in PINS, SUPERSEDED (the old value, in its own line and in the
    superseding one) or is the s15 text / bundle digest, and every PINS sha256 occurs in the line it is filed under."""
    named = set()
    for tag in RR.PIN_LINES:
        named |= {(tag, h) for h in re.findall(r"\b[0-9a-f]{64}\b", RR.prereg_line(tag))}
    table = {(t, h) for t, _, h in RR.PINS} | {RR.S15_TEXT, RR.BUNDLES_COMBINED}
    table |= {(t, h) for t, _, h, _ in RR.SUPERSEDED} | {(new, h) for _, _, h, new in RR.SUPERSEDED}
    assert table == named


REPORT_REL = "benchmark/claims_r5/report_r5.py"
OLD_REPORT = "ffbeb5eee0468c669be9cfec7e8b9095204af85c6faa14a7140f7fd37b88b725"
DEVIATION_FILE = "20261208T044835Z-deviation-r5-report-compiled-stratum.md"
DRIVER_FILE = "20261208T055757Z-pin-r5-driver.md"
DRIVER_REL = "benchmark/prereg/" + DRIVER_FILE
DRIVER_SHA256 = "efef92149a341d53161807b7653eb5fc945d0d4a475b917eb3fd6149eb7556cf"


def test_check_pins_ok_on_this_tree(tmp_path):
    d = RR.check_pins(str(tmp_path / "pins.json"))
    assert d["ok"], d["mismatches"]
    assert d["driver_entry"] == DRIVER_REL
    assert json.loads((tmp_path / "pins.json").read_text())["ok"]
    rows = [r for r in d["rows"] if r["path"] == REPORT_REL]
    # the report_r5.py row wants the DEVIATION entry's sha256; the old PIN R5 ADAPTER TOOLING value is kept as a
    # superseded row, not dropped; the driver entry pins the same file again in its own row
    assert [(r["line"], r["want"], r.get("superseded_by")) for r in rows] == [
        ("DEVIATION R5 REPORT", sha(ROOT / REPORT_REL), None),
        ("PIN R5 ADAPTER TOOLING", OLD_REPORT, "DEVIATION R5 REPORT"),
        (DRIVER_FILE, sha(ROOT / REPORT_REL), None)]
    assert all(r.get("in_line", True) for r in rows)
    assert (ROOT / "benchmark/prereg" / DEVIATION_FILE).read_text().startswith(RR.PIN_LINES["DEVIATION R5 REPORT"])


def flipped_report(monkeypatch):
    """RR.sha256 sees report_r5.py with its first byte flipped (the file on disk is not touched)."""
    real = RR.sha256

    def fake(p):
        if os.path.abspath(p) == os.path.abspath(RR.REPORT_R5):
            b = bytearray(Path(p).read_bytes())
            b[0] ^= 1
            return hashlib.sha256(bytes(b)).hexdigest()
        return real(p)
    monkeypatch.setattr(RR, "sha256", fake)


def test_check_pins_report_byte_flip_is_mismatch(monkeypatch):
    flipped_report(monkeypatch)
    d = RR.check_pins()
    # one mismatch row per entry that pins report_r5.py: the DEVIATION R5 REPORT row and the driver entry's row
    assert not d["ok"] and [(r["line"], r["path"]) for r in d["mismatches"]] == [
        ("DEVIATION R5 REPORT", REPORT_REL), (DRIVER_FILE, REPORT_REL)]


def test_check_pins_without_deviation_entry_is_mismatch(tmp_path):
    """A tree whose benchmark/prereg/ lacks the DEVIATION R5 REPORT entry: the report_r5.py row (and the superseded
    row, which needs the superseding line) mismatch; so does the manifest row the entry pins."""
    for p in (ROOT / "benchmark/prereg").glob("2*.md"):
        if p.name != DEVIATION_FILE:
            shutil.copy(p, tmp_path / p.name)
    d = RR.check_pins(entries_dir=str(tmp_path))
    assert not d["ok"]
    bad = [(r["line"], r["path"]) for r in d["mismatches"]]
    assert ("DEVIATION R5 REPORT", REPORT_REL) in bad and ("PIN R5 ADAPTER TOOLING", REPORT_REL) in bad
    assert {p for _, p in bad} == {REPORT_REL, "benchmark/adapters_r5/manifest_r5.json"}


def test_probe_paths_refuse_on_report_byte_flip(tmp_path, monkeypatch):
    """run and controls refuse before any probe when report_r5.py differs from its pins."""
    pre = tmp_path / "prereg"
    pre.mkdir()
    (pre / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text())
    run = str(tmp_path / "run")
    gate_copy(run)
    flipped_report(monkeypatch)
    with pytest.raises(SystemExit, match=re.escape(REPORT_REL)):
        RR.require_driver_pin(str(pre))
    with pytest.raises(SystemExit, match="REFUSED"):
        RR.harvest_run(run, prereg_dir=str(pre), probe=no_probe)
    with pytest.raises(SystemExit, match="REFUSED"):
        RR.run_controls(run, prereg_dir=str(pre), env={}, probe=no_probe)
    assert not os.path.exists(os.path.join(run, "controls.json"))


def test_pin_mismatch_is_stop(monkeypatch):
    t, p, h = RR.PINS[0]
    monkeypatch.setattr(RR, "PINS", ((t, p, "0" * 64),) + RR.PINS[1:])
    d = RR.check_pins()
    assert not d["ok"] and [r["path"] for r in d["mismatches"]] == [p]


# ---------------------------------------------------------------- 2. the driver's own pin

def entry_text(over=None):
    pins = {p: sha(ROOT / p) for p in RR.DRIVER_FILES}
    pins.update(over or {})
    return "- 2026-12-08 PIN R5 DRIVER (synthetic): " + "; ".join(f"{p} sha256 {h}" for p, h in pins.items()) + "\n"


def test_population_is_guarded_today():
    """The driver entry is committed and every sha256 it names matches, so the guard passes on this tree and returns
    that entry (refusals on a missing entry or a wrong hash are covered on tmp prereg dirs below). Nothing is run."""
    e = RR.require_driver_pin()
    assert os.path.relpath(e["file"], ROOT) == DRIVER_REL
    assert e["entry_sha256"] == DRIVER_SHA256 == sha(ROOT / DRIVER_REL)
    assert set(RR.DRIVER_FILES) <= set(e["pins"])


def test_driver_pin_missing_entry_refused(tmp_path):
    with pytest.raises(SystemExit, match="REFUSED: no preregistration entry"):
        RR.require_driver_pin(str(tmp_path))
    with pytest.raises(SystemExit, match="REFUSED: no preregistration entry"):
        RR.harvest_run(str(tmp_path / "run"), prereg_dir=str(tmp_path))
    with pytest.raises(SystemExit, match="REFUSED: no preregistration entry"):
        RR.run_controls(str(tmp_path / "run"), prereg_dir=str(tmp_path))


@pytest.mark.parametrize("which", RR.DRIVER_FILES)
def test_driver_pin_hash_mismatch_refused(tmp_path, which):
    (tmp_path / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text({which: "f" * 64}))
    with pytest.raises(SystemExit, match="REFUSED: files differ"):
        RR.require_driver_pin(str(tmp_path))


def test_driver_pin_must_name_all_three(tmp_path):
    text = entry_text().replace(f"{RR.DRIVER_FILES[2]} sha256", "verdict sha256")
    (tmp_path / "20261208T000000Z-pin-r5-driver.md").write_text(text)
    with pytest.raises(SystemExit, match="does not pin"):
        RR.require_driver_pin(str(tmp_path))


def test_driver_pin_matching_entry_proceeds(tmp_path):
    (tmp_path / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text())
    e = RR.require_driver_pin(str(tmp_path))
    assert set(RR.DRIVER_FILES) <= set(e["pins"])
    assert RR.check_pins(prereg_dir=str(tmp_path))["ok"]


def test_driver_pin_also_checks_gate_files_it_names(tmp_path):
    gf = dict(RR.gate_files())
    some = sorted(gf)[0]
    (tmp_path / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text({some: "e" * 64}))
    with pytest.raises(SystemExit, match=re.escape(some)):
        RR.require_driver_pin(str(tmp_path))


# ---------------------------------------------------------------- 3. freeze check, gate

def synthetic_root(tmp_path, smoke_in_freeze=False):
    """A temporary git repository holding one manifest entry: the DEV halfheun adapter as attempt1 (READY), the
    manifest committed after the smoke log (or, with smoke_in_freeze, in the same commit)."""
    root = tmp_path / "repo"
    key = MF.key_of(DEV, "HalfStepHeun")
    att = root / MF.ADAPTERS_REL / key / "attempt1"
    att.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    shutil.copy(DEV_DIR / "adapter.py", att / "adapter.py")
    shutil.copy(DEV_DIR / "resolution.json", att / "resolution.json")
    a = json.loads((DEV_DIR / "attempt.json").read_text())
    a["repo"] = DEV
    (att / "attempt.json").write_text(json.dumps(a, indent=1, sort_keys=True) + "\n")
    (att / "smoke.json").write_text(json.dumps({"adapter_sha256": sha(att / "adapter.py"),
                                                "result": {"status": "pass"}}) + "\n")
    if not smoke_in_freeze:
        commit(root, "adapter and smoke log")
    MF.write_manifest(root)
    commit(root, "freeze")
    return root, key


def test_freeze_check_refuses_without_manifest(tmp_path):
    assert RR.freeze_check(tmp_path) == [f"no manifest at {MF.MANIFEST_REL}"]


def test_freeze_check_ok_and_refusal(tmp_path):
    root, _ = synthetic_root(tmp_path)
    assert RR.freeze_check(root) == []
    late, _ = synthetic_root(tmp_path / "late", smoke_in_freeze=True)
    bad = RR.freeze_check(late)
    assert any("freeze commit itself" in b for b in bad)
    with pytest.raises(SystemExit, match="manifest_r5.py check does not print ok"):
        RR.require_freeze(late)


def test_run_refuses_on_failed_freeze_check(tmp_path):
    late, _ = synthetic_root(tmp_path, smoke_in_freeze=True)
    pre = tmp_path / "prereg"
    pre.mkdir()
    (pre / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text())
    with pytest.raises(SystemExit, match="manifest_r5.py check"):
        RR.harvest_run(str(tmp_path / "run"), root=late, prereg_dir=str(pre))


def gate_copy(run, ref="harvest_gate_r4_ii", tamper=False):
    os.makedirs(run, exist_ok=True)
    doc = json.loads((ROOT / "benchmark/stepmap/out" / ref / "gate_score.json").read_text())
    if tamper:
        doc["rows"][0]["rule_decision"] = "REJECTED"
        doc["summary"]["verdict_changes"] = 1
    Path(run, "gate_score.json").write_text(json.dumps(doc))
    g = RR.gate_result(run)
    Path(run, "gate_r5.json").write_text(json.dumps({"run_r5_py_sha256": sha(RR.ME), **g}))
    return g


def test_gate_compare_on_round4_scores(tmp_path):
    for ref in RR.R4.GATE_REFS:
        assert gate_copy(str(tmp_path / ref), ref)["ok"]
    g = gate_copy(str(tmp_path / "bad"), tamper=True)
    assert not g["ok"] and g["differences"]
    with pytest.raises(SystemExit, match="STOP: 13.5 gate differences"):
        RR.require_gate(str(tmp_path / "bad"))
    with pytest.raises(SystemExit, match="run `gate RUN` first"):
        RR.require_gate(str(tmp_path / "none"))


def test_gate_files_exist_and_cover_fixtures():
    gf = dict(RR.gate_files())
    assert "benchmark/stepmap/false_accept/increment_as_state.py" in gf
    assert "benchmark/stepmap/julia/false_accept/increment_as_state.jl" in gf
    assert "benchmark/stepmap/mutants/mutants.json" in gf
    assert all(len(h) == 64 for h in gf.values())


# ---------------------------------------------------------------- 4. entries -> outcomes

def no_probe(*a, **k):
    raise AssertionError("probed")


def rec_for(status, **kw):
    e = {"key": "k", "repo": DEV, "status": status, "default_config": False, "language": "python",
         "adapter": RR.DEV_ADAPTER, "adapter_sha256": sha(ROOT / RR.DEV_ADAPTER)}
    e.update(kw)
    return e


def test_env_not_ok_is_not_run_environment(monkeypatch):
    monkeypatch.setattr(RR.H, "_probe_config", no_probe)
    rec = RR.probe_entry("/nonexistent", rec_for(MF.READY), {DEV: {"status": "FAILED", "reason": "no venv"}}, None)
    o = RR.outcome_of(rec)
    assert o["reached"] and o["result"].verdict == V.UNKNOWN
    assert o["result"].cause.startswith("NOT RUN (environment)")
    assert RR.outcome_of(rec_for(MF.NOT_RUN))["result"].cause.startswith("NOT RUN (environment)")


@pytest.mark.parametrize("status", [MF.COMPILED, MF.NOT_REACHED, MF.NOT_REACHED_EXCLUDED, MF.NO_FIXED_DT,
                                    MF.UNKNOWN_ADAPTER])
def test_no_probe_unless_ready(monkeypatch, status):
    monkeypatch.setattr(RR.H, "_probe_config", no_probe)
    rec = RR.probe_entry("/nonexistent", rec_for(status), {DEV: {"status": "OK"}}, None)
    assert "result" not in rec
    o = RR.outcome_of(rec)
    if status == MF.COMPILED:
        assert o == {"out_of_domain": "compiled", "label": "language from resolution, not docs", "cause": status}
    elif status in (MF.NOT_REACHED, MF.NOT_REACHED_EXCLUDED):
        assert o == {"reached": False, "cause": status}
    else:
        assert o["reached"] and o["result"].verdict == V.UNKNOWN and o["result"].cause.startswith("adapter")


def test_pending_status_cannot_enter():
    with pytest.raises(SystemExit):
        RR.outcome_of(rec_for(MF.PENDING_SMOKE))


def test_adapter_hash_checked_before_probe(monkeypatch):
    monkeypatch.setattr(RR.H, "_probe_config", no_probe)
    with pytest.raises(SystemExit, match="adapter hash differs"):
        RR.probe_entry("/x", rec_for(MF.READY, adapter_sha256="0" * 64), {DEV: {"status": "OK"}}, None)


def test_python_label_read_without_import():
    assert RR.python_label(ROOT / RR.DEV_ADAPTER) == "HalfStepHeun.step"


def one_repo(order=2, **over):
    return [{"repo": DEV, "writer_a": [cl(DEV, function="HalfStepHeun", scheme="half-step Heun", order=order,
                                          **over)], "writer_b": None}]


def test_default_config_flag_propagates():
    rec = {"key": "k", "repo": DEV, "status": MF.READY, "default_config": True, "config": "c",
           "result": syn("c", 2, 2)}
    o = RR.outcome_of(rec)
    assert o["default_config"] is True
    rep = RP.build(one_repo(order=3), {f"{DEV}#0": o}, classes=CLASSES)
    row = rep["repos"][0]["rows"][0]
    assert row["default_config"] and row["dc_unchecked"] and row["verdict"] == V.INCONCLUSIVE
    rec["default_config"] = False
    rep = RP.build(one_repo(order=3), {f"{DEV}#0": RR.outcome_of(rec)}, classes=CLASSES)
    assert rep["repos"][0]["rows"][0]["verdict"] == V.CANDIDATE


def test_outcomes_copied_to_every_claim_key():
    q = {"entries": [{"key": "k", "claim_keys": ["a#0", "a#1"]}, {"key": "n", "claim_keys": ["a#2"]}]}
    recs = {"k": {"key": "k", "repo": DEV, "status": MF.READY, "default_config": False, "config": "c",
                  "result": syn("c", 2, 2)},
            "n": {"key": "n", "repo": DEV, "status": MF.COMPILED, "default_config": False}}
    o = RR.outcomes_of(q, recs)
    assert set(o) == {"a#0", "a#1", "a#2"} and o["a#2"]["out_of_domain"] == "compiled"
    assert o["a#0"]["map"] == "k" and o["a#0"]["config"] == "c"


def syn_records(key, status=MF.COMPILED, path="src/step.c", language="c", res_language=None, reason="compiled"):
    """A synthetic adapter-stage record pair (manifest dict, {resolution path: resolution}) for one key."""
    site = {"path": path, "line": 1}
    rp = f"{MF.ADAPTERS_REL}/{key}/attempt1/resolution.json"
    man = {"entries": {key: {"status": status, "repo": DEV, "function": "CompiledStep", "language": language,
                             "step_site": site, "final_attempt": 1,
                             "attempts": [{"resolution": rp, "resolution_sha256": "0" * 64}]}}}
    res = {rp: {"status": "RESOLVED", "adapter_file": None, "no_adapter_reason": reason, "step_site": site,
                "language": res_language or language}}
    return man, res


def test_compiled_at_adapter_stage_is_out_of_domain(monkeypatch):
    """s15 CLARIFICATION, LANGUAGE: a manifest entry 'NO ADAPTER: compiled' gets no probe; its claim is OUT OF DOMAIN
    on its own row ('resolved to compiled at adapter stage', labelled 'language from resolution, not docs'), not in
    stage A's 'compiled' row and not NOT REACHED; the NOT REACHED count holds only the real resolution failure. The
    stratum reaches report_r5.build as an explicit argument, from the adapter-stage records; both denominators are
    reported."""
    monkeypatch.setattr(RR.H, "_probe_config", no_probe)
    repos = [{"repo": DEV, "writer_a": [cl(DEV, function=f, scheme=f"scheme {f}", order=2)
                                       for f in ("HalfStepHeun", "CompiledStep", "LostStep")], "writer_b": None},
             {"repo": RP.PYGIMLI, "writer_a": [], "writer_b": []}]
    rr = RR.RS.resolve_repo(DEV, repos[0]["writer_a"], None)
    key = {c.function: RP.claim_key(DEV, i) for i, c in enumerate(rr.claims)}
    env = {DEV: {"status": "OK"}}
    recs = {"ready": {"key": "ready", "repo": DEV, "status": MF.READY, "default_config": False,
                      "config": "HalfStepHeun.step", "result": syn("HalfStepHeun.step", 2, 2)},
            "comp": RR.probe_entry("/nonexistent", rec_for(MF.COMPILED, key="comp"), env, None),
            "lost": RR.probe_entry("/nonexistent", rec_for(MF.NOT_REACHED, key="lost"), env, None)}
    assert "result" not in recs["comp"]
    q = {"entries": [{"key": "ready", "claim_keys": [key["HalfStepHeun"]]},
                     {"key": "comp", "claim_keys": [key["CompiledStep"]]},
                     {"key": "lost", "claim_keys": [key["LostStep"]]}]}
    ac = RR.adapter_compiled_claims(RR.adapter_compiled_keys(*syn_records("comp")), q)
    assert set(ac) == {key["CompiledStep"]}
    rep = RR.assemble(repos, RR.outcomes_of(q, recs), controls(), adapter_compiled=ac, classes=CLASSES)
    b = rep["repos"][0]
    ind, ood = b["in_domain"], b["out_of_domain"]
    assert ind["queue_time"]["n"] == 3 and ind["reclassified_at_adapter_stage"] == 1
    assert ind["reached_share"]["n"] == 2 and ind["queue_time"]["reached_share"]["n"] == 3
    assert rep["denominators"]["per_repo"][DEV] == {
        "in_domain_queue_time": 3, "reclassified_at_adapter_stage": 1, "in_domain_after_resolution": 2,
        "stage_b_population_queue_time": 3, "stage_b_population_after_resolution": 2}
    assert ind["n"] == 2 and ind["reached"]["n"] == 1
    assert ind["not_reached"]["n"] == 1 and ind["not_reached_causes"] == {MF.NOT_REACHED: 1}
    assert ood["n"] == 1 and ood["by_reason"]["compiled"]["n"] == 0
    row = ood["by_reason"][RR.ADAPTER_COMPILED]
    assert row["n"] == 1 and row["label"] == "language from resolution, not docs"
    assert row["claim_keys"] == [key["CompiledStep"]]
    assert b["stage_b_population"]["n"] == 2
    assert rep["totals"]["all"]["out_of_domain"][RR.ADAPTER_COMPILED] == 1
    assert rep["totals"]["all"]["out_of_domain"]["compiled"] == 0
    assert rep["totals"]["all"]["not_reached"] == 1
    assert rep["language_from_resolution"]["claim_keys"] == [key["CompiledStep"]]
    md = RP.render_md(rep)
    assert "resolved to compiled at adapter stage (language from resolution, not docs): 1" in md
    assert "  - compiled: 0" in md
    assert "IN DOMAIN at queue time (before adapter-stage resolution): 3" in md
    assert "IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 2" in md
    assert "share 2/3 = " in md and "(queue-time basis: 3/3 = " in md
    assert "reach 1/2 = " in md and "(queue-time basis: 1/3 = " in md
    assert "all repositories: IN DOMAIN at queue time 3, after adapter-stage resolution 2 (1 resolved" in md
    assert RR.RP.DENOMINATOR_RULE in md
    assert RR.D.classify is ORIG_CLASSIFY


def test_stratum_and_outcomes_must_agree():
    """report_r5.build refuses a stratum key that is not an IN DOMAIN claim; assemble refuses when the claims whose
    outcome is 'NO ADAPTER: compiled' are not exactly the rule's claims."""
    rec = {"key": "k", "repo": DEV, "status": MF.READY, "default_config": False, "config": "c",
           "result": syn("c", 2, 2)}
    with pytest.raises(ValueError, match="not IN DOMAIN at queue time"):
        RP.build(one_repo(), {f"{DEV}#0": RR.outcome_of(rec)}, classes=CLASSES,
                 adapter_compiled={f"{DEV}#7": {"key": "x"}})
    with pytest.raises(ValueError, match="resolved to compiled at adapter stage, but its stage B outcome"):
        RP.build(one_repo(), {f"{DEV}#0": RR.outcome_of(rec)}, classes=CLASSES,
                 adapter_compiled={f"{DEV}#0": {"key": "x"}})
    comp = {f"{DEV}#0": {"out_of_domain": "compiled", "label": RR.LANGUAGE_LABEL, "cause": MF.COMPILED}}
    repos = one_repo() + [{"repo": RP.PYGIMLI, "writer_a": [], "writer_b": []}]
    with pytest.raises(SystemExit, match="disagree"):
        RR.assemble(repos, comp, controls(), classes=CLASSES)
    with pytest.raises(ValueError, match="no adapter-stage compiled record"):
        RP.build(repos, comp, classes=CLASSES)


# ---------------------------------------------------------------- 4b. the reclassification rule (records only)

def test_rule_takes_only_the_adapter_stage_records():
    """Structural: the rule's only inputs are the parsed manifest and resolution records (no RUN, probe, checker
    result or verdict parameter), and it opens no file."""
    import inspect
    assert list(inspect.signature(RR.adapter_compiled_keys).parameters) == ["manifest", "resolutions"]
    src = inspect.getsource(RR.adapter_compiled_keys).split('"""')[2]
    assert "open(" not in src and "run" not in re.findall(r"\b\w+\b", src)


@pytest.mark.parametrize("over", [
    {"path": "src/step.py", "language": "python"},            # NO ADAPTER: compiled, but the cited file is Python
    {"path": "src/step.jl", "language": "julia"},             # ... Julia
    {"path": "src/step.py", "language": "c"},                 # language says compiled, the cited file is not
    {"path": "src/step.txt", "language": "other"},            # extension of no known language
    {"status": MF.NOT_REACHED},                               # a compiled file but another manifest status
    {"reason": "no fixed dt"},                                # the resolution's reason is not 'compiled'
    {"res_language": "c++", "path": "src/step.cpp"},          # manifest and resolution languages differ
])
def test_rule_does_not_fire(over):
    man, res = syn_records("k", **over)
    assert RR.adapter_compiled_keys(man, res) == {}


@pytest.mark.parametrize("path,language", [("src/a.c", "c"), ("src/a.h", "c++"), ("src/a.C", "c"),
                                           ("src/a.pyx", "cython"), ("src/a.f90", "fortran"), ("src/a.cu", "cuda")])
def test_rule_fires_on_compiled_cited_file(path, language):
    man, res = syn_records("k", path=path, language=language)
    assert list(RR.adapter_compiled_keys(man, res)) == ["k"]


# The frozen manifest (benchmark/adapters_r5/manifest_r5.json) and the resolutions it lists, read as committed JSON.
FROZEN_KEYS = {
    "GeoscienceAustralia__anuga_core__DE1__cc802437b6",
    "GeoscienceAustralia__anuga_core__DE2__58e96ecda0",
    "GeoscienceAustralia__anuga_core__evolve-one-rk2-step__908ca2d841",
    "GeoscienceAustralia__anuga_core__evolve-one-rk3-step__9fac99c102",
    "idaholab__moose__ActuallyExplicitEuler__2a011ed080",
    "idaholab__moose__ExplicitEuler__03bbe10ff4",
    "idaholab__moose__ExplicitMidpoint__a9763168da",
    "idaholab__moose__ExplicitTVDRK2__c2fa28ebec",
    "idaholab__moose__Heun__e20840b164",
    "idaholab__moose__Ralston__10e38ebe0f",
}
ANUGA, MOOSE = "GeoscienceAustralia/anuga_core", "idaholab/moose"
FROZEN_CLAIMS = {
    f"{ANUGA}#3": "GeoscienceAustralia__anuga_core__evolve-one-rk2-step__908ca2d841",
    f"{ANUGA}#11": "GeoscienceAustralia__anuga_core__evolve-one-rk2-step__908ca2d841",
    f"{ANUGA}#4": "GeoscienceAustralia__anuga_core__evolve-one-rk3-step__9fac99c102",
    f"{ANUGA}#12": "GeoscienceAustralia__anuga_core__evolve-one-rk3-step__9fac99c102",
    f"{ANUGA}#7": "GeoscienceAustralia__anuga_core__DE1__cc802437b6",
    f"{ANUGA}#9": "GeoscienceAustralia__anuga_core__DE2__58e96ecda0",
    f"{MOOSE}#1": "idaholab__moose__ExplicitEuler__03bbe10ff4",
    f"{MOOSE}#2": "idaholab__moose__ActuallyExplicitEuler__2a011ed080",
    f"{MOOSE}#5": "idaholab__moose__ExplicitMidpoint__a9763168da",
    f"{MOOSE}#6": "idaholab__moose__Heun__e20840b164",
    f"{MOOSE}#7": "idaholab__moose__Ralston__10e38ebe0f",
    f"{MOOSE}#20": "idaholab__moose__ExplicitTVDRK2__c2fa28ebec",
    f"{MOOSE}#21": "idaholab__moose__ExplicitTVDRK2__c2fa28ebec",
}


def test_rule_on_the_frozen_manifest():
    """On the committed manifest_r5.json and resolutions (sha256-checked, read-only; no adapter imported, nothing
    probed) the rule fires on exactly 10 keys, anuga_core 4 + moose 6, and on nothing else. Through the pinned queue
    they are 13 claims (anuga_core 6, moose 7: three keys carry two claims each)."""
    before = set(sys.modules)
    man, res = RR.adapter_stage_records()
    assert sha(ROOT / MF.MANIFEST_REL) == "547acad912af25a20793a5e19c3cea2d04b87e86e5b99048ff6fa59832772b39"
    fired = RR.adapter_compiled_keys(man, res)
    assert set(fired) == FROZEN_KEYS
    assert sum(k.startswith("GeoscienceAustralia__anuga_core__") for k in fired) == 4
    assert sum(k.startswith("idaholab__moose__") for k in fired) == 6
    assert {k for k, e in man["entries"].items() if e["status"] == MF.COMPILED} == FROZEN_KEYS
    claims = RR.adapter_compiled_claims(fired, RR.QR.load_queue(RR.QUEUE))
    assert {k: v["key"] for k, v in claims.items()} == FROZEN_CLAIMS
    assert all(MF.ADAPTERS_REL not in m and "adapter" not in m.split(".")[-1] for m in set(sys.modules) - before)


def test_real_denominators_and_classify_untouched():
    """The PRIMARY claims (read, never probed), the pinned queue and the frozen adapter-stage records through a full
    assemble: the denominators are counted, and domain.classify is the original function object afterwards (no
    module attribute of domain is replaced)."""
    before = dict(vars(domain))
    q = RR.QR.load_queue(RR.QUEUE)
    ac = RR.adapter_compiled_claims(RR.adapter_compiled_keys(*RR.adapter_stage_records()), q)
    outcomes = {ck: ({"out_of_domain": "compiled", "label": RR.LANGUAGE_LABEL, "cause": MF.COMPILED} if ck in ac
                     else {"reached": False, "cause": MF.NOT_REACHED}) for e in q["entries"] for ck in e["claim_keys"]}
    rep = RR.assemble(RR.load_repos(), outcomes, controls(), adapter_compiled=ac)
    assert domain.classify is ORIG_CLASSIFY and RR.D.classify is ORIG_CLASSIFY and RP.D.classify is ORIG_CLASSIFY
    after = {k: v for k, v in vars(domain).items() if not k.startswith("__")}
    assert after == {k: v for k, v in before.items() if not k.startswith("__")}
    assert all(after[k] is v for k, v in before.items() if not k.startswith("__"))
    assert not hasattr(RR, "language_from_resolution")
    d = rep["denominators"]
    assert d["all"]["in_domain_queue_time"] == q["counts"]["claims_need_adapter"] == 36
    assert d["all"]["reclassified_at_adapter_stage"] == len(FROZEN_CLAIMS) == 13
    assert d["all"]["in_domain_after_resolution"] == 23
    assert {r: (x["in_domain_queue_time"], x["in_domain_after_resolution"]) for r, x in d["per_repo"].items()} == {
        "CliMA/ClimaTimeSteppers.jl": (10, 10), ANUGA: (6, 0), MOOSE: (10, 3), "mberto79/XCALibre.jl": (7, 7),
        "trixi-framework/Trixi.jl": (3, 3)}
    assert rep["totals"]["all"]["in_domain"] == 23 and rep["totals"]["all"]["in_domain_queue_time"] == 36
    assert rep["totals"]["all"]["out_of_domain"][RR.ADAPTER_COMPILED] == 13
    assert rep["totals"]["all"]["out_of_domain"]["compiled"] == 13      # stage A's repository-class row, unchanged
    assert sorted(rep["language_from_resolution"]["claim_keys"]) == sorted(FROZEN_CLAIMS)
    md = RP.render_md(rep)
    assert "IN DOMAIN at queue time 36, after adapter-stage resolution 23 (13 resolved to compiled" in md


def test_queue_manifest_disagreement_refused():
    q = {"entries": [{"key": "k", "repo": DEV, "function": "F", "claim_keys": []}]}
    with pytest.raises(SystemExit, match="in the queue, not in the manifest"):
        RR.check_queue_vs_manifest(q, {"entries": {}})
    with pytest.raises(SystemExit, match="PENDING SMOKE"):
        RR.check_queue_vs_manifest(q, {"entries": {"k": {"repo": DEV, "function": "F",
                                                         "status": MF.PENDING_SMOKE}}})


# ---------------------------------------------------------------- 5. controls

def test_control_maps_are_round4_adapters():
    cc = RR.control_configs()
    pos = [c for c in cc if c[0] == "POSITIVE"]
    assert len(pos) == 1 and pos[0][4]["config"] == RP.O3_CONFIG
    labs = {c[0] for c in cc}
    assert "pyGIMLi order=2" not in labs and "pyGIMLi order=1" in labs and "CTS step_u!" in labs
    for _, mid, _, m, cfg in cc:
        assert cfg["adapter"].startswith("benchmark/stepmap/adapters/")
        assert sha(ROOT / cfg["adapter"]) == cfg["sha256"]


def test_names_config():
    tr = cl(RP.TRIXI, function="Trixi.PairedExplicitRK2", scheme="PERK2", order=2)
    assert RR.names_config(tr, "Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2")
    assert not RR.names_config(tr, "Trixi step! SimpleIntegratorSSP SimpleSSPRK33")
    assert not RR.names_config(cl(RP.TRIXI, function="PairedExplicitRK", order=2),
                               "Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2")


PERK2 = "Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2"


def trixi_repos(order):
    return [{"repo": RP.TRIXI, "writer_a": [cl(RP.TRIXI, function="Trixi.PairedExplicitRK2", scheme="PERK2",
                                              order=order)], "writer_b": None},
            {"repo": RP.PYGIMLI, "writer_a": [], "writer_b": []}]


def trixi_outcome():
    return {f"{RP.TRIXI}#0": {"reached": False, "cause": MF.NOT_REACHED}}


def test_negative_control_order_below_is_stop(tmp_path):
    rep = RR.assemble(trixi_repos(3), trixi_outcome(), controls(negative=[("Trixi PERK2", PERK2, 2, 2)]),
                      classes=CLASSES)
    neg = {r["control"]: r for r in rep["controls"]["negative"]}
    assert neg["Trixi PERK2"]["trace_first"]
    assert any(s.startswith("negative control Trixi PERK2: ORDER-BELOW") for s in rep["stop"])
    with pytest.raises(SystemExit, match="STOP"):
        RR.write_report(rep, str(tmp_path / "run"), str(tmp_path / "out"))
    assert (tmp_path / "run" / "STOP.json").exists() and not (tmp_path / "out").exists()
    trace = tmp_path / "TRACE.md"
    trace.write_text("traced\n")
    os.makedirs(tmp_path / "out")
    RR.write_report(rep, str(tmp_path / "run"), str(tmp_path / "out"), str(trace))
    md = (tmp_path / "out" / "REPORT_R5_STAGE_B.md").read_text()
    assert "**STOP**" in md and "ORDER-BELOW" in md


def test_negative_control_as_expected_and_not_named():
    rep = RR.assemble(trixi_repos(2), trixi_outcome(), controls(negative=[("Trixi PERK2", PERK2, 2, 2)]),
                      classes=CLASSES)
    neg = {r["control"]: r for r in rep["controls"]["negative"]}
    assert neg["Trixi PERK2"]["status"] == "no ORDER-BELOW, as expected"
    assert neg["moose"]["status"] == "not named" and "note" in neg["pyGIMLi order=2"]
    assert rep["stop"] == []


def test_positive_control_founder_claim_runs_when_not_reached():
    rep = RR.assemble(trixi_repos(2), trixi_outcome(), controls(o3=(3, 1)), classes=CLASSES)
    pos = rep["controls"]["positive"]
    assert pos["founder_needed"] and "CANDIDATE ORDER-BELOW, as expected" in pos["founder_status"]
    assert RP.CONTROL_LABEL in pos["founder_status"] and rep["stop"] == []


def test_positive_control_not_candidate_is_stop():
    rep = RR.assemble(trixi_repos(2), trixi_outcome(), controls(o3=(3, 3)), classes=CLASSES)
    assert "positive control (soundness)" in rep["stop"]


def test_positive_control_needs_its_probe():
    c = controls()
    del c[RP.O3_CONFIG]
    with pytest.raises(SystemExit, match="has not been probed"):
        RR.assemble(trixi_repos(2), trixi_outcome(), c, classes=CLASSES)


def test_run_controls_env_not_ok_probes_nothing(tmp_path):
    pre = tmp_path / "prereg"
    pre.mkdir()
    (pre / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text())
    run = str(tmp_path / "run")
    gate_copy(run)
    doc = RR.run_controls(run, prereg_dir=str(pre), env={}, probe=no_probe)
    assert {c["result"]["cause"].split(":")[0] for c in doc["configs"].values()} == {"NOT RUN (environment)"}
    assert RP.O3_CONFIG in doc["configs"]


def test_round4_adapters_equal_their_manifest():
    assert RR.r4_adapter_mismatches() == []
    assert "benchmark/stepmap/adapters/harvest_r4/manifest.json" in RR.DRIVER_FILES


@pytest.mark.parametrize("field", ["sha256", "template_sha256"])
def test_run_controls_refuses_any_round4_file_mismatch(tmp_path, field):
    """Any round-4 adapter, template or instance file that differs from the round-4 manifest (here a configuration
    of a map that is not a control) refuses `controls` before any probe."""
    man = json.loads(Path(RR.R4_MANIFEST).read_text())
    cfg = next(c for mid, m in sorted(man["maps"].items()) if mid not in {v[0] for v in RR.NEGATIVE_MAPS.values()}
               for c in m.get("configs", []) if "template" in c)
    cfg[field] = "0" * 64
    pre = tmp_path / "prereg"
    pre.mkdir()
    (pre / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text())
    run = str(tmp_path / "run")
    gate_copy(run)
    with pytest.raises(SystemExit, match="REFUSED: round-4 adapter/template/instance files differ"):
        RR.run_controls(run, prereg_dir=str(pre), env={}, probe=no_probe, r4_manifest=man)
    assert not os.path.exists(os.path.join(run, "controls.json"))


# ---------------------------------------------------------------- 6. a whole synthetic run, then the report

def test_synthetic_run_then_report(tmp_path):
    root, key = synthetic_root(tmp_path)
    pre = tmp_path / "prereg"
    pre.mkdir()
    (pre / "20261208T000000Z-pin-r5-driver.md").write_text(entry_text())
    run = str(tmp_path / "run")
    gate_copy(run)
    queue = {"entries": [{"key": key, "repo": DEV, "function": "HalfStepHeun", "claim_keys": [f"{DEV}#0"]}]}
    seen = []

    def probe(run_, e, env, log, root_):
        seen.append(e["key"])
        return {"key": e["key"], "repo": e["repo"], "status": e["status"], "default_config": e["default_config"],
                "config": RR.config_name(e, root_), "result": syn("HalfStepHeun.step", 2, 2)}

    state = RR.harvest_run(run, root=root, prereg_dir=str(pre), queue=queue, env={DEV: {"status": "OK"}},
                           probe=probe)
    assert seen == [key] and state["keys"][key]["config"] == "HalfStepHeun.step"
    assert os.path.exists(os.path.join(run, "pins_after_last_map.json"))
    # resumable: a restart probes nothing more
    RR.harvest_run(run, root=root, prereg_dir=str(pre), queue=queue, env={DEV: {"status": "OK"}}, probe=probe)
    assert seen == [key]
    outcomes = RR.outcomes_of(queue, state["keys"])
    rep = RR.assemble(one_repo(order=2) + [{"repo": RP.PYGIMLI, "writer_a": [], "writer_b": []}], outcomes,
                      controls(), classes=CLASSES)
    assert rep["repos"][0]["rows"][0]["verdict"] == V.ACCEPTED and rep["stop"] == []
    out = tmp_path / "out"
    out.mkdir()
    RR.write_report(rep, run, str(out))
    assert json.loads((out / "REPORT_R5_STAGE_B.json").read_text())["stop"] == []
    assert "Round 5 report" in (out / "REPORT_R5_STAGE_B.md").read_text()


def test_real_claims_and_pinned_queue_fit_report_r5():
    """The PRIMARY claim files (read, never probed) and the pinned QUEUE.json: the rebuilt queue has the same keys
    and claim keys, and an outcome for every queue claim key is exactly what report_r5.build needs (it raises on an
    IN DOMAIN claim without one). Every claim is set NOT REACHED here: no adapter is read."""
    q = RR.QR.load_queue(RR.QUEUE)
    assert {e["key"]: e["claim_keys"] for e in RR.QR.build_queue()["entries"]} == \
        {e["key"]: e["claim_keys"] for e in q["entries"]}
    outcomes = {ck: {"reached": False, "cause": MF.NOT_REACHED} for e in q["entries"] for ck in e["claim_keys"]}
    rep = RR.assemble(RR.load_repos(), outcomes, controls())
    assert len(rep["repos"]) == 26
    assert sum(b["in_domain"]["n"] for b in rep["repos"]) == q["counts"]["claims_need_adapter"]
    assert rep["controls"]["positive"]["founder_needed"]   # no queue key is a pyGIMLi function
    assert rep["stop"] == []


def test_restart_with_changed_manifest_refused(tmp_path):
    root, key = synthetic_root(tmp_path)
    run = tmp_path / "run"
    run.mkdir()
    (run / "state.json").write_text(json.dumps({"starts": [{"sha256": {"manifest": "0" * 64}}], "keys": {}}))
    with open(run / "run.log", "a") as log, pytest.raises(SystemExit, match="changed since the first start"):
        RR._start(str(run), str(run / "state.json"), log, {"manifest": str(root / MF.MANIFEST_REL)})


# ---------------------------------------------------------------- 7. DEV: the halfheun dry run through the probe

@pytest.mark.skipif(not HAVE_SB, reason="bwrap, /tmp/w0708 or the worktree .venv not on this machine")
def test_dev_halfheun_probe(tmp_path):
    doc, o = RR.dev_run(str(tmp_path / "dev"))
    assert o["reached"] and o["result"].verdict == V.ACCEPTED
    assert o["result"].nonautonomous.order == 2 and not o["result"].nonautonomous.at_least
    assert doc["verdicts"]["2"][0].startswith("half-step Heun (DEV): ACCEPTED")
    assert "ORDER-BELOW [CANDIDATE]" in "\n".join(doc["verdicts"]["3"])
    assert RR.H.H3 == "/tmp/w0708/h3"
