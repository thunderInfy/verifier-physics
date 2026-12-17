"""Per-bundle composition of the seeded-referee answer key (written 2026-12-17, after the key was committed).

Reads only `key.json`, after checking its sha256 against its line in this folder's `SHA256SUMS` (stops on a mismatch),
and writes `COMPOSITION.md`: one row per bundle with its targets by stratum and by atom, its faithful items split into
rewrites (R) and unmutated texts (U), and its drawn and realised target shares; a total row per run, checked against
key.json's `counts` (the numbers KEY.md's "Counts" prints); and a paragraph of what the table shows about the bundles
at the main run's highest realised share. COMPOSITION.md's first line is the sha256 of every line after it.

Neither file is listed in `SHA256SUMS`, which belongs to the frozen key (KEY.md's "SHA256SUMS lists every file of this
folder" was written before these two files existed). This script changes nothing the key holds.

    uv run python research/next-paper/seeded-referee/key/composition.py --write
    uv run python research/next-paper/seeded-referee/key/composition.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = HERE / "key.json"
SUMS = HERE / "SHA256SUMS"
OUT = HERE / "COMPOSITION.md"
HEAD = "sha256 of the lines below: `{}`"
RUNS = ("pilot", "main")
FIRST_ATOMS = ("O", "C", "D")
STRATA = ("S2", "S3", "anchor", "pilot")      # "pilot": the pilot run's targets (key.json stratum S2, Amendment 3)


class Stop(Exception):
    """The key is not the committed one, or a count disagrees with key.json's."""


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_key() -> tuple[dict, str]:
    raw = KEY.read_bytes()
    got = _sha(raw)
    want = [ln.split("  ", 1)[0] for ln in SUMS.read_text(encoding="utf-8").splitlines() if ln.endswith("  key.json")]
    if len(want) != 1:
        raise Stop("SHA256SUMS has no single line for key.json")
    if got != want[0]:
        raise Stop(f"key.json sha256 {got} is not SHA256SUMS's {want[0]}")
    return json.loads(raw.decode("utf-8")), got


def atoms_of(key: dict) -> list[str]:
    present = {i["atom"] for i in key["items"] if i["kind"] == "target"}
    return [a for a in FIRST_ATOMS if a in present] + sorted(present - set(FIRST_ATOMS))


def _stratum(item: dict) -> str:
    return "pilot" if item["run"] == "pilot" else item["stratum"]


def rows(key: dict) -> list[dict]:
    """One dict per bundle, in bundle-number order, counted from key.json's items and checked against its bundles."""
    atoms = atoms_of(key)
    members: dict[str, list[dict]] = {b["id"]: [] for b in key["bundles"]}
    for it in key["items"]:
        members[it["bundle"]].append(it)
    out = []
    for b in sorted(key["bundles"], key=lambda b: b["number"]):
        its = members[b["id"]]
        if sorted(i["item_id"] for i in its) != sorted(f["item_id"] for f in b["files"]):
            raise Stop(f"bundle {b['id']}: items naming it differ from its file list")
        if any(i["run"] != b["run"] for i in its):
            raise Stop(f"bundle {b['id']}: an item of the other run")
        tg = [i for i in its if i["kind"] == "target"]
        fa = [i for i in its if i["kind"] == "faithful"]
        if (len(its), len(tg), len(fa)) != (b["n"], b["targets"], b["faithful"]):
            raise Stop(f"bundle {b['id']}: n / targets / faithful differ from key.json's bundle record")
        share = Fraction(len(tg), len(its))
        if f"{float(share):.6f}" != b["realised_share"]:
            raise Stop(f"bundle {b['id']}: realised share {share} is not key.json's {b['realised_share']}")
        st, at = Counter(_stratum(i) for i in tg), Counter(i["atom"] for i in tg)
        if set(st) - set(STRATA) or set(at) - set(atoms):
            raise Stop(f"bundle {b['id']}: a stratum or atom outside the columns")
        out.append({
            "number": b["number"], "id": b["id"], "run": b["run"], "n": len(its), "targets": len(tg),
            "strata": {s: st[s] for s in STRATA}, "atoms": {a: at[a] for a in atoms},
            "R": sum(i["family"] != "unmutated" for i in fa), "U": sum(i["family"] == "unmutated" for i in fa),
            "faithful": len(fa), "share": share, "drawn_share": b["drawn_share"], "clamped": b["clamped"],
        })
    return out


def totals(rs: list[dict], run: str) -> dict:
    sel = [r for r in rs if r["run"] == run]
    return {
        "bundles": len(sel), "n": sum(r["n"] for r in sel), "targets": sum(r["targets"] for r in sel),
        "strata": {s: sum(r["strata"][s] for r in sel) for s in STRATA},
        "atoms": {a: sum(r["atoms"][a] for r in sel) for a in sel[0]["atoms"]},
        "R": sum(r["R"] for r in sel), "U": sum(r["U"] for r in sel), "faithful": sum(r["faithful"] for r in sel),
    }


def check_totals(key: dict, rs: list[dict]) -> None:
    """Each run's column totals equal key.json's `counts` (the source of KEY.md's "Counts" table)."""
    for run in RUNS:
        t, c = totals(rs, run), key["counts"][run]
        strata = {s: 0 for s in STRATA}
        for s, v in c["targets_by_stratum"].items():
            strata["pilot" if run == "pilot" else s] += v
        fam = c["faithful_by_family"]
        want = {
            "bundles": c["bundles"], "n": c["items"], "targets": c["targets"], "faithful": c["faithful"],
            "strata": strata, "atoms": {a: c["targets_by_atom"].get(a, 0) for a in t["atoms"]},
            "R": sum(v for f, v in fam.items() if f != "unmutated"), "U": fam.get("unmutated", 0),
        }
        if set(c["targets_by_atom"]) - set(t["atoms"]):
            raise Stop(f"{run}: key.json counts an atom the table has no column for")
        for k, v in want.items():
            if t[k] != v:
                raise Stop(f"{run} total {k}: table {t[k]}, key.json counts {v}")


def _f(x: Fraction) -> str:
    return f"{float(x):.3f}"


def _of(a: int, b: int) -> str:
    return f"{a} of {b} ({_f(Fraction(a, b))})"


def _top(r: dict) -> tuple[str, int]:
    """The bundle's most frequent atom (first in column order on a tie) and its count."""
    best = max(r["atoms"].values())
    return next(a for a, v in r["atoms"].items() if v == best), best


def paragraph(rs: list[dict]) -> str:
    main = [r for r in rs if r["run"] == "main"]
    pilot = [r for r in rs if r["run"] == "pilot"]
    t = totals(rs, "main")
    hi = max(r["share"] for r in main)
    ceil = [r for r in main if r["share"] == hi]
    rest = [r for r in main if r["share"] != hi]
    ct = sum(r["targets"] for r in ceil)
    cs = {s: sum(r["strata"][s] for r in ceil) for s in STRATA}
    ca = {a: sum(r["atoms"][a] for r in ceil) for a in t["atoms"]}
    clamped = [r["id"] for r in ceil if r["clamped"]]
    names = ", ".join(r["id"] for r in ceil[:-1]) + " and " + ceil[-1]["id"]
    s = [f"The {len(ceil)} main bundles at the main run's highest realised share, {_f(hi)} ({names}; "
         f"{' and '.join(clamped) if clamped else 'none'} clamped), hold {ct} of the main run's "
         f"{t['targets']} targets ({_f(Fraction(ct, t['targets']))}). They hold {cs['S3']} of its {t['strata']['S3']} S3 targets ({_f(Fraction(cs['S3'], t['strata']['S3']))})"
         f" and {cs['anchor']} of its {t['strata']['anchor']} anchors "
         f"({_f(Fraction(cs['anchor'], t['strata']['anchor']))}). By atom they hold "
         + ", ".join(f"{a} {_of(ca[a], t['atoms'][a])}" for a in t["atoms"]) + "."]
    big = [a for a in t["atoms"] if t["atoms"][a] >= 10]
    shares = [Fraction(cs[k], t["strata"][k]) for k in ("S3", "anchor")] + \
             [Fraction(ca[a], t["atoms"][a]) for a in big]
    small = [a for a in t["atoms"] if a not in big]
    s.append(f"S3, anchor and each atom with 10 or more main targets ({', '.join(big)}) have shares from "
             f"{_f(min(shares))} to {_f(max(shares))} in these bundles, against {_f(Fraction(ct, t['targets']))} for "
             f"all targets" + "".join(f"; {a} has {t['atoms'][a]} main targets in all" for a in small) + ".")
    tops = [(r, *_top(r)) for r in ceil]
    s.append("The most frequent atom in each of them is " + ", ".join(
        f"{a} with {v} of {r['targets']} ({r['id']})" for r, a, v in tops) + "; S3 plus anchor is " + ", ".join(
        str(r["strata"]["S3"] + r["strata"]["anchor"]) for r in ceil) + f" of {ceil[0]['targets']}" * (
        len({r["targets"] for r in ceil}) == 1) + " respectively.")
    cr, cu = sum(r["R"] for r in ceil), sum(r["U"] for r in ceil)
    s.append(f"The faithful items of these bundles are {cr} of the main run's {t['R']} rewrites and {cu} of its "
             f"{t['U']} unmutated texts.")
    if rest:
        rt = [(r, *_top(r)) for r in rest]
        lo_r, hi_r = min(rt, key=lambda x: Fraction(x[2], x[0]["targets"])), max(
            rt, key=lambda x: Fraction(x[2], x[0]["targets"]))
        s.append(f"In the other {len(rest)} main bundles the most frequent atom's share of the bundle's targets runs "
                 f"from {_f(Fraction(lo_r[2], lo_r[0]['targets']))} ({lo_r[1]} {lo_r[2]} of {lo_r[0]['targets']}, "
                 f"{lo_r[0]['id']}) to {_f(Fraction(hi_r[2], hi_r[0]['targets']))} ({hi_r[1]} {hi_r[2]} of "
                 f"{hi_r[0]['targets']}, {hi_r[0]['id']}).")
    if pilot:
        s.append("The pilot's targets are all S2 plants (Amendment 3), so its bundles hold no S3 or anchor target: " + "; ".join(
            f"{r['id']} ({r['targets']} of {r['n']}{', clamped' if r['clamped'] else ''}) holds " + ", ".join(
                f"{a} {v}" for a, v in r["atoms"].items() if a in FIRST_ATOMS) for r in pilot) + ".")
    return " ".join(s)


def render(key: dict, key_sha: str) -> str:
    rs = rows(key)
    check_totals(key, rs)
    atoms = list(rs[0]["atoms"])
    cols = ["#", "id", "run", "units", "targets", *STRATA, *atoms, "faithful", "R", "U", "drawn share",
            "clamped", "realised share"]
    right = {"#", "units", "targets", *STRATA, *atoms, "faithful", "R", "U", "drawn share", "realised share"}

    def line(cells: list[str]) -> str:
        return "| " + " | ".join(cells) + " |"

    def cells(r: dict, label: list[str], tail: list[str]) -> list[str]:
        return [*label, str(r["n"]), str(r["targets"]), *(str(r["strata"][s]) for s in STRATA),
                *(str(r["atoms"][a]) for a in atoms), str(r["faithful"]), str(r["R"]), str(r["U"]), *tail]

    out = [
        "# Seeded-referee key: what each bundle holds",
        "",
        f"2026-12-17, written by `composition.py --write` from `key.json` alone (sha256 `{key_sha}`, equal to its line "
        "in `SHA256SUMS`); `--check` rebuilds this file and compares bytes. Generated after the key was committed; "
        "neither this file nor `composition.py` is listed in `SHA256SUMS`, and nothing in the key changed.",
        "",
        "Columns: targets by stratum (S2, S3, anchor as key.json records them; pilot = the pilot run's targets, S2 "
        "plants taken by PREREG Amendment 3 and burned for the main run, so the pilot rows count them here and not "
        "under S2), targets by atom, faithful items as rewrites (R, families F1-F6) and unmutated texts (U), the drawn "
        "share and whether the clamp to the allowed range moved the count (KEY.md, Rule, \"Share to count\"), and the "
        "realised share, targets / units. Each run's total row is checked against key.json's `counts`, the numbers "
        "KEY.md's \"Counts\" table prints.",
        "",
        line(cols),
        "|" + "|".join("---:" if c in right else "---" for c in cols) + "|",
    ]
    for r in rs:
        out.append(line(cells(r, [str(r["number"]), r["id"], r["run"]],
                              [_f(Fraction(r["drawn_share"])),"yes" if r["clamped"] else "no",
                               f"{r['targets']}/{r['n']} = {_f(r['share'])}"])))
    for run in RUNS:
        t = totals(rs, run)
        out.append(line(cells(t, ["", f"**{run} total**", f"{t['bundles']} bundles"],
                              ["", "", f"{t['targets']}/{t['n']} = {_f(Fraction(t['targets'], t['n']))}"])))
    out += ["", paragraph(rs), ""]
    return "\n".join(out)


def document() -> str:
    key, key_sha = load_key()
    body = render(key, key_sha)
    return HEAD.format(_sha(body.encode("utf-8"))) + "\n" + body


def check() -> list[str]:
    want = document()
    if not OUT.exists():
        return [f"{OUT.name} missing"]
    have = OUT.read_text(encoding="utf-8")
    return [] if have == want else [f"{OUT.name} differs from a rebuild"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.write:
            OUT.write_text(document(), encoding="utf-8")
            print(f"wrote {OUT.name}")
            return 0
        diffs = check()
    except Stop as e:
        print(f"stop: {e}", file=sys.stderr)
        return 2
    print("\n".join(diffs) if diffs else "ok")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
