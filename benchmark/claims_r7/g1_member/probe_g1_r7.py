"""Round 7, G1 probe plumbing (PREREG_R7.md, entry "Round 7, G1", item 4): the per-key launch override for
trixi-framework/Trixi.jl #0 and #1, and the fail-closed member check before any scoring.

harvest.py (`_probe_config`, `_timed_sb`) and benchmark/stepmap/sb.sh are pinned (PIN R5 ADAPTER TOOLING,
PIN_CANDIDATE.md) and are not edited. The override is a wrapper:

  probe_config(run, mid, k, m, cfg, log)
      any key not in G1_KEYS: exactly harvest._probe_config(run, mid, k, m, cfg, log), nothing around it.
      a G1 key: (1) the environment check: member.jl (the docs constructor call, evaluated from the tutorial's own
      lines) in a fresh process under sb_g1.sh, then member_r7.check_member against the key's MEMBER.txt. Not OK ->
      NOT REACHED "member not constructed" (the docs rebuild failed or does not hash to MEMBER.txt in this
      environment), both hashes, no verdict; the probe does not run. (2) OK -> harvest._probe_config unchanged, inside
      `g1_launch(runner=True)`: every sandboxed call runs under sb_g1.sh (depot <work>/depot:<r7>/depot:
      /tmp/w0708/depot, OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=1) with --project=<r7>/jl in place of the harvest
      project, a raise site in the r7 source tree is read as a repository site, and the probe's Julia runner is
      run_probe_g1.jl (run_probe.jl plus the member channel: the adapter's MEMBER hashed in the probe process with
      member_hash.jl, the function member.jl uses, and the PERK objects the Trixi.jl step code runs with recorded by the
      harness hooks of member_hook.jl). (3) adapter_member_check on what the runner wrote (2026-12-09 entry "Round 7,
      G1: adapter writers ...", item 3): no MEMBER -> NOT REACHED "member not exposed"; MEMBER does not hash to
      MEMBER.txt -> NOT REACHED "member mismatch" (both sha256 and the `semi` construction lines, semi_diff); a probe
      step ran with a PERK object that does not hash to MEMBER.txt, or none was observed -> NOT REACHED "member not
      used". No verdict on any of these. OK -> the probe's result, with the member sha256 and the verdict wording
      "for the member with sha256 ...".
  probe_entry(run, e, env, log)
      run_r5.probe_entry for every other key (the same function object is called); for a G1 key the same steps with
      probe_config above, then harvest_r4.probe_coverage inside the same override.
  launch_config(run, mid, k, m, cfg)
      the first sandboxed call a configuration makes, as harvest builds it (captured, nothing runs), with the G1
      override applied for a G1 key. Used by the tests to show every other key's launch is unchanged.

What the checks prove: (1) the docs call, rebuilt in the pinned environment of the probe run, gives the frozen
coefficient bytes (an environment check; a separate process). (3) the adapter's own MEMBER object, in the probe
process, has those bytes, and every PERK object the step code ran with during the probe's steps has them too. The
hooks observe the objects passed to PERK_k1!/PERK_k2!/PERK_ki! (the integrator's `alg`); the final update of step!
reads the same local `alg`. They do not observe a step that bypasses those three functions.
"""
from __future__ import annotations

import contextlib
import hashlib
import difflib
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R5 = os.path.join(ROOT, "benchmark", "claims_r5")
if R5 not in sys.path:
    sys.path.insert(0, R5)

import run_r5 as R  # noqa: E402


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M7 = _load("member_r7_for_probe_g1", os.path.join(HERE, "member_r7.py"))
H, R4, MF = R.H, R.R4, R.MF

REPO = "trixi-framework/Trixi.jl"
R7_ROOT = M7.R7                                   # /tmp/w0708/h3/r7/trixi-framework__Trixi.jl
R7_PROJECT = f"{R7_ROOT}/jl"
R7_SRC = f"{R7_ROOT}/src"
SB_G1 = os.path.join(HERE, "sb_g1.sh")
MEMBER_JL = os.path.join(HERE, "member.jl")
T_MEMBER = 1200                                   # s: the member step (two constructions incl. the optimiser)
HARVEST_PROJECT = f"--project={H.H3}/jl/{H.repo_dir(REPO)}"
G1_PROJECT = f"--project={R7_PROJECT}"
# the round 6 key folders of Trixi.jl #0 and #1 (MANIFEST_R6_RUN.json) -> member record
G1_KEYS = {
    "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__PairedExplicitRK2__c150ee3534":
        {"claim": f"{REPO}#0", "tag": "perk2_6", "member_txt": os.path.join(HERE, "claim_0", "MEMBER.txt")},
    "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK3__PairedExplicitRK3__47cabb546e":
        {"claim": f"{REPO}#1", "tag": "perk3_8", "member_txt": os.path.join(HERE, "claim_1", "MEMBER.txt")},
}
MEMBER_MISMATCH = "member mismatch"
MEMBER_NOT_CONSTRUCTED = "member not constructed"
MEMBER_NOT_EXPOSED = "member not exposed"
MEMBER_NOT_USED = "member not used"
MEMBER_REASONS = (MEMBER_NOT_CONSTRUCTED, MEMBER_NOT_EXPOSED, MEMBER_MISMATCH, MEMBER_NOT_USED)
NOT_REACHED_MEMBER = "NOT REACHED (member mismatch)"
# the adapter-member record could not be completed (the probe process wrote none, or stopped before the trace
# ended): the probe's own result stands, without the member wording
MEMBER_NOT_READ = "NOT READ"
RUN_PROBE_JL = os.path.join(H.HERE, "julia", "run_probe.jl")
RUN_PROBE_G1 = os.path.join(HERE, "run_probe_g1.jl")
MEMBER_JSON, MEMBER_BIN = "member_g1.json", "member_adapter.bin"
MEMBER_SCHEMA = "claims_r7/g1 member channel v1"


def not_reached_member(reason: str) -> str:
    return f"{M7.NOT_REACHED} ({reason})"


def is_not_reached_member(status) -> bool:
    return status in {not_reached_member(r) for r in MEMBER_REASONS}


def is_g1(mid: str) -> bool:
    return mid in G1_KEYS


def g1_cmd(cmd, runner=False) -> tuple:
    """A sandboxed command with the harvest Trixi project replaced by the round 7 project (exactly one argument); with
    runner, run_probe.jl replaced by run_probe_g1.jl (a probe command must name run_probe.jl at most once)."""
    cmd = tuple(map(str, cmd))
    if cmd.count(HARVEST_PROJECT) > 1:
        raise SystemExit(f"G1 override: {HARVEST_PROJECT} given more than once")
    cmd = tuple(G1_PROJECT if c == HARVEST_PROJECT else c for c in cmd)
    if runner and RUN_PROBE_JL in cmd:
        if cmd.count(RUN_PROBE_JL) != 1:
            raise SystemExit(f"G1 override: {RUN_PROBE_JL} given more than once")
        cmd = tuple(RUN_PROBE_G1 if c == RUN_PROBE_JL else c for c in cmd)
    return cmd


def g1_repo_site(site, repo, _orig=None):
    """harvest.repo_site, plus the round 7 source tree (the r7 project develops Trixi from R7_SRC)."""
    if site and repo == REPO and str(site).startswith(R7_SRC + "/"):
        return str(site)[len(R7_SRC) + 1:]
    return (_orig or H.repo_site)(site, repo)


@contextlib.contextmanager
def g1_launch(runner=False, HM=None):
    """For the duration: harvest's sandbox is sb_g1.sh, its Trixi --project is the round 7 project, and r7 raise
    sites map to repository paths; with runner, the probe's run_probe.jl is run_probe_g1.jl. HM: the harvest module
    instance to patch (default this module's; the round 6 smoke loads its own). Everything is restored on exit (also on
    an exception)."""
    HM = HM or H
    sb, timed, site = HM.SB, HM._timed_sb, HM.repo_site
    HM.SB = SB_G1

    def _timed(wdir, timeout, cmd, log):
        return timed(wdir, timeout, g1_cmd(cmd, runner), log)

    HM._timed_sb = _timed
    HM.repo_site = lambda s, r: g1_repo_site(s, r, site)
    try:
        yield
    finally:
        HM.SB, HM._timed_sb, HM.repo_site = sb, timed, site


class _Captured(Exception):
    pass


def launch_config(run, mid, k, m, cfg) -> dict:
    """The first sandboxed call of a configuration, as harvest._probe_config builds it (nothing runs):
    {"sb", "wdir", "timeout", "cmd"}; for a G1 key, under g1_launch()."""
    got = {}
    timed = H._timed_sb

    def fake(wdir, timeout, cmd, log):
        got.update({"sb": H.SB, "wdir": wdir, "timeout": timeout, "cmd": list(map(str, cmd))})
        raise _Captured

    class _Null:
        def write(self, *_):
            pass

        def flush(self):
            pass

    H._timed_sb = fake
    try:
        with (g1_launch(runner=True) if is_g1(mid) else contextlib.nullcontext()):
            try:
                H._probe_config(run, mid, k, m, cfg, _Null())
            except _Captured:
                pass
    finally:
        H._timed_sb = timed
    return got


def member_step(run, mid, log) -> dict:
    """member.jl in a fresh sandboxed process under sb_g1.sh, then check_member. -> the check record."""
    g = G1_KEYS[mid]
    w = os.path.join(run, "w", hashlib.sha256(mid.encode()).hexdigest()[:16], "member")
    cmd = (H.JL, "--startup-file=no", "--history-file=no", G1_PROJECT, MEMBER_JL,
           f"{R7_SRC}/{M7.DOCS_REL}", w)
    with g1_launch():
        st, tail = H._timed_sb(w, T_MEMBER, cmd, log)
    binf, blk = os.path.join(w, g["tag"] + ".bin"), os.path.join(w, g["tag"] + ".member.txt")
    if st != "ok" or not os.path.exists(binf):
        want = M7.parse_member(open(g["member_txt"]).read())["coefficients sha256"]
        return {"status": M7.NOT_REACHED, "reason": MEMBER_NOT_CONSTRUCTED, "check": "environment (docs rebuild)",
                "run": st, "detail": tail[-300:], "member_sha256": want, "fresh_sha256": None}
    ftype = fstages = None
    if os.path.exists(blk):
        try:
            b = M7.parse_member(open(blk).read())
            ftype, fstages = b.get("type"), b.get("num_stages")
        except ValueError:
            pass
    chk = M7.check_member(g["member_txt"], open(binf, "rb").read(), ftype, fstages)
    if chk["status"] != M7.OK:      # the environment does not rebuild the frozen member: not the adapter's doing
        chk = dict(chk, reason=MEMBER_NOT_CONSTRUCTED, check="environment (docs rebuild)",
                   detail=f"the docs rebuild in this environment: {chk['reason']}")
    return chk


# ---------------------------------------------------------------- the adapter's member (2026-12-09 entry, item 3)

SEMI_WORDS = re.compile(r"\b(\w*Mesh\w*|DGSEM|DGMulti|solver|equations|\w*Equations\w*|initial_condition\w*|"
                        r"boundary_condition\w*|tspan|\w*Semidiscretization\w*|semidiscretize|semi|"
                        r"PairedExplicitRK\d|MEMBER|coordinates_m(?:in|ax)|initial_refinement_level|n_cells_max|"
                        r"polydeg|surface_flux|flux_\w+)\b")
SEMI_DIFF_NOTE = ("placeholder: the lines of the adapter and of the docs lines named in MEMBER.txt that mention the "
                  "mesh, solver, equations, initial condition, tspan, semi or the constructor, and a text diff of the "
                  "two; no semantic comparison")


def docs_line_numbers(member_text: str) -> list:
    """The line numbers of MEMBER.txt's "docs lines:" field (":92-93 (...), :99-118 (...)" -> 92, 93, 99, ..., 118)."""
    ln = next((x for x in member_text.splitlines() if x.startswith("docs lines:")), "")
    out = []
    for a, b in re.findall(r":(\d+)(?:-(\d+))?", ln):
        out += range(int(a), int(b or a) + 1)
    return out


def semi_diff(adapter_path: str, member_txt: str, docs_path: str | None = None) -> dict:
    """The `semi` construction diff placeholder of a member mismatch (for the report)."""
    docs_path = docs_path or os.path.join(R7_SRC, M7.DOCS_REL)

    def pick(lines, numbers):
        return [(n, lines[n - 1].rstrip()) for n in numbers
                if 0 < n <= len(lines) and SEMI_WORDS.search(lines[n - 1]) and not lines[n - 1].lstrip().startswith("#")]
    try:
        al = open(adapter_path, encoding="utf-8").read().splitlines()
        a = pick(al, range(1, len(al) + 1))
    except OSError as e:
        a, al = None, f"adapter not readable: {e}"
    try:
        dl = open(docs_path, encoding="utf-8").read().splitlines()
        d = pick(dl, docs_line_numbers(open(member_txt).read()))
    except OSError as e:
        d, dl = None, f"docs file not readable here: {e}"
    diff = None
    if a is not None and d is not None:
        diff = "\n".join(difflib.unified_diff([t.strip() for _, t in d], [t.strip() for _, t in a],
                                               "docs lines (MEMBER.txt)", "adapter", lineterm=""))
    return {"note": SEMI_DIFF_NOTE, "adapter_lines": a if a is not None else al,
            "docs_lines": d if d is not None else dl, "diff": diff}


def adapter_member_check(w: str, member_txt: str, adapter_path: str, docs_path: str | None = None) -> dict:
    """What run_probe_g1.jl wrote in the probe's work directory w, against MEMBER.txt -> {"status": OK | NOT REACHED |
    NOT READ, "reason", "member_sha256" (MEMBER.txt), "adapter_member_sha256", ...}."""
    want = M7.parse_member(open(member_txt).read())["coefficients sha256"]
    p = os.path.join(w, MEMBER_JSON)
    if not os.path.exists(p):
        return {"status": MEMBER_NOT_READ, "reason": "the probe process wrote no member record (the adapter did not "
                "load, or the process ended before)", "member_sha256": want}
    doc = json.load(open(p))
    if doc.get("schema") != MEMBER_SCHEMA:
        raise SystemExit(f"{p}: schema {doc.get('schema')!r}")
    mem = doc["member"]
    base = {"member_sha256": want, "adapter_member_sha256": mem.get("sha256"), "adapter_member_type": mem.get("type"),
            "adapter_member_num_stages": mem.get("num_stages")}
    if not mem.get("exposed"):
        return {"status": M7.NOT_REACHED, "reason": MEMBER_NOT_EXPOSED, **base}
    bp = os.path.join(w, MEMBER_BIN)
    got = open(bp, "rb").read() if os.path.exists(bp) else b""
    chk = M7.check_member(member_txt, got, mem.get("type"), mem.get("num_stages"))
    if chk["status"] != M7.OK or mem.get("sha256") != M7.sha256_bytes(got):
        extra = {}
        if mem.get("error"):
            extra["error"] = mem["error"]
        if chk.get("reason") not in (None, MEMBER_MISMATCH):
            extra["record"] = chk["reason"]
        return {"status": M7.NOT_REACHED, "reason": MEMBER_MISMATCH, **base, **extra,
                "semi_diff": semi_diff(adapter_path, member_txt, docs_path)}
    if doc.get("stage") != "traced":
        return {"status": MEMBER_NOT_READ, "reason": "the probe process stopped before the trace ended: member use "
                "not observed", **base}
    obs = doc.get("observed") or []
    bad = [o for o in obs if o.get("sha256") != want]
    steps = sum(o["calls"] for o in obs if o["site"] == "PERK_k1!")
    out = {**base, "observed": obs, "steps_observed": steps}
    if not obs or bad:
        detail = ("no PERK object observed during the probe's steps" if not obs else
                  f"{sum(o['calls'] for o in bad)} stage call(s) ran with a PERK object not hashing to MEMBER.txt")
        return {"status": M7.NOT_REACHED, "reason": MEMBER_NOT_USED, **out, "detail": detail}
    return {"status": M7.OK, **out}


def probe_work(run, mid, k) -> str:
    """harvest._probe_config's work directory of configuration k."""
    return os.path.join(run, "w", hashlib.sha256(mid.encode()).hexdigest()[:16], str(k))


def probe_config(run, mid, k, m, cfg, log):
    if not is_g1(mid):
        return H._probe_config(run, mid, k, m, cfg, log)
    g = G1_KEYS[mid]
    chk = member_step(run, mid, log)
    if chk["status"] != M7.OK:
        out = {"config": cfg["config"], "adapter": cfg["adapter"], "status": M7.NOT_REACHED,
               "reason": MEMBER_NOT_CONSTRUCTED, "member_sha256": chk["member_sha256"],
               "fresh_sha256": chk["fresh_sha256"], "member": chk}
        if "detail" in chk:
            out["detail"] = chk["detail"]
        return out
    w = probe_work(run, mid, k)
    for f in (MEMBER_JSON, MEMBER_BIN):           # never read a record of an earlier run
        if os.path.exists(os.path.join(w, f)):
            os.remove(os.path.join(w, f))
    with g1_launch(runner=True):
        res = H._probe_config(run, mid, k, m, cfg, log)
    mc = adapter_member_check(w, g["member_txt"], os.path.join(ROOT, cfg["adapter"]))
    if mc["status"] == M7.NOT_REACHED:
        return {"config": cfg["config"], "adapter": cfg["adapter"], "status": M7.NOT_REACHED,
                "reason": mc["reason"], "member_sha256": mc["member_sha256"], "fresh_sha256": chk["fresh_sha256"],
                "adapter_member_sha256": mc.get("adapter_member_sha256"), "member": chk, "member_channel": mc}
    res["member"] = chk
    res["member_channel"] = mc
    if mc["status"] == M7.OK:
        res["member_wording"] = f"for the member with sha256 {chk['member_sha256']}"
    return res


def probe_entry(run, e, env, log, root=ROOT):
    """run_r5.probe_entry for every key but the two G1 keys; for those, the same record with probe_config above."""
    if not is_g1(e["key"]):
        return R.probe_entry(run, e, env, log, root)
    rec = {"key": e["key"], "repo": e["repo"], "status": e["status"],
           "default_config": bool(e.get("default_config"))}
    if e["status"] != MF.READY:
        return rec
    ev = env.get(e["repo"], {"status": "FAILED", "reason": "no environment recorded"})
    if ev["status"] != "OK":
        rec["result"] = {"verdict": R.UNKNOWN, "cause": f"{R.NOT_RUN_ENV}: {ev.get('reason')}"}
        return rec
    path = os.path.join(root, e["adapter"])
    if R.sha256(path) != e["adapter_sha256"]:
        raise SystemExit(f"adapter hash differs from the manifest: {e['adapter']}")
    m = {"repo": e["repo"], "language": e["language"]}
    cfg = {"adapter": e["adapter"], "config": R.config_name(e, root)}
    rec["config"] = cfg["config"]
    res = probe_config(run, e["key"], 0, m, cfg, log)
    if res.get("status") == M7.NOT_REACHED:
        rec["status"] = not_reached_member(res["reason"])
        rec["member_check"] = res               # reason and the hashes; no verdict, no "result"
        return rec
    with g1_launch():
        rec["result"] = R4.probe_coverage(run, e["key"], 0, m, cfg, res, log)
    return rec


def outcome_of(rec):
    """run_r5.outcome_of, plus the member records (not reached, no verdict, the hashes)."""
    if is_not_reached_member(rec["status"]):
        mc = rec["member_check"]
        out = {"reached": False, "cause": not_reached_member(mc["reason"]),
               "member_sha256": mc["member_sha256"], "fresh_sha256": mc["fresh_sha256"]}
        if mc.get("adapter_member_sha256") is not None:
            out["adapter_member_sha256"] = mc["adapter_member_sha256"]
        return out
    out = R.outcome_of(rec)
    if is_g1(rec["key"]) and "result" in rec and "member_wording" in rec["result"]:
        out["member_wording"] = rec["result"]["member_wording"]
    return out
