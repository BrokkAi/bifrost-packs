"""Check which urllib3 releases ignore the PoolManager constructor's `retries` for redirects (#445).

CVE-2025-50181 (GHSA-pq67-6m6q-mj2v): before 2.5.0, `PoolManager(retries=...)`
and `ProxyManager(retries=...)` passed the value to the connection pools only.
`PoolManager.urlopen` follows redirects itself and built its redirect policy
from the per-request `retries` (`kw.get("retries")`, default None), so a
constructor value such as `retries=False` or `Retry(redirect=0)` did not stop
redirects. 2.5.0 (fix f05b1329) converts a constructor `retries` in `__init__`
and makes `urlopen` fall back to `response.retries`.

This parses `src/urllib3/poolmanager.py` at every release tag from 1.26.0 to
the newest 2.x and checks that the fix is absent before 2.5.0 and present from
2.5.0. Run it against a urllib3 clone:

  python3 research/python-urllib3-retries-redirect/verify_source.py <urllib3 clone>
"""

import ast
import re
import subprocess
import sys

FIXED = (2, 5, 0)


def key(tag):
    return tuple(int(part) for part in tag.split("."))


def method_source(text, cls, name):
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == cls:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == name:
                    return ast.get_source_segment(text, item)
    return None


def main(clone):
    tags = subprocess.run(["git", "-C", clone, "tag"], check=True, capture_output=True, text=True).stdout.split()
    tags = sorted((t for t in tags if re.fullmatch(r"(?:1\.26|2\.\d+)\.\d+", t)), key=key)
    bad = []
    for tag in tags:
        shown = subprocess.run(["git", "-C", clone, "show", f"{tag}:src/urllib3/poolmanager.py"],
                               capture_output=True, text=True)
        init = method_source(shown.stdout, "PoolManager", "__init__") or ""
        urlopen = method_source(shown.stdout, "PoolManager", "urlopen") or ""
        if not urlopen:
            bad.append(f"{tag}: PoolManager.urlopen not found")
            continue
        fixed = 'connection_pool_kw["retries"]' in init and 'kw.get("retries", response.retries)' in urlopen
        ignores = 'kw.get("retries")' in urlopen and "retries" not in init
        if key(tag) >= FIXED and not fixed:
            bad.append(f"{tag}: expected the constructor retries to govern redirects")
        if key(tag) < FIXED and not ignores:
            bad.append(f"{tag}: expected PoolManager.urlopen to ignore the constructor retries")
    affected = [t for t in tags if key(t) < FIXED]
    for line in bad:
        print(line)
    print(f"{len(tags)} tags checked ({tags[0]} to {tags[-1]}); {len(affected)} affected "
          f"({affected[0]} to {affected[-1]}); {len(bad)} mismatches")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
