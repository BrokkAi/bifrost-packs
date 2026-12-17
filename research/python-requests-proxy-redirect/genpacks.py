"""Generate the requests 2.7.0 to 2.30.x declaration pack (BrokkAi/bifrost-packs#751).

From 2.3.0 up to 2.31.0, a request sent through a proxy whose URL carries
credentials (`http://user:pass@proxy:3128`) and redirected to an HTTPS origin
had its `Proxy-Authorization` header rebuilt by `Session.rebuild_proxies` and
sent to the destination inside the CONNECT tunnel (CVE-2023-32681,
GHSA-j8r2-6x86-q33q, fix 74ea7cf7, released in 2.31.0).

`bifrost.python-requests-declarations` covers 2.32.0 and later. This pack
declares the same module functions and `Session` methods for `>=2.7.0,
<2.31.0`, with record ids that carry the range
(`member.python.requests-2-7-0.<...>`), so the rule selects only affected
releases. It is generated from the released 0.1.0 pack: every signature it
declares is the one requests has at every tag from v2.7.0 to v2.30.0, which
`--verify-source` checks. Releases from 2.3.0 to 2.6.x are not claimed:
`requests.get` gained `params` in 2.7.0, and `Session.request` moved `json`
twice in 2.4.x.

Usage:
  python3 research/python-requests-proxy-redirect/genpacks.py [--check]
  python3 research/python-requests-proxy-redirect/genpacks.py --verify-source <requests clone>
"""

import ast
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "semantic-packs/python/http-client/bifrost.python-requests-declarations.json"
PACK = ROOT / "semantic-packs/python/http-client/bifrost.python-requests-2-7-0-declarations.json"
PACK_ID = "bifrost.python-requests-2-7-0-declarations"
VERSION = "0.1.0"
RANGE = ">=2.7.0, <2.31.0"
RID = "requests-2-7-0"
FIRST = ("2.7.0", "b7bd29734022e634634d908e10bbf7a5ac15e76b")
LAST = ("2.30.0", "2ad18e0e10e7d7ecd5384c378f25ec8821a10a29")
LOW, FIXED = (2, 7, 0), (2, 31, 0)
# Session.get without params, as in the 2.32 shard of the released pack.
SESSION_GET = "member.python.requests.2-32.requests-sessions-session.get"


def rename(text):
    return text.replace("type.python.requests", f"type.python.{RID}").replace(
        "member.python.requests.2-32.", f"member.python.{RID}.").replace(
        "member.python.requests.", f"member.python.{RID}.")


def members_and_types():
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    shards = {s["id"]: s for s in source["shards"]}
    base = shards["declarations.python-requests"]["payload"]
    get = next(m for s in source["shards"] for m in s["payload"]["members"] if m["id"] == SESSION_GET)
    members = copy.deepcopy(base["members"])
    at = next(i for i, m in enumerate(members) if m["id"].endswith("session.request")) + 1
    members.insert(at, copy.deepcopy(get))
    return copy.deepcopy(base["types"]), members


def build():
    types, members = members_and_types()
    payload = json.loads(rename(json.dumps({"kind": "declaration_facts", "types": types, "members": members,
                                            "relations": []})))
    return {
        "schema_version": 16,
        "pack_id": PACK_ID,
        "version": VERSION,
        "producer": {"name": "bifrost-reviewed-python-models", "version": "0.1.0"},
        "language": "python",
        "ecosystem": "python",
        "compatibility": {"toolchains": []},
        "provenance": {
            "source": "requests source (requests/__init__.py, api.py, sessions.py)",
            "revision": f"psf/requests v{FIRST[0]} ({FIRST[1]}) to v{LAST[0]} ({LAST[1]}), every 2.x tag between",
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": f"declarations.python-{RID}",
            "activation": [{"package": {"name": "pkg:pypi/requests", "version": RANGE}, "targets": [],
                            "configurations": []}],
            "payload": payload,
        }],
    }


def render():
    return json.dumps(build(), indent=2) + "\n"


def tag_key(tag):
    return tuple(int(x) for x in tag.lstrip("v").split("."))


def declared_formals(member):
    return [("**" if p.get("variadic") else "") + p["name"] for p in member["signature"]["parameters"]]


def source_formals(node):
    args = node.args
    names = [a.arg for a in args.args if a.arg != "self"]
    names += [a.arg for a in args.kwonlyargs]
    if args.kwarg:
        names.append("**" + args.kwarg.arg)
    return names


def verify_source(clone):
    def show(tag, *paths):
        for path in paths:
            result = subprocess.run(["git", "-C", clone, "show", f"{tag}:{path}"], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout
        return ""

    tags = subprocess.run(["git", "-C", clone, "tag"], check=True, capture_output=True, text=True).stdout.split()
    tags = sorted((t for t in tags if re.fullmatch(r"v?2\.\d+\.\d+", t) and LOW <= tag_key(t) < FIXED), key=tag_key)
    _, members = members_and_types()
    bad = []
    for tag in tags:
        api = ast.parse(show(tag, "requests/api.py", "src/requests/api.py"))
        sessions = ast.parse(show(tag, "requests/sessions.py", "src/requests/sessions.py"))
        funcs = {f.name: f for f in api.body if isinstance(f, ast.FunctionDef)}
        funcs.update({f.name: f for f in sessions.body if isinstance(f, ast.FunctionDef) and f.name == "session"})
        cls = next(c for c in sessions.body if isinstance(c, ast.ClassDef) and c.name == "Session")
        meths = {f.name: f for f in cls.body if isinstance(f, ast.FunctionDef)}
        for member in members:
            table = meths if member["member_kind"] == "method" else funcs
            node = table.get(member["name"])
            if node is None or source_formals(node) != declared_formals(member):
                bad.append(f"{tag}: {member['locator']['symbol']} differs")
        src = show(tag, "requests/sessions.py", "src/requests/sessions.py")
        mixin = next((c for c in sessions.body if isinstance(c, ast.ClassDef) and c.name == "SessionRedirectMixin"), None)
        rebuild = next((f for f in (mixin.body if mixin else []) if isinstance(f, ast.FunctionDef)
                        and f.name == "rebuild_proxies"), None)
        if rebuild is None or "Proxy-Authorization" not in ast.get_source_segment(src, rebuild):
            bad.append(f"{tag}: rebuild_proxies does not set Proxy-Authorization")
    fixed = show("v2.31.0", "requests/sessions.py", "src/requests/sessions.py")
    if "not scheme.startswith('https') and username and password" not in fixed:
        bad.append("v2.31.0: rebuild_proxies still sets Proxy-Authorization for https")
    for line in bad:
        print(line)
    print(f"{len(tags)} affected tags checked ({tags[0]} to {tags[-1]}), {len(bad)} mismatches")
    return not bad


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return 0 if verify_source(argv[1]) else 1
    text = render()
    if argv[:1] == ["--check"]:
        if not PACK.exists() or PACK.read_text(encoding="utf-8") != text:
            print(f"{PACK.relative_to(ROOT)} is stale; run genpacks.py")
            return 1
        return 0
    PACK.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
