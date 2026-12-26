"""Citing a Lean theorem in a check row: VERIFIED only on the kernel's word, read from the measured Lean store.

A hook that gives VERIFIED because a theorem of lean/PhysVerify/ covers the spec (courant.py's tvd_harten,
sw_lean.py's depth_positivity_exact) asks `kernel_checked(names, lean_file)`. Both guards must hold:

- the store: every name is in the registry citations of the measured Lean store the paper reads (the MAIN_STORE
  line of papers/scheme-claims/paper_numbers.py), `store["registry"]["citations"][name]`, with status "accepted",
  the standard axioms only (lean_backend.STD_AXIOMS), and the full name the file declares now. The measured run
  writes that block (papers/scheme-claims/measure_lean.py `registry`, then `ingest-registry`): Lean built the
  theorem and `#print axioms` listed what it rests on. That says the proof is complete, not that the statement
  means what the spec claims; the seam tests (e.g. tests/test_burgers_o2_seam.py) tie the statement to the
  checker.
- the text: the file declares every name and contains no sorry, admit or axiom. A cheap second guard; on its own
  it never gives VERIFIED.

Otherwise the hook reads UNKNOWN with the reason returned here (which name, which store).

Why a stale store cannot keep a row VERIFIED after an edit under lean/: the store's key hashes the lean/ tree
(measure_lean.KEY_PATHS), tests/test_paper_numbers.py (in the merge gate) requires MAIN_STORE's key to equal the
key of the code at hand, and `carry` refuses a changed lean/ tree or a changed list of cited names, so only a real
run, which re-runs the registry, can put a matching store on main (tests/test_lean_cite.py, the freshness test).

Each citing module exports `CITED`, every name its hooks may pass here; CITING lists those modules, and
measure_lean.citation_theorems() reads them to write the registry."""
from __future__ import annotations

import importlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CITING = ("physverify.schemes.courant", "physverify.schemes.sw_lean", "physverify.schemes.state_range",
          "physverify.schemes.euler_positivity", "physverify.schemes.maxwell_energy")

# The guarantee label of a row that is VERIFIED because a theorem of lean/PhysVerify/ covers the spec. It starts with
# "exact" like checks.EXACT, and no verdict or strength reads more of it than that (claims.strength reads the table).
CITED_EXACT = "exact (cited Lean theorem; its match to this spec is checked in Python, not in Lean)"

_DECL = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable)\s+)*(?:theorem|lemma)\s+"
                   r"([^\s:({\[]+)")
_UNSOUND = re.compile(r"\b(sorry|admit|axiom)\b")


def cited_names() -> tuple[str, ...]:
    """Every name a hook may cite: the CITED tuples of the CITING modules, in order, without repeats."""
    return tuple(dict.fromkeys(n for m in CITING for n in importlib.import_module(m).CITED))


def cited(row: dict) -> dict:
    """The VERIFIED row of a hook that cites a theorem, with the label that says so. A row of another status is as it was."""
    return {**row, "guarantee": CITED_EXACT} if row["status"] == "VERIFIED" else row


def declarations(text: str) -> dict[str, list[str]]:
    """Name as written after `theorem` or `lemma` (indented or not, after an attribute or a private, protected or
    noncomputable) -> the full names it is declared under, from the namespace/section/end nesting."""
    frames, out = [], {}
    for line in text.splitlines():
        if m := re.match(r"(?:noncomputable )?(namespace|section)\b ?(\S*)", line):
            frames.append((m[1], m[2]))
        elif m := re.match(r"end\b ?(\S*)", line):
            if frames and frames[-1][1] == m[1]:
                frames.pop()
        elif m := _DECL.match(line):
            out.setdefault(m[1], []).append(".".join([n for k, n in frames if k == "namespace"] + [m[1]]))
    return out


def _shown(lean_file: Path) -> str:
    return f"lean/PhysVerify/{lean_file.name}"


def text_problem(names, lean_file: Path) -> str | None:
    """Why the file does not plainly state the names (None if it does): it is missing, a name is not declared
    exactly once, or it contains sorry, admit or axiom."""
    if not lean_file.is_file():
        return f"{_shown(lean_file)} does not exist"
    src = lean_file.read_text()
    decl = declarations(src)
    missing = [x for x in names if x not in decl]
    if missing:
        return f"{_shown(lean_file)} declares no {', '.join(missing)}"
    twice = [x for x in names if len(decl[x]) > 1]
    if twice:
        return f"{_shown(lean_file)} declares {', '.join(twice)} more than once"
    if _UNSOUND.search(src):
        return f"{_shown(lean_file)} contains sorry, admit or axiom"
    return None


_cache: dict = {}


def _store_path() -> Path:
    """The measured store the paper reads: the MAIN_STORE line of papers/scheme-claims/paper_numbers.py."""
    from ..spec.convergence import store_path
    return store_path(ROOT)


def _store() -> tuple[str, dict | None]:
    """(the measured store's file name, its contents or None if it is missing), read once per file version."""
    p = _store_path()
    if not p.is_file():
        return p.name, None
    st = p.stat()
    k = (str(p), st.st_mtime_ns, st.st_size)
    if k not in _cache:
        _cache.clear()
        _cache[k] = json.loads(p.read_text())
    return p.name, _cache[k]


def store_problem(names, lean_file: Path) -> tuple[str, str | None]:
    """(the store's file name, why its registry citations do not show every name accepted under the full name the
    file declares, or None)."""
    from ..lean_backend import STD_AXIOMS
    name, store = _store()
    if store is None:
        return name, f"the measured Lean store {name} does not exist"
    cit = store.get("registry", {}).get("citations")
    if cit is None:
        return name, (f"{name} has no registry citations; a measured run writes them with measure_lean.py registry, "
                      "then ingest-registry")
    decl = declarations(lean_file.read_text())
    for x in names:
        e = cit.get(x)
        if e is None:
            return name, f"{x} is not in the registry citations of {name}"
        if e.get("status") != "accepted":
            return name, f"{x} is {e.get('status')!r}, not accepted, in the registry citations of {name}"
        if not isinstance(e.get("axioms"), list):
            return name, f"{x} has no list of axioms in the registry citations of {name}"
        if odd := sorted(set(e["axioms"]) - STD_AXIOMS):
            return name, f"{x} rests on {', '.join(odd)} in the registry citations of {name}"
        if [e.get("theorem")] != decl[x]:
            return name, (f"{name} cites {e.get('theorem')} for {x}; {_shown(lean_file)} declares "
                          f"{', '.join(decl[x])}")
    return name, None


def kernel_checked(names, lean_file: Path) -> tuple[str | None, str]:
    """(the store's file name, how) when the file states every name plainly and the measured store's registry
    holds each accepted under that full name with the standard axioms only; (None, why not) otherwise."""
    names = tuple(names)
    if why := text_problem(names, lean_file):
        return None, why
    store, why = store_problem(names, lean_file)
    if why:
        return None, why
    return store, (f"{_shown(lean_file)} declares {', '.join(names)} with no sorry, admit or axiom, and the registry "
                   f"of the measured Lean store {store} holds each accepted by the kernel on the standard axioms only")
