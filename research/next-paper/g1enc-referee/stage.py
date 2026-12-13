"""Stage the blind referee of the deep-embedding ("G1-enc") Lean statements: every VERIFIED verdict of MAIN_STORE whose
claim kind is del_equations, discrete_momentum_conserved, update_conserves or update_conserves_order_p.

Usage: uv run python research/next-paper/g1enc-referee/stage.py [--check]

Read-only with respect to the repository: it writes only inside this folder (statements/, specs/, lib/, files.txt,
SHA256SUMS and the sha table of README.md). With --check it writes nothing and exits 1 if a staged file differs from
what it would write.

How each statement is obtained (two routes, which must agree):
  1. replay: the checker's own Lean path for the spec (papers/scheme-claims/measure_lean.py `units()`, the `judged`
     thunk: physverify.variational.judge_file) runs under measure_lean.Replay on MAIN_STORE, which answers every Lean
     call from the store by the sha of the theorem file. We capture each file's text; its sha must equal the sha the
     store recorded for that spec (rec["theorems"]), in the same order, and the replayed verdicts must equal the
     store's. So the text below is the text Lean accepted (no Lean is run).
  2. writer: physverify.variational.statement("verified", I, c) on the freshly loaded spec. It must equal the
     statement cut out of the replayed file.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

KINDS = {"del_equations": "del", "discrete_momentum_conserved": "dmom", "update_conserves": "upd",
         "update_conserves_order_p": "ord"}
# lib/: verbatim copies, and excerpts (line ranges) of the two files whose rest a referee does not need
LIB_COPY = ["Expr.lean", "Discrete.lean", "Update.lean", "Kernel.lean", "UpdateOrder.lean"]
LIB_EXCERPT = {"Deriv.lean": [(1, 99)], "EulerLagrange.lean": [(1, 62), (144, 177)]}
# the two markdown excerpts: (title, intro, [(repo file, first line, last line, language)])
MD_EXCERPTS = {
    "claimkinds-excerpt.md": (
        "The four claim kinds: what each claim means",
        "Quoted verbatim from the repository, with file:line. Section 1 is the registry of claim kinds, which fixes "
        "what each kind means; this is the meaning the Lean conclusions must state. Section 2 is the prose printed "
        "next to each verdict. It is secondary: check it against the Lean theorems too, but do not treat it as "
        "evidence.",
        [("physverify/claimkinds.py", 9, 16, "text", "1. Fields of a registry entry"),
         ("physverify/claimkinds.py", 371, 395, "python", "1. The four kinds"),
         ("physverify/variational.py", 272, 308, "python",
          "2. Printed meaning (variational integrators, explicit update maps)"),
         ("physverify/kernel.py", 100, 119, "python", "2. Printed meaning (straight-line kernels)")]),
    "spec-format-excerpt.md": (
        "The spec language: how a spec file is read",
        "Quoted verbatim from the repository, with file:line. These conventions define what a spec file says: which "
        "symbols are time levels, that `h > 0` is added to every domain, that kernel assignments and update-map steps "
        "run in order, and how expression strings parse. Use them to read the specs. Where they also describe the "
        "Lean side (layout, what Lean sees), they are claims to check against lib/, not facts.",
        [("physverify/variational.py", 8, 35, "text", "Variational integrator specs and their Lean layout"),
         ("physverify/variational.py", 116, 127, "python", "The domain: `h > 0` is always added"),
         ("physverify/variational.py", 563, 578, "text", "Explicit update-map specs"),
         ("physverify/variational.py", 653, 658, "python", "How update-map steps compose into one map Phi"),
         ("physverify/kernel.py", 4, 19, "text", "Straight-line kernel specs"),
         ("physverify/kernel.py", 54, 61, "python", "Kernel variable layout and program serialisation"),
         ("physverify/expr.py", 37, 163, "python", "The expression grammar (spec strings are parsed by this)")]),
}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- decoding the Lean `Expr` text (an aid only)

class Dec:
    """Recursive-descent reader of the emitted `PhysVerify.Expr` literals, written from the Lean syntax (not from the
    Python writer's data), printing infix with the spec's names."""

    TOK = re.compile(r"\s*(\(|\)|\.[a-z]+|-?\d+|:|/|ℚ)")

    def __init__(self, text: str, names: dict[int, str]):
        self.s, self.i, self.names = text, 0, names

    def tok(self) -> str:
        m = self.TOK.match(self.s, self.i)
        if not m:
            raise ValueError(f"bad token at {self.s[self.i:self.i + 20]!r}")
        self.i = m.end()
        return m.group(1)

    def peek(self) -> str:
        j = self.i
        t = self.tok()
        self.i = j
        return t

    def want(self, t: str):
        got = self.tok()
        if got != t:
            raise ValueError(f"expected {t!r}, got {got!r}")

    def rat(self) -> str:
        """`(n : ℚ)` or `((n : ℚ) / d)`."""
        self.want("(")
        if self.peek() == "(":
            self.want("(")
            n = self.tok()
            self.want(":"), self.want("ℚ"), self.want(")"), self.want("/")
            d = self.tok()
            self.want(")")
            return f"({n}/{d})"
        n = self.tok()
        self.want(":"), self.want("ℚ"), self.want(")")
        return n if not n.startswith("-") else f"({n})"

    def expr(self) -> str:
        if self.peek() == ".pi":
            self.tok()
            return "π"
        self.want("(")
        op = self.tok()
        if op == ".var":
            i = int(self.tok())
            out = self.names.get(i, f"v{i}")
        elif op == ".lit":
            out = self.rat()
        elif op == ".neg":
            out = f"(-{self.expr()})"
        elif op in (".add", ".sub", ".mul", ".div"):
            a, b = self.expr(), self.expr()
            out = f"({a} {dict(add='+', sub='-', mul='*', div='/')[op[1:]]} {b})"
        elif op == ".powi":
            a = self.expr()
            self.want("(")
            n = self.tok()
            self.want(")")
            out = f"{a}^{n if not n.startswith('-') else '(' + n + ')'}"
        elif op == ".rpow":
            a = self.expr()
            out = f"{a}^{self.rat()}"
        elif op == ".sqrt":
            out = f"sqrt{self.expr()}"
        elif op == ".app":
            f = self.tok()[1:]
            out = f"{f}{self.expr()}"
        else:
            raise ValueError(f"unknown constructor {op}")
        self.want(")")
        return out


def decode_all(text: str, names: dict[int, str]) -> str:
    """Replace every maximal `Expr` literal in `text` by ⟦infix⟧; everything else is kept."""
    out, i = [], 0
    while i < len(text):
        if text.startswith("(.", i) or text.startswith(".pi", i):
            d = Dec(text, names)
            d.i = i
            try:
                e = d.expr()
            except (ValueError, KeyError):
                out.append(text[i])
                i += 1
                continue
            out.append(f"⟦{e}⟧")
            i = d.i
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


# ---------------------------------------------------------------- the claim, instantiated from the meaning theorem

def claim_text(kind: str, is_kernel: bool, is_variational: bool, parts: dict) -> tuple[str, str, str]:
    """(meaning theorem, which conjunct of the certificate it takes, the instantiated conclusion as Lean text)."""
    if kind == "del_equations":
        return ("del_verified_meaning (lean/PhysVerify/Discrete.lean)",
                "hcert := conjunct 3 (DELVerified ...), hacc := conjunct 2 (NoAccel n Ld)",
                "∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ), D (stepEnv n q p k) →\n"
                "    ((∀ i < n, realDEL n i Ld q p k = 0) ↔ Claims cs (stepEnv n q p k))")
    if kind == "discrete_momentum_conserved":
        return ("dmomentum_meaning (lean/PhysVerify/Discrete.lean)",
                "the ∃ mus of conjunct 5 gives hlen and hcert; hacc, hJ := conjuncts 3, 4",
                "∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (N : ℕ), (∀ k < N, D (stepEnv n q p k)) →\n"
                "    (∀ k < N, ∀ i < n, realDEL n i Ld q p k = 0) →\n"
                "    J.eval (stepEnv n q p N) = J.eval (stepEnv n q p 0)")
    F = "exec P" if is_kernel else "updateStep Phi"
    if kind == "update_conserves":
        thm = "kernel_conserves_meaning (lean/PhysVerify/Kernel.lean)" if is_kernel else \
            "update_conserves_meaning (lean/PhysVerify/Update.lean)"
        return (thm, "hcert := the last conjunct (" + ("KernelVerified" if is_kernel else "UpdateVerified") + " ...)",
                f"∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = {F} (z k)) →\n"
                f"    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0)")
    thm = "kernel_order_meaning" if is_kernel else "update_order_meaning"
    return (f"{thm}, and order_drift_compact (lean/PhysVerify/UpdateOrder.lean)",
            "hcert := the last conjunct (" + ("KernelOrderVerified" if is_kernel else "UpdateOrderVerified")
            + " ...), hR := the `Expr.isPoly R = true` conjunct",
            f"(∀ (S : Set (ℕ → ℝ)) (M : ℝ), (∀ env ∈ S, D env → |R.eval env| ≤ M) →\n"
            f"    ∀ env ∈ S, D env → |J.eval ({F} env) - J.eval env| ≤ M * |env hi| ^ (p + 1)) ∧\n"
            f"  (∀ K : Set (ℕ → ℝ), IsCompact K →\n"
            f"    ∃ M, ∀ env ∈ K, D env → |drift ({F}) J env| ≤ M * |env hi| ^ (p + 1))\n"
            f"  -- and, from the certificate itself: ∀ env, D env → drift ({F}) J env = env hi ^ (p + 1) * R.eval env")


def parts_of(V, I, c) -> dict[str, str]:
    """The named pieces of the statement, as the writer builds them (each is checked to occur in the statement)."""
    if isinstance(I, V.UpdateMap):
        t = V.update_terms(I, c)
        out = {"D": t["D"], "J": t["J"], "ctx": t["ctx"], "n": t["n"]}
        if hasattr(I, "lean_prog"):
            out["P"] = I.lean_prog()
        else:
            out["Phi"] = t["Phi"]
        if c.kind == "update_conserves_order_p":
            out["R"] = V.order_remainder_lean(I, c)
            out["hi"], out["p"] = str(I.index()["h"]), str(c.p)
        return out
    t = V.lean_terms(I)
    out = {"n": t["n"], "Ld": t["Ld"], "D": t["D"], "ctx": t["ctx"]}
    if c.kind == "del_equations":
        out["cs"] = V.lean_laws(I, c)
    else:
        out["J"] = V.to_lean(c.quantity, I.index())
    return out


TYPES = {"n": "ℕ", "hi": "ℕ", "p": "ℕ", "Ld": "Expr", "J": "Expr", "R": "Expr", "D": "(ℕ → ℝ) → Prop",
         "ctx": "List Dim", "cs": "List Law", "Phi": "List Expr", "P": "Prog"}


def layout(I, V) -> list[tuple[int, str, str]]:
    """(Lean index, name in the spec, dimension) per variable, from the writer's index."""
    from physverify import units
    idx = I.index()
    rows = []
    for s, i in sorted(idx.items(), key=lambda kv: kv[1]):
        rows.append((i, s, units.fmt_dim(I.dims[s])))
    return rows


# ---------------------------------------------------------------- main

def build() -> dict[str, bytes]:
    from physverify import lean_backend as lb
    from physverify import variational as V
    ml = _load("measure_lean_ro", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    pn = _load("paper_numbers_ro", ROOT / "papers" / "scheme-claims" / "paper_numbers.py")
    store_path = pn.MAIN_STORE
    store = json.loads(store_path.read_text())
    key_now = ml.lean_key()

    targets = {}                                      # uid -> [claim index]
    for uid, rec in store["specs"].items():
        for i, v in enumerate(rec.get("claims", [])):
            if v.get("verdict") == "VERIFIED" and v.get("kind") in KINDS:
                targets.setdefault(uid, []).append(i)
    thunks = {uid: go for uid, kind, go in ml.units() if uid in targets}
    assert set(thunks) == set(targets), set(targets) - set(thunks)

    files: dict[str, bytes] = {}
    report = []
    for uid in sorted(targets):
        rec = store["specs"][uid]
        captured = []
        with ml.Replay(store) as rp:
            inner = lb._run

            def run(src, timeout, inner=inner):
                captured.append(src)
                return inner(src, timeout)
            lb._run = run
            decided = thunks[uid]()
        used = [[n, h] for n, h in rp.used]
        assert not rp.pending, (uid, "theorems not in the store")
        assert used == [list(x) for x in rec["theorems"]], (uid, used, rec["theorems"])
        assert [ml.sha(s) for s in captured] == [h for _, h in used]
        assert decided["claims"] == rec["claims"], (uid, decided["claims"], rec["claims"])
        I = V.load(ROOT / uid)
        is_kernel = hasattr(I, "lean_prog")
        is_var = not isinstance(I, V.UpdateMap)
        spec_rel = "specs/" + uid.split("/", 1)[1]
        files[spec_rel] = (ROOT / uid).read_bytes()
        names = {i: s for i, s, _ in layout(I, V)}
        for ci in targets[uid]:
            c = I.claims[ci]
            vrec = rec["claims"][ci]
            assert c.kind == vrec["kind"]
            hits = [(s, h) for s, (n, h) in zip(captured, used) if n == f"cert_{ci}"]
            assert len(hits) == 1, (uid, ci, [n for n, _ in used])
            src, h = hits[0]
            m = re.search(r"^theorem cert_\d+ : (.*?) := by\n", src, re.S | re.M)
            stmt = m.group(1)
            writer = V.statement("verified", I, c)
            assert stmt == writer, (uid, ci, "replayed statement differs from the writer's")
            module = re.match(r"import (\S+)", src).group(1)
            th = store["theorems"][h]
            parts = parts_of(V, I, c)
            for k, v in parts.items():
                if k not in ("n", "hi", "p"):
                    assert v in stmt, (uid, ci, k)
            tag = f"{uid.split('/')[1][:3]}-{Path(uid).stem}-c{ci}-{KINDS[c.kind]}"
            thm, conj, concl = claim_text(c.kind, is_kernel, is_var, parts)
            L = []
            L.append(f"/-! # {tag}\n")
            L.append(f"spec: {spec_rel} (byte-identical copy of {uid}), claims[{ci}], claim kind `{c.kind}`")
            L.append(f"layer: {'straight-line kernel' if is_kernel else 'variational integrator' if is_var else 'explicit update map'}"
                     f"; the certificate file imports `{module}`")
            L.append(f"accepted by Lean as theorem `cert_{ci}` (status {th['status']}; axioms {', '.join(th['axioms'])})")
            L.append("")
            L.append("Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.")
            L.append("Do not trust this table: check it against the spec and the layout the Lean definitions use.")
            L.append("")
            for i, s, d in layout(I, V):
                L.append(f"  {i:>3} ↦ {s} : {d}")
            L.append("\nThis file is not compiled. Part 1 is, byte for byte, the statement Lean accepted. Parts 2 and 3")
            L.append("name its pieces and state the claim the meaning theorem draws from it. Part 4 is a decoding")
            L.append("of the `Expr` terms into infix by the staging script: an aid only, check it against part 1.\n-/\n")
            L.append(f"import {module}\nopen PhysVerify\n")
            L.append("-- 1. The accepted certificate statement (verbatim).")
            L.append(f"def {tag.replace('-', '_')}_certificate : Prop :=\n  {stmt}\n")
            L.append("-- 2. Its pieces (each occurs verbatim in part 1).")
            for k, v in parts.items():
                L.append(f"def {k} : {TYPES[k]} :=\n  {v}\n")
            L.append(f"-- 3. The claim, as the meaning theorem gives it: {thm}.")
            L.append(f"--    From the certificate: {conj}.")
            L.append(f"def {tag.replace('-', '_')}_claim : Prop :=\n  {concl}\n")
            L.append("/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; "
                     "index names for the level-2 and other unused slots appear as listed above)\n")
            for k, v in parts.items():
                if k in ("n", "hi", "p", "ctx"):
                    L.append(f"{k} = {v}")
                else:
                    L.append(f"{k} =\n  {decode_all(v, names)}")
            L.append("-/\n")
            files[f"statements/{tag}.lean"] = "\n".join(L).encode()
            report.append({"tag": tag, "spec": spec_rel, "uid": uid, "claim_index": ci, "kind": c.kind,
                           "theorem": f"cert_{ci}", "file_sha20": h, "statement_sha256": sha256(stmt.encode()),
                           "unit_key_matches_head": rec["key"] == key_now})

    lean = ROOT / "lean" / "PhysVerify"
    for f in LIB_COPY:
        files[f"lib/PhysVerify/{f}"] = (lean / f).read_bytes()
    for f, ranges in LIB_EXCERPT.items():
        lines = (lean / f).read_text().splitlines(keepends=True)
        chunks = [f"-- EXCERPT of lean/PhysVerify/{f}: lines " + ", ".join(f"{a}-{b}" for a, b in ranges)
                  + " only (the rest is proofs and definitions these statements do not use). Not compilable alone.\n"]
        for a, b in ranges:
            chunks.append(f"\n-- ---- lean/PhysVerify/{f}:{a}-{b}\n")
            chunks.extend(lines[a - 1:b])
        files[f"lib/PhysVerify/{f.replace('.lean', '.excerpt.lean')}"] = "".join(chunks).encode()
    for name, (title, intro, parts) in MD_EXCERPTS.items():
        md = [f"# {title}\n\n{intro}\n"]
        for path, a, b, lang, head in parts:
            lines = (ROOT / path).read_text().splitlines(keepends=True)[a - 1:b]
            md.append(f"\n## {head}: `{path}:{a}-{b}`\n\n```{lang}\n{''.join(lines)}```\n")
        files[name] = "".join(md).encode()
    files["units.json"] = (json.dumps({"store": str(store_path.relative_to(ROOT)), "units": report},
                                      indent=1, ensure_ascii=False) + "\n").encode()
    return files


def main() -> int:
    check = "--check" in sys.argv
    files = build()
    prompt = (HERE / "prompt.md").read_text() if (HERE / "prompt.md").is_file() else ""
    for u in json.loads(files["units.json"])["units"]:
        row = f"| {u['tag']} | {u['spec']} | claims[{u['claim_index']}] {u['kind']} |"
        if row not in prompt:
            print(f"prompt.md does not list the unit: {row}")
            return 1
    referee =sorted(k for k in files if k != "units.json")
    files["files.txt"] = "".join(f"research/next-paper/g1enc-referee/{k}\n" for k in referee).encode()
    bad = []
    for rel, data in sorted(files.items()):
        p = HERE / rel
        if check:
            if not p.is_file() or p.read_bytes() != data:
                bad.append(rel)
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    if not check:
        for d in ("statements", "specs", "lib"):         # drop files a previous run wrote that this run did not
            for p in (HERE / d).rglob("*"):
                if p.is_file() and str(p.relative_to(HERE)) not in files:
                    p.unlink()
    staged = sorted(set(files) | {"prompt.md", "stage.py"})
    sums = "".join(f"{sha256((HERE / k).read_bytes())}  {k}\n" for k in staged if (HERE / k).is_file())
    size = sum(len(files[k]) for k in referee)
    table = (f"Referee bundle (files.txt): {len(referee)} files, {size} bytes. SHA-256 of every file in this folder "
             f"but README.md and SHA256SUMS (the same list is in SHA256SUMS):\n\n```\n{sums}```\n")
    readme = HERE / "README.md"
    text = readme.read_text() if readme.is_file() else ""
    m = re.search(r"(<!-- sha256 begin -->\n)(.*?)(<!-- sha256 end -->)", text, re.S)
    if check:
        if (HERE / "SHA256SUMS").read_text() != sums:
            bad.append("SHA256SUMS")
        if m and m.group(2) != table:
            bad.append("README.md (sha table)")
        print("ok" if not bad else "differs: " + ", ".join(bad))
        return 1 if bad else 0
    (HERE / "SHA256SUMS").write_text(sums)
    if m:
        readme.write_text(text[:m.start(2)] + table + text[m.end(2):])
    print(f"{len(files)} files written; referee bundle {len(referee)} files, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
