"""The committed IMEX stage 3 ladder outputs match a rerun: benchmark/imex_s3/out/LADDER_PLAN.json/.md (exact; the plan
holds no float) and LADDER_run1.json/.md (timing fields removed; floats, if any, compared with same_up_to_float_noise,
never exactly). The full ladder rerun takes about 35 s on the 2-CPU VM, so it runs here in full. Every L2/L3
certificate is also re-checked by the independent ladder_recheck."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "imex_s3"))
sys.path.insert(0, str(ROOT / "benchmark" / "imex_s3" / "exploratory"))

import importlib.util  # noqa: E402


def _load(name, path):
    """Load by file path under a unique name: benchmark/ikraw/ladder.py is also a module called 'ladder'."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ladder = _load("imex_s3_ladder", ROOT / "benchmark" / "imex_s3" / "ladder.py")  # noqa: E402
import ladder_plan  # noqa: E402
import ladder_recheck  # noqa: E402
from dbm453_identities import same_up_to_float_noise  # noqa: E402
from order_output_before_failing_all import older_form  # noqa: E402  (tests/ helper)

PLAN = json.loads(ladder_plan.PLAN_JSON.read_text(encoding="utf-8"))
RUN = json.loads(ladder.RUN_JSON.read_text(encoding="utf-8"))


# physverify/irk_imex.py as the plan was made with it. On 2026-12-10 imex_order started listing every failing tree
# (certificate field failing_all, a count and the list appended to the reason; no verdict, first failing tree or
# residual moved), so that file's sha256 at HEAD is no longer the recorded one. The record keeps the plan-time sha;
# every other field of a rebuilt plan must still equal the stored one.
PLAN_IRK_IMEX_SHA256 = "aead0517cd8ee1c6723d60e03a00f9c03f0582189d2b21242dcf1a93ad3c2f66"
# physverify/rk_box.py and physverify/imex_box.py as the plan was made with them. On 2026-12-14/15 their per-verdict
# wall-clock limits (MAX_SECONDS = 120 s, IMEX_MAX_SECONDS = 60 s) became step budgets (MAX_STEPS = IMEX_MAX_STEPS =
# 2500; research/notes/box-step-budget.md), so a verdict no longer depends on machine load. No stored verdict or reason
# moved (crosscheck_rk, the ikraw ladder and the IMEX stage 2 reruns), and the rebuilt plan below is otherwise equal.
PLAN_RK_BOX_SHA256 = "b03820ac613ae019f6a5c9cd8e73ba35158f33f6c74376c5bee85353500b4547"
PLAN_IMEX_BOX_SHA256 = "caded8976b460e15bd7433fab2d0552d7ed1331b31998b484258371162ed7af8"
PLAN_TIME_SHA256 = {"irk_imex.py": PLAN_IRK_IMEX_SHA256, "rk_box.py": PLAN_RK_BOX_SHA256,
                    "imex_box.py": PLAN_IMEX_BOX_SHA256}


def test_plan_matches_a_rerun_exactly():
    new = ladder_plan.build()
    for name, sha in PLAN_TIME_SHA256.items():
        assert PLAN["record"]["modules_sha256"][name] == sha
        new["record"]["modules_sha256"][name] = sha
    assert new == PLAN
    assert ladder_plan.PLAN_MD.read_text(encoding="utf-8") == ladder_plan.render(PLAN)


def test_plan_dbm453_m_prime_is_10_and_no_stop():
    assert PLAN["stop"] == []
    for k in PLAN["keys"]:
        if k["scheme"] == "DBM453":
            assert k["u2"]["m_prime"] == 10 and k["L3"]["m_prime"] == 5
            assert len(k["L3"]["free"]) == 5 and len(k["L3"]["fixed"]) == 12


def test_plan_has_no_float():
    def walk(v):
        assert not isinstance(v, float)
        if isinstance(v, dict):
            for w in v.values():
                walk(w)
        elif isinstance(v, list):
            for w in v:
                walk(w)
    walk(PLAN)


def test_every_krawczyk_certificate_rechecks():
    n = 0
    for k in RUN["keys"]:
        for r in ("L2", "L3"):
            c = k["rungs"][r].get("certificate")
            if c:
                n += 1
                assert ladder_recheck.recheck(c) == (True, ""), (k["key"], r)
                assert k["rungs"][r]["cert_sha256"] == ladder.cert_sha(c)
            if k["rungs"][r]["verdict"].endswith("VERIFIED"):
                assert k["rungs"][r]["recheck"]["ok"]
    assert n >= 1


def test_run_md_renders_from_the_committed_json():
    assert ladder.RUN_MD.read_text(encoding="utf-8") == ladder.render(RUN)


def test_run_matches_a_rerun(monkeypatch):
    older_form(monkeypatch)       # the 2026-12-10 failing-tree list, checked and removed (run 1 predates it)
    new = ladder.build()
    for part in ("keys", "duplicates", "grades", "not_graded"):
        same_up_to_float_noise(ladder.clean(RUN[part]), ladder.clean(new[part]), f"$.{part}")
