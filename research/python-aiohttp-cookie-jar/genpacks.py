"""Generate the aiohttp CookieJar declaration pack (BrokkAi/bifrost-packs#441).

From 3.0.0 up to 3.14.0, aiohttp's `CookieJar.load(file_path)` opened the
given file and handed it to `pickle.load` (`aiohttp/cookiejar.py`). Whoever
can choose or write that file runs code in the process that loads it
(CVE-2026-34993, GHSA-jg22-mg44-37j8). 3.14.0 (fix dcf40f30) loads it through
a restricted unpickler that accepts only cookie types.

The pack declares the `CookieJar` class with its constructor and `load`, and
activates on `pkg:pypi/aiohttp` `>=3.0.0, <3.14.0`, so the rule
`process-input-to-aiohttp-cookie-jar-load` reports only affected releases.
Its record ids carry the range (`member.python.aiohttp-cookie-jar-3-0-0.<...>`).
It declares no module type, so it does not collide with the aiohttp
redirect packs, which declare the `aiohttp` module on 3.12.8 and later.

Across every 3.x tag before 3.14.0, `load` takes `file_path` alone and the
constructor takes only keyword-only formals: `unsafe` and `loop` from 3.0.0,
`quote_cookie` from 3.7.0 and `treat_as_secure_origin` from 3.8.0. The
constructor is declared with all four as optional keyword-only formals. A call
that names one an older release lacks fails at run time anyway.

Usage:
  python3 research/python-aiohttp-cookie-jar/genpacks.py [--check]
  python3 research/python-aiohttp-cookie-jar/genpacks.py --verify-source <aiohttp clone>
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "semantic-packs/python/http-client/bifrost.python-aiohttp-cookie-jar-3-0-0-declarations.json"
PACK_ID = "bifrost.python-aiohttp-cookie-jar-3-0-0-declarations"
VERSION = "0.1.0"
RANGE = ">=3.0.0, <3.14.0"
RID = "aiohttp-cookie-jar-3-0-0"
FIRST = ("3.0.0", "5cf72cf5b2444a8fad1ae7db6ca5b76e2a092e27")
LAST = ("3.13.5", "1c1dfb0bb24f26c98d479c33dad99b7aa3ee74a1")
FIXED = (3, 14, 0)
INIT_KWONLY = ["unsafe", "quote_cookie", "treat_as_secure_origin", "loop"]
OBJECT = {"kind": "named", "name": "builtins.object"}


def param(name, **extra):
    return {"name": name, "type": dict(OBJECT), **extra}


def build():
    owner = f"type.python.{RID}.cookie-jar"
    path = "aiohttp/cookiejar.py"
    init = [param(n, optional=True, passing_mode="named_only") for n in INIT_KWONLY]
    members = [
        {
            "id": f"member.python.{RID}.cookie-jar.init",
            "owner": owner,
            "name": "__init__",
            "member_kind": "method",
            "visibility": "public",
            "is_static": False,
            "callable_family_complete": True,
            "signature": {"parameters": init, "returns": dict(OBJECT)},
            "locator": {"kind": "artifact", "path": path,
                        "symbol": "aiohttp.cookiejar.CookieJar.__init__(*, " + ", ".join(f"{n}=" for n in INIT_KWONLY) + ")"},
        },
        {
            "id": f"member.python.{RID}.cookie-jar.load",
            "owner": owner,
            "name": "load",
            "member_kind": "method",
            "visibility": "public",
            "is_static": False,
            "callable_family_complete": True,
            "signature": {"parameters": [param("file_path")], "returns": dict(OBJECT)},
            "locator": {"kind": "artifact", "path": path, "symbol": "aiohttp.cookiejar.CookieJar.load(file_path)"},
        },
    ]
    return {
        "schema_version": 16,
        "pack_id": PACK_ID,
        "version": VERSION,
        "producer": {"name": "bifrost-reviewed-python-models", "version": "0.1.0"},
        "language": "python",
        "ecosystem": "python",
        "compatibility": {"toolchains": []},
        "provenance": {
            "source": "aiohttp source (aiohttp/__init__.py, aiohttp/cookiejar.py)",
            "revision": f"aio-libs/aiohttp v{FIRST[0]} ({FIRST[1]}) to v{LAST[0]} ({LAST[1]}), every 3.x tag between",
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": f"declarations.python-{RID}",
            "activation": [{"package": {"name": "pkg:pypi/aiohttp", "version": RANGE}, "targets": [], "configurations": []}],
            "payload": {
                "kind": "declaration_facts",
                "types": [{
                    "id": owner,
                    "name": "aiohttp.cookiejar.CookieJar",
                    "type_kind": "class",
                    "visibility": "public",
                    "locator": {"kind": "artifact", "path": path, "symbol": "aiohttp.cookiejar.CookieJar"},
                    "aliases": ["aiohttp.CookieJar"],
                }],
                "members": members,
                "relations": [],
            },
        }],
    }


def render():
    return json.dumps(build(), indent=2) + "\n"


def tag_key(tag):
    return tuple(int(x) for x in tag[1:].split("."))


def verify_source(clone):
    def git(*args):
        return subprocess.run(["git", "-C", clone, *args], check=True, capture_output=True, text=True).stdout

    tags = sorted((t for t in git("tag").split() if re.fullmatch(r"v3\.\d+\.\d+", t)), key=tag_key)
    bad, checked = [], 0
    for tag in tags:
        src = git("show", f"{tag}:aiohttp/cookiejar.py")
        exported = "CookieJar" in git("show", f"{tag}:aiohttp/__init__.py") or "from .cookiejar import" in git("show", f"{tag}:aiohttp/__init__.py")
        cls = next((c for c in ast.parse(src).body if isinstance(c, ast.ClassDef) and c.name == "CookieJar"), None)
        funcs = {f.name: f for f in (cls.body if cls else []) if isinstance(f, ast.FunctionDef)}
        load, init = funcs.get("load"), funcs.get("__init__")
        pickles = load is not None and "pickle.load(" in ast.get_source_segment(src, load)
        affected = tag_key(tag) < FIXED
        if pickles != affected:
            bad.append(f"{tag}: load uses pickle.load={pickles}, expected {affected}")
        if not affected:
            continue
        checked += 1
        if not exported:
            bad.append(f"{tag}: aiohttp does not export CookieJar")
        if [a.arg for a in load.args.args] != ["self", "file_path"] or load.args.kwonlyargs or load.args.vararg or load.args.kwarg:
            bad.append(f"{tag}: load signature differs")
        if [a.arg for a in init.args.args] != ["self"] or init.args.vararg or init.args.kwarg \
                or not set(a.arg for a in init.args.kwonlyargs) <= set(INIT_KWONLY):
            bad.append(f"{tag}: __init__ signature differs")
    for line in bad:
        print(line)
    print(f"{checked} affected tags checked ({tags[0]} to the last before 3.14.0), {len(bad)} mismatches")
    return not bad


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return 0 if verify_source(argv[1]) else 1
    text = render()
    if argv[:1] == ["--check"]:
        if PACK.read_text(encoding="utf-8") != text:
            print(f"{PACK.relative_to(ROOT)} is stale; run genpacks.py")
            return 1
        return 0
    PACK.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
