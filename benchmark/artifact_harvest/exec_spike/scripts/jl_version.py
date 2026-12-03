# EXPLORATORY: execution-extraction spike helper (not a round-2 result)
import json, sys
d = json.load(open(sys.argv[1]))
st = [v for v, x in d.items() if x.get('stable')]
st.sort(key=lambda s: tuple(int(p) for p in s.split('.')))
v = st[-1]
print(v)
for f in d[v]['files']:
    if f['os'] == 'linux' and f['arch'] == 'x86_64' and f['kind'] == 'archive' and f['extension'] == 'tar.gz':
        print(f['url'], f['sha256'])
