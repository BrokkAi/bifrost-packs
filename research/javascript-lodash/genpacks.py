"""Generate the version-range lodash declaration packs (BrokkAi/bifrost-packs#465, #466).

lodash's deep-path setters wrote through `__proto__`, `constructor` and
`prototype` path segments before 4.17.19 (CVE-2020-8203, GHSA-p6mc-m468-83gw,
fix c84fe827). A rule that tells an affected release from a fixed one needs
`lodash` version evidence, so the members are declared twice, in one
single-shard pack per range, as the urllib3 (#423) and aiohttp (#424) packs
are. Record ids carry the range of the affected pack
(`member.npm.lodash-4-6-0.javascript.set`); the fixed pack's ids carry none.

- `bifrost.npm-lodash-4-6-0-<language>-declarations`: `>=4.6.0, <4.17.19`.
- `bifrost.npm-lodash-4-17-19-<language>-declarations`: `>=4.17.19, <4.17.21`.
- `bifrost.npm-lodash-<language>-declarations`: `>=4.17.21, <5.0.0`.

The 4.17.21 split is for `_.template`'s `options.variable`, which lodash
spliced into the compiled function's parameter list until 4.17.21 validated it
(CVE-2021-23337, fix 3469357c). The unprefixed pack keeps its record ids and
covers the newest range, so a rule written before the split still binds there;
until such a rule also names the `-4-17-19` records, the middle range has no
binding and its runs stay incomplete rather than clean.

The advisory puts the fix at 4.17.19; the `baseSet` guard is already in the
4.17.16 tag's source, so 4.17.16 to 4.17.18 count as affected (as the
advisory says) although their source has the guard.

Signatures are those of the runtime definitions in `lodash.js`, which are the
same at every 4.x tag from 4.6.0 (the first with `update` and `updateWith`)
through 4.18.1. Releases before 4.6.0 are not claimed. Each pack declares the
`lodash` module (the default export of `require("lodash")` and
`import _ from "lodash"`) and these members, each twice: once as a method of
the module, which `_.name(...)` binds to, and once with `is_static: true`
(id suffix `-static`), which destructured `require` and named `import` calls
bind to (bifrost-dev#11864: on 0.16.0 and 0.17.0 one member can't serve both):

- `template(string)` and `template(string, options)`;
- `set(object, path, value)`, `setWith(object, path, value)` and
  `setWith(object, path, value, customizer)`;
- `update(object, path, updater)`, `updateWith(object, path, updater)` and
  `updateWith(object, path, updater, customizer)`;
- `zipObjectDeep(props)` and `zipObjectDeep(props, values)`.

Usage:
  python3 research/javascript-lodash/genpacks.py [--check]
  python3 research/javascript-lodash/genpacks.py --verify-source <lodash clone>
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "semantic-packs/npm/lodash"
LANGUAGES = ("javascript",)
RANGES = (
    # (pack id infix, record id infix, activation range)
    ("4-6-0-", "-4-6-0", ">=4.6.0, <4.17.19"),
    ("4-17-19-", "-4-17-19", ">=4.17.19, <4.17.21"),
    ("", "", ">=4.17.21, <5.0.0"),
)
# Pack version per pack id infix; the unprefixed pack narrowed its range in 0.2.0.
VERSIONS = {"4-6-0-": "0.1.0", "4-17-19-": "0.1.0", "": "0.2.0"}
REVIEWED_TAGS = {
    "4.6.0": "4.6.0",
    "4.17.15": "4.17.15",
    "4.17.19": "4.17.19",
    "4.17.21": "4.17.21",
    "4.18.1": "4.18.1",
}
# (member slug, name, parameters, lodash.js definition)
MEMBERS = (
    ("template-1", "template", ("string",), "function template(string, options, guard)"),
    ("template-2", "template", ("string", "options"), "function template(string, options, guard)"),
    ("set", "set", ("object", "path", "value"), "function set(object, path, value)"),
    ("set-with-3", "setWith", ("object", "path", "value"),
     "function setWith(object, path, value, customizer)"),
    ("set-with", "setWith", ("object", "path", "value", "customizer"),
     "function setWith(object, path, value, customizer)"),
    ("update", "update", ("object", "path", "updater"), "function update(object, path, updater)"),
    ("update-with-3", "updateWith", ("object", "path", "updater"),
     "function updateWith(object, path, updater, customizer)"),
    ("update-with", "updateWith", ("object", "path", "updater", "customizer"),
     "function updateWith(object, path, updater, customizer)"),
    ("zip-object-deep-1", "zipObjectDeep", ("props",), "function zipObjectDeep(props, values)"),
    ("zip-object-deep", "zipObjectDeep", ("props", "values"), "function zipObjectDeep(props, values)"),
)


def pack_id(language, infix):
    return f"bifrost.npm-lodash-{infix}{language}-declarations"


def build(language, infix, rid, version_range):
    owner = f"type.npm.lodash{rid}.{language}"
    members = []
    for (slug, name, params, _), static in ((m, s) for m in MEMBERS for s in (False, True)):
        member = {
            "id": f"member.npm.lodash{rid}.{language}.{slug}{'-static' if static else ''}",
            "owner": owner,
            "name": name,
            "member_kind": "method",
            "visibility": "public",
            "callable_family_complete": True,
            "signature": {
                "parameters": [{"name": p, "type": {"kind": "named", "name": "any"}} for p in params],
                "returns": {"kind": "named", "name": "any"},
            },
            "locator": {"kind": "artifact", "path": "lodash/lodash.js",
                        "symbol": f"_.{name}({', '.join(params)})"},
        }
        if static:
            member["is_static"] = True
        members.append(member)
    return {
        "schema_version": 16,
        "pack_id": pack_id(language, infix),
        "version": VERSIONS[infix],
        "producer": {"name": "bifrost-reviewed-npm-models", "version": "0.1.0"},
        "language": language,
        "ecosystem": "npm",
        "compatibility": {"toolchains": []},
        "provenance": {
            "source": "lodash source (lodash.js)",
            "revision": "lodash/lodash " + ", ".join(REVIEWED_TAGS),
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": "declarations.lodash",
            "activation": [{"package": {"name": "lodash", "version": version_range},
                            "targets": [], "configurations": []}],
            "payload": {
                "kind": "declaration_facts",
                "types": [{
                    "id": owner, "name": "lodash", "type_kind": "module", "visibility": "public",
                    "locator": {"kind": "artifact", "path": "lodash/lodash.js", "symbol": "lodash"},
                }],
                "members": members,
            },
        }],
    }


def outputs():
    for language in LANGUAGES:
        for infix, rid, version_range in RANGES:
            path = PACK_DIR / language / f"{pack_id(language, infix)}.json"
            yield path, json.dumps(build(language, infix, rid, version_range), indent=2) + "\n"


def verify_source(clone):
    tags = subprocess.run(["git", "-C", clone, "tag"], capture_output=True, text=True, check=True).stdout.split()
    tags = sorted((t for t in tags if re.fullmatch(r"4\.\d+\.\d+", t)), key=lambda t: tuple(map(int, t.split("."))))
    checked = 0
    bad = []
    for tag in tags:
        if tuple(map(int, tag.split("."))) < (4, 6, 0):
            continue
        source = subprocess.run(["git", "-C", clone, "show", f"{tag}:lodash.js"],
                                capture_output=True, text=True, check=True).stdout
        for _, name, _, definition in MEMBERS:
            if definition not in source or f"lodash.{name} = {name};" not in source:
                bad.append(f"{tag}: {name}")
        checked += 1
    for line in bad:
        print("mismatch:", line)
    print(f"checked {checked} tags from 4.6.0; {len(bad)} mismatches")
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
