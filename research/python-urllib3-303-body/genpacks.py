"""Generate the urllib3 1.26 declaration packs (BrokkAi/bifrost-packs#749 and #445).

Before 1.26.18 (and 2.0.7), when a redirect answered with 303 See Other turned
a request into a GET, urllib3 still sent the original body to the redirect
target (CVE-2023-45803, GHSA-g4mx-q9vg-27p4; fixes b594c5ce for 1.26.18 and
4e50fbc5 for 2.0.7). The 2.x releases are covered by the range packs from
`research/python-urllib3-redirect/genpacks.py`. This pack declares the 1.26
request surface under record ids that carry the range
(`member.python.urllib3-1-26-0.<...>`), so the rule selects only affected
releases. `--verify-source` checks every declared signature at all 21 tags from
1.26.0 to 1.26.20, that the 303 branch of `PoolManager.urlopen` keeps the body
up to 1.26.17, and that 1.26.18 and later drop it.

A second pack, `bifrost.python-urllib3-1-26-18-declarations`, declares the same
surface for 1.26.18 up to 1.27.0 under `member.python.urllib3-1-26-18.<...>`
ids (#445: every 1.26 release ignores a `retries` value given to the
PoolManager constructor when it follows redirects, CVE-2025-50181).

Usage:
  python3 research/python-urllib3-303-body/genpacks.py [--check]
  python3 research/python-urllib3-303-body/genpacks.py --verify-source <urllib3 clone>
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "semantic-packs/python/http-client"
# (record tag, pack version, range, first and last reviewed tag)
RANGES = [
    ("urllib3-1-26-0", "0.1.0", ">=1.26.0, <1.26.18",
     ("1.26.0", "ddb8c96bd93f3a00fe9eba142e6739533c2b7164"), ("1.26.17", "c9016bf464751a02b7e46f8b86504f47d4238784")),
    ("urllib3-1-26-18", "0.1.0", ">=1.26.18, <1.27.0",
     ("1.26.18", "9c2c2307dd1d6af504e09aac0326d86ee3597a0b"), ("1.26.20", "6f2ad7ca0cdde53751bab29cbc10bcc965bb4387")),
]
FIXED = "1.26.18"
OBJ = {"kind": "named", "name": "builtins.object"}
NONE = {"kind": "named", "name": "builtins.NoneType"}

REQUEST = "method,url,fields=,headers=,**urlopen_kw"
MANAGER_URLOPEN = "method,url,redirect=,**kw"
POOL_URLOPEN = ("method,url,body=,headers=,retries=,redirect=,assert_same_host=,timeout=,pool_timeout=,"
                "release_conn=,chunked=,body_pos=,**response_kw")
MANAGER_INIT = "num_pools=,headers=,**connection_pool_kw"
PROXY_INIT = ("proxy_url,num_pools=,headers=,proxy_headers=,proxy_ssl_context=,use_forwarding_for_https=,"
              "**connection_pool_kw")
POOL_INIT = ("host,port=,strict=,timeout=,maxsize=,block=,headers=,retries=,_proxy=,_proxy_headers=,"
             "_proxy_config=,**conn_kw")
HTTPS_POOL_INIT = ("host,port=,strict=,timeout=,maxsize=,block=,headers=,retries=,_proxy=,_proxy_headers=,"
                   "key_file=,cert_file=,cert_reqs=,key_password=,ca_certs=,ssl_version=,assert_hostname=,"
                   "assert_fingerprint=,ca_cert_dir=,**conn_kw")
FROM_URL = "url,**kw"

# (type slug, qualified name, alias, path)
TYPES = [
    ("pool-manager", "urllib3.poolmanager.PoolManager", "urllib3.PoolManager", "urllib3/poolmanager.py"),
    ("proxy-manager", "urllib3.poolmanager.ProxyManager", "urllib3.ProxyManager", "urllib3/poolmanager.py"),
    ("http-connection-pool", "urllib3.connectionpool.HTTPConnectionPool", "urllib3.HTTPConnectionPool",
     "urllib3/connectionpool.py"),
    ("https-connection-pool", "urllib3.connectionpool.HTTPSConnectionPool", "urllib3.HTTPSConnectionPool",
     "urllib3/connectionpool.py"),
]
# (owner slug, record slug, name, signature, defining class, path, returns)
METHODS = [
    ("pool-manager", "urllib3-poolmanager-pool-manager.init", "__init__", MANAGER_INIT,
     "urllib3.poolmanager.PoolManager", "urllib3/poolmanager.py", NONE),
    ("pool-manager", "urllib3-poolmanager-pool-manager.request", "request", REQUEST,
     "urllib3.request.RequestMethods", "urllib3/request.py", OBJ),
    ("pool-manager", "urllib3-poolmanager-pool-manager.urlopen", "urlopen", MANAGER_URLOPEN,
     "urllib3.poolmanager.PoolManager", "urllib3/poolmanager.py", OBJ),
    ("proxy-manager", "urllib3-poolmanager-proxy-manager.init", "__init__", PROXY_INIT,
     "urllib3.poolmanager.ProxyManager", "urllib3/poolmanager.py", NONE),
    ("proxy-manager", "urllib3-poolmanager-proxy-manager.request", "request", REQUEST,
     "urllib3.request.RequestMethods", "urllib3/request.py", OBJ),
    ("proxy-manager", "urllib3-poolmanager-proxy-manager.urlopen", "urlopen", MANAGER_URLOPEN,
     "urllib3.poolmanager.ProxyManager", "urllib3/poolmanager.py", OBJ),
    ("http-connection-pool", "urllib3-connectionpool-httpconnection-pool.init", "__init__", POOL_INIT,
     "urllib3.connectionpool.HTTPConnectionPool", "urllib3/connectionpool.py", NONE),
    ("http-connection-pool", "urllib3-connectionpool-httpconnection-pool.request", "request", REQUEST,
     "urllib3.request.RequestMethods", "urllib3/request.py", OBJ),
    ("http-connection-pool", "urllib3-connectionpool-httpconnection-pool.urlopen", "urlopen", POOL_URLOPEN,
     "urllib3.connectionpool.HTTPConnectionPool", "urllib3/connectionpool.py", OBJ),
    ("https-connection-pool", "urllib3-connectionpool-httpsconnection-pool.init", "__init__", HTTPS_POOL_INIT,
     "urllib3.connectionpool.HTTPSConnectionPool", "urllib3/connectionpool.py", NONE),
    ("https-connection-pool", "urllib3-connectionpool-httpsconnection-pool.request", "request", REQUEST,
     "urllib3.request.RequestMethods", "urllib3/request.py", OBJ),
    ("https-connection-pool", "urllib3-connectionpool-httpsconnection-pool.urlopen", "urlopen", POOL_URLOPEN,
     "urllib3.connectionpool.HTTPConnectionPool", "urllib3/connectionpool.py", OBJ),
]
FUNCTIONS = [
    ("urllib3.connection-from-url", "connection_from_url", FROM_URL, "urllib3/connectionpool.py",
     "urllib3.connectionpool.HTTPConnectionPool"),
    ("urllib3.proxy-from-url", "proxy_from_url", FROM_URL, "urllib3/poolmanager.py",
     "urllib3.poolmanager.ProxyManager"),
]


def params(spec):
    out = []
    for item in spec.split(","):
        if item.startswith("**"):
            out.append({"name": item[2:], "type": dict(OBJ), "passing_mode": "named_only", "variadic": True})
        else:
            entry = {"name": item.rstrip("="), "type": dict(OBJ)}
            if item.endswith("="):
                entry["optional"] = True
            out.append(entry)
    return out


def symbol(spec):
    return ", ".join(spec.split(","))


def build(RID, VERSION, RANGE, FIRST, LAST):
    def type_id(slug=None):
        return f"type.python.{RID}" if slug is None else f"type.python.{RID}.{slug}"

    types = [{"id": type_id(), "name": "urllib3", "type_kind": "module", "visibility": "public",
              "aliases": ["urllib3"], "locator": {"kind": "artifact", "path": "urllib3/__init__.py",
                                                  "symbol": "urllib3"}}]
    for slug, name, alias, path in TYPES:
        types.append({"id": type_id(slug), "name": name, "type_kind": "class", "visibility": "public",
                      "locator": {"kind": "artifact", "path": path, "symbol": name}, "aliases": [alias]})
    members = []
    for record, name, sig, path, returns in FUNCTIONS:
        members.append({
            "id": f"member.python.{RID}.{record}", "owner": type_id(), "name": name, "member_kind": "function",
            "visibility": "public", "is_static": True, "callable_family_complete": True,
            "signature": {"parameters": params(sig), "returns": {"kind": "named", "name": returns}},
            "locator": {"kind": "artifact", "path": path, "symbol": f"urllib3.{name}({symbol(sig)})"},
        })
    for owner, record, name, sig, defining, path, returns in METHODS:
        members.append({
            "id": f"member.python.{RID}.{record}", "owner": type_id(owner), "name": name, "member_kind": "method",
            "visibility": "public", "is_static": False, "callable_family_complete": True,
            "signature": {"parameters": params(sig), "returns": dict(returns)},
            "locator": {"kind": "artifact", "path": path, "symbol": f"{defining}.{name}({symbol(sig)})"},
        })
    return {
        "schema_version": 16,
        "pack_id": f"bifrost.python-{RID}-declarations",
        "version": VERSION,
        "producer": {"name": "bifrost-reviewed-python-models", "version": "0.1.0"},
        "language": "python",
        "ecosystem": "python",
        "compatibility": {"toolchains": []},
        "provenance": {
            "source": "urllib3 source (src/urllib3/__init__.py, request.py, poolmanager.py, connectionpool.py)",
            "revision": f"urllib3/urllib3 {FIRST[0]} ({FIRST[1]}) to {LAST[0]} ({LAST[1]}), every 1.26 tag between",
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": f"declarations.python-{RID}",
            "activation": [{"package": {"name": "pkg:pypi/urllib3", "version": RANGE}, "targets": [],
                            "configurations": []}],
            "payload": {"kind": "declaration_facts", "types": types, "members": members, "relations": []},
        }],
    }


def outputs():
    for rng in RANGES:
        yield PACK_DIR / f"bifrost.python-{rng[0]}-declarations.json", json.dumps(build(*rng), indent=2) + "\n"


def source_formals(node):
    args = node.args
    names = [a.arg for a in args.args if a.arg != "self"]
    if args.vararg:
        names.append("*" + args.vararg.arg)
    names += [a.arg for a in args.kwonlyargs]
    if args.kwarg:
        names.append("**" + args.kwarg.arg)
    return names


def declared_formals(spec):
    return [item.rstrip("=") for item in spec.split(",")]


def verify_source(clone):
    def show(tag, path):
        result = subprocess.run(["git", "-C", clone, "show", f"{tag}:src/{path}"], capture_output=True, text=True)
        return result.stdout if result.returncode == 0 else ""

    tags = subprocess.run(["git", "-C", clone, "tag"], check=True, capture_output=True, text=True).stdout.split()
    tags = sorted((t for t in tags if re.fullmatch(r"1\.26\.\d+", t)), key=lambda t: int(t.split(".")[2]))
    bad = []
    for tag in tags:
        trees = {}

        def tree(path):
            if path not in trees:
                trees[path] = ast.parse(show(tag, path))
            return trees[path]

        def find(path, cls, name):
            for node in tree(path).body:
                if cls is None and isinstance(node, ast.FunctionDef) and node.name == name:
                    return node
                if isinstance(node, ast.ClassDef) and node.name == cls:
                    return next((f for f in node.body if isinstance(f, ast.FunctionDef) and f.name == name), None)
            return None

        for _, _, name, sig, defining, path, _ in METHODS:
            node = find(path, defining.rsplit(".", 1)[1], name)
            if node is None or source_formals(node) != declared_formals(sig):
                bad.append(f"{tag}: {defining}.{name} differs")
        for _, name, sig, path, _ in FUNCTIONS:
            node = find(path, None, name)
            if node is None or source_formals(node) != declared_formals(sig):
                bad.append(f"{tag}: urllib3.{name} differs")
        init = show(tag, "urllib3/__init__.py")
        for _, name, alias, _ in TYPES:
            if f" {alias.split('.')[1]}" not in init:
                bad.append(f"{tag}: {alias} not exported")
        urlopen = ast.get_source_segment(show(tag, "urllib3/poolmanager.py"),
                                         find("urllib3/poolmanager.py", "PoolManager", "urlopen"))
        keeps_body = "response.status == 303" in urlopen and 'kw["body"] = None' not in urlopen
        if keeps_body != (int(tag.split(".")[2]) < int(FIXED.split(".")[2])):
            bad.append(f"{tag}: the 303 branch of PoolManager.urlopen {'keeps' if keeps_body else 'drops'} the body")
    for line in bad:
        print(line)
    print(f"{len(tags)} tags checked ({tags[0]} to {tags[-1]}), {len(bad)} mismatches")
    return not bad


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return 0 if verify_source(argv[1]) else 1
    stale = []
    for path, text in outputs():
        if argv[:1] == ["--check"]:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_text(text, encoding="utf-8")
    if stale:
        print("stale; run genpacks.py: " + ", ".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
