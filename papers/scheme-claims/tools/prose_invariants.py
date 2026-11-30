"""What a prose-only edit of a .tex file must leave alone, extracted per section so two versions can be compared.

Usage:
  uv run python papers/scheme-claims/tools/prose_invariants.py extract main.tex
  uv run python papers/scheme-claims/tools/prose_invariants.py compare BEFORE.tex AFTER.tex [--notes NOTES.json] [--compact]

`extract` gives, for each section (the abstract, every \\section and \\subsection, keyed by its \\label), these
ordered lists:

  rn       every \\rn{KEY} (a generated number) and \\repro{TARGET}
  refs     every \\ref, \\eqref, \\cite and \\label key
  code     every code span: \\code{..}, \\texttt{..}, \\nolinkurl{..}, \\url{..}, verbatim environments
  hashes   every commit-hash-like token (7 to 40 hex digits with a digit and a letter) inside a code span
  math     the content of every math span ($..$, \\[..\\], equation and align environments), spaces removed
  opaque   a sha256 of every tikzpicture and tabular(x) environment (figures and table data: not prose)
  macros   every verdict macro (\\V, \\R, \\RE, \\NR, \\U, \\IC, \\NA, \\UF, \\SUF, \\NEC, \\EQV)
  numbers  every number or fraction left in the prose (digits, decimals, a/b, ordinals such as 2nd)
  labels   every epistemic label left in the prose (LABELS: proven, Lean, exact, tested, empirical, post-hoc,
           frozen, sensitivity, blind, verified, refuted, ...), lower-cased
  bounds   every negation, quantifier and bound left in the prose (BOUNDS: not, no, never, none, only, at most,
           at least, every, all, some, cannot, ...; n't counts as not), lower-cased

`compare` lists, per section and list, what differs between two files: tokens removed, tokens added, or the same
tokens in another order. For each removed or added token it prints the sentence that held it and the closest
sentence of the other file, so a reader can judge whether the claim moved or changed. A --notes file maps
"SECTION | LIST | -TOKEN" or "SECTION | LIST | +TOKEN" (or "SECTION | LIST | order", or "sections | order" when the same
sections come in another order) to a one-line justification;
a difference without one is marked UNJUSTIFIED and the exit status is 1. A note "SECTION | LIST | *" covers every
token of that list in that section, and "SECTION | *" every list of the section (one note per section); the exact
key wins when both exist. With --compact the report lists the tokens and the note only: not the sentences around
each token and not the list of reworded sentences (a record of some kilobytes, not megabytes).

This is a guard, not a proof: equal lists do not show that two texts say the same thing, only that no number,
reference, code span, formula, label or negation was dropped, added or moved across a section.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

LISTS = ("rn", "refs", "code", "hashes", "math", "opaque", "macros", "numbers", "labels", "bounds")

LABELS = (
    "out of sample", "in-sample", "in sample", "post-hoc", "post hoc", "held-out", "held out", "kernel-checked",
    "semi-discrete", "proven", "proved", "proves", "prove", "proof", "proofs", "lean", "kernel", "exact", "exactly",
    "tested", "untested", "empirical", "empirically", "conjectured", "conjecture", "frozen", "froze", "freeze",
    "sensitivity", "blind", "measured", "measures", "measure", "certified", "certifies", "certify", "certificate",
    "certificates", "verified", "verifies", "verify", "refuted", "refutes", "refute", "refutation", "unknown",
    "undecided", "decided", "decides", "decide", "trusted", "untrusted", "sound", "complete", "sufficient",
    "necessary", "equivalent", "true", "false", "unsure", "tuned", "contaminated", "clean", "planned", "secondary",
    "narrowed", "narrows", "narrow", "wrong", "wrongly", "correct", "correctly", "interpretation", "premise",
    "premises", "assumption", "assumptions", "open", "preregistered",
)
BOUNDS = (
    "at most", "at least", "at best", "not", "no", "never", "none", "only", "every", "all", "some", "cannot",
    "neither", "nor", "nothing", "without", "any", "each", "always", "almost", "mostly", "most", "few", "both",
    "unless", "except",
)
MACROS = ("V", "R", "RE", "NR", "U", "IC", "NA", "UF", "SUF", "NEC", "EQV")
CODE_MACROS = ("code", "texttt", "nolinkurl", "url")
MATH_ENVS = ("equation", "equation*", "align", "align*", "displaymath")
OPAQUE_ENVS = ("tikzpicture", "tabular", "tabularx")

_COMMENT = re.compile(r"(?<!\\)%.*")
_HEAD = re.compile(r"\\(section|subsection)\*?\{")
_LABEL = re.compile(r"\\label\{([^}]*)\}")
_RN = re.compile(r"\\(rn|repro)\{([^}]*)\}")
_REF = re.compile(r"\\(ref|eqref|cite[tp]?|label)\{([^}]*)\}")
_HASH = re.compile(r"(?<![0-9A-Za-z_.])(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![0-9A-Za-z_])")
_NUMBER = re.compile(r"(?<![A-Za-z0-9\\])\d+(?:[.,]\d+)*(?:/\d+)?(?:st|nd|rd|th)?(?![A-Za-z])")
_MACRO = re.compile(r"\\(" + "|".join(sorted(MACROS, key=len, reverse=True)) + r")(?![A-Za-z@])")


def _words(words: tuple) -> re.Pattern:
    alt = "|".join(re.escape(w).replace(r"\ ", r"[\s~]+").replace(r"\-", r"[-\s]") for w in
                   sorted(words, key=len, reverse=True))
    return re.compile(r"(?<![A-Za-z\\])(" + alt + r")(?![A-Za-z])", re.I)


_LABELS, _BOUNDS = _words(LABELS), _words(BOUNDS)


def _group_end(text: str, i: int) -> int:
    """The index just past the brace group that opens at text[i] == '{' (escaped braces are skipped)."""
    depth = 0
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unbalanced braces")


def _squash(s: str) -> str:
    return re.sub(r"\s+", "", s)


def sections(tex: str) -> list[tuple[str, str]]:
    """[(key, text)]: the abstract and each \\section / \\subsection of the document body, in order, comments
    dropped. The key is the heading's \\label, or `sectionN` when it has none. Text before the abstract (the
    preamble and title) is not prose and is left out."""
    tex = _COMMENT.sub("", tex)
    body = tex[tex.index("\\begin{abstract}"):] if "\\begin{abstract}" in tex else tex
    body = body.split("\\bibliographystyle")[0]
    cuts = [m.start() for m in _HEAD.finditer(body)]
    out = []
    for k, (a, b) in enumerate(zip([0] + cuts, cuts + [len(body)])):
        text = body[a:b]
        if k == 0:
            key = "abstract"
        else:
            end = _group_end(text, text.index("{"))
            lab = _LABEL.match(text, end)
            key = lab.group(1) if lab else f"section{k}"
        if text.strip():
            out.append((key, text))
    return out


def _mask(text: str, out: dict, spans: list) -> str:
    """Pull the non-prose spans out of `text` (into `out`, with their positions into `spans`) and return the prose
    with each span replaced by spaces, so positions stay those of `text`."""
    buf = list(text)

    def take(name: str, a: int, b: int, token: str) -> None:
        spans.append((a, name, token))
        for i in range(a, b):
            if buf[i] != "\n":
                buf[i] = " "

    def blank(a: int, b: int) -> bool:
        return all(c in " \n" for c in buf[a:b])

    # 1. opaque environments (figures, table data), then verbatim
    for env in OPAQUE_ENVS + ("verbatim",):
        for m in re.finditer(r"\\begin\{" + re.escape(env) + r"\}.*?\\end\{" + re.escape(env) + r"\}", text, re.S):
            if blank(m.start(), m.end()):
                continue
            if env == "verbatim":
                take("code", m.start(), m.end(), m.group(0))
            else:
                take("opaque", m.start(), m.end(), f"{env}:{hashlib.sha256(m.group(0).encode()).hexdigest()[:16]}")
    cur = "".join(buf)
    # 2. generated numbers and markers, wherever they are (inside code, math and tables too)
    for m in _RN.finditer(text):
        spans.append((m.start(), "rn", f"\\{m.group(1)}{{{m.group(2)}}}"))
    # 3. code spans (balanced braces)
    for m in re.finditer(r"\\(" + "|".join(CODE_MACROS) + r")\{", cur):
        if buf[m.start()] == " ":
            continue
        end = _group_end(cur, m.end() - 1)
        token = cur[m.start():end]
        take("code", m.start(), end, re.sub(r"\s+", " ", token))
        for h in _HASH.finditer(token):
            spans.append((m.start() + h.start(), "hashes", h.group(0)))
    cur = "".join(buf)
    # 4. math
    pats = [r"\\\[.*?\\\]", r"(?<!\\)\$.*?(?<!\\)\$"] + [
        r"\\begin\{" + re.escape(e) + r"\}.*?\\end\{" + re.escape(e) + r"\}" for e in MATH_ENVS]
    for p in pats:
        for m in re.finditer(p, cur, re.S):
            if not blank(m.start(), m.end()) and buf[m.start()] != " ":
                take("math", m.start(), m.end(), _squash(m.group(0)))
        cur = "".join(buf)
    # 5. references and labels, the markers themselves, verdict macros
    for m in _REF.finditer(text):       # wherever they are (an equation's \label too)
        take("refs", m.start(), m.end(), f"\\{m.group(1)}{{{_squash(m.group(2))}}}")
    cur = "".join(buf)
    for m in _RN.finditer(cur):
        for i in range(m.start(), m.end()):
            buf[i] = " "
    cur = "".join(buf)
    for m in _MACRO.finditer(cur):
        take("macros", m.start(), m.end(), "\\" + m.group(1))
    return "".join(buf)


def extract_section(text: str) -> tuple[dict, str, list]:
    """(lists, prose, spans) of one section's text. spans: (position, list, token), sorted by position."""
    out = {k: [] for k in LISTS}
    spans: list = []
    prose = _mask(text, out, spans)
    prose = re.sub(r"\\[A-Za-z@]+\*?", lambda m: " " * len(m.group(0)), prose)    # other control words are not prose
    for m in _NUMBER.finditer(prose):
        spans.append((m.start(), "numbers", m.group(0)))
    for name, pat in (("labels", _LABELS), ("bounds", _BOUNDS)):
        for m in pat.finditer(prose):
            spans.append((m.start(), name, re.sub(r"[\s~]+", " ", m.group(1).lower())))
    for m in re.finditer(r"(?<=[A-Za-z])n't(?![A-Za-z])", prose):
        spans.append((m.start(), "bounds", "not"))
    spans.sort(key=lambda s: (s[0], s[1]))
    for _, name, token in spans:
        out[name].append(token)
    return out, prose, spans


def extract(tex: str) -> dict:
    """{section key: {list name: [tokens in order]}} for a whole file."""
    return {key: extract_section(text)[0] for key, text in sections(tex)}


# ---------------------------------------------------------------- comparison

def _sentences(text: str) -> list[tuple[int, int, str]]:
    """(start, end, sentence) over a section's raw text: split after . ! ? or : (and any \\repro markers that
    follow it) before a capital, a macro or a formula, and at blank lines and list items."""
    cuts = [0] + [m.end() for m in re.finditer(
        r"[.!?:](?:\\repro\{[^}]*\})*[)'\"}]*\s+(?=[\\A-Z`(\[$])|\n\s*\n|\\item\b", text)]
    cuts.append(len(text))
    return [(a, b, re.sub(r"\s+", " ", text[a:b]).strip()) for a, b in zip(cuts, cuts[1:]) if text[a:b].strip()]


def _sentence_of(sents: list, pos: int) -> str:
    for a, b, s in sents:
        if a <= pos < b:
            return s
    return sents[-1][2] if sents else ""


def _wordset(s: str) -> set:
    return set(re.findall(r"[A-Za-z]{3,}", s.lower()))


def _closest(sentence: str, sents: list) -> str:
    """The sentence of `sents` that shares the largest part of `sentence`'s words (ties: the closest text)."""
    w = _wordset(sentence)
    if not sents:
        return ""
    # the shared words decide; the text ratio only breaks ties, so it is computed for the tied sentences alone
    # (the same answer as taking the maximum of the pair over all sentences, without a ratio per sentence)
    shared = [len(w & _wordset(s[2])) / max(1, len(w)) for s in sents]
    best = max(shared)
    tied = [s for s, x in zip(sents, shared) if x == best]
    if len(tied) == 1:
        return tied[0][2]
    return max(tied, key=lambda s: difflib.SequenceMatcher(None, sentence, s[2], autojunk=False).ratio())[2]


def _occurrences(spans: list, name: str, token: str) -> list[int]:
    return [p for p, n, t in spans if n == name and t == token]


def compare(before: str, after: str, notes: dict | None = None, compact: bool = False) -> tuple[str, dict]:
    """(report text, summary) for two versions of a file. summary: sections, lists compared, lists identical,
    differences (one per removed or added token, one per reordered list), unjustified. `compact` leaves the
    sentences out of the report; the summary is the same."""
    notes = notes or {}
    used = set()

    def note(k: str) -> str | None:
        """The note for a difference: its own key, else the list's wildcard, else the section's."""
        section, name, _ = k.split(" | ", 2)
        for key in (k, f"{section} | {name} | *", f"{section} | *"):
            if key in notes:
                used.add(key)
                return notes[key]
        used.add(k)
        return None

    A, B = dict(sections(before)), dict(sections(after))
    L = ["# prose invariants: BEFORE -> AFTER", ""]
    n = Counter()
    reworded: list[str] = []
    if list(A) != list(B):
        # the same sections in another order can be justified by the note "sections | order"; a section that
        # appears or disappears cannot
        why = notes.get("sections | order") if sorted(A) == sorted(B) else None
        L += [f"SECTIONS DIFFER: before {list(A)}", f"                 after  {list(B)}",
              f"  why: {why or 'UNJUSTIFIED'}", ""]
        n["differences"] += 1
        if why:
            used.add("sections | order")
        else:
            n["unjustified"] += 1
    for key in A:
        if key not in B:
            continue
        (la, pa, sa), (lb, pb, sb) = extract_section(A[key]), extract_section(B[key])
        senta, sentb = _sentences(A[key]), _sentences(B[key])
        n["sections"] += 1
        lines = []
        for name in LISTS:
            n["lists"] += 1
            a, b = la[name], lb[name]
            if a == b:
                n["identical"] += 1
                continue
            ca, cb = Counter(a), Counter(b)
            if ca == cb:
                k = f"{key} | {name} | order"
                why = note(k)
                n["differences"] += 1
                n["unjustified"] += why is None
                first = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
                lines += [f"  {name}: same {len(a)} tokens, order differs from token {first + 1} "
                          f"(before {a[first]!r}, after {b[first]!r})",
                          f"    why: {why or 'UNJUSTIFIED'}"]
                continue
            lines.append(f"  {name}: {len(a)} -> {len(b)} tokens")
            for sign, src, dst, spans, sents, other in (("-", ca, cb, sa, senta, sentb), ("+", cb, ca, sb, sentb, senta)):
                for token in src:
                    extra = src[token] - dst[token]
                    if extra <= 0:
                        continue
                    k = f"{key} | {name} | {sign}{token}"
                    why = note(k)
                    n["differences"] += 1
                    n["unjustified"] += why is None
                    lines.append(f"    {sign}{token}" + (f" (x{extra})" if extra > 1 else "")
                                 + f"   [{src[token]} {'before' if sign == '-' else 'after'}, "
                                   f"{dst[token]} {'after' if sign == '-' else 'before'}]")
                    seen = []
                    for pos in ([] if compact else _occurrences(spans, name, token)):
                        s = _sentence_of(sents, pos)
                        if s in seen or any(s == o[2] for o in other):
                            continue
                        seen.append(s)
                        lines += [f"      {'before' if sign == '-' else 'after '}: {s}",
                                  f"      {'after ' if sign == '-' else 'before'}: {_closest(s, other)}"]
                    if not compact or why is None:
                        lines.append(f"      why: {why or 'UNJUSTIFIED'}")
        if lines:
            L += [f"== {key}"] + ([f"  note: {notes[key + ' | *']}"] if compact and f"{key} | *" in notes else []) + lines + [""]
        # every sentence of BEFORE that is not in AFTER word for word, with the closest sentence of AFTER
        have = {s for _, _, s in sentb}
        for _, _, s in senta:
            if s not in have:
                n["reworded"] += 1
                reworded += [f"== {key}", f"  before: {s}", f"  after : {_closest(s, sentb)}", ""]
    if reworded and not compact:
        L += ["# every reworded sentence (BEFORE sentence absent from AFTER, and the closest AFTER sentence)", ""]
        L += reworded
    stale = sorted(set(notes) - used)
    if stale:
        L += ["NOTES THAT MATCH NO DIFFERENCE: " + "; ".join(stale), ""]
    summary = {"sections": n["sections"], "lists": n["lists"], "identical": n["identical"],
               "differences": n["differences"], "unjustified": n["unjustified"], "stale_notes": len(stale),
               "reworded": n["reworded"]}
    L += ["# summary", f"sections compared: {summary['sections']}", f"sentences reworded: {summary['reworded']}",
          f"lists compared (sections x {len(LISTS)}): {summary['lists']}", f"lists identical: {summary['identical']}",
          f"differences: {summary['differences']}", f"unjustified: {summary['unjustified']}",
          f"notes that match no difference: {summary['stale_notes']}"]
    return "\n".join(L) + "\n", summary


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "extract":
        print(json.dumps(extract(Path(argv[1]).read_text()), indent=1))
        return 0
    if len(argv) >= 3 and argv[0] == "compare":
        notes = json.loads(Path(argv[argv.index("--notes") + 1]).read_text()) if "--notes" in argv else {}
        text, summary = compare(Path(argv[1]).read_text(), Path(argv[2]).read_text(), notes, "--compact" in argv)
        print(text, end="")
        return 1 if summary["unjustified"] or summary["stale_notes"] else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
