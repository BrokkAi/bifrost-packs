# Ruby `json` `allow_control_characters` lead on Bifrost 0.15.5

**Outcome: #628 is blocked by engine. No rule ships.**

Lead: BrokkAi/bifrost-packs#628, CVE-2026-141523 (GHSA-cjpr-jw2g-fw99). With
`allow_control_characters: true`, a backslash followed by a control
character skips the parser's bounds check, a heap write past the buffer.
Affected json: 2.18.0 to 2.18.1 and 2.19.0 to 2.19.2. The option is opt-in,
so the policy is: untrusted text reaches `JSON.parse` with the option set to
`true`, on an affected json version.

The premium leads from the same round are recorded in
BrokkAi/bifrost-premium-packs `research/validation/osv-1203-ruby.md`.

The files here are research inputs, not registered pack content.

## Engine and setup

Bifrost 0.15.5, `bifrost-v0.15.5-universal-apple-darwin.tar.gz` (archive
SHA-256 `686b1183f9e3a79ea7a94c9298f8bdbb70cb721f7efd4120a804a42fb2302600`,
binary SHA-256 `a313a589abe5094f5692c23003e25b1e76803d81b6d91c4ca46ffadb82c2254a`,
build identity `5fddba999212cb83f5e44a7df5675bb13de4e83b`). Each run used
`--no-builtin-policies`, `BIFROST_OPEN_PACKS_DISABLE=1`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, a fresh semantic-pack cache and a fresh
`BIFROST_CACHE_DIR`, evaluation date 2026-11-17 (the premium repository's
`research/validation/probes/ruby-cve-premium-0153/run.sh`).

`json-literal-probe/` locks json 2.18.1 and carries two models: the public
`bifrost.web-network-ruby` (for the `Net::HTTP.get` source) and a research
model generated from [`specs/json-probe.json`](specs/json-probe.json). It
declares `JSON.parse(source, allow_control_characters:?, **opts)` in an
`affected` and a `fixed` shard. The real signature is `parse(source, opts =
nil)`; Ruby passes the trailing keywords to `opts` as one Hash, so the probe
declares the option as a keyword formal to bind it by name.
`app/feed_reader.rb` parses a `Net::HTTP.get` body three times:

- line 7: `allow_control_characters: true` (the positive)
- line 12: `allow_control_characters: false` (near miss)
- line 17: no options (near miss)

## Results

| Probe policy | Result |
| --- | --- |
| [`json-parse-source-probe.rqlp`](json-parse-source-probe.rqlp): formal 0 of the affected `JSON.parse` | `proven_by_summary`, 3 definite: lines 7, 12, 17. Keyword calls bind on 0.15.5. |
| [`json-keyword-row-probe.rqlp`](json-keyword-row-probe.rqlp): the `allow_control_characters` argument row as the sink | `proven_by_summary`, 0, no `empty_selection`: the keyword rows at lines 7 and 12 are selected, and no network value reaches them. On `json-keyword-flag-probe/`, where the option is a `Net::HTTP.get` value, it is 1 definite at `app/flag_reader.rb:7`. |
| [`json-keyword-literal-true-probe.rqlp`](json-keyword-literal-true-probe.rqlp): the same row, filtered to `literal_value eq "true"` | `complete`, 0, `empty_selection`, on both fixtures. The filter drops the line 7 row, so `true` has no literal value. Control (review, not committed as a fixture): with line 12 changed to `allow_control_characters: "yes"`, the filter `literal_value eq "yes"` selects rows (`proven_by_summary`, no `empty_selection`), so the filter works on string literals. |
| [`json-allow-control-characters-conditional-probe.rqlp`](json-allow-control-characters-conditional-probe.rqlp): formal 0, nested over the keyword row filtered to `true` | `complete`, 0, `empty_selection`. Line 7 is missed and the run still concludes. |

So the engine can't express the option. Call-argument rows carry no literal
value for `true` (`false` was not checked); the 0.15.3 premium record found
the same for `nil`. And a sink can't select formal 0 based on a sibling keyword: nesting
`call-argument` steps returns no rows, and the run concludes `complete`.
A rule written that way would be a silent false clean. Reporting every
`JSON.parse` of network data would be the wrong policy, because the option
is what makes it reachable. No bifrost-dev issue covers this; it is drafted
for the orchestrator.

Version evidence is a second gap. `json` is a default gem. A Bundler
project locks it only when something depends on it, so most projects have
no lock entry, and the version comes from the Ruby runtime. Runtime and
default-gem versions are not activation evidence (bifrost-dev#9318). A lock
with json 2.18.1 activates the affected shard, as above.
