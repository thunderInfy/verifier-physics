"""Round 7, G1 probe plumbing (PREREG_R7.md, entry "Round 7, G1", item 4): the per-key launch override for
trixi-framework/Trixi.jl #0 and #1, and the fail-closed member check before any scoring.

harvest.py (`_probe_config`, `_timed_sb`) and benchmark/stepmap/sb.sh are pinned (PIN R5 ADAPTER TOOLING,
PIN_CANDIDATE.md) and are not edited. The override is a wrapper:

  probe_config(run, mid, k, m, cfg, log)
      any key not in G1_KEYS: exactly harvest._probe_config(run, mid, k, m, cfg, log), nothing around it.
      a G1 key: (1) the member step: member.jl (the docs constructor call, evaluated from the tutorial's own lines) in
      a fresh process under sb_g1.sh, then member_r7.check_member against the key's MEMBER.txt. Not OK -> a record
      with status NOT REACHED, reason "member mismatch" (or "member not constructed"), both hashes, and no verdict;
      the probe does not run. (2) OK -> harvest._probe_config unchanged, inside `g1_launch()`: every sandboxed call
      runs under sb_g1.sh (depot <work>/depot:<r7>/depot:/tmp/w0708/depot, OPENBLAS_NUM_THREADS=1,
      JULIA_NUM_THREADS=1) with --project=<r7>/jl in place of the harvest project, and a raise site in the r7 source
      tree is read as a repository site. The record gets the member sha256 and the verdict wording "for the member
      with sha256 ...".
  probe_entry(run, e, env, log)
      run_r5.probe_entry for every other key (the same function object is called); for a G1 key the same steps with
      probe_config above, then harvest_r4.probe_coverage inside the same override.
  launch_config(run, mid, k, m, cfg)
      the first sandboxed call a configuration makes, as harvest builds it (captured, nothing runs), with the G1
      override applied for a G1 key. Used by the tests to show every other key's launch is unchanged.

What the member check proves: the member constructed from the docs call in the pinned environment of the probe run
has the frozen coefficient bytes. It is a separate process from the probe; it does not read the adapter's object.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import os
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
NOT_REACHED_MEMBER = "NOT REACHED (member mismatch)"


def is_g1(mid: str) -> bool:
    return mid in G1_KEYS


def g1_cmd(cmd) -> tuple:
    """A sandboxed command with the harvest Trixi project replaced by the round 7 project (exactly one argument)."""
    cmd = tuple(map(str, cmd))
    if cmd.count(HARVEST_PROJECT) > 1:
        raise SystemExit(f"G1 override: {HARVEST_PROJECT} given more than once")
    return tuple(G1_PROJECT if c == HARVEST_PROJECT else c for c in cmd)


def g1_repo_site(site, repo, _orig=None):
    """harvest.repo_site, plus the round 7 source tree (the r7 project develops Trixi from R7_SRC)."""
    if site and repo == REPO and str(site).startswith(R7_SRC + "/"):
        return str(site)[len(R7_SRC) + 1:]
    return (_orig or H.repo_site)(site, repo)


@contextlib.contextmanager
def g1_launch():
    """For the duration: harvest's sandbox is sb_g1.sh, its Trixi --project is the round 7 project, and r7 raise
    sites map to repository paths. Everything is restored on exit (also on an exception)."""
    sb, timed, site = H.SB, H._timed_sb, H.repo_site
    H.SB = SB_G1

    def _timed(wdir, timeout, cmd, log):
        return timed(wdir, timeout, g1_cmd(cmd), log)

    H._timed_sb = _timed
    H.repo_site = lambda s, r: g1_repo_site(s, r, site)
    try:
        yield
    finally:
        H.SB, H._timed_sb, H.repo_site = sb, timed, site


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
        with (g1_launch() if is_g1(mid) else contextlib.nullcontext()):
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
        return {"status": M7.NOT_REACHED, "reason": MEMBER_NOT_CONSTRUCTED, "run": st, "detail": tail[-300:],
                "member_sha256": want, "fresh_sha256": None}
    ftype = fstages = None
    if os.path.exists(blk):
        try:
            b = M7.parse_member(open(blk).read())
            ftype, fstages = b.get("type"), b.get("num_stages")
        except ValueError:
            pass
    return M7.check_member(g["member_txt"], open(binf, "rb").read(), ftype, fstages)


def probe_config(run, mid, k, m, cfg, log):
    if not is_g1(mid):
        return H._probe_config(run, mid, k, m, cfg, log)
    chk = member_step(run, mid, log)
    if chk["status"] != M7.OK:
        return {"config": cfg["config"], "adapter": cfg["adapter"], "status": M7.NOT_REACHED,
                "reason": chk["reason"], "member_sha256": chk["member_sha256"], "fresh_sha256": chk["fresh_sha256"],
                **({"detail": chk["detail"]} if "detail" in chk else {})}
    with g1_launch():
        res = H._probe_config(run, mid, k, m, cfg, log)
    res["member"] = chk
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
        rec["status"] = NOT_REACHED_MEMBER
        rec["member_check"] = res               # reason and both hashes; no verdict, no "result"
        return rec
    with g1_launch():
        rec["result"] = R4.probe_coverage(run, e["key"], 0, m, cfg, res, log)
    return rec


def outcome_of(rec):
    """run_r5.outcome_of, plus the member-mismatch record (not reached, no verdict, both hashes)."""
    if rec["status"] == NOT_REACHED_MEMBER:
        mc = rec["member_check"]
        return {"reached": False, "cause": f"{M7.NOT_REACHED} ({mc['reason']})",
                "member_sha256": mc["member_sha256"], "fresh_sha256": mc["fresh_sha256"]}
    out = R.outcome_of(rec)
    if is_g1(rec["key"]) and "result" in rec and "member_wording" in rec["result"]:
        out["member_wording"] = rec["result"]["member_wording"]
    return out
