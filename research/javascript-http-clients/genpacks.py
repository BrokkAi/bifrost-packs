"""Generate the axios and undici declaration packs (BrokkAi/bifrost-packs#478).

The packs declare the request functions whose first argument is the URL that
the client contacts:

- `bifrost.npm-axios-0-19-0-javascript-declarations`: axios `>=0.19.0, <0.27.0`.
  `request(url[, config])` (a string first argument becomes `config.url`),
  `get`, `delete`, `head` and `options` take `(url[, config])`; `post`, `put`
  and `patch` take `(url[, data[, config]])`.
- `bifrost.npm-axios-javascript-declarations`: axios `>=0.27.0, <2.0.0`. The
  same methods plus `postForm`, `putForm` and `patchForm`, which 0.27.0 added
  with the `(url[, data[, config]])` shape.
- `bifrost.npm-undici-javascript-declarations`: undici `>=5.0.0, <9.0.0`.
  `request(url[, opts[, callback]])`, `stream(url[, opts], factory[, callback])`,
  `pipeline(url[, opts], handler)` and `fetch(input[, init])`. The dispatcher
  moves a function-valued second argument into the handler slot, so
  `stream(url, factory)` and `pipeline(url, handler)` are valid two-argument
  forms.

axios defines its methods on `Axios.prototype`, and its default export is an
instance with those methods bound to it, so the members belong to the module
(`axios.get(url)`, and `const { get } = require("axios")` too). axios is split
at 0.27.0 because the `*Form` methods start there; the record ids carry the
range, as in the lodash and Handlebars packs. Each function is declared twice,
as a module method and with `is_static: true`, for destructured and named-import
calls; on Bifrost 0.16.0 and 0.17.0 one member binds only one of those forms
(bifrost-dev#11864). A call binds to the member with its argument count, so
each optional trailing parameter has its own member.

Not declared: `axios(url)` and `axios(config)` (a callable module export) and
`axios.create()` instances, which bind to no model on Bifrost 0.16.0 and 0.17.0
(bifrost-dev#14203); axios `query`, which only recent 1.x releases have; and
undici `Client`, `Pool` and `Agent` (constructors, same issue).

`--verify-source` reads `lib/core/Axios.js` and undici's `index.js` at every
release tag in those ranges through the GitHub API (`gh api`), so it needs a
`gh` login and network access but writes nothing.

Usage:
  python3 research/javascript-http-clients/genpacks.py [--check]
  python3 research/javascript-http-clients/genpacks.py --verify-source
"""

import base64
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANGUAGE = "javascript"
NO_DATA = ("get", "delete", "head", "options")
WITH_DATA = ("post", "put", "patch")
FORMS = ("postForm", "putForm", "patchForm")


def _forms(name, params, minimum=1):
    """Member forms for every argument count from `minimum` to all `params`."""
    slug = re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()
    return tuple((f"{slug}-{n}", name, params[:n]) for n in range(minimum, len(params) + 1))


def _axios_members(methods):
    members = _forms("request", ("url", "config"))
    for name in methods:
        params = ("url", "config") if name in NO_DATA else ("url", "data", "config")
        members += _forms(name, params)
    return members


PACKAGES = {
    "axios-0-19-0": {
        "package": "axios",
        "range": ">=0.19.0, <0.27.0",
        "module_path": "axios/lib/core/Axios.js",
        "revision": "axios/axios v0.19.0 to v0.26.1 (lib/core/Axios.js)",
        "static": True,
        "members": _axios_members(NO_DATA + WITH_DATA),
    },
    "axios": {
        "package": "axios",
        "range": ">=0.27.0, <2.0.0",
        "module_path": "axios/lib/core/Axios.js",
        "revision": "axios/axios v0.27.0 to v1.22.0 (lib/core/Axios.js)",
        "static": True,
        "members": _axios_members(NO_DATA + WITH_DATA + FORMS),
    },
    "undici": {
        "package": "undici",
        "range": ">=5.0.0, <9.0.0",
        "module_path": "undici/index.js",
        "revision": "nodejs/undici v5.0.0 to v8.14.1 (index.js)",
        "static": True,
        "members": (
            _forms("request", ("url", "opts", "callback"))
            + (("stream-2", "stream", ("url", "factory")),)
            + _forms("stream", ("url", "opts", "factory", "callback"), minimum=3)
            + (("pipeline-2", "pipeline", ("url", "handler")),)
            + _forms("pipeline", ("url", "opts", "handler"), minimum=3)
            + _forms("fetch", ("input", "init"))
        ),
    },
}


def pack_id(key):
    return f"bifrost.npm-{key}-{LANGUAGE}-declarations"


def member_ids(key):
    """The member ids of one pack, in declaration order."""
    return [m["id"] for m in build(key, PACKAGES[key])["shards"][0]["payload"]["members"]]


def build(key, spec):
    package = spec["package"]
    owner = f"type.npm.{key}.{LANGUAGE}"
    variants = (False, True) if spec["static"] else (False,)
    members = []
    for (slug, name, params), static in ((m, s) for m in spec["members"] for s in variants):
        member = {
            "id": f"member.npm.{key}.{LANGUAGE}.{slug}{'-static' if static else ''}",
            "owner": owner,
            "name": name,
            "member_kind": "method",
            "visibility": "public",
            "callable_family_complete": True,
            "signature": {
                "parameters": [{"name": p, "type": {"kind": "named", "name": "any"}} for p in params],
                "returns": {"kind": "named", "name": "any"},
            },
            "locator": {"kind": "artifact", "path": spec["module_path"],
                        "symbol": f"{package}.{name}({', '.join(params)})"},
        }
        if static:
            member["is_static"] = True
        members.append(member)
    return {
        "schema_version": 16,
        "pack_id": pack_id(key),
        "version": "0.1.0",
        "producer": {"name": "bifrost-reviewed-npm-models", "version": "0.1.0"},
        "language": LANGUAGE,
        "ecosystem": "npm",
        "compatibility": {"toolchains": []},
        "provenance": {"source": f"{package} source", "revision": spec["revision"]},
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": f"declarations.{package}",
            "activation": [{"package": {"name": package, "version": spec["range"]},
                            "targets": [], "configurations": []}],
            "payload": {
                "kind": "declaration_facts",
                "types": [{
                    "id": owner, "name": package, "type_kind": "module", "visibility": "public",
                    "locator": {"kind": "artifact", "path": spec["module_path"], "symbol": package},
                }],
                "members": members,
            },
        }],
    }


def outputs():
    for key, spec in PACKAGES.items():
        path = ROOT / "semantic-packs/npm" / spec["package"] / LANGUAGE / f"{pack_id(key)}.json"
        yield path, json.dumps(build(key, spec), indent=2) + "\n"


def _version(tag):
    return tuple(int(n) for n in tag.lstrip("v").split("."))


def _tags(repo, low, high):
    names = subprocess.run(["gh", "api", "--paginate", f"repos/{repo}/tags", "-q", ".[].name"],
                           capture_output=True, text=True, check=True).stdout.split()
    tags = [t for t in names if re.fullmatch(r"v\d+\.\d+\.\d+", t) and low <= _version(t) < high]
    return sorted(tags, key=_version)


def _show(repo, tag, path):
    result = subprocess.run(["gh", "api", f"repos/{repo}/contents/{path}?ref={tag}", "-q", ".content"],
                            capture_output=True, text=True)
    return base64.b64decode(result.stdout).decode() if result.returncode == 0 else ""


AXIOS_DEFINITIONS = (
    r"typeof (config|configOrUrl) === 'string'",
    r"forEach\(\['delete', 'get', 'head', 'options'\]",
    r"Axios\.prototype\[method\] = (async )?function ?\(url, config\)",
    r"forEach\(\['post', 'put', 'patch'(, 'query')?\]",
    r"function( httpMethod)? ?\(url, data, config\)",
)
AXIOS_FORMS = r"Axios\.prototype\[method \+ 'Form'\] = generateHTTPMethod\(true\)"
UNDICI_DEFINITIONS = (
    r"module\.exports\.request = makeDispatcher\(api\.request\)",
    r"module\.exports\.stream = makeDispatcher\(api\.stream\)",
    r"module\.exports\.pipeline = makeDispatcher\(api\.pipeline\)",
    r"module\.exports\.fetch = (async )?function fetch \((resource|init)",
    r"return \(url, opts, handler\) =>",
    r"if \(typeof opts === 'function'\) \{\s*handler = opts",
)


def verify_source():
    bad = []
    checked = 0
    for tag in _tags("axios/axios", (0, 19, 0), (2, 0, 0)):
        source = _show("axios/axios", tag, "lib/core/Axios.js")
        patterns = AXIOS_DEFINITIONS + ((AXIOS_FORMS,) if _version(tag) >= (0, 27, 0) else ())
        bad += [f"axios {tag}: {p}" for p in patterns if not re.search(p, source)]
        checked += 1
    for tag in _tags("nodejs/undici", (5, 0, 0), (9, 0, 0)):
        source = _show("nodejs/undici", tag, "index.js")
        bad += [f"undici {tag}: {p}" for p in UNDICI_DEFINITIONS if not re.search(p, source)]
        checked += 1
    for line in bad:
        print("mismatch:", line)
    print(f"checked {checked} tags; {len(bad)} mismatches")
    return 1 if bad else 0


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return verify_source()
    check = argv[:1] == ["--check"]
    stale = []
    for path, text in outputs():
        if check:
            if not path.exists() or path.read_text() != text:
                stale.append(path.relative_to(ROOT))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    for path in stale:
        print("stale:", path)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
