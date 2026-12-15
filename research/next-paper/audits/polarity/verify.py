"""Polarity audit (REPORT.md), step 3: for every tracked c3_equiv*.json record with direction `polarity`, find the
statements file and the references file it was run on (by the sha256 the output records in `inputs`, searched over
every committed version of those paths) and check how the fresh text F and the reference text R are related:
F == "¬ (" + R + ")" (N1) or R == "¬ (" + F + ")" (N3); anything else is printed in full.

Usage, from the repository root: python3 -I research/next-paper/audits/polarity/verify.py
"""
import hashlib
import json
import subprocess

FW = "research/next-paper/fresh-writer"


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, check=True).stdout


def versions(path):
    """{sha256 of the bytes: (commit, bytes)} over every commit that touched path."""
    out = {}
    for c in git("log", "--format=%H", "--all", "--", path).decode().split():
        try:
            b = git("show", f"{c}:{path}")
        except subprocess.CalledProcessError:
            continue
        out.setdefault(hashlib.sha256(b).hexdigest(), (c, b))
    return out


SV = {}
for d in ("controls", "controls-v3", "controls-v3b", "controls-v3c"):
    p = f"{FW}/harness/{d}/c3_statements.json"
    for h, (c, b) in versions(p).items():
        SV.setdefault(h, (p, c, b))
RV = versions(f"{FW}/harness/data/references.json")

files = git("ls-files", f"{FW}/*c3_equiv*.json").decode().split()
for fn in files:
    d = json.loads(open(fn, encoding="utf-8").read())
    inp = d.get("inputs", {})
    sh, rh = inp.get("statements_sha256"), inp.get("refs_sha256")
    s, r = SV.get(sh), RV.get(rh)
    print(f"\n{fn}\n  statements: {s[0] + ' @ ' + s[1][:10] if s else 'NOT FOUND ' + str(sh)}"
          f"\n  references: {'@ ' + r[0][:10] if r else 'NOT FOUND ' + str(rh)}")
    if not (s and r):
        continue
    stmts = json.loads(s[2])
    refs = json.loads(r[1])["references"]
    for uid, u in d["units"].items():
        if u.get("direction") != "polarity":
            continue
        F = stmts[uid]["statement"]
        R = refs[u["ref"]]["statement"]
        rel = ("F = ¬ (R)" if F == f"¬ ({R})" else "R = ¬ (F)" if R == f"¬ ({F})" else "OTHER")
        print(f"  {uid}: {u['outcome']} {u['direction']} nf={u.get('normal_form')} relation: {rel}")
        if rel == "OTHER":
            print("    F:", F, "\n    R:", R)
