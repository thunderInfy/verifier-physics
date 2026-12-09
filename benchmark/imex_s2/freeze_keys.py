"""Freeze the claim keys of IMEX stage 2 (benchmark/imex_s2/frozen_keys.json).

Input: benchmark/adapters_r5/QUEUE.json, the committed stage B queue. Its `no_adapter` list holds every stage B
OUT OF DOMAIN claim with its reported 15.A5 reason code (benchmark/claims_r5/domain.py). The frozen population is
every claim whose reported code is `implicit` or `imex_implicit_part` (the brief's `imex_implicit`). Only the key,
the repository and the code are read: no claim text, function, outcome or verdict.

Language class: per repository, from LANGUAGE below (a fixed table, not derived). It names the language of the code
that implements the time stepping the claims are about. It is not the REPOS.md class: code_saturne, moose, adflow,
anuga_core and pyGIMLi are 'in-scope' there because they have Python step-map candidates, but the solvers of the
first three are C / C++ / Fortran, and anuga_core's operators are Python with C kernels.

in_stage2 is false for 'compiled' (own later round, with the compiled spike) and for 'mixed' (anuga_core: the
claim's operator calls a C kernel; own later round with anuga). Everything else is a stage 2 candidate.

    uv run python benchmark/imex_s2/freeze_keys.py           # rewrite frozen_keys.json
    uv run python benchmark/imex_s2/freeze_keys.py --check   # exit 1 if frozen_keys.json differs
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
QUEUE = ROOT / "benchmark" / "adapters_r5" / "QUEUE.json"
OUT = HERE / "frozen_keys.json"

TAGS = {"implicit": "implicit", "imex_implicit_part": "imex_implicit"}

LANGUAGE = {
    "CliMA/ClimaTimeSteppers.jl": "julia",
    "mberto79/XCALibre.jl": "julia",
    "sintefmath/Jutul.jl": "julia",
    "vavrines/Kinetic.jl": "julia",
    "WIAS-PDELib/VoronoiFVM.jl": "julia",
    "gimli-org/pyGIMLi": "python",
    "GeoscienceAustralia/anuga_core": "mixed",
    "code-saturne/code_saturne": "compiled",
    "cselab/aphros": "compiled",
    "flexi-framework/flexi": "compiled",
    "idaholab/moose": "compiled",
    "mdolab/adflow": "compiled",
}

OUT_REASON = {
    "compiled": "compiled C/C++/Fortran source: own later round (compiled spike)",
    "mixed": "Python operator over a C kernel: own later round",
}


def _key_order(key: str):
    repo, _, idx = key.rpartition("#")
    return (repo.lower(), int(idx))


def build() -> str:
    queue_bytes = QUEUE.read_bytes()
    queue = json.loads(queue_bytes)
    rows = []
    for claim in queue["no_adapter"]:
        code = claim["reason"].removeprefix("OUT OF DOMAIN: ")
        if code not in TAGS:
            continue
        lang = LANGUAGE[claim["repo"]]
        row = {"key": claim["claim_key"], "repo": claim["repo"], "tag": TAGS[code], "language": lang,
               "in_stage2": lang not in OUT_REASON}
        if lang in OUT_REASON:
            row["out_reason"] = OUT_REASON[lang]
        rows.append(row)
    rows.sort(key=lambda r: _key_order(r["key"]))
    counts = {
        "frozen": len(rows),
        "by_tag": {t: sum(r["tag"] == t for r in rows) for t in sorted(set(TAGS.values()))},
        "by_language": {l: sum(r["language"] == l for r in rows) for l in sorted(set(LANGUAGE.values()))},
        "in_stage2": sum(r["in_stage2"] for r in rows),
        "out": sum(not r["in_stage2"] for r in rows),
        "by_repo": {repo: {"n": sum(r["repo"] == repo for r in rows),
                           "in_stage2": sum(r["repo"] == repo and r["in_stage2"] for r in rows)}
                    for repo in sorted({r["repo"] for r in rows}, key=str.lower)},
    }
    doc = {
        "what": "IMEX stage 2 frozen claim keys (benchmark/imex_s2/freeze_keys.py)",
        "source": {"path": "benchmark/adapters_r5/QUEUE.json",
                   "sha256": hashlib.sha256(queue_bytes).hexdigest(),
                   "rule": "no_adapter claims whose reported 15.A5 code is implicit or imex_implicit_part"},
        "counts": counts,
        "keys": rows,
    }
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def main(argv) -> int:
    text = build()
    if "--check" in argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("frozen_keys.json is current" if ok else "frozen_keys.json differs from freeze_keys.py output")
        return 0 if ok else 1
    OUT.write_text(text, encoding="utf-8")
    print(OUT, hashlib.sha256(text.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
