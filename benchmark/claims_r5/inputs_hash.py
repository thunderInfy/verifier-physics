"""Round 5 stage A inputs digest (benchmark/ARTIFACT_PREREG.md s15, STAGE A INPUTS line).

Prints, for the current tree, the sha256 of every hashed writer input and of the pinned stage B decision code, a
digest per docs bundle and one combined digest over the 26 bundles. Deterministic: no clock, no environment, no git.

Definitions (fixed by the STAGE A INPUTS line):
* file sha256: sha256 of the file's bytes.
* bundle digest: sha256 over the sorted lines "<relative path>\\0<file sha256>\\n", one per file under
  docs/<owner>__<name>/ (every file, MANIFEST.json included; relative paths in POSIX form, sorted as str).
* combined digest: sha256 over the lines "<owner>/<name>\\0<bundle digest>\\n" in REPOS.md table order (26 lines).
Only the 26 bundles REPOS.md lists count; dev/docs/ (dev bundles, outside the population) is never read.

Usage: python3 benchmark/claims_r5/inputs_hash.py           # print the report
       python3 benchmark/claims_r5/inputs_hash.py --write   # (re)write INPUTS_R5.txt, the 26 bundle digests
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Writer inputs: a change after the STAGE A INPUTS line voids the writers already run.
WRITER_INPUTS = ("WRITER_BRIEF.md", "REPOS.md", "make_docs.py", "check_evidence.py", "claims_v0.py", "run_writers.sh")
# Stage B decision code, pinned before any claim exists; ../stepmap/report_r4.py holds the R4-(i) DATA closed name
# list and the Wilson code that resolve/domain/verdict_r5 import, so it is pinned with them.
DECISION_CODE = ("resolve.py", "domain.py", "tableaux_r5.py", "verdict_r5.py", "../stepmap/report_r4.py")

INPUTS_TXT = "INPUTS_R5.txt"
_ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|\s]+/[^|\s]+)\s*\|")


def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def repos(r5: Path = HERE) -> list[str]:
    """owner/name in REPOS.md table order."""
    rows = [_ROW.match(ln) for ln in (r5 / "REPOS.md").read_text(encoding="utf-8").splitlines()]
    out = [m.group(2) for m in rows if m]
    if [int(m.group(1)) for m in rows if m] != list(range(1, len(out) + 1)):
        raise ValueError("REPOS.md table rows are not numbered 1..n")
    return out


def bundle_dir(repo: str, r5: Path = HERE) -> Path:
    return r5 / "docs" / repo.replace("/", "__")


def bundle_digest(d: Path) -> str:
    if not d.is_dir():
        raise FileNotFoundError(f"no bundle at {d}")
    lines = sorted(f"{p.relative_to(d).as_posix()}\0{file_sha(p)}\n" for p in d.rglob("*") if p.is_file())
    if not lines:
        raise ValueError(f"empty bundle {d}")
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def combined_digest(pairs: list[tuple[str, str]]) -> str:
    return hashlib.sha256("".join(f"{r}\0{h}\n" for r, h in pairs).encode("utf-8")).hexdigest()


def compute(r5: Path = HERE) -> dict:
    rs = repos(r5)
    bundles = [(r, bundle_digest(bundle_dir(r, r5))) for r in rs]
    return {"writer_inputs": {n: file_sha(r5 / n) for n in WRITER_INPUTS},
            "decision_code": {n: file_sha(r5 / n) for n in DECISION_CODE},
            "bundles": bundles,
            "combined": combined_digest(bundles)}


def render_inputs_txt(res: dict) -> str:
    out = ["# Round 5 stage A: per-bundle digests (benchmark/claims_r5/inputs_hash.py; ARTIFACT_PREREG.md s15,",
           "# STAGE A INPUTS line). bundle digest = sha256 over sorted '<relative path>\\0<file sha256>\\n' lines,",
           "# every file of docs/<owner>__<name>/ incl. MANIFEST.json; combined = sha256 over",
           "# '<owner>/<name>\\0<bundle digest>\\n' in REPOS.md order. dev/docs/ is not included.",
           f"# {len(res['bundles'])} bundles"]
    out += [f"{i} {r} {h}" for i, (r, h) in enumerate(res["bundles"], 1)]
    out.append(f"combined {res['combined']}")
    return "\n".join(out) + "\n"


def render_report(res: dict, r5: Path = HERE) -> str:
    out = ["writer inputs (benchmark/claims_r5/):"]
    out += [f"  {n} {h}" for n, h in res["writer_inputs"].items()]
    out.append("stage B decision code (benchmark/claims_r5/):")
    out += [f"  {n} {h}" for n, h in res["decision_code"].items()]
    out.append("bundles (REPOS.md order):")
    out += [f"  {i} {r} {h}" for i, (r, h) in enumerate(res["bundles"], 1)]
    out.append(f"combined {res['combined']}")
    txt = r5 / INPUTS_TXT
    if txt.exists():
        same = txt.read_text(encoding="utf-8") == render_inputs_txt(res)
        out.append(f"{INPUTS_TXT} {file_sha(txt)} ({'matches' if same else 'DIFFERS from'} this tree)")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    res = compute()
    if argv[1:] == ["--write"]:
        (HERE / INPUTS_TXT).write_text(render_inputs_txt(res), encoding="utf-8")
    elif argv[1:]:
        print(__doc__, file=sys.stderr)
        return 2
    print(render_report(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
