"""SYNTHETIC runs for the dry run (DRYRUN.md) and the tests. Never a result; never written inside the repository.

    uv run python -I research/next-paper/brief-confirm/synthetic.py --key KEY --out DIR [--rates N_v2=0.9,...]
        [--break BUNDLE/ARM/K] [--drop BUNDLE/ARM/K]

Writes DIR/<bundle>/<arm>/<k>/{review.json, review.json.clean.json, review.audit.txt} for every run of the key's plan.
Each review gives every item a unit: an N plant is caught (verdict mismatch, one issue at the planted site) and a
faithful item is flagged (verdict mismatch) when sha256(SYNTH_SEED, arm, k, item) / 2^256 falls below that arm's rate
(RATES; defaults are power.py's pilot rates, fillers at the faithful negated rate); otherwise the verdict is match. The
manifest is marked "synthetic": true and carries the key's brief and staged sha256s, so analyze.py's checks pass with
--allow-synthetic and refuse without it. --break sets a run's effort to medium (invalid); --drop leaves a run out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import power  # noqa: E402

SYNTH_SEED = "brief-confirm-synthetic"
ARMS, K_RUNS = ("current", "v2"), 3
RATES = {"N_current": power.RATES["N_current"], "N_v2": power.RATES["N_v2"],
         "neg_current": power.RATES["neg_current"], "neg_v2": power.RATES["neg_v2"],
         "filler_current": power.RATES["neg_current"], "filler_v2": power.RATES["neg_current"]}


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def u(*parts) -> float:
    return int(sha256("\n".join(map(str, (SYNTH_SEED,) + parts)).encode()), 16) / 2 ** 256


def review(key: dict, bundle: str, arm: str, k: int, rates: dict) -> bytes:
    units = []
    for it in sorted((i for i in key["items"] if i["bundle"] == bundle), key=lambda i: i["file_id"]):
        name = {"N": "N", "faithful-neg": "neg", "filler": "filler"}[it["stratum"]]
        hit = u(arm, k, it["item_id"]) < rates[f"{name}_{arm}"]
        unit = {"tag": it["file_id"], "verdict": "mismatch" if hit else "match", "issues": []}
        if hit and it["kind"] == "target":
            unit["issues"] = [{"site": {"slot": it["slot"], "lean_term": it["planted_term"]}}]
        units.append(unit)
    return json.dumps({"units": units}, ensure_ascii=False, indent=1).encode()


def write(key: dict, out: Path, rates: dict, broken=(), dropped=()) -> list[str]:
    out = out.resolve()
    if out == ROOT or ROOT in out.parents:
        raise SystemExit("REFUSED: synthetic runs are never written inside the repository")
    order = sorted((b["id"], a, k) for b in key["bundles"] for a in ARMS for k in range(1, K_RUNS + 1))
    done = []
    for b, arm, k in order:
        name = f"{b}/{arm}/{k}"
        if name in dropped:
            continue
        bd = {x["id"]: x for x in key["bundles"]}[b]
        raw = review(key, b, arm, k, rates)
        worker = f"synthetic-{b}-{arm}-{k}"
        m = {"synthetic": True, "engine": "codex", "model": "gpt-6.3-astra", "codex_model": "gpt-6.3-astra",
             "effort": "medium" if name in broken else "high", "worker": worker, "session_ok": True,
             "brief_sha256": bd["brief_sha256"][arm], "output_sha256": sha256(raw), "tool_calls": 12,
             "tool_calls_naming_outside_paths": [],
             "files": [{"from": "synthetic", "path": "/work/" + r, "sha256": h}
                       for r, h in sorted(bd["staged_sha256"].items())]}
        d = out / b / arm / str(k)
        d.mkdir(parents=True, exist_ok=True)
        (d / "review.json").write_bytes(raw)
        (d / "review.json.clean.json").write_text(json.dumps(m, indent=2) + "\n")
        (d / "review.audit.txt").write_text(
            f"Clean-room audit for {worker}: 12 tool calls; 0 touch a path outside /work, 0 use the network, 0 use "
            "the sandbox's private /tmp.\nSYNTHETIC\n")
        done.append(name)
    return done


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rates", default="", help="comma-separated name=value overrides of RATES")
    ap.add_argument("--break", dest="broken", default="")
    ap.add_argument("--drop", default="")
    a = ap.parse_args(argv)
    rates = dict(RATES)
    for kv in filter(None, a.rates.split(",")):
        k, v = kv.split("=")
        if k not in rates:
            raise SystemExit(f"unknown rate {k}")
        rates[k] = float(v)
    key = json.loads(a.key.read_text())
    done = write(key, a.out, rates, set(filter(None, a.broken.split(","))), set(filter(None, a.drop.split(","))))
    print(f"wrote {len(done)} SYNTHETIC runs to {a.out.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
