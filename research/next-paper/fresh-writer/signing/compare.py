"""The signing-time control rerun (PREREG-S sections 7 (ii), 8 and 15): compare signing/controls/ with the harness.

Usage (from the repository root):
  uv run python research/next-paper/fresh-writer/signing/compare.py --ran-on <main commit the runs were made on>

For each control (C1-C5, D1) it reads the rerun's equiv.py outputs at N and 2N (signing/controls/<c>_equiv[_2N].json)
and compares them, unit by unit (outcome and direction):
  (a) with the expected labels the harness uses (controls.expected_of, imported from harness/ read-only);
  (b) with the committed v3c runs of the same control (harness/controls-v3c/<c>_equiv[_2N].json);
and counts HARNESS_ERROR, the units without fnf/fbt/rnf all proved and every perm_σ answer. It also checks that each
run read the committed v3c statements and references (the sha256 equiv.py records) and skipped nothing.
Writes signing/controls/COMPARE.md and then signing/controls/SHA256SUMS (every other file of that folder). Nothing
under harness/ is written. Standard library only (plus the harness's own modules, which controls.py imports).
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
TREE = "c1b16b5100b1cbe82cbcf8f73dd29daa163f1af9"      # PREREG-S section 15, revision 8
CONTROLS = ("c1", "c2", "c3", "c4", "c5", "d1")
TAGS = (("N", ""), ("2N", "_2N"))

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


def changes(mine: dict, old: dict) -> list[str]:
    ks = sorted(set(mine["units"]) | set(old["units"]))
    return [f"{k}: {fmt(od(old['units'].get(k)))} -> {fmt(od(mine['units'].get(k)))}" for k in ks
            if od(mine["units"].get(k)) != od(old["units"].get(k))]


def perm_answers(g: dict) -> dict[tuple[str, str], dict]:
    return {(k, s): v for k, u in g["units"].items() for s, v in (u.get("perm") or {}).items()}


def control(c: str) -> tuple[dict, list[str]]:
    """(summary row, COMPARE.md lines) for one control."""
    exp = controls.expected_of(c)
    stm_sha = sha256((controls.CTRL / f"{c}_statements.json").read_bytes())
    refs_sha = sha256((HARNESS / "data" / "references.json").read_bytes())
    row = {"control": c.upper()}
    L = [f"## {c.upper()}", ""]
    runs = {}
    for tag, suf in TAGS:
        g = load(OUT / f"{c}_equiv{suf}.json")
        v3c = load(controls.CTRL / f"{c}_equiv{suf}.json")
        runs[tag] = g
        if g is None:
            row[tag] = None
            L += [f"**{tag}: no output** (the run did not finish; see the run log). Counted as a failed control.", ""]
            continue
        hb = leanrun.HEARTBEATS * (2 if tag == "2N" else 1)
        rows = controls.compare_one(exp, g)
        bad = [r for r in rows if not r["agree"]]
        ch = changes(g, v3c)
        he = sorted(k for k, u in g["units"].items() if u.get("outcome") == "HARNESS_ERROR")
        nf = sorted(k for k, u in g["units"].items()
                    if not all((u.get("normal_form") or {}).get(x) is True for x in ("fnf", "fbt", "rnf")))
        pa = perm_answers(g)
        proved = sum(v.get("perm") is True for v in pa.values())
        not_proved = sorted(f"{k} σ {s}" for (k, s), v in pa.items() if v.get("perm") is not True)
        inputs_ok = (g.get("inputs", {}).get("statements_sha256") == stm_sha
                     and g.get("inputs", {}).get("refs_sha256") == refs_sha and not g.get("inputs", {}).get("skipped"))
        same_bytes = {f: (OUT / f"{c}_{f}{suf}.json").is_file() and (controls.CTRL / f"{c}_{f}{suf}.json").is_file()
                      and (OUT / f"{c}_{f}{suf}.json").read_bytes() == (controls.CTRL / f"{c}_{f}{suf}.json").read_bytes()
                      for f in ("equiv", "errors")}
        row[tag] = {"agree": len(rows) - len(bad), "of": len(rows), "changes": len(ch), "he": len(he),
                    "planned": len(pa), "proved": proved, "nf": len(nf), "inputs_ok": inputs_ok,
                    "heartbeats_ok": g.get("heartbeats") == hb, "scoring": g.get("scoring")}
        L += [f"### {tag} ({g.get('heartbeats')} heartbeats; scoring {g.get('scoring')!r}; {g.get('obligations')} "
              f"obligations in {g.get('lean_files')} Lean file(s))", "",
              f"- Counts: {g['counts']}",
              f"- Inputs: statements sha256 {'= the committed v3c file' if inputs_ok else '**NOT the v3c inputs**'}"
              f" ({g.get('inputs', {}).get('statements_sha256')}), references.json {refs_sha[:12]}..., skipped "
              f"{g.get('inputs', {}).get('skipped')}",
              f"- Agree with the expected labels: **{len(rows) - len(bad)} of {len(rows)}**"
              + ("" if not bad else ": disagreements " + "; ".join(
                  f"{r['id']}: expected {r['expected']} {r['exp_dir'] or ''}, got {r['got']} {r['got_dir'] or ''}"
                  for r in bad)),
              f"- Outcome or direction changes against controls-v3c at {tag}: **{len(ch)}**"
              + (": " + "; ".join(ch) if ch else ""),
              f"- HARNESS_ERROR: **{len(he)}**" + (": " + "; ".join(he) if he else ""),
              f"- Units without fnf, fbt and rnf all proved: {len(nf)}" + (": " + "; ".join(nf) if nf else ""),
              f"- perm_σ: {len(pa)} planned σ, proved {proved}"
              + (": not proved " + "; ".join(not_proved) if not_proved else ""),
              f"- Byte-identical to controls-v3c's file: equiv {'yes' if same_bytes['equiv'] else 'no'}, errors "
              f"{'yes' if same_bytes['errors'] else 'no'} (for information; the comparison above is the check)", ""]
    if runs["N"] and runs["2N"]:
        ch = changes(runs["2N"], runs["N"])
        row["n_vs_2n"] = len(ch)
        L += [f"N against 2N (this rerun): {len(ch)} outcome or direction changes" + (": " + "; ".join(ch) if ch
                                                                                        else ""), ""]
        pn, p2 = perm_answers(runs["N"]), perm_answers(runs["2N"])
        if pn or p2:
            yn = {True: "yes", False: "no", None: "-"}
            L += ["| unit | σ | perm N | incA incB eqA N | perm 2N | incA incB eqA 2N | outcome N |",
                  "|---|---|---|---|---|---|---|"]
            for k, s in sorted(set(pn) | set(p2)):
                a, b = pn.get((k, s), {}), p2.get((k, s), {})
                L.append(f"| {k} | {s} | {yn[a.get('perm')]} | {' '.join(yn[a.get(o)] for o in ('incA', 'incB', 'eqA'))}"
                         f" | {yn[b.get('perm')]} | {' '.join(yn[b.get(o)] for o in ('incA', 'incB', 'eqA'))} | "
                         f"{runs['N']['units'][k]['outcome'] if k in runs['N']['units'] else '-'} |")
            L.append("")
    return row, L


def main(argv=None) -> int:
    global OUT
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ran-on", required=True, help="the main commit the runs were made on")
    ap.add_argument("--dir", type=Path, default=OUT, help="the run folder (default signing/controls; another one "
                    "only to try this script out, e.g. on a copy of controls-v3c's outputs)")
    a = ap.parse_args(argv)
    OUT = a.dir.resolve()
    if OUT == HARNESS or HARNESS in OUT.parents:
        print("REFUSED: --dir is under harness/")
        return 2
    ran_on = git("rev-parse", a.ran_on)
    tree_then = git("rev-parse", f"{ran_on}:research/next-paper/fresh-writer/harness")
    tree_now = git("rev-parse", "HEAD:research/next-paper/fresh-writer/harness")
    dirty = git("status", "--porcelain", "--", str(HARNESS.relative_to(ROOT)))
    sp_sha = sha256((FW / "select_pilot.py").read_bytes())
    rows, body = [], []
    for c in CONTROLS:
        r, L = control(c)
        rows.append(r)
        body += L

    def cell(r: dict, tag: str, f) -> str:
        return "no output" if r.get(tag) is None else f(r[tag])

    ok = all(r.get(t) and r[t]["agree"] == r[t]["of"] and r[t]["changes"] == 0 and r[t]["he"] == 0
             and r[t]["proved"] == r[t]["planned"] and r[t]["inputs_ok"] and r[t]["heartbeats_ok"] and r[t]["nf"] == 0
             for r in rows for t in ("N", "2N"))
    he_total = sum(r[t]["he"] for r in rows for t in ("N", "2N") if r.get(t))
    head = ["# Signing-time control rerun: expected vs got (generated by `signing/compare.py`; do not edit)", "",
            f"- Harness tree (PREREG-S section 15): `{TREE}`",
            f"- Main commit the runs were made on: `{ran_on}`; its harness tree `{tree_then}` "
            f"({'= TREE' if tree_then == TREE else '**differs from TREE**'})",
            f"- Harness tree at the commit this file was written from: `{tree_now}` "
            f"({'= TREE' if tree_now == TREE else '**differs from TREE**'}); uncommitted changes under harness/: "
            f"{'none' if not dirty else '**' + dirty.replace(chr(10), '; ') + '**'}",
            f"- `select_pilot.py` sha256: `{sp_sha}`",
            f"- `leanrun.HEARTBEATS` (N): {leanrun.HEARTBEATS}; 2N = {2 * leanrun.HEARTBEATS}",
            "- Inputs: the committed `harness/controls-v3c/<c>_statements.json` and `<c>_ids.json`, read in place; "
            "expected labels from `controls.expected_of` (v3c's committed expected files); runs by "
            "`harness/equiv.py --statements ... --ids ... --out signing/controls/<c>_equiv[_2N].json --errors "
            "signing/controls/<c>_errors[_2N].json [--heartbeats 2N]`, one at a time.",
            "",
            "| control | agree / expected N | agree / expected 2N | changes vs v3c N / 2N | N vs 2N | HARNESS_ERROR N / 2N "
            "| perm_σ planned / proved N | perm_σ planned / proved 2N |",
            "|---|---|---|---|---|---|---|---|"]
    def agree(x: dict) -> str:
        return f"{x['agree']}/{x['of']}"

    def perm(x: dict) -> str:
        return f"{x['planned']}/{x['proved']}"

    for r in rows:
        head.append(
            f"| {r['control']} | {cell(r, 'N', agree)} | {cell(r, '2N', agree)} | "
            f"{cell(r, 'N', lambda x: str(x['changes']))} / {cell(r, '2N', lambda x: str(x['changes']))} | "
            f"{r.get('n_vs_2n', '-')} | {cell(r, 'N', lambda x: str(x['he']))} / {cell(r, '2N', lambda x: str(x['he']))} | "
            f"{cell(r, 'N', perm)} | {cell(r, '2N', perm)} |")
    tp = {t: (sum(r[t]["planned"] for r in rows if r.get(t)), sum(r[t]["proved"] for r in rows if r.get(t)))
          for t in ("N", "2N")}
    head += ["", f"All controls: perm_σ planned/proved {tp['N'][0]}/{tp['N'][1]} at N, {tp['2N'][0]}/{tp['2N'][1]} at "
                 f"2N; HARNESS_ERROR {he_total}.", "",
             f"**Verdict: {'every expected label obtained at N and 2N, 0 changes against v3c, 0 HARNESS_ERROR, every planned σ proved' if ok else 'NOT clean: see the rows above and the sections below'}.**",
             ""]
    (OUT / "COMPARE.md").write_text("\n".join(head + body) + "\n")
    files = sorted(p for p in OUT.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    (OUT / "SHA256SUMS").write_text("".join(f"{sha256(p.read_bytes())}  {p.name}\n" for p in files))
    print(f"wrote {OUT / 'COMPARE.md'} and SHA256SUMS ({len(files)} files); clean: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
