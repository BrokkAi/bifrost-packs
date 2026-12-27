"""Generate the console declaration and summary packs (BrokkAi/bifrost-packs#622).

`bifrost.console-javascript` and `bifrost.console-typescript` declare the
global `console` object's `log`, `info`, `debug`, `error` and `warn` methods
and give each a complete procedure summary with no transfers and no effects.
Without them every `console.log(...)` call on a taint path has no resolved
target and no external model, and keeps the run inconclusive.

Node.js v22.11.0 `doc/api/console.md` documents each method as taking `data`
and any number of `...args`, printing them to stdout (`log`, `info`, `debug`)
or stderr (`error`, `warn`) and returning nothing; `info` and `debug` are
aliases for `log`, and `warn` for `error`. The engine binds a declaration only
to calls with the declared parameter count, and a variadic parameter does not
cover more than one argument, so each method has one overload per argument
count from 0 to 8. A call with 9 or more arguments has no model and stays
unknown, which keeps the run inconclusive rather than hiding anything.

Run with no arguments to write the packs and specs, `--check` to report stale
output, and `--verify-source` to fetch the pinned document (needs `gh`) and
check its digest and the facts above.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "semantic-packs/console"
VERSION = "0.1.0"
MAX_ARGS = 8
METHODS = ["log", "info", "debug", "error", "warn"]
ALIASES = {"info": "log", "debug": "log", "warn": "error"}
PATH = "node/lib/internal/console/constructor.js"
DOC_REF = "v22.11.0"
DOC_SHA256 = "6a1f97fcc765c8dd4fcc88462d9a23f3e9a9ec612aa7f8696e99536f3a5cf487"
PROVENANCE = {
    "source": "Node.js console API: console.log, info, debug, error and warn (doc/api/console.md)",
    "revision": DOC_REF,
}
# Spec URL commits, set once the artifacts are committed.
URL_COMMITS = {"javascript": "3ed49969def7ab397411fba700443bb7201b9242", "typescript": "3ed49969def7ab397411fba700443bb7201b9242"}


def params(count):
    names = ["data"] + [f"arg{index}" for index in range(1, count)]
    return names[:count]


def symbol(method, count):
    return f"console.{method}(" + ", ".join(params(count)) + ")"


def build(language):
    type_id = f"type.console.{language}"
    members, summaries = [], []
    for method in METHODS:
        for count in range(MAX_ARGS + 1):
            members.append({
                "id": f"member.console.{language}.{method}-{count}",
                "owner": type_id,
                "name": method,
                "member_kind": "method",
                "visibility": "public",
                "callable_family_complete": True,
                "signature": {
                    "parameters": [{"name": name, "type": {"kind": "named", "name": "any"}} for name in params(count)],
                    "returns": {"kind": "named", "name": "undefined"},
                },
                "locator": {"kind": "artifact", "path": PATH, "symbol": symbol(method, count)},
            })
            summaries.append({
                "id": f"summary.console.{language}.{method}-{count}",
                "target": {"path": PATH, "symbol": symbol(method, count), "has_receiver": True, "parameter_count": count},
                "completeness": "complete",
                "covers_overrides": True,
                "locations": [],
                "transfers": [],
                "effects": [],
            })
    activation = [{"targets": [], "configurations": []}]
    return {
        "schema_version": 8,
        "pack_id": f"bifrost.console-{language}",
        "version": VERSION,
        "producer": {"name": "bifrost-reviewed-node-models", "version": "0.1.0"},
        "language": language,
        "ecosystem": "npm",
        "compatibility": {"toolchains": []},
        "provenance": PROVENANCE,
        "license": "Apache-2.0",
        "completeness": "complete",
        "safety": {"generated_code_only": False, "review_required": False},
        "shards": [
            {"id": f"declarations.console.{language}", "activation": activation, "payload": {
                "kind": "declaration_facts",
                "types": [{"id": type_id, "name": "console", "type_kind": "module", "visibility": "public",
                           "locator": {"kind": "artifact", "path": PATH, "symbol": "console"}}],
                "members": members,
                "relations": [],
            }},
            {"id": f"summaries.console.{language}", "activation": activation,
             "payload": {"kind": "procedure_summaries", "summaries": summaries}},
        ],
    }


def spec(language, artifact_text):
    commit = URL_COMMITS[language]
    file_name = f"bifrost.console-{language}.json"
    return {
        "schema_version": 1,
        "pack_id": f"bifrost.console-{language}",
        "pack_version": VERSION,
        "ecosystem": "npm",
        "kind": {"artifact_kind": "authored_semantic_model"},
        "artifact": {
            "file_name": file_name,
            "sha256": hashlib.sha256(artifact_text.encode()).hexdigest(),
            "url": None if commit is None else
            f"https://github.com/BrokkAi/bifrost-packs/blob/{commit}/semantic-packs/console/{language}/{file_name}",
            "container": None,
        },
        "compatibility": {"toolchains": []},
        "activation": [{"targets": [], "configurations": []}],
        "provenance": PROVENANCE,
        "license": "Apache-2.0",
        "safety": {"generated_code_only": False, "review_required": False},
        "notices": [f"notices/console-{language}.txt"],
        "measurement_activation": {"targets": [], "configurations": []},
        "measurement_queries": [
            {"kind": "member", "owner": "console", "name": "log"},
            {"kind": "procedure", "language": language, "owner": "console", "name": "log",
             "has_receiver": True, "parameter_count": 1},
        ],
    }


NOTICE = ("This reviewed semantic model records Brokk-authored facts about the console.log, info, debug, error and warn "
          "methods documented in the Node.js API documentation at the revision named by the model provenance. It does "
          "not redistribute the documentation's text; the model is licensed under Apache-2.0.\n")


def outputs():
    for language in ("javascript", "typescript"):
        text = json.dumps(build(language), indent=2) + "\n"
        yield DIR / language / f"bifrost.console-{language}.json", text
        yield DIR / f"console-{language}.spec.json", json.dumps(spec(language, text), indent=2) + "\n"
        yield DIR / "notices" / f"console-{language}.txt", NOTICE


def verify_source():
    doc = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw",
                          f"repos/nodejs/node/contents/doc/api/console.md?ref={DOC_REF}"],
                         check=True, capture_output=True).stdout
    bad = []
    digest = hashlib.sha256(doc).hexdigest()
    if digest != DOC_SHA256:
        bad.append(f"doc/api/console.md at {DOC_REF} has SHA-256 {digest}, expected {DOC_SHA256}")
    text = doc.decode()
    for method in METHODS:
        heading = next((line for line in text.splitlines() if line.startswith(f"### `console.{method}(")), None)
        if heading is None or "...args" not in heading:
            bad.append(f"console.{method}: no heading taking ...args")
    for method, target in ALIASES.items():
        if f"The `console.{method}()` function is an alias for [`console.{target}()`]" not in text:
            bad.append(f"console.{method} is not documented as an alias for console.{target}")
    for method in ("log", "error"):
        section = text.split(f"### `console.{method}(", 1)[1].split("\n### ", 1)[0]
        if "Multiple arguments can be passed" not in section or "util.format()" not in section:
            bad.append(f"console.{method}: the variadic util.format contract is not documented")
    for line in bad:
        print(line)
    print(f"{len(METHODS)} methods checked against doc/api/console.md at {DOC_REF}; {len(bad)} mismatches")
    return 0 if not bad else 1


def main(argv):
    if argv[:1] == ["--verify-source"]:
        return verify_source()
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
