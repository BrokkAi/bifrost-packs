# JavaScript process argument to lodash property path fixture

Qualifies `bifrost.security.javascript.process-input-to-lodash-property-path`
(BrokkAi/bifrost-packs#466; CVE-2020-8203; CWE-1321). The source is a
`process.argv` keyed read. The sinks are the path of `_.set`, `_.setWith`,
`_.update` and `_.updateWith`.
They bind through the two source-only lodash packs (see
`semantic-packs/npm/lodash/README.md`), copied into each workspace's
`.bifrost/semantic-models`, and only when a lockfile pins lodash. On lodash
4.6.0 to 4.17.18 the finding's sink is `lodash-path-affected` ("prototype
write"); on 4.17.19 or later it is `lodash-path-fixed` ("property path"). The
packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in.

The rule and the lodash packs are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

`main.js` is the same in `affected-4-17-15` and `fixed-4-17-21`.

- **Positives:** line 10 (`_.set` with the argument as path), 16 (`_.update`
  with a path built from it), 22 (a destructured `setWith`), 41 (`_.setWith`
  without a customizer) and 47 (`_.updateWith` with a template literal path).
- **Near misses:** line 53 (untrusted value, literal path) and line 59 (the
  argument chooses one of two literal paths). Neither is reported.
- **Not reported:** line 28 (`path.split(".")`; no model carries taint through
  `String.prototype.split`) and line 35 (`_.zipObjectDeep([flag], ...)`: there
  is no `zipObjectDeep` sink, because its props are an array of paths, a string
  is split into characters, and taint isn't carried into an array literal's
  elements).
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
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` names the `packs/v0.23.0` bundle, which
supplies the Node runtime-values and fs packs. The two lodash packs are
source-only and come from each workspace's `.bifrost/semantic-models`. Both
engines gave the same results.

- `affected-4-17-15`: 5 possible findings, at lines 10, 16, 22, 41 and 47, all
  with sink `lodash-path-affected`.
- `fixed-4-17-21`: the same 5 lines, with sink `lodash-path-fixed`.
- `unlocked` and `per-method`: 0 findings.

## Known limits

- `process.argv[n]` read inline in any argument of the call is not resolved
  as a source, so `_.set(o, path, process.argv[3])` is missed even when
  `path` is tainted; the positives assign each read to a variable first.
- Allowlist and segment checks are not recognized as sanitizers.
- `lodash-es`, `lodash/fp` and per-method packages (`lodash.set`) are not
  modeled. The advisory starts at lodash 3.7.0; releases before 4.6.0 are not
  claimed.
