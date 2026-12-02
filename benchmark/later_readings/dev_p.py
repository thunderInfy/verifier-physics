"""The number p of the development rerun of sets 3 and 4 (benchmark/READING_POLICY_PREREG.md, section 11, the line
of 2026-12-02 on the rerun), and the size of set 5 that the size rule gives from it. DEVELOPMENT, NOT A RESULT.

Everything is read from the dev verdict files and, through `benchmark/run_later.py` (`compute`, the same function
`--render` uses), from the items file for the expected values. RESULTS_dev.md prints no item id, claim text or
source; RESULTS_dev_amended.md (`--amended`, below) names the ids of the fields it lists, as the runner's pages do,
and no sentence text.

    uv run python benchmark/later_readings/dev_p.py            # print RESULTS_dev.md
    uv run python benchmark/later_readings/dev_p.py --write    # write benchmark/later_readings/RESULTS_dev.md
    uv run python benchmark/later_readings/dev_p.py --amended [--write]   # RESULTS_dev_amended.md, under (a)-(d)

Definitions (section 11):
- p = fields decided as printed (VERIFIED or REFUTED as printed) / ALL fields of the set (two per item: alone and
  with_hypotheses), fields of items with no claim of a kind included. Every other outcome (NOT_PASSED, UNDECIDED,
  REFUSED, UNKNOWN, MALFORMED, SPEC_ERROR, no spec, no kind, no row) is not decided. Primary.
- the runner's endpoint: decided / fields whose expected value is TRUE or FALSE (decided fields counted there only
  among those fields, as the runner renders them), split into match and wrong.
- Wilson 95% interval of p, z = 1.959964.
- size of set 5: per set, reader r1: p_size = min(p / 2, Wilson lower bound of p), n = ceil(30 / p_size); set 5
  takes the larger n of the two sets; if either r1 p is 0 the stop rule applies. r2 is reported, not used.
- "reconstructed as one forward-Euler step at a writer-chosen dt": the claim entries with a spec that carry the
  writer note `cfl_chosen_by_writer`, k of the n entries with a spec; and how many of those k were decided as
  printed in some field (0 by the carry rule; more is a finding).
- a decided field comes from a B35/B36 kind when a claim run in that field has layer-B row B35 or B36; else from
  an older kind.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEV = ROOT / "benchmark" / "later_readings" / "DEV_PIN.md"
OUT = ROOT / "benchmark" / "later_readings" / "RESULTS_dev.md"
PARTS = ("v3", "v4")
READERS = ("r1", "r2")
Z = 1.959964
DECIDED = ("VERIFIED", "REFUTED")
NEW_ROWS = ("B35", "B36")
NEED = 30


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_dev_p", ROOT / "benchmark" / "run_later.py")


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """Wilson score interval: (p + z^2/2n -+ z sqrt(p(1-p)/n + z^2/4n^2)) / (1 + z^2/n)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (mid - half) / den), min(1.0, (mid + half) / den))


def size(k: int, n: int) -> int | None:
    """n of set 5 from one set's r1: ceil(30 / min(p/2, Wilson lower)); None when p = 0 (stop rule)."""
    if k == 0:
        return None
    p_size = min(k / n / 2, wilson(k, n)[0])
    return math.ceil(NEED / p_size)


def reader_numbers(v: dict, exp: dict, tally: dict) -> dict:
    """The numbers of one reader's dev verdict file. `exp`: expected values per item and field; `tally`: the
    runner's own tally of the printed verdicts (MATCH / WRONG / ...)."""
    fields = L.FIELDS
    all_fields = len(exp) * len(fields)
    rule = {(c["id"], c["claim"]): c.get("rule") for c in v["claims"]}
    decided = [f for f in v["fields"] if f["printed"] in DECIDED]
    assert all(f["id"] in exp for f in decided)
    new = sum(any(rule.get((f["id"], c)) in NEW_ROWS for c in f["claims"]) for f in decided)
    with_spec = [c for c in v["claims"] if "spec" in c]
    chosen = [c for c in with_spec if "cfl_chosen_by_writer" in (c.get("notes") or [])]
    chosen_decided = sum(any(c.get("printed", {}).get(f) in DECIDED for f in fields) for c in chosen)
    scorable = sum(exp[i][f] in ("TRUE", "FALSE") for i in exp for f in fields)
    lo, hi = wilson(len(decided), all_fields)
    return {"decided": len(decided), "all": all_fields, "p": Fraction(len(decided), all_fields),
            "wilson": (lo, hi), "endpoint_decided": tally["decided"], "scorable": scorable,
            "match": tally["MATCH"], "wrong": tally["WRONG"], "new_kinds": new, "older_kinds": len(decided) - new,
            "with_spec": len(with_spec), "chosen": len(chosen), "chosen_decided": chosen_decided}


def numbers(root: Path = ROOT) -> dict:
    out = {}
    for part in PARTS:
        c = L.compute(root, DEV, part)
        out[part] = {r: reader_numbers(c["readers"][r]["v"], c["expected"], c["readers"][r]["printed"])
                     for r in READERS}
    return out


def set5(nums: dict) -> dict:
    sizes = {part: size(nums[part]["r1"]["decided"], nums[part]["r1"]["all"]) for part in PARTS}
    stop = any(s is None for s in sizes.values())
    return {"sizes": sizes, "stop": stop, "n": None if stop else max(sizes.values())}


def _sha(root: Path, rel: str, at: str | None = None) -> str:
    """sha256 of a file of the tree, or of the file at commit `at` (a page is checked against the files of the
    commit it records, not against a tree that has moved since)."""
    if at is None:
        return hashlib.sha256((root / rel).read_bytes()).hexdigest()
    if subprocess.run(["git", "merge-base", "--is-ancestor", at, "HEAD"], cwd=root, capture_output=True).returncode:
        raise ValueError(f"commit {at} is not an ancestor of HEAD: a page may record only a commit of main's history")
    data = subprocess.run(["git", "show", f"{at}:{rel}"], cwd=root, capture_output=True, check=True).stdout
    return hashlib.sha256(data).hexdigest()


def inputs(root: Path = ROOT) -> list[str]:
    rels = ["benchmark/later_readings/DEV_PIN.md", "benchmark/run_later.py",
            "benchmark/later_readings/carry_rule.json", "benchmark/later_readings/dev_p.py"]
    for part in PARTS:
        pin = L.load_pin(DEV, part)
        rels += [pin["verdicts"][r] for r in READERS] + [pin["items"]]
    return rels


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def page(root: Path = ROOT, commit: str | None = None) -> str:
    """RESULTS_dev.md. With `commit` (the page's own "Tree when generated"), the input hashes are those of the files
    at that commit; without it, of the tree, and the commit is HEAD."""
    nums, s5 = numbers(root), None
    s5 = set5(nums)
    pin = L.load_pin(DEV, "v3")
    at = commit
    if commit is None:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
    lines = [
        "# DEVELOPMENT, NOT A RESULT: the number p of the development rerun of sets 3 and 4", "",
        "Development data. The kinds were chosen from the set-4 shapes, so these numbers are optimistic (set 3 is the "
        "less fitted of the two). Section 11 of `benchmark/READING_POLICY_PREREG.md`, the line of 2026-12-02 on the "
        "rerun, defines p and the size rule for set 5. Generated by `benchmark/later_readings/dev_p.py` from the dev "
        "verdict files; the runner's pages are `RESULTS_dev_v3.md` and `RESULTS_dev_v4.md`.", "",
        f"Checker (development pin): `{pin['checker_commit']}`. Tree when generated: `{commit}`.", "",
        "## p per set and reader", "",
        "p = fields decided as printed (VERIFIED or REFUTED as printed) / all fields of the set (two per item, fields "
        "with no kind included). Endpoint = the runner's: decided / fields with an expected value TRUE or FALSE. "
        "Wilson 95%, z = 1.959964.", "",
        "| set | reader | decided / all fields | p | Wilson 95% | endpoint: decided / TRUE-or-FALSE fields | "
        "match | wrong | decided from B35/B36 kinds | from older kinds |",
        "|---|---|---|---|---|---|---|---|---|---|"]
    for part in PARTS:
        for r in READERS:
            x = nums[part][r]
            lo, hi = x["wilson"]
            lines.append(f"| set {part[1]} | {r}{' (primary)' if r == 'r1' else ''} | {x['decided']} / {x['all']} | "
                         f"{_pct(float(x['p']))} | [{_pct(lo)}, {_pct(hi)}] | {x['endpoint_decided']} / "
                         f"{x['scorable']} | {x['match']} | {x['wrong']} | {x['new_kinds']} | {x['older_kinds']} |")
    lines += ["", "## Reconstructed as one forward-Euler step at a writer-chosen dt", "",
              "Entries with a spec that carry the note `cfl_chosen_by_writer`; decided = decided as printed in some "
              "field (0 by the carry rule).", "",
              "| set | reader | reconstructed: k of n entries with a spec | of those decided |", "|---|---|---|---|"]
    for part in PARTS:
        for r in READERS:
            x = nums[part][r]
            lines.append(f"| set {part[1]} | {r} | {x['chosen']} of {x['with_spec']} | {x['chosen_decided']} |")
    lines += ["", "## Size of set 5 (reader r1 of each set; r2 not used)", ""]
    for part in PARTS:
        x, n = nums[part]["r1"], s5["sizes"][part]
        if n is None:
            lines.append(f"- set {part[1]}, r1: p = 0, the stop rule applies.")
        else:
            p_size = min(float(x["p"]) / 2, x["wilson"][0])
            lines.append(f"- set {part[1]}, r1: p_size = min(p/2, Wilson lower) = {p_size:.4f}, n = ceil(30 / p_size) "
                         f"= {n}.")
    if s5["stop"]:
        lines.append("- Stop rule applies: an r1 p is 0, so set 5 is not run as confirmatory (section 11).")
    else:
        lines.append(f"- Set 5 takes the larger: at least {s5['n']} fields.")
    for part in PARTS:
        x = nums[part]["r2"]
        n2 = size(x["decided"], x["all"])
        lines.append(f"- beside it, not used: set {part[1]}, r2 would give "
                     f"{'the stop rule' if n2 is None else f'n = {n2}'}.")
    lines += ["", "## Inputs", "", "| file | sha256 |", "|---|---|"]
    lines += [f"| `{rel}` | `{_sha(root, rel, at)}` |" for rel in inputs(root)]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- under the amendments (a)-(d) of 2026-12-02
# Section 11, the line of 2026-12-02 on the soundness amendments. `--amended` scores the same frozen verdict files
# with `run_later.amended`: (a) an entry of a kind with exclusions that records spec_cfl `none` or cfl `same` is
# refused (no writer and no repair round is run again, so its claim is not stated); (b) printed_rounding; (c) row
# B01 does not route a sentence that states a second operator; (d) a field is decided only if both pipelines decide
# it with the same verdict. One p per set. The page names item ids (as the runner's pages do), no sentence text.
OUT_AMENDED = ROOT / "benchmark" / "later_readings" / "RESULTS_dev_amended.md"
# the six decided fields of the rerun (docs/dev-rerun-wrong-fields.md): (set, reader, item id, field)
SIX = (("v3", "r2", "shu_am257_notes:08", "alone"), ("v3", "r2", "shu_am257_notes:08", "with_hypotheses"),
       ("v4", "r1", "spiteri_ruuth_2002_ssp:05", "alone"), ("v4", "r1", "spiteri_ruuth_2002_ssp:05", "with_hypotheses"),
       ("v4", "r1", "chandrashekar_2019_dg_notes:03", "with_hypotheses"),
       ("v4", "r1", "chandrashekar_2019_dg_notes:03", "alone"))


def amended_numbers(root: Path = ROOT) -> dict:
    out = {}
    for part in PARTS:
        a = L.amended(root, DEV, part)
        per = {r: sum(x in DECIDED for x in a["per"][r]["fields"].values()) for r in READERS}
        out[part] = {**a, "p": Fraction(a["decided"], a["all"]), "wilson": wilson(a["decided"], a["all"]),
                     "per_decided": per}
    return out


def amended_inputs(root: Path = ROOT) -> list[str]:
    rels = inputs(root) + ["physverify/claimkinds.py", "benchmark/reading_layer_b.py"]
    for part in PARTS:
        pin = L.load_pin(DEV, part)
        rels += [pin["specs"][r] for r in READERS] + [pin["readers"][r] for r in READERS]
    return rels


def _status(x: str | None) -> str:
    return x if x is not None else "no field (no claim run)"


def _was(y: dict) -> str:
    return f"{y['was']['alone']} / {y['was']['with_hypotheses']}"


def _removed_by(x: dict, r: str, i: str) -> list[str]:
    """Which of (a)-(c) changes pipeline r's claims of item i, in words generated from the amended rows."""
    out = []
    for y in x["per"][r]["excluded"]:
        if y["id"] == i:
            out.append(f"(a) refusal of {r}'s entry (claim {y['claim']}, kind `{y['kind']}`, spec_cfl `none` or cfl "
                       "`same` on a kind with an exclusion)")
    for y in x["per"][r]["rounding"]:
        if y["id"] == i:
            out.append(f"(b) printed_rounding: claim {y['claim']} states = {y['value']}, the computed C is in "
                       f"[{float(y['lo']):.6f}, {float(y['hi']):.6f}]")
    for y in x["per"][r]["routing"]:
        if y["id"] == i:
            out.append(f"(c) routing: row B01 no longer routes claim {y['claim']} (was {y['from']})")
    return out


def _special_before(root: Path, part: str) -> dict:
    """{reader: {(id, field): (special verdict, score)}} of the recorded special-case column (decided fields)."""
    c = L.compute(root, DEV, part)
    out = {}
    for r in READERS:
        sc = c["readers"][r]["special"]["scores"]
        out[r] = {(f["id"], f["field"]): (f["special"], sc[f["id"], f["field"]])
                  for f in c["readers"][r]["v"]["fields"] if f["special"] in DECIDED}
    return out


def mechanism(root: Path, nums: dict) -> list[str]:
    """The section on the six decided fields and the two special-case fields both pipelines decide wrongly:
    which amendment removes each, and the special-case column before and after amendment (e)."""
    before = {part: _special_before(root, part) for part in PARTS}
    shared = [(part, k) for part in PARTS for k, (s, sc) in before[part]["r1"].items()
              if sc == "WRONG" and before[part]["r2"].get(k) == (s, sc)]
    lines = ["", "## The six wrong fields and the two shared special-case fields: mechanism", "",
             "One line per field. The six are the fields decided as printed in the rerun "
             "(docs/dev-rerun-wrong-fields.md); the shared special-case fields are those both pipelines decide on "
             "their special case with the same verdict and that the recorded pages score WRONG. Amendment (e) is the "
             "line of 2026-12-02 in section 11 on verdicts on a narrowed statement; "
             "`RESULTS_special_unscored.md` re-renders the column under it. Shared special-case fields found: "
             f"{len(shared)} (" + ", ".join(f"set {p[1]} `{i}` {f}" for p, (i, f) in shared) + "); the (e) line "
             "names the two of `shu_am257_notes:08`, the only ones (a)-(d) do not remove in both pipelines.", ""]
    for part, r, i, f in SIX:
        x, other = nums[part], "r2" if r == "r1" else "r1"
        how = _removed_by(x, r, i) or ["none of (a)-(c)"]
        lines.append(f"- set {part[1]} {r} `{i}` {f} (expected {x['expected'][i][f]}): removed by "
                     + "; ".join(how) + f". (d) as well: the other pipeline ({other}) under (a)-(c) gives "
                     f"{_status(x['per'][other]['fields'].get((i, f)))}.")
    for part, (i, f) in shared:
        x = nums[part]
        lab = {r: L.special_labels(root, L.load_pin(DEV, part), r, json.loads(
            (root / L.load_pin(DEV, part)["verdicts"][r]).read_text()))["fields"][i, f] for r in READERS}
        how = {r: _removed_by(x, r, i) for r in READERS}
        now = {r: _status(x["per"][r]["special"].get((i, f))) for r in READERS}
        kept = [r for r in READERS if now[r] in DECIDED]
        lines.append(
            f"- set {part[1]} `{i}` {f} on a special case (expected {x['expected'][i][f]}; "
            + " and ".join(f"{r} {lab[r]}" for r in READERS) + "): removed by (e), by rule: a verdict on the "
            "narrowed statement is not scored against the full sentence's key. Without (e): "
            + "; ".join(f"{r} " + ("; ".join(how[r]) if how[r] else "none of (a)-(c)") + f", then {now[r]}"
                        for r in READERS)
            + (f"; so (a)+(d) remove it only because {', '.join(r for r in READERS if r not in kept)} lost its "
               f"special-case verdict, while {', '.join(kept)} still gives {now[kept[0]]}: had that entry not been "
               "refused or rerouted, both pipelines would have decided it, wrongly."
               if kept else "; neither pipeline keeps a special-case verdict, so (a)-(d) remove it too."))
    lines += ["", "The special-case column before -> after (e), per pipeline (the recorded pages' scoring -> "
              "unscored):", "",
              "| set | reader | before: MATCH / WRONG | after | fields that leave WRONG | fields that leave MATCH |",
              "|---|---|---|---|---|---|"]
    for part in PARTS:
        for r in READERS:
            b = before[part][r]
            w = [f"`{i}` {f}" for (i, f), (_, sc) in b.items() if sc == "WRONG"]
            m = [f"`{i}` {f}" for (i, f), (_, sc) in b.items() if sc == "MATCH"]
            lines.append(f"| set {part[1]} | {r} | {len(m)} / {len(w)} | unscored | {', '.join(w) or 'none'} | "
                         f"{', '.join(m) or 'none'} |")
    return lines


def amended_page(root: Path = ROOT) -> str:
    """RESULTS_dev_amended.md, from the tree. The page records no commit of its own: a branch is rebased before it
    is merged, so the commit a page was generated at is in no clone but the one it was made in. Its inputs are
    named by the sha256 of each file (the table at the end); a test recomputes the page from the tree."""
    nums = amended_numbers(root)
    pin = L.load_pin(DEV, "v3")
    lines = [
        "# DEVELOPMENT, NOT A RESULT: p of the development rerun under the soundness amendments (a)-(d)", "",
        "Development data, scored again after the amendments of 2026-12-02 (section 11 of "
        "`benchmark/READING_POLICY_PREREG.md`), which were chosen after seeing these data. Generated by "
        "`benchmark/later_readings/dev_p.py --amended` from the frozen dev verdict files, bundles, readings and items "
        "files (`run_later.amended`); no checker, reader or spec writer was run again, and `RESULTS_dev.md`, "
        "`RESULTS_dev_v3.md`, `RESULTS_dev_v4.md` and the verdict files are not changed. An entry that amendment (a) "
        "refuses is counted as not stated: no writer or repair round was run for it.", "",
        f"Checker (development pin): `{pin['checker_commit']}`. The inputs are named by their sha256 (the table at "
        "the end), not by a commit.", "",
        "## p per set (amendment (d): both pipelines decide the field, with the same verdict)", "",
        "p = fields decided / all fields of the set (two per item, fields with no kind included). Endpoint = decided / "
        "fields with an expected value TRUE or FALSE. Wilson 95%, z = 1.959964. Beside it, not p: the fields each "
        "pipeline decides on its own under (a)-(c).", "",
        "| set | decided / all fields | p | Wilson 95% | endpoint: decided / TRUE-or-FALSE fields | match | wrong | "
        "r1 pipeline alone | r2 pipeline alone |", "|---|---|---|---|---|---|---|---|---|"]
    for part in PARTS:
        x = nums[part]
        lo, hi = x["wilson"]
        lines.append(f"| set {part[1]} | {x['decided']} / {x['all']} | {_pct(float(x['p']))} | [{_pct(lo)}, {_pct(hi)}] "
                     f"| {x['endpoint_decided']} / {x['scorable']} | {x['match']} | {x['wrong']} | "
                     f"{x['per_decided']['r1']} | {x['per_decided']['r2']} |")
    lines += ["", "## The six decided fields of the rerun (docs/dev-rerun-wrong-fields.md)", "",
              "| set | pipeline | item | field | expected | as printed in the rerun | that pipeline under (a)-(c) | "
              "other pipeline under (a)-(c) | under (d) |", "|---|---|---|---|---|---|---|---|---|"]
    for part, r, i, f in SIX:
        x, other = nums[part], "r2" if r == "r1" else "r1"
        v = json.loads((root / L.load_pin(DEV, part)["verdicts"][r]).read_text())
        was = next(row["printed"] for row in v["fields"] if row["id"] == i and row["field"] == f)
        lines.append(f"| set {part[1]} | {r} | `{i}` | {f} | {x['expected'][i][f]} | {was} | "
                     f"{_status(x['per'][r]['fields'].get((i, f)))} | {_status(x['per'][other]['fields'].get((i, f)))} "
                     f"| {x['fields'][i, f]} |")
    lines += ["", "## (d) Fields one pipeline decides and the other does not, or not alike (NOT_DECIDED)", ""]
    listed = [(part, y) for part in PARTS for y in nums[part]["not_decided_listed"]]
    lines += [f"- set {part[1]} `{y['id']}` {y['field']}: r1 {_status(y['r1'])}, r2 {_status(y['r2'])}"
              for part, y in listed] or ["- none: after (a)-(c) no pipeline decides a field on its own."]
    lines += ["", "## (a) Entries refused: a kind with exclusions, spec_cfl `none` or cfl `same`", ""]
    ex = [(part, r, y) for part in PARTS for r in READERS for y in nums[part]["per"][r]["excluded"]]
    lines += [f"- set {part[1]} {r} `{y['id']}` claim {y['claim']}, kind `{y['kind']}`, spec `{y['spec']}`; printed "
              f"before: {_was(y)}" for part, r, y in ex] or ["- none."]
    lines += ["", "## (b) Printed decimals", ""]
    ro = [(part, r, y) for part in PARTS for r in READERS for y in nums[part]["per"][r]["rounding"]]
    lines += [f"- set {part[1]} {r} `{y['id']}` claim {y['claim']}, spec `{y['spec']}`: `=` {y['value']}, computed C in "
              f"[{float(y['lo']):.6f}, {float(y['hi']):.6f}] (an exact enclosure; within 0.5 x 10^-"
              f"{L.printed_places(y['value'])} of {y['value']} at both ends): printed_rounding, not decided; printed "
              f"before: {_was(y)}" for part, r, y in ro] or ["- printed_rounding: none."]
    nd = [(part, r, y) for part in PARTS for r in READERS for y in nums[part]["per"][r]["not_decidable"]]
    lines += [f"- printed_rounding not decidable (no computed value; stays {y['verdict']}): set {part[1]} {r} "
              f"`{y['id']}` claim {y['claim']}, spec `{y['spec']}`" for part, r, y in nd] or \
        ["- printed_rounding not decidable: none."]
    lines += ["", "## (c) Routing: claims row B01 no longer routes (the item's sentence states a second operator)", ""]
    rt = [(part, r, y) for part in PARTS for r in READERS for y in nums[part]["per"][r]["routing"]]
    lines += [f"- set {part[1]} {r} `{y['id']}` claim {y['claim']}: was {y['from']}, now not routed"
              for part, r, y in rt] or ["- none."]
    lines += mechanism(root, nums)
    lines += ["", "## Size of set 5", ""]
    sizes ={part: size(nums[part]["decided"], nums[part]["all"]) for part in PARTS}
    lines += [f"- set {part[1]}: " + ("p = 0, the stop rule applies." if n is None else f"n = {n}.")
              for part, n in sizes.items()]
    lines.append("- Stop rule applies: set 5 is not run as confirmatory." if None in sizes.values() else
                 f"- Set 5 takes the larger: at least {max(sizes.values())} fields.")
    lines += ["", "## Inputs", "", "| file | sha256 |", "|---|---|"]
    lines += [f"| `{rel}` | `{_sha(root, rel)}` |" for rel in amended_inputs(root)]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if "--amended" in argv:
        text = amended_page()
        if "--write" in argv:
            OUT_AMENDED.write_text(text)
            print(f"wrote {OUT_AMENDED.relative_to(ROOT)} sha256 {hashlib.sha256(text.encode()).hexdigest()}")
        else:
            sys.stdout.write(text)
        return 0
    text = page()
    if "--write" in argv:
        OUT.write_text(text)
        print(f"wrote {OUT.relative_to(ROOT)} sha256 {hashlib.sha256(text.encode()).hexdigest()}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
