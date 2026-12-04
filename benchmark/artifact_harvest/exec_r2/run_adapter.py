"""Route (b), round 2: runs one Python adapter (inside bubblewrap, no network) and writes its output as JSON.
Copied from exec_spike/run_adapter.py; changes: the output schema below (status, form, positions, c, unmapped),
probe.py's sha256 in the output, no EXPLORATORY note.

Usage: python -I run_adapter.py <adapter.py> <source root at the record's commit> <out.json>

The adapter module defines REPOSITORY, COMMIT and extract(src_root) -> list of per-artifact dicts with:
  artifact_id, status (manifest.STATUSES), method, calls (file:line at the commit), replaced, and, when it ran,
  form ('shu_osher' | 'butcher'), positions_from ('code' | 'record'), c_source ('time argument' | 'constructor' |
  None) and reading (probe.Probe.read output, or {'butcher': {...}} for a table), else reason (file:line).
Output per artifact, besides those fields: positions (every non-c coefficient of the reading in the artifact's form,
value as an exact rational 'p/q' with kind 'exact' or 'double' (+ repr)), butcher (the full Butcher reading),
c (or null), unmapped (coefficients the reading could not put at a position) and all_non_c_mapped. These are
adapter outputs only: nothing here compares them with any record.
"""
import hashlib
import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from probe import exact  # noqa: E402


def entry(v):
    e = exact(v)
    out = {'value': e['value'], 'kind': 'double' if e['float'] else 'exact'}
    if e['float']:
        out['repr'] = e['repr']
    return out


def split_c(d):
    pos = {k: entry(v) for k, v in sorted(d.items()) if not k.startswith('c[')}
    c = {k: entry(v) for k, v in sorted(d.items()) if k.startswith('c[')}
    return pos, (c or None)


def normalise(a):
    r = a.pop('reading', None)
    if r is None:
        return a
    form = a['form']
    pos, c = split_c(r[form])
    bpos, bc = split_c(r.get('butcher', {}))
    a['positions'] = pos
    a['butcher'] = dict(bpos, **(bc or {}))
    a['c'] = c if c is not None else bc
    if a['c'] is None:
        a['c_source'] = None
    a['unmapped'] = {k: entry(v) for k, v in sorted((r.get('unmapped') or {}).items())}
    a['all_non_c_mapped'] = not a['unmapped']
    for k in ('stages', 'calls', 'c_calls', 'table_as_stored', 'eltypes'):
        if k in r:
            v = r[k]
            a[k] = {kk: entry(vv) for kk, vv in sorted(v.items())} if isinstance(v, dict) else v
    return a


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def main(adapter, src, out):
    sys.path.insert(0, src)
    spec = importlib.util.spec_from_file_location('adapter', adapter)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    arts = [normalise(a) for a in mod.extract(src)]
    res = {'route': 'b', 'repository': mod.REPOSITORY, 'commit': mod.COMMIT,
           'adapter': 'benchmark/artifact_harvest/exec_r2/adapters/' + os.path.basename(adapter),
           'adapter_sha256': sha(adapter), 'probe_sha256': sha(os.path.join(HERE, 'probe.py')),
           'run_adapter_sha256': sha(os.path.abspath(__file__)),
           'python': sys.version.split()[0], 'artifacts': arts}
    with open(out, 'w') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write('\n')


if __name__ == '__main__':
    try:
        main(*sys.argv[1:4])
    except Exception:
        traceback.print_exc()
        sys.exit(2)
