"""Generate the version-range urllib3 declaration packs (BrokkAi/bifrost-packs#423).

The released pack producer refuses an authored model whose shards activate on
different ranges ("authored semantic model shards must repeat the pinned
activation exactly", 0.15.5 and 0.16.0). A rule that tells affected urllib3
releases from fixed ones therefore needs one single-shard pack per range. Each
pack declares the same reviewed surface, so the TLS rule and the redirect rule
bind on every range; the record ids carry the range so the redirect rule can
select the affected ones.

`bifrost.python-urllib3-declarations` keeps its id and its record ids and
covers the fixed releases (2.7.0 up to 2.9.0). The other packs cover 2.0.0 up
to 2.7.0. Signatures were compared at every tag in REVIEWED_TAGS: each member
has the same formals at all of them.

Usage: python3 research/python-urllib3-redirect/genpacks.py [--check]
"""

import copy
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "semantic-packs/python/http-client"
SPEC_DIR = ROOT / "semantic-packs/python"
BASE_ID = "bifrost.python-urllib3-declarations"
# The released 0.1.0 model (#493) and spec (#497). Its records keep their ids and content.
RELEASED_COMMIT = "03088bb6a8e0519b55bceab2d35be1ef0445da66"
RELEASED_SPEC_COMMIT = "4498e78e853e2c3e7068b181417010d63f4d0cde"
# Commit whose tree holds the generated artifacts; specs pin their URL to it.
URL_COMMIT = "645a4f31a814026162ac66019caa6b45047c25de"
# Packs whose artifact changed later pin a later commit (#749 split 2-0-6).
URL_COMMITS = {"2-0-6": "59c392e2ceeea6cb798768024aee42a784336e1d", "2-0-7": "59c392e2ceeea6cb798768024aee42a784336e1d",
               "2-2-2": "edfa2cdfae37fbf421e78de8de904f2a773e8a6f", "2-5-0": "edfa2cdfae37fbf421e78de8de904f2a773e8a6f"}

REVIEWED_TAGS = {
    "2.0.0": "6446fef0cf432ca035169602a1447a0d8ef53e80",
    "2.0.5": "d9f85a749488188c286cd50606d159874db94d5f",
    "2.0.6": "262e3e332209ee93ff70e2b13502c8f20c105ac8",
    "2.0.7": "56f01e088dc006c03d4ee6ea9da4ab810f1ed700",
    "2.2.1": "54d6edf2a671510a5c029d3b76ffe71a5b07147a",
    "2.2.2": "27e2a5c5a7ab6a517252cc8dcef3ffa6ffb8f61a",
    "2.4.0": "a5ff7ac3bbb8659e2ec3ed41dd43889f06a7d7bc",
    "2.5.0": "aaab4eccc10c965897540b21e15f11859d0b62e7",
    "2.6.3": "0248277dd7ac0239204889ca991353ad3e3a1ddc",
    "2.7.0": "9a950b92d999f906b6020bb2d1076ee56cddd5d2",
    "2.8.0": "b1d30ab61fe0db8f11092805e8c5ac43e091064a",
}

# (tag used in pack and record ids, pack version, range, first and last reviewed tag)
# 2.0.6 has its own pack since 0.2.0: 2.0.7 stopped sending the request body to
# the target of a 303 redirect (CVE-2023-45803, #749), so the rule for that
# needs 2.0.6 apart from 2.0.7 to 2.2.1. 2.2.2 to 2.4.x and 2.5.0 to 2.6.x are
# split since 2-2-2 0.2.0: 2.5.0 made the PoolManager constructor's `retries`
# govern redirects (CVE-2025-50181, #445).
RANGES = [
    ("2-0-0", "0.1.0", ">=2.0.0, <2.0.6", "2.0.0", "2.0.5"),
    ("2-0-6", "0.2.0", ">=2.0.6, <2.0.7", "2.0.6", "2.0.6"),
    ("2-0-7", "0.1.0", ">=2.0.7, <2.2.2", "2.0.7", "2.2.1"),
    ("2-2-2", "0.2.0", ">=2.2.2, <2.5.0", "2.2.2", "2.4.0"),
    ("2-5-0", "0.1.0", ">=2.5.0, <2.7.0", "2.5.0", "2.6.3"),
    (None, "0.2.0", ">=2.7.0, <2.9.0", "2.7.0", "2.8.0"),
]

OBJ = {"kind": "named", "name": "builtins.object"}
NONE = {"kind": "named", "name": "builtins.NoneType"}


def param(name, *, optional=False, named_only=False, variadic=False):
    entry = {"name": name, "type": dict(OBJ)}
    if optional:
        entry["optional"] = True
    if named_only:
        entry["passing_mode"] = "named_only"
    if variadic:
        entry["variadic"] = True
    return entry


def params(spec):
    """Formals from a compact signature such as 'method,url,body=,*,json=,**kw'."""
    out, kw_only = [], False
    for item in spec.split(","):
        if item == "*":
            kw_only = True
        elif item.startswith("**"):
            out.append(param(item[2:], named_only=True, variadic=True))
        else:
            name = item.rstrip("=")
            out.append(param(name, optional=item.endswith("="), named_only=kw_only))
    return out


def method(type_id, record, name, path, symbol_owner, sig, returns, symbol_sig):
    return {
        "id": f"member.python.urllib3.{record}",
        "owner": type_id,
        "name": name,
        "member_kind": "method",
        "visibility": "public",
        "is_static": False,
        "callable_family_complete": True,
        "signature": {"parameters": params(sig), "returns": dict(returns)},
        "locator": {"kind": "artifact", "path": path, "symbol": f"{symbol_owner}.{name}({symbol_sig})"},
    }


REQUEST_SIG = "method,url,body=,fields=,headers=,json=,**urlopen_kw"
REQUEST_SYMBOL = "method, url, body=, fields=, headers=, json=, **urlopen_kw"
MANAGER_URLOPEN_SIG = "method,url,redirect=,**kw"
MANAGER_URLOPEN_SYMBOL = "method, url, redirect=, **kw"
POOL_URLOPEN_SIG = ("method,url,body=,headers=,retries=,redirect=,assert_same_host=,timeout=,"
                    "pool_timeout=,release_conn=,chunked=,body_pos=,preload_content=,decode_content=,"
                    "**response_kw")
POOL_INIT_SIG = "host,port=,timeout=,maxsize=,block=,headers=,retries=,_proxy=,_proxy_headers=,_proxy_config=,**conn_kw"


def symbolize(sig):
    return ", ".join(sig.split(","))


POOL_TYPE = {
    "id": "type.python.urllib3.http-connection-pool",
    "name": "urllib3.connectionpool.HTTPConnectionPool",
    "type_kind": "class",
    "visibility": "public",
    "locator": {"kind": "artifact", "path": "urllib3/connectionpool.py",
                "symbol": "urllib3.connectionpool.HTTPConnectionPool"},
    "aliases": ["urllib3.HTTPConnectionPool"],
}


def added_members():
    """Members #423 adds to the reviewed surface, in record-id order."""
    pm, px = "type.python.urllib3.pool-manager", "type.python.urllib3.proxy-manager"
    hp, hsp = "type.python.urllib3.http-connection-pool", "type.python.urllib3.https-connection-pool"
    rm_path, pm_path, cp_path = "urllib3/_request_methods.py", "urllib3/poolmanager.py", "urllib3/connectionpool.py"
    rm_owner = "urllib3._request_methods.RequestMethods"
    members = [{
        "id": "member.python.urllib3.urllib3.request",
        "owner": "type.python.urllib3",
        "name": "request",
        "member_kind": "function",
        "visibility": "public",
        "is_static": True,
        "callable_family_complete": True,
        "signature": {
            "parameters": params("method,url,*,body=,fields=,headers=,preload_content=,decode_content=,"
                                 "redirect=,retries=,timeout=,json="),
            "returns": dict(OBJ),
        },
        "locator": {"kind": "artifact", "path": "urllib3/__init__.py",
                    "symbol": "urllib3.request(method, url, *, body=, fields=, headers=, preload_content=, "
                              "decode_content=, redirect=, retries=, timeout=, json=)"},
    }]
    # RequestMethods.request is inherited; each concrete owner states it.
    for type_id, slug in ((pm, "urllib3-poolmanager-pool-manager"), (px, "urllib3-poolmanager-proxy-manager"),
                          (hp, "urllib3-connectionpool-httpconnection-pool"),
                          (hsp, "urllib3-connectionpool-httpsconnection-pool")):
        members.append(method(type_id, f"{slug}.request", "request", rm_path, rm_owner,
                              REQUEST_SIG, OBJ, REQUEST_SYMBOL))
    for type_id, slug, owner in ((pm, "urllib3-poolmanager-pool-manager", "urllib3.poolmanager.PoolManager"),
                                 (px, "urllib3-poolmanager-proxy-manager", "urllib3.poolmanager.ProxyManager")):
        members.append(method(type_id, f"{slug}.urlopen", "urlopen", pm_path, owner,
                              MANAGER_URLOPEN_SIG, OBJ, MANAGER_URLOPEN_SYMBOL))
    members.append(method(hp, "urllib3-connectionpool-httpconnection-pool.init", "__init__", cp_path,
                          "urllib3.connectionpool.HTTPConnectionPool", POOL_INIT_SIG, NONE,
                          symbolize(POOL_INIT_SIG)))
    # HTTPSConnectionPool inherits HTTPConnectionPool.urlopen.
    for type_id, slug in ((hp, "urllib3-connectionpool-httpconnection-pool"),
                          (hsp, "urllib3-connectionpool-httpsconnection-pool")):
        members.append(method(type_id, f"{slug}.urlopen", "urlopen", cp_path,
                              "urllib3.connectionpool.HTTPConnectionPool", POOL_URLOPEN_SIG, OBJ,
                              symbolize(POOL_URLOPEN_SIG)))
    return members


def base_payload(released):
    """The 0.1.0 surface plus the #423 members. Existing records keep their ids and content."""
    payload = copy.deepcopy(released["shards"][0]["payload"])
    types = [t for t in payload["types"] if t["id"] != POOL_TYPE["id"]]
    https_at = next(i for i, t in enumerate(types) if t["id"] == "type.python.urllib3.https-connection-pool")
    types.insert(https_at, copy.deepcopy(POOL_TYPE))
    payload["types"] = types
    known = {m["id"] for m in payload["members"]}
    payload["members"] += [m for m in added_members() if m["id"] not in known]
    return payload


def retag(value, tag):
    """Move every record id into the range namespace, e.g. member.python.urllib3-2-0-0.<...>."""
    text = json.dumps(value)
    for prefix in ("member.python.urllib3", "type.python.urllib3"):
        text = text.replace(f'"{prefix}.', f'"{prefix}-{tag}.').replace(f'"{prefix}"', f'"{prefix}-{tag}"')
    return json.loads(text)


def provenance(first, last):
    tags = [t for t in REVIEWED_TAGS if _vkey(first) <= _vkey(t) <= _vkey(last)]
    revision = ", ".join(f"{t} ({REVIEWED_TAGS[t]})" for t in tags)
    return {
        "source": "urllib3 source (src/urllib3/__init__.py, _request_methods.py, poolmanager.py, connectionpool.py)",
        "revision": f"urllib3/urllib3 {revision}",
    }


def _vkey(tag):
    return tuple(int(p) for p in tag.split("."))


def pack_id(tag):
    return BASE_ID if tag is None else f"bifrost.python-urllib3-{tag}-declarations"


def activation(rng):
    return [{"package": {"name": "pkg:pypi/urllib3", "version": rng}, "targets": [], "configurations": []}]


def build_pack(released, tag, version, rng, first, last):
    pack = {k: copy.deepcopy(v) for k, v in released.items() if k != "shards"}
    pack["pack_id"] = pack_id(tag)
    pack["version"] = version
    pack["provenance"] = provenance(first, last)
    shard_id = "declarations.python-urllib3" if tag is None else f"declarations.python-urllib3-{tag}"
    payload = base_payload(released)
    if tag is not None:
        payload = retag(payload, tag)
    pack["shards"] = [{"id": shard_id, "activation": activation(rng), "payload": payload}]
    return pack


def build_spec(released_spec, tag, version, rng, first, last, artifact_bytes):
    spec = copy.deepcopy(released_spec)
    spec["pack_id"] = pack_id(tag)
    spec["pack_version"] = version
    name = f"{pack_id(tag)}.json"
    spec["artifact"]["file_name"] = name
    spec["artifact"]["sha256"] = hashlib.sha256(artifact_bytes).hexdigest()
    commit = URL_COMMITS.get(tag, URL_COMMIT)
    spec["artifact"]["url"] = None if commit is None else (
        f"https://github.com/BrokkAi/bifrost-packs/blob/{commit}/semantic-packs/python/http-client/{name}")
    spec["activation"] = activation(rng)
    spec["measurement_activation"] = {"package": {"name": "pkg:pypi/urllib3", "version": f"={first}"},
                                      "targets": [], "configurations": []}
    spec["provenance"] = provenance(first, last)
    spec["measurement_queries"] = [
        {"kind": "type", "name": "urllib3.poolmanager.PoolManager"},
        {"kind": "member", "owner": "urllib3.poolmanager.PoolManager", "name": "request"},
    ]
    return spec


def _git_show(path, commit=RELEASED_COMMIT):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], text=True)


def render(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def main(check):
    released = json.loads(_git_show(f"semantic-packs/python/http-client/{BASE_ID}.json"))
    released_spec = json.loads(_git_show("semantic-packs/python/python-urllib3-declarations.spec.json",
                                         RELEASED_SPEC_COMMIT))
    stale = []
    for tag, version, rng, first, last in RANGES:
        artifact = render(build_pack(released, tag, version, rng, first, last))
        spec = build_spec(released_spec, tag, version, rng, first, last, artifact)
        stem = "python-urllib3-declarations" if tag is None else f"python-urllib3-{tag}-declarations"
        for path, data in ((PACK_DIR / spec["artifact"]["file_name"], artifact),
                           (SPEC_DIR / f"{stem}.spec.json", render(spec))):
            if check:
                if not path.exists() or path.read_bytes() != data:
                    stale.append(str(path.relative_to(ROOT)))
            else:
                path.write_bytes(data)
    if stale:
        sys.exit("stale generated files: " + ", ".join(stale))


if __name__ == "__main__":
    main("--check" in sys.argv[1:])
