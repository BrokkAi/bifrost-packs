"""Generate the version-range aiohttp declaration packs (BrokkAi/bifrost-packs#424).

aiohttp forwarded credentials to a redirect's new origin in three ways, each
fixed in a different release:

- before 3.13.4, a Cookie or Proxy-Authorization request header
  (CVE-2026-34518, GHSA-966j-vmvw-g2g9, fix 5351c980);
- before 3.14.0, the per-request `cookies=` argument (CVE-2026-47265,
  GHSA-hg6j-4rv6-33pg, fix f54c4085);
- up to 3.14.0, DigestAuthMiddleware answered a challenge from any origin
  (CVE-2026-54276, GHSA-hpj7-wq8m-9hgp, fix 38d16060, released in 3.14.1).

The released pack producer refuses an authored model whose shards activate on
different ranges, so a rule that tells these releases apart needs one
single-shard pack per range, as the urllib3 packs of #423 do. Each pack
declares the same members; their record ids carry the range
(`member.python.aiohttp-3-12-8.<...>`) so the rule can select the affected
ones. `bifrost.python-aiohttp-declarations` keeps its id and record ids and
covers the fixed releases.

Signatures are copied from the runtime definitions at every tag of a range
(the `else` branch of the `TYPE_CHECKING` split in aiohttp/client.py). Within
a range they don't change; the ranges also end where a declared signature
changed: ClientSession.__init__ and TCPConnector.__init__ at 3.12.5 and 3.13.4,
DigestAuthMiddleware.__init__ at 3.12.8 (`preemptive=`), ClientSession.__init__
and ws_connect at 3.14.0. Releases before 3.12.8 are not claimed.

Usage:
  python3 research/python-aiohttp-redirect/genpacks.py [--check]
  python3 research/python-aiohttp-redirect/genpacks.py --verify-source <aiohttp clone>
"""

import ast
import copy
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "semantic-packs/python/http-client"
SPEC_DIR = ROOT / "semantic-packs/python"
BASE_ID = "bifrost.python-aiohttp-declarations"
# The released 0.1.0 model (#493) and spec (#497). Its records keep their ids and content.
RELEASED_COMMIT = "03088bb6a8e0519b55bceab2d35be1ef0445da66"
RELEASED_SPEC_COMMIT = "4498e78e853e2c3e7068b181417010d63f4d0cde"
# Commit whose tree holds the generated artifacts; specs pin their URL to it.
URL_COMMIT = "5d846c4484119e96d9568fbfda450f7594e1108a"

REVIEWED_TAGS = {
    "3.12.8": "47bc2a4ba49b583b8e0ff5822d9fd0fd665c6399",
    "3.13.3": "41f01ed680b7efc8f97677df45731b80328aad6c",
    "3.13.4": "9f7c7ab6f2924824e4a61a3b5c5c36475f4e25c6",
    "3.13.5": "1c1dfb0bb24f26c98d479c33dad99b7aa3ee74a1",
    "3.14.0": "edb2724f481ba05ef889accc76bbe0089068e8eb",
    "3.14.1": "9c35d03aa5fecd294510196e07f176f1a2e7fa33",
    "3.14.5": "f17c631bddcfd4ec712342db28f1d3381a3fec71",
}

# (tag used in pack and record ids, pack version, range, first and last reviewed tag)
RANGES = [
    ("3-12-8", "0.1.0", ">=3.12.8, <3.13.4", "3.12.8", "3.13.3"),
    ("3-13-4", "0.1.0", ">=3.13.4, <3.14.0", "3.13.4", "3.13.5"),
    ("3-14-0", "0.1.0", ">=3.14.0, <3.14.1", "3.14.0", "3.14.0"),
    (None, "0.2.0", ">=3.14.1, <3.15.0", "3.14.1", "3.14.5"),
]

# Formals that differ between ranges, without `self`; `*` starts the keyword-only formals.
_SESSION_INIT = ("base_url=,*,connector=,loop=,cookies=,headers=,proxy=,proxy_auth=,skip_auto_headers=,"
                 "auth=,json_serialize=,{bytes}request_class=,response_class=,ws_response_class=,version=,"
                 "cookie_jar=,connector_owner=,raise_for_status=,read_timeout=,conn_timeout=,timeout=,"
                 "auto_decompress=,trust_env=,requote_redirect_url=,trace_configs=,read_bufsize=,"
                 "max_line_size=,max_field_size=,{headers}fallback_charset_resolver=,middlewares=,"
                 "ssl_shutdown_timeout=")
_CONNECTOR_INIT = ("*,verify_ssl=,fingerprint=,use_dns_cache=,ttl_dns_cache=,{dns}family=,ssl_context=,ssl=,"
                   "local_addr=,resolver=,keepalive_timeout=,force_close=,limit=,limit_per_host=,"
                   "enable_cleanup_closed=,loop=,timeout_ceil_threshold=,happy_eyeballs_delay=,interleave=,"
                   "socket_factory=,ssl_shutdown_timeout=")
_WS_CONNECT = ("url,*,method=,protocols=,timeout=,receive_timeout=,autoclose=,autoping=,heartbeat=,auth=,"
               "origin=,params=,headers=,proxy=,proxy_auth=,ssl=,verify_ssl=,fingerprint=,ssl_context=,"
               "server_hostname=,proxy_headers=,compress=,max_msg_size={decode}")
DIGEST_INIT = "login,password,preemptive="

RANGE_SIGNATURES = {
    "3-12-8": {
        "aiohttp-client-client-session.init": _SESSION_INIT.format(bytes="", headers=""),
        "aiohttp-connector-tcpconnector.init": _CONNECTOR_INIT.format(dns=""),
        "aiohttp-client-client-session.ws-connect": _WS_CONNECT.format(decode=""),
    },
    "3-13-4": {
        "aiohttp-client-client-session.init": _SESSION_INIT.format(bytes="", headers="max_headers=,"),
        "aiohttp-connector-tcpconnector.init": _CONNECTOR_INIT.format(dns="dns_cache_max_size=,"),
        "aiohttp-client-client-session.ws-connect": _WS_CONNECT.format(decode=""),
    },
}
# 3.14.0 and later match the released 0.1.0 records; main() checks that.
RELEASED_SIGNATURES = {
    "aiohttp-client-client-session.init": _SESSION_INIT.format(bytes="json_serialize_bytes=,",
                                                              headers="max_headers=,"),
    "aiohttp-connector-tcpconnector.init": _CONNECTOR_INIT.format(dns="dns_cache_max_size=,"),
    "aiohttp-client-client-session.ws-connect": _WS_CONNECT.format(decode=",decode_text="),
}

OBJ = {"kind": "named", "name": "builtins.object"}
NONE = {"kind": "named", "name": "builtins.NoneType"}
DIGEST_TYPE = {
    "id": "type.python.aiohttp.digest-auth-middleware",
    "name": "aiohttp.client_middleware_digest_auth.DigestAuthMiddleware",
    "type_kind": "class",
    "visibility": "public",
    "locator": {"kind": "artifact", "path": "aiohttp/client_middleware_digest_auth.py",
                "symbol": "aiohttp.client_middleware_digest_auth.DigestAuthMiddleware"},
    "aliases": ["aiohttp.DigestAuthMiddleware"],
}


def params(spec):
    """Formals from a compact signature such as 'url,*,allow_redirects=,**kwargs'."""
    out, kw_only = [], False
    for item in spec.split(","):
        if item == "*":
            kw_only = True
            continue
        entry = {"name": item.lstrip("*").rstrip("="), "type": dict(OBJ)}
        if item.endswith("="):
            entry["optional"] = True
        if kw_only or item.startswith("**"):
            entry["passing_mode"] = "named_only"
        if item.startswith("**"):
            entry["variadic"] = True
        out.append(entry)
    return out


def symbol(qualified, spec):
    return f"{qualified}({', '.join(spec.split(','))})"


def digest_member():
    return {
        "id": "member.python.aiohttp.aiohttp-client-middleware-digest-auth-digest-auth-middleware.init",
        "owner": DIGEST_TYPE["id"],
        "name": "__init__",
        "member_kind": "method",
        "visibility": "public",
        "is_static": False,
        "callable_family_complete": True,
        "signature": {"parameters": params(DIGEST_INIT), "returns": dict(NONE)},
        "locator": {"kind": "artifact", "path": DIGEST_TYPE["locator"]["path"],
                    "symbol": symbol(f"{DIGEST_TYPE['name']}.__init__", DIGEST_INIT)},
    }


def base_payload(released):
    """The 0.1.0 surface plus DigestAuthMiddleware. Existing records keep their ids and content."""
    payload = copy.deepcopy(released["shards"][0]["payload"])
    payload["types"].append(copy.deepcopy(DIGEST_TYPE))
    payload["members"].append(digest_member())
    return payload


def with_signatures(payload, signatures):
    for member in payload["members"]:
        record = member["id"].removeprefix("member.python.aiohttp.")
        if record in signatures:
            spec = signatures[record]
            member["signature"]["parameters"] = params(spec)
            qualified = member["locator"]["symbol"].split("(", 1)[0]
            member["locator"]["symbol"] = symbol(qualified, spec)
    return payload


def retag(value, tag):
    """Move every record id into the range namespace, e.g. member.python.aiohttp-3-12-8.<...>."""
    text = json.dumps(value)
    for prefix in ("member.python.aiohttp", "type.python.aiohttp"):
        text = text.replace(f'"{prefix}.', f'"{prefix}-{tag}.').replace(f'"{prefix}"', f'"{prefix}-{tag}"')
    return json.loads(text)


def _vkey(tag):
    return tuple(int(p) for p in tag.split("."))


def provenance(first, last):
    tags = [t for t in REVIEWED_TAGS if _vkey(first) <= _vkey(t) <= _vkey(last)]
    revision = ", ".join(f"v{t} ({REVIEWED_TAGS[t]})" for t in tags)
    return {
        "source": "aiohttp source (aiohttp/__init__.py, client.py, connector.py, client_middleware_digest_auth.py)",
        "revision": f"aio-libs/aiohttp {revision}",
    }


def pack_id(tag):
    return BASE_ID if tag is None else f"bifrost.python-aiohttp-{tag}-declarations"


def activation(rng):
    return [{"package": {"name": "pkg:pypi/aiohttp", "version": rng}, "targets": [], "configurations": []}]


def build_pack(released, tag, version, rng, first, last):
    pack = {k: copy.deepcopy(v) for k, v in released.items() if k != "shards"}
    pack["pack_id"] = pack_id(tag)
    pack["version"] = version
    pack["provenance"] = provenance(first, last)
    shard_id = "declarations.python-aiohttp" if tag is None else f"declarations.python-aiohttp-{tag}"
    payload = base_payload(released)
    if tag in RANGE_SIGNATURES:
        payload = with_signatures(payload, RANGE_SIGNATURES[tag])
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
    spec["artifact"]["url"] = None if URL_COMMIT is None else (
        f"https://github.com/BrokkAi/bifrost-packs/blob/{URL_COMMIT}/semantic-packs/python/http-client/{name}")
    spec["activation"] = activation(rng)
    spec["measurement_activation"] = {"package": {"name": "pkg:pypi/aiohttp", "version": f"={first}"},
                                      "targets": [], "configurations": []}
    spec["provenance"] = provenance(first, last)
    return spec


def _git_show(path, commit):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], text=True)


def render(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def check_released(released):
    """The 3.14 signatures above must be exactly the released records'."""
    members = {m["id"].removeprefix("member.python.aiohttp."): m for m in released["shards"][0]["payload"]["members"]}
    for record, spec in RELEASED_SIGNATURES.items():
        if members[record]["signature"]["parameters"] != params(spec):
            sys.exit(f"RELEASED_SIGNATURES[{record!r}] differs from the released record")


def main(check):
    released = json.loads(_git_show(f"semantic-packs/python/http-client/{BASE_ID}.json", RELEASED_COMMIT))
    released_spec = json.loads(_git_show("semantic-packs/python/python-aiohttp-declarations.spec.json",
                                         RELEASED_SPEC_COMMIT))
    check_released(released)
    stale = []
    for tag, version, rng, first, last in RANGES:
        artifact = render(build_pack(released, tag, version, rng, first, last))
        spec = build_spec(released_spec, tag, version, rng, first, last, artifact)
        stem = "python-aiohttp-declarations" if tag is None else f"python-aiohttp-{tag}-declarations"
        for path, data in ((PACK_DIR / spec["artifact"]["file_name"], artifact),
                           (SPEC_DIR / f"{stem}.spec.json", render(spec))):
            if check:
                if not path.exists() or path.read_bytes() != data:
                    stale.append(str(path.relative_to(ROOT)))
            else:
                path.write_bytes(data)
    if stale:
        sys.exit("stale generated files: " + ", ".join(stale))


# --verify-source: compare every declared signature with the aiohttp source at each tag of each range.
SOURCES = {
    "aiohttp.request": ("aiohttp/client.py", None, "request"),
    "aiohttp-client-client-session.init": ("aiohttp/client.py", "ClientSession", "__init__"),
    "aiohttp-client-client-session.request": ("aiohttp/client.py", "ClientSession", "request"),
    "aiohttp-client-client-session.get": ("aiohttp/client.py", "ClientSession", "get"),
    "aiohttp-client-client-session.options": ("aiohttp/client.py", "ClientSession", "options"),
    "aiohttp-client-client-session.head": ("aiohttp/client.py", "ClientSession", "head"),
    "aiohttp-client-client-session.post": ("aiohttp/client.py", "ClientSession", "post"),
    "aiohttp-client-client-session.put": ("aiohttp/client.py", "ClientSession", "put"),
    "aiohttp-client-client-session.patch": ("aiohttp/client.py", "ClientSession", "patch"),
    "aiohttp-client-client-session.delete": ("aiohttp/client.py", "ClientSession", "delete"),
    "aiohttp-client-client-session.ws-connect": ("aiohttp/client.py", "ClientSession", "ws_connect"),
    "aiohttp-connector-tcpconnector.init": ("aiohttp/connector.py", "TCPConnector", "__init__"),
    "aiohttp-client-middleware-digest-auth-digest-auth-middleware.init":
        ("aiohttp/client_middleware_digest_auth.py", "DigestAuthMiddleware", "__init__"),
}


def _source_signature(text, cls, name):
    found = []

    def visit(body, owner):
        for node in body:
            if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test):
                visit(node.orelse, owner)
            elif isinstance(node, ast.ClassDef) and owner is None and node.name == cls:
                visit(node.body, cls)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name and owner == cls:
                found.append(node.args)

    visit(ast.parse(text).body, None)
    args = found[-1]
    positional = args.posonlyargs + args.args
    first_default = len(positional) - len(args.defaults)
    out = [a.arg + ("=" if i >= first_default else "") for i, a in enumerate(positional) if a.arg != "self"]
    if args.vararg:
        out.append("*" + args.vararg.arg)
    elif args.kwonlyargs:
        out.append("*")
    out += [a.arg + "=" for a in args.kwonlyargs]
    if args.kwarg:
        out.append("**" + args.kwarg.arg)
    return ",".join(out)


def verify_source(clone):
    tags = subprocess.check_output(["git", "-C", clone, "tag", "-l", "v3.1*"], text=True).split()
    tags = sorted((t[1:] for t in tags if re.fullmatch(r"v3\.1[234]\.\d+", t)), key=_vkey)
    for tag in REVIEWED_TAGS:
        commit = subprocess.check_output(["git", "-C", clone, "rev-parse", f"v{tag}^{{commit}}"], text=True).strip()
        if commit != REVIEWED_TAGS[tag]:
            sys.exit(f"v{tag} is {commit}, not {REVIEWED_TAGS[tag]}")
    released = json.loads(_git_show(f"semantic-packs/python/http-client/{BASE_ID}.json", RELEASED_COMMIT))
    failures = 0
    for range_tag, _, _, first, last in RANGES:
        pack = build_pack(released, range_tag, "0", ">=0", first, last)
        prefix = "member.python.aiohttp." if range_tag is None else f"member.python.aiohttp-{range_tag}."
        declared = {}
        for member in pack["shards"][0]["payload"]["members"]:
            record = member["id"].removeprefix(prefix)
            if record in SOURCES:
                declared[record] = member["locator"]["symbol"].split("(", 1)[1][:-1].replace(", ", ",")
        in_range = [t for t in tags if _vkey(first) <= _vkey(t) <= _vkey(last)]
        for tag in in_range:
            for record, (path, cls, name) in SOURCES.items():
                text = subprocess.check_output(["git", "-C", clone, "show", f"v{tag}:{path}"], text=True)
                if _source_signature(text, cls, name) != declared[record]:
                    print(f"v{tag} {record}: source {_source_signature(text, cls, name)!r}")
                    failures += 1
        print(f"{pack_id(range_tag)}: {len(in_range)} tags ({', '.join(in_range)}) checked")
    if failures:
        sys.exit(f"{failures} signature(s) differ from the source")


if __name__ == "__main__":
    if "--verify-source" in sys.argv[1:]:
        verify_source(sys.argv[sys.argv.index("--verify-source") + 1])
    else:
        main("--check" in sys.argv[1:])
