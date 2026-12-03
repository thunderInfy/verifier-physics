"""EXPLORATORY: runs one adapter (inside bubblewrap, no network) and writes its readings as JSON.

Usage: python -I run_adapter.py <adapter.py> <source root at the record's commit> <out.json>

The adapter module defines REPOSITORY, COMMIT and extract(src_root) -> list of per-artifact dicts. Each dict has
artifact_id, executable (bool), method ('tagging' | 'constructor' | 'float->exact' | None), calls (file:line
citations at the commit), and either `reading` (from probe.Probe.read or a table read, values as Python numbers) or
`reason` (why not executable, with file:line).
"""
import hashlib
import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from probe import exact_map  # noqa: E402


def main(adapter, src, out):
    sys.path.insert(0, src)
    spec = importlib.util.spec_from_file_location('adapter', adapter)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sha = hashlib.sha256(open(adapter, 'rb').read()).hexdigest()
    arts = mod.extract(src)
    for a in arts:
        r = a.pop('reading', None)
        if r is not None:
            a['reading'] = {k: (exact_map(v) if isinstance(v, dict) else v) for k, v in r.items()}
    res = {'note': 'EXPLORATORY: execution-extraction spike output, not a round-2 result',
           'repository': mod.REPOSITORY, 'commit': mod.COMMIT,
           'adapter': os.path.relpath(adapter, os.path.dirname(os.path.dirname(os.path.dirname(HERE)))),
           'adapter_sha256': sha, 'python': sys.version.split()[0], 'artifacts': arts}
    write_json(out, res)


def write_json(path, obj):
    """JSON with the 'note' key (first) on the first line, so the file's first line says EXPLORATORY."""
    s = json.dumps(obj, indent=1)
    with open(path, 'w') as fh:
        fh.write('{' + s[1:].lstrip() + '\n')


if __name__ == '__main__':
    try:
        main(*sys.argv[1:4])
    except Exception:
        traceback.print_exc()
        sys.exit(2)
