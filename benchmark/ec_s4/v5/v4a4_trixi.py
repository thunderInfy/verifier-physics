"""v5 S2b (prereg 20261212T120849Z part 9 (i)): v4+A4 (overload_a4.check_key, which runs v4 with A1, A2, A7 and
then A4) on the 13 in-stage Trixi keys, reading S, on the run-14 clone tree, for the comparison with v5's verdicts.
No v4+A4 record of these keys existed before this entry. One key per fresh process (-I), as run14.py does.

    uv run python -I benchmark/ec_s4/v5/v4a4_trixi.py one <key_id>     # one key, JSON on stdout
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
KEYS_JSON = EC / "keys" / "KEYS.json"
CLONE = Path("/home/quetictech/office-persist/structure_grep_clones/trixi-framework__Trixi.jl")
CLONE_COMMIT = "bf8b8f74d37311527e0cd5a83a212543689bb077"      # run14.py's CLONE_COMMIT
DIRECTION = {"integer orientation": "orientation", "normal vector": "normal"}
TIMEOUT = 20 * 60


def in_stage() -> list[dict]:
    return [k for k in json.loads(KEYS_JSON.read_text())["keys"] if k.get("status") == "in"]


def v5_id(k: dict) -> str:
    return f"{Path(k['path']).stem}:L{k['line']}:{k['name']}"


def available() -> str | None:
    if not (CLONE / "src").is_dir():
        return f"no clone at {CLONE}"
    head = subprocess.run(["git", "-C", str(CLONE), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    if head.strip() != CLONE_COMMIT:
        return f"clone HEAD {head.strip()[:12]} is not {CLONE_COMMIT[:12]}"
    return None


def one(key_id: str) -> dict:
    sys.path.insert(0, str(EC / "v4"))
    import v4_env  # noqa: F401, PLC0415
    import overload_a4 as A4  # noqa: PLC0415
    k = next(x for x in in_stage() if v5_id(x) == key_id)
    files = {str(p.relative_to(CLONE)): p.read_text(encoding="utf-8", errors="replace")
             for p in sorted((CLONE / "src").rglob("*.jl"))}
    r = A4.check_key(files, k["path"], k["system"], line=k["line"], name=k["name"], reading="S",
                     direction=DIRECTION[k["direction"]], key_id=k["key_id"])
    a4 = r.get("a4") or {}
    return {"key": key_id, "verdict": r["verdict"], "reason": r["reason"], "tags": r.get("tags"),
            "a4_state": a4.get("state"), "a4_why": a4.get("why") or a4.get("reason"),
            "a4_refusals": [str(x)[:300] for x in (a4.get("refusals") or [])][:10],
            "label": [h["hypothesis"] for h in a4.get("label") or []]}


def run_all() -> dict:
    why = available()
    if why:
        return {"skipped": why}
    out = {}
    for k in in_stage():
        kid = v5_id(k)
        try:
            cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "one", kid],
                                capture_output=True, text=True, timeout=TIMEOUT)
            out[kid] = json.loads(cp.stdout) if cp.returncode == 0 else {
                "key": kid, "verdict": "CRASH", "reason": cp.stderr[-500:]}
        except subprocess.TimeoutExpired:
            out[kid] = {"key": kid, "verdict": "TIMEOUT", "reason": f"no result after {TIMEOUT} s"}
    return out


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "one":
        print(json.dumps(one(sys.argv[2]), sort_keys=True))
    else:
        print(json.dumps(run_all(), indent=1, sort_keys=True))
