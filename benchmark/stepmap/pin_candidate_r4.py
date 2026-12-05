"""Write benchmark/stepmap/PIN_CANDIDATE_R4.md: the s14 R4-(ii)/R4-(ii-b) re-pin candidate, i.e. the same file groups as
pin_candidate.py (round 3, whose PIN_CANDIDATE.md is pinned and is not overwritten) with the sha256 of each file as
committed at HEAD, and the files whose sha256 differs from PIN_CANDIDATE.md marked. Usage:
uv run python benchmark/stepmap/pin_candidate_r4.py. The team appends the re-pin line; this is only the candidate."""
import hashlib
import os
import re

import pin_candidate as P

OUT = os.path.join(P.HERE, "PIN_CANDIDATE_R4.md")


def round3():
    return dict(re.findall(r"^\| (\S+) \| ([0-9a-f]{64}) \|$", open(os.path.join(P.HERE, "PIN_CANDIDATE.md")).read(),
                           re.M))


def main():
    old = round3()
    out = ["# Round 4: s14 R4-(ii) and R4-(ii-b) re-pin candidate (2026-12-05)", "",
           "Candidate list for re-pinning the round-3 artifacts after the s14 R4-(ii) extension of the Julia probe's",
           "exact number type and the s14 R4-(ii-b) muladd on its form type (benchmark/stepmap/julia/StepProbe.jl),",
           "each with its 13.5 gate rerun under AMENDMENT C (out/harvest_gate_r4_ii/ and out/harvest_gate_r4_iib/:",
           "PASS). Same file groups as PIN_CANDIDATE.md (round 3, pinned, unchanged). It is",
           "NOT a PIN: the team appends the dated re-pin line to benchmark/ARTIFACT_PREREG.md. Each sha256 is of the",
           "file as committed at HEAD when this list was written; 'changed' marks a file whose sha256 differs from",
           "PIN_CANDIDATE.md, 'new' one it does not list. The 'new' files under adapters/harvest/ are the AMENDMENT D",
           "templates, instance files, manifest and reasons, added after the round-3 list and frozen by the adapter",
           "manifest and out/harvest_run/RUN_RECORD.json; R4-(ii) and R4-(ii-b) change none of them.",
           "Regenerate: `uv run python benchmark/stepmap/pin_candidate_r4.py` (it reads HEAD).", ""]
    seen, changed = set(), []
    for title, specs in P.GROUPS:
        paths = [p for s in specs for p in P.files(s) if p not in seen]
        if title.startswith("layer 2"):
            paths = []
        if not paths:
            continue
        out += [f"## {title}", "", "| file | sha256 | vs round 3 |", "|---|---|---|"]
        for p in paths:
            seen.add(p)
            h = hashlib.sha256(P._git("show", f"HEAD:{p}")).hexdigest()
            mark = "new" if p not in old else ("changed" if old[p] != h else "")
            if mark:
                changed.append((p, mark))
            out.append(f"| {p} | {h} | {mark} |")
        out.append("")
    gone = sorted(set(old) - seen)
    out += ["## Against round 3", ""]
    out += [f"- {mark}: `{p}`" for p, mark in changed] or ["- no file changed"]
    out += [f"- no longer listed: `{p}`" for p in gone]
    out.append("")
    with open(OUT, "w") as fh:
        fh.write("\n".join(out))
    return out


if __name__ == "__main__":
    print("\n".join(main()))
