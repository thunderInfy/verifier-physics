"""Round 7, G1: the frozen member records of Trixi.jl #0 and #1 (PREREG_R7.md, entry "Round 7, G1", items 2 and 4).

  uv run python benchmark/claims_r7/g1_member/member_r7.py write RUN_A RUN_B
      RUN_A, RUN_B: two output directories of member.jl, each from a fresh process. Refuses unless both runs wrote
      byte-identical coefficient bytes, and unless the bytes reproduce SPIKE_G1_R7.md's BLAS = 1 member (part 1's
      coefficient tables, value for value; part 2's per-row rounding table for PERK3(8), exactly). Then writes
      benchmark/claims_r7/g1_member/claim_0/MEMBER.txt and claim_1/MEMBER.txt.
  uv run python benchmark/claims_r7/g1_member/member_r7.py annotate [TRIXI_SRC]
      Text only: adds the weights lines (stored b fields or code constants, the step function's update lines with
      the file's sha256) to both MEMBER.txt files, read from the Trixi source at the record commit (default: the
      round 7 tree), and checks them against that tree. The hashed block does not change.
  uv run python benchmark/claims_r7/g1_member/member_r7.py check MEMBER.txt FRESH.bin
      The fail-closed check (item 4): OK, or NOT REACHED "member mismatch" with both hashes.

`check_member` is the function the #0 / #1 probe calls later (not wired in yet). It compares the sha256 of the
freshly constructed member's coefficient bytes (member.jl's serialisation) with the sha256 in MEMBER.txt, and never
returns or substitutes the frozen bytes.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import struct
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SPIKE = os.path.join(ROOT, "benchmark", "claims_r7", "SPIKE_G1_R7.md")
LOCK7 = os.path.join(ROOT, "benchmark", "stepmap", "out", "harvest_env", "logs",
                     "trixi-framework__Trixi.jl.r7.Manifest.toml")
SCRIPT = os.path.join(HERE, "member.jl")
R7 = "/tmp/w0708/h3/r7/trixi-framework__Trixi.jl"
DOCS_REL = "docs/src/time_integration.md"
CLAIMS = (("0", "perk2_6"), ("1", "perk3_8"))
OK = "OK"
NOT_REACHED = "NOT REACHED"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    with open(p, "rb") as fh:
        return sha256_bytes(fh.read())


def f64_le(x):
    return struct.pack("<d", x)


def f64_from_hex(h):
    return struct.unpack("<d", struct.pack("<Q", int(h, 16)))[0]


# ---------------------------------------------------------------- reading a member block / MEMBER.txt

VALUE_RE = re.compile(r"^  (\S+) (0x[0-9a-f]{16}) (\S+)$")


def parse_member(text):
    """The coefficient part of a MEMBER.txt (or of member.jl's block) -> dict. Raises ValueError on a malformed
    record."""
    rec, vals = {}, []
    for line in text.splitlines():
        m = VALUE_RE.match(line)
        if m:
            vals.append((m.group(1), m.group(2), m.group(3)))
            continue
        for key in ("member", "type", "num_stages", "field order", "doubles", "coefficients sha256"):
            if line.startswith(key + ": "):
                rec[key] = line[len(key) + 2:].strip()
    for key in ("member", "type", "num_stages", "coefficients sha256", "doubles"):
        if key not in rec:
            raise ValueError(f"member record has no '{key}' line")
    if int(rec["doubles"]) != len(vals):
        raise ValueError(f"member record lists {len(vals)} values, says {rec['doubles']}")
    rec["values"] = vals
    return rec


def record_bytes(rec):
    """The bytes a member record describes, from its bit patterns; checks that every decimal reads back to its bit
    pattern and that the bytes hash to the recorded sha256. Raises ValueError otherwise."""
    out = b""
    for name, hx, dec in rec["values"]:
        x = f64_from_hex(hx)
        if f64_le(float(dec)) != f64_le(x):
            raise ValueError(f"{name}: decimal {dec} is not the double {hx}")
        out += f64_le(x)
    if sha256_bytes(out) != rec["coefficients sha256"]:
        raise ValueError("member record: values do not hash to the recorded sha256")
    return out


# ---------------------------------------------------------------- the weights: hashed fields or pinned code
#
# The member is "frozen coefficient bytes plus pinned code". PairedExplicitRK3 stores no b fields: its weights are
# constants in its step function. PairedExplicitRK2 stores b1 and bS (hashed); its other stages get weight 0 because
# the update has no term for them (no constant). MEMBER.txt says which, and names the update lines (file:line at the
# record commit, with the file's sha256 and the lines' text). These lines are text only: they are not hashed, and
# the probe never reads b from them (it reads whatever the pinned step function does at run time).

PERK_DIR = "src/time_integration/paired_explicit_runge_kutta"
WEIGHTS_KINDS = ("code constants", "stored fields")
WEIGHTS = {
    "perk2_6": {"file": f"{PERK_DIR}/methods_PERK2.jl", "lines": (270, 272), "kind": "stored fields",
                "fields": ("b1", "bS"),
                "note": "stored fields b1, bS (hashed above); stages 2 to S-1 have weight 0 by omission from the "
                        "update (no code constant)",
                "reading": "b = (b1, 0, 0, 0, 0, bS) = (0.0, 0, 0, 0, 0, 1.0)"},
    "perk3_8": {"file": f"{PERK_DIR}/methods_PERK3.jl", "lines": (276, 278), "kind": "code constants",
                "fields": (),
                "note": "code constants: PairedExplicitRK3 stores no b fields; its weights b are constants in its "
                        "step function (not hashed above)",
                "reading": "b = (1/6, 0, 0, 0, 0, 0, 1/6, 2/3)"},
}
WEIGHTS_CODE_RE = re.compile(r"^(src/\S+\.jl):(\d+)-(\d+) at the record commit \(step!, the final update\), "
                             r"file sha256 ([0-9a-f]{64})$")
WEIGHTS_KEYS = ("weights", "weights code", "weights code text", "weights reading", "member definition")
MEMBER_DEFINITION = "frozen coefficient bytes (coefficients sha256) plus pinned code (weights code)"


def _squash(s):
    return " ".join(s.split())


def code_text(src_root, rel, lo, hi):
    """The text of lines lo..hi of src_root/rel, whitespace runs collapsed to one space."""
    with open(os.path.join(src_root, rel), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    return _squash(" ".join(lines[lo - 1:hi]))


def weights_lines(tag, src_root):
    """The MEMBER.txt weights lines of a member, read from the Trixi source tree at the record commit."""
    w = WEIGHTS[tag]
    lo, hi = w["lines"]
    return [f"weights: {w['note']}",
            f"weights code: {w['file']}:{lo}-{hi} at the record commit (step!, the final update), file sha256 "
            f"{sha256_file(os.path.join(src_root, w['file']))}",
            f"weights code text: {code_text(src_root, w['file'], lo, hi)}",
            f"weights reading (ours, documentation only; the probe reads b from the pinned code at run time): "
            f"{w['reading']}",
            f"member definition: {MEMBER_DEFINITION}"]


def parse_weights(text):
    """The weights lines of a MEMBER.txt -> {"kind", "fields", "file", "lines", "file_sha256", "text"}. Raises
    ValueError when a line is missing or malformed, when stored-field weights name a field that is not hashed, or when
    code-constant weights cite a file whose text names a stored b field."""
    rec = {}
    for line in text.splitlines():
        for key in WEIGHTS_KEYS:
            head = key + ": " if key != "weights reading" else key + " "
            if line.startswith(head) and key not in rec:
                rec[key] = line[len(head):].strip()
    for key in WEIGHTS_KEYS:
        if key not in rec:
            raise ValueError(f"member record has no '{key}' line")
    kind = next((k for k in WEIGHTS_KINDS if rec["weights"].startswith(k)), None)
    if kind is None:
        raise ValueError(f"weights line must start with one of {WEIGHTS_KINDS}: {rec['weights']!r}")
    m = WEIGHTS_CODE_RE.match(rec["weights code"])
    if not m:
        raise ValueError(f"malformed weights code line: {rec['weights code']!r}")
    lo, hi = int(m.group(2)), int(m.group(3))
    if not 0 < lo <= hi:
        raise ValueError(f"weights code line range {lo}-{hi}")
    if rec["member definition"] != MEMBER_DEFINITION:
        raise ValueError(f"member definition line is {rec['member definition']!r}")
    fields = ()
    if kind == "stored fields":
        fields = tuple(re.findall(r"\b(b\w*)\b", rec["weights"].split("(", 1)[0][len(kind):]))
        if not fields:
            raise ValueError("stored-field weights name no field")
        order = next((ln for ln in text.splitlines() if ln.startswith("field order: ")), "")
        missing = [f for f in fields if not re.search(rf"\b{f}\b", order)]
        if missing:
            raise ValueError(f"weights fields {missing} are not in the hashed field order")
        absent = [f for f in fields if f"alg.{f}" not in rec["weights code text"]]
        if absent:
            raise ValueError(f"weights code text does not use alg.{absent}")
    elif re.search(r"\balg\.b\w*", rec["weights code text"]):
        raise ValueError("weights are said to be code constants, but the cited code reads a stored b field")
    return {"kind": kind, "fields": fields, "file": m.group(1), "lines": (lo, hi), "file_sha256": m.group(4),
            "text": rec["weights code text"]}


def check_weights_code(w, src_root):
    """The pinned-code half of the member against a source tree: the file's sha256 and the cited lines' text.
    -> list of problems (empty = OK)."""
    p = os.path.join(src_root, w["file"])
    if not os.path.exists(p):
        return [f"{w['file']}: not in {src_root}"]
    bad = []
    if sha256_file(p) != w["file_sha256"]:
        bad.append(f"{w['file']}: sha256 {sha256_file(p)}, record says {w['file_sha256']}")
    got = code_text(src_root, w["file"], *w["lines"])
    if got != w["text"]:
        bad.append(f"{w['file']}:{w['lines'][0]}-{w['lines'][1]} reads {got!r}, record says {w['text']!r}")
    return bad


def annotate(member_txt, tag, src_root):
    """Insert the weights lines into an existing MEMBER.txt, before its coefficient block (text only: the hashed
    block is not touched). Idempotent; refuses if weights lines are present but differ."""
    text = open(member_txt).read()
    new = weights_lines(tag, src_root)
    if "\nweights: " in text:
        have = [ln for ln in text.splitlines() if any(ln.startswith(k + (": " if k != "weights reading" else " "))
                                                      for k in WEIGHTS_KEYS)]
        if have != new:
            raise SystemExit(f"STOP: {member_txt} has different weights lines")
        return False
    head, block = text.split("\nmember: ", 1)
    with open(member_txt, "w") as fh:
        fh.write(head + "\n" + "\n".join(new) + "\nmember: " + block)
    return True


def check_member(member_txt, fresh_bytes, fresh_type=None, fresh_num_stages=None):
    """Fail-closed member check (PREREG_R7.md, entry "Round 7, G1", item 4).

    member_txt: path of MEMBER.txt. fresh_bytes: the coefficient bytes of the member just constructed from the docs
    call in the pinned environment, serialised as member.jl does. fresh_type / fresh_num_stages: optional, compared
    when given. Returns {"status": "OK", "member_sha256": h} or {"status": "NOT REACHED", "reason": ...,
    "member_sha256": ..., "fresh_sha256": ...}. The frozen bytes are never returned or used in place of the fresh ones."""
    fresh_sha = sha256_bytes(bytes(fresh_bytes))
    try:
        text = open(member_txt).read()
        rec = parse_member(text)
        record_bytes(rec)
        parse_weights(text)
    except (OSError, ValueError) as e:
        return {"status": NOT_REACHED, "reason": f"member record invalid: {e}", "member_sha256": None,
                "fresh_sha256": fresh_sha}
    want = rec["coefficients sha256"]
    mismatch = fresh_sha != want
    if fresh_type is not None and fresh_type != rec["type"]:
        mismatch = True
    if fresh_num_stages is not None and str(fresh_num_stages) != rec["num_stages"]:
        mismatch = True
    if mismatch:
        return {"status": NOT_REACHED, "reason": "member mismatch", "member_sha256": want, "fresh_sha256": fresh_sha}
    return {"status": OK, "member_sha256": want, "fresh_sha256": fresh_sha}


# ---------------------------------------------------------------- reproduction of the spike's BLAS = 1 member

def _floats(s):
    return [float(x) for x in re.findall(r"-?\d+\.\d+(?:e-?\d+)?|\b\d\b", s)]


def spike_part1_tables(path=SPIKE):
    """SPIKE_G1_R7.md part 1, "### 2. Construct": {tag: {name: decimal string}} for every coefficient listed."""
    text = open(path).read()
    sec = text.split("### 2. Construct", 1)[1].split("### 3.", 1)[0]
    out = {}
    for tag, call, S in (("perk2_6", "PairedExplicitRK2(6, tspan, semi)", 6), ("perk3_8", "PairedExplicitRK3(8, tspan, semi)", 8)):
        start = sec.index(f"`{call}`: c = (")
        head = sec[start:].split("\n\n", 1)[0]
        body = sec[start:].split("\n\n", 2)[1]
        d = {}
        cs = re.search(r"c = \(([^)]*)\)", head).group(1).split(",")
        for i, x in enumerate(cs, 1):
            d[f"c[{i}]"] = x.strip()
        for k in ("b1", "bS", "cS", "dt_opt"):
            m = re.search(rf"\b{k} =\s*([0-9.e-]+)", head)
            if m:
                d[k] = m.group(1).rstrip(".,")
        for row in body.splitlines():
            m = re.match(r"\| (\d+) \| ([0-9.e-]+) \| ([0-9.e-]+) \|", row)
            if m:
                i = int(m.group(1))
                d[f"a_matrix[1,{i - 2}]"] = m.group(2)
                d[f"a_matrix[2,{i - 2}]"] = m.group(3)
        out[tag] = d
    return out


def compare_part1(rec, table):
    """Every value of part 1's table must equal the record's double (as doubles); every record value must be listed.
    -> (equal, differing names, record names absent from the table)."""
    vals = {n: f64_from_hex(h) for n, h, _ in rec["values"]}
    diff = [n for n, s in table.items() if n not in vals or f64_le(float(s)) != f64_le(vals[n])]
    absent = [n for n in vals if n not in table]
    return len(table) - len(diff), diff, absent


def perk3_rows(rec):
    """Exact trace of SPIKE_G1_R7.md part 2 (a) for a PERK3(8) record: {row i: log2 |fl(c_i - a_{i,i-1}) - (c_i -
    a_{i,i-1})|, 1 decimal} for the rows where it is nonzero; the NLsolve equation 1 - 4 a87 - a76; and the autonomous
    order-3 residuals (row sums r) as signed log2 strings."""
    v = {n: Fraction(f64_from_hex(h)) for n, h, _ in rec["values"]}
    S = int(rec["num_stages"])
    c = [v[f"c[{i}]"] for i in range(1, S + 1)]
    rows = {}
    A = [[Fraction(0)] * S for _ in range(S)]
    A[1][0] = c[1]
    for i in range(3, S + 1):
        a1, a2 = v[f"a_matrix[1,{i - 2}]"], v[f"a_matrix[2,{i - 2}]"]
        err = a1 - (c[i - 1] - a2)
        if err:
            rows[i] = round(math.log2(abs(err)))
        A[i - 1][0] += a1
        A[i - 1][i - 2] += a2
    b = [Fraction(0)] * S
    b[0], b[S - 2], b[S - 1] = Fraction(1, 6), Fraction(1, 6), Fraction(4, 6)
    r = [sum(row) for row in A]

    def lg(x):
        return "0" if x == 0 else f"{'-' if x < 0 else ''}2^{math.log2(abs(x)):.1f}"

    ar = [sum(A[i][j] * r[j] for j in range(S)) for i in range(S)]
    return {"rounding_rows": rows,
            "nlsolve_eq": lg(1 - 4 * A[S - 1][S - 2] - A[S - 2][S - 3]),
            "b.r - 1/2": lg(sum(bi * ri for bi, ri in zip(b, r)) - Fraction(1, 2)),
            "b.r^2 - 1/3": lg(sum(bi * ri * ri for bi, ri in zip(b, r)) - Fraction(1, 3)),
            "b.(A r) - 1/6": lg(sum(bi * x for bi, x in zip(b, ar)) - Fraction(1, 6))}


# Part 2 (a), the BLAS = 1 row of the per-member table (SPIKE_G1_R7.md, "Per member"), as numbers.
PART2_BLAS1_PERK3 = {"rounding_rows": {3: -56, 4: -55, 6: -55, 8: -55}, "nlsolve_eq": "0",
                     "b.r - 1/2": "2^-55.6", "b.r^2 - 1/3": "2^-55.6", "b.(A r) - 1/6": "-2^-59.6"}


def perk2_rows_exact(rec):
    """Part 2 (a): in every member, every fl(c_i - a_{i,i-1}) of PERK2(6) is exact. -> rows where it is not."""
    v = {n: Fraction(f64_from_hex(h)) for n, h, _ in rec["values"]}
    S = int(rec["num_stages"])
    return [i for i in range(3, S + 1)
            if v[f"a_matrix[1,{i - 2}]"] != v[f"c[{i}]"] - v[f"a_matrix[2,{i - 2}]"]]


# ---------------------------------------------------------------- writing MEMBER.txt

def write_members(run_a, run_b, r7=R7, out_dir=HERE):
    versions = json.load(open(os.path.join(r7, "versions.json")))
    docs = os.path.join(r7, "src", DOCS_REL)
    commit = open(os.path.join(r7, "src", ".h3_commit")).read().strip()
    tables = spike_part1_tables()
    summary = {}
    for claim, tag in CLAIMS:
        ba = open(os.path.join(run_a, tag + ".bin"), "rb").read()
        bb = open(os.path.join(run_b, tag + ".bin"), "rb").read()
        if ba != bb:
            raise SystemExit(f"STOP: {tag}: the two fresh runs differ ({sha256_bytes(ba)} / {sha256_bytes(bb)})")
        block_a = open(os.path.join(run_a, tag + ".member.txt")).read()
        if block_a != open(os.path.join(run_b, tag + ".member.txt")).read():
            raise SystemExit(f"STOP: {tag}: the two runs' printed blocks differ")
        rec = parse_member(block_a)
        if record_bytes(rec) != ba:
            raise SystemExit(f"STOP: {tag}: printed values do not encode the run's bytes")
        n_eq, diff, absent = compare_part1(rec, tables[tag])
        if diff or absent:
            raise SystemExit(f"STOP: {tag} does not reproduce part 1's table: differ {diff}, not listed {absent}")
        if tag == "perk3_8":
            tr = perk3_rows(rec)
            if tr != PART2_BLAS1_PERK3:
                raise SystemExit(f"STOP: perk3_8 does not reproduce part 2's BLAS = 1 row: {tr}")
            part2 = ("part 2 (a), BLAS = 1 row, recomputed exactly from these doubles: fl(c_i - a_{i,i-1}) rounds at "
                     f"rows {', '.join(f'{i} (2^{e})' for i, e in tr['rounding_rows'].items())}; NLsolve equation "
                     f"1 - 4 a87 - a76 = {tr['nlsolve_eq']}; b.r - 1/2 = {tr['b.r - 1/2']}, b.r^2 - 1/3 = "
                     f"{tr['b.r^2 - 1/3']}, b.(A r) - 1/6 = {tr['b.(A r) - 1/6']}: equal to the table")
        else:
            bad = perk2_rows_exact(rec)
            if bad:
                raise SystemExit(f"STOP: perk2_6 rows {bad} round, part 2 says none does")
            part2 = ("part 2 (a), recomputed exactly from these doubles: every fl(c_i - a_{i,i-1}) is exact "
                     "(rows 3-6): equal")
        line = 165 if tag == "perk2_6" else 192
        text = "\n".join([
            f"# MEMBER.txt: trixi-framework/Trixi.jl #{claim}, round 7 G1 member channel (PREREG_R7.md, entry "
            "\"Round 7, G1\", item 2)",
            "# The member is defined by the coefficient bytes below (sha256), not by the constructor call. A verdict "
            "on this claim is worded",
            f"# \"for the member with sha256 {rec['coefficients sha256']}\".",
            f"claim: trixi-framework/Trixi.jl #{claim}",
            f"record commit (Trixi.jl, population_archives.json): {commit}",
            f"docs file: {DOCS_REL} at the record commit, sha256 {sha256_file(docs)}",
            f"docs lines: {DOCS_REL}:92-93 (using Convex, ECOS, NLsolve / using Trixi), :99-118 (mesh, equations, "
            f"solver, semi), :144 (tspan = (0.0, 1.0)), :{line} (the constructor)",
            f"constructor call: {rec['member']}",
            f"lockfile: benchmark/stepmap/out/harvest_env/logs/trixi-framework__Trixi.jl.r7.Manifest.toml sha256 "
            f"{sha256_file(LOCK7)}",
            f"julia: {versions['julia']}",
            f"OpenBLAS_jll: {versions['OpenBLAS_jll']} (libblastrampoline_jll {versions['libblastrampoline_jll']}; "
            f"{versions['blas_config']})",
            "environment: OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=1 (member.jl refuses any other setting)",
            f"CPU model: {versions['cpu']} ({versions['cpu_threads']} CPU threads)",
            f"script: benchmark/claims_r7/g1_member/member.jl sha256 {sha256_file(SCRIPT)}",
            "reproducibility: two fresh processes gave byte-identical coefficient bytes",
            f"reproduces SPIKE_G1_R7.md part 1 (BLAS = 1 member): {n_eq} of {len(rec['values'])} values equal as "
            "doubles",
            f"reproduces SPIKE_G1_R7.md {part2}",
            *weights_lines(tag, os.path.join(r7, "src")),
            block_a.rstrip("\n")]) + "\n"
        d = os.path.join(out_dir, f"claim_{claim}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "MEMBER.txt"), "w") as fh:
            fh.write(text)
        res = check_member(os.path.join(d, "MEMBER.txt"), ba, rec["type"], rec["num_stages"])
        if res["status"] != OK:
            raise SystemExit(f"STOP: check_member on the written record: {res}")
        summary[claim] = {"tag": tag, "sha256": rec["coefficients sha256"], "part1_equal": n_eq}
    print(json.dumps(summary, indent=1))
    return summary


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["write"] and len(a) == 3:
        write_members(a[1], a[2])
        return 0
    if a[:1] == ["annotate"] and len(a) in (1, 2):
        src = a[1] if len(a) == 2 else os.path.join(R7, "src")
        for claim, tag in CLAIMS:
            p = os.path.join(HERE, f"claim_{claim}", "MEMBER.txt")
            print(p, "annotated" if annotate(p, tag, src) else "unchanged")
            bad = check_weights_code(parse_weights(open(p).read()), src)
            if bad:
                raise SystemExit(f"STOP: {bad}")
        return 0
    if a[:1] == ["check"] and len(a) == 3:
        res = check_member(a[1], open(a[2], "rb").read())
        print(json.dumps(res))
        return 0 if res["status"] == OK else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
