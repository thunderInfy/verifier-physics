"""Revision 9 control rerun: compare signing-rev9/controls/ with the expected labels and with controls-v3c.

Usage (from the repository root):
  uv run python research/next-paper/fresh-writer/signing-rev9/compare.py --tree <rev 9 harness tree sha>

Adapted from signing/compare.py (which stays as it is). For each control (C1-C5, D1) it reads the rerun's equiv.py
outputs at N and 2N (signing-rev9/controls/<c>_equiv[_2N].json, run by run_controls.sh) and compares them, unit by
unit (outcome and direction):
  (a) with the expected labels the harness uses (controls.expected_of, harness/ imported read-only), where an expected
      LAM-CONVENTION (an old label) is met by any of LC-PROVED / LC-FALSE / LC-UNDECIDED (the revision 9 split) and
      counted apart as a rename;
  (b) with the committed v3c runs of the same control (harness/controls-v3c/<c>_equiv[_2N].json): every change is
      listed, with its category: "rename" (LAM-CONVENTION -> LC-*) or "other" (needs an explanation in RESULT.md);
and counts HARNESS_ERROR, units without fnf/fbt/rnf all proved, every perm_σ answer, and the normalizers (rewritten,
certified, escapes, uncertified). It checks that each run read the committed v3c statements and references and
skipped nothing. Writes signing-rev9/controls/COMPARE.md, changes.json, then SHA256SUMS (every other file of that
folder). No branch commit id is written anywhere (they change on rebase): only tree shas.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW = HERE.parent
HARNESS = FW / "harness"
OUT = HERE / "controls"
ROOT = FW.parents[2]
CONTROLS = ("c1", "c2", "c3", "c4", "c5", "d1")
TAGS = (("N", ""), ("2N", "_2N"))
LC = ("LC-PROVED", "LC-FALSE", "LC-UNDECIDED")

sys.path.insert(0, str(HARNESS))
sys.dont_write_bytecode = True                         # nothing written under harness/, not even __pycache__
import controls  # noqa: E402
import leanrun  # noqa: E402


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def load(p: Path) -> dict | None:
    return json.loads(p.read_text()) if p.is_file() else None


def od(u: dict | None) -> tuple:
    u = u or {}
    return u.get("outcome"), u.get("direction")


def fmt(t: tuple) -> str:
    return f"{t[0]} {t[1] or ''}".strip()


def category(old: tuple, new: tuple) -> str:
    return "rename" if old[0] == "LAM-CONVENTION" and new[0] in LC and old[1] == new[1] else "other"


def changes(mine: dict, old: dict) -> list[dict]:
    ks = sorted(set(mine["units"]) | set(old["units"]))
    out = []
    for k in ks:
        a, b = od(old["units"].get(k)), od(mine["units"].get(k))
        if a != b:
            u = mine["units"].get(k) or {}
            out.append({"unit": k, "v3c": fmt(a), "rev9": fmt(b), "category": category(a, b),
                        "normalized": u.get("normalized"), "obligations": u.get("obligations"),
                        "certificates": u.get("certificates"), "normalize_notes": u.get("normalize_notes")})
    return out


def agree_rows(exp: dict, got: dict) -> list[dict]:
    rows = []
    for r in controls.compare_one(exp, got):
        renamed = r["expected"] == "LAM-CONVENTION" and r["got"] in LC and r["exp_dir"] == r["got_dir"]
        rows.append({**r, "agree": r["agree"] or renamed, "renamed": renamed})
    return rows


def perm_answers(g: dict) -> dict[tuple[str, str], dict]:
    return {(k, s): v for k, u in g["units"].items() for s, v in (u.get("perm") or {}).items()}


def control(c: str) -> tuple[dict, list[str], dict]:
    exp = controls.expected_of(c)
    stm_sha = sha256((controls.CTRL / f"{c}_statements.json").read_bytes())
    refs_sha = sha256((HARNESS / "data" / "references.json").read_bytes())
    row, record = {"control": c.upper()}, {}
    L = [f"## {c.upper()}", ""]
    runs = {}
    for tag, suf in TAGS:
        g = load(OUT / f"{c}_equiv{suf}.json")
        v3c = load(controls.CTRL / f"{c}_equiv{suf}.json")
        runs[tag] = g
        if g is None:
            row[tag] = None
            L += [f"**{tag}: no output** (the run did not finish). Counted as a failed control.", ""]
            continue
        hb = leanrun.HEARTBEATS * (2 if tag == "2N" else 1)
        rows = agree_rows(exp, g)
        bad = [r for r in rows if not r["agree"]]
        ren = [r for r in rows if r["renamed"]]
        ch = changes(g, v3c)
        other = [x for x in ch if x["category"] == "other"]
        he = sorted(k for k, u in g["units"].items() if u.get("outcome") == "HARNESS_ERROR")
        nf = sorted(k for k, u in g["units"].items()
                    if not all((u.get("normal_form") or {}).get(x) is True for x in ("fnf", "fbt", "rnf")))
        pa = perm_answers(g)
        proved = sum(v.get("perm") is True for v in pa.values())
        not_proved = sorted(f"{k} σ {s}" for (k, s), v in pa.items() if v.get("perm") is not True)
        inputs_ok = (g.get("inputs", {}).get("statements_sha256") == stm_sha
                     and g.get("inputs", {}).get("refs_sha256") == refs_sha and not g.get("inputs", {}).get("skipped"))
        nz = g.get("normalizer") or {}
        rewritten = sorted(k for k, u in g["units"].items()
                           if (u.get("normalized") or {}).get("N1") or (u.get("normalized") or {}).get("N2"))
        row[tag] = {"agree": len(rows) - len(bad), "of": len(rows), "renamed": len(ren), "changes": len(ch),
                    "other": len(other), "he": len(he), "planned": len(pa), "proved": proved, "nf": len(nf),
                    "inputs_ok": inputs_ok, "heartbeats_ok": g.get("heartbeats") == hb, "scoring": g.get("scoring"),
                    "rewritten": len(rewritten), "certified": nz.get("certified"),
                    "escapes": len(nz.get("escapes", [])), "uncertified": len(nz.get("uncertified", []))}
        record[tag] = {"changes": ch, "rewritten": rewritten, "escapes": nz.get("escapes", []),
                       "uncertified": nz.get("uncertified", []), "harness_error": he,
                       "disagree": [{k: r[k] for k in ("id", "expected", "exp_dir", "got", "got_dir")} for r in bad]}
        L += [f"### {tag} ({g.get('heartbeats')} heartbeats; scoring {g.get('scoring')!r}; {g.get('obligations')} "
              f"obligations in {g.get('lean_files')} Lean file(s))", "",
              f"- Counts: {g['counts']}",
              f"- Inputs: statements sha256 {'= the committed v3c file' if inputs_ok else '**NOT the v3c inputs**'}"
              f" ({g.get('inputs', {}).get('statements_sha256')}), references.json {refs_sha[:12]}..., skipped "
              f"{g.get('inputs', {}).get('skipped')}",
              f"- Agree with the expected labels: **{len(rows) - len(bad)} of {len(rows)}** ({len(ren)} of them an "
              "expected LAM-CONVENTION met by an LC-* label)"
              + ("" if not bad else ": disagreements " + "; ".join(
                  f"{r['id']}: expected {r['expected']} {r['exp_dir'] or ''}, got {r['got']} {r['got_dir'] or ''}"
                  for r in bad)),
              f"- Outcome or direction changes against controls-v3c at {tag}: **{len(ch)}** (rename {len(ch) - len(other)}"
              f", other **{len(other)}**)" + ("".join(f"\n  - [{x['category']}] {x['unit']}: {x['v3c']} -> {x['rev9']}"
                                                     for x in ch)),
              f"- HARNESS_ERROR: **{len(he)}**" + (": " + "; ".join(he) if he else ""),
              f"- Units without fnf, fbt and rnf all proved: {len(nf)}" + (": " + "; ".join(nf) if nf else ""),
              f"- perm_σ: {len(pa)} planned σ, proved {proved}"
              + (": not proved " + "; ".join(not_proved) if not_proved else ""),
              f"- Normalizers: rewritten {len(rewritten)}, certified {nz.get('certified')}, escapes "
              f"{len(nz.get('escapes', []))}, uncertified {len(nz.get('uncertified', []))}"
              + ("".join(f"\n  - rewritten: {k} ({json.dumps(g['units'][k]['normalized'])}) -> "
                         f"{g['units'][k]['outcome']} {g['units'][k].get('direction') or ''}" for k in rewritten)), ""]
    if runs["N"] and runs["2N"]:
        ch = changes(runs["2N"], runs["N"])
        row["n_vs_2n"] = len(ch)
        record["n_vs_2n"] = ch
        L += [f"N against 2N (this rerun): {len(ch)} outcome or direction changes" + (
            ": " + "; ".join(f"{x['unit']}: {x['v3c']} -> {x['rev9']}" for x in ch) if ch else ""), ""]
    return row, L, record


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree", required=True, help="the revision 9 harness tree sha (the pin)")
    a = ap.parse_args(argv)
    tree_now = git("rev-parse", "HEAD:research/next-paper/fresh-writer/harness")
    dirty = git("status", "--porcelain", "--", str(HARNESS.relative_to(ROOT)))
    rows, body, rec = [], [], {}
    for c in CONTROLS:
        r, L, x = control(c)
        rows.append(r)
        body += L
        rec[c] = x

    def cell(r: dict, tag: str, f) -> str:
        return "no output" if r.get(tag) is None else f(r[tag])

    ok = all(r.get(t) and r[t]["agree"] == r[t]["of"] and r[t]["other"] == 0 and r[t]["he"] == 0
             and r[t]["proved"] == r[t]["planned"] and r[t]["inputs_ok"] and r[t]["heartbeats_ok"] and r[t]["nf"] == 0
             for r in rows for t in ("N", "2N"))
    he_total = sum(r[t]["he"] for r in rows for t in ("N", "2N") if r.get(t))
    head = ["# Revision 9 control rerun: expected vs got (generated by `signing-rev9/compare.py`; do not edit)", "",
            f"- Harness tree (the revision 9 pin): `{a.tree}`",
            f"- Harness tree at the commit this file was written from: `{tree_now}` "
            f"({'= the pin' if tree_now == a.tree else '**differs from the pin**'}); uncommitted changes under "
            f"harness/: {'none' if not dirty else '**' + dirty.replace(chr(10), '; ') + '**'}",
            f"- `leanrun.HEARTBEATS` (N): {leanrun.HEARTBEATS}; 2N = {2 * leanrun.HEARTBEATS}",
            "- Inputs: the committed `harness/controls-v3c/<c>_statements.json` and `<c>_ids.json`, read in place; "
            "expected labels from `controls.expected_of` (v3c's committed expected files; an expected LAM-CONVENTION "
            "is met by an LC-* label); runs by `signing-rev9/run_controls.sh` (`harness/equiv.py --statements ... "
            "--ids ... --out signing-rev9/controls/<c>_equiv[_2N].json --errors ... [--heartbeats 2N]`).",
            "",
            "| control | agree / expected N | agree / expected 2N | changes vs v3c N / 2N (other) | N vs 2N | "
            "HARNESS_ERROR N / 2N | perm_σ planned / proved N | 2N | rewritten / certified N | escapes N / 2N | "
            "uncertified N / 2N |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    def pair(r: dict, f) -> str:
        return f"{cell(r, 'N', f)} / {cell(r, '2N', f)}"

    def agree(x: dict) -> str:
        return f"{x['agree']}/{x['of']}"

    def perm(x: dict) -> str:
        return f"{x['planned']}/{x['proved']}"

    def field(name: str):
        return lambda x: str(x[name])

    for r in rows:
        head.append(
            f"| {r['control']} | {cell(r, 'N', agree)} | {cell(r, '2N', agree)} | {pair(r, field('changes'))} "
            f"({pair(r, field('other'))}) | {r.get('n_vs_2n', '-')} | {pair(r, field('he'))} | {cell(r, 'N', perm)} | "
            f"{cell(r, '2N', perm)} | {cell(r, 'N', lambda x: str(x['rewritten']) + '/' + str(x['certified']))} | "
            f"{pair(r, field('escapes'))} | {pair(r, field('uncertified'))} |")
    tp = {t: (sum(r[t]["planned"] for r in rows if r.get(t)), sum(r[t]["proved"] for r in rows if r.get(t)))
          for t in ("N", "2N")}
    head += ["", f"All controls: perm_σ planned/proved {tp['N'][0]}/{tp['N'][1]} at N, {tp['2N'][0]}/{tp['2N'][1]} at "
                 f"2N; HARNESS_ERROR {he_total}.", "",
             "**Verdict: " + ("every expected label obtained at N and 2N (LAM-CONVENTION met by LC-*), no change "
                              "against v3c other than LAM-CONVENTION -> LC-* renames, 0 HARNESS_ERROR, every planned σ "
                              "proved" if ok else "NOT clean: see the rows above and the sections below") + ".**", ""]
    (OUT / "COMPARE.md").write_text("\n".join(head + body) + "\n")
    (OUT / "changes.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    files = sorted(p for p in OUT.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    (OUT / "SHA256SUMS").write_text("".join(f"{sha256(p.read_bytes())}  {p.name}\n" for p in files))
    print(f"wrote {OUT / 'COMPARE.md'}, changes.json and SHA256SUMS ({len(files)} files); clean: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
