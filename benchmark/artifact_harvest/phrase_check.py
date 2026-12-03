"""Diagnostic (not part of the rule): does each kept repository of a source list contain one of the phrases literally
(name, description, topics)? Re-sends each query of the list once, unauthenticated.

    python3 -I benchmark/artifact_harvest/phrase_check.py benchmark/artifact_harvest/source_list_v2_unquoted.json
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request

PH = ["runge-kutta", "finite-volume", "hyperbolic-pde", "hyperbolic pde", "conservation-law", "conservation-laws",
      "time-integration", "hyperbolic"]
src = json.load(open(sys.argv[1]))
for p in src["pools"]:
    for qi, qq in enumerate(p["queries"]):
        q = qq["query"]
        url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
            {"q": q, "sort": "stars", "order": "desc", "per_page": 11})
        req = urllib.request.Request(url, headers={"User-Agent": "artifact-benchmark-source-list",
                                                   "Accept": "application/vnd.github+json"})
        d = json.loads(urllib.request.urlopen(req, timeout=60).read())
        kept = {r["full_name"] for r in p["repos"]}
        for it in d["items"]:
            if it["full_name"] not in kept:
                continue
            text = " ".join([it["name"], it.get("description") or "", " ".join(it.get("topics") or [])]).lower()
            norm = re.sub(r"[\s_\-]+", " ", text)
            hits = sorted({ph for ph in PH if ph.replace("-", " ") in norm})
            print(p["pool"], it["full_name"], "PHRASES:", hits)
        time.sleep(7)
