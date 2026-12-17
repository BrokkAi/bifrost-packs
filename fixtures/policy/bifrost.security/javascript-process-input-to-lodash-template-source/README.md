# JavaScript process argument to lodash template source fixture

Qualifies `bifrost.security.javascript.process-input-to-lodash-template-source`
(BrokkAi/bifrost-packs#465; CVE-2021-23337, CVE-2026-4800; CWE-94). The source
is a `process.argv` keyed read. The sinks are the template text of
`_.template(string)` and `_.template(string, options)`, which lodash compiles
into a function on every release. They bind through the three
lodash packs (see `semantic-packs/npm/lodash/README.md`), and only when a
lockfile pins lodash.
The packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in. The sinks match a
call by the lodash member it resolves to, not by the name at the call site,
so import aliases are reported.

The rule and the lodash packs are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

`main.js` and `esm.mjs` are the same in `affected-4-17-15`,
`middle-4-17-20` and `fixed-4-17-21`: the rule reports the template text on
every range.

- **Positives:** `main.js` line 11 (the argument), 17 (a string built from it,
  with options), 30 (a destructured `template`, with a template literal) and
  53 (`const { template: compileText }`, a destructured alias); `esm.mjs`
  line 10 (default import), 16 (named import, with options) and 22
  (`import { template as tpl }`).
- **Near misses** (`main.js`): line 36 passes the argument as data to a fixed
  template; line 41 compiles a fixed file; line 47 lets the argument choose one
  of two literal templates. None is reported.
- **Not reported:** `main.js` line 24 compiles a file the argument names; the
  fs summaries carry no taint from a path to the file's content. Line 61
  calls `_.template` through a variable (see "Known limits").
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

- `affected-4-17-15`, `middle-4-17-20` and `fixed-4-17-21`: 7 possible findings each, at
  `esm.mjs` 10, 16 and 22 and `main.js` 11, 17, 30 and 53. All runs are
  `inconclusive (partial_discovery, capability_incomplete)`; the second reason
  comes from line 61.
- With callee names in the sinks (before this change), the alias calls at
  `main.js` 53 and `esm.mjs` 22 alone gave `complete` with 0 findings: a false
  clean.
- `unlocked` and `per-method`: 0 findings.

## Known limits

- A member read into a variable (`const f = _.template; f(x)`) binds to no member
  on 0.16.0 and 0.17.0. The call is not reported, and the engine marks every
  call in that file `unsupported (local_flow)`, so the run is
  `capability_incomplete` rather than clean. The other findings in the file
  are still reported.

- `process.argv[n]` read inline in any argument of the call is not resolved
  as a source; the positives assign it to a variable first.
- An untrusted `options.variable` (before 4.17.21) is covered by
  `process-input-to-lodash-template-variable`. Untrusted `options.imports`
  keys (up to 4.17.23) need a sink on an object key, which the engine can't
  express.
- `lodash-es`, `lodash/fp` and per-method packages (`lodash.template`) are
  not modeled.
