"""v4 control suite: every outcome change against arm S's v3c runs and against the revision-9 signing rerun.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/harness/controls-v4/crosscheck.py   # writes CROSSCHECK.md

Adapted from fresh-writer/signing-rev9/compare.py (which stays as it is). For each control (C1-C5, D1) it reads this
folder's equiv.py outputs at N and 2N (`controls.py run <C> [--heartbeats 2N]`) and compares them, unit by unit
(outcome and direction):
  (a) with the expected labels (`controls.expected_of`: v3c's files, copied byte for byte, EXPECTED.md), an expected
      LAM-CONVENTION being met by an LC-* label (revision 9's split), counted apart;
  (b) with `fresh-writer/harness/controls-v3c/` and with `fresh-writer/signing-rev9/controls/` (both read only). Each
      change gets a category: "rename" (LAM-CONVENTION -> LC-*, revision 9's LC split, which v3c predates),
      "polarity" (MISMATCH polarity -> STRUCTURE_DIFFERS or UNDECIDED, v4's rule, CHANGES.md 5.1), or "other"
      (no documented rule: reported as unexplained);
and counts HARNESS_ERROR, units without fnf/fbt/rnf all proved, perm_σ, obligations, and every polarity certificate
(pol_dom, pol_eq, the point). It checks that each run read the committed statements and references and skipped none.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE.parent
sys.path.insert(0, str(HARNESS))
sys.dont_write_bytecode = True
import controls  # noqa: E402
import leanrun  # noqa: E402

FW = HARNESS.parents[1] / "fresh-writer"
REFS = [("v3c", FW / "harness" / "controls-v3c"), ("signing-rev9", FW / "signing-rev9" / "controls")]
CONTROLS = ("c1", "c2", "c3", "c4", "c5", "d1")
TAGS = (("N", ""), ("2N", "_2N"))
LC = ("LC-PROVED", "LC-FALSE", "LC-UNDECIDED")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load(p: Path) -> dict | None:
    return json.loads(p.read_text()) if p.is_file() else None


def od(u: dict | None) -> tuple:
    u = u or {}
    return u.get("outcome"), u.get("direction")


def fmt(t: tuple) -> str:
    return f"{t[0]} {t[1] or ''}".strip()


def category(old: tuple, new: tuple) -> str:
    if old[0] == "LAM-CONVENTION" and new[0] in LC and old[1] == new[1]:
        return "rename"
    if old == ("MISMATCH", "polarity") and new[0] in ("STRUCTURE_DIFFERS", "UNDECIDED"):
        return "polarity"
    return "other"


def changes(mine: dict, old: dict) -> list[dict]:
    out = []
    for k in sorted(set(mine["units"]) | set(old["units"])):
        a, b = od(old["units"].get(k)), od(mine["units"].get(k))
        if a != b:
            out.append({"unit": k, "old": fmt(a), "new": fmt(b), "category": category(a, b),
                        "new_match": b[0] == "MATCH"})
    return out


def control(c: str) -> tuple[dict, list[str]]:
    exp = controls.expected_of(c)
    stm_sha = sha256((controls.CTRL / f"{c}_statements.json").read_bytes())
    refs_sha = sha256((controls.DATA / "references.json").read_bytes())
    row: dict = {"control": c.upper()}
    L = [f"## {c.upper()}", ""]
    runs = {}
    for tag, suf in TAGS:
        g = load(HERE / f"{c}_equiv{suf}.json")
        runs[tag] = g
        if g is None:
            row[tag] = None
            L += [f"**{tag}: no output** (the run did not finish).", ""]
            continue
        rows = controls.compare_one(exp, g)
        for r in rows:
            r["renamed"] = r["expected"] == "LAM-CONVENTION" and r["got"] in LC and r["exp_dir"] == r["got_dir"]
        bad = [r for r in rows if not (r["agree"] or r["renamed"])]
        ren = [r for r in rows if r["renamed"]]
        he = sorted(k for k, u in g["units"].items() if u.get("outcome") == "HARNESS_ERROR")
        nf = sorted(k for k, u in g["units"].items()
                    if not all((u.get("normal_form") or {}).get(x) is True for x in ("fnf", "fbt", "rnf")))
        pa = {(k, s): v for k, u in g["units"].items() for s, v in (u.get("perm") or {}).items()}
        proved = sum(v.get("perm") is True for v in pa.values())
        inp = g.get("inputs", {})
        inputs_ok = inp.get("statements_sha256") == stm_sha and inp.get("refs_sha256") == refs_sha \
            and not inp.get("skipped")
        pol = sorted(k for k, u in g["units"].items()
                     if any(o.startswith("pol_") for o in (u.get("obligations") or {})))
        r = {"agree": len(rows) - len(bad), "of": len(rows), "renamed": len(ren), "he": len(he), "nf": len(nf),
             "planned": len(pa), "proved": proved, "inputs_ok": inputs_ok, "obligations": g.get("obligations"),
             "heartbeats_ok": g.get("heartbeats") == leanrun.HEARTBEATS * (2 if tag == "2N" else 1)}
        L += [f"### {tag} ({g.get('heartbeats')} heartbeats; scoring {g.get('scoring')!r}; {g.get('obligations')} "
              f"obligations in {g.get('lean_files')} Lean file(s))", "",
              f"- Counts: {g['counts']}",
              f"- Inputs: statements sha256 {'= the committed file' if inputs_ok else '**NOT the committed inputs**'}"
              f" ({inp.get('statements_sha256')}), references.json {refs_sha[:12]}..., skipped {inp.get('skipped')}",
              f"- Agree with the expected labels: **{r['agree']} of {r['of']}** ({len(ren)} of them an expected "
              "LAM-CONVENTION met by an LC-* label)" + ("" if not bad else ": disagreements " + "; ".join(
                  f"{x['id']}: expected {x['expected']} {x['exp_dir'] or ''}, got {x['got']} {x['got_dir'] or ''}"
                  for x in bad))]
        for name, d in REFS:
            old = load(d / f"{c}_equiv{suf}.json")
            if old is None:
                L.append(f"- Against {name} at {tag}: no run")
                continue
            ch = changes(g, old)
            n = {k: sum(x["category"] == k for x in ch) for k in ("rename", "polarity", "other")}
            r[name] = n
            r[name + "_new_match"] = sum(x["new_match"] for x in ch)
            L.append(f"- Against {name} at {tag}: **{len(ch)}** changes (rename {n['rename']}, polarity "
                     f"{n['polarity']}, other **{n['other']}**; newly MATCH {r[name + '_new_match']}); obligations "
                     f"{old.get('obligations')} -> {g.get('obligations')}"
                     + "".join(f"\n  - [{x['category']}] {x['unit']}: {x['old']} -> {x['new']}" for x in ch))
        L += [f"- HARNESS_ERROR: **{len(he)}**" + (": " + "; ".join(he) if he else ""),
              f"- Units without fnf, fbt and rnf all proved: {len(nf)}" + (": " + "; ".join(nf) if nf else ""),
              f"- perm_σ: {len(pa)} planned σ, proved {proved}",
              f"- Polarity certificates (units with pol_* obligations): {len(pol)}"
              + "".join(f"\n  - {k}: {fmt(od(g['units'][k]))}; "
                        + ", ".join(f"{o} {'proved' if v else 'NOT proved'}"
                                    for o, v in sorted(g['units'][k]['obligations'].items()))
                        + f"; point {json.dumps(g['units'][k].get('polarity_point'))}" for k in pol), ""]
        row[tag] = r
    if runs["N"] and runs["2N"]:
        ch = changes(runs["2N"], runs["N"])
        row["n_vs_2n"] = len(ch)
        L += [f"N against 2N: {len(ch)} outcome or direction changes"
              + ("".join(f"\n  - {x['unit']}: {x['old']} -> {x['new']}" for x in ch)), ""]
    return row, L


def main() -> int:
    rows, body = [], []
    for c in CONTROLS:
        r, L = control(c)
        rows.append(r)
        body += L

    def cell(r: dict, f) -> str:
        return " / ".join("no output" if r.get(t) is None else f(r[t]) for t, _ in TAGS)

    def ch(name: str):
        return lambda x: (f"{sum(x[name].values())} ({x[name]['rename']}/{x[name]['polarity']}/"
                          f"**{x[name]['other']}**)") if name in x else "no run"

    head = ["# controls-v4: changes against v3c and signing-rev9 (generated by `controls-v4/crosscheck.py`; "
            "do not edit)", "",
            f"N = {leanrun.HEARTBEATS} heartbeats, 2N = {2 * leanrun.HEARTBEATS}. Change categories: rename "
            "(LAM-CONVENTION -> LC-*, revision 9's LC split) / polarity (MISMATCH polarity -> STRUCTURE_DIFFERS or "
            "UNDECIDED, CHANGES.md 5.1) / **other** (no documented rule).", "",
            "| control | agree / expected N / 2N | vs v3c N / 2N (rename/polarity/other) | vs signing-rev9 N / 2N | "
            "newly MATCH (v3c, rev9) | N vs 2N | HARNESS_ERROR N / 2N | perm_σ proved/planned N / 2N | "
            "obligations N / 2N | inputs ok |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        head.append(
            "| " + " | ".join([
                r["control"],
                cell(r, lambda x: f"{x['agree']}/{x['of']}"),
                cell(r, ch("v3c")),
                cell(r, ch("signing-rev9")),
                cell(r, lambda x: f"{x.get('v3c_new_match', '-')}, {x.get('signing-rev9_new_match', '-')}"),
                str(r.get("n_vs_2n", "-")),
                cell(r, lambda x: str(x["he"])),
                cell(r, lambda x: f"{x['proved']}/{x['planned']}"),
                cell(r, lambda x: str(x["obligations"])),
                cell(r, lambda x: "yes" if x["inputs_ok"] and x["heartbeats_ok"] and x["nf"] == 0 else "**no**"),
            ]) + " |")
    other = sum(r[t][n]["other"] for r in rows for t, _ in TAGS if r.get(t) for n in ("v3c", "signing-rev9")
                if n in r[t])
    newm = sum(r[t].get(n + "_new_match", 0) for r in rows for t, _ in TAGS if r.get(t) for n in ("v3c", "signing-rev9"))
    head += ["", f"Unexplained (other) changes, all controls and both comparators: **{other}**; newly MATCH: "
             f"**{newm}**.", ""]
    (HERE / "CROSSCHECK.md").write_text("\n".join(head + body) + "\n")
    print(f"wrote {HERE / 'CROSSCHECK.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
