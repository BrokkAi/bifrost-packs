"""Generate the reviewed Ruby json model for BrokkAi/bifrost-packs#227.

Writes semantic-packs/ruby/bifrost.ruby.json.json.

On json 2.x these module functions can instantiate a class named by a
document's `json_class` key:

- JSON.load and JSON.restore, whose default options enable create_additions
  (2.3.0 to 2.7.x set it to true; 2.8 and later leave it nil, which still
  creates additions and prints a deprecation warning);
- JSON.unsafe_load (2.8 and later), whose default options set it to true;
- JSON.parse and JSON.parse!, which create additions only when the caller
  passes create_additions: true.

json 3.0.0 removed create_additions, so none of them do on 3.x.

json is a default gem: most projects load the copy that ships with Ruby and
lock no version, and Bifrost has no default-gem or Ruby runtime version
evidence (bifrost-dev#9318). So the json 2.x declarations activate without a
package version. A second member shard declares the same functions under
json-3 member ids and activates when Gemfile.lock selects json 3.x. The
native producer requires an upper bound on every package range, so json 4.0.0
and later get only the json 2.x declarations.
There both shards are active, each call has two declared targets, and
Bifrost leaves it unresolved: the run is incomplete at the call rather than
reporting a call that is safe on json 3.x.

Run from the repository root: python3 research/ruby-json/genpack.py
Pass --check to fail when the committed pack differs from the generated one.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "osv-dataflow-2026-11" / "ruby-0152" / "generator"))

from genmodels import canonical_type_id, member, pack, param  # noqa: E402

OUT = ROOT / "semantic-packs" / "ruby" / "bifrost.ruby.json.json"
PACK_ID = "bifrost.ruby.json"
VERSION = "0.2.0"
SLUG = "ruby.json"
OWNER = "JSON"
PATH = "json/common.rb"
UNGATED = [{"targets": [], "configurations": []}]
JSON_3 = [{"targets": [], "configurations": [], "package": {"name": "json", "version": ">=3.0.0, <4.0.0"}}]

# Ruby hands keyword-style options (`create_additions: true`) to the trailing
# options hash, but Bifrost binds keyword arguments only to a named-only
# variadic parameter, so every function also declares one.
KWARGS = {"name": "kwargs", "type": {"kind": "named", "name": "untyped"}, "passing_mode": "named_only", "variadic": True}
# JSON.load(source, proc = nil, options = nil); restore and unsafe_load share
# the signature (json 3.x: proc = nil, **options).
LOAD_PARAMS = [param("source"), param("proc", True), param("options", True), KWARGS]
# JSON.parse(source, opts = nil) and JSON.parse!(source, opts = nil).
PARSE_PARAMS = [param("source"), param("opts", True), KWARGS]
API = [
    ("load", LOAD_PARAMS),
    ("restore", LOAD_PARAMS),
    ("unsafe_load", LOAD_PARAMS),
    ("parse", PARSE_PARAMS),
    ("parse!", PARSE_PARAMS),
]
# On json 2.x these create additions by default: they run the json_create of
# whatever class a document names, whose effects no summary can list, so
# their summaries are partial. JSON.parse and JSON.parse! do so only when
# their options pass create_additions: true, so only their option-bearing
# summaries are partial; a one-argument parse stays complete.
CREATES_ADDITIONS = {"load", "restore", "unsafe_load"}


def partial(name, count):
    return name in CREATES_ADDITIONS or count > 1
# The parsed value comes from the source document.
SOURCE_TO_RETURN = {"input": {"kind": "parameter", "ordinal": 0}, "exit_kind": "normal", "output": {"kind": "normal_return"}}


def slug(name):
    return name.replace("!", "-bang")


def summaries(name, params):
    """One complete summary per accepted positional arity, plus one with the keyword options."""
    positional = [p for p in params if p.get("passing_mode") != "named_only"]
    required = [p for p in positional if not p.get("optional")]
    counts = list(range(len(required), len(positional) + 1))
    if len(positional) < len(params):
        counts.append(len(params))
    out = []
    for count in counts:
        names = ", ".join(p["name"] for p in params[:count])
        out.append(
            {
                "id": f"summary.{SLUG}.{slug(name)}-{count}",
                "target": {
                    "path": PATH,
                    "symbol": f"{OWNER}.{name}({names})",
                    "has_receiver": True,
                    "parameter_count": count,
                },
                "completeness": "partial" if partial(name, count) else "complete",
                "covers_overrides": not partial(name, count),
                "locations": [],
                "transfers": [SOURCE_TO_RETURN],
                "effects": [],
                "declared_effects": [],
            }
        )
    return out


def build():
    type_id = canonical_type_id(OWNER)
    module = {
        "id": type_id,
        "name": OWNER,
        "type_kind": "module",
        "visibility": "public",
        "hierarchy": [],
        "locator": {"kind": "artifact", "path": PATH, "symbol": OWNER},
    }
    def members(prefix):
        return [member(f"member.{prefix}.{slug(name)}", type_id, OWNER, name, PATH, params, True) for name, params in API]

    sums = [entry for name, params in API for entry in summaries(name, params)]
    shards = [
        {
            "id": f"declarations.{SLUG}",
            "activation": UNGATED,
            "payload": {"kind": "declaration_facts", "types": [module], "members": members(SLUG), "relations": []},
        },
        {
            "id": f"members.{SLUG}.json-3",
            "activation": JSON_3,
            "payload": {"kind": "declaration_facts", "types": [], "members": members(f"{SLUG}.json-3"), "relations": []},
        },
        {"id": f"summaries.{SLUG}", "activation": UNGATED, "payload": {"kind": "procedure_summaries", "summaries": sums}},
    ]
    return pack(
        PACK_ID,
        VERSION,
        "ruby/json JSON.load (alias JSON.restore), JSON.unsafe_load, JSON.parse and JSON.parse! module functions "
        "in lib/json/common.rb; JSON.load_default_options enables create_additions (true, or nil with a "
        "deprecation warning from 2.8) and JSON.unsafe_load_default_options sets it to true; JSON.parse creates "
        "additions only for create_additions: true; json 3.0.0 removed create_additions (CHANGES.md)",
        "json 2.3.0, 2.7.2, 2.9.1, 2.10.2, 2.21.2, 3.0.0, 3.3.0",
        shards,
    )


def render():
    return json.dumps(build(), indent=1) + "\n"


def main(argv):
    text = render()
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"{OUT.relative_to(ROOT)} is stale; run python3 research/ruby-json/genpack.py", file=sys.stderr)
            return 1
        return 0
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
