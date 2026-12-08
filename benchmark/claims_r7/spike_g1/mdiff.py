import sys, tomllib
a = tomllib.load(open(sys.argv[1], "rb"))
b = tomllib.load(open(sys.argv[2], "rb"))
print("julia", a.get("julia_version"), "->", b.get("julia_version"), "| project_hash", a.get("project_hash"), "->", b.get("project_hash"))
def ent(m):
    return {k: (v[0].get("version", "stdlib"), v[0].get("git-tree-sha1", v[0].get("path", "")), v[0].get("uuid")) for k, v in m["deps"].items()}
ea, eb = ent(a), ent(b)
print("entries", len(ea), "->", len(eb))
for k in sorted(ea):
    if k not in eb:
        print("REMOVED", k, ea[k])
    elif ea[k] != eb[k]:
        print("MOVED", k, ea[k], "->", eb[k])
# deps-list changes of existing entries (e.g. new weakdep edges)
for k in sorted(ea):
    if k in eb and a["deps"][k][0] != b["deps"][k][0] and ea[k] == eb[k]:
        da, db = a["deps"][k][0], b["deps"][k][0]
        keys = sorted(set(da) | set(db))
        print("ENTRY-CHANGED (same version)", k, [x for x in keys if da.get(x) != db.get(x)])
for k in sorted(eb):
    if k not in ea:
        print("ADDED", k, eb[k][0], eb[k][1])
