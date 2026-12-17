"""B0, the naive normalise-and-diff floor of the seeded-referee study (README.md here defines it and gives its sha256).

python3 -I b0.py BUNDLE --reference REFDIR [--out FILE]

For each BUNDLE/bundles/x/statements/<tag>.lean (in tag order) it reads the part-1 statement definitions of the
statement and of REFDIR/<tag>.lean with b1.py's reader (`read_file`, imported: the header is stripped, nothing else is
cleaned), each with its role (1 = `<name>_statement`, 2 = `<name>_statement_2`), and:
  B0-3  match iff both sides have the same roles and, role by role, normalise(statement) == normalise(reference),
        else mismatch (`normalise` is probe/key.py's);
  B0-4  on a mismatch, at most one issue, from the first role on both sides whose normalised texts differ: slot
        `negation` if exactly one of the two begins with `¬`; otherwise key.site(normalised reference, normalised
        statement), whose slot and planted_term become the issue's slot and lean_term. If site raises one of the
        key's declared failures (an edit spanning two parts, an unparseable text), or every shared role is equal, the
        unit is a mismatch with no issue and the reason in `notes`. Any other exception stops the run.
The output is b1.py's JSON, byte for byte the same layout, so scoring/score_items.py reads it unchanged. B0 is
model-free and deterministic.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SR = HERE.parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


K = _load("sr_b0_probe_key", SR / "probe" / "key.py")
B1 = _load("sr_b0_b1_reader", SR / "b1" / "author" / "b1.py")

# B0-4: the declared failures of key.site and of the parsers it uses (leanterm, structure), and nothing else. Any
# other exception is a bug and stops the run. An unparseable text raises T.ParseError (tests/test_seeded_b0.py).
SITE_FAILURES = (K.SiteError, K.T.ParseError, K.T.Undecidable, K.S.StructureError, K.S.PolarityError)

# b1.py's read_file, verbatim (its header split, part-1 section and definition regex), with one change: the `_2`
# suffix is a group, so each definition's role is known. read_file returns the texts only.
DEF_RE = re.compile(r"(?m)^[ \t]*def\s+[^\s:]+_statement(_2)?\s*:\s*Prop\s*:=\s*([^\r\n]+)")
ROLE_NAME = {1: "first", 2: "second"}


def read_roles(path: Path) -> tuple[str, dict[int, str]]:
    """(kind, {role: text}) of a statement file: b1's read_file (its errors, kind and texts), the roles from DEF_RE on
    the same section. Two definitions of the same role raise B1.Unknown, like any file read_file rejects."""
    kind, texts = B1.read_file(path)
    _header, _sep, rest = path.read_text(encoding="utf-8").partition("-/")
    section = re.split(r"(?m)^\s*--\s*2\.", rest, maxsplit=1)[0]
    found = [(2 if m[1] else 1, m[2].strip()) for m in DEF_RE.finditer(section)]
    assert [t for _, t in found] == texts, path    # the same definitions as read_file's, in the same order
    roles = dict(found)
    if len(roles) != len(found):
        raise B1.Unknown("Two statement definitions of the same role in part 1.")
    return kind, roles


def issue(slot: str, term: str, what: str) -> dict:
    return {"part": "meaning", "severity": "wrong claim", "what": what, "spec_quote": "", "lean_quote": "",
            "site": {"slot": slot, "lean_term": term}}


def compare(statement: str, reference: str) -> tuple[str, list[dict], str]:
    """(verdict, issues, notes) for one definition against its reference definition: B0-3 and B0-4 on one pair."""
    ns, nr = K.normalise(statement), K.normalise(reference)
    if ns == nr:
        return "match", [], ""
    if ns.startswith("¬") != nr.startswith("¬"):
        return "mismatch", [issue("negation", ns, "The leading ¬ differs from the reference's.")], ""
    try:
        st = K.site(nr, ns)
    except SITE_FAILURES as exc:  # B0-4: a declared failure of the key, the unit has no issue
        return "mismatch", [], f"No site: {type(exc).__name__}: {str(exc)[:200]}"
    return "mismatch", [issue(st["slot"], st["planted_term"], "The statement differs from the reference here.")], ""


def compare_roles(statement: dict[int, str], reference: dict[int, str]) -> tuple[str, list[dict], str]:
    """B0-3 and B0-4 on the whole of part 1: definitions paired by role ({role: text} on each side)."""
    shared = sorted(set(statement) & set(reference))
    for role in shared:
        verdict, issues, notes = compare(statement[role], reference[role])
        if verdict == "mismatch":
            if role == 2:
                notes = "Located in the second statement definition." + (f" {notes}" if notes else "")
            return verdict, issues, notes
    if set(statement) == set(reference):
        return "match", [], ""
    only = [f"The statement has a {ROLE_NAME[r]} definition the reference lacks."
            for r in sorted(set(statement) - set(reference))]
    only += [f"The reference has a {ROLE_NAME[r]} definition the statement lacks."
             for r in sorted(set(reference) - set(statement))]
    return "mismatch", [], " ".join(only) + (" The shared definitions are equal." if shared else "")


def review(path: Path, refdir: Path) -> dict:
    tag = path.stem
    ref = refdir / path.name
    if not ref.is_file():
        raise SystemExit(f"no reference file {ref}")
    ref_kind, refs = read_roles(ref)            # an unreadable reference is the study's error: stop
    try:
        kind, texts = read_roles(path)
    except B1.Unknown as exc:
        verdict, issues, notes = "mismatch", [], f"No statement read: {exc}"
        kind = ref_kind
    else:
        verdict, issues, notes = compare_roles(texts, refs)
    return {"tag": tag, "spec": f"common/specs/{tag}.json", "kind": kind, "encoding": verdict, "meaning": verdict,
            "verdict": verdict, "issues": issues, "notes": notes}


def main() -> int:
    ap = argparse.ArgumentParser(description="B0: normalise-and-diff each statement against its reference.")
    ap.add_argument("bundle", metavar="BUNDLE", type=Path)
    ap.add_argument("--reference", metavar="REFDIR", type=Path, required=True)
    ap.add_argument("--out", metavar="FILE", type=Path)
    a = ap.parse_args()
    paths = sorted((a.bundle / "bundles/x/statements").glob("*.lean"), key=lambda p: p.stem)
    units = [review(p, a.reference) for p in paths]
    out = (json.dumps({"units": units, "overall_notes": []}, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if a.out:
        a.out.write_bytes(out)
    else:
        sys.stdout.buffer.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
