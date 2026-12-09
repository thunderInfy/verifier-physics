"""Round 7, G1: the adapter's own member in the probe (PREREG_R7.md, 2026-12-09 entry "Round 7, G1: adapter writers
...", item 3): run_probe_g1.jl / probe_g1_main.jl, member_hash.jl, member_hook.jl and probe_g1_r7.adapter_member_check.

The Julia tests run the runner's code path (g1_main, real StepProbe) with a test double named Trixi
(g1_member/fixtures/fake_trixi.jl) on fake adapters; they are skipped where the probe's Julia is not installed."""
import hashlib
import json
import os
import re
import struct
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "benchmark", "claims_r7", "g1_member")
sys.path.insert(0, G)

import probe_g1_r7 as P  # noqa: E402

M7 = P.M7
MID0 = "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__PairedExplicitRK2__c150ee3534"
MEMBER0 = P.G1_KEYS[MID0]["member_txt"]
SHA0 = "61dadf1b46de29d3beba3f2cb7b78e9da74ab74129b0eeeb0383fb5c83103f0e"
JULIA = "/tmp/w0708/julia/bin/julia"
FAKE_RUN = os.path.join(G, "fixtures", "fake_g1_run.jl")


def rd(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


# ------------------------------------------------------------------ the runner is run_probe.jl's main plus "# G1" lines

def _main_body(text, head):
    lines = text.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith(head))
    j = next(n for n in range(i + 1, len(lines)) if lines[n] == "end")
    return lines[i + 1:j]


def test_g1_main_is_run_probe_main_plus_marked_lines():
    orig = _main_body(rd("benchmark/stepmap/julia/run_probe.jl"), "function main(args)")
    g1 = _main_body(rd("benchmark/claims_r7/g1_member/probe_g1_main.jl"), "function g1_main(args, TR::Module)")
    kept = [ln for ln in g1 if "# G1" not in ln]
    changed = [ln for ln in g1 if "# G1" in ln]
    # the one changed line of run_probe.jl's body: the glue (run_probe.jl's own file -> the G1 glue files)
    glue = "                                         shape=getm(:SHAPE), glue=String[abspath(@__FILE__)],"
    assert [ln for ln in orig if ln != glue] == kept
    assert glue in orig and any(ln.startswith(glue.split("glue=")[0] + "glue=G1_GLUE,") for ln in changed)
    assert len(changed) == 8


def test_runner_calls_g1_main_with_trixi():
    t = rd("benchmark/claims_r7/g1_member/run_probe_g1.jl")
    code = [ln for ln in t.splitlines() if ln and not ln.startswith("#")]
    assert code[-1] == "g1_main(ARGS, Trixi)" and "using Trixi" in code
    assert not re.search(r"\bMEMBER\.txt\b|sha256 [0-9a-f]{64}", t)        # the runner never sees the frozen hash


def test_member_jl_and_probe_share_the_hash_function():
    mj = rd("benchmark/claims_r7/g1_member/member.jl")
    assert 'include(joinpath(@__DIR__, "member_hash.jl"))' in mj
    assert "member_bytes(alg)" in mj and "member_sha256(alg)" in mj and "sha256(bytes)" not in mj
    hook = rd("benchmark/claims_r7/g1_member/member_hook.jl")
    assert "member_sha256(alg)" in hook and "member_bytes(obj)" in hook and "sha256(" not in hook.replace(
        "member_sha256(", "")


def test_hooks_invoke_the_codes_own_methods():
    hook = rd("benchmark/claims_r7/g1_member/member_hook.jl")
    for site, sig in (("PERK_k1!", "Tuple{$A, Any}, integrator, p)"),
                      ("PERK_k2!", "Tuple{$S, Any, Any}, integrator, p, alg)"),
                      ("PERK_ki!", "Tuple{$S, Any, Any, Any}, integrator, p, alg, stage)")):
        assert f'member_observe!("{site}"' in hook and sig in hook


# ------------------------------------------------------------------ adapter_member_check on synthetic records

def frozen_bytes():
    return M7.record_bytes(M7.parse_member(open(MEMBER0).read()))


def write_record(w, exposed=True, data=None, stage="traced", observed=None, mtype="Trixi.PairedExplicitRK2", ns=6):
    os.makedirs(w, exist_ok=True)
    data = frozen_bytes() if data is None else data
    if exposed:
        with open(os.path.join(w, P.MEMBER_BIN), "wb") as fh:
            fh.write(data)
    mem = {"exposed": exposed, "type": mtype if exposed else None, "num_stages": ns if exposed else None,
           "sha256": hashlib.sha256(data).hexdigest() if exposed else None, "error": None}
    if observed is None:
        observed = [{"site": s, "type": mtype, "sha256": SHA0, "calls": n, "num_stages": 6, "same_object": True,
                     "error": None} for s, n in (("PERK_k1!", 3), ("PERK_k2!", 3), ("PERK_ki!", 12))]
    with open(os.path.join(w, P.MEMBER_JSON), "w") as fh:
        json.dump({"schema": P.MEMBER_SCHEMA, "stage": stage, "member": mem, "observed": observed}, fh)


def adapter_file(tmp_path):
    a = tmp_path / "adapter.jl"
    a.write_text("using Trixi\n# a comment naming semi\nconst MEMBER = Trixi.PairedExplicitRK2(4, tspan, semi)\n"
                 "tspan = (0.0, 2.0)\nfunction step(t, y, h, f)\nend\n")
    return str(a)


def test_check_ok(tmp_path):
    write_record(str(tmp_path))
    r = P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path))
    assert r["status"] == "OK" and r["member_sha256"] == r["adapter_member_sha256"] == SHA0
    assert r["steps_observed"] == 3


def test_check_not_exposed(tmp_path):
    write_record(str(tmp_path), exposed=False)
    r = P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path))
    assert (r["status"], r["reason"]) == ("NOT REACHED", "member not exposed")


def test_check_mismatch_has_both_hashes_and_semi_lines(tmp_path):
    bad = frozen_bytes()[:-8] + struct.pack("<d", 0.5)
    write_record(str(tmp_path), data=bad)
    docs = tmp_path / "time_integration.md"
    docs.write_text("\n".join(f"line {i}" for i in range(1, 200)).replace("line 144", "tspan = (0.0, 1.0)") + "\n")
    r = P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path), str(docs))
    assert (r["status"], r["reason"]) == ("NOT REACHED", "member mismatch")
    assert r["member_sha256"] == SHA0 and r["adapter_member_sha256"] == hashlib.sha256(bad).hexdigest()
    sd = r["semi_diff"]
    assert [n for n, _ in sd["adapter_lines"]] == [3, 4]          # comment lines are not construction lines
    assert sd["docs_lines"] == [(144, "tspan = (0.0, 1.0)")]
    assert "-tspan = (0.0, 1.0)" in sd["diff"] and "+tspan = (0.0, 2.0)" in sd["diff"]
    assert sd["note"].startswith("placeholder")


def test_check_mismatch_on_type_or_stage_count_alone(tmp_path):
    for kw in ({"mtype": "Trixi.PairedExplicitRK3"}, {"ns": 4}):
        write_record(str(tmp_path), **kw)
        r = P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path))
        assert r["reason"] == "member mismatch", kw


def test_check_not_used(tmp_path):
    other = dict(site="PERK_k2!", type="Trixi.PairedExplicitRK2", sha256="d" * 64, calls=1, num_stages=6,
                 same_object=False, error=None)
    for obs, detail in (([], "no PERK object observed"), ([other], "1 stage call(s) ran with a PERK object")):
        write_record(str(tmp_path), observed=obs)
        r = P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path))
        assert (r["status"], r["reason"]) == ("NOT REACHED", "member not used") and r["detail"].startswith(detail)


def test_check_not_read(tmp_path):
    r = P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path))
    assert r["status"] == "NOT READ"
    write_record(str(tmp_path), stage="loaded", observed=[])
    assert P.adapter_member_check(str(tmp_path), MEMBER0, adapter_file(tmp_path))["status"] == "NOT READ"


def test_docs_line_numbers():
    assert P.docs_line_numbers(open(MEMBER0).read()) == [92, 93] + list(range(99, 119)) + [144, 165]


def test_probe_config_not_used_has_no_verdict(monkeypatch, tmp_path):
    def timed(wdir, timeout, cmd, log):
        write_record(wdir, observed=[])
        return "ok", ""
    monkeypatch.setattr(P.H, "_timed_sb", timed)
    monkeypatch.setattr(P, "member_step", lambda *a: {"status": "OK", "member_sha256": SHA0, "fresh_sha256": SHA0})
    monkeypatch.setattr(P.H, "_probe_config", lambda run, mid, k, m, cfg, log: (
        P.H._timed_sb(P.probe_work(run, mid, k), 1, (), log), {"verdict": "ACCEPTED"})[1])
    res = P.probe_config(str(tmp_path), MID0, 0, {"repo": P.REPO, "language": "julia"},
                         {"adapter": "a.jl", "config": MID0}, None)
    assert res["status"] == "NOT REACHED" and res["reason"] == "member not used" and "verdict" not in res
    assert res["member_sha256"] == SHA0 and res["fresh_sha256"] == SHA0


def test_probe_config_removes_stale_member_records(monkeypatch, tmp_path):
    w = P.probe_work(str(tmp_path), MID0, 0)
    write_record(w)                                          # left over from an earlier run
    monkeypatch.setattr(P, "member_step", lambda *a: {"status": "OK", "member_sha256": SHA0, "fresh_sha256": SHA0})
    monkeypatch.setattr(P.H, "_probe_config", lambda *a: {"verdict": "UNKNOWN", "cause": "crash"})
    res = P.probe_config(str(tmp_path), MID0, 0, {"repo": P.REPO, "language": "julia"},
                         {"adapter": "a.jl", "config": MID0}, None)
    assert res["member_channel"]["status"] == "NOT READ" and "member_wording" not in res


# ------------------------------------------------------------------ the runner's code path on fake adapters (Julia)

def julia_values(member_txt):
    rec = M7.parse_member(open(member_txt).read())
    return "Float64[" + ", ".join(f"reinterpret(Float64, {h})" for _, h, _ in rec["values"]) + "]"


FAKE = """import Main.Trixi
const CONTRACT = "state"
const SHAPE = (2,)
const COEF_TYPE = Float64
{member}
const STEPPED = {stepped}
function step(t, y, h, f)
    rhs! = (du, u, p, tau) -> (du .= f(tau, u); nothing)
    integ = Trixi.init(y, STEPPED, rhs!; t = t, dt = h)
    Trixi.step!(integ)
    return integ.u
end
"""


def fake_adapters(d, member_txt=MEMBER0):
    """name -> adapter path: the outcomes of item 3 on adapters that differ only in what they expose and step."""
    v = julia_values(member_txt)
    docs = f"Trixi.PairedExplicitRK2(6, {v})"
    specs = {"correct": (f"const MEMBER = {docs}", "MEMBER"),
             "copy": (f"const MEMBER = {docs}", f"Trixi.PairedExplicitRK2(6, copy({v}))"),
             "stages4": ("const MEMBER = Trixi.PairedExplicitRK2(4, 0.5)", "MEMBER"),
             "missing": ("", docs),
             "other": (f"const MEMBER = {docs}", "Trixi.PairedExplicitRK2(6, 0.5)")}
    os.makedirs(d, exist_ok=True)
    out = {}
    for name, (member, stepped) in specs.items():
        p = os.path.join(d, f"{name}.jl")
        with open(p, "w") as fh:
            fh.write(FAKE.format(member=member, stepped=stepped))
        out[name] = p
    return out


@pytest.fixture(scope="module")
def fake_run(tmp_path_factory):
    if not os.path.exists(JULIA):
        pytest.skip("the probe's Julia is not installed here")
    t = tmp_path_factory.mktemp("g1fake")
    ads = fake_adapters(str(t / "adapters"))
    env = {"PATH": "/usr/bin:/bin", "HOME": str(t), "JULIA_DEPOT_PATH": f"{t}/depot:/tmp/w0708/depot",
           "JULIA_PKG_OFFLINE": "true", "OPENBLAS_NUM_THREADS": "1", "JULIA_NUM_THREADS": "1"}
    args = [x for name, p in ads.items() for x in (name, p)]
    r = subprocess.run([JULIA, "--startup-file=no", "--history-file=no", FAKE_RUN, str(t / "out")] + args,
                       env=env, capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr[-3000:]
    return t / "out", ads


def test_fake_bitwise_equal_step_with_and_without_hook(fake_run):
    out, _ = fake_run
    b = json.loads((out / "bitwise.json").read_text())
    assert b["before"] == b["after"] and len(b["before"]) == 2
    sites = {o["site"]: o["calls"] for o in b["observed_with_hook"]}
    assert sites == {"PERK_k1!": 1, "PERK_k2!": 1, "PERK_ki!": 4}     # 6 stages: k1, k2, stages 3..6


@pytest.mark.parametrize("name,status,reason", [("correct", "OK", None), ("copy", "OK", None),
                                                ("stages4", "NOT REACHED", "member mismatch"),
                                                ("missing", "NOT REACHED", "member not exposed"),
                                                ("other", "NOT REACHED", "member not used")])
def test_fake_adapter_outcomes(fake_run, name, status, reason):
    out, ads = fake_run
    r = P.adapter_member_check(str(out / name), MEMBER0, ads[name])
    assert r["status"] == status and r.get("reason") == reason, r
    if name in ("correct", "copy", "other"):
        assert r["adapter_member_sha256"] == SHA0 and r["steps_observed"] >= 1
        same = {o["same_object"] for o in r["observed"]}
        assert same == ({True} if name == "correct" else {False})
    if name == "stages4":
        assert r["adapter_member_num_stages"] == 4 and r["adapter_member_sha256"] != SHA0
    if name == "other":
        assert {o["sha256"] for o in r["observed"]} != {SHA0}
