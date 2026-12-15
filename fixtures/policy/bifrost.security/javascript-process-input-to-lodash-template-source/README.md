# JavaScript process argument to lodash template source fixture

Qualifies `bifrost.security.javascript.process-input-to-lodash-template-source`
(BrokkAi/bifrost-packs#465; CVE-2021-23337, CVE-2026-4800; CWE-94). The source
is a `process.argv` keyed read. The sinks are the template text of
`_.template(string)` and `_.template(string, options)`, which lodash compiles
into a function on every release. They bind through the two source-only
lodash packs (see `semantic-packs/npm/lodash/README.md`), copied into each
workspace's `.bifrost/semantic-models`, and only when a lockfile pins lodash.
The packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in.

The rule and the lodash packs are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

`main.js` and `esm.mjs` are the same in `affected-4-17-15` and
`fixed-4-17-21`: the rule reports the template text on both ranges.

- **Positives:** `main.js` line 10 (the argument), 16 (a string built from it,
  with options) and 29 (a destructured `template`, with a template literal);
  `esm.mjs` line 9 (default import) and 15 (named import, with options).
- **Near misses** (`main.js`): line 35 passes the argument as data to a fixed
  template; line 40 compiles a fixed file; line 46 lets the argument choose one
  of two literal templates. None is reported.
- **Not reported:** `main.js` line 23 compiles a file the argument names; the
  fs summaries carry no taint from a path to the file's content.
- `unlocked`: `package.json` names lodash but there is no lockfile, so
  neither pack activates and nothing binds: 0 findings, inconclusive. That is
  not a clean result.
- `per-method`: `require("lodash/template")` is its own module, which no pack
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

- `affected-4-17-15` and `fixed-4-17-21`: 5 possible findings each, at
  `esm.mjs` 9 and 15 and `main.js` 10, 16 and 29.
- `unlocked` and `per-method`: 0 findings.

## Known limits

- `process.argv[n]` read inline in any argument of the call is not resolved
  as a source; the positives assign it to a variable first.
- The options variant, an untrusted `options.variable` (before 4.17.21) or
  untrusted `options.imports` keys (up to 4.17.23), needs a sink on an
  options-object property or key, which the engine can't express.
- `lodash-es`, `lodash/fp` and per-method packages (`lodash.template`) are
  not modeled.
