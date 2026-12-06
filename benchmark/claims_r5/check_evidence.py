"""Round 5 stage A (benchmark/ARTIFACT_PREREG.md s15, 15.A1): check a claim's doc_evidence against its docs bundle.

check_evidence(claim_dict, bundle_dir) -> list of problems (strings; empty = every evidence item checks out).

For each item of claim_dict["doc_evidence"] ({"file", "lines": [first, last], "quote", ...}; other keys, such as
"fields", are the loader's business and are not read here):
  - file: a relative path inside bundle_dir (no absolute path, no '..'), an existing regular file, not MANIFEST.json;
  - lines: two integers, 1 <= first <= last <= the number of lines of that file;
  - quote: a string of 1 to 200 characters that occurs verbatim in lines first..last of the file, after
    whitespace normalisation (every run of whitespace, line ends included, becomes one space, both sides stripped).
Nothing else is checked (schema, field tracing, resolution and agreement are other modules). Pure: reads files, writes
nothing, no side effects on import. Each problem starts with 'doc_evidence[k]: ' and names its kind.
"""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

QUOTE_MAX = 200
NOT_EVIDENCE = ("MANIFEST.json",)

# problem kinds (the first words after 'doc_evidence[k]: ')
NOT_A_LIST = "doc_evidence is not a list"
NOT_AN_OBJECT = "not an object"
BAD_FILE = "bad file"
NO_FILE = "file not in bundle"
BAD_LINES = "bad line range"
LINES_OUT = "line range outside file"
BAD_QUOTE = "bad quote"
QUOTE_TOO_LONG = "quote longer than 200 characters"
QUOTE_NOT_FOUND = "quote not found in lines"


def normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _read_lines(path: Path) -> list[str]:
    b = path.read_bytes()
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        t = b.decode("latin-1")
    return t.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def check_evidence(claim_dict, bundle_dir) -> list[str]:
    ev = claim_dict.get("doc_evidence") if isinstance(claim_dict, dict) else None
    if not isinstance(ev, list):
        return [NOT_A_LIST]
    root = Path(bundle_dir)
    problems = []
    for k, item in enumerate(ev):
        tag = f"doc_evidence[{k}]: "
        if not isinstance(item, dict):
            problems.append(tag + NOT_AN_OBJECT)
            continue
        f = item.get("file")
        if not isinstance(f, str) or not f.strip():
            problems.append(tag + f"{BAD_FILE}: {f!r}")
            continue
        pp = PurePosixPath(f)
        if pp.is_absolute() or ".." in pp.parts or "\\" in f or pp.name in NOT_EVIDENCE:
            problems.append(tag + f"{BAD_FILE}: {f!r}")
            continue
        path = root / pp
        if not path.is_file():
            problems.append(tag + f"{NO_FILE}: {f!r}")
            continue
        ln = item.get("lines")
        if not (isinstance(ln, list) and len(ln) == 2 and all(type(x) is int for x in ln) and 1 <= ln[0] <= ln[1]):
            problems.append(tag + f"{BAD_LINES}: {ln!r}")
            continue
        lines = _read_lines(path)
        n = len(lines) - (1 if lines and lines[-1] == "" else 0)
        if ln[1] > n:
            problems.append(tag + f"{LINES_OUT}: {ln!r}, {f} has {n} lines")
            continue
        q = item.get("quote")
        if not isinstance(q, str) or not normalise(q):
            problems.append(tag + f"{BAD_QUOTE}: {q!r}")
            continue
        if len(q) > QUOTE_MAX:
            problems.append(tag + f"{QUOTE_TOO_LONG} ({len(q)})")
            continue
        if normalise(q) not in normalise("\n".join(lines[ln[0] - 1:ln[1]])):
            problems.append(tag + f"{QUOTE_NOT_FOUND} {ln[0]}-{ln[1]} of {f}: {q!r}")
    return problems
