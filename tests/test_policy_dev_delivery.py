"""The delivery check (benchmark/policy_dev/delivery_check.py) on a SYNTHETIC session record.

No session record of a real reader is in this repository, and none is read here. The record below is built from
what the script parses: one JSON object per line; a line counts when `type` is "user" and `parent_tool_use_id` is
empty; inside it, the `tool_result` blocks of `message.content`, whose `content` is a string or a list of text
blocks. Six synthetic items, one case each:

  synthetic:01  every field delivered whole (one of them only as a JSON literal with \\u escapes, one through a
                file view with line numbers)
  synthetic:02  `scheme` cut by the reader at 300 characters                               -> partial
  synthetic:03  `scheme` delivered in two slices of 200 or more characters                  -> sliced
  synthetic:04  `sentence` present only in `tool_use_result`, not in `message.content`     -> not delivered
  synthetic:05  `sentence` present only in the result of a sub-session                      -> not delivered
  synthetic:06  `hypotheses` (a list) with one of its strings missing                       -> partial
"""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "benchmark" / "policy_dev" / "delivery_check.py"

_spec = importlib.util.spec_from_file_location("delivery_check", SCRIPT)
dc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dc)


def words(tag, n):
    """n distinct words, so that no piece of one text occurs in another."""
    return " ".join(f"{tag}{i:03d}" for i in range(n))


def item(n, sentence=None):
    t = f"i{n}"
    return {"id": f"synthetic:{n:02d}",
            "sentence": sentence or f"Sentence of item {n}: " + words(t + "s", 12),
            "scheme": {"definition": words(t + "d", 120), "location": f"eq. ({n}.1), p. {n}"},
            "hypotheses": [{"hypothesis": words(t + "h", 20), "location": f"p. {n}0"},
                           {"hypothesis": words(t + "g", 20), "location": f"p. {n}1"}],
            "location": f"Theorem {n}.2, p. {n}7"}


ITEMS = [item(1, sentence='Item 1 has Δx ≤ 1, a "quoted" word and ' + words("i1s", 12))] + [item(n) for n in range(2, 7)]
CUT = 300          # where the reader of synthetic:02 cut the scheme text
SPLIT = 310        # where the reader of synthetic:03 split it


def shown(text, parent=None, full=None):
    """One line of a session record: a tool result as the session was shown it. `full` is the untruncated output,
    which the record keeps beside it in `tool_use_result` and which the session did not see."""
    o = {"type": "user", "parent_tool_use_id": parent,
         "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": text}]}}
    if full is not None:
        o["tool_use_result"] = {"stdout": full}
    return json.dumps(o)


def dump(v):
    return json.dumps(v, ensure_ascii=False)


def record(tmp_path):
    i1, i2, i3, i4, i5, i6 = ITEMS
    lines = ["this line is not JSON",
             json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": i4["sentence"]}]}})]
    # 01: whole. The sentence only as a JSON literal with \u escapes; the scheme through a numbered file view,
    # re-wrapped; the hypotheses as a Python repr; text blocks instead of a string for the rest.
    lines.append(shown(json.dumps(i1["sentence"], ensure_ascii=True)))
    d = i1["scheme"]["definition"]
    view = [d[:200], d[200:], "definition location", i1["scheme"]["location"]]
    lines.append(shown("\n".join(f"{k + 1:6d}\t{x}" for k, x in enumerate(view))))
    lines.append(shown(repr(i1["hypotheses"])))
    lines.append(json.dumps({"type": "user", "parent_tool_use_id": None, "message": {"content": [
        {"type": "tool_result", "content": [{"type": "text", "text": i1["id"]},
                                            {"type": "text", "text": i1["location"]}]}]}}))
    # 02: the reader's display script cut the scheme text.
    lines.append(shown(dump({k: i2[k] for k in ("id", "sentence", "hypotheses", "location")})))
    lines.append(shown(i2["scheme"]["definition"][:CUT] + "…[cut]\n" + i2["scheme"]["location"]))
    # 03: the scheme text printed in two commands.
    lines.append(shown(dump({k: i3[k] for k in ("id", "sentence", "hypotheses", "location")})))
    lines.append(shown(i3["scheme"]["definition"][:SPLIT]))
    lines.append(shown(i3["scheme"]["definition"][SPLIT:] + "\n" + i3["scheme"]["location"]))
    # 04: the tool shortened the output to a preview; the full text is only in tool_use_result.
    lines.append(shown(dump({k: i4[k] for k in ("id", "scheme", "hypotheses", "location")})))
    lines.append(shown("Output too large. Preview: Sentence of", full=i4["sentence"]))
    # 05: the sentence was shown to a sub-session only.
    lines.append(shown(dump({k: i5[k] for k in ("id", "scheme", "hypotheses", "location")})))
    lines.append(shown(i5["sentence"], parent="toolu_sub"))
    # 06: the second hypothesis was never printed.
    lines.append(shown(dump({k: i6[k] for k in ("id", "sentence", "scheme", "location")})))
    lines.append(shown(dump(i6["hypotheses"][:1])))
    items = tmp_path / "items.jsonl"
    items.write_text("".join(dump(i) + "\n" for i in ITEMS))
    session = tmp_path / "session.jsonl"
    session.write_text("\n".join(lines) + "\n")
    return items, session


def test_the_six_cases(tmp_path):
    res = dc.check(*record(tmp_path))
    assert res["pairs"] == 6 * 5 and res["tool_results"] == 15     # the sub-session's result is not counted
    assert res["counts"] == {"whole": 25, "sliced": 1, "partial": 4}
    got = {(r["id"], r["field"]): r for r in res["not_whole"]}
    assert set(got) == {("synthetic:02", "scheme"), ("synthetic:03", "scheme"), ("synthetic:04", "sentence"),
                        ("synthetic:05", "sentence"), ("synthetic:06", "hypotheses")}

    n = lambda s: len(dc.squash(s))
    keys = n("definition") + n("location")

    cut = got["synthetic:02", "scheme"]                       # cut by the reader
    sch = ITEMS[1]["scheme"]
    assert cut["class"] == "partial"
    assert cut["chars"] == keys + n(sch["definition"]) + n(sch["location"])
    assert cut["covered"] == keys + n(sch["definition"][:CUT]) + n(sch["location"])

    sliced = got["synthetic:03", "scheme"]                    # two slices, each of 200 or more characters
    d = ITEMS[2]["scheme"]["definition"]
    assert n(d[:SPLIT]) >= dc.MIN_PIECE and n(d[SPLIT:]) >= dc.MIN_PIECE
    assert sliced["class"] == "sliced" and sliced["covered"] == sliced["chars"]

    for i in ("synthetic:04", "synthetic:05"):                # only in tool_use_result / only in a sub-session
        r = got[i, "sentence"]
        # A text shorter than MIN_PIECE is covered whole or not at all: the preview's first words count for nothing.
        assert r["class"] == "partial" and r["covered"] == 0 and r["chars"] == n(ITEMS[int(i[-1]) - 1]["sentence"])

    lst = got["synthetic:06", "hypotheses"]                   # a list with one string missing
    h = ITEMS[5]["hypotheses"]
    assert lst["class"] == "partial"
    assert lst["chars"] - lst["covered"] == n(h[1]["hypothesis"]) + n(h[1]["location"])


def test_slices_shorter_than_the_minimum_do_not_count():
    t = dc.squash(words("x", 120))
    corpus = "\0".join(t[k:k + 100] for k in range(0, len(t), 100))
    assert dc.covered(t, corpus) == ("partial", 0)
    corpus = "\0".join(t[k:k + 250] for k in range(0, len(t), 250))
    assert dc.covered(t, corpus) == ("sliced", len(t))
    assert dc.covered(t, t) == ("whole", len(t))


def test_command_line_and_json_output(tmp_path, capsys):
    items, session = record(tmp_path)
    out = tmp_path / "out.json"
    assert dc.main([str(items), str(session), "--json", str(out)]) == 0
    printed = capsys.readouterr().out
    assert "(item, field) pairs: 30; whole 25, sliced 1, partial 4" in printed
    assert json.loads(out.read_text())["counts"] == {"whole": 25, "sliced": 1, "partial": 4}
    assert dc.main([str(items)]) == 2


def test_docstring_states_what_is_searched_and_the_limits():
    doc = " ".join(dc.__doc__.split())
    for phrase in ("only message.content, not tool_use_result", "Delivery is not attention",
                   "Only strings are matched", "a spelling the script does not foresee counts as not delivered",
                   "outside this repository"):
        assert phrase in doc, phrase
