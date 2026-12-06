"""Round 5 adapter writer: pack resolution.json and the adapter file into the session's one output file.

Run last, from the folder where you wrote resolution.json (and adapter.py or adapter.jl):
    python3 -I <inputs folder>/pack_output.py
It reads FUNCTION.txt and MANIFEST.json from its own folder and the src/ tree beside them, checks resolution.json
against CONTRACT.md's rules, and writes adapter_r5.json in the current folder. It prints the problems and writes
nothing if a rule is broken. It never imports or runs the adapter or any repository code. Standard library only.
"""
import hashlib
import json
import os
import sys

SCHEMA = "adapters_r5/resolution v1"
OUT_SCHEMA = "adapters_r5/output v1"
KEYS = ("schema", "function", "status", "reason", "step_site", "language", "call_path", "adapter_file",
        "no_adapter_reason", "contract", "choices", "notes")
LANGS = ("python", "julia", "cython", "c", "c++", "fortran", "cuda", "other")
COMPILED = ("cython", "c", "c++", "fortran", "cuda", "other")  # S15-OPEN: Cython and "other" count as compiled
ADAPTER_OF = {"python": "adapter.py", "julia": "adapter.jl"}
EXT_LANGS = {".py": ("python",), ".jl": ("julia",), ".pyx": ("cython",), ".pxd": ("cython",), ".pxi": ("cython",),
             ".c": ("c", "c++"), ".h": ("c", "c++"), ".cc": ("c++",), ".cpp": ("c++",), ".cxx": ("c++",),
             ".hpp": ("c++",), ".hh": ("c++",), ".hxx": ("c++",), ".inl": ("c++",), ".tpp": ("c++",),
             ".f": ("fortran",), ".for": ("fortran",), ".f77": ("fortran",), ".f90": ("fortran",),
             ".f95": ("fortran",), ".f03": ("fortran",), ".f08": ("fortran",), ".fpp": ("fortran",),
             ".cu": ("cuda",), ".cuh": ("cuda",)}
CHOICE_KEYS = ("what", "value", "cite", "why_not_forced")
# a method/order the function string does not name, taken from the code's default (s15 ADAPTER RULES, DEFAULT-CONFIG)
DEFAULT_CONFIG_WHAT = "default method/order"
HOP_KEYS = ("path", "line", "what")


def _site_problems(where, site, src):
    if not isinstance(site, dict) or set(site) != {"path", "line"}:
        return [f"{where} must be {{'path', 'line'}}"]
    p, ln = site["path"], site["line"]
    if not isinstance(p, str) or not p or p.startswith("/") or ".." in p.split("/"):
        return [f"{where}.path must be a path under src/"]
    if not isinstance(ln, int) or isinstance(ln, bool) or ln < 1:
        return [f"{where}.line must be a positive integer"]
    if src is not None:
        f = os.path.join(src, p)
        if not os.path.isfile(f):
            return [f"{where}.path {p} is not a file under src/"]
        with open(f, "rb") as fh:
            n = fh.read().count(b"\n") + 1
        if ln > n:
            return [f"{where}.line {ln} is past the end of {p} ({n} lines)"]
    return []


def problems(res, function, src=None, adapter_text=None):
    """The list of rule violations of a resolution record (empty = valid). src: the src/ folder to check paths
    against (None: not checked). adapter_text: the adapter file's text, or None if there is none."""
    if not isinstance(res, dict):
        return ["resolution.json must be one JSON object"]
    out = []
    keys = set(res)
    if keys != set(KEYS):
        miss, extra = sorted(set(KEYS) - keys), sorted(keys - set(KEYS))
        return [f"keys differ: missing {miss}, not allowed {extra}"]
    if res["schema"] != SCHEMA:
        out.append(f"schema must be {SCHEMA!r}")
    if res["function"] != function:
        out.append("function must be FUNCTION.txt verbatim")
    if not isinstance(res["call_path"], list):
        out.append("call_path must be a list")
    else:
        for i, h in enumerate(res["call_path"]):
            if not isinstance(h, dict) or set(h) != set(HOP_KEYS) or not isinstance(h["what"], str):
                out.append(f"call_path[{i}] must be {{'path', 'line', 'what'}}")
            else:
                out += _site_problems(f"call_path[{i}]", {"path": h["path"], "line": h["line"]}, src)
    if not isinstance(res["choices"], list):
        out.append("choices must be a list")
        choices = []
    else:
        choices = res["choices"]
        for i, c in enumerate(choices):
            if not isinstance(c, dict) or set(c) != set(CHOICE_KEYS):
                out.append(f"choices[{i}] must have exactly the keys {list(CHOICE_KEYS)}")
            elif not all(isinstance(c[k], str) and c[k] for k in ("what", "value", "why_not_forced")) or \
                    not (c["cite"] is None or isinstance(c["cite"], str)):
                out.append(f"choices[{i}]: what, value, why_not_forced are non-empty strings; cite a string or null")
            elif c["what"] == DEFAULT_CONFIG_WHAT and (res.get("status") != "RESOLVED" or not c["cite"]):
                out.append(f"choices[{i}]: a '{DEFAULT_CONFIG_WHAT}' choice needs status RESOLVED and a cite "
                           "(path:line of the default)")
    if not (res["notes"] is None or isinstance(res["notes"], str)):
        out.append("notes must be a string or null")
    st = res["status"]
    if st == "NOT REACHED":
        if not isinstance(res["reason"], str) or not res["reason"].strip():
            out.append("NOT REACHED needs a non-empty reason")
        for k in ("step_site", "language", "adapter_file", "no_adapter_reason", "contract"):
            if res[k] is not None:
                out.append(f"NOT REACHED: {k} must be null")
        if adapter_text is not None:
            out.append("NOT REACHED: there must be no adapter file")
    elif st == "RESOLVED":
        if res["reason"] is not None:
            out.append("RESOLVED: reason must be null")
        out += _site_problems("step_site", res["step_site"], src)
        lang = res["language"]
        if lang not in LANGS:
            out.append(f"language must be one of {list(LANGS)}")
        elif isinstance(res["step_site"], dict) and isinstance(res["step_site"].get("path"), str):
            ext = os.path.splitext(res["step_site"]["path"])[1].lower()
            if lang != "other" and lang not in EXT_LANGS.get(ext, ()):
                out.append(f"language {lang!r} does not fit the step site's extension {ext!r}")
        if not any(isinstance(c, dict) and c.get("what") == "resolution" for c in choices):
            out.append("RESOLVED: choices must contain one entry with what = 'resolution'")
        af, nar = res["adapter_file"], res["no_adapter_reason"]
        if lang in COMPILED:
            if af is not None or nar != "compiled" or res["contract"] is not None:
                out.append("a compiled step site: adapter_file null, no_adapter_reason 'compiled', contract null")
            if adapter_text is not None:
                out.append("a compiled step site: there must be no adapter file")
        elif lang in ADAPTER_OF:
            if af is None:
                if nar != "no fixed-dt entry" or res["contract"] is not None:
                    out.append("no adapter file: no_adapter_reason must be 'no fixed-dt entry' and contract null")
                if adapter_text is not None:
                    out.append("adapter_file is null but an adapter file exists")
            else:
                if af != ADAPTER_OF[lang]:
                    out.append(f"adapter_file must be {ADAPTER_OF[lang]!r} for {lang}")
                if nar is not None:
                    out.append("no_adapter_reason must be null when there is an adapter file")
                if res["contract"] not in ("state", "increment"):
                    out.append("contract must be 'state' or 'increment'")
                if adapter_text is None:
                    out.append(f"{af} is missing")
    else:
        out.append("status must be 'RESOLVED' or 'NOT REACHED'")
    return out


def pack(inputs, workdir, out_path):
    with open(os.path.join(inputs, "FUNCTION.txt"), encoding="utf-8") as fh:
        function = fh.read()
    with open(os.path.join(inputs, "MANIFEST.json"), "rb") as fh:
        man_sha = hashlib.sha256(fh.read()).hexdigest()
    try:
        with open(os.path.join(workdir, "resolution.json"), encoding="utf-8") as fh:
            res = json.load(fh)
    except (OSError, ValueError) as e:
        return [f"resolution.json: {e}"]
    af = res.get("adapter_file") if isinstance(res, dict) else None
    text = None
    if isinstance(af, str) and af in ADAPTER_OF.values():
        p = os.path.join(workdir, af)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
    else:
        for name in ADAPTER_OF.values():
            if os.path.isfile(os.path.join(workdir, name)):
                with open(os.path.join(workdir, name), encoding="utf-8") as fh:
                    text = fh.read()
    bad = problems(res, function, os.path.join(inputs, "src"), text)
    if bad:
        return bad
    doc = {"schema": OUT_SCHEMA, "inputs_manifest_sha256": man_sha, "resolution": res,
           "adapter": None if text is None else {"file": af, "source": text,
                                                 "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return []


def main(argv):
    inputs = os.path.dirname(os.path.abspath(__file__))
    workdir = os.getcwd()
    bad = pack(inputs, workdir, os.path.join(workdir, "adapter_r5.json"))
    if bad:
        print("NOT WRITTEN; fix these and run again:")
        for b in bad:
            print("  - " + b)
        return 1
    print("wrote adapter_r5.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
