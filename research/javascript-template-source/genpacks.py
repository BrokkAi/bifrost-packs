"""Generate the handlebars and ejs declaration packs (BrokkAi/bifrost-packs#470).

ejs runs a template's `<% %>` blocks as JavaScript by design, so its
template text is code on every release and its pack has no version split.
Handlebars compiles a template inside a sandbox that is meant to hold. Every
release before 4.7.10 has a published escape that runs code from the template
text (CVE-2021-23369 before 4.7.7, CVE-2026-33937 before 4.7.9, CVE-2026-106445
and CVE-2026-106446 before 4.7.10), and none is known in 4.7.10. So Handlebars
gets two packs, and the rule names only the affected one's members:

- `bifrost.npm-handlebars-3-0-2-javascript-declarations`: handlebars
  `>=3.0.2, <4.7.10` (`compile` and `precompile` are both on the default export
  from 3.0.2). Its ids carry `-3-0-2` (`member.npm.handlebars-3-0-2.javascript.compile-1`).
- `bifrost.npm-handlebars-javascript-declarations`: handlebars `>=4.7.10, <5.0.0`.
  Both declare `compile(input[, options])` and `precompile(input[, options])`.
- `bifrost.npm-ejs-javascript-declarations`: ejs `>=2.5.1, <8.0.0` (`render`
  takes `(template, d, o)` from 2.5.1); `compile(template[, opts])` and
  `render(template[, d[, o]])`.

`--verify-source` checks the signatures at every tag in those ranges.

Each function is declared twice, as a method of the module (`Handlebars.compile`)
and with `is_static: true` (`const { compile } = require("handlebars")`):
on Bifrost 0.16.0 and 0.17.0 one member binds only one of those forms
(bifrost-dev#11864). A call binds to the member with its argument count, so
each optional trailing parameter has its own member.

Usage:
  python3 research/javascript-template-source/genpacks.py [--check]
  python3 research/javascript-template-source/genpacks.py --verify-source <dir with handlebars.js and ejs clones>
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = {
    "handlebars-3-0-2": {
        "package": "handlebars",
        "range": ">=3.0.2, <4.7.10",
        "module_path": "handlebars/lib/index.js",
        "revision": "handlebars-lang/handlebars.js v3.0.2 to v4.7.9 (lib/handlebars.js)",
        "members": (
            ("compile-1", "compile", ("input",)),
            ("compile-2", "compile", ("input", "options")),
            ("precompile-1", "precompile", ("input",)),
            ("precompile-2", "precompile", ("input", "options")),
        ),
    },
    "handlebars": {
        "package": "handlebars",
        "range": ">=4.7.10, <5.0.0",
        "module_path": "handlebars/lib/index.js",
        "revision": "handlebars-lang/handlebars.js v4.7.10 (lib/handlebars.js)",
        # (slug, name, parameters)
        "members": (
            ("compile-1", "compile", ("input",)),
            ("compile-2", "compile", ("input", "options")),
            ("precompile-1", "precompile", ("input",)),
            ("precompile-2", "precompile", ("input", "options")),
        ),
    },
    "ejs": {
        "package": "ejs",
        "range": ">=2.5.1, <8.0.0",
        "module_path": "ejs/lib/ejs.js",
        "revision": "mde/ejs v2.5.1 to v7.0.2 (lib/ejs.js, lib/esm/ejs.js)",
        "members": (
            ("compile-1", "compile", ("template",)),
            ("compile-2", "compile", ("template", "opts")),
            ("render-1", "render", ("template",)),
            ("render-2", "render", ("template", "d")),
            ("render-3", "render", ("template", "d", "o")),
        ),
    },
}
LANGUAGE = "javascript"


def pack_id(key):
    return f"bifrost.npm-{key}-{LANGUAGE}-declarations"


def build(key, spec):
    package = spec["package"]
    owner = f"type.npm.{key}.{LANGUAGE}"
    members = []
    for (slug, name, params), static in ((m, s) for m in spec["members"] for s in (False, True)):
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


def _tags(repo, pattern):
    tags = subprocess.run(["git", "-C", repo, "tag"], capture_output=True, text=True, check=True).stdout.split()
    tags = [t for t in tags if re.fullmatch(pattern, t)]
    return sorted(tags, key=lambda t: tuple(int(n) for n in t.lstrip("v").split(".")))


def _show(repo, tag, path):
    result = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else ""


def verify_source(clones):
    bad = []
    checked = 0
    repo = f"{clones}/handlebars.js"
    for tag in _tags(repo, r"v[34]\.\d+\.\d+"):
        if tag in ("v3.0.0", "v3.0.1"):
            continue
        source = _show(repo, tag, "lib/handlebars.js")
        for definition in ("hb.compile = function(input, options)", "hb.precompile = function(input, options)"):
            if definition not in source:
                bad.append(f"handlebars {tag}: {definition}")
        checked += 1
    repo = f"{clones}/ejs"
    for tag in _tags(repo, r"v[2-7]\.\d+\.\d+"):
        if tuple(int(n) for n in tag.lstrip("v").split(".")) < (2, 5, 1):
            continue
        source = _show(repo, tag, "lib/esm/ejs.js") or _show(repo, tag, "lib/ejs.js")
        for pattern in (r"(exports|ejs)\.compile = function compile\(template, opts\)",
                        r"(exports|ejs)\.render = function \(template, d, o\)"):
            if not re.search(pattern, source):
                bad.append(f"ejs {tag}: {pattern}")
        checked += 1
    for line in bad:
        print("mismatch:", line)
    print(f"checked {checked} tags; {len(bad)} mismatches")
    return 1 if bad else 0


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return verify_source(argv[1])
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
