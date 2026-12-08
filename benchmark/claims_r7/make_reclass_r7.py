"""Regenerate benchmark/claims_r7/REPORT_RECLASS_R7.md and .json from the committed records, byte for byte.

  uv run python benchmark/claims_r7/make_reclass_r7.py          # write both files
  uv run python benchmark/claims_r7/make_reclass_r7.py --check  # exit 1 if either file differs from a rebuild

Inputs, all committed: the 23 claims of benchmark/claims_r6/REACH_BASELINE.json, the link-chain record
(LINK_CHAIN_R7.json, classified by link_chain_r7), and the 8 writer outputs writer_rhs/out/<method>/<a|b>/rhs_r7.json
decided by rhs_r7.decide, one method at a time with that method's input paths. The count-chain section
(report_reclass_r7.count_chain) also reads REACH_BASELINE.json's reclassified claims, benchmark/claims_r6/
REPORT_R6_M3.json, SCOPE_COMPILED_R7.md section 0 and the entries of PREREG_R7.md.

Before a method is decided, both sessions' clean-room manifests (rhs_r7.json.clean.json) are checked against
writer_rhs/inputs.json: the brief sha256, the set of input files with their sha256, and the manifest's output sha256
against the committed output. If any of these differs for either session, every claim of the method stays NOT REACHED
with the reason INPUTS_DIFFER (PREREG_R7.md item 2(a) is about sessions given the preregistered inputs).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import link_chain_r7 as L  # noqa: E402
import report_reclass_r7 as P  # noqa: E402
import rhs_r7 as R  # noqa: E402

OUT_DIR = os.path.join(R.WRITER_DIR, "out")
REPORT_MD = os.path.join(HERE, "REPORT_RECLASS_R7.md")
REPORT_JSON = os.path.join(HERE, "REPORT_RECLASS_R7.json")
INPUTS_DIFFER = "inputs differ from the preregistered set"
MANIFEST_SUFFIX = ".clean.json"


def _sha_file(path: str) -> str | None:
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def manifest_problems(method: str, session: str, inputs: dict, out_dir: str = OUT_DIR) -> list[str]:
    """Why one session's manifest does not match the preregistered inputs ([] = it matches)."""
    out = os.path.join(out_dir, method, session, "rhs_r7.json")
    path = out + MANIFEST_SUFFIX
    if not os.path.isfile(path):
        return ["manifest missing"]
    try:
        with open(path) as fh:
            man = json.load(fh)
    except (OSError, ValueError):
        return ["manifest is not JSON"]
    p = []
    if man.get("brief_sha256") != inputs["brief"]["sha256"]:
        p.append("brief sha256 differs")
    prefix = f"/work/{method}/"
    got = {}
    for f in man.get("files") or []:
        q = f.get("path", "")
        got[q[len(prefix):] if q.startswith(prefix) else q] = f.get("sha256")
    want = {f["path"]: f["sha256"] for f in inputs["methods"][method]["files"]}
    if got != want:
        n_miss, n_extra = len(set(want) - set(got)), len(set(got) - set(want))
        n_diff = sum(1 for k in want if k in got and got[k] != want[k])
        p.append(f"input files differ ({n_miss} missing, {n_extra} extra, {n_diff} with another sha256)")
    if man.get("output_sha256") != _sha_file(out):
        p.append("output sha256 differs from the committed output")
    return p


def decide_rows(inputs: dict | None = None, out_dir: str = OUT_DIR) -> list[dict]:
    """rhs_r7.decide on the committed outputs, one method at a time; a method whose manifests do not match the
    preregistered inputs keeps every claim NOT REACHED with INPUTS_DIFFER."""
    if inputs is None:
        with open(R.INPUTS) as fh:
            inputs = json.load(fh)
    rows = []
    for method in sorted(inputs["methods"]):
        m = inputs["methods"][method]
        bad = {s: manifest_problems(method, s, inputs, out_dir) for s in R.SESSIONS}
        outputs = R.load_session_outputs(out_dir, [method])
        got = R.decide({method: m["claims"]}, outputs, m["repo_paths"])
        if any(bad.values()):
            why = "; ".join(f"session {s}: " + ", ".join(v) for s, v in bad.items() if v)
            got = [dict(r, decision=R.KEPT, reason_kept=f"{INPUTS_DIFFER} ({why})") for r in got]
        rows += got
    return rows


def build_report(out_dir: str = OUT_DIR) -> tuple[str, str]:
    """-> (markdown, json) of the report, as written to REPORT_MD and REPORT_JSON."""
    rep = P.build(P.baseline_ids(), L.classify_all(L.load()), decide_rows(out_dir=out_dir))
    rep["count_chain"] = P.count_chain(rep)
    return P.render_md(rep), json.dumps(rep, indent=1, sort_keys=True) + "\n"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    md, js = build_report()
    if "--check" in argv:
        bad = []
        for path, text in ((REPORT_MD, md), (REPORT_JSON, js)):
            if not os.path.isfile(path) or open(path).read() != text:
                bad.append(os.path.relpath(path, R.ROOT))
        print("differs: " + ", ".join(bad) if bad else "REPORT_RECLASS_R7 is current")
        return 1 if bad else 0
    for path, text in ((REPORT_MD, md), (REPORT_JSON, js)):
        with open(path, "w") as fh:
            fh.write(text)
    print(f"wrote {os.path.relpath(REPORT_MD, R.ROOT)} and {os.path.relpath(REPORT_JSON, R.ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
