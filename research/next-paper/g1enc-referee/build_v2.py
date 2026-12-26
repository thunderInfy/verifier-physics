"""Build the v2 referee bundle of the G1-enc statements: the same 24 units as v1 (stage.py), with nothing that says
whether a statement has a proof and nothing that gives the spec author's answer.

Usage:
  uv run python research/next-paper/g1enc-referee/build_v2.py           # write v2/prompt.md, v2/common/, v2/bundles/b0/
  uv run python research/next-paper/g1enc-referee/build_v2.py --check   # exit 1 if any of those differ from what it
                                                                        # would write, a bundle's files.txt is wrong,
                                                                        # a bundle is over SIZE_LIMIT, or the scan of
                                                                        # referee-visible files finds a forbidden token

Inputs: v1 (units.json and the part-1 text of each v1 statement file, which must equal the writer's statement on this
commit) and the repository (benchmark specs, lean/PhysVerify sources, physverify/ for the quoted excerpts).
Bundles b1..b4 (with seeded mutants) are written by mutate.py, which uses `load_units`, `compose` and `render` from
here, so originals and mutants are printed by the same code.

What changes against v1 (the three ways v1 showed the answer):
  1. statement files: no "accepted by Lean as theorem cert_i (status ...; axioms ...)" line, part 1 is "the certificate
     statement", part 3 "the claim as the meaning theorem states it". Parts 2-4 as in v1.
  2. lib/: every `theorem`/`lemma` body replaced by `:= by sorry` and every comment removed (comments in the library
     say which certificates are the positive ones). Definitions are kept whole.
  3. specs/: the keys `true`, `expect` and `why` are dropped from every object (`redact_spec`); everything else and the
     key order are kept. The original and redacted sha256 of each spec are listed in v2/MANIFEST.json and README.md.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

V2 = HERE / "v2"
COMMON = V2 / "common"
BUNDLES = V2 / "bundles"
REL = "research/next-paper/g1enc-referee"
SIZE_LIMIT = 300_000          # bytes per bundle (files.txt contents + the brief)

PROOFS_NOTE = ("Every proof in every file of this bundle was removed on purpose and replaced by `sorry`, and every "
               "comment was removed from the Lean library. Nothing in the bundle says whether any statement has a "
               "proof; that is not the question.")

# the forbidden-token scan: case-sensitive substrings
FORBIDDEN = ["accepted", "verified", "proved", "cert_", "axiom", "sorry-free", "expect", '"true":', "why",
             "VERIFIED", "REFUTED", "TRAP",
             # extra, beyond the list in the task: case variants that a rewrite could let in
             "Accepted", "Proved", "refuted", "Refuted", "status"]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


stage = _load("g1enc_stage_v1", HERE / "stage.py")


# ---------------------------------------------------------------- specs

REDACT_KEYS = ("true", "expect", "why")


def redact_obj(o):
    if isinstance(o, dict):
        return {k: redact_obj(v) for k, v in o.items() if k not in REDACT_KEYS}
    if isinstance(o, list):
        return [redact_obj(x) for x in o]
    return o


def redact_spec(raw: bytes) -> bytes:
    """The redaction: parse, drop the keys `true`, `expect`, `why` from every JSON object (any depth), keep every
    other key in its order, print with json.dumps(indent=2, ensure_ascii=False) and a final newline."""
    return (json.dumps(redact_obj(json.loads(raw)), indent=2, ensure_ascii=False) + "\n").encode()


# ---------------------------------------------------------------- Lean library: comments and proofs

_IDCH = re.compile(r"[A-Za-z0-9_'.!?₀-₉ₐ-ₜα-ωΑ-Ω]")


def strip_comments(src: str) -> str:
    """Remove `--` and (nested) `/- -/` comments, docstrings included. Newlines inside comments are kept, so line
    numbers do not move. Strings and char literals are respected."""
    out, i, n = [], 0, len(src)
    while i < n:
        ch = src[i]
        if src.startswith("--", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if src.startswith("/-", i):
            depth, i = 1, i + 2
            while i < n and depth:
                if src.startswith("/-", i):
                    depth, i = depth + 1, i + 2
                elif src.startswith("-/", i):
                    depth, i = depth - 1, i + 2
                else:
                    if src[i] == "\n":
                        out.append("\n")
                    i += 1
            continue
        if ch == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i = j + 1
            continue
        if ch == "'" and (i == 0 or not _IDCH.match(src[i - 1])):
            m = re.compile(r"'(\\.|[^\\'])'").match(src, i)
            if m:
                out.append(m.group(0))
                i = m.end()
                continue
        out.append(ch)
        i += 1
    return "".join(out)


_THM = re.compile(r"(@\[[^\]]*\]\s*)?((private|protected|nonrec)\s+)*(theorem|lemma)\s")
_OPEN, _CLOSE = "([{⟨", ")]}⟩"


def _body_start(chunk: str) -> int:
    """Index where the proof of a theorem/lemma chunk starts: the first `:=` at bracket depth 0, or the first line
    that starts (after indentation) with `| ` at depth 0 (definition by pattern matching)."""
    depth, i, n = 0, 0, len(chunk)
    while i < n:
        c = chunk[i]
        if c in _OPEN:
            depth += 1
        elif c in _CLOSE:
            depth -= 1
        elif depth == 0 and chunk.startswith(":=", i):
            return i
        elif depth == 0 and c == "\n":
            m = re.compile(r"\n[ \t]*\| ").match(chunk, i)
            if m:
                return m.end() - 2
        i += 1
    raise ValueError(f"no proof found in: {chunk[:80]!r}")


def strip_proofs(src: str) -> tuple[str, int]:
    """Replace the body of every top-level theorem/lemma by `:= by sorry`. Lines removed are kept as blank lines, so
    line numbers do not move. Returns (text, number of proofs removed)."""
    lines = src.split("\n")
    starts = [k for k, l in enumerate(lines) if l and not l[0].isspace()] + [len(lines)]
    out, count = lines[:starts[0]], 0
    for a, b in zip(starts, starts[1:]):
        chunk_lines = lines[a:b]
        chunk = "\n".join(chunk_lines)
        if _THM.match(chunk):
            k = _body_start(chunk)
            head = chunk[:k].rstrip()
            kept = head + " := by sorry"
            new = kept.split("\n")
            new += [""] * (len(chunk_lines) - len(new))
            assert len(new) == len(chunk_lines)
            out.extend(new)
            count += 1
        else:
            out.extend(chunk_lines)
    return "\n".join(out), count


def tidy(text: str) -> str:
    """Trailing spaces off, runs of blank lines to one, no leading blank lines, one final newline."""
    lines = [l.rstrip() for l in text.split("\n")]
    out = []
    for l in lines:
        if not l and (not out or not out[-1]):
            continue
        out.append(l)
    while out and not out[-1]:
        out.pop()
    return "\n".join(out) + "\n"


LIB_HEAD = ("-- lean/PhysVerify/{f} with every proof replaced by `sorry` and every comment removed "
            "(see the brief).\n\n")
EXCERPT_HEAD = ("-- EXCERPT of lean/PhysVerify/{f}: lines {ranges} only (the rest is definitions and proofs these "
                "statements do not use), with every proof replaced by `sorry` and every comment removed. Not "
                "compilable alone.\n")


def lib_files() -> tuple[dict[str, bytes], dict[str, int]]:
    lean = ROOT / "lean" / "PhysVerify"
    files, removed = {}, {}
    for f in stage.LIB_COPY:
        text, k = strip_proofs(strip_comments((lean / f).read_text()))
        files[f"lib/PhysVerify/{f}"] = (LIB_HEAD.format(f=f) + tidy(text)).encode()
        removed[f] = k
    for f, ranges in stage.LIB_EXCERPT.items():
        text, k = strip_proofs(strip_comments((lean / f).read_text()))
        lines = text.split("\n")
        chunks = [EXCERPT_HEAD.format(f=f, ranges=", ".join(f"{a}-{b}" for a, b in ranges))]
        kept = 0
        for a, b in ranges:
            body = tidy("\n".join(lines[a - 1:b]))
            kept += body.count(":= by sorry")
            chunks.append(f"\n-- ---- lean/PhysVerify/{f}:{a}-{b}\n\n{body}")
        files[f"lib/PhysVerify/{f.replace('.lean', '.excerpt.lean')}"] = "".join(chunks).encode()
        removed[f + " (excerpt)"] = kept
    return files, removed


def lib_identifiers() -> set[str]:
    """Every name declared in the real lean/PhysVerify sources (the scan allows a forbidden token only inside one)."""
    names = set()
    for p in (ROOT / "lean" / "PhysVerify").glob("*.lean"):
        for m in re.finditer(r"\b(?:def|theorem|lemma|abbrev|structure|inductive|class|instance)\s+([^\s:({\[]+)",
                             p.read_text()):
            names.add(m.group(1).split(".")[-1])
    return names


# ---------------------------------------------------------------- the markdown excerpts

CLAIMKINDS = ("The four claim kinds: what each claim means",
              "Quoted verbatim from the repository, with file:line: the registry of claim kinds, which fixes what "
              "each kind means. This is the meaning the Lean conclusions must state.",
              [("physverify/claimkinds.py", 9, 16, "text", "Fields of a registry entry"),
               ("physverify/claimkinds.py", 371, 395, "python", "The four kinds")])
SPECFORMAT = ("The spec language: how a spec file is read",
              "Quoted from the repository, with file:line. These conventions define what a spec file says: which "
              "symbols are time levels, that `h > 0` is added to every domain, that kernel assignments and update-map "
              "steps run in order, and how expression strings parse. Use them to read the specs. Where they also "
              "describe the Lean side (layout, what Lean sees), they are claims to check against lib/, not facts. "
              "Three per-claim fields that record the spec author's own assessment were removed from every spec copy "
              "in this bundle; the quotes below had their mentions of those fields cut, and one parser error message "
              "was shortened. Nothing else differs from the repository.",
              [p for p in stage.MD_EXCERPTS["spec-format-excerpt.md"][2]])
# (old, new, how many times it must occur) applied in order to the quoted text of spec-format-excerpt.md
QUOTE_EDITS = [(', "expect": ..., "why": ...}', "}", 1),
               (', "expect": ..., ...}', ", ...}", 3),
               (', "expect": ...}', "}", 1),
               ('raise ValueError(f"expected {want!r}, got {tok!r}")', 'raise ValueError(f"want {want!r}, got {tok!r}")',
                1)]


# The bundles are published and their sha256 is recorded by the runs that read them, so they keep quoting the source they
# were staged from. {repo file: (stored copy, its sha256)}. physverify/expr.py changed on 2026-12-23: a damaged formula
# raises ValueError. No well-formed formula changed its reading. physverify/claimkinds.py and docs/spec-format.md changed on
# 2026-12-26: a claim kind for the 1D Euler equations moved the quoted lines of the registry down, and one quoted line of
# the document gained a sentence on keys that no check reads. No quoted registry entry changed.
QUOTED_COPY = {"physverify/expr.py": (HERE / "quoted" / "expr.py.txt",
                                      "3ff042bc274a90868c7cf6c38a44b0e9f235c3aaaca863d05d23b57bd4c1c3da"),
               "physverify/claimkinds.py": (HERE / "quoted" / "claimkinds.py.txt",
                                            "7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a"),
               "docs/spec-format.md": (HERE / "quoted" / "spec-format.md.txt",
                                       "25f069675e94521e0b4758c28fb634fd3944daafab1f8ff8a673123a6869f850")}


def quoted_source(path: str) -> str:
    if path not in QUOTED_COPY:
        return (ROOT / path).read_text()
    copy, digest = QUOTED_COPY[path]
    assert sha256(copy.read_bytes()) == digest, f"{copy} was changed"
    return copy.read_text()


def md_excerpt(title, intro, parts, edits=()) -> bytes:
    md = [f"# {title}\n\n{intro}\n"]
    for path, a, b, lang, head in parts:
        lines = quoted_source(path).splitlines(keepends=True)[a - 1:b]
        md.append(f"\n## {head}: `{path}:{a}-{b}`\n\n```{lang}\n{''.join(lines)}```\n")
    text = "".join(md)
    for old, new, times in edits:
        assert text.count(old) == times, (old, text.count(old))
        text = text.replace(old, new)
    return text.encode()


# ---------------------------------------------------------------- units, the statement composer, the renderer

def load_units() -> list[dict]:
    """The 24 units of v1, each with its spec loaded and its statement re-made by the writer (which must equal part 1
    of the v1 file), its named pieces, layout and Lean module."""
    from physverify import variational as V
    v1 = json.loads((HERE / "units.json").read_text())["units"]
    units = []
    for u in v1:
        I = V.load(ROOT / u["uid"])
        c = I.claims[u["claim_index"]]
        assert c.kind == u["kind"]
        stmt = V.statement("verified", I, c)
        text = (HERE / "statements" / f"{u['tag']}.lean").read_text()
        m = re.search(r"_certificate : Prop :=\n  (.*?)\n\n-- 2\.", text, re.S)
        assert m and m.group(1) == stmt, (u["tag"], "v1 part 1 differs from the writer's statement on this commit")
        module = re.search(r"^import (\S+)", text, re.M).group(1)
        is_kernel = hasattr(I, "lean_prog")
        is_var = not isinstance(I, V.UpdateMap)
        units.append({"tag": u["tag"], "uid": u["uid"], "spec": u["spec"], "ci": u["claim_index"], "kind": c.kind,
                      "is_kernel": is_kernel, "is_var": is_var, "module": module, "stmt": stmt,
                      "pieces": stage.parts_of(V, I, c), "layout": stage.layout(I, V), "I": I, "c": c})
    return units


def compose(u: dict, t: dict) -> str:
    """The certificate statement from its pieces: the writer's templates (physverify/variational.py `statement`,
    `update_statement`; physverify/kernel.py `lean_statement`, kind "verified"), checked on every original by
    `check_compose`."""
    k = u["kind"]
    if u["is_var"]:
        if k == "del_equations":
            return (f"(Expr.dimOf {t['ctx']} {t['Ld']}).isSome = true ∧ NoAccel {t['n']} {t['Ld']} ∧ "
                    f"DELVerified {t['n']} {t['Ld']} {t['D']} {t['cs']}")
        return (f"(Expr.dimOf {t['ctx']} {t['Ld']}).isSome = true ∧ (Expr.dimOf {t['ctx']} {t['J']}).isSome = true ∧ "
                f"NoAccel {t['n']} {t['Ld']} ∧ NoAccel {t['n']} {t['J']} ∧ "
                f"∃ mus : List Expr, mus.length = {t['n']} ∧ DMomentumVerified {t['n']} {t['Ld']} {t['D']} {t['J']} mus")
    if u["is_kernel"]:
        if k == "update_conserves_order_p":
            return (f"(Expr.dimOf {t['ctx']} {t['J']}).isSome = true ∧ ProgDims {t['ctx']} {t['P']} = true ∧ "
                    f"Expr.isPoly {t['R']} = true ∧ KernelOrderVerified {t['P']} {t['D']} {t['J']} {t['R']} {t['hi']} "
                    f"{t['p']}")
        return (f"(Expr.dimOf {t['ctx']} {t['J']}).isSome = true ∧ ProgDims {t['ctx']} {t['P']} = true ∧ "
                f"KernelVerified {t['P']} {t['D']} {t['J']}")
    if k == "update_conserves_order_p":
        return (f"List.length {t['Phi']} = {t['n']} ∧ (Expr.dimOf {t['ctx']} {t['J']}).isSome = true ∧ "
                f"UpdDims {t['ctx']} {t['Phi']} 0 = true ∧ Expr.isPoly {t['R']} = true ∧ "
                f"UpdateOrderVerified {t['Phi']} {t['D']} {t['J']} {t['R']} {t['hi']} {t['p']}")
    return (f"List.length {t['Phi']} = {t['n']} ∧ (Expr.dimOf {t['ctx']} {t['J']}).isSome = true ∧ "
            f"UpdDims {t['ctx']} {t['Phi']} 0 = true ∧ UpdateVerified {t['Phi']} {t['D']} {t['J']}")


def check_compose(units: list[dict]):
    for u in units:
        assert compose(u, u["pieces"]) == u["stmt"], (u["tag"], "compose differs from the writer")


def render(u: dict, pieces: dict, stmt: str) -> bytes:
    """A v2 statement file. Originals and mutants go through here, so the two differ only where their pieces do."""
    tag = u["tag"]
    names = {i: s for i, s, _ in u["layout"]}
    thm, conj, concl = stage.claim_text(u["kind"], u["is_kernel"], u["is_var"], pieces)
    layer = "straight-line kernel" if u["is_kernel"] else "variational integrator" if u["is_var"] else \
        "explicit update map"
    L = [f"/-! # {tag}\n",
         f"spec: {u['spec']}, claims[{u['ci']}], claim kind `{u['kind']}`",
         f"layer: {layer}; the statement is written against the Lean module `{u['module']}`",
         "",
         "Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.",
         "Do not trust this table: check it against the spec and the layout the Lean definitions use.",
         ""]
    L += [f"  {i:>3} ↦ {s} : {d}" for i, s, d in u["layout"]]
    L.append("\nThis file is not compiled. Part 1 is the certificate statement. Parts 2 and 3 name its pieces and")
    L.append("state the claim as the meaning theorem states it. Part 4 is a decoding of the `Expr` terms into infix")
    L.append("by a script: an aid only, check it against part 1.\n-/\n")
    L.append(f"import {u['module']}\nopen PhysVerify\n")
    L.append("-- 1. The certificate statement.")
    L.append(f"def {tag.replace('-', '_')}_certificate : Prop :=\n  {stmt}\n")
    L.append("-- 2. Its pieces (each occurs verbatim in part 1).")
    for k, v in pieces.items():
        L.append(f"def {k} : {stage.TYPES[k]} :=\n  {v}\n")
    L.append(f"-- 3. The claim, as the meaning theorem states it: {thm}.")
    L.append(f"--    From the certificate: {conj}.")
    L.append(f"def {tag.replace('-', '_')}_claim : Prop :=\n  {concl}\n")
    L.append("/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; "
             "index names for the level-2 and other unused slots appear as listed above)\n")
    for k, v in pieces.items():
        if k in ("n", "hi", "p", "ctx"):
            L.append(f"{k} = {v}")
        else:
            L.append(f"{k} =\n  {stage.decode_all(v, names)}")
    L.append("-/\n")
    return "\n".join(L).encode()


# ---------------------------------------------------------------- the brief

PROMPT = """# Referee brief: do these Lean statements say what their specs say?

You are an independent referee. You have no repository, no git and no network: only the files staged under
`/work/research/next-paper/g1enc-referee/v2/` (called "the folder" below): `common/` (specs, Lean library, two
excerpts) and one bundle of statement files, `bundles/<id>/statements/`. Read them with ordinary file tools. You may
write small scripts in /tmp to help you (a parser, an expander), but every verdict must rest on your own reading of
the files, and you must quote the lines it rests on.

## What is being claimed

A physics checker reads a spec file (JSON) that describes a numerical integrator and makes a claim about it. For
each of the 24 units below, the checker wrote a Lean 4 statement, the certificate statement, which is supposed to
say what the spec claims. {note}

Some bundles may contain errors, possibly none. Judge each unit on its own.

These statements are not written in the spec's own variables. They use a deep embedding: every formula from the
spec is serialised as a term of the inductive type `Expr` (variables are `.var i`, indices into an environment
`env : ℕ → ℝ`), its value is `Expr.eval env e`, and a certificate predicate (`DELVerified`, `DMomentumVerified`,
`UpdateVerified`, `KernelVerified`, `UpdateOrderVerified`, `KernelOrderVerified`) says what holds on the domain `D`.
A generic "meaning theorem" in the library then turns the certificate into the claim.

Your job is to check two things.

- **(a) Encoding.** Is each `Expr` term the spec's formula, and nothing else? Check every formula: the discrete
  Lagrangian `L_d`, each claimed update equation (lhs and rhs), the conserved quantity `J`, the update map `Phi` or
  the kernel program `P` (target index and right-hand side of every assignment, in order), and the domain `D` (every
  atom, nothing missing and nothing extra). Check the variables: which index stands for which spec symbol and time
  level, and whether that agrees with the layout the Lean definitions actually use (`stepEnv` and `shift` in
  `Discrete.lean`, `updateStep` in `Update.lean`, `exec` in `Kernel.lean`). Check the parameters, the index `hi`
  that plays the role of the step `h`, and the order `p`. The dimension list `ctx` is secondary: say if it disagrees
  with the spec's `symbols`. `R` (order claims only) is not a spec formula: the checker computed it, and the
  statement asserts the identity `drift = h^(p+1) · R` on `D`. Check only that it is a polynomial in the right
  variables; you need not derive it.
- **(b) Meaning.** Does the conclusion in part 3 follow from part 1 by the named meaning theorem? Check it against the
  theorem's own statement in `lib/`. Does that conclusion say what the claim kind means for this spec
  (`claimkinds-excerpt.md`: the gloss and the quantifier)? Look for gaps: quantifier scope, extra or missing
  hypotheses, side conditions such as "no junk values", what counts as a trajectory or an orbit, and whether the
  theorem says less or more than the kind.

## What to trust and what not to

- Trust the Lean definitions (the code in `common/lib/`) and the statement text in part 1 of each file.
- Do not trust the variable-layout table at the top of each statement file, or part 4 ("Decoded"), which a script
  printed. Check each of them against the code.
- Each spec may make several claims; judge only the one named by the unit (`claims[i]`, counted from 0).
- `spec-format-excerpt.md` defines how a spec file is read: time levels `x_0, x_1, x_2`, `h > 0` added to every
  domain, update-map steps and kernel assignments run in order, and the expression grammar. Use it to read the specs.
  Where it describes the Lean side, treat that as a claim to check.

## Files

- `bundles/<id>/statements/<tag>.lean`: one per unit. A header (spec, claim index, kind, Lean module), then four
  parts:
  1. the certificate statement;
  2. its pieces as named definitions (`Ld`, `D`, `J`, `cs`, `Phi`, `P`, `R`, `n`, `hi`, `p`, `ctx`; each one occurs
     verbatim in part 1);
  3. the claim as the meaning theorem states it, written with those names;
  4. an infix decoding of the `Expr` terms with the spec's names (an aid only).
  The files are not meant to compile as they stand.
- `common/specs/variational/*.json`, `common/specs/kernels/*.json`: the spec files.
- `common/lib/PhysVerify/*.lean`: the Lean library, with every proof replaced by `sorry` and every comment removed.
  `Expr.lean`, `Discrete.lean`, `Update.lean`, `Kernel.lean` and `UpdateOrder.lean` are otherwise complete.
  `Deriv.excerpt.lean` and `EulerLagrange.excerpt.lean` hold only the definitions these statements use
  (`Expr.vars`, `Expr.dir`, `Expr.deriv`, `Expr.diffOK`, `Expr.physOK`, `NoAccel`, `Claims`, `PhysOK`), cut from
  the line ranges named in their headers.
- `common/claimkinds-excerpt.md`, `common/spec-format-excerpt.md`: quoted from the checker's source, with file:line.

## The 24 units

| tag | spec | claim |
|---|---|---|
{table}

## How to work

1. Read `lib/` first: `Expr` and `Expr.eval`, then each certificate predicate and each meaning theorem used above.
   Work out the variable layout from the definitions themselves.
2. For each unit, read the spec and part 1 of its statement file. Map every `.var i` to a spec symbol and level.
   Compare each formula with the spec string node by node, using the grammar in `spec-format-excerpt.md`. For update
   maps written as several steps, compose the steps yourself. For kernels, check every assignment's target and
   its position in the program. Check every atom of `D` against the spec's `domain` (plus `h > 0`).
3. Check part 3 against the meaning theorem's statement and against the claim kind.
4. The same issue may recur across units (a library-level point, say). Report it once in `overall_notes` and
   refer to it from each unit it affects.

Do not soften findings, and do not invent them. If you cannot decide, say `unclear` and say what would settle it.

## Output

Write exactly one file, `/work/review.json`, and nothing else. It must be valid JSON of this form:

```json
{{
  "units": [
    {{
      "tag": "var-oscillator-midpoint-c0-del",
      "spec": "specs/variational/oscillator-midpoint.json",
      "claim_index": 0,
      "kind": "del_equations",
      "encoding": "match | mismatch | unclear",
      "meaning": "match | mismatch | unclear",
      "verdict": "match | mismatch | unclear",
      "issues": [
        {{
          "part": "encoding | meaning",
          "severity": "wrong claim | weaker than claimed | stronger than claimed | cosmetic",
          "what": "one or two sentences",
          "spec_quote": "the spec text, with file and key",
          "lean_quote": "the Lean text, with file:line"
        }}
      ],
      "notes": "anything else, briefly"
    }}
  ],
  "overall_notes": [
    {{"what": "...", "units": ["tag", "..."], "quotes": ["file:line ...", "..."]}}
  ]
}}
```

`verdict` is `mismatch` if either part is a mismatch, otherwise `unclear` if either part is unclear, otherwise
`match`. A unit may have `match` with an empty `issues` list. Give all 24 units, in the order of the table above.
"""


def prompt(units: list[dict]) -> bytes:
    table = "\n".join(f"| {u['tag']} | {u['spec']} | claims[{u['ci']}] {u['kind']} |" for u in units)
    return PROMPT.format(note=PROOFS_NOTE, table=table).encode()


# ---------------------------------------------------------------- the bundle

def common_files(units: list[dict]) -> tuple[dict[str, bytes], dict]:
    files, manifest = {}, {"specs": {}, "lib_proofs_removed": {}}
    for uid in sorted({u["uid"] for u in units}):
        raw = (ROOT / uid).read_bytes()
        red = redact_spec(raw)
        rel = "specs/" + uid.split("/", 1)[1]
        files[rel] = red
        n_removed = sum(1 for k in re.findall(r'"(true|expect|why)"\s*:', raw.decode()))
        manifest["specs"][rel] = {"source": uid, "source_sha256": sha256(raw), "redacted_sha256": sha256(red),
                                  "keys_removed": n_removed}
    lib, removed = lib_files()
    files.update(lib)
    manifest["lib_proofs_removed"] = removed
    files["claimkinds-excerpt.md"] = md_excerpt(*CLAIMKINDS)
    files["spec-format-excerpt.md"] = md_excerpt(*SPECFORMAT, edits=QUOTE_EDITS)
    return files, manifest


def bundle_paths(bundle: str, common: dict) -> list[str]:
    """files.txt of a bundle: repo-relative, referee-visible files only (common/ and its statements)."""
    out = [f"{REL}/v2/common/{k}" for k in sorted(common)]
    out += [f"{REL}/v2/bundles/{bundle}/statements/{p.name}"
            for p in sorted((BUNDLES / bundle / "statements").glob("*.lean"))]
    return out


def scan(paths: list[Path], allowed_ids: set[str]) -> tuple[list[str], dict[str, int]]:
    """Forbidden-token scan. A hit is allowed only (1) inside PROOFS_NOTE or (2) inside an identifier that the real
    Lean library declares (e.g. `del_verified_meaning`, the same in every bundle)."""
    bad, allowed = [], {}
    for p in paths:
        text = p.read_text().replace(PROOFS_NOTE, "")
        for tok in FORBIDDEN:
            for m in re.finditer(re.escape(tok), text):
                a, b = m.start(), m.end()
                while a > 0 and re.match(r"[A-Za-z0-9_'.]", text[a - 1]):
                    a -= 1
                while b < len(text) and re.match(r"[A-Za-z0-9_'.]", text[b]):
                    b += 1
                ident = text[a:b].strip(".").split(".")[-1]
                if ident in allowed_ids:
                    allowed[ident] = allowed.get(ident, 0) + 1
                    continue
                line = text.count("\n", 0, m.start()) + 1
                bad.append(f"{p.relative_to(ROOT)}:{line}: {tok!r} in {text[max(0, m.start() - 30):m.end() + 30]!r}")
    return bad, allowed


def main() -> int:
    check = "--check" in sys.argv
    units = load_units()
    check_compose(units)
    common, manifest = common_files(units)
    want = {V2 / "prompt.md": prompt(units)}
    want.update({COMMON / k: v for k, v in common.items()})
    for u in units:
        want[BUNDLES / "b0" / "statements" / f"{u['tag']}.lean"] = render(u, u["pieces"], u["stmt"])
    bad = []
    for p, data in want.items():
        if check:
            if not p.is_file() or p.read_bytes() != data:
                bad.append(f"differs: {p.relative_to(ROOT)}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    if not check:
        for p in list(COMMON.rglob("*")) + list((BUNDLES / "b0").rglob("*.lean")):
            if p.is_file() and p not in want:
                p.unlink()
    bundles = sorted(d.name for d in BUNDLES.iterdir() if d.is_dir()) if BUNDLES.is_dir() else []
    key = json.loads((HERE / "mutants" / "key.json").read_text()) if (HERE / "mutants" / "key.json").is_file() else None
    b0 = {u["tag"]: want[BUNDLES / "b0" / "statements" / f"{u['tag']}.lean"] for u in units}
    sizes, scanned = {}, []
    for b in bundles:
        stm = sorted((BUNDLES / b / "statements").glob("*.lean"))
        if sorted(p.stem for p in stm) != sorted(b0):
            bad.append(f"{b}: statements are not exactly the 24 units")
        if key is not None and b != "b0":
            mutated = {m["tag"] for m in key["mutants"] if m["bundle"] == b}
            for p in stm:
                same = p.read_bytes() == b0.get(p.stem)
                if same == (p.stem in mutated):
                    bad.append(f"{b}/{p.name}: {'equal to' if same else 'differs from'} the original, key says "
                               f"{'mutated' if p.stem in mutated else 'original'}")
        paths = bundle_paths(b, common)
        ft = ("\n".join(paths) + "\n").encode()
        fpath = BUNDLES / b / "files.txt"
        if check:
            if not fpath.is_file() or fpath.read_bytes() != ft:
                bad.append(f"differs: {fpath.relative_to(ROOT)}")
        else:
            fpath.write_bytes(ft)
        if any("mutants/" in x or "key" in Path(x).name for x in paths):
            bad.append(f"{b}: files.txt names the answer key")
        sizes[b] = sum((ROOT / x).stat().st_size for x in paths) + len(want[V2 / "prompt.md"])
        if sizes[b] > SIZE_LIMIT:
            bad.append(f"{b}: {sizes[b]} bytes > {SIZE_LIMIT}")
        scanned += [ROOT / x for x in paths]
    scanned = [V2 / "prompt.md"] + sorted(set(scanned))
    hits, allowed = scan(scanned, lib_identifiers())
    bad += hits
    manifest["bundle_bytes"] = sizes
    manifest["scan"] = {"tokens": FORBIDDEN, "files": len(scanned), "allowed_identifier_hits": allowed,
                        "note": PROOFS_NOTE}
    manifest["files_sha256"] = {str(p.relative_to(V2)): sha256(p.read_bytes()) if p.is_file() else None
                                for p in sorted(want)}
    mtext = (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode()
    if check:
        if not (V2 / "MANIFEST.json").is_file() or (V2 / "MANIFEST.json").read_bytes() != mtext:
            bad.append("differs: v2/MANIFEST.json")
    else:
        (V2 / "MANIFEST.json").write_bytes(mtext)
    print(f"bundles: {', '.join(f'{b} {sizes[b]} B' for b in bundles)}")
    print(f"scan: {len(scanned)} files, {len(FORBIDDEN)} tokens, {len(hits)} forbidden hits; allowed inside library "
          f"identifiers: {allowed}")
    for x in bad:
        print(x)
    print("ok" if not bad else f"{len(bad)} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
