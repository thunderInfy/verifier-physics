"""EC s4 reader v4 (not frozen): benchmark/ec_s4/a3prime/tripwire_a3.py copied unchanged except this paragraph; the
"draft reader" below is the v4 reader, benchmark/ec_s4/v4/reader (DRAFT_READER = HERE / "reader" now names it).

EC s4, amendment A3' (DRAFT, not frozen): the package tripwire with the semantic allowance.

The A2 + A2.1 scan is the frozen one (benchmark/ec_s4/run/tripwire.py, loaded with the frozen reader's ec_jl, both
unchanged). A3' then takes its hits one by one. A hit is discharged only when one of these holds; otherwise it stays
and the package's keys are UNKNOWN 'package-level overload', as under A2:

  (a) A3'-2: it lies in a `@static if` branch that the package's DEFAULT preferences do not select (the setting and
      value are recorded). A hit in a `@static if` whose condition is not decided statically stays.
  (b) A3'-1/3: it is in src/ and the draft reader's judgment of its name (ec_pm.judge over every src/ file: all
      number methods of the name read and reduced to the math function, or to the log mean for ln_mean /
      inv_ln_mean) accepts it. Tag [overload:package-math].
  (c) A3'-4: it is in ext/ and is a device override (`@device_override ...`): a method for the GPU method table,
      not CPU dispatch. It is NOT read; the verdict text and the certificate carry the scope line "covers CPU
      dispatch; extension overrides in <files> are not read".
  (d) A3'-4: it is in ext/, it is not a device override, and the judgment of its name over src/ plus that ext file
      accepts it (the extension's CPU method is read like a src/ one).

Operator hits (+ - * /) and unparsed signatures are never discharged. The reader reads src/ only (D1 as run); this
module is the only place ext/ is looked at.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DRAFT_READER = HERE / "reader"
FROZEN_RUN = ROOT / "benchmark" / "ec_s4" / "run"
FROZEN_READER = ROOT / "benchmark" / "ec_s4" / "reader"
SCOPE_LINE = "covers CPU dispatch; extension overrides in {files} are not read"


def _load_frozen_tripwire():
    """The frozen A2 tripwire with the FROZEN ec_jl, without leaving either in sys.modules / sys.path."""
    names = ("ec_jl", "tripwire")
    stash = {m: sys.modules.pop(m) for m in names if m in sys.modules}
    path_before = list(sys.path)
    sys.path.insert(0, str(FROZEN_RUN))
    sys.path.insert(0, str(FROZEN_READER))
    try:
        t = importlib.import_module("tripwire")
        assert Path(t.J.__file__).resolve().parent == FROZEN_READER, t.J.__file__
    finally:
        for m in names:
            sys.modules.pop(m, None)
        sys.modules.update(stash)
        sys.path[:] = path_before
    return t


A2 = _load_frozen_tripwire()
if str(DRAFT_READER) not in sys.path:
    sys.path.insert(0, str(DRAFT_READER))
import ec_jl as J  # noqa: E402  (draft)
import ec_pm as PM  # noqa: E402  (draft)
import ec_reader as R  # noqa: E402  (draft)
assert Path(J.__file__).resolve().parent == DRAFT_READER, J.__file__


def _dead_or_undecided(path, text, prefs, line):
    """('dead', record, branch) / ('undecided', record) / None for a definition at `line` of the file."""
    try:
        fx = J.index_file(path, text, prefs)
    except J.JuliaParseError:
        return None
    for rec in fx.static_ifs:
        lo, hi = rec["lines"][0][0], rec["lines"][-1][1]
        if not lo <= line <= hi:
            continue
        if rec["selected"] is None:
            return ("undecided", rec)
        for i, (a, b) in enumerate(rec["lines"]):
            if a <= line <= b and i != rec["selected"]:
                return ("dead", rec, i)
    return None


def _is_device_override(text, line):
    """The definition starting on `line` carries @device_override among its leading macros."""
    try:
        toks = J.tokenize(text)
    except J.JuliaParseError:
        return False
    for j, t in enumerate(toks):
        if t.line != line or t.kind != "macro":
            continue
        if j > 0 and toks[j - 1].kind not in ("nl",) and not (toks[j - 1].kind == "op" and toks[j - 1].text == ";") \
                and toks[j - 1].kind != "macro":
            continue
        k = j
        while k < len(toks) and toks[k].kind == "macro":
            if toks[k].text == "device_override":
                return True
            k += 1
        return False
    return False


def judge_package(src_files: dict, ext_files: dict | None = None) -> dict:
    """A3' tripwire over one package: src_files / ext_files map repo-relative paths (src/..., ext/...) to text."""
    ext_files = ext_files or {}
    allf = dict(src_files) | dict(ext_files)
    hits = A2.scan_package(sorted(allf.items()))
    src = R.Source(src_files)
    prefs = src.prefs
    out = {"a2_hits": [h.__dict__ for h in hits], "a2_fired": bool(hits), "discharged": [], "remaining": [],
           "scope_files": [], "preference_settings": [], "tags": []}

    def setting(rec):
        for s in rec["settings"]:
            s = {k: s[k] for k in ("setting", "value", "constant", "where")}
            if s not in out["preference_settings"]:
                out["preference_settings"].append(s)

    for h in hits:
        rec = {"name": h.name, "where": h.where, "form": h.form, "why": h.why}
        path, line = h.where.rsplit(":", 1)
        line = int(line)
        if h.form == A2.UNPARSED or h.name in ("$", "?"):
            out["remaining"].append(rec | {"a3": "unparsed: never discharged"})
            continue
        text = allf.get(path, "")
        st = _dead_or_undecided(path, text, prefs, line)
        if st and st[0] == "dead":
            setting(st[1])
            out["discharged"].append(rec | {"a3": f"A3'-2: in the branch `{st[1]['conds'][st[2]] or 'else'}` of "
                                                  f"the @static if at {path}:{st[1]['line']}, not selected under "
                                                  f"the default preferences {st[1]['settings']}"})
            continue
        if st and st[0] == "undecided":
            out["remaining"].append(rec | {"a3": f"A3'-2: inside @static if at {path}:{st[1]['line']} whose "
                                                 f"condition is not decided statically ({st[1]['why']})"})
            continue
        if st is None:
            # a definition in a selected branch: record the setting that selected it
            try:
                for r in J.index_file(path, text, prefs).static_ifs:
                    if r["selected"] is not None and r["lines"][0][0] <= line <= r["lines"][-1][1]:
                        setting(r)
            except J.JuliaParseError:
                pass
        if h.name not in PM.PM_NAMES | PM.HELPERS:
            out["remaining"].append(rec | {"a3": "not a math name A3' reads (an arithmetic operator)"})
            continue
        if path.startswith("ext/"):
            if _is_device_override(text, line):
                out["discharged"].append(rec | {"a3": "A3'-4: device override (@device_override), not read"})
                if path not in out["scope_files"]:
                    out["scope_files"].append(path)
                continue
            j = PM.judge(R.Source(dict(src_files) | {path: text}), h.name)
            how = "A3'-4: a CPU method in an extension, judged with src/"
        else:
            j = PM.judge(src, h.name)
            how = "A3'-1"
        if j.ok:
            out["discharged"].append(rec | {"a3": f"{how}: accepted", "judgment": j.as_json()})
            if "overload:package-math" not in out["tags"]:
                out["tags"].append("overload:package-math")
        else:
            out["remaining"].append(rec | {"a3": f"{how}: not accepted ({j.code}: {j.detail})"})
    out["fired"] = bool(out["remaining"])
    out["scope_line"] = (SCOPE_LINE.format(files=", ".join(out["scope_files"])) if out["scope_files"] else None)
    return out


def combine(tw: dict, r: dict) -> dict:
    """The counted verdict of one key: the A3' tripwire first (as A2 was), then the reader's verdict."""
    if tw["fired"]:
        first = tw["remaining"][0]
        verdict, reason, code = "UNKNOWN", (f"package-level overload: {first['name']} at {first['where']} "
                                            f"({first['a3']})"), "package-level overload"
        tags = []
    else:
        verdict, reason, code = r["verdict"], r["reason"], r["certificate"].get("reason_code")
        tags = sorted(set(r["tags"]) | set(tw["tags"]))
    text = verdict + (f" [{', '.join(tags)}]" if tags else "") + (f": {reason}" if reason else "")
    if tw["scope_line"]:
        text += f"; {tw['scope_line']}"
    # C2: the assumptions that limit what the verdict covers go in the verdict text, like the ext/ scope line: the
    # judgments the tripwire's discharges and the reader relied on, and the preference defaults either one used
    cert = r.get("certificate") or {}
    judgments = [d["judgment"] for d in tw.get("discharged") or [] if d.get("judgment")]
    judgments += list((cert.get("static") or {}).get("package_math") or [])
    settings = list(tw.get("preference_settings") or []) + list(cert.get("preference_settings") or [])
    assumptions = PM.scope_lines(judgments, settings)
    for line in assumptions:
        text += f"; {line}"
    return {"verdict": verdict, "reason": reason, "reason_code": code, "tags": tags,
            "scope_line": tw["scope_line"], "scope_assumptions": assumptions, "verdict_text": text}
