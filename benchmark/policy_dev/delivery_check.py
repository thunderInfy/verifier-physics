"""Delivery check for the readers of the reading-policy measurement (post hoc, ours; announced in section 9.3 of
benchmark/READING_POLICY_PREREG.md before any round-2 reader existed, and run on the two round-1 readers first).

Usage: python3 -I benchmark/policy_dev/delivery_check.py benchmark/policy_dev/stripped_all.jsonl SESSION_RECORD.jsonl [--json OUT]

Question answered: for each (item, field) of the items file, was the complete text of the field delivered to the
reader session, i.e. does it occur in the tool output that the session received?

What a session record is: the stream of what one reader session was shown, one JSON object per line, kept by us
outside this repository. No session record of a real reader is in this repository; the test of this script
(tests/test_policy_dev_delivery.py) builds a synthetic one.

What is searched: only message.content, not tool_use_result. That is, only `message.content` of the top-level
tool results in the record (what the top-level session was shown, after any truncation by the tool). NOT
`tool_use_result`, which can hold output the session never saw, and not the results of sub-sessions
(`parent_tool_use_id` set).

A field counts as
  whole   its text occurs in the delivered output in one piece;
  sliced  not in one piece, but it is covered from start to end by consecutive pieces of at least MIN_PIECE
          (200) characters, each of which occurs in the delivered output (a reader may print a long field in
          slices);
  partial otherwise; the number of characters covered from the start is given.
For a field that is a list or an object, every string inside it must pass, and the worst class is reported.
Comparison ignores all whitespace (tools re-wrap and number lines); a field is searched as raw text and as the
inside of its JSON string literal (with and without \\u escapes) and of its Python repr, since a reader may print
any of these. A spelling this list does not foresee counts as not delivered: read the reader's print commands
before quoting a number (checked on the two round-1 reader sessions, where the non-whole fields are explained by
explicit truncation in the readers' own scripts, e.g. d[:450], h[:90], s[:280]).

Limits. Delivery is not attention. Only strings are matched: numbers and booleans inside a field are not
checked, and a spelling the script does not foresee counts as not delivered. Text delivered twice or out of
order counts. The session records are kept by the team, not in this repository, so the numbers this script gives
for a real reader cannot be reproduced from the repository alone.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FIELDS = ("id", "sentence", "scheme", "hypotheses", "location")
MIN_PIECE = 200
WS = re.compile(r"\s+")


NUMBERED = re.compile(r"^\s*\d+\t", flags=re.M)


def squash(s: str) -> str:
    return WS.sub("", s)


def shown(s: str) -> str:
    """One tool result as searched: if every line carries the file viewer's line-number prefix, the prefixes are
    removed first (they would otherwise split a field that spans lines)."""
    lines = s.splitlines()
    if lines and all(NUMBERED.match(x) for x in lines if x.strip()):
        s = NUMBERED.sub("", s)
    return squash(s)


def delivered_text(session_path) -> tuple[str, int]:
    """All tool output shown to the top-level session, whitespace removed, results joined by NUL."""
    parts = []
    for line in Path(session_path).read_text(errors="replace").splitlines():
        try:
            o = json.loads(line)
        except ValueError:
            continue
        if o.get("type") != "user" or o.get("parent_tool_use_id"):
            continue
        content = (o.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_result":
                continue
            c = block.get("content")
            if isinstance(c, str):
                parts.append(shown(c))
            elif isinstance(c, list):
                parts.extend(shown(b.get("text", "")) for b in c if isinstance(b, dict) and b.get("type") == "text")
    return "\0".join(parts), len(parts)


def spellings(s: str) -> list[str]:
    out = [squash(s)]
    for ascii_ in (False, True):
        lit = squash(json.dumps(s, ensure_ascii=ascii_)[1:-1])
        if lit not in out:
            out.append(lit)
    rep = squash(repr(s)[1:-1])        # a reader may print a Python object: print(item["scheme"])
    if rep not in out:
        out.append(rep)
    return out


def covered(t: str, corpus: str) -> tuple[str, int]:
    """(class, characters covered from the start) for one squashed spelling."""
    if not t or t in corpus:
        return "whole", len(t)
    pos = 0
    while pos < len(t):
        rest = len(t) - pos
        need = min(MIN_PIECE, rest)
        if t[pos:pos + need] not in corpus:
            return "partial", pos
        lo, hi = need, rest            # the longest prefix of t[pos:] in the corpus (prefix presence is monotone)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if t[pos:pos + mid] in corpus:
                lo = mid
            else:
                hi = mid - 1
        pos += lo
    return "sliced", len(t)


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from strings(v)


ORDER = {"whole": 0, "sliced": 1, "partial": 2}


def check_field(value, corpus: str) -> dict:
    worst, n_total, n_cov = "whole", 0, 0
    for s in strings(value):
        best = max((covered(t, corpus) + (len(t),) for t in spellings(s)),
                   key=lambda r: (-ORDER[r[0]], r[1] / r[2] if r[2] else 1))
        cls, cov, n = best
        n_total, n_cov = n_total + n, n_cov + cov
        if ORDER[cls] > ORDER[worst]:
            worst = cls
    return {"class": worst, "chars": n_total, "covered": n_cov}


def check(items_path, session_path) -> dict:
    corpus, n_results = delivered_text(session_path)
    rows, counts = [], {"whole": 0, "sliced": 0, "partial": 0}
    for line in Path(items_path).read_text().splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        for f in FIELDS:
            r = {"id": item["id"], "field": f, **check_field(item[f], corpus)}
            counts[r["class"]] += 1
            rows.append(r)
    return {"session": str(session_path), "tool_results": n_results, "delivered_chars": len(corpus),
            "pairs": len(rows), "counts": counts, "not_whole": [r for r in rows if r["class"] != "whole"]}


def main(argv: list[str]) -> int:
    args = list(argv)
    out = None
    if "--json" in args:
        i = args.index("--json")
        out = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        return 2
    res = check(*args)
    c = res["counts"]
    print(f"{res['session']}: {res['tool_results']} tool results, {res['delivered_chars']} characters delivered")
    print(f"(item, field) pairs: {res['pairs']}; whole {c['whole']}, sliced {c['sliced']}, partial {c['partial']}")
    for r in res["not_whole"][:60]:
        print(f"  {r['class']:7s} {r['id']} {r['field']}: {r['covered']}/{r['chars']} characters")
    if out:
        Path(out).write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
