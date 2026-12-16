"""Generate the version-range node-tar declaration packs (BrokkAi/bifrost-packs#483).

`tar.x` / `tar.extract` writes each archive entry under `cwd`. Every release
before 8.0.0 has a published way for an entry path or link target to land
outside it: absolute roots (CVE-2021-32804, fixed in 3.2.2, 4.4.14, 5.0.6 and
6.1.1), symlinks (CVE-2021-32803, CVE-2021-37701, CVE-2021-37712,
CVE-2021-37713), link targets (CVE-2026-23745, <=7.5.2; CVE-2026-24842,
CVE-2026-26960, CVE-2026-29786, CVE-2026-31802) and the symlink containment
bypasses fixed only in 8.0.0 (GHSA-hqgx-p3r3-2cfg, GHSA-gvrf-jx37-rjv5,
GHSA-mhqm-9wj8-w7r4 and others published 2026-12-02). So one affected pack
covers 3.0.0 to 7.x, and the 8.x pack is the current one. On every release,
`preservePaths: true` keeps absolute paths and `..` by design.

- `bifrost.npm-tar-3-0-0-<language>-declarations`: `>=3.0.0, <8.0.0`.
- `bifrost.npm-tar-<language>-declarations`: `>=8.0.0, <9.0.0`.

Record ids carry the affected range (`member.npm.tar-3-0-0.javascript.x-1`);
the current pack's ids carry none. Releases before 3.0.0 had a different,
stream-only API (`tar.Extract`) and are not claimed.

Signatures are those of the module exports:

- 3.0.0 to 6.x: `exports.x = exports.extract = require('./lib/extract.js')`,
  whose export is `(opt_, files, cb)`.
- 7.x: `export * from './extract.js'` and `export { extract as x }`, where
  `extract` takes the same `(opt, files, cb)` call (an overloaded function in
  7.0.0 to 7.1.0, a `makeCommand` command after).
- 8.x: the `node:` entry point `src/server/index.ts` exports
  `extract(opt, files?)`, `extractSync(opt, files?)` and
  `export { ..., extract as x, ... }`; the callback form is gone.

A call binds to the member with its argument count, so each optional trailing
parameter has its own member. Each member is declared twice: once as a method
of the `tar` module (`tar.x(...)` after `require("tar")` or
`import * as tar from "tar"`), and once with `is_static: true` (id suffix
`-static`) for destructured `require` and named `import` calls
(bifrost-dev#11864).

Usage:
  python3 research/javascript-tar/genpacks.py [--check]
  python3 research/javascript-tar/genpacks.py --verify-source <node-tar clone>
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "semantic-packs/npm/tar"
LANGUAGES = ("javascript",)
REVIEWED_TAGS = ("v3.0.0", "v4.4.13", "v6.1.0", "v6.2.1", "v7.5.2", "v7.5.24", "v8.0.0", "v8.1.9")
CALLBACK_PARAMS = (("options",), ("options", "files"), ("options", "files", "callback"))
PROMISE_PARAMS = (("options",), ("options", "files"))
RANGES = (
    # (pack id infix, record id infix, activation range, (name, parameter lists) per export)
    ("3-0-0-", "-3-0-0", ">=3.0.0, <8.0.0",
     (("x", CALLBACK_PARAMS), ("extract", CALLBACK_PARAMS))),
    ("", "", ">=8.0.0, <9.0.0",
     (("x", PROMISE_PARAMS), ("extract", PROMISE_PARAMS), ("extractSync", PROMISE_PARAMS))),
)


def pack_id(language, infix):
    return f"bifrost.npm-tar-{infix}{language}-declarations"


def slug(name):
    return re.sub(r"(?<!^)([A-Z])", r"-\1", name).lower()


def build(language, infix, rid, version_range, exports):
    owner = f"type.npm.tar{rid}.{language}"
    members = []
    for name, param_lists in exports:
        for params in param_lists:
            for static in (False, True):
                member = {
                    "id": f"member.npm.tar{rid}.{language}.{slug(name)}-{len(params)}"
                          f"{'-static' if static else ''}",
                    "owner": owner,
                    "name": name,
                    "member_kind": "method",
                    "visibility": "public",
                    "callable_family_complete": True,
                    "signature": {
                        "parameters": [{"name": p, "type": {"kind": "named", "name": "any"}} for p in params],
                        "returns": {"kind": "named", "name": "any"},
                    },
                    "locator": {"kind": "artifact", "path": "tar/index.js",
                                "symbol": f"tar.{name}({', '.join(params)})"},
                }
                if static:
                    member["is_static"] = True
                members.append(member)
    return {
        "schema_version": 16,
        "pack_id": pack_id(language, infix),
        "version": "0.1.0",
        "producer": {"name": "bifrost-reviewed-npm-models", "version": "0.1.0"},
        "language": language,
        "ecosystem": "npm",
        "compatibility": {"toolchains": []},
        "provenance": {
            "source": "node-tar source (index.js, lib/extract.js, src/index.ts, src/server/index.ts)",
            "revision": "isaacs/node-tar " + ", ".join(REVIEWED_TAGS),
        },
        "license": "Apache-2.0",
        "completeness": "partial",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [{
            "id": "declarations.tar",
            "activation": [{"package": {"name": "tar", "version": version_range},
                            "targets": [], "configurations": []}],
            "payload": {
                "kind": "declaration_facts",
                "types": [{
                    "id": owner, "name": "tar", "type_kind": "module", "visibility": "public",
                    "locator": {"kind": "artifact", "path": "tar/index.js", "symbol": "tar"},
                }],
                "members": members,
            },
        }],
    }


def outputs():
    for language in LANGUAGES:
        for infix, rid, version_range, exports in RANGES:
            path = PACK_DIR / language / f"{pack_id(language, infix)}.json"
            yield path, json.dumps(build(language, infix, rid, version_range, exports), indent=2) + "\n"


def _show(clone, tag, path):
    result = subprocess.run(["git", "-C", clone, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def _problems(clone, tag, major):
    """The export facts each pack relies on, checked at one release tag."""
    if major <= 6:
        index = _show(clone, tag, "index.js") or _show(clone, tag, "tar.js") or ""
        extract = _show(clone, tag, "lib/extract.js") or ""
        checks = {
            "x and extract export lib/extract.js":
                "exports.x = exports.extract = require('./lib/extract.js')" in index,
            "extract takes (opt_, files, cb)": "module.exports = (opt_, files, cb) =>" in extract,
        }
    elif major == 7:
        index = _show(clone, tag, "src/index.ts") or ""
        extract = _show(clone, tag, "src/extract.ts") or ""
        checks = {
            "extract is exported": "export * from './extract.js'" in index,
            "x aliases extract": "export { extract as x } from './extract.js'" in index,
            # 7.0.0 to 7.1.0 overload `export function extract(opt_, files, cb)`; later
            # 7.x releases build the same call with makeCommand.
            "extract takes (opt, files, cb)": "export const extract = makeCommand" in extract
            or re.search(r"export function extract\(\s*opt_[^,]*,\s*files\?[^,]*,\s*cb\?", extract) is not None,
        }
    else:
        server = _show(clone, tag, "src/server/index.ts") or ""
        checks = {
            "extract takes (opt, files?)": re.search(
                r"export const extract = \(\s*opt: [^,]+,\s*files\?: string\[\],\s*\)", server) is not None,
            "extractSync takes (opt, files?)": re.search(
                r"export const extractSync = \(\s*opt: [^,]+,\s*files\?: string\[\],\s*\)", server) is not None,
            "x aliases extract": re.search(r"export \{[^}]*\bextract as x\b[^}]*\}", server) is not None,
        }
    return [name for name, ok in checks.items() if not ok]


def verify_source(clone):
    tags = subprocess.run(["git", "-C", clone, "tag"], capture_output=True, text=True, check=True).stdout.split()
    versions = sorted((tuple(map(int, t[1:].split("."))), t) for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t))
    checked = 0
    bad = []
    for version, tag in versions:
        if not (3, 0, 0) <= version < (9, 0, 0):
            continue
        bad.extend(f"{tag}: {problem}" for problem in _problems(clone, tag, version[0]))
        checked += 1
    for line in bad:
        print("mismatch:", line)
    print(f"checked {checked} tags from v3.0.0; {len(bad)} mismatches")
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
