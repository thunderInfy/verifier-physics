"""Entry item 1(iii): the anuga 4.2.0 release wheel against the anuga_core record commit, file by file.

What it computes (all from bytes; nothing in the wheel is imported or executed):

- the sha256 of the wheel file;
- for every `.py` file in the wheel: its sha256 and the sha256 of the same path at the record commit; any file that
  differs or is missing upstream is listed under `python_differs` / `python_missing_upstream`, never dropped;
- for every other file under the package directory that is not a compiled extension (data, licences, meson.build):
  the same comparison, reported separately (`data_*`);
- for every compiled extension `.so`: its sha256 and the source files it is built from at the record commit, read from
  the `py3.extension_module(...)` call in the meson.build of its directory (the `sources:` list, with list variables
  defined in the same meson.build expanded), plus every local file those sources pull in transitively through
  Cython `cdef extern from "x"` / `include "x"` and C `#include "x"`, resolved against the including file's
  directory, the module's directory and that meson.build's `include_directories(...)`. Includes not found in the tree
  (system and numpy headers) are listed as external. A `.so` cannot equal its source; this records which source it
  came from per the build config, it does not prove the build used those bytes (that would need a rebuild).

Usage:
  wheel_check.py build --wheel W --tree DIR [--commit C]   (DIR = a git clone; files read at C with `git show`)
  wheel_check.py --check [--wheel W --tree DIR --commit C] (MD equals the render of the committed JSON; with inputs,
                                                           the JSON also equals a fresh build)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(HERE, "WHEEL_CHECK_R7.json")
OUT_MD = os.path.join(HERE, "WHEEL_CHECK_R7.md")
SCHEMA = "anuga-ct-wheel-check-r7/1"
RECORD_COMMIT = "2eb1c9b8731cb3a9999128c81de49762d22be3e0"
WHEEL_NAME = "anuga-4.2.0-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl"
PACKAGE = "anuga"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class DirTree:
    """A plain directory as the upstream tree (used by the tests)."""

    def __init__(self, root: str):
        self.root = root

    def read(self, rel: str) -> bytes | None:
        p = os.path.join(self.root, *rel.split("/"))
        if not os.path.isfile(p):
            return None
        with open(p, "rb") as fh:
            return fh.read()

    def files(self) -> set[str]:
        out = set()
        for dp, _dn, fns in os.walk(self.root):
            for n in fns:
                out.add(os.path.relpath(os.path.join(dp, n), self.root).replace(os.sep, "/"))
        return out


class GitTree:
    """The tracked files of a clone at one commit (`git ls-tree` / `git cat-file`; the checkout is not read)."""

    def __init__(self, repo: str, commit: str):
        self.repo, self.commit = repo, commit
        out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "-z", commit], capture_output=True,
                             check=True).stdout.decode()
        self._blobs = {}
        for ent in out.split("\0"):
            if not ent:
                continue
            meta, path = ent.split("\t", 1)
            _mode, typ, oid = meta.split()
            if typ == "blob":
                self._blobs[path] = oid

    def read(self, rel: str) -> bytes | None:
        oid = self._blobs.get(rel)
        if oid is None:
            return None
        return subprocess.run(["git", "-C", self.repo, "cat-file", "blob", oid], capture_output=True,
                              check=True).stdout

    def files(self) -> set[str]:
        return set(self._blobs)

    def tree_id(self, commit: str) -> str | None:
        r = subprocess.run(["git", "-C", self.repo, "rev-parse", "--verify", "-q", commit + "^{tree}"],
                           capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None


# ---------------------------------------------------------------- meson / include reading


def _strings(s: str) -> list[str]:
    return re.findall(r"'([^']*)'", s)


def _bracket(text: str, start: int) -> tuple[str, int]:
    """The text inside the balanced parenthesis/bracket opening at text[start]."""
    open_c = text[start]
    close_c = {"(": ")", "[": "]"}[open_c]
    depth = 0
    for i in range(start, len(text)):
        if text[i] == open_c:
            depth += 1
        elif text[i] == close_c:
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
    raise ValueError("unbalanced bracket in meson.build")


def _strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"#.*$", "", ln) for ln in text.splitlines())


def parse_meson(text: str) -> dict:
    """extension modules -> {'sources': [...], 'inc_var': name or None}; plus list vars and include_directories vars."""
    text = _strip_comments(text)
    lists, incs = {}, {}
    for m in re.finditer(r"^\s*(\w+)\s*=\s*\[", text, re.M):
        body, _ = _bracket(text, m.end() - 1)
        lists[m.group(1)] = _strings(body)
    for m in re.finditer(r"^\s*(\w+)\s*=\s*include_directories\(", text, re.M):
        body, _ = _bracket(text, m.end() - 1)
        incs[m.group(1)] = _strings(body)
    mods = {}
    for m in re.finditer(r"extension_module\(", text):
        body, _ = _bracket(text, m.end() - 1)
        name = _strings(body)[0]
        sm = re.search(r"sources\s*:\s*", body)
        srcs: list[str] = []
        if sm:
            rest = body[sm.end():]
            # an expression of '[...]' literals and list variables joined by '+', up to the next top-level ','
            i = 0
            while i < len(rest):
                ch = rest[i]
                if ch == "[":
                    inner, j = _bracket(rest, i)
                    srcs += _strings(inner)
                    i = j
                elif ch.isalpha() or ch == "_":
                    v = re.match(r"\w+", rest[i:]).group(0)
                    srcs += lists.get(v, [])
                    i += len(v)
                elif ch == ",":
                    break
                else:
                    i += 1
        im = re.search(r"include_directories\s*:\s*(\w+)", body)
        mods[name] = {"sources": srcs, "inc_var": im.group(1) if im else None}
    return {"modules": mods, "lists": lists, "incs": incs}


_INC_RES = [re.compile(r'^\s*cdef\s+extern\s+from\s+"([^"]+)"', re.M),
            re.compile(r'^\s*include\s+"([^"]+)"', re.M),
            re.compile(r'^\s*#\s*include\s+"([^"]+)"', re.M)]


def local_includes(data: bytes) -> list[str]:
    text = data.decode("utf-8", "replace")
    out = []
    for rx in _INC_RES:
        out += rx.findall(text)
    return out


def module_sources(tree, meson_dir: str, mod: dict, incs: dict) -> tuple[list[dict], list[str]]:
    """Direct + transitive local sources of one extension module; returns (files, external includes)."""
    inc_dirs = [posixpath.normpath(posixpath.join(meson_dir, d)) for d in incs.get(mod["inc_var"] or "", [])]
    seen: dict[str, str] = {}
    external: set[str] = set()
    todo = [(posixpath.normpath(posixpath.join(meson_dir, s)), "meson sources") for s in mod["sources"]]
    while todo:
        rel, why = todo.pop(0)
        if rel in seen:
            continue
        data = tree.read(rel)
        if data is None:
            external.add(rel)
            continue
        seen[rel] = why
        for inc in local_includes(data):
            cands = [posixpath.normpath(posixpath.join(posixpath.dirname(rel), inc)),
                     posixpath.normpath(posixpath.join(meson_dir, inc))]
            cands += [posixpath.normpath(posixpath.join(d, inc)) for d in inc_dirs]
            hit = next((c for c in cands if tree.read(c) is not None), None)
            if hit is None:
                external.add(inc)
            else:
                todo.append((hit, f"included by {rel}"))
    files = [{"path": p, "sha256": sha256_bytes(tree.read(p)), "via": seen[p]} for p in sorted(seen)]
    return files, sorted(external)


# ---------------------------------------------------------------- build

_AT = re.compile(r"@([A-Z_]+)@")


def generated_from_template(tree, name: str, wheel_bytes: bytes) -> dict | None:
    """A wheel file absent upstream but with `<name>.in` upstream (meson configure_file): the template's @KEY@
    placeholders, the values the wheel file has in their place, and whether substituting them gives the wheel bytes."""
    tpl = tree.read(name + ".in")
    if tpl is None:
        return None
    t, w = tpl.decode(), wheel_bytes.decode("utf-8", "replace")
    keys = _AT.findall(t)
    pat = re.escape(t)
    for k in dict.fromkeys(keys):
        pat = pat.replace(re.escape(f"@{k}@"), f"(?P<{k}>.*?)", 1).replace(re.escape(f"@{k}@"), f"(?P={k})")
    m = re.fullmatch(pat, w, re.S)
    values = m.groupdict() if m else None
    rendered = _AT.sub(lambda mm: values.get(mm.group(1), mm.group(0)), t) if values else None
    return {"template": name + ".in", "template_sha256": sha256_bytes(tpl), "values": values,
            "equal_after_substitution": rendered is not None and rendered.encode() == wheel_bytes}


def build_commit_vs_record(tree, py_rows: list, commit: str) -> dict | None:
    """If a generated file names the git commit the wheel was built from, compare its tree with the record commit."""
    for r in py_rows:
        g = r.get("generated") or {}
        sha = (g.get("values") or {}).get("GIT_SHA")
        if sha:
            tid = getattr(tree, "tree_id", None)
            bt = tid(sha) if tid else None
            rt = tid(commit) if tid else None
            return {"build_commit": sha, "named_in": r["path"], "build_commit_tree": bt, "record_commit_tree": rt,
                    "trees_equal": None if bt is None or rt is None else bt == rt}
    return None


def build(wheel_path: str, tree, commit: str) -> dict:
    with open(wheel_path, "rb") as fh:
        wheel_bytes = fh.read()
    z = zipfile.ZipFile(wheel_path)
    py_rows, data_rows, so_rows, other = [], [], [], []
    meson_cache: dict[str, dict] = {}
    for name in sorted(z.namelist()):
        if name.endswith("/"):
            continue
        b = z.read(name)
        h = sha256_bytes(b)
        if not name.startswith(PACKAGE + "/"):
            other.append({"path": name, "sha256": h})
            continue
        if name.endswith(".so"):
            d = posixpath.dirname(name)
            mod = posixpath.basename(name).split(".")[0]
            if d not in meson_cache:
                mb = tree.read(posixpath.join(d, "meson.build"))
                meson_cache[d] = parse_meson(mb.decode()) if mb is not None else {"modules": {}, "incs": {}}
            mm = meson_cache[d]["modules"].get(mod)
            row = {"path": name, "sha256": h, "module": mod,
                   "meson_build": posixpath.join(d, "meson.build") if mm else None}
            if mm:
                row["sources"], row["external_includes"] = module_sources(tree, d, mm, meson_cache[d]["incs"])
            else:
                row["sources"], row["external_includes"] = [], []
            so_rows.append(row)
            continue
        up = tree.read(name)
        row = {"path": name, "sha256": h, "upstream_sha256": sha256_bytes(up) if up is not None else None}
        row["equal"] = up is not None and row["upstream_sha256"] == h
        if up is None:
            row["generated"] = generated_from_template(tree, name, b)
        (py_rows if name.endswith(".py") else data_rows).append(row)
    summ = {
        "python_files": len(py_rows),
        "python_equal": sum(r["equal"] for r in py_rows),
        "python_differs": [r["path"] for r in py_rows if r["upstream_sha256"] is not None and not r["equal"]],
        "python_missing_upstream": [r["path"] for r in py_rows if r["upstream_sha256"] is None],
        "python_missing_upstream_explained_by_template": [
            r["path"] for r in py_rows if r["upstream_sha256"] is None
            and (r.get("generated") or {}).get("equal_after_substitution")],
        "data_files": len(data_rows),
        "data_equal": sum(r["equal"] for r in data_rows),
        "data_differs": [r["path"] for r in data_rows if r["upstream_sha256"] is not None and not r["equal"]],
        "data_missing_upstream": [r["path"] for r in data_rows if r["upstream_sha256"] is None],
        "compiled_extensions": len(so_rows),
        "compiled_without_meson_entry": [r["path"] for r in so_rows if r["meson_build"] is None],
        "outside_package": len(other),
    }
    me = open(os.path.abspath(__file__), "rb").read()
    return {"schema": SCHEMA, "record_commit": commit, "wheel": posixpath.basename(wheel_path),
            "wheel_sha256": sha256_bytes(wheel_bytes), "wheel_bytes": len(wheel_bytes),
            "builder_sha256": sha256_bytes(me), "summary": summ,
            "build_commit": build_commit_vs_record(tree, py_rows, commit),
            "python": py_rows, "data": data_rows, "compiled": so_rows, "outside_package": other}


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def render_md(doc: dict) -> str:
    s = doc["summary"]
    L = ["# WHEEL_CHECK_R7: anuga 4.2.0 wheel vs the anuga_core record commit", "",
         "Generated by `wheel_check.py build` from the JSON next to it; `wheel_check.py --check` re-renders this file. "
         "PREREG_R7.md, compiled-grades entry, item 1(iii).", "",
         f"- wheel: `{doc['wheel']}`, {doc['wheel_bytes']} bytes, sha256 `{doc['wheel_sha256']}`",
         # upstream ids are never written right after the word "commit": tests/test_commits_on_history.py would
         # read them as claims about our own history
         f"- upstream record id (GeoscienceAustralia/anuga_core): `{doc['record_commit']}`",
         f"- Python files in the wheel: {s['python_files']}; byte-identical to the record commit: {s['python_equal']}",
         f"- Python files that differ: {len(s['python_differs'])}"
         + ("" if not s["python_differs"] else " (" + ", ".join(f"`{p}`" for p in s["python_differs"]) + ")"),
         f"- Python files absent at the record commit: {len(s['python_missing_upstream'])}"
         + ("" if not s["python_missing_upstream"]
            else " (" + ", ".join(f"`{p}`" for p in s["python_missing_upstream"]) + ")"),
         f"- other package files (data, licences, build files): {s['data_files']}; identical: {s['data_equal']}; "
         f"differ: {len(s['data_differs'])}; absent upstream: {len(s['data_missing_upstream'])}",
         f"- compiled extensions: {s['compiled_extensions']}; without a meson.build entry: "
         f"{len(s['compiled_without_meson_entry'])}",
         f"- files outside the package directory (dist-info, scripts, vendored libs): {s['outside_package']}", ""]
    gen = [r for r in doc["python"] + doc["data"] if r.get("generated")]
    if gen:
        L += ["## Files generated at build time (absent upstream, rendered from a template)", ""]
        for r in gen:
            g = r["generated"]
            L += [f"- `{r['path']}` from `{g['template']}` (sha256 `{g['template_sha256']}`): substituting "
                  + ", ".join(f"`{k}` = `{v}`" for k, v in sorted((g["values"] or {}).items()))
                  + f" gives the wheel bytes: {'yes' if g['equal_after_substitution'] else 'NO'}"]
        L += [""]
    bc = doc.get("build_commit")
    if bc:
        verdict = {True: "**equal**", False: "**DIFFERENT**", None: "not compared (commit not in the clone)"}
        L += ["## The commit the wheel was built from", "",
              f"`{bc['named_in']}` names `{bc['build_commit']}` as the build's git commit; it is not the record "
              f"commit. The build commit's tree `{bc['build_commit_tree']}`, the record commit's tree "
              f"`{bc['record_commit_tree']}`: {verdict[bc['trees_equal']]}"
              + (" (every tracked file, sources included, is the same at both commits)." if bc["trees_equal"] else "."),
              ""]
    if s["data_differs"] or s["data_missing_upstream"]:
        L += ["## Non-Python package files that differ or are absent upstream", ""]
        L += [f"- `{p}` (differs)" for p in s["data_differs"]]
        L += [f"- `{p}` (absent at the record commit)" for p in s["data_missing_upstream"]]
        L += [""]
    L += ["## Compiled extensions and the record-commit sources they are built from", "",
          "Read from the `py3.extension_module` call in each directory's meson.build plus transitive local includes. "
          "A `.so` cannot be compared with source; this says which source the build config names, not that the "
          "binary was built from those bytes (no rebuild was done).", ""]
    for r in doc["compiled"]:
        L += [f"### `{r['module']}`", "", f"- `{r['path']}` sha256 `{r['sha256']}`",
              f"- build config: `{r['meson_build']}`"]
        for f in r["sources"]:
            L += [f"  - `{f['path']}` `{f['sha256']}` ({f['via']})"]
        if r["external_includes"]:
            L += ["- includes not in the tree (system/numpy/generated): "
                  + ", ".join(f"`{e}`" for e in r["external_includes"])]
        L += [""]
    L += ["## Files outside the package directory", ""]
    L += [f"- `{r['path']}` `{r['sha256']}`" for r in doc["outside_package"]]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["build"])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--wheel")
    ap.add_argument("--tree", help="a git clone of anuga_core (read at --commit), or a plain directory with --plain")
    ap.add_argument("--plain", action="store_true", help="--tree is a plain directory, not a git clone")
    ap.add_argument("--commit", default=RECORD_COMMIT)
    ap.add_argument("--out-json", default=OUT_JSON)
    ap.add_argument("--out-md", default=OUT_MD)
    a = ap.parse_args(argv)

    def tree():
        return DirTree(a.tree) if a.plain else GitTree(a.tree, a.commit)

    if a.cmd == "build":
        if not (a.wheel and a.tree):
            ap.error("build needs --wheel and --tree")
        doc = build(a.wheel, tree(), a.commit)
        with open(a.out_json, "w") as fh:
            fh.write(dumps(doc))
        with open(a.out_md, "w") as fh:
            fh.write(render_md(doc))
        s = doc["summary"]
        print(f"python {s['python_equal']}/{s['python_files']} equal; differs {s['python_differs']}; "
              f"missing {s['python_missing_upstream']}; compiled {s['compiled_extensions']}")
        return 0
    if not a.check:
        ap.error("give build or --check")
    with open(a.out_json) as fh:
        doc = json.load(fh)
    ok = True
    if open(a.out_md).read() != render_md(doc):
        print("FAIL: the MD is not the render of the JSON")
        ok = False
    if a.wheel and a.tree:
        fresh = build(a.wheel, tree(), a.commit)
        if dumps(fresh) != dumps(doc):
            print("FAIL: a fresh build differs from the committed JSON")
            ok = False
        else:
            print("fresh build equals the committed JSON")
    else:
        print("inputs not given: checked the MD render only")
    print("OK" if ok else "CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
