# Ruby json object creation (BrokkAi/bifrost-packs#227)

`genpack.py` writes `semantic-packs/ruby/bifrost.ruby.json.json`, the
`bifrost.ruby.json` 0.2.0 (authored schema 16, a native-generation job since
#760) used by
`bifrost.security.ruby.network-input-to-json-object-creation`. Run it from the
repository root. Pass `--check` to fail when the committed pack is stale. It
reuses the canonical Ruby type id and member helpers of
`research/osv-dataflow-2026-11/ruby-0152/generator/genmodels.py`. A Ruby
constant receiver binds to a model type only through that id
(bifrost-dev#12588).

## What the source says

Checked against ruby/json `lib/json/common.rb` and `ext/json/ext/parser` at
v2.3.0, v2.7.2, v2.8.0, v2.9.1, v2.10.2, v2.21.2, v3.0.0 and v3.3.0:

- `JSON.load(source, proc = nil, options = nil)`, aliased as `JSON.restore`,
  merges `JSON.load_default_options`. Up to 2.7.x that sets
  `create_additions: true`. From 2.8 it is `nil`, which the parser treats as
  enabled with a deprecation warning.
- `JSON.unsafe_load` exists from 2.8, and its defaults set
  `create_additions: true`.
- `JSON.parse` and `JSON.parse!` create additions only when passed
  `create_additions: true`.
- json 3.0.0 removed `create_additions`, `load_default_options` and
  `unsafe_load_default_options` (its `CHANGES.md`). On 3.x none of these calls
  create objects from `json_class`.
- Before 2.3.0, plain `JSON.parse` could also create objects
  (CVE-2020-10663). Every released Ruby since 2.7 bundles a later json, so
  that part is not modelled.

## Model choices

- json is a default gem, and Bifrost has no default-gem or Ruby runtime version
  evidence (bifrost-dev#9318). So the main declarations activate without a
  package version.
- A `members.ruby.json.json-3` shard declares the same functions under
  `member.ruby.json.json-3.*` ids. It activates when `Gemfile.lock` selects
  json 3.x (`>=3.0.0, <4.0.0`: the native producer requires an upper bound).
  Both shards are then active, each call has two declared targets, and
  Bifrost leaves it unresolved. The rule selects only the unversioned ids, so
  json 3 projects get gaps, not warnings. json 4.0.0 and later get only the
  json 2.x declarations, so they are reported.
- Ruby passes keyword-style options to the trailing options hash, but Bifrost
  binds keyword arguments only to a named-only variadic parameter. Every
  function therefore declares one (`kwargs`) after its positional parameters.
  Without it, `JSON.load(src, nil, allow_nan: true)` and
  `JSON.parse!(src, a: 1, b: 2)` stay unbound.
- Summaries transfer the source document to the return value, one per
  positional arity plus one with the keyword parameter. On json 2.x,
  `JSON.load`, `JSON.restore` and `JSON.unsafe_load` run the `json_create` of
  whatever class a document names. Their summaries are `partial` (with
  `covers_overrides: false`, which Bifrost requires for a partial summary), so
  they do not claim to list every effect of the call.
  `JSON.parse` and `JSON.parse!` create objects only when their options pass
  `create_additions: true`. A summary cannot tell the options apart, so the
  summaries that take options are partial and the one-argument summaries stay
  complete.
- An options hash in braces, `JSON.load(src, nil, {create_additions: false})`,
  is still reported. Bifrost's normalized RQL has no kind for a Ruby hash
  literal, so only the keyword form `create_additions: false` is recognized.

## Engine findings

- On released Bifrost 0.16.0 and 0.17.0, one string `eval` anywhere in a Ruby
  workspace stops every model-declared singleton call from binding. Filed as
  bifrost-dev#21878 (P2). The fixture case `incomplete/string-eval` and the
  sunlight-congress run in the fixture README show it.
- A sink arm with no `:callee` name makes the engine try call bindings for
  every call in the workspace. It took about 100 s of user CPU on jekyll,
  against about 6 s with the name.
