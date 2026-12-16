"""Generate the aiohttp static-route declaration pack (BrokkAi/bifrost-packs#440).

Before 3.9.2, aiohttp's static resource checked that a requested file stayed
under its directory only when `follow_symlinks` was off. With
`follow_symlinks=True`, `../` segments in the request path left the directory,
so any file the server could read was served (CVE-2024-23334,
GHSA-5h86-8mv2-jq9f, fix 1c335944). 3.9.2 normalises and checks containment
first, whatever `follow_symlinks` says.

The pack activates on `pkg:pypi/aiohttp` `>=3.0.0, <3.9.2` and declares:

- the `aiohttp.web` module and its `static(prefix, path, **kwargs)` route
  definition (from 3.1.0; it passes its keywords to `add_static`);
- `aiohttp.web_app.Application` with its constructor and `router`;
- `aiohttp.web_urldispatcher.UrlDispatcher.add_static(prefix, path, *, ...)`.

`Application.router` is a read-only property that returns the application's
`UrlDispatcher`. Declared properties carry no type on 0.16.0 and 0.17.0, so it
is declared as an instance field of that type, which is what a caller observes.
Record ids carry the range (`member.python.aiohttp-web-3-0-0.<...>`).

`add_static` takes the same keyword-only formals at every tag from 3.0.0 to
3.9.1: name, expect_handler, chunk_size, show_index, follow_symlinks and
append_version. `Application.__init__` takes only keyword-only formals, whose
set changed over 3.x, so the constructor is declared with `**kwargs`.

Usage:
  python3 research/python-aiohttp-static/genpacks.py [--check]
  python3 research/python-aiohttp-static/genpacks.py --verify-source <aiohttp clone>
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "semantic-packs/python/web-server/bifrost.python-aiohttp-web-3-0-0-declarations.json"
PACK_ID = "bifrost.python-aiohttp-web-3-0-0-declarations"
VERSION = "0.1.0"
RANGE = ">=3.0.0, <3.9.2"
RID = "aiohttp-web-3-0-0"
FIRST = ("3.0.0", "5cf72cf5b2444a8fad1ae7db6ca5b76e2a092e27")
LAST = ("3.9.1", "6333c026422c6b0fe57ff63cde4104e2d00f47f4")
FIXED = (3, 9, 2)
ADD_STATIC_KWONLY = ["name", "expect_handler", "chunk_size", "show_index", "follow_symlinks", "append_version"]
OBJECT = {"kind": "named", "name": "builtins.object"}


def param(name, **extra):
    return {"name": name, "type": dict(OBJECT), **extra}


def method(rid, owner, name, params, path, symbol, kind="method", static=False):
    return {
        "id": f"member.python.{RID}.{rid}",
        "owner": owner,
        "name": name,
        "member_kind": kind,
        "visibility": "public",
        "is_static": static,
        "callable_family_complete": True,
        "signature": {"parameters": params, "returns": dict(OBJECT)},
        "locator": {"kind": "artifact", "path": path, "symbol": symbol},
    }


def build():
    web = f"type.python.{RID}.web"
    app = f"type.python.{RID}.application"
    router = f"type.python.{RID}.url-dispatcher"
    types = [
        {"id": web, "name": "aiohttp.web", "type_kind": "module", "visibility": "public", "aliases": ["aiohttp.web"],
         "locator": {"kind": "artifact", "path": "aiohttp/web.py", "symbol": "aiohttp.web"}},
        {"id": app, "name": "aiohttp.web_app.Application", "type_kind": "class", "visibility": "public",
         "aliases": ["aiohttp.web.Application"],
         "locator": {"kind": "artifact", "path": "aiohttp/web_app.py", "symbol": "aiohttp.web_app.Application"}},
        {"id": router, "name": "aiohttp.web_urldispatcher.UrlDispatcher", "type_kind": "class", "visibility": "public",
         "aliases": ["aiohttp.web.UrlDispatcher"],
         "locator": {"kind": "artifact", "path": "aiohttp/web_urldispatcher.py",
                     "symbol": "aiohttp.web_urldispatcher.UrlDispatcher"}},
    ]
    kwargs = param("kwargs", passing_mode="named_only", variadic=True)
    members = [
        method("web.static", web, "static", [param("prefix"), param("path"), kwargs], "aiohttp/web_routedef.py",
               "aiohttp.web_routedef.static(prefix, path, **kwargs)", kind="function", static=True),
        method("application.init", app, "__init__", [kwargs], "aiohttp/web_app.py",
               "aiohttp.web_app.Application.__init__(**kwargs)"),
        {
            "id": f"member.python.{RID}.application.router",
            "owner": app,
            "name": "router",
            "member_kind": "field",
            "visibility": "public",
            "is_static": False,
            "value_type": {"kind": "named", "name": "aiohttp.web_urldispatcher.UrlDispatcher"},
            "locator": {"kind": "artifact", "path": "aiohttp/web_app.py", "symbol": "aiohttp.web_app.Application.router"},
        },
        method("url-dispatcher.add-static", router, "add_static",
               [param("prefix"), param("path")]
               + [param(k, optional=True, passing_mode="named_only") for k in ADD_STATIC_KWONLY],
               "aiohttp/web_urldispatcher.py",
               "aiohttp.web_urldispatcher.UrlDispatcher.add_static(prefix, path, *, "
               + ", ".join(f"{k}=" for k in ADD_STATIC_KWONLY) + ")"),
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
            "source": "aiohttp source (aiohttp/web.py, web_app.py, web_routedef.py, web_urldispatcher.py)",
            "revision": f"aio-libs/aiohttp v{FIRST[0]} ({FIRST[1]}) to v{LAST[0]} ({LAST[1]}), every 3.x tag between",
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": f"declarations.python-{RID}",
            "activation": [{"package": {"name": "pkg:pypi/aiohttp", "version": RANGE}, "targets": [], "configurations": []}],
            "payload": {"kind": "declaration_facts", "types": types, "members": members, "relations": []},
        }],
    }


def render():
    return json.dumps(build(), indent=2) + "\n"


def tag_key(tag):
    return tuple(int(x) for x in tag[1:].split("."))


def find(tree, cls, name):
    nodes = tree.body
    if cls:
        found = next((n for n in nodes if isinstance(n, ast.ClassDef) and n.name == cls), None)
        nodes = found.body if found else []
    return next((n for n in nodes if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name), None)


def verify_source(clone):
    def show(tag, path):
        result = subprocess.run(["git", "-C", clone, "show", f"{tag}:{path}"], capture_output=True, text=True)
        return result.stdout if result.returncode == 0 else ""

    tags = subprocess.run(["git", "-C", clone, "tag"], check=True, capture_output=True, text=True).stdout.split()
    tags = sorted((t for t in tags if re.fullmatch(r"v3\.\d+\.\d+", t) and tag_key(t) < FIXED), key=tag_key)
    bad = []
    for tag in tags:
        urls = show(tag, "aiohttp/web_urldispatcher.py")
        add = find(ast.parse(urls), "UrlDispatcher", "add_static")
        if add is None or [a.arg for a in add.args.args] != ["self", "prefix", "path"] \
                or [a.arg for a in add.args.kwonlyargs] != ADD_STATIC_KWONLY or add.args.kwarg or add.args.vararg:
            bad.append(f"{tag}: UrlDispatcher.add_static signature differs")
        # The unfixed containment check runs only when follow_symlinks is off.
        if "if not self._follow_symlinks:" not in urls:
            bad.append(f"{tag}: StaticResource does not gate containment on follow_symlinks")
        app_src = show(tag, "aiohttp/web_app.py")
        app_tree = ast.parse(app_src)
        init, router = find(app_tree, "Application", "__init__"), find(app_tree, "Application", "router")
        if init is None or [a.arg for a in init.args.args] != ["self"] or init.args.vararg:
            bad.append(f"{tag}: Application.__init__ takes positional formals")
        if router is None or not any(isinstance(d, ast.Name) and d.id == "property" for d in router.decorator_list):
            bad.append(f"{tag}: Application.router is not a property")
        routedef = show(tag, "aiohttp/web_routedef.py")
        if routedef:
            static = find(ast.parse(routedef), None, "static")
            if static is None or [a.arg for a in static.args.args] != ["prefix", "path"] or not static.args.kwarg:
                bad.append(f"{tag}: web_routedef.static signature differs")
            if '"static"' not in routedef and "'static'" not in routedef:
                bad.append(f"{tag}: web_routedef does not export static")
    fixed = show("v3.9.2", "aiohttp/web_urldispatcher.py")
    if "if not self._follow_symlinks:" in fixed:
        bad.append("v3.9.2: containment is still gated on follow_symlinks")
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
    PACK.parent.mkdir(parents=True, exist_ok=True)
    PACK.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
