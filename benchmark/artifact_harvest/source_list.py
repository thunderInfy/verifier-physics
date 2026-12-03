"""The population of round 1 of the artifact benchmark: which repositories are searched (benchmark/ARTIFACT_PREREG.md,
section 1.1). Run ONCE, before any extraction; its output source_list.json is committed and pinned.

    uv run python benchmark/artifact_harvest/source_list.py            # writes source_list.json (refuses to overwrite)

The rule, fixed in the prereg:
* GitHub repository search API, unauthenticated (no token is read or sent, whatever the environment holds), public
  read only. One query per language L (version 2, the population of round 1):
      q = 'runge-kutta OR finite-volume OR "hyperbolic pde" OR "conservation law" OR "conservation laws" OR
           "time integration" in:name,description,topics language:<L> fork:false'   (one line; QUERY is the exact text)
      sort = stars, order = desc
  Version 1 (QUERY_V1, kept as the record; its output is source_list_v1.json, written by this script's previous
  version, sha256 c24db64c09cf8cbece5584219688eee72dde4c41891c3aa34839905160a73ad9, commit 87cf0a0) had the bare term
  'hyperbolic' in place of the four phrases 'hyperbolic-pde', 'conservation-law', 'conservation-laws',
  'time-integration'; it pulled in hyperbolic-geometry machine-learning repositories. The change was made at term
  level after seeing v1's repository names and before any extraction (benchmark/ARTIFACT_PREREG.md, section 1.1).
  The four phrases were first sent hyphenated and unquoted (QUERY_V2_UNQUOTED; output source_list_v2_unquoted.json,
  a record, not the population). GitHub did not read them as phrases: 11 of the 30 repositories it returned have none
  of the phrases in name, description or topics (phrase_check.py, phrase_check_v2_unquoted.txt). As decided before
  the run for that case, they are now sent as quoted phrases with a space. 'runge-kutta' and 'finite-volume' are
  kept exactly as in v1.
  Archived repositories are IN (no archived: qualifier). Forks are out (fork:false).
* Pools: Python (one query), Julia (one query), C/C++/Fortran pooled (three queries, L = C, C++, Fortran; their
  results merged and the top 10 by stars kept, ties by full name).
* Top 10 by stars per pool. If a pool has fewer than 10 hits, all are taken and the output says so
  ("fewer_than_10": true).
* Per repository: full name, stars, primary language, archived flag, default branch and the commit SHA of the
  default branch at query time (one GET of /repos/{full_name}/commits/{branch}), the query string that found it and
  the UTC time of that query.
* Each query asks for 11 results so a tie in stars at the 10th place is visible ("boundary_tie"); the 11th is not
  taken. GitHub's own order decides inside a tie of a single query.
* Any HTTP error, a rate limit, or an "incomplete_results" answer stops the script with nothing written. Nothing is
  cloned, fetched or extracted here.

Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "source_list.json"
API = "https://api.github.com"
QUERY_V1 = "runge-kutta OR finite-volume OR hyperbolic in:name,description,topics language:{L} fork:false"
QUERY_V2_UNQUOTED = ("runge-kutta OR finite-volume OR hyperbolic-pde OR conservation-law OR conservation-laws OR "
                     "time-integration in:name,description,topics language:{L} fork:false")
QUERY = ('runge-kutta OR finite-volume OR "hyperbolic pde" OR "conservation law" OR "conservation laws" OR '
         '"time integration" in:name,description,topics language:{L} fork:false')
QUERY_VERSION = 2
POOLS = {
    "Python": ["Python"],
    "Julia": ["Julia"],
    "C/C++/Fortran": ["C", "C++", "Fortran"],
}
TOP = 10
USER_AGENT = "artifact-benchmark-source-list"


class Stop(RuntimeError):
    """The API could not give a complete answer; nothing is written."""


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get(url: str, accept: str = "application/vnd.github+json") -> tuple[bytes, dict]:
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": USER_AGENT,
                                               "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        raise Stop(f"HTTP {e.code} on {url}: {e.read()[:300]!r} (rate-limit remaining: "
                   f"{e.headers.get('X-RateLimit-Remaining')})") from None
    except urllib.error.URLError as e:
        raise Stop(f"API not reachable ({url}): {e.reason}") from None


def search(lang: str) -> dict:
    q = QUERY.format(L=lang)
    params = {"q": q, "sort": "stars", "order": "desc", "per_page": TOP + 1}
    url = f"{API}/search/repositories?{urllib.parse.urlencode(params)}"
    at = _now()
    body, _ = _get(url)
    data = json.loads(body)
    if data.get("incomplete_results"):
        raise Stop(f"incomplete_results for query {q!r}")
    items = [{
        "full_name": it["full_name"],
        "stars": it["stargazers_count"],
        "language": it.get("language"),
        "archived": bool(it.get("archived")),
        "default_branch": it["default_branch"],
        "query": q,
        "queried_at": at,
    } for it in data["items"]]
    return {"query": q, "language": lang, "queried_at": at, "total_count": data["total_count"], "items": items}


def head_sha(full_name: str, branch: str) -> str:
    url = f"{API}/repos/{full_name}/commits/{urllib.parse.quote(branch, safe='')}"
    body, _ = _get(url, accept="application/vnd.github.sha")
    sha = body.decode().strip()
    if len(sha) != 40 or any(ch not in "0123456789abcdef" for ch in sha):
        raise Stop(f"unexpected answer for the head of {full_name}@{branch}: {sha[:80]!r}")
    return sha


def pool(name: str, langs: list[str]) -> dict:
    results = []
    for i, L in enumerate(langs):
        if i:
            time.sleep(7)      # unauthenticated search: 10 requests per minute
        results.append(search(L))
    merged = [it for r in results for it in r["items"]]
    if len(langs) > 1:
        merged.sort(key=lambda it: (-it["stars"], it["full_name"]))
    seen, uniq = set(), []
    for it in merged:
        if it["full_name"] not in seen:
            seen.add(it["full_name"])
            uniq.append(it)
    kept = uniq[:TOP]
    tie = len(uniq) > TOP and uniq[TOP]["stars"] == uniq[TOP - 1]["stars"]
    return {
        "pool": name,
        "queries": [{k: r[k] for k in ("language", "query", "queried_at", "total_count")} for r in results],
        "hits_total": sum(r["total_count"] for r in results),
        "fewer_than_10": len(kept) < TOP,
        "boundary_tie": tie,
        "repos": kept,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if a.out.exists():
        print(f"{a.out} exists: the population is frozen; not overwritten", file=sys.stderr)
        return 2
    started = _now()
    try:
        pools = []
        for j, (name, langs) in enumerate(POOLS.items()):
            if j:
                time.sleep(7)
            pools.append(pool(name, langs))
        for p in pools:
            for it in p["repos"]:
                it["commit_sha"] = head_sha(it["full_name"], it["default_branch"])
    except Stop as e:
        print(f"STOPPED, nothing written: {e}", file=sys.stderr)
        return 1
    out = {
        "what": "population of round 1 of the artifact benchmark (benchmark/ARTIFACT_PREREG.md, section 1.1)",
        "query_version": QUERY_VERSION,
        "query_template": QUERY,
        "script": "benchmark/artifact_harvest/source_list.py",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "api": API,
        "authenticated": False,
        "started_at": started,
        "finished_at": _now(),
        "pools": pools,
    }
    a.out.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {a.out}: " + ", ".join(f"{p['pool']} {len(p['repos'])}" for p in pools))
    return 0


if __name__ == "__main__":
    sys.exit(main())
