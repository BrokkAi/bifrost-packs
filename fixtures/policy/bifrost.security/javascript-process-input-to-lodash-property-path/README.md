# JavaScript process argument to lodash property path fixture

Qualifies `bifrost.security.javascript.process-input-to-lodash-property-path`
(BrokkAi/bifrost-packs#466; CVE-2020-8203; CWE-1321). The source is a
`process.argv` keyed read. The sinks are the path of `_.set`, `_.setWith`,
`_.update` and `_.updateWith`.
They bind through the three lodash packs (see
`semantic-packs/npm/lodash/README.md`), and only when a lockfile pins lodash.
On lodash 4.6.0 to 4.17.18 the finding's sink is `lodash-path-affected`
("prototype write"); on 4.17.19 and 4.17.20 it is `lodash-path-fixed-4-17-19`
and on 4.17.21 or later `lodash-path-fixed` (both "property path"). The
packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in. The sinks match a
call by the lodash member it resolves to, not by the name at the call site,
so import aliases are reported.

The rule and the lodash packs are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

`main.js` is the same in `affected-4-17-15`, `middle-4-17-20` and
`fixed-4-17-21`.

- **Positives:** line 11 (`_.set` with the argument as path), 17 (`_.update`
  with a path built from it), 23 (a destructured `setWith`), 42 (`_.setWith`
  without a customizer), 48 (`_.updateWith` with a template literal path) and
  66 (`const { set: assign }`, a destructured alias).
- **Near misses:** line 54 (untrusted value, literal path), line 60 (the
  argument chooses one of two literal paths) and line 72 (the alias with a
  literal path). None is reported.
- **Not reported:** line 29 (`path.split(".")`; no model carries taint through
  `String.prototype.split`), line 36 (`_.zipObjectDeep([flag], ...)`: there
  is no `zipObjectDeep` sink, because its props are an array of paths, a string
  is split into characters, and taint isn't carried into an array literal's
  elements) and line 80 (`_.set` called through a variable; see "Known
  limits").
- `unlocked`: no lockfile, so nothing binds: 0 findings, inconclusive. That is
  not a clean result.
- `per-method`: `require("lodash/set")` is its own module, which no pack
  declares: 0 findings.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`, binary SHA-256
`30904eebc845f5ab359fa473286d91da785a484ac6e3ef0ae292c01e3dc534b8` and
`c2e03bbe5e1c79e45a8938338d5a54ef2a280f094bb2eb300b237c27b8f987bb`),
evaluation date 2026-12-15, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR` for each run.
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` names the `packs/v0.24.0` bundle that CI
built for #738, which supplies the Node runtime-values and fs packs and the two
lodash packs. The workspaces carry no copies of them. Both
engines gave the same results.

`middle-4-17-20` (added with the lodash split at 4.17.21) was validated the
same way but with no bundle: `packs/v0.24.0` still carries the 0.1.0
unprefixed lodash pack (`>=4.17.19, <5.0.0`), which overlaps the new `-4-17-19`
pack. Each workspace was copied with the Node runtime-values and fs packs and
the three lodash packs from this commit in `.bifrost/semantic-models`, and
`HOME` pointed at an empty directory, because Bifrost also loads a bundle
installed in `~/Library/Caches/bifrost`. The other cases gave the same results
that way.

- `affected-4-17-15`: 6 possible findings, at lines 11, 17, 23, 42, 48 and 66,
  all with sink `lodash-path-affected`.
- `middle-4-17-20`: the same 6 lines, with sink `lodash-path-fixed-4-17-19`.
- `fixed-4-17-21`: the same 6 lines, with sink `lodash-path-fixed`.
- All three runs are `inconclusive (partial_discovery, capability_incomplete)`; the
  second reason comes from line 80. Without that function the run is
  `partial_discovery` only, with the same 6 findings.
- With callee names in the sinks (before this change), the alias call at line
  66 alone gave `complete` with 0 findings: a false clean.
- `unlocked` and `per-method`: 0 findings.

## Known limits

- A member read into a variable (`const f = _.set; f(x)`) binds to no member
  on 0.16.0 and 0.17.0. The call is not reported, and the engine marks every
  call in that file `unsupported (local_flow)`, so the run is
  `capability_incomplete` rather than clean. The other findings in the file
  are still reported.

- `process.argv[n]` read inline in any argument of the call is not resolved
  as a source, so `_.set(o, path, process.argv[3])` is missed even when
  `path` is tainted; the positives assign each read to a variable first.
- Allowlist and segment checks are not recognized as sanitizers.
- `lodash-es`, `lodash/fp` and per-method packages (`lodash.set`) are not
  modeled. The advisory starts at lodash 3.7.0; releases before 4.6.0 are not
  claimed.
