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
    """Every sha256 in the five pin lines is in PINS (or is the s15 text / bundle digest), and every PINS sha256
    occurs in the line it is filed under."""
    named = set()
    for tag in RR.PIN_LINES:
        named |= {(tag, h) for h in re.findall(r"\b[0-9a-f]{64}\b", RR.prereg_line(tag))}
    table = {(t, h) for t, _, h in RR.PINS} | {RR.S15_TEXT, RR.BUNDLES_COMBINED}
    assert table == named


def test_check_pins_ok_on_this_tree(tmp_path):
    d = RR.check_pins(str(tmp_path / "pins.json"))
    assert d["ok"], d["mismatches"]
    assert d["driver_entry"] is None
    assert json.loads((tmp_path / "pins.json").read_text())["ok"]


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
    """No *-pin-r5-driver.md entry is committed yet, so `run` and `controls` refuse on this tree."""
    with pytest.raises(SystemExit, match="no preregistration entry"):
        RR.require_driver_pin()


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


def test_compiled_at_adapter_stage_is_out_of_domain(monkeypatch):
    """s15 CLARIFICATION, LANGUAGE: a manifest entry 'NO ADAPTER: compiled' gets no probe; its claim is OUT OF DOMAIN
    on its own row ('resolved to compiled at adapter stage', labelled 'language from resolution, not docs'), not in
    stage A's 'compiled' row and not NOT REACHED; the NOT REACHED count holds only the real resolution failure."""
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
    rep = RR.assemble(repos, RR.outcomes_of(q, recs), controls(), classes=CLASSES)
    b = rep["repos"][0]
    ind, ood = b["in_domain"], b["out_of_domain"]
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
    assert RR.D.classify.__module__ == "domain"     # the move is scoped to one build


def test_compiled_at_adapter_stage_unknown_key_refused():
    with pytest.raises(SystemExit, match="unknown claim keys"):
        RR.adapter_compiled_claims(one_repo(), {f"{DEV}#7": {"out_of_domain": "compiled"}}, CLASSES)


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
